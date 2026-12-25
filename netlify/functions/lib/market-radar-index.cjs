"use strict";

// The snapshot is immutable, so the narrow columns behind counts, rankings and
// ordering are read once and kept in typed arrays (about 30 bytes per contract).
// Counting a broad selection in SQL visits one table row per contract: on the
// real 2.4 million row snapshot that took 27 to 35 s, beyond any request budget.
// SQLite still answers the text search and supplies every displayed row.

const PAGE_SIZE = 25;
const RANKING_SIZE = 10;
const MAX_ROWID = 64_000_000;
const LAST = 2 ** 20;

function invalid(message) {
  return Object.assign(new Error(message), { code: "snapshot_invalid", status: 503 });
}

// SQLite hands over each group as one text of rowids. Reading 2.4 million rows
// one by one in JavaScript costs 20 s of CPU; this way every query below can walk a
// covering index written by the producer instead of the wide table.
function eachRowid(list, visit) {
  let value = 0;
  let open = false;
  for (let i = 0; i < list.length; i += 1) {
    const digit = list[i] - 48;
    if (digit >= 0 && digit <= 9) { value = value * 10 + digit; open = true; continue; }
    if (open) visit(value);
    value = 0;
    open = false;
  }
  if (open) visit(value);
}

// CAST AS BLOB returns bytes instead of a string that would be decoded for nothing.
const ROWIDS = "CAST(group_concat(rowid) AS BLOB)";

/** First rank whose date is on or after `value` (or after it, when `after`). */
function bound(sorted, value, after = false) {
  let low = 0;
  let high = sorted.length;
  while (low < high) {
    const middle = (low + high) >>> 1;
    if (sorted[middle] < value || (after && sorted[middle] === value)) low = middle + 1;
    else high = middle;
  }
  return low;
}

function addDays(day, days) {
  const date = new Date(`${day}T00:00:00Z`);
  date.setUTCDate(date.getUTCDate() + days);
  return date.toISOString().slice(0, 10);
}

// Lets the worker answer other requests while the next snapshot is prepared.
function breather(sliceMs = 40) {
  let since = performance.now();
  return async () => {
    if (performance.now() - since < sliceMs) return;
    await new Promise((resolve) => setImmediate(resolve));
    since = performance.now();
  };
}

async function buildIndex(db, expectedCount) {
  const pause = breather();
  const maxRowid = Number(db.prepare("SELECT MAX(rowid) AS n FROM contracts").get().n || 0);
  if (maxRowid < expectedCount || maxRowid > MAX_ROWID) throw invalid("Identificadores internos do snapshot fora do limite.");
  // A position is the place of the contract in "most recent first" order.
  const rowids = new Int32Array(expectedCount);
  const positions = new Int32Array(maxRowid + 1).fill(-1);
  const published = new Int32Array(expectedCount);
  const publishedDates = db.prepare("SELECT DISTINCT published_at AS day FROM contracts ORDER BY published_at").all().map((row) => row.day);
  let count = 0;
  let rank = publishedDates.length;
  for (const { day, list } of db.prepare("SELECT published_at AS day, CAST(group_concat(rowid ORDER BY id) AS BLOB) AS list FROM contracts GROUP BY published_at ORDER BY published_at DESC").iterate()) {
    rank -= 1;
    if (publishedDates[rank] !== day) throw invalid("Ordem de publicação do snapshot divergente.");
    eachRowid(list, (rowid) => {
      if (count >= expectedCount || rowid < 1 || rowid > maxRowid) throw invalid("Contagem interna do snapshot divergente.");
      rowids[count] = rowid;
      positions[rowid] = count;
      published[count] = rank;
      count += 1;
    });
    await pause();
  }
  if (count !== expectedCount) throw invalid("Contagem interna do snapshot divergente.");

  // Every contract must receive exactly one value per column.
  const column = async (sql, valueOf) => {
    const values = new Int32Array(count);
    let filled = 0;
    for (const row of db.prepare(sql).iterate()) {
      const value = valueOf(row);
      eachRowid(row.list, (rowid) => { values[positions[rowid]] = value; filled += 1; });
      await pause();
    }
    if (filled !== count) throw invalid("Colunas internas do snapshot divergentes.");
    return values;
  };
  const coded = (name, codes) => column(`SELECT ${name} AS value, ${ROWIDS} AS list FROM contracts GROUP BY ${name}`, (row) => {
    codes.set(row.value, codes.size);
    return codes.size - 1;
  });
  const buyerCodes = new Map();
  const supplierCodes = new Map();
  const ufCodes = new Map();
  const buyer = await coded("buyer_id", buyerCodes);
  const supplier = await coded("supplier_id", supplierCodes);
  const uf = await coded("uf", ufCodes);
  // A rank compares like the ISO date it stands for. Contracts that the producer
  // did not mark as eligible keep -1: their end date is shown, never counted.
  const endDates = db.prepare("SELECT DISTINCT ends_at AS day FROM contracts WHERE expiry_eligible = 1 AND ends_at IS NOT NULL ORDER BY ends_at").all().map((row) => row.day);
  if (endDates.length >= LAST) throw invalid("Datas do snapshot fora do limite.");
  const endRanks = new Map(endDates.map((day, index) => [day, index]));
  const ends = await column(`SELECT expiry_eligible AS eligible, ends_at AS day, ${ROWIDS} AS list FROM contracts GROUP BY expiry_eligible, ends_at`,
    (row) => (row.eligible === 1 && row.day != null ? endRanks.get(row.day) : -1));
  const valued = new Uint8Array(count).fill(1);
  const missing = db.prepare(`SELECT ${ROWIDS} AS list FROM contracts WHERE value_cents IS NULL`).get().list;
  if (missing) eachRowid(missing, (rowid) => { valued[positions[rowid]] = 0; });
  return { count, rowids, positions, buyer, supplier, published, ends, uf, valued, buyerCodes, supplierCodes, ufCodes, publishedDates, endDates };
}

