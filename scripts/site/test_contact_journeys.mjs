#!/usr/bin/env node
/*
 * Browser evidence for the commercial contact journeys.  It is deliberately
 * artifact-only by default. CONTACT_JOURNEY_BASE_URL=https://confenge.com.br
 * enables the same read-only journeys against the canonical production plane.
 * No WhatsApp, mail, telephone, lead, analytics or payment endpoint is
 * followed. The active-form persistence contract has its own controlled
 * synthetic probe (test_synthetic_lead_probe.mjs).
 */
import { createServer } from "node:http";
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { extname, join, normalize, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import puppeteer from "puppeteer-core";
import { privateRouteChannelProblems } from "./test_private_route_channels.mjs";

const root = resolve(fileURLToPath(new URL("../..", import.meta.url)));
const site = resolve(process.env.SITE_ROOT || join(root, "_site"));
const reportDir = resolve(process.env.CONTACT_JOURNEY_REPORT_DIR || join(root, "build/reports/contact-journeys"));
const chrome = process.env.CHROME_PATH || process.env.CHROME;
const requestedBase = String(process.env.CONTACT_JOURNEY_BASE_URL || "").trim();
const productionBase = "https://confenge.com.br";
const requestedBaseUrl = requestedBase ? new URL(requestedBase) : null;
if (requestedBase && requestedBaseUrl.href !== `${productionBase}/`) {
  throw new Error("CONTACT_JOURNEY_BASE_URL only permits https://confenge.com.br");
}
const productionMode = Boolean(requestedBase);
const viewports = [[360, 800], [390, 844], [768, 900], [1440, 1000]];
const softwareRoute = "/servicos/software-sob-medida-engenharia/";
const softwareConsultation = `${softwareRoute}#consulta-software`;
// R03: the institutional home gives seven comparable need-based entries.
// Project disciplines remain one further click into their specialist hub.
// Preserve the direct route checks independently of this navigation change.
const journeys = [
  ["legacy_project_fragment", "/servicos/#servico-projeto", "servicos-complementares", "/projetos/"],
  ["pequena_reforma", "/inspecao-diagnostico-edificacoes/", "servicos-complementares", "/inspecao-diagnostico-edificacoes/"],
  ["condominio_anomalia", "/inspecao-diagnostico-edificacoes/", "servicos-complementares", "/inspecao-diagnostico-edificacoes/"],
  ["condominio_contratacao", "/engenharia-condominios/", "inicio", "/engenharia-condominios/"],
  ["arquiteto_compatibilizacao", "/revisao-tecnica-projetos-engenharia/", "servicos-complementares", "/projetos/"],
  ["projeto_estrutural", "/projetos/estruturas/", "servicos-complementares", "/projetos/", "/projetos/estruturas/"],
  ["instalacoes", "/projetos/instalacoes/", "servicos-complementares", "/projetos/", "/projetos/instalacoes/"],
  ["infraestrutura", "/projetos/infraestrutura/", "servicos-complementares", "/projetos/", "/projetos/infraestrutura/"],
  ["orcamento_publico", "/quantitativos-orcamento-obras/", "servicos-complementares", "/quantitativos-orcamento-obras/"],
  ["orcamento_privado", "/quantitativos-orcamento-obras/", "servicos-complementares", "/quantitativos-orcamento-obras/"],
  ["disciplina_nao_listada", "/servicos/", "servicos-complementares", "/servicos/"],
  ["outra_demanda_tecnica", "/#contato", "solicitar-proposta", "#contato"],
  ["documentar_as_built", "/inspecao-diagnostico-edificacoes/#documentacao-as-built", "servicos-complementares", "/inspecao-diagnostico-edificacoes/"],
  ["receber_entregar", "/inspecao-diagnostico-edificacoes/#recebimento-entrega", "servicos-complementares", "/inspecao-diagnostico-edificacoes/"],
  ["orgao_preparando_projeto", "/servicos-obras-publicas/#situacao-orgao", "servicos-complementares", "/servicos-obras-publicas/"],
  // The edital hub presents a choice of actual offers. Follow that choice
  // as a buyer would: home -> public services -> pre-bid diagnosis. The
  // section heading itself is not the specialist intake destination.
  ["edital", "/diagnostico-pre-licitacao/", "servicos-complementares", "/servicos-obras-publicas/", "/diagnostico-pre-licitacao/"],
  ["glosa_aditivo", "/medicoes-glosas-obras-publicas/", "servicos-complementares", "/servicos-obras-publicas/"],
  ["pericia_assistencia", "/assistencia-tecnica-pericial-engenharia/", "servicos-complementares", "/assistencia-tecnica-pericial-engenharia/"],
  ["avaliacao_imovel", "/avaliacao-imoveis-urbanos/", "servicos-complementares", "/servicos/#servico-avaliacao", "/avaliacao-imoveis-urbanos/"],
  ["seguranca_trabalho", "/seguranca-trabalho-apoio-tecnico/", "servicos-complementares", "/seguranca-trabalho-apoio-tecnico/"],
  ["assistencia_trabalhista", "/assistencia-tecnica-pericia-trabalhista/", "servicos-complementares", "/servicos/", "/assistencia-tecnica-pericia-trabalhista/"],
  ["mapear_clientes_canais_parceiros", "/inteligencia/orgaos/", "servicos-complementares", "/inteligencia/"],
  ["investigar_mercado_expansao_produtos", "/inteligencia/mercados/", "servicos-complementares", "/inteligencia/"],
  ["analisar_concorrentes_carteiras_empresas", "/inteligencia/concorrencia/", "servicos-complementares", "/inteligencia/"],
  ["definir_oportunidades_acompanhamento", "/inteligencia/acompanhamento/", "servicos-complementares", "/inteligencia/"],
  ["pesquisar_precos_documentos", "/inteligencia/precos/", "servicos-complementares", "/inteligencia/"],
  ["contratar_pesquisa_institucional", "/inteligencia/pesquisa-sob-encomenda/", "servicos-complementares", "/inteligencia/"],
  ["automatizar_rotina_engenharia", softwareConsultation, "servicos-complementares", "/servicos/", softwareRoute],
].map(([id, direct, homeContainer, homeHref, secondHref]) => ({ id, direct, homeContainer, homeHref, secondHref, homeSelector: `a[href="${homeHref}"]` }));
// Test coverage binds to the existing authority, including its fallback.
// This is a scenario map, not another route or offer taxonomy.
const officialFamilies = JSON.parse(readFileSync(join(root, "data/corporate/intent-family-matrix.v1.json"), "utf8")).intent_families.map(row => row.intent_family);
const familyScenarios = {
  projetar_revisar_compatibilizar: "projeto_estrutural",
  orcar_planejar_decidir: "orcamento_privado",
  inspecionar_diagnosticar: "condominio_anomalia",
  receber_entregar_reformar: "receber_entregar",
  documentar_as_built_regularizar: "documentar_as_built",
  avaliar_imovel: "avaliacao_imovel",
  produzir_prova_tecnica: "pericia_assistencia",
  assistencia_trabalhista_sst: "assistencia_trabalhista",
  organizar_sst: "seguranca_trabalho",
  planejar_contratacao_publica: "orgao_preparando_projeto",
  decidir_disputar_licitacao: "edital",
  executar_proteger_contrato_publico: "glosa_aditivo",
  outra_demanda_tecnica: "outra_demanda_tecnica",
  mapear_clientes_canais_parceiros: "mapear_clientes_canais_parceiros",
  investigar_mercado_expansao_produtos: "investigar_mercado_expansao_produtos",
  analisar_concorrentes_carteiras_empresas: "analisar_concorrentes_carteiras_empresas",
  definir_oportunidades_acompanhamento: "definir_oportunidades_acompanhamento",
  pesquisar_precos_documentos: "pesquisar_precos_documentos",
  contratar_pesquisa_institucional: "contratar_pesquisa_institucional",
  automatizar_rotina_engenharia: "automatizar_rotina_engenharia",
};
if (officialFamilies.some(family => !journeys.some(row => row.id === familyScenarios[family])) || Object.keys(familyScenarios).some(family => !officialFamilies.includes(family))) {
  throw new Error("Contact journeys must cover every official family and the context fallback");
}
const pendingUntilClosure = [];
const homeHtml = readFileSync(join(root, "index.html"), "utf8");
// Compact variation matrix for the real home form. This is deliberately not
// a cartesian product: each row represents a visitor need and, together, the
// rows cover the material inclusion risks without generating fake leads.
const intakeScenarios = [
  { id: "pf_reforma_sem_orcamento", audience: "pessoa_fisica", size: "pequeno", budget: "desconhecido", docs: "ausentes", stage: "obra ou imóvel para inspecionar ou documentar", journey: "obra", route: "/servicos/#servico-diagnostico", nextTerms: ["obra", "inspeção", "registro"] },
  // BOFU-FECHAMENTO-20260919 (B-05): a avaliação saiu desta opção e virou
  // situação própria (cenário pf_avaliacao_partilha abaixo); aqui fica a perícia.
  { id: "pf_pericia_com_referencia", audience: "pessoa_fisica", size: "pequeno", budget: "conhecido", docs: "disponiveis", stage: "perícia, assistência técnica ou avaliação", journey: "pericia", route: "/servicos/#servico-pericia", nextTerms: ["provado", "papel técnico"] },
  { id: "profissional_compatibilizacao", audience: "profissional", size: "grande", budget: "conhecido", docs: "disponiveis", stage: "projeto, revisão ou compatibilização", journey: "projeto", route: "/projetos/", nextTerms: ["finalidade", "projeto", "compatibilização"] },
  { id: "profissional_disciplina_nao_listada", audience: "profissional", size: "pequeno", budget: "desconhecido", docs: "ausentes", stage: "outro", journey: "outro", route: "/servicos/", nextTerms: ["situação", "trabalho de engenharia", "próximo passo"] },
  { id: "condominio_anomalia", audience: "condominio", size: "grande", budget: "desconhecido", docs: "disponiveis", stage: "obra ou imóvel para inspecionar ou documentar", journey: "obra", route: "/servicos/#servico-diagnostico", nextTerms: ["obra", "diagnóstico", "local"] },
  { id: "condominio_orcamento_reparo", audience: "condominio", size: "pequeno", budget: "conhecido", docs: "ausentes", stage: "quantitativos ou orçamento", journey: "orcamento", route: "/quantitativos-orcamento-obras/", nextTerms: ["quantificado", "orçado", "projeto"] },
  { id: "empresa_projeto_estrutural", audience: "empresa", size: "grande", budget: "conhecido", docs: "disponiveis", stage: "projeto, revisão ou compatibilização", journey: "projeto", route: "/projetos/", nextTerms: ["finalidade", "projeto", "disciplinas"] },
  { id: "empresa_sst_sem_documentos", audience: "empresa", size: "pequeno", budget: "desconhecido", docs: "ausentes", stage: "segurança do trabalho", journey: "sst", route: "/servicos/#servico-sst", nextTerms: ["risco", "documentação", "apoio técnico"] },
  { id: "orgao_planejando_projeto", audience: "orgao_publico", size: "grande", budget: "conhecido", docs: "disponiveis", stage: "planejamento de órgão público", journey: "orgao", route: "/servicos/#servico-obras-publicas", nextTerms: ["órgão", "etapa", "apoio técnico"] },
  { id: "orgao_inspecao_inicial", audience: "orgao_publico", size: "pequeno", budget: "desconhecido", docs: "ausentes", stage: "obra ou imóvel para inspecionar ou documentar", journey: "obra", route: "/servicos/#servico-diagnostico", nextTerms: ["obra", "documentação técnica", "local"] },
];
// WS-B (B-05/B-06): avaliação de imóvel para partilha, garantia ou
// desapropriação como jornada própria da home. Entra quando a home publicar a
// opção com data-journey="avaliacao"; o texto da opção é lido do HTML.
{
  const option = homeHtml.match(/<option\b[^>]*value="([^"]+)"[^>]*data-journey="avaliacao"[^>]*>/i) || homeHtml.match(/<option\b[^>]*data-journey="avaliacao"[^>]*value="([^"]+)"[^>]*>/i);
  // Não depende do estado de origin/main: a opção publicada é a evidência.
  if (option) {
    intakeScenarios.push({ id: "pf_avaliacao_partilha", audience: "pessoa_fisica", size: "pequeno", budget: "desconhecido", docs: "disponiveis", stage: option[1], journey: "avaliacao", route: "/servicos/#servico-avaliacao", nextTerms: ["avalia"] });
  } else {
    pendingUntilClosure.push("intake pf_avaliacao_partilha: home sem opção data-journey=\"avaliacao\" (WS-B)");
  }
}
const localAdaptiveWithheld = JSON.parse(readFileSync(join(root, "netlify/functions/data/adaptive-intake-authority.json"), "utf8")).status === "WITHHELD";
let adaptiveWithheld = localAdaptiveWithheld;
const mime = { ".html": "text/html", ".js": "application/javascript", ".css": "text/css", ".json": "application/json", ".svg": "image/svg+xml", ".png": "image/png", ".woff2": "font/woff2" };
const readOnlyFunctionPaths = new Set(["/.netlify/functions/adaptive-intake-config"]);
const report = { mode: productionMode ? "canonical-production" : "local-artifact", base: productionMode ? productionBase : null, candidate: null, pending_until_closure: pendingUntilClosure, identity: { git_head: null, artifact_commit: null, served_build_commit: null, served_runtime_sha: null, consistent: null, before: null, after: null }, adaptiveIntake: { source: productionMode ? "served-readonly-config" : "local-authority-artifact", before: null, after: null }, requestSafety: { mutation_attempted: 0, mutation_blocked: 0, endpoint_reads_blocked: 0, external_reads_blocked: 0 }, site, planned: { journeys: journeys.length, viewport_route_checks: journeys.length * viewports.length, intake_scenarios: intakeScenarios.length, intake_audiences: [...new Set(intakeScenarios.map(row => row.audience))], intake_sizes: [...new Set(intakeScenarios.map(row => row.size))], intake_budgets: [...new Set(intakeScenarios.map(row => row.budget))], intake_document_states: [...new Set(intakeScenarios.map(row => row.docs))], intake_fields: ["nome", "email", "estagio", "jornada", "empresa", "mensagem"], intake_controls: ["data-form-next", "data-situation-next", "data-situation-detail", "data-situation-channels", "data-situation-route", "data-situation-whatsapp"] }, viewports: viewports.map(([width, height]) => ({ width, height })), journeys: [], intakeScenarios: [], checks: [], failures: [], blockedRequests: [], leadRequests: [] };
function record(name, pass, detail, context = {}) { const row = { name, pass, detail, ...context }; report.checks.push(row); if (!pass) report.failures.push(row); }
// Keep running after an individual failure.  The report is evidence for every
// planned route and viewport, not only the first broken CTA.
function required(name, pass, detail, context) { record(name, pass, detail, context); }
function hasEssentialContactResponse(status, data) {
  return status === 200 && Boolean(data.activeForm || data.triageLink || data.formLink || Object.values(data.channels).some(Boolean));
}
function executable() { if (chrome && existsSync(chrome)) return chrome; throw new Error("Chrome unavailable: set CHROME_PATH"); }
function serve() { return createServer((req, res) => {
  const pathname = new URL(req.url, "http://loopback").pathname;
  // This detector control is served only by the local test harness. A missing
  // page can still expose a working contact link in its error-page content.
  if (pathname === "/__test/no-js-contact-404/") {
    res.writeHead(404, { "content-type": "text/html; charset=utf-8" });
    res.end('<!doctype html><title>Contato em página ausente</title><main><h1>Página ausente</h1><a href="mailto:qa-404-control@example.invalid">Contato</a></main>');
    return;
  }
  let file = normalize(join(site, pathname === "/" ? "index.html" : pathname.replace(/^\/+/, "")));
  if (file.startsWith(site) && existsSync(file) && statSync(file).isDirectory()) file = join(file, "index.html");
  if (!file.startsWith(site) || !existsSync(file) || statSync(file).isDirectory()) { res.writeHead(404); res.end("not found"); return; }
  res.writeHead(200, { "content-type": mime[extname(file)] || "application/octet-stream" }); res.end(readFileSync(file));
}); }
async function servedJson(path) {
  const response = await fetch(new URL(path, base), { headers: { Accept: "application/json", "Cache-Control": "no-cache" }, redirect: "error", signal: AbortSignal.timeout(15_000) });
  const text = await response.text();
  try { return { status: response.status, contentType: response.headers.get("content-type") || "", json: JSON.parse(text) }; } catch { return { status: response.status, contentType: response.headers.get("content-type") || "", json: null }; }
}
async function verifyServedIdentity(phase) {
  const build = await servedJson("/.well-known/build-info.json");
  const servedBuildCommit = build.json?.commit || build.json?.web_cfg_sha || null;
  let runtime = null;
  let servedRuntimeSha = null;
  // A static artifact intentionally has no runtime endpoint. Never fabricate
  // one here: only the canonical runtime can attest its own release identity.
  if (productionMode) {
    runtime = await servedJson("/.well-known/runtime-info.json");
    servedRuntimeSha = runtime.json?.release_sha || null;
  }
  const common = Boolean(build.status === 200 && /^application\/json(?:;|$)/i.test(build.contentType) && report.identity.git_head && report.identity.artifact_commit && servedBuildCommit
    && report.identity.git_head === report.identity.artifact_commit
    && report.identity.artifact_commit === servedBuildCommit);
  const consistent = productionMode ? common && runtime?.status === 200 && /^application\/json(?:;|$)/i.test(runtime?.contentType || "") && servedRuntimeSha === report.identity.artifact_commit : common;
  const observation = { build_status: build.status, build_content_type: build.contentType, build_commit: servedBuildCommit, runtime_status: runtime?.status ?? null, runtime_content_type: runtime?.contentType ?? null, runtime_sha: servedRuntimeSha, consistent };
  report.identity[phase] = observation;
  report.identity.served_build_commit = servedBuildCommit;
  report.identity.served_runtime_sha = servedRuntimeSha;
  report.identity.consistent = consistent;
  required(`journey_${phase}_served_identity_matches_candidate`, consistent, JSON.stringify({ git: report.identity.git_head, artifact: report.identity.artifact_commit, ...observation }), { route: productionMode ? "/.well-known/runtime-info.json" : "/.well-known/build-info.json" });
  return consistent;
}
async function verifyAdaptiveIntakeConfig(phase, expectedSnapshot = null) {
  if (!productionMode) {
    const observation = { state: localAdaptiveWithheld ? "WITHHELD" : "ACTIVE", source: "local-authority-artifact" };
    report.adaptiveIntake[phase] = observation;
    return { withheld: localAdaptiveWithheld, snapshot: observation.state };
  }
  const config = await servedJson("/.netlify/functions/adaptive-intake-config");
  const jsonContent = /^application\/json(?:;|$)/i.test(config.contentType);
  const withheld = config.status === 503 && config.json?.ok === false && config.json?.error === "intake_unavailable";
  const active = config.status === 200 && config.json?.ok === true && typeof config.json?.intake_version === "string"
    && Array.isArray(config.json?.options) && config.json.options.length > 0
    && config.json.options.every(option => typeof option?.value === "string" && typeof option?.label === "string" && typeof option?.location_required === "boolean");
  const snapshot = active ? JSON.stringify({ intake_version: config.json.intake_version, options: config.json.options }) : withheld ? "WITHHELD" : null;
  const observation = { status: config.status, content_type: config.contentType, state: withheld ? "WITHHELD" : active ? "ACTIVE" : "INVALID", option_count: active ? config.json.options.length : 0 };
  report.adaptiveIntake[phase] = observation;
  const valid = jsonContent && (withheld || active) && (!expectedSnapshot || snapshot === expectedSnapshot);
  required(`journey_${phase}_adaptive_intake_config`, valid, JSON.stringify(observation), { route: "/.netlify/functions/adaptive-intake-config" });
  if (!valid) throw new Error("adaptive intake config invalid or changed during journeys");
  return { withheld, snapshot };
}
async function facts(page, fragment = "") { return page.evaluate((targetFragment) => {
  const visible = element => { const style = getComputedStyle(element); const box = element.getBoundingClientRect(); return !element.hidden && style.display !== "none" && style.visibility !== "hidden" && box.width > 0 && box.height > 0; };
  const main = document.querySelector("main") || document.body;
  const target = targetFragment ? document.querySelector(targetFragment) : null;
  // A corporate paragraph shares the card's actions. Public-work group titles
  // introduce the following task rows up to the next title; inspect those
  // actions too, without borrowing an unrelated footer contact.
  const context = target?.closest(".corporate-service-row") || target || main;
  const contexts = [context];
  if (context.classList.contains("list-ruled__group")) {
    for (let sibling = context.nextElementSibling; sibling && !sibling.classList.contains("list-ruled__group"); sibling = sibling.nextElementSibling) contexts.push(sibling);
  }
  const links = contexts.flatMap(node => [...node.querySelectorAll("a[href]")]);
  const channels = { whatsapp: links.some(a => /^https:\/\/wa\.me\//.test(a.href) && visible(a)), email: links.some(a => a.href.startsWith("mailto:") && visible(a)), phone: links.some(a => a.href.startsWith("tel:") && visible(a)) };
  const activeForm = [...context.querySelectorAll("form")].some(form => visible(form) && [...form.querySelectorAll("[type=submit]")].some(button => visible(button) && !button.disabled));
  const cnpjRequired = [...document.querySelectorAll("[required]")].filter(el => /cnpj/i.test(`${el.name} ${el.id} ${el.labels?.[0]?.textContent || ""}`)).length;
  const triageLink = links.some(a => /^\/triagem-tecnica\//.test(a.getAttribute("href") || "") && visible(a));
  const formLink = links.some(a => { const url = new URL(a.href); return url.origin === location.origin && ["#contato", "#captura-contrato"].includes(url.hash) && visible(a); });
  return { channels, activeForm, triageLink, formLink, cnpjRequired, overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth };
}, fragment); }
async function unnamedInteractiveNodes(page) {
  const client = await page.target().createCDPSession();
  try {
    const { nodes } = await client.send("Accessibility.getFullAXTree");
    return nodes.filter(node => ["button", "link", "textbox", "combobox"].includes(node.role?.value) && !node.ignored && !String(node.name?.value || "").trim()).length;
  } finally { await client.detach(); }
}
async function formStepTransitionDiagnostics(page) {
  // Deliberately return only structural and validity state: form values may
  // contain the synthetic probe context and must never enter this report.
  return page.evaluate(() => {
    const form = document.querySelector("#formulario-contato");
    const step1 = document.querySelector("#form-step-1");
    const step2 = document.querySelector("#form-step-2");
    const next = document.querySelector("[data-form-next]");
    const fieldValid = selector => {
      const field = document.querySelector(selector);
      return field ? Boolean(field.validity?.valid) : null;
    };
    const focused = document.activeElement;
    const focusTarget = focused && form?.contains(focused)
      ? (focused.id || focused.getAttribute("name") || focused.tagName.toLowerCase())
      : "outside_form";
    let nextHitTarget = null;
    if (next) {
      const rect = next.getBoundingClientRect();
      const hit = document.elementFromPoint(rect.left + rect.width / 2, rect.top + rect.height / 2);
      nextHitTarget = Boolean(hit && (hit === next || next.contains(hit)));
    }
    return {
      form_ready: form?.dataset.formReady === "true",
      multistep_enabled: form?.dataset.formMultistep === "true",
      step1_active: Boolean(step1?.classList.contains("is-active")),
      step2_active: Boolean(step2?.classList.contains("is-active")),
      stage_selected: Boolean(document.querySelector("#estagio")?.value),
      focused_element: focusTarget,
      next_disabled: next ? Boolean(next.disabled) : null,
      next_aria_disabled: next?.getAttribute("aria-disabled") === "true",
      next_hit_target: nextHitTarget,
      step1_validity: {
        nome: fieldValid("#nome"),
        email: fieldValid("#email"),
        telefone: fieldValid("#telefone"),
        estagio: fieldValid("#estagio"),
      },
    };
  });
}
async function blockExternal(page) {
  // This evidence needs fresh response statuses. Cache behaviour is covered
  // independently; a legitimate 304 must not masquerade as a route failure.
  await page.setCacheEnabled(false);
  await page.setRequestInterception(true);
  page.on("request", request => {
    const url = new URL(request.url());
    const method = request.method().toUpperCase();
    const firstParty = url.origin === base;
    const mutation = method !== "GET" && method !== "HEAD";
    const functionEndpoint = url.pathname.startsWith("/.netlify/functions/") && !readOnlyFunctionPaths.has(url.pathname);
    const apiEndpoint = url.pathname.startsWith("/api/");
    if (mutation) report.requestSafety.mutation_attempted += 1;
    if (firstParty && !mutation && !functionEndpoint && !apiEndpoint) return request.continue();
    const reason = !firstParty ? "external_origin" : mutation ? "unsafe_method" : "blocked_endpoint_read";
    if (mutation) report.requestSafety.mutation_blocked += 1;
    else if (!firstParty) report.requestSafety.external_reads_blocked += 1;
    else report.requestSafety.endpoint_reads_blocked += 1;
    report.blockedRequests.push({ url: request.url(), type: request.resourceType(), method, first_party: firstParty, reason });
    return request.abort("blockedbyclient");
  });
}
function routeUrl(route, probe) { const url = new URL(route, base); url.searchParams.set("__contact_journey", probe); return url.href; }
async function focusableContextAction(page) { await page.evaluate(() => window.scrollTo(0, 0)); await page.keyboard.press("Tab"); for (let i = 0; i < 40; i += 1) { const found = await page.evaluate(() => { const e = document.activeElement; if (!e || !/^(A|BUTTON)$/.test(e.tagName)) return false; const href = e.getAttribute("href") || ""; return /^mailto:|^tel:|^https:\/\/wa\.me\/|^\/triagem-tecnica\//.test(href) || /proposta|conversar|contato/i.test(e.textContent || ""); }); if (found) return true; await page.keyboard.press("Tab"); } return false; }

async function researchContextJourneys(browser) {
  const project = "/projetos/estruturas/";
  const research = "/inteligencia/pesquisa-sob-encomenda/";
  const proof = "/inteligencia/relacoes-compradores-fornecedores/";
  const market = '#captura-estudo form[data-intent="market_research_scope"]';
  const projectCTA = '[data-cta-id="structures-hero"]';
  const researchCTA = '[data-cta-id="im-institucional-v1-hero"]';
  async function activate(page, selector, touch) {
    await page.waitForSelector(selector, { visible: true, timeout: 5000 });
    if (touch) return page.tap(selector);
    for (let tabs = 0; tabs <= 64; tabs += 1) {
      if (await page.$eval(selector, target => document.activeElement === target)) return page.keyboard.press("Enter");
      await page.keyboard.press("Tab");
    }
    throw new Error(`Keyboard did not reach ${selector}`);
  }
  async function inspect(page, selector) {
    await page.waitForFunction(s => document.querySelector(s)?.dataset.formReady === "true", { timeout: 5000 }, selector);
    return page.$eval(selector, form => {
      const data = new FormData(form);
      const action = new URL(form.action);
      const names = ["asset_id", "route_family", "cta_id", "origem", "landing_page", "utm_source", "jornada", "estagio", "tema", "mensagem", "intent", "analysis_id", "analysis_cutoff", "evidence_pack_version", "source_origin_route_family", "consentimento"];
      return {
        fields: Object.fromEntries(names.map(key => [key, data.get(key)])),
        scroll: Math.round(window.scrollY),
        focused: document.activeElement?.id || document.activeElement?.tagName,
        hash: location.hash,
        action: action.origin === location.origin ? action.pathname : "",
        method: form.method,
        needsReceipt: form.dataset.receiptRequired === "true",
        defaultDestination: form.dataset.successDestination || window.CONFENGE_JOURNEY_ACTIONS?.[data.get("jornada")],
      };
    });
  }
  for (const [width, height, touch] of [[1366, 768, false], [390, 844, true]]) {
    const viewport = `${width}x${height}`;
    for (const detour of [false, true]) {
      const session = await browser.createBrowserContext();
      const page = await session.newPage();
      await page.setViewport({ width, height, isMobile: touch, hasTouch: touch });
      await blockExternal(page);
      const context = { route: research, viewport, journey: detour ? "project-to-research" : "fresh-research" };
      let leadRequests = 0;
      page.on("request", (request) => { if (/\/(?:api\/web\/lead|\.netlify\/functions\/lead)$/.test(new URL(request.url()).pathname)) leadRequests += 1; });
      const inspectResearch = async (phase, path, asset, evidence, cutoff) => {
        const result = await inspect(page, market);
        const f = result.fields;
        const wantFocus = phase === "arrival" || phase === "proof-arrival"
          ? !result.hash && result.scroll === 0 && result.focused !== "mensagem"
          : result.hash === "#captura-estudo" && result.focused === "captura-estudo";
        const valid = wantFocus && f.asset_id === asset && f.cta_id === `${asset}-capture` && f.origem === path
          && f.route_family === "inteligencia-mercado" && f.intent === "market_research_scope" && f.jornada === "outro"
          && f.estagio === "pesquisa de mercado" && f.tema === null && f.mensagem === "" && f.consentimento === null
          && f.analysis_id === null && f.evidence_pack_version === evidence && f.analysis_cutoff === cutoff
          && f.landing_page === (detour ? project : research) && f.utm_source === (detour ? "contact_qa_fixture" : null)
          && result.needsReceipt && result.action === "/.netlify/functions/lead" && result.method === "post" && result.defaultDestination === "/obrigado";
        required(`research_context_${phase}`, valid, JSON.stringify(result), { ...context, route: path });
      };
      try {
        if (detour) {
          const projectEntry = new URL(project, base);
          projectEntry.searchParams.set("utm_source", "contact_qa_fixture");
          // Local detector for stale evidence, in addition to the real project CTA.
          if (!productionMode) projectEntry.searchParams.set("analysis_id", "unrelated-proof-fixture");
          await page.goto(projectEntry.href, { waitUntil: "domcontentloaded" });
          await Promise.all([page.waitForNavigation({ waitUntil: "domcontentloaded" }), activate(page, projectCTA, touch)]);
          const home = await inspect(page, "#formulario-contato");
          required("research_context_project_handoff_control", home.hash === "#contato" && home.fields.jornada === "projeto"
            && home.fields.tema === "projeto estrutural" && home.fields.source_origin_route_family === "structures"
            && home.fields.landing_page === project && home.fields.utm_source === "contact_qa_fixture", JSON.stringify(home), context);
          if (touch) await activate(page, 'button[aria-controls="mobile-menu"]', touch);
          await activate(page, `summary[aria-controls="nav-${touch ? "mobile" : "desktop"}-inteligencia"]`, touch);
          const navCTA = `[data-cta-id="nav-${touch ? "mobile" : "header"}_nav-inteligencia-pesquisa"]`;
          await Promise.all([page.waitForNavigation({ waitUntil: "domcontentloaded" }), activate(page, navCTA, touch)]);
        } else {
          await page.goto(new URL(research, base).href, { waitUntil: "domcontentloaded" });
        }
        await inspectResearch("arrival", research, "im-institucional-v1", null, null);
        await activate(page, researchCTA, touch);
        await inspectResearch("after_cta", research, "im-institucional-v1", null, null);
        if (detour) {
          await page.goto(new URL(proof, base).href, { waitUntil: "domcontentloaded" });
          await inspectResearch("proof-arrival", proof, "im-relacoes-v1", "market-intelligence-sample.v1", "2026-10-14");
          if (touch) await activate(page, 'button[aria-controls="mobile-menu"]', touch);
          await activate(page, touch ? '#mobile-menu a[href="#captura-estudo"]' : '.header-cta[href="#captura-estudo"]', touch);
          await inspectResearch("proof_after_cta", proof, "im-relacoes-v1", "market-intelligence-sample.v1", "2026-10-14");
        }
        required("research_context_no_lead_request", leadRequests === 0, String(leadRequests), context);
      } catch (error) {
        required("research_context_journey", false, error instanceof Error ? error.message : String(error), context);
      } finally {
        await session.close();
      }
    }
  }
}

// Contraprovas estáticas das rotas privadas manuais (A-01, A-06, A-07, B-02,
// B-06), lidas da fonte antes de abrir o navegador. Com
// CONTACT_JOURNEY_STATIC_ONLY=1 o script termina aqui, sem artefato nem Chrome.
for (const problem of privateRouteChannelProblems(root)) {
  required("private_route_contextual_channels", false, problem, { route: problem.split(":")[0] });
}
if (!report.failures.some(row => row.name === "private_route_contextual_channels")) {
  required("private_route_contextual_channels", true, "7 rotas privadas com canais nomeados por situação", { route: "source" });
}
if (process.env.CONTACT_JOURNEY_STATIC_ONLY === "1") {
  mkdirSync(reportDir, { recursive: true });
  report.ok = report.failures.length === 0;
  report.executed = { static_only: true, check_count: report.checks.length, failure_count: report.failures.length };
  await import("node:fs/promises").then(fs => fs.writeFile(join(reportDir, "report-static.json"), JSON.stringify(report, null, 2)));
  if (!report.ok) { console.error("CONTACT_JOURNEYS_STATIC_FAIL", JSON.stringify(report.failures)); process.exit(1); }
  console.log("CONTACT_JOURNEYS_STATIC_OK", JSON.stringify({ ...report.executed, pending_until_closure: pendingUntilClosure }));
  process.exit(0);
}
if (!existsSync(site)) throw new Error(`site root missing: ${site}`);
try { report.identity.git_head = execFileSync("git", ["rev-parse", "HEAD"], { cwd: root, encoding: "utf8" }).trim(); } catch (_) { report.identity.git_head = null; }
try { report.candidate = JSON.parse(readFileSync(join(site, ".well-known/build-info.json"), "utf8")); } catch (_) { report.candidate = { commit: null, identity: "build-info unavailable" }; }
report.identity.artifact_commit = report.candidate?.commit || null;
report.identity.consistent = Boolean(report.identity.git_head && report.identity.artifact_commit && report.identity.git_head === report.identity.artifact_commit);
// A build-info commit is an artifact claim, not evidence of the checked-out
// candidate.  Refuse to certify an isolated/final artifact when they differ.
required("journey_candidate_identity_matches_git", report.identity.consistent, `git=${report.identity.git_head || "unavailable"}; artifact=${report.identity.artifact_commit || "unavailable"}`, { route: "/.well-known/build-info.json" });
mkdirSync(reportDir, { recursive: true });
const server = productionMode ? null : serve();
if (server) await new Promise(resolveListen => server.listen(0, "127.0.0.1", resolveListen));
const base = productionMode ? productionBase : `http://127.0.0.1:${server.address().port}`;
report.base = base;
let browser;
try {
  // Do this before Chromium starts. A stale edge, runtime, artifact or checkout
  // therefore cannot turn a browser journey into misleading production evidence.
  if (!await verifyServedIdentity("before")) throw new Error("served identity does not match candidate");
  const adaptiveBefore = await verifyAdaptiveIntakeConfig("before");
  adaptiveWithheld = adaptiveBefore.withheld;
  browser = await puppeteer.launch({ executablePath: executable(), headless: true, args: ["--no-sandbox"] });
  await researchContextJourneys(browser);
  const page = await browser.newPage();
  await blockExternal(page);
  page.on("request", request => {
    const url = new URL(request.url());
    if (/\/(?:api\/web\/lead|\.netlify\/functions\/lead)$/.test(url.pathname)) {
      report.leadRequests.push({ method: request.method(), url: request.url() });
    }
  });
  for (const journey of journeys) {
    const row = { id: journey.id, direct: journey.direct, homeContainer: journey.homeContainer, homeHref: journey.homeHref, viewportChecks: [] }; report.journeys.push(row);
    for (const [width, height] of viewports) {
      await page.setViewport({ width, height, deviceScaleFactor: 1 });
      const response = await page.goto(routeUrl(journey.direct, `${journey.id}-${width}`), { waitUntil: "domcontentloaded" });
      const fragment = new URL(journey.direct, base).hash;
      const current = facts(page, fragment); const data = await current;
      const context = { journey: journey.id, route: journey.direct, viewport: `${width}x${height}` };
      if (journey.id === "outra_demanda_tecnica") {
        await page.waitForFunction(() => document.querySelector("#formulario-contato")?.dataset.formReady === "true");
        const generic = await page.evaluate(() => ({ stage: document.querySelector("#estagio")?.value, journey: document.querySelector('[name="jornada"]')?.value, theme: document.querySelector('[name="tema"]')?.value || "" }));
        required("journey_generic_contact_has_no_preselected_need", generic.stage === "" && generic.journey === "" && generic.theme === "", JSON.stringify(generic), context);
      }
      required("journey_direct_status", response?.status() === 200, String(response?.status()), context);
      if (fragment) required("journey_direct_fragment", await page.$(fragment).then(Boolean), fragment, context);
      let nextStepReached = data.activeForm || data.triageLink || data.formLink || Object.values(data.channels).some(Boolean);
      if (journey.id === "legacy_project_fragment") {
        // The stable legacy fragment explains the discipline, then hands off
        // through its visible link to the substantive project landing.
        const explanationRoute = "/projetos-complementares-engenharia/";
        const explanationVisible = await page.evaluate((route) => {
          const link = document.querySelector(`#servico-projeto a[href="${route}"]`);
          const rect = link?.getBoundingClientRect();
          return Boolean(link && rect.width > 0 && rect.height > 0 && getComputedStyle(link).visibility !== "hidden");
        }, explanationRoute);
        required("journey_legacy_explanation_link", explanationVisible, explanationRoute, context);
        const followPage = await browser.newPage();
        try {
          await followPage.setViewport({ width, height, deviceScaleFactor: 1 });
          await blockExternal(followPage);
          const followResponse = await followPage.goto(routeUrl(explanationRoute, `legacy-follow-${width}`), { waitUntil: "domcontentloaded" });
          const followFacts = await facts(followPage);
          nextStepReached = explanationVisible && followResponse?.status() === 200 && Object.values(followFacts.channels).every(Boolean) && !followFacts.overflow;
          required("journey_legacy_explanation_terminal_channels", nextStepReached, JSON.stringify(followFacts), { ...context, route: explanationRoute });
        } finally { await followPage.close(); }
      }
      required("journey_direct_next_step", nextStepReached, JSON.stringify(data), context);
      if (journey.direct === softwareConsultation) {
        required("journey_software_direct_consultation", data.channels.whatsapp && data.channels.email
          && !data.activeForm && !data.formLink && !data.triageLink, JSON.stringify(data), context);
      }
      if (adaptiveWithheld && ["/triagem-tecnica/#obra-imovel", "/triagem-tecnica/#pericia-avaliacao", "/triagem-tecnica/#sst", "/triagem-tecnica/", "/quantitativos-orcamento-obras/", "/inspecao-diagnostico-edificacoes/", "/assistencia-tecnica-pericial-engenharia/", "/seguranca-trabalho-apoio-tecnico/"].includes(journey.direct)) {
        required("journey_withheld_has_three_direct_channels", Object.values(data.channels).every(Boolean) && !data.activeForm, JSON.stringify(data), context);
      }
      required("journey_no_required_cnpj", data.cnpjRequired === 0, JSON.stringify(data), context);
      required("journey_no_overflow", !data.overflow, JSON.stringify(data), context);
      required("journey_accessible_control_names", (await unnamedInteractiveNodes(page)) === 0, "browser AX tree", context);
      row.viewportChecks.push({ viewport: context.viewport, status: response?.status(), overflow: data.overflow, channels: data.channels, activeForm: data.activeForm });
    }
    await page.setViewport({ width: 390, height: 844 }); await page.goto(routeUrl(journey.direct, `${journey.id}-keyboard`), { waitUntil: "domcontentloaded" });
    required("journey_keyboard_reaches_action", await focusableContextAction(page), journey.direct, { journey: journey.id, route: journey.direct, viewport: "390x844" });
    // At 200% browser zoom a 1366px desktop layout has roughly 683 CSS px of
    // available width.  Use that reflow width, rather than a pinch-zoom scale.
    await page.setViewport({ width: 683, height: 450 }); await page.goto(routeUrl(journey.direct, `${journey.id}-zoom`), { waitUntil: "domcontentloaded" });
    const zoomed = await facts(page, new URL(journey.direct, base).hash); required("journey_zoom_200_reflow_no_overflow", !zoomed.overflow, JSON.stringify(zoomed), { journey: journey.id, route: journey.direct, viewport: "1366@200%-equivalent(683css)" });
    await page.goto(routeUrl("/", `${journey.id}-home`), { waitUntil: "domcontentloaded" });
    // Reach header entries through the controls in the visible navigation.
    // Opening the mobile shell alone does not expose a grouped destination.
    if (journey.homeContainer === "inicio") {
      const menu = await page.$('#inicio .menu-toggle');
      const mobile = Boolean(menu && await menu.evaluate(button => button.getBoundingClientRect().width > 0));
      if (mobile) {
        await menu.focus();
        await page.keyboard.press("Enter");
      }
      if (journey.id === "condominio_contratacao") {
        const navigation = mobile ? '#inicio .mobile-nav' : '#inicio .desktop-nav';
        const group = `${navigation} [data-nav-group="servicos"]`;
        const summary = await page.waitForSelector(`${group} > summary`, { visible: true });
        await summary.focus();
        await page.keyboard.press("Enter");
        await page.waitForFunction(selector => document.querySelector(selector)?.open, {}, group);
      }
    }
    let homeLink = null;
    for (const candidate of await page.$$(`#${journey.homeContainer} ${journey.homeSelector}`)) {
      if (await candidate.evaluate(anchor => { const box = anchor.getBoundingClientRect(); const style = getComputedStyle(anchor); return box.width > 0 && box.height > 0 && style.display !== "none" && style.visibility !== "hidden"; })) { homeLink = candidate; break; }
    }
    const homeVisible = Boolean(homeLink);
    required("journey_home_entry_link", Boolean(homeVisible), `${journey.homeContainer} ${journey.homeSelector}`, { journey: journey.id, route: "/" });
    if (!homeLink) continue;
    const href = await homeLink.evaluate(a => a.getAttribute("href"));
    required("journey_home_entry_internal", (href.startsWith("/") && !href.startsWith("//")) || href.startsWith("#"), href, { journey: journey.id, route: "/" });
    required("journey_home_entry_matches_explanation", new URL(href, base).pathname === new URL(journey.homeHref, base).pathname && new URL(href, base).hash === new URL(journey.homeHref, base).hash, `${href} != ${journey.homeHref}`, { journey: journey.id, route: "/" });
    await homeLink.click();
    const expectedHome = new URL(href, base);
    await page.waitForFunction(expected => location.pathname === expected.pathname && location.hash === expected.hash, {}, { pathname: expectedHome.pathname, hash: expectedHome.hash });
    required("journey_home_actual_click", true, href, { journey: journey.id, route: "/" });
    const homeResult = await page.goto(routeUrl(href, `${journey.id}-home-destination`), { waitUntil: "domcontentloaded" });
    required("journey_home_entry_destination", homeResult?.status() === 200, `${href}: ${homeResult?.status()}`, { journey: journey.id, route: "/" });
    const discovery = await facts(page, new URL(href, base).hash);
    required("journey_home_destination_next_step", discovery.activeForm || discovery.triageLink || discovery.formLink || Object.values(discovery.channels).some(Boolean), JSON.stringify(discovery), { journey: journey.id, route: href });
    if (journey.secondHref) {
      const secondSelector = journey.id === "assistencia_trabalhista"
        ? 'main a[data-hub-link="servicos-sst-labor-assistance"]'
        : journey.id === "edital"
          ? `#situacao-edital + li article.corporate-service-row a[href="${journey.secondHref}"]`
          : journey.direct === softwareConsultation
            ? `main #servico-software a[href="${softwareRoute}"]`
            : `main a[href="${journey.secondHref}"]`;
      const secondLink = await page.$(secondSelector);
      if (journey.id === "edital") {
        const bidderRole = secondLink && await secondLink.evaluate(anchor =>
          anchor.closest("article")?.querySelector("h3")?.textContent.trim() === "Decidir se disputa o edital");
        required("journey_edital_second_link_belongs_to_bidder_offer", Boolean(bidderRole), "edital choice must stay in its bidder offer row", { journey: journey.id, route: href });
        if (secondLink) {
          // A visible link elsewhere must not conceal loss of the actual
          // bidder offer. Restore the DOM before the real navigation.
          const rejectsMovedLink = await page.evaluate((selector, target) => {
            const actual = document.querySelector(selector);
            if (!actual) return false;
            const original = actual.getAttribute("href");
            const decoy = document.createElement("a");
            decoy.href = target;
            decoy.textContent = "Counterproof: unrelated destination";
            document.querySelector("main").prepend(decoy);
            actual.removeAttribute("href");
            const rejected = !document.querySelector(selector)
              && document.querySelector(`main a[href="${target}"]`) === decoy;
            actual.setAttribute("href", original);
            decoy.remove();
            return rejected;
          }, secondSelector, journey.secondHref);
          required("journey_edital_rejects_unrelated_same_href_decoy", rejectsMovedLink, "moving the offer link to another section must fail its scoped selector", { journey: journey.id, route: href });
        }
      }
      const visibleSecond = secondLink && await secondLink.evaluate(anchor => { const rect = anchor.getBoundingClientRect(); return rect.width > 0 && rect.height > 0 && getComputedStyle(anchor).visibility !== "hidden"; });
      required("journey_second_navigation_visible", Boolean(visibleSecond), journey.secondHref, { journey: journey.id, route: href });
      if (visibleSecond) {
        const expected = new URL(journey.secondHref, new URL(href, base));
        // The URL can change before the destination has a body to inspect.
        await Promise.all([
          page.waitForNavigation({ waitUntil: "domcontentloaded" }),
          secondLink.click(),
        ]);
        await page.waitForFunction(({ pathname, hash }) => location.pathname === pathname && location.hash === hash,
          {}, { pathname: expected.pathname, hash: expected.hash });
        const destination = await facts(page, expected.hash);
        required("journey_two_clicks_destination_next_step", destination.activeForm || destination.triageLink || destination.formLink || Object.values(destination.channels).some(Boolean), JSON.stringify(destination), { journey: journey.id, route: journey.direct });
        if (journey.id === "assistencia_trabalhista") {
          // The services hub now hands this need to its canonical specialist
          // page. Exercise the page's scoped, contextual form CTA before
          // checking the home form; a same-href link elsewhere must not stand
          // in for the service owner's handoff.
          const formCtaSelector = 'main a[data-cta-id="assistencia-tecnica-pericia-trabalhista-contact-calm"]';
          const formCta = await page.$(formCtaSelector);
          const formHandoff = formCta && await formCta.evaluate(anchor => {
            const rect = anchor.getBoundingClientRect();
            return {
              visible: rect.width > 0 && rect.height > 0 && getComputedStyle(anchor).visibility !== "hidden",
              href: anchor.getAttribute("href"),
              journey: anchor.getAttribute("data-journey"),
              family: anchor.getAttribute("data-route-family"),
              theme: anchor.getAttribute("data-tema"),
            };
          });
          required(
            "journey_labor_sst_scoped_form_handoff",
            formHandoff?.visible === true
              && formHandoff.href === "/#contato"
              && formHandoff.journey === "pericia"
              && formHandoff.family === "assistencia-tecnica-pericia-trabalhista"
              && formHandoff.theme === "Assistência técnica trabalhista em SST",
            JSON.stringify(formHandoff),
            { journey: journey.id, route: journey.secondHref },
          );
          if (!formHandoff?.visible) continue;
          await formCta.click();
          await page.waitForFunction(expected => location.pathname === expected.pathname && location.hash === expected.hash, {}, { pathname: "/", hash: "#contato" });
          await page.waitForFunction(() => document.querySelector("#formulario-contato")?.dataset.formReady === "true");
          const context = await page.evaluate(() => { const f = document.querySelector("#formulario-contato"); const v = name => f.querySelector(`[name="${name}"]`)?.value || ""; return { journey: v("jornada"), theme: v("tema"), firstOrigin: v("origem"), sourceFamily: v("source_origin_route_family"), routeFamily: v("route_family"), asset: v("asset_id"), consent: f.querySelector('[name="consentimento"]')?.checked || false }; });
          required("journey_labor_sst_contact_preserves_specific_context", context.journey === "pericia" && context.theme === "Assistência técnica trabalhista em SST" && context.sourceFamily === "assistencia-tecnica-pericia-trabalhista" && context.routeFamily === "home" && context.asset === "home-institutional" && !context.consent, JSON.stringify(context), { journey: journey.id, route: "/#contato" });
        }
      }
    }
  }
  // Exercise the actual home form without submitting it. Each scenario must
  // pass step-one validation with only name, one contact channel and the
  // visitor's situation. Size, budget, documents, company and CNPJ are not
  // prerequisites. The free context remains in the form and is never copied
  // into analytics.
  await page.setViewport({ width: 390, height: 844 });
  for (const scenario of intakeScenarios) {
    await page.goto(routeUrl("/", `intake-${scenario.id}`), { waitUntil: "domcontentloaded" });
    await page.waitForFunction(() => document.querySelector("#formulario-contato")?.dataset.formReady === "true");
    const syntheticName = `Teste controlado ${scenario.id}`;
    const syntheticEmail = `qa-${scenario.id}@example.invalid`;
    const syntheticCompany = ["empresa", "condominio", "orgao_publico"].includes(scenario.audience) ? `Organização sintética ${scenario.id}` : "";
    const contextToken = `CENARIO_${scenario.id.toUpperCase()}`;
    const userNeed = `${contextToken}. Público ${scenario.audience}; porte ${scenario.size}; orçamento ${scenario.budget}; documentos ${scenario.docs}. Necessidade técnica descrita sem dado real.`;
    await page.type("#nome", syntheticName);
    await page.type("#email", syntheticEmail);
    await page.select("#estagio", scenario.stage);
    // The anti-abuse widget is inserted into step one asynchronously in the
    // production artifact and shifts the layout after the fields are filled.
    // Click only once the "next" control is scrolled into view, its box has
    // stopped moving and it is the element under its own centre; otherwise a
    // click issued during the shift lands on a neighbouring control and the
    // probe reports a transition failure the form did not cause.
    await page.waitForFunction(() => {
      const next = document.querySelector("[data-form-next]");
      if (!next) return false;
      next.scrollIntoView({ block: "center", behavior: "instant" });
      const rect = next.getBoundingClientRect();
      const key = `${Math.round(rect.top)}:${Math.round(rect.left)}`;
      const stable = next.dataset.probeLastBox === key;
      next.dataset.probeLastBox = key;
      const hit = document.elementFromPoint(rect.left + rect.width / 2, rect.top + rect.height / 2);
      return stable && Boolean(hit && (hit === next || next.contains(hit)));
    }, { polling: 250, timeout: 15000 });
    const transitionBefore = await formStepTransitionDiagnostics(page);
    await page.click("[data-form-next]");
    try {
      await page.waitForSelector('#form-step-2.is-active');
    } catch (error) {
      const transitionAfter = await formStepTransitionDiagnostics(page);
      const message = error instanceof Error ? error.message : String(error);
      throw new Error(`home form step transition did not activate; diagnostics=${JSON.stringify({ before: transitionBefore, after: transitionAfter })}; ${message}`);
    }
    // The UI intentionally focuses the new step after two animation frames.
    // Wait for that accessibility transition before typing; otherwise its
    // delayed focus can steal the first keystrokes from the target field and
    // make the probe report a preservation bug that the form did not cause.
    await page.waitForFunction(() => {
      const step = document.querySelector("#form-step-2.is-active");
      return Boolean(step && step.contains(document.activeElement));
    });
    if (syntheticCompany) {
      await page.click("#empresa");
      await page.type("#empresa", syntheticCompany);
    }
    await page.click("#mensagem");
    await page.type("#mensagem", userNeed);
    const state = await page.evaluate(({ scenario, syntheticName, syntheticEmail, syntheticCompany, contextToken, userNeed }) => {
      const form = document.querySelector("#formulario-contato");
      const requiredFields = [...form.querySelectorAll("[required]")].map(field => field.getAttribute("name") || field.id);
      const channels = form.querySelector("[data-situation-channels]");
      const route = form.querySelector("[data-situation-route]");
      const whatsapp = form.querySelector("[data-situation-whatsapp]");
      const next = form.querySelector("[data-situation-next]");
      const detail = form.querySelector("[data-situation-detail]");
      const b2g = form.querySelector("[data-b2g-qualification]");
      const analytics = JSON.stringify(window.dataLayer || []);
      const forbiddenAnalyticsValues = [syntheticName, syntheticEmail, syntheticCompany, contextToken, userNeed].filter(Boolean);
      const analyticsEvents = (window.dataLayer || []).map(event => event.event).filter(Boolean);
      return {
        step2Active: document.querySelector("#form-step-2")?.classList.contains("is-active") === true,
        selectedStage: form.querySelector("#estagio")?.value || "",
        hiddenJourney: form.querySelector("#jornada-hidden")?.value || "",
        successDestination: form.getAttribute("data-success-destination") || "",
        message: form.querySelector("#mensagem")?.value || "",
        company: form.querySelector("#empresa")?.value || "",
        requiredFields,
        hasCnpjField: Boolean(form.querySelector('[name*="cnpj" i], [id*="cnpj" i]')),
        hasFileField: Boolean(form.querySelector('input[type="file"]')),
        b2gHidden: Boolean(b2g?.hidden && b2g?.hasAttribute("inert")),
        nextVisible: Boolean(next && !next.hidden),
        nextText: next?.textContent?.trim() || "",
        detailVisible: Boolean(detail && !detail.hidden),
        detailText: detail?.textContent?.trim() || "",
        channelsVisible: Boolean(channels && !channels.hidden),
        routeHref: route?.getAttribute("href") || "",
        whatsappHref: whatsapp?.getAttribute("href") || "",
        analyticsContainsPrivateInput: forbiddenAnalyticsValues.some(value => analytics.includes(value)),
        analyticsSubmitOrSuccess: analyticsEvents.some(event => ["lead_form_submit", "lead_form_success", "lead_persisted"].includes(event)),
        exclusionCopy: /recusad[oa]|não atendemos|fora (?:da|de) (?:atuação|escopo)|incompatível/i.test(`${next?.textContent || ""} ${detail?.textContent || ""}`),
        scenario,
      };
    }, { scenario, syntheticName, syntheticEmail, syntheticCompany, contextToken, userNeed });
    const context = { scenario: scenario.id, audience: scenario.audience, size: scenario.size, budget: scenario.budget, docs: scenario.docs, route: "/" };
    required("intake_step_one_accepts_minimum_fields", state.step2Active, JSON.stringify(state), context);
    required("intake_need_and_audience_are_preserved", state.selectedStage === scenario.stage && state.hiddenJourney === scenario.journey && state.successDestination === "/obrigado" && state.message === userNeed && state.company === syntheticCompany, JSON.stringify(state), context);
    required("intake_company_budget_documents_and_cnpj_not_required", !state.hasCnpjField && !state.hasFileField && !state.requiredFields.some(name => /cnpj|empresa|faixa|risco|or[cç]amento|document|maturidade/i.test(name)), JSON.stringify(state.requiredFields), context);
    required("intake_contextual_next_step", state.nextVisible && state.detailVisible && scenario.nextTerms.every(term => state.nextText.toLocaleLowerCase("pt-BR").includes(term.toLocaleLowerCase("pt-BR"))) && !state.exclusionCopy, JSON.stringify({ next: state.nextText, detail: state.detailText }), context);
    required("intake_contextual_direct_channels", state.channelsVisible && state.routeHref === scenario.route && /^https:\/\/wa\.me\/5548988344559\?text=/.test(state.whatsappHref) && state.b2gHidden, JSON.stringify({ route: state.routeHref, whatsapp: state.whatsappHref, b2gHidden: state.b2gHidden }), context);
    required("intake_no_private_input_in_analytics", !state.analyticsContainsPrivateInput && !state.analyticsSubmitOrSuccess, JSON.stringify(state), context);
    report.intakeScenarios.push({ ...context, selectedStage: state.selectedStage, journey: state.hiddenJourney, nextText: state.nextText, routeHref: state.routeHref, requiredFields: state.requiredFields, leadSubmitted: false });
  }
  required("intake_no_lead_request_or_fake_persistence", report.leadRequests.length === 0, JSON.stringify(report.leadRequests), { route: "/", scenarios: intakeScenarios.length });
  if (adaptiveWithheld) {
    await page.setViewport({ width: 390, height: 844 });
    for (const route of ["/triagem-tecnica/", "/quantitativos-orcamento-obras/"]) {
      await page.goto(routeUrl(route, "withheld"), { waitUntil: "domcontentloaded" });
      const data = await facts(page);
      required("journey_withheld_has_three_direct_channels", Object.values(data.channels).every(Boolean) && !data.activeForm, JSON.stringify(data), { route, viewport: "390x844" });
    }
  }
  // The exported runtime classifier is the one the form module calls.  Test
  // its safe default directly so a new/unlisted need cannot become B2G
  // operation merely because it lacks a dictionary entry.
  await page.goto(routeUrl("/", "unknown-stage"), { waitUntil: "domcontentloaded" });
  const unknownJourney = await page.evaluate(() => window.confengeStageToJourney?.("necessidade ainda não classificada"));
  required("journey_unknown_stage_is_not_b2g_operation", unknownJourney === "outro", String(unknownJourney), { route: "/", journey: "disciplina_nao_listada" });
  // A market answer is useful without capture. Its optional commercial action
  // must therefore be a contextual direct channel, not an in-page CTA loop.
  await page.setViewport({ width: 390, height: 844 });
  const marketRoute = "/inteligencia/valor-tipico-contratos-pavimentacao/";
  const marketResponse = await page.goto(routeUrl(marketRoute, "market-answer"), { waitUntil: "domcontentloaded" });
  const marketAction = await page.$('[data-ma-event="cta_click"][data-cta-id="veja-sua-empresa"]');
  required("market_answer_status", marketResponse?.status() === 200, String(marketResponse?.status()), { route: marketRoute });
  required("market_answer_contextual_action", Boolean(marketAction), "[data-ma-event=cta_click][data-cta-id=veja-sua-empresa]", { route: marketRoute });
  if (marketAction) {
    const href = await marketAction.evaluate(anchor => anchor.getAttribute("href") || "");
    const decoded = decodeURIComponent(href);
    required("market_answer_no_cta_loop", !["#cta", "#xray", ""].includes(href), href, { route: marketRoute });
    required("market_answer_contextual_whatsapp", /^https:\/\/wa\.me\/5548988344559\?text=/.test(href) && /pavimentação/i.test(decoded) && /valor-tipico-contratos-pavimentacao/.test(decoded), href, { route: marketRoute });
  }
  // These are isolated browser-state fixtures, never evidence of a real lead.
  // Direct links and forged query strings must not manufacture confirmation.
  for (const route of ["/obrigado.html", "/obrigado-contrato.html", "/obrigado-edital.html", "/obrigado-operacao.html"]) {
    const fixture = "lead-0123456789abcdef0123456789a";
    for (const state of ["direct", "query_only", "mismatch", "matching_session"]) {
      await page.goto(routeUrl(route, "confirmation-setup"), { waitUntil: "domcontentloaded" });
      await page.evaluate(({ state, fixture }) => {
        sessionStorage.removeItem("confenge_last_receipt");
        sessionStorage.removeItem("confenge_last_receipt_destination");
        if (state === "matching_session") {
          sessionStorage.setItem("confenge_last_receipt", fixture);
          sessionStorage.setItem("confenge_last_receipt_destination", location.pathname.replace(/\.html$/, ""));
        }
        if (state === "mismatch") sessionStorage.setItem("confenge_last_receipt", "lead-fffffffffffffffffffffffffff");
      }, { state, fixture });
      const url = new URL(route, base);
      if (state !== "direct") url.searchParams.set("receipt", fixture);
      const response = await page.goto(url.href, { waitUntil: "domcontentloaded" });
      const status = await page.evaluate(() => ({
        success: document.body.getAttribute("data-lead-success") === "1",
        receiptVisible: document.getElementById("receipt-id")?.hidden === false,
        title: document.getElementById("confirmation-title")?.textContent || "",
      }));
      const expected = state === "matching_session";
      required("confirmation_receipt_state", response?.status() === 200 && status.success === expected && status.receiptVisible === expected && (expected || !/recebemos|recebido|enviado com sucesso/i.test(status.title)), JSON.stringify({ state, ...status }), { route });
    }
  }
  // Essential contact content must survive without JavaScript, including the
  // direct consultation route that does not depend on a form.
  const noJs = await browser.newPage(); await noJs.setJavaScriptEnabled(false);
  await blockExternal(noJs);
  for (const route of ["/triagem-tecnica/", "/quantitativos-orcamento-obras/", "/servicos/", softwareConsultation]) {
    const response = await noJs.goto(routeUrl(route, "js-off"), { waitUntil: "domcontentloaded" });
    const data = await facts(noJs, new URL(route, base).hash);
    const status = response?.status();
    required("journey_js_off_essential_content", hasEssentialContactResponse(status, data), JSON.stringify({ status, ...data }), { route });
    if (route === softwareConsultation) {
      required("journey_software_js_off_direct_channels", data.channels.whatsapp && data.channels.email && !data.activeForm,
        JSON.stringify(data), { route });
    }
  }
  if (server) {
    const mutationsBefore = report.requestSafety.mutation_attempted;
    const leadsBefore = report.leadRequests.length;
    const response = await noJs.goto(new URL("/__test/no-js-contact-404/", base).href, { waitUntil: "domcontentloaded" });
    const data = await facts(noJs);
    const status = response?.status();
    required("journey_js_off_404_contact_control", status === 404 && data.channels.email === true && !hasEssentialContactResponse(status, data), JSON.stringify({ status, ...data }));
    required("journey_js_off_404_control_no_mutation", report.requestSafety.mutation_attempted === mutationsBefore && report.leadRequests.length === leadsBefore, JSON.stringify({ mutation_attempted: report.requestSafety.mutation_attempted - mutationsBefore, lead_requests: report.leadRequests.length - leadsBefore }));
  }
  await noJs.close();
  required("journey_all_mutation_requests_blocked", report.requestSafety.mutation_attempted === report.requestSafety.mutation_blocked, JSON.stringify(report.requestSafety));
  if (!await verifyServedIdentity("after")) throw new Error("served identity changed during journeys");
  await verifyAdaptiveIntakeConfig("after", adaptiveBefore.snapshot);
} catch (error) {
  record("journey_harness_runtime", false, error instanceof Error ? error.stack : String(error));
} finally { if (browser) await browser.close(); if (server) await new Promise(done => server.close(done)); }
report.ok = report.failures.length === 0; report.executed = { journeys_started: report.journeys.length, viewport_route_checks: report.journeys.reduce((total, row) => total + row.viewportChecks.length, 0), intake_scenarios_completed: report.intakeScenarios.length, intake_scenario_checks: report.checks.filter(row => row.name.startsWith("intake_")).length, lead_requests_observed: report.leadRequests.length, check_count: report.checks.length, failure_count: report.failures.length };
await import("node:fs/promises").then(fs => fs.writeFile(join(reportDir, "report.json"), JSON.stringify(report, null, 2)));
if (!report.ok) { console.error("CONTACT_JOURNEYS_FAIL", JSON.stringify(report.failures)); process.exit(1); }
console.log("CONTACT_JOURNEYS_OK", JSON.stringify(report.executed));
