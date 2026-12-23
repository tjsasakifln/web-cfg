"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { DatabaseSync } = require("node:sqlite");
const { buildIndex, queryIndex, PAGE_SIZE } = require("../../netlify/functions/lib/market-radar-index.cjs");
const { monthsAgo } = require("../../netlify/functions/lib/market-radar-dates.cjs");

const TODAY = "2027-01-01";
const id = (prefix, n) => `${prefix}${n.toString(16).padStart(23, "0")}`;
function day(offset) {
  const date = new Date(`${TODAY}T00:00:00Z`);
  date.setUTCDate(date.getUTCDate() + offset);
  return date.toISOString().slice(0, 10);
}
// Fixed seed: a failure must be reproducible.
function random(seed) {
  return (limit) => { seed = (Math.imul(seed, 1103515245) + 12345) & 0x7fffffff; return (seed >>> 8) % limit; };
}

/** Same tables and indexes as the producer's snapshot (extra-cli, market_radar.py). */
function database(rows) {
  const db = new DatabaseSync(":memory:");
  db.exec(`
    CREATE TABLE contracts(rowid INTEGER PRIMARY KEY, id TEXT NOT NULL UNIQUE, object TEXT NOT NULL, buyer_id TEXT NOT NULL, buyer_name TEXT NOT NULL, uf TEXT, city TEXT, supplier_id TEXT NOT NULL, supplier_name TEXT NOT NULL, value_cents INTEGER, published_at TEXT NOT NULL, starts_at TEXT, ends_at TEXT, source_updated_at TEXT, source_url TEXT NOT NULL, expiry_eligible INTEGER NOT NULL);
    CREATE INDEX contracts_published_idx ON contracts(published_at DESC, id);
    CREATE INDEX contracts_uf_published_idx ON contracts(uf, published_at DESC, id);
    CREATE INDEX contracts_buyer_idx ON contracts(buyer_id, published_at DESC, id);
    CREATE INDEX contracts_supplier_idx ON contracts(supplier_id, published_at DESC, id);
    CREATE INDEX contracts_expiry_idx ON contracts(expiry_eligible, ends_at, id);
    CREATE INDEX contracts_value_idx ON contracts(value_cents DESC, id);
    CREATE VIRTUAL TABLE contract_search USING fts5(object, content='contracts', content_rowid='rowid', tokenize='unicode61 remove_diacritics 2');
  `);
  const insert = db.prepare("INSERT INTO contracts VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)");
  for (const r of rows) insert.run(r.rowid, r.id, r.object, r.buyer, r.buyerName, r.uf, "Cidade", r.supplier, r.supplierName, r.value, r.published, null, r.ends, null, "https://pncp.gov.br/", r.eligible);
  db.exec("INSERT INTO contract_search(contract_search) VALUES('rebuild'); ANALYZE;");
  return db;
}

function sample(count) {
  const next = random(20270101);
  const words = ["limpeza predial", "vigilância armada", "transporte escolar", "obra de creche"];
  return Array.from({ length: count }, (_, i) => {
    const buyer = next(40);
    const supplier = next(90);
    return {
      rowid: i * 2 + 1, id: id("c", next(1e6) * 1000 + i), object: `Serviços de ${words[next(4)]} ${i}`,
      buyer: id("b", buyer), buyerName: `Órgão ${buyer % 13} ${next(3)}`, uf: ["SC", "SP", null][next(3)],
      supplier: id("d", supplier), supplierName: `Fornecedor ${supplier % 31} ${next(3)}`,
      value: next(9) ? next(1e6) : null, published: day(-next(760)), ends: next(12) ? day(next(420) - 200) : null, eligible: next(5) ? 1 : 0,
    };
  });
}

/** Plain SQL reading of the same question: slow on the real base, exact here. */
function reference(db, filters, publishedFrom) {
  const clauses = ["1=1"];
  const values = {};
  const add = (sql, name, value) => { clauses.push(sql); values[name] = value; };
  if (filters.q) add("rowid IN (SELECT rowid FROM contract_search WHERE contract_search MATCH $match)", "$match", filters.match);
  if (filters.uf) add("uf=$uf", "$uf", filters.uf);
  if (publishedFrom) add("published_at>=$from", "$from", publishedFrom);
  if (filters.buyer) add("buyer_id=$buyer", "$buyer", filters.buyer);
  if (filters.supplier) add("supplier_id=$supplier", "$supplier", filters.supplier);
  if (filters.ending !== "all") clauses.push(`expiry_eligible=1 AND ends_at>='${TODAY}' AND ends_at<=date('${TODAY}','+${filters.ending} days')`);
  const from = `FROM contracts WHERE ${clauses.join(" AND ")}`;
  const order = filters.sort === "recent" ? "published_at DESC, id"
    : `CASE WHEN expiry_eligible=1 AND ends_at>='${TODAY}' THEN 0 ELSE 1 END, CASE WHEN expiry_eligible=1 AND ends_at>='${TODAY}' THEN ends_at END, published_at DESC, id`;
  const rank = (kind) => db.prepare(`SELECT id,name,contracts FROM (SELECT ${kind}_id id, ${kind}_name name, COUNT(*) OVER (PARTITION BY ${kind}_id) contracts, ROW_NUMBER() OVER (PARTITION BY ${kind}_id ORDER BY published_at DESC, id) n ${from}) WHERE n=1 ORDER BY contracts DESC, name, id LIMIT 10`).all(values).map((row) => ({ ...row }));
  return {
    summary: { ...db.prepare(`SELECT COUNT(*) contracts, COUNT(DISTINCT buyer_id) buyers, COUNT(DISTINCT supplier_id) suppliers, COUNT(value_cents) valued_contracts, COALESCE(SUM(expiry_eligible=1 AND ends_at>='${TODAY}' AND ends_at<=date('${TODAY}','+90 days')),0) ending_90 ${from}`).get(values) },
    buyers: rank("buyer"), suppliers: rank("supplier"),
    records: db.prepare(`SELECT id ${from} ORDER BY ${order} LIMIT ${PAGE_SIZE} OFFSET ${(filters.page - 1) * PAGE_SIZE}`).all(values).map((row) => row.id),
  };
}

