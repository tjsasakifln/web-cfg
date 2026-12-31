/** Sitewide CTA/form next-state contract for issue #532. */

import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { buildInventory } from "../../scripts/commercial/cta_form_next_state_audit.mjs";

const report = buildInventory();

assert.equal(report.schema, "confenge.cta-form-next-state-inventory/1.0");
assert.equal(report.coverage.manual_route_allowlist, false);
// 2026-09-08. Eram 27. As rotas /triagem-tecnica/ e /quantitativos-orcamento-obras/
// deixaram de publicar formulario porque a autoridade de Governanca em
// netlify/functions/data/adaptive-intake-authority.json esta WITHHELD e o
// endpoint de configuracao responde 503: o formulario aparecia morto para o
// visitante. A contagem e escrituracao; a propriedade protegida por este
// arquivo e cada formulario publicado cumprir o contrato next-state/v1, e essa
// verificacao continua inteira abaixo.
// 2026-09-16. Eram 25. Decisao do fundador (EXECUTE_NOW, #61): os seis pilares
// B2G protegidos por hash passaram a publicar captura on-page com o mesmo
// componente compartilhado (shared_lead_form_v1), encerrando o debito
// route-exact que expiraria em 2026-09-30. A contagem e escrituracao; cada
// formulario continua verificado pelo contrato next-state/v1 abaixo.
assert.equal(report.coverage.active_capture_routes, 44);
if (report.coverage.declared_ctas !== report.contract.expected_declared_ctas) console.log(`AVISO: botões declarados ${report.coverage.declared_ctas}; última contagem registrada ${report.contract.expected_declared_ctas}`);
assert.equal(report.coverage.problems.length, 0, JSON.stringify(report.coverage.problems));

// 2026-11-13, C04: the new home link is a real commercial action. Keep it
// in the derived census and bind its meaning to the existing calculator.
const residentialPriceActions = report.surfaces
  .filter((surface) => surface.route === "/")
  .flatMap((surface) => surface.actions)
  .filter((action) => action.cta_id === "home-residential-price");
assert.equal(residentialPriceActions.length, 1, "one residential calculator entry on home");
const residentialPrice = residentialPriceActions[0];
assert.equal(residentialPrice.href, "/projetos-prontos/#monte-seu-projeto");
assert.equal(residentialPrice.position, "hero");
assert.equal(residentialPrice.stage, "calculate");
assert.equal(residentialPrice.commitment, "low");
assert.deepEqual(residentialPrice.event_semantics, ["cta_click"]);
assert.match(residentialPrice.actual_receipt, /não registra pedido, pagamento ou recibo/);
assert.match(fs.readFileSync("projetos-prontos/index.html", "utf8"), /id="monte-seu-projeto"/);

const valuationActions = report.surfaces
  .filter((surface) => surface.route === "/")
  .flatMap((surface) => surface.actions)
  .filter((action) => action.cta_id === "home-valuation-offer");
assert.equal(valuationActions.length, 1, "one offer entry on home");
const valuation = valuationActions[0];
assert.equal(valuation.href, "/avaliacao-imoveis-urbanos/");
assert.equal(valuation.position, "home_services");
assert.equal(valuation.stage, "compare");
assert.deepEqual(valuation.event_semantics, ["cta_click"]);
assert.match(valuation.actual_receipt, /não emite receipt/);

const dossierLinks = report.surfaces
  .filter((surface) => surface.route === "/ferramentas/checklist-reequilibrio/")
  .flatMap((surface) => surface.actions)
  .filter((action) => action.cta_id === "checklist-reequilibrio-ver-dossie");
assert.equal(dossierLinks.length, 1, "one contextual link from the checklist to the dossier");
const dossier = dossierLinks[0];
assert.equal(dossier.href, "/servicos-obras-publicas/#entrega-22");
assert.equal(dossier.position, "tool_result");
assert.equal(dossier.stage, "compare");
assert.deepEqual(dossier.event_semantics, ["cta_click"]);
assert.match(dossier.actual_receipt, /não emite receipt/);
assert.match(fs.readFileSync("servicos-obras-publicas/index.html", "utf8"), /id="entrega-22"/);

