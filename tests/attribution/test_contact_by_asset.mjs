/**
 * Clique de contato e contato recebido ficam separados por ativo comercial.
 * Cobre a oferta de avaliação de imóvel urbano: o botão de WhatsApp leva o
 * offer_id e o asset_id, e o agregador nunca promove o clique a contato.
 */
import assert from "assert/strict";
import fs from "fs";
import path from "path";
import { createRequire } from "module";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, "../..");
const require = createRequire(import.meta.url);
const agg = require(path.join(root, "netlify/functions/lib/analytics-agg.cjs"));

const ASSET = "urban_property_valuation";
const at = (event, minute, props) => ({
  event,
  path: "/avaliacao-imoveis-urbanos/",
  ts: `2026-12-11T10:${String(minute).padStart(2, "0")}:00Z`,
  props: { event_id: `t-${event}-${minute}`, ...props },
});

const result = agg.aggregateEvents([
  at("whatsapp_click", 1, { asset_id: ASSET, offer_id: ASSET, destination_type: "whatsapp", correlation_id: "CFG-WA-00000001" }),
  at("whatsapp_click", 2, { asset_id: ASSET, offer_id: ASSET, destination_type: "whatsapp", correlation_id: "CFG-WA-00000002" }),
  at("whatsapp_click", 2, { asset_id: ASSET, offer_id: ASSET, destination_type: "whatsapp", correlation_id: "CFG-WA-00000002" }),
  at("email_click", 3, { asset_id: ASSET, destination_type: "email" }),
  at("outbound_click", 4, { asset_id: ASSET, destination_type: "tel" }),
  at("cta_click", 5, { asset_id: ASSET, destination_type: "form" }),
  at("cta_click", 6, { asset_id: ASSET, destination_type: "route" }),
  at("lead_persisted", 7, { asset_id: ASSET }),
  at("whatsapp_click", 8, { destination_type: "whatsapp" }),
]);

const split = result.contact_by_asset;
assert.equal(split.measurement, "contact_click_is_not_contact_received");
assert.equal(split.rows.length, 1, "eventos sem asset_id não criam linha");
const row = split.rows[0];
assert.equal(row.asset_id, ASSET);
assert.deepEqual(row.contact_clicks, { whatsapp: 2, email: 1, tel: 1, form: 1 }, "event_id repetido conta uma vez; rota não é contato");
assert.equal(row.contact_clicks_total, 5);
assert.deepEqual(row.contacts_received, { form: 1, whatsapp: "UNKNOWN" }, "clique de WhatsApp nunca vira contato recebido");

// A página publicada liga os dois botões de WhatsApp à oferta autorizada.
const html = fs.readFileSync(path.join(root, "avaliacao-imoveis-urbanos/index.html"), "utf8");
const offer = JSON.parse(fs.readFileSync(path.join(root, "data/commercial/urban-property-valuation-public-price.v1.json"), "utf8"));
const whatsapp = html.match(/<a\b[^>]*href="https:\/\/wa\.me\/[^"]*"[^>]*>/g) || [];
assert.ok(whatsapp.length >= 2, "hero e seção de contato têm WhatsApp");
for (const anchor of whatsapp) {
  assert.match(anchor, new RegExp(`data-offer-id="${offer.offer_id}"`), anchor);
  assert.match(anchor, /data-next-action-id="confirmar_agenda_whatsapp"/, anchor);
  assert.match(anchor, new RegExp(`data-asset-id="${ASSET}"`), anchor);
}

console.log("test_contact_by_asset: ok");