const base = { q: "", match: "", uf: "", months: "24", ending: "all", sort: "recent", page: 1, buyer: "", supplier: "" };

test("every filter, ranking, order and page equals the SQL reading of the snapshot", async () => {
  const db = database(sample(3000));
  const index = await buildIndex(db, 3000);
  let compared = 0;
  for (const q of ["", "limpeza", "inexistente"]) for (const uf of ["", "SC", "RR"]) for (const ending of ["all", "90", "180"])
    for (const sort of ["recent", "ending"]) for (const months of ["3", "24", "all"]) for (const page of [1, 3])
      for (const entity of [{}, { buyer: id("b", 7) }, { supplier: id("d", 5) }, { buyer: id("f", 1) }]) {
        const filters = { ...base, q, match: q && `"${q}"*`, uf, ending, sort, months, page, ...entity };
        const publishedFrom = months === "all" ? "" : monthsAgo(TODAY, Number(months));
        const found = queryIndex(db, index, filters, { publishedFrom, today: TODAY });
        const plain = (rows) => rows.map(({ id: key, name, contracts }) => ({ id: key, name, contracts }));
        assert.deepEqual({ summary: found.summary, buyers: plain(found.buyers), suppliers: plain(found.suppliers), records: found.records.map((row) => row.id) },
          reference(db, filters, publishedFrom), JSON.stringify(filters));
        compared += 1;
      }
  assert.equal(compared, 1296);
  db.close();
});

test("90 and 180 days include today and the last day, soonest first, eligible only", async () => {
  const ends = [[-1, 1], [0, 1], [90, 1], [91, 1], [180, 1], [181, 1], [5, 0]];
  const db = database(ends.map(([offset, eligible], i) => ({
    rowid: i + 1, id: id("c", i), object: "Serviços de limpeza", buyer: id("b", 1), buyerName: "Órgão", uf: "SC", supplier: id("d", 1), supplierName: "Fornecedor",
    value: 1, published: day(-i), ends: day(offset), eligible,
  })));
  const index = await buildIndex(db, ends.length);
  const dates = (ending) => queryIndex(db, index, { ...base, ending, sort: "ending" }, { publishedFrom: "", today: TODAY }).records.map((row) => row.ends_at);
  assert.deepEqual(dates("90"), [day(0), day(90)]);
  assert.deepEqual(dates("180"), [day(0), day(90), day(91), day(180)]);
  assert.deepEqual(dates("all"), [day(0), day(90), day(91), day(180), day(181), day(-1), day(5)]);
  db.close();
});

test("a record count that differs from the table is refused", async () => {
  const db = database(sample(20));
  await assert.rejects(buildIndex(db, 19), { code: "snapshot_invalid" });
  await assert.rejects(buildIndex(db, 21), { code: "snapshot_invalid" });
  db.close();
});

test("load and broad queries never walk the wide table (503 of 2026-12-23)", async () => {
  const db = database(sample(500));
  const seen = new Set();
  const spy = { prepare: (sql) => { seen.add(sql); return db.prepare(sql); } };
  const index = await buildIndex(spy, 500);
  queryIndex(spy, index, { ...base, ending: "90", sort: "ending" }, { publishedFrom: monthsAgo(TODAY, 24), today: TODAY });
  assert.ok(seen.size >= 10);
  for (const sql of seen) {
    for (const { detail } of db.prepare(`EXPLAIN QUERY PLAN ${sql}`).all()) {
      if (/\b(SCAN|SEARCH) contracts\b/.test(detail)) assert.match(detail, /COVERING INDEX|INTEGER PRIMARY KEY|SEARCH contracts$/, `${sql}: ${detail}`);
    }
  }
  // The producer proves integrity before it publishes the digest that the worker checks.
  const worker = fs.readFileSync(path.join(__dirname, "../../netlify/functions/lib/market-radar-worker.cjs"), "utf8");
  assert.doesNotMatch(worker, /["'`]PRAGMA (quick|integrity)_check/);
  assert.match(worker, /await sha256\(file\) !== pointer\.sha256/);
  db.close();
});