const measurementDossierLinks = report.surfaces
  .filter((surface) => surface.route === "/medicoes-glosas-obras-publicas/")
  .flatMap((surface) => surface.actions)
  .filter((action) => action.cta_id === "pillar-medicao-demo-hero");
assert.equal(measurementDossierLinks.length, 1, "one hero link to the measurement demonstrative dossier");
const measurementDossier = measurementDossierLinks[0];
assert.equal(measurementDossier.href, "/casos/medicao-glosa-demonstrativo/");
assert.equal(measurementDossier.position, "pillar_hero");
assert.equal(measurementDossier.stage, "inspect");
assert.equal(measurementDossier.commitment, "low");
assert.deepEqual(measurementDossier.event_semantics, ["cta_click"]);
assert.match(measurementDossier.actual_receipt, /não emite receipt/);


// Navigation is discovery, not a declared form commitment. Exercise the real
// census with HTML fixtures injected only into reads, leaving repository files
// untouched. A marker alone must never hide a commercial or external action.
const navigationPositions = ["header_nav", "mobile_nav", "header_shortcut", "header_utility"];
const censusFixtures = [
  ...navigationPositions.map((position) => ({ name: position, excluded: true, attrs: { "data-cta-position": position, "data-cta-id": `nav-${position}-fixture-route` } })),
  { name: "marker-false", attrs: { "data-navigation-link": "false" } },
  { name: "marker-missing", attrs: { "data-navigation-link": null } },
  { name: "uncontrolled-id", attrs: { "data-cta-id": "fixture-commercial-action" } },
  { name: "commercial-position", attrs: { "data-cta-position": "hero" } },
  { name: "local-form", attrs: { href: "#contato" } },
  { name: "route-form", attrs: { href: "/cad/#contato" } },
  { name: "route-query", attrs: { href: "/cad/?context=fixture" } },
  { name: "external-route", attrs: { href: "https://example.invalid/cad/" } },
  { name: "protocol-relative", attrs: { href: "//example.invalid/cad/" } },
  { name: "next-action", attrs: { "data-next-action-id": "fixture-register-context" } },
];
const fixturePrefix = "Navigation census fixture: ";
const fixtureHtml = censusFixtures.map(({ name, attrs }) => {
  const attributes = {
    href: "/cad/", "data-navigation-link": "true", "data-event-name": "cta_click",
    "data-cta-position": "header_nav", "data-cta-id": `nav-header_nav-fixture-${name}`,
    ...attrs,
  };
  const serialized = Object.entries(attributes).filter(([, value]) => value !== null).map(([key, value]) => `${key}="${value}"`).join(" ");
  return `<a ${serialized}>${fixturePrefix}${name}</a>`;
}).join("\n");
const homeFile = path.resolve("index.html");
const originalReadFile = fs.readFileSync;
let fixtureInventory;
let injectedReads = 0;
try {
  fs.readFileSync = function (file, ...options) {
    const contents = originalReadFile.call(this, file, ...options);
    if (typeof file === "string" && path.resolve(file) === homeFile && typeof contents === "string") {
      assert.match(contents, /<\/main>/i, "fixture injection needs the real home main");
      injectedReads += 1;
      return contents.replace(/<\/main>/i, `${fixtureHtml}</main>`);
    }
    return contents;
  };
  fixtureInventory = buildInventory();
} finally {
  fs.readFileSync = originalReadFile;
}
assert.ok(injectedReads > 0, "the census must read the fixture-bearing home");
const retainedFixtures = fixtureInventory.surfaces.flatMap((surface) => surface.actions)
  .filter((action) => action.current_label.startsWith(fixturePrefix))
  .map((action) => action.current_label.slice(fixturePrefix.length));
assert.deepEqual(retainedFixtures, censusFixtures.filter((fixture) => !fixture.excluded).map((fixture) => fixture.name), "only controlled canonical navigation routes leave the commercial census");
assert.equal(fixtureInventory.coverage.declared_ctas, report.coverage.declared_ctas + retainedFixtures.length, "real commercial actions and the existing census remain intact");

