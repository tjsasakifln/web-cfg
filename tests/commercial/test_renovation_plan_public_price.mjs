// Preço público do plano de reforma (decisão do fundador de 29/11/2026).
// Exibição de 29/11/2026; checkout da unidade-base autorizado em 30/12/2026. Margem validada continua separada.
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const read = (rel) => fs.readFileSync(path.join(root, rel), "utf8");
const json = (rel) => JSON.parse(read(rel));

const record = json("data/commercial/renovation-plan-public-price.v1.json");
const catalog = json("data/offers/multivertical/catalog.v2.json");
const registry = json("data/organic/public-family-registry.json");
const credentials = json("data/site/credential-registry.json");
const html = read("conteudos/laudo-de-reforma/index.html");
const main = html.slice(html.indexOf("<main"), html.indexOf("</main>"));
const text = main.replace(/<[^>]+>/g, " ").replace(/\s+/g, " ");

// Estados separados: exibir não é vender nem validar margem.
assert.equal(record.price_gate_state, "PUBLICATION_AUTHORIZED");
assert.equal(record.public_display_authorized, true);
assert.equal(record.checkout_authorized, true);
assert.equal(record.buyable, true);
const button = json("data/commercial/button-offers.v1.json").offers.find((o) => o.id === "plano-de-reforma");
assert.equal(button.options[0].amountCents, record.published_price.amount_cents);
assert.equal(button.options[1].amountCents, record.published_price.amount_cents * 1.5);
assert.ok(html.includes('href="/contratar/plano-de-reforma/"'));
assert.equal(record.margin_validated, false);
assert.ok(record.capabilities.includes("checkout"));
assert.equal(record.founder_decision.decided_at, "2026-11-29");
assert.equal(record.founder_decision.quote_pt_br, "preço na mediana dos concorrentes");

// A mediana declarada corresponde aos valores observados.
const values = [...record.benchmark.observed_entry_values_cents].sort((a, b) => a - b);
assert.equal(values.length % 2, 1);
assert.equal(values[(values.length - 1) / 2], record.benchmark.median_cents);
assert.equal(record.published_price.amount_cents, record.benchmark.median_cents);

// "A partir de" só com unidade-base e adicionais na mesma tela.
assert.ok(text.includes("Plano de reforma de uma unidade: a partir de R$ 250."));
assert.ok(text.includes("A unidade-base é um apartamento ou sala"));
assert.ok(text.includes("A taxa de registro da ART segue a tabela do sistema Confea/Crea e é paga à parte."));
for (const addition of record.published_price.additions_pt_br) {
  assert.ok(text.includes(addition), addition);
}
assert.ok(text.includes(record.published_price.proposal_condition_pt_br));

// Nenhuma marcação de oferta compravel.
assert.ok(!/"price"\s*:|"priceCurrency"\s*:|itemprop=["']price["']/i.test(html));
assert.ok(!/checkout|comprar agora|pagar agora/i.test(text));

// Contato contextual direto com a rota canônica.
const wa = main.match(/href="(https:\/\/wa\.me\/5548988344559\?text=[^"]+)"/);
assert.ok(wa, "whatsapp link");
const waUrls = (new URL(wa[1].replace(/&amp;/g, "&")).searchParams.get("text") || "").match(/https?:\/\/[^\s]+/g) || [];
assert.ok(
  waUrls.some((value) => {
    const parsed = new URL(value.replace(/[.,;:!?)]+$/, ""));
    return parsed.origin === "https://confenge.com.br" && parsed.pathname === "/conteudos/laudo-de-reforma/";
  }),
  "whatsapp text carries the canonical route",
);

// Área de vistoria declarada pela decisão de capacidade.
assert.ok(text.includes("A vistoria presencial é feita no litoral catarinense, com agendamento."));
assert.ok(text.includes("Fora do litoral catarinense, a proposta confirma visita, logística e registro profissional antes do aceite técnico."));

// O catálogo modela sem publicar preço e já não retém a oferta por capacidade.
const offer = catalog.offers.find((o) => o.offer_id === record.offer_id);
assert.ok(offer);
assert.notEqual(offer.wave_class, "WITHHELD_CAPACITY");
assert.notEqual(offer.readiness, "CAPACITY_UNKNOWN");
assert.notEqual(offer.readiness, "PUBLISHABLE");
assert.equal(offer.price_model.public_amount_cents, null);
assert.equal(offer.inspection_field_rule.field_area, "litoral catarinense");
assert.ok(offer.founder_decisions.some((d) => d.decision_id === record.founder_decision.decision_id));

// A rota com preço é declarada como oferta precificada.
const family = registry.families.find((f) => (f.match?.routes || []).includes(record.route));
assert.equal(family?.profile, "priced_offer");

// CREA: redação permitida e superfície declarada; número fora da projeção.
const crea = credentials.claims.find((c) => c.id === "person-crea-active");
assert.ok(crea.projection_surfaces.includes(record.route));
assert.ok(text.includes("com registro profissional ativo no CREA"));
assert.ok(!text.includes("166954"));

console.log("renovation-plan-public-price: ok");
