/**
 * Entrada por origem: o agregador classifica o host de origem do page_view em
 * canal finito, por página. Distingue o canal (Google, YouTube...), nunca um
 * vídeo ou uma busca; sem referrer é "unknown", e navegação interna fica fora.
 */
import assert from "assert/strict";
import path from "path";
import { createRequire } from "module";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, "../..");
const require = createRequire(import.meta.url);
const agg = require(path.join(root, "netlify/functions/lib/analytics-agg.cjs"));

const PAGE = "/medicoes-glosas-obras-publicas/";
let n = 0;
const view = (referrer_host, page = PAGE) => ({
  event: "page_view",
  path: page,
  ts: "2026-12-12T10:00:00Z",
  props: { event_id: `pv-${(n += 1)}`, page_path: page, ...(referrer_host === undefined ? {} : { referrer_host }) },
});

assert.equal(agg.entryChannelOf("www.google.com.br"), "google");
assert.equal(agg.entryChannelOf("www.google.com"), "google");
assert.equal(agg.entryChannelOf("www.youtube.com"), "youtube");
assert.equal(agg.entryChannelOf("m.youtube.com"), "youtube");
assert.equal(agg.entryChannelOf("youtu.be"), "youtube");
assert.equal(agg.entryChannelOf("www.bing.com"), "other_search");
assert.equal(agg.entryChannelOf("l.instagram.com"), "social");
assert.equal(agg.entryChannelOf("web.whatsapp.com"), "whatsapp");
assert.equal(agg.entryChannelOf("confenge.com.br"), "internal");
assert.equal(agg.entryChannelOf(""), "unknown");
assert.equal(agg.entryChannelOf("notgoogle.example"), "other_referral");
assert.equal(agg.entryChannelOf("com.google.android.googlequicksearchbox"), "google", "app do Google no Android");
assert.equal(agg.entryChannelOf("google.evil.example"), "other_referral", "host que só contém google não é busca");

const result = agg.aggregateEvents([
  view("www.google.com.br"),
  view("www.google.com"),
  view("www.youtube.com"),
  view(""),
  view(undefined),
  view("confenge.com.br"),
  { ...view("www.google.com.br"), props: { ...view("x").props, event_id: "pv-1" } },
  view("www.bing.com", "/cad/"),
]);

const block = result.entries_by_source;
assert.equal(block.measurement, "page_view_with_external_or_missing_referrer_by_channel");
assert.ok(block.channels.includes("unknown") && !block.channels.includes("internal"));
const row = block.rows.find((r) => r.path === PAGE);
assert.ok(row, "a página tem linha própria");
assert.equal(row.entries, 5, "navegação interna e event_id repetido não contam");
assert.equal(row.google, 2);
assert.equal(row.youtube, 1);
assert.equal(row.unknown, 2, "sem referrer é desconhecido, não zero nem direto");
assert.equal(block.rows.find((r) => r.path === "/cad/").other_search, 1);
for (const r of block.rows) {
  for (const key of Object.keys(r)) {
    assert.ok(["path", "entries", ...block.channels].includes(key), `campo inesperado ${key}`);
  }
}
console.log("entries_by_source OK");