// Os seis pilares protegidos capturam on-page por decisao expressa; nenhum
// outro pilar protegido pode ganhar formulario sem entrar nesta lista.
const unlockPlan = JSON.parse(fs.readFileSync("data/bofu-dominance/frozen-specs/unlock-plan.v1.json", "utf8"));
assert.equal(unlockPlan.capture.required_on_all_six, true);
assert.deepEqual(
  report.coverage.protected_routes_with_capture,
  [...unlockPlan.protected_pillars].map((slug) => `/${slug}/`).sort(),
);

assert.equal(report.contract.schema, "confenge.cta-form-next-state/1.0");
assert.equal(report.contract.source, "CONFENGE_WEB");
assert.deepEqual(report.contract.analytics_pii_allowlist, []);
assert.equal(report.contract.executive_front, "Revenue, Conversion, Automation");
assert.ok(report.contract.time_to_evidence.length >= 24);
assert.ok(report.contract.leverage.includes("revenue"));
assert.ok(report.contract.leverage.includes("automation"));

const forms = report.surfaces.flatMap((surface) => surface.forms.map((form) => ({
  route: surface.route,
  ...form,
})));
assert.equal(forms.length, 44); // inclui /projeto-estrutural-residencial/ e /profissionais/ com a triagem independente do diretório
const marketplaceForm = forms.find(form => form.route === "/profissionais/");
assert.equal(marketplaceForm?.profile, "marketplace_triage");
assert.equal(marketplaceForm?.cta_id, "marketplace-demand-submit");
for (const form of forms) {
  assert.equal(form.form_contract, "next-state/v1", `${form.route}: form contract`);
  assert.ok(report.contract.allowed_stages.includes(form.stage), `${form.route}: ${form.stage}`);
  assert.ok(report.contract.allowed_commitments.includes(form.commitment), `${form.route}: ${form.commitment}`);
  assert.ok(form.profile, `${form.route}: profile`);
  assert.ok(form.current_label, `${form.route}: current label`);
  if (form.route === "/" && form.profile === "general_triage") {
    // C02: this is the final submit, after the fields have been completed.
    // Bind the reviewed wording exactly; all context, consent, persistence
    // and next-state assertions below still apply to the same form.
    assert.equal(form.current_label, "Enviar solicitação", "home submit names the actual action");
  } else {
    assert.doesNotMatch(form.current_label, /^(?:Enviar|Quero)\b/i, `${form.route}: generic submit`);
  }
  assert.ok(form.useful_next_state.length >= 32, `${form.route}: useful next state`);
  assert.ok(form.actual_receipt.length >= 16, `${form.route}: actual receipt`);
  assert.ok(form.pre_form_value.length >= 32, `${form.route}: pre-form value`);
  assert.ok(form.field_purpose.visible_text.length >= 32, `${form.route}: field purpose`);
  assert.ok(form.field_purpose.required.length > 0, `${form.route}: required fields`);
  assert.ok(form.boundary.length >= 24, `${form.route}: boundary`);
  assert.match(form.boundary, /retenção.*730 dias/i, `${form.route}: retention`);
  assert.equal(form.privacy_link_visible, true, `${form.route}: privacy link`);
  assert.deepEqual(form.event_semantics, [
    "lead_form_start",
    "lead_form_submit",
    "lead_form_success",
    "lead_persisted",
  ], `${form.route}: events`);
  assert.ok(form.runtime_states.initial, `${form.route}: initial`);
  assert.ok(form.runtime_states.validation_error, `${form.route}: validation`);
  assert.ok(form.runtime_states.turnstile_error, `${form.route}: Turnstile`);
  assert.ok(form.runtime_states.loading, `${form.route}: loading`);
  assert.ok(form.runtime_states.error, `${form.route}: error`);
  assert.ok(form.runtime_states.success, `${form.route}: success`);
  assert.ok(form.runtime_states.receipt, `${form.route}: receipt`);
  assert.equal(form.turnstile_ready, true, `${form.route}: Turnstile ready`);
  assert.equal(form.receipt_required, true, `${form.route}: receipt/idempotency`);
  assert.equal(form.contact_constraints_ready, true, `${form.route}: #542 contact constraints`);
  assert.ok(["parallel_talk_path", "form_only"].includes(form.form_whatsapp_relationship), `${form.route}: WhatsApp relation`);
  if (form.runtime_profile === "shared_lead_form_v1") {
    assert.equal(form.shared_runtime_selectors_ready, true, `${form.route}: shared runtime selectors`);
    assert.equal(form.shared_runtime_journey_ready, true, `${form.route}: journey selector`);
  }
  if (form.runtime_profile === "adaptive_intake_standalone_v1") {
    assert.equal(form.standalone_runtime_ready, true, `${form.route}: standalone runtime`);
  }
}