function textCandidates(db, index, match) {
  const found = [];
  for (const { rowid } of db.prepare("SELECT rowid FROM contract_search WHERE contract_search MATCH $match").iterate({ $match: match })) {
    const at = index.positions[rowid];
    if (at === undefined || at < 0) throw invalid("Busca textual do snapshot divergente.");
    found.push(at);
  }
  return Int32Array.from(found).sort();
}

/** Positions that satisfy every filter, most recent first. */
function select(db, index, filters, { publishedFrom, today }) {
  const candidates = filters.q ? textCandidates(db, index, filters.match) : null;
  const code = (codes, value) => (value ? codes.get(value) ?? -1 : null);
  const uf = code(index.ufCodes, filters.uf);
  const buyer = code(index.buyerCodes, filters.buyer);
  const supplier = code(index.supplierCodes, filters.supplier);
  const from = publishedFrom ? bound(index.publishedDates, publishedFrom) : 0;
  const ending = filters.ending !== "all";
  const endFrom = bound(index.endDates, today);
  const endBefore = ending ? bound(index.endDates, addDays(today, Number(filters.ending)), true) : 0;
  const size = candidates ? candidates.length : index.count;
  const hits = new Int32Array(size);
  let total = 0;
  for (let i = 0; i < size; i += 1) {
    const at = candidates ? candidates[i] : i;
    if (index.published[at] < from) break; // Positions only get older from here.
    if (uf !== null && index.uf[at] !== uf) continue;
    if (buyer !== null && index.buyer[at] !== buyer) continue;
    if (supplier !== null && index.supplier[at] !== supplier) continue;
    if (ending && (index.ends[at] < endFrom || index.ends[at] >= endBefore)) continue;
    hits[total] = at;
    total += 1;
  }
  return hits.subarray(0, total);
}

function group(hits, column, size) {
  const counts = new Int32Array(size);
  const latest = new Int32Array(size);
  let distinct = 0;
  for (const at of hits) {
    const code = column[at];
    if (counts[code] === 0) { distinct += 1; latest[code] = at; }
    counts[code] += 1;
  }
  return { counts, latest, distinct };
}

function ranking(index, { counts, latest }, fetchName) {
  const cutoff = counts.slice().sort().at(-RANKING_SIZE) ?? 0;
  const top = [];
  for (let code = 0; code < counts.length; code += 1) {
    // Everyone tied with the tenth place competes for it by name.
    if (counts[code] > 0 && counts[code] >= cutoff) top.push({ contracts: counts[code], ...fetchName.get(index.rowids[latest[code]]) });
  }
  const byText = (a, b) => Buffer.compare(Buffer.from(a), Buffer.from(b));
  return top.sort((a, b) => b.contracts - a.contracts || byText(a.name, b.name) || byText(a.id, b.id)).slice(0, RANKING_SIZE);
}

function pageOf(index, hits, { sort, page }, today) {
  const start = (page - 1) * PAGE_SIZE;
  if (sort === "recent") return hits.subarray(start, start + PAGE_SIZE);
  // Current, eligible end dates first and soonest first; the rest stay recent first.
  const endFrom = bound(index.endDates, today);
  const keys = new Float64Array(hits.length);
  hits.forEach((at, i) => {
    keys[i] = (index.ends[at] >= endFrom ? index.ends[at] : LAST) * 2 ** 32 + at;
  });
  return [...keys.sort().subarray(start, start + PAGE_SIZE)].map((key) => key % 2 ** 32);
}

/** `filters` come validated from the endpoint; `publishedFrom` is "" for no limit. */
function queryIndex(db, index, filters, { publishedFrom, today }) {
  const hits = select(db, index, filters, { publishedFrom, today });
  const buyers = group(hits, index.buyer, index.buyerCodes.size);
  const suppliers = group(hits, index.supplier, index.supplierCodes.size);
  const endFrom = bound(index.endDates, today);
  const end90 = bound(index.endDates, addDays(today, 90), true);
  let valued = 0;
  let ending90 = 0;
  for (const at of hits) {
    valued += index.valued[at];
    if (index.ends[at] >= endFrom && index.ends[at] < end90) ending90 += 1;
  }
  const record = db.prepare("SELECT id, substr(object,1,2000) object, substr(buyer_name,1,300) buyer_name, buyer_id, uf, substr(city,1,100) city, substr(supplier_name,1,300) supplier_name, supplier_id, value_cents, published_at, starts_at, ends_at, source_updated_at, substr(source_url,1,300) source_url FROM contracts WHERE rowid = ?");
  record.setReadBigInts(true);
  return {
    summary: { contracts: hits.length, buyers: buyers.distinct, suppliers: suppliers.distinct, valued_contracts: valued, ending_90: ending90 },
    buyers: ranking(index, buyers, db.prepare("SELECT buyer_id id, buyer_name name, uf FROM contracts WHERE rowid = ?")),
    suppliers: ranking(index, suppliers, db.prepare("SELECT supplier_id id, supplier_name name FROM contracts WHERE rowid = ?")),
    records: [...pageOf(index, hits, filters, today)].map((at) => record.get(index.rowids[at])),
  };
}

module.exports = { buildIndex, queryIndex, PAGE_SIZE };