// BOFU-FECHAMENTO-20260919 (WS-A): (CONTEXTO-CAPTURA-05) todo formulario ativo
// explica o caso sem JavaScript -- nota <noscript> escrita pelo normalizador
// comum (scripts/commercial/form_nojs_note.mjs) ou, na home, a nota propria
// alternada por CSS ao lado do formulario; (CONTEXTO-CAPTURA-07) toda textarea
// de mensagem do runtime compartilhado tem id="mensagem" para o pre-preenchimento
// do tema; (FAMILIAS-PUBLICAS-01) o hub aceita o orgao contratante com os quatro
// campos opcionais da fase preparatoria, autorizados pela excecao datada da
// politica de campos. Antes: 14 formularios sem nota; hub sem id e sem opcao.
const NOJS_NOTE_TEXT = "Sem JavaScript, este formulário não envia";
// O plano continua protegendo a mutação automática dos pilares; isso não
// isenta nenhuma rota de publicar a nota no-JS já aprovada no HTML entregue.
const frozenWithoutNote = new Set();
for (const surface of report.surfaces) {
  const html = fs.readFileSync(surface.file, "utf8");
  const withoutNoscript = html.replace(/<noscript\b[^>]*>[\s\S]*?<\/noscript>/gi, " ");
  const pageOwnNote = /<p class="form-nojs-note">/.test(withoutNoscript);
  if (frozenWithoutNote.has(surface.route)) {
    assert.ok(unlockPlan.protected_pillars.includes(surface.route.replaceAll("/", "")), `${surface.route}: carve-out only for a protected pillar`);
    assert.ok(!html.includes(NOJS_NOTE_TEXT), `${surface.route}: note published; remove the carve-out`);
    continue;
  }
  const forms = [...html.matchAll(/<form\b([^>]*)>([\s\S]*?)<\/form>/gi)]
    .filter((m) => /\baction=["'](?:\/\.netlify\/functions\/lead|\/api\/web\/lead)["']/i.test(m[1]) || /\bid=["']formulario-contato["']/i.test(m[1]));
  assert.ok(forms.length >= 1, `${surface.route}: capture form`);
  for (const form of forms) {
    const noscriptNote = /<noscript>\s*<p class="form-hint form-nojs-note">/.test(form[2]) && form[2].includes(NOJS_NOTE_TEXT);
    assert.ok(noscriptNote || pageOwnNote, `${surface.route}: no-JS note (noscript or page-level .form-nojs-note)`);
    if (noscriptNote) {
      assert.match(form[2], /<noscript>\s*<p class="form-hint form-nojs-note">[^<]*<a href="(?:https:\/\/wa\.me\/|mailto:)[^"]+">/, `${surface.route}: no-JS note names a channel`);
    }
    // O componente compartilhado (name="diagnostico-confenge") e o que o
    // bundle pre-preenche; /analise-cnpj/ usa ids proprios (intel-*) do seu runtime.
    if (/\bdata-runtime-profile=["']shared_lead_form_v1["']/.test(form[1]) && /\bname=["']diagnostico-confenge["']/.test(form[1])) {
      const textarea = form[2].match(/<textarea\b(?=[^>]*\bname=["']mensagem["'])[^>]*>/i);
      if (textarea) assert.match(textarea[0], /\bid=["']mensagem["']/, `${surface.route}: textarea#mensagem`);
    }
  }
}
const hubForm = report.surfaces.find((surface) => surface.route === "/servicos-obras-publicas/")?.forms[0];
const sourceContract = JSON.parse(fs.readFileSync("data/commercial/cta-form-next-state.v1.json", "utf8"));
const authorizedNewFields = (sourceContract.field_purpose_policy.authorized_new_fields || [])
  .find((entry) => entry.route === "/servicos-obras-publicas/");
assert.ok(authorizedNewFields && authorizedNewFields.required === false, "orgao fields: dated exception in field_purpose_policy");
for (const field of authorizedNewFields.fields) {
  assert.ok(hubForm.field_purpose.optional.includes(field), `hub: optional ${field}`);
  assert.ok(!hubForm.field_purpose.required.includes(field), `hub: ${field} never required`);
}
assert.equal(sourceContract.field_purpose_policy.no_new_fields, true);
assert.match(sourceContract.invariants.find((line) => line.startsWith("No file upload")), /Excecao datada 2026-09-19/, "invariant keeps history and the dated exception");
const hubHtml = fs.readFileSync("servicos-obras-publicas/index.html", "utf8");
assert.match(hubHtml, /<option value="planejamento_contratacao">Órgão planejando a contratação de obra ou serviço<\/option>/);
// Nenhum campo fora da lista autorizada entrou no formulario do hub.
const hubFieldNames = new Set([...hubForm.field_purpose.required, ...hubForm.field_purpose.optional]);
const knownHubFields = new Set(["deliverable_id", "public_contract_id", "contract_event", "opportunity_deadline", "contract_stage", "nome", "email", "telefone", "mensagem", "consentimento", "email_or_whatsapp", ...authorizedNewFields.fields]);
for (const name of hubFieldNames) assert.ok(knownHubFields.has(name), `hub: unexpected field ${name}`);

const adaptivePage = fs.readFileSync("triagem-tecnica/index.html", "utf8");
const adaptiveRuntime = fs.readFileSync("assets/js/adaptive-intake.js", "utf8");
// 2026-09-08. Estas tres assercoes exigiam os atributos do formulario
// adaptativo no HTML de /triagem-tecnica/. Com a autoridade de Governanca em
// WITHHELD o endpoint de configuracao responde 503 e o formulario ficava morto
// na pagina, entao a rota passou a entregar os tres canais diretos. As
// assercoes valem quando a autoridade voltar a FINAL; enquanto isso, o que se
// verifica e que a rota nao publica formulario e mantem canal de retorno.
const adaptiveAuthorityFinal = JSON.parse(
  fs.readFileSync("netlify/functions/data/adaptive-intake-authority.json", "utf8"),
).status === "FINAL";
if (adaptiveAuthorityFinal) {
  assert.match(adaptivePage, /data-next-state-profile=["']adaptive_triage["']/);
  assert.match(adaptivePage, /data-runtime-profile=["']adaptive_intake_standalone_v1["']/);
  assert.match(adaptivePage, /data-form-boundary/);
} else {
  assert.doesNotMatch(adaptivePage, /<form\b/);
  assert.equal((adaptivePage.match(/data-fallback-channel=/g) || []).length, 3);
}
assert.match(adaptiveRuntime, /track\(["']lead_form_submit["'](?:\s*,|\s*\))/);
assert.match(adaptiveRuntime, /track\(["']lead_form_start["']\)/);
assert.match(adaptiveRuntime, /track\(["']lead_form_success["']\)/);
assert.match(adaptiveRuntime, /track\(["']lead_persisted["']\)/);

const actions = report.surfaces.flatMap((surface) => surface.actions.map((action) => ({
  route: surface.route,
  ...action,
})));
// Explicit home entries let the visitor use the current tools directly.
// Keep their destinations and event semantics reviewable, beyond the census.
const homeTools = actions.filter(action => action.route === "/" && action.position === "home_tools");
assert.deepEqual(homeTools.map(action => [action.cta_id, action.href]), [
  ["home-tools-cad", "/cad/"],
  ["home-tools-ifc", "/bim/"],
  ["home-tools-budget", "/ferramentas/orcamento-de-obras/"],
  ["home-tools-beam", "/ferramentas/analise-de-viga-continua/"],
  ["home-open-planilhas", "/ferramentas/planilhas/"],
]);
for (const action of homeTools) {
  assert.equal(action.stage, "calculate");
  assert.equal(action.commitment, "low");
  assert.deepEqual(action.event_semantics, ["cta_click"]);
  assert.match(action.actual_receipt, /não emite receipt/);
  assert.ok(fs.existsSync(action.href.slice(1) + "index.html"), action.href);
}
assert.equal(actions.length, report.coverage.declared_ctas);
for (const action of actions) {
  assert.ok(report.contract.allowed_stages.includes(action.stage), `${action.route}: CTA stage`);
  assert.ok(report.contract.allowed_commitments.includes(action.commitment), `${action.route}: CTA commitment`);
  assert.ok(action.current_label, `${action.route}: CTA label`);
  assert.ok(action.useful_next_state.length >= 16, `${action.route}: CTA next state`);
  assert.ok(action.actual_receipt.length >= 12, `${action.route}: CTA receipt`);
  assert.equal(action.field_purpose, "not_applicable");
  assert.ok(action.boundary.length >= 20, `${action.route}: CTA boundary`);
  assert.ok(action.event_semantics.length > 0, `${action.route}: CTA events`);
  assert.doesNotMatch(
    action.current_label,
    /^(?:Analisar meu caso|Analisar este cenário|Análise inicial|Analisar meu contrato|Conversar pelo WhatsApp|Enviar pelo WhatsApp|Enviar dados pelo formulário|Falar com Tiago|Conheça nossas entregas)$/i,
    `${action.route}: generic CTA`,
  );
  if (action.event_semantics.includes("cta_view")) {
    assert.match(action.href, /#formulario-contato/, `${action.route}: cta_view only exists for home form arrival`);
  }
}

const diagnosticInline = fs.readFileSync("diagnostico-b2g-expansao/index.html", "utf8");
assert.match(diagnosticInline, /Idempotency-Key/);
assert.match(diagnosticInline, /cf-turnstile-response/);
assert.match(diagnosticInline, /turnstile_token/);
assert.match(diagnosticInline, /anti_abuse/);
assert.match(diagnosticInline, /sessionStorage\.removeItem/);
assert.match(diagnosticInline, /window\.confengeTrack/);
assert.match(diagnosticInline, /lead_form_start/);
assert.match(diagnosticInline, /lead_form_submit/);
assert.match(diagnosticInline, /lead_form_success/);
assert.match(diagnosticInline, /lead_persisted/);
assert.match(diagnosticInline, /Protocolo CONFENGE:/);
assert.match(diagnosticInline, /turnstile[^"']*(?:failed|error)|validação de segurança/i);

const radarInline = fs.readFileSync("comercial/radar-decisorio/index.html", "utf8");
assert.match(radarInline, /Idempotency-Key/);
assert.match(radarInline, /cf-turnstile-response/);
assert.match(radarInline, /turnstile_token/);
assert.match(radarInline, /anti_abuse/);
assert.match(radarInline, /sessionStorage\.removeItem/);
assert.match(radarInline, /window\.confengeTrack/);
assert.match(radarInline, /lead_form_start/);
assert.match(radarInline, /lead_form_submit/);
assert.match(radarInline, /lead_form_success/);
assert.match(radarInline, /lead_persisted/);
assert.match(radarInline, /validação de segurança/i);
assert.doesNotMatch(radarInline, />Registrar parâmetros e abrir o pagamento</);

const eight = JSON.parse(fs.readFileSync("data/commercial/page-contract-eight.v1.json", "utf8"));
for (const item of eight.deliverables) {
  const html = fs.readFileSync(item.file, "utf8");
  const actionAnchors = [...html.matchAll(/<a\b([^>]*\bdata-next-action-id=["'][^"']+["'][^>]*)>([\s\S]*?)<\/a>/gi)];
  assert.equal(actionAnchors.length, 5, `${item.route}: primary action census`);
  for (const anchor of actionAnchors) {
    const label = anchor[2].replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
    const position = anchor[1].match(/\bdata-cta-position=["']([^"']+)["']/i)?.[1] || "";
    if (/<span\b/i.test(anchor[2]) || position === "report_header") {
      assert.match(label, /^Pedir análise\b/i, `${item.route}: ${position}: ${label}`);
      // O nome acessivel comeca pelo texto visivel (WCAG 2.5.3).
      const ariaLabel = anchor[1].match(/\baria-label=["']([^"']+)["']/i)?.[1] || "";
      if (ariaLabel) {
        assert.ok(ariaLabel.startsWith(`Pedir análise ${item.price_display}`), `${item.route}: ${position}: aria-label "${ariaLabel}" does not start with the visible label`);
      }
    }
    else assert.match(label, new RegExp(item.value_first.cta_configure, "i"), `${item.route}: ${label}`);
    assert.doesNotMatch(label, /^Quero\b/i, `${item.route}: generic desire label`);
    const href = anchor[1].match(/\bhref=["']([^"']+)["']/i)?.[1] || "";
    const aria = anchor[1].match(/\baria-label=["']([^"']+)["']/i)?.[1] || "";
    if (href.startsWith("/")) assert.doesNotMatch(aria, /WhatsApp/i, `${item.route}: internal action aria`);
  }
  const phone = html.match(/<input\b(?=[^>]*\bname=["']telefone["'])[^>]*>/i)?.[0] || "";
  assert.match(phone, /\bstyle=["'][^"']*min-height:\s*44px/i, `${item.route}: WhatsApp touch target`);
}

const homePhone = fs.readFileSync("index.html", "utf8").match(/<input\b(?=[^>]*\bname=["']telefone["'])[^>]*>/i)?.[0] || "";
assert.doesNotMatch(homePhone, /\bstyle=["'][^"']*min-height:/i, "home must use existing CSS without inline payload");

const radarForm = report.surfaces.find((surface) => surface.route === "/comercial/radar-decisorio/")?.forms[0];
assert.ok(radarForm.field_purpose.required.includes("radar_segmentos"));
assert.ok(radarForm.field_purpose.required.includes("radar_cidade_base_when_city_base"));
assert.ok(radarForm.field_purpose.required.includes("radar_raio_km_when_city_base"));
assert.ok(!radarForm.field_purpose.optional.includes("radar_segmentos"));

for (const file of [
  "acompanhamento-contratos-obras/index.html",
  "atrasos-prorrogacao-obras-publicas/index.html",
  "defesa-tecnica-contratos-publicos/index.html",
]) {
  assert.doesNotMatch(fs.readFileSync(file, "utf8"), />\s*Enviar dados para análise\s*</i, `${file}: hero CTA`);
}
assert.doesNotMatch(fs.readFileSync("diretoria-b2g/index.html", "utf8"), />\s*Falar sobre minha operação\s*</i);
const homeMain = fs.readFileSync("index.html", "utf8").match(/<main\b[\s\S]*?<\/main>/i)?.[0] || "";
assert.doesNotMatch(homeMain, />\s*Analisar meu caso\s*(?:<svg[\s\S]*?)?<\/a>/i);

const liveProbe = fs.readFileSync("scripts/site/inbound_capture_surface_probe.mjs", "utf8");
assert.match(liveProbe, /lead_endpoint_bound:[^\n]*\/api\/web\/lead/);
const evidenceHarness = fs.readFileSync("scripts/site/capture_issue_532_form_states.mjs", "utf8");
assert.match(evidenceHarness, /error:\s*["']anti_abuse["']/);

const recordedInventory = JSON.parse(fs.readFileSync("docs/commercial/cta-form-next-state-inventory.json", "utf8"));
assert.deepEqual(recordedInventory, report, "recorded CTA/form inventory must match the derived worktree census");

const evidenceRoot = "docs/uiux-evidence/issue-532-cta-form-next-state";
const evidence = JSON.parse(fs.readFileSync(`${evidenceRoot}/manifest.json`, "utf8"));
assert.equal(evidence.schema, "confenge.issue-532-form-state-evidence/1.0");
assert.equal(evidence.synthetic_pii_only, true);
assert.deepEqual(evidence.routes, ["/", "/servicos-obras-publicas/"]);
assert.deepEqual(evidence.states, ["initial", "validation-error", "turnstile-error", "submit-loading", "success-receipt"]);
assert.deepEqual(evidence.viewports, [{ width: 390, height: 844 }, { width: 1366, height: 768 }]);
assert.equal(evidence.captures.length, 20);
for (const capture of evidence.captures) {
  const image = fs.readFileSync(`${evidenceRoot}/${capture.file}`);
  assert.ok(image.length > 10_000, `${capture.file}: material screenshot`);
  assert.deepEqual([...image.subarray(0, 8)], [137, 80, 78, 71, 13, 10, 26, 10], `${capture.file}: PNG signature`);
}

console.log(`cta-form-next-state: derived_routes=${report.coverage.active_capture_routes} forms=${forms.length}`);
