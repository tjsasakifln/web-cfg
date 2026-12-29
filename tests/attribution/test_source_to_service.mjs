/**
 * Drive shipped click/track, collector admit, and aggregator for #153.
 * Fixtures are current HTML data attributes / href — this file does not edit pages.
 */
import fs from "fs";
import path from "path";
import vm from "vm";
import { createRequire } from "module";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, "../..");
const require = createRequire(import.meta.url);
const contract = require(path.join(root, "netlify/functions/lib/event-contract.cjs"));
const collect = require(path.join(root, "netlify/functions/collect.cjs"));
const agg = require(path.join(root, "netlify/functions/lib/analytics-agg.cjs"));
const sourceToService = require(path.join(root, "netlify/functions/lib/source-to-service.cjs"));

const MIN_FIELDS = [
  "source_path",
  "source_asset_id",
  "source_asset_family",
  "destination_path",
  "destination_service_id",
  "cta_id",
  "route_family",
  "event_id",
  "schema_version",
];

function fail(msg, extra) {
  console.error("FAIL", msg, extra ? JSON.stringify(extra, null, 2) : "");
  process.exit(1);
}

function parseOpenTag(tag) {
  const attrs = {};
  const re = /([a-zA-Z0-9:_-]+)=["']([^"']*)["']/g;
  let m;
  while ((m = re.exec(tag))) attrs[m[1]] = m[2];
  return attrs;
}

function bodyAttrs(html) {
  const m = html.match(/<body\b[^>]*>/i);
  return m ? parseOpenTag(m[0]) : {};
}

function findAnchor(html, pred) {
  const re = /<a\b[^>]*>/gi;
  let m;
  while ((m = re.exec(html))) {
    const attrs = parseOpenTag(m[0]);
    if (pred(attrs)) return attrs;
  }
  return null;
}

function htmlOf(rel) {
  const full = path.join(root, rel);
  if (!fs.existsSync(full)) fail("missing_html_fixture", rel);
  return fs.readFileSync(full, "utf8");
}

function makeEl(attrMap, text) {
  const clickFns = [];
  const attrs = { ...attrMap };
  return {
    attrs,
    textContent: text || "CTA",
    classList: { contains: () => false },
    getAttribute(name) {
      if (Object.prototype.hasOwnProperty.call(attrs, name)) return attrs[name];
      return null;
    },
    setAttribute(name, value) {
      attrs[name] = String(value);
    },
    closest() {
      return null;
    },
    addEventListener(type, fn) {
      if (type === "click") clickFns.push(fn);
    },
    click() {
      const evt = { preventDefault() {} };
      for (const fn of clickFns) fn(evt);
    },
    _clicks: clickFns,
  };
}

function driveScript({ pathname, body, hrefEls, namedEls, waEls, mailEls, telEls }) {
  const dataLayer = [];
  const fetches = [];
  const bodyEl = {
    classList: { add() {}, remove() {} },
    getAttribute(name) {
      return (body && body[name]) || null;
    },
  };
  const document = {
    readyState: "complete",
    body: bodyEl,
    documentElement: { scrollHeight: 2000, classList: { replace() {} } },
    head: { appendChild() {} },
    referrer: "",
    querySelector: () => null,
    querySelectorAll(sel) {
      const s = String(sel || "");
      if (s.includes("wa.me")) return waEls || [];
      if (s.includes("mailto")) return mailEls || [];
      if (s.includes("tel:") || s.includes("sms:")) return telEls || [];
      if (s === "a[href]") return hrefEls || [];
      if (s === "[data-event-name]") return namedEls || [];
      return [];
    },
    getElementById: () => null,
    addEventListener: () => {},
    createElement: () => ({ setAttribute() {}, querySelector: () => null }),
  };
  const storage = new Map();
  const windowObj = {
    dataLayer,
    matchMedia: () => ({ matches: false }),
    location: { pathname, search: "", hash: "" },
    document,
    addEventListener: () => {},
    innerHeight: 800,
    scrollY: 0,
    innerWidth: 1200,
    sessionStorage: {
      getItem: (k) => (storage.has(k) ? storage.get(k) : null),
      setItem: (k, v) => storage.set(k, String(v)),
    },
    CONFENGE_DEBUG_ANALYTICS: false,
    fetch: async (url, opts) => {
      fetches.push({ url, body: opts && opts.body });
      return { ok: true, status: 202 };
    },
    setTimeout: (fn) => {
      fn();
      return 0;
    },
    clearTimeout: () => {},
  };
  windowObj.window = windowObj;
  const sandbox = {
    window: windowObj,
    document,
    console,
    URLSearchParams,
    URL,
    setTimeout: windowObj.setTimeout,
    clearTimeout: windowObj.clearTimeout,
    fetch: windowObj.fetch,
    navigator: {},
  };
  vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(path.join(root, "script.js"), "utf8"), sandbox);
  const track = sandbox.window.confengeTrack;
  if (typeof track !== "function") fail("confengeTrack_missing", pathname);
  const api = sandbox.window.__CONFENGE_EVENT_CONTRACT;
  if (!api || typeof api.classifyTransition !== "function") fail("client_classify_missing");
  return { windowObj, track, api, fetches, dataLayer, document };
}

function transitionsOf(dataLayer) {
  return dataLayer.filter((e) => e.event === "content_to_service");
}

async function settleAnalyticsFlush() {
  // The browser client serializes a pending collector request before flushing
  // queued clicks. Let the mocked successful fetch settle without assuming a
  // synchronous transport.
  for (let i = 0; i < 6; i += 1) await Promise.resolve();
}

function flushedEvents(fetches) {
  const out = [];
  for (const f of fetches || []) {
    try {
      const body = JSON.parse(f.body);
      for (const ev of body.events || []) out.push(ev);
    } catch (_) { /* ignore */ }
  }
  return out;
}

function assertMinFields(ev, extra) {
  if (!ev) fail("missing_transition_event", extra);
  if (ev.source !== "CONFENGE_WEB") fail("source_not_confenge_web", ev);
  for (const key of MIN_FIELDS) {
    if (!Object.prototype.hasOwnProperty.call(ev, key)) fail("missing_min_field", { key, extra, ev });
  }
  if (ev.email || ev.phone || ev.cnpj || ev.document || ev.query || ev.nome) {
    fail("pii_on_transition", ev);
  }
}

async function postCollect(events) {
  return collect.handler({
    httpMethod: "POST",
    headers: { "content-type": "application/json", origin: "https://confenge.com.br" },
    body: JSON.stringify({ events }),
  });
}

// --- Lockstep maps ---
{
  const maps = contract.clientMaps();
  const script = fs.readFileSync(path.join(root, "script.js"), "utf8");
  const analyticsMod = fs.readFileSync(path.join(root, "js/modules/analytics.js"), "utf8");
  if (maps.source_to_service.unknown_service !== "UNKNOWN_SERVICE") {
    fail("registry_unknown_service", maps.source_to_service);
  }
  for (const [dest, id] of Object.entries(maps.source_to_service.destinations)) {
    if (!script.includes(dest) || !analyticsMod.includes(`'${dest}': '${id}'`)) {
      fail("client_dest_drift", { dest, id });
    }
  }
  const intentMatrix = JSON.parse(
    fs.readFileSync(path.join(root, "data/organic/bofu-intent-matrix.json"), "utf8"),
  );
  for (const row of intentMatrix.rows || []) {
    const route = row.canonical_service_route;
    if (maps.source_to_service.destinations[route] !== row.destination_service_id) {
      fail("canonical_service_missing_from_registry", {
        route,
        expected: row.destination_service_id,
        actual: maps.source_to_service.destinations[route] || null,
      });
    }
  }
  const caseTransition = sourceToService.classifyTransition({
    origin_path: "/casos/aditivo-art125-demonstrativo/",
    href: "/aditivos-obras-publicas/",
    attributes: { cta_id: "case-to-aditivos", route_family: "case" },
  });
  if (caseTransition.kind !== "transition" || caseTransition.event !== "content_to_service") {
    fail("case_origin_not_transition", caseTransition);
  }
  const panoramaTransition = sourceToService.classifyTransition({
    origin_path: "/panorama-mercado-obras-publicas/",
    href: "/diagnostico-b2g-expansao/",
    attributes: { cta_id: "panorama-to-diagnostico", route_family: "panorama" },
  });
  if (panoramaTransition.destination_service_id !== "diagnostico-b2g-expansao") {
    fail("paid_offer_destination_unknown", panoramaTransition);
  }
  if (!contract.ENVELOPE_ID_KEYS.has("event_id")) fail("event_id_not_envelope");
}

// --- Named HTML journeys ---
const journeys = [
  ...[
    ["automatizar-planilhas-de-engenharia", "planilhas"],
    ["automacao-cad-bim", "cad-bim"],
  ].map(([slug, guide]) => ({
    name: `software_guide_${guide}`,
    html: `conteudos/${slug}/index.html`,
    pathname: `/conteudos/${slug}/`,
    pick: (a) => a["data-cta-id"] === `engineering-software-${guide}-service`,
    expectDest: "/servicos/software-sob-medida-engenharia/",
    expectService: "engineering-software-custom",
    expectAsset: slug,
    expectFamily: "editorial",
  })),
  ...[
    ["memorial-de-calculo", "/revisao-tecnica-projetos-engenharia/", "revisao-tecnica-projetos-engenharia"],
    ["propriedades-de-secoes", "/projetos/estruturas/", "engineering-projects-structures"],
    ["secao-de-concreto-armado", "/projeto-estrutural-concreto-armado/", "structural-project-concrete"],
    ["trelicas-e-porticos", "/projetos/estruturas/", "engineering-projects-structures"],
    ["geotecnia-cpt-estacas", "/projetos/estruturas/", "engineering-projects-structures"],
    ["conforto-termico", "/projetos/instalacoes/", "engineering-projects-installations"],
    ["energia-solar-fotovoltaica", "/projeto-eletrico/", "installation-project-electrical"],
    ["modelador-parametrico-3d", "/projetos/coordenacao-multidisciplinar/", "engineering-projects-coordination"],
  ].map(([slug, destination, service]) => ({
    name: `tool_service_${slug}`,
    html: `ferramentas/${slug}/index.html`,
    pathname: `/ferramentas/${slug}/`,
    pick: (a) => a.href === destination && a["data-cta-id"] === `tool-service-${slug}`,
    expectDest: destination,
    expectService: service,
    expectAsset: slug,
    expectFamily: "tool",
  })),
  {
    name: "cad_project_review",
    html: "cad/index.html",
    pathname: "/cad/",
    pick: (a) => a.href === "/revisao-tecnica-projetos-engenharia/",
    expectDest: "/revisao-tecnica-projetos-engenharia/",
    expectService: "revisao-tecnica-projetos-engenharia",
    expectAsset: "cad",
    expectFamily: "tool",
  },
  {
    name: "bim_quantity_service",
    html: "bim/index.html",
    pathname: "/bim/",
    pick: (a) => a.href === "/quantitativos-orcamento-obras/",
    expectDest: "/quantitativos-orcamento-obras/",
    expectService: "quantitativos-orcamento-obras",
    expectAsset: "bim",
    expectFamily: "tool",
  },
  {
    name: "servicos_avaliacao_urbana",
    html: "servicos/index.html",
    pathname: "/servicos/",
    pick: (a) => a.href === "/avaliacao-imoveis-urbanos/" && a["data-hub-link"] === "servicos-avaliacao",
    expectDest: "/avaliacao-imoveis-urbanos/",
    expectService: "avaliacao-imoveis-urbanos",
    expectAsset: "corporate_services_hub_v1",
    expectFamily: "hub",
  },
  {
    name: "servicos_assistencia_trabalhista_sst",
    html: "servicos/index.html",
    pathname: "/servicos/",
    pick: (a) => a.href === "/assistencia-tecnica-pericia-trabalhista/" && a["data-hub-link"] === "servicos-sst-labor-assistance",
    expectDest: "/assistencia-tecnica-pericia-trabalhista/",
    expectService: "assistencia-tecnica-pericia-trabalhista",
    expectAsset: "corporate_services_hub_v1",
    expectFamily: "hub",
  },
  {
    name: "condominio_inspecao",
    html: "engenharia-condominios/index.html",
    pathname: "/engenharia-condominios/",
    pick: (a) => a.href === "/inspecao-diagnostico-edificacoes/#fissuras-infiltracoes",
    expectDest: "/inspecao-diagnostico-edificacoes/",
    expectService: "inspecao-diagnostico-edificacoes",
    expectAsset: "engenharia-condominios",
    expectFamily: "hub",
  },
  {
    name: "condominio_assistencia_pericial",
    html: "engenharia-condominios/index.html",
    pathname: "/engenharia-condominios/",
    pick: (a) => a.href === "/assistencia-tecnica-pericial-engenharia/",
    expectDest: "/assistencia-tecnica-pericial-engenharia/",
    expectService: "assistencia-tecnica-pericial-engenharia",
    expectAsset: "engenharia-condominios",
    expectFamily: "hub",
  },
  {
    name: "sinapi_auditoria",
    html: "conteudos/sinapi-desonerado-nao-desonerado/index.html",
    pathname: "/conteudos/sinapi-desonerado-nao-desonerado/",
    pick: (a) => a.href === "/auditoria-orcamento-licitacao/" && a["data-cta-id"] === "conferir-base-sinapi",
    expectDest: "/auditoria-orcamento-licitacao/",
    expectService: "auditoria-orcamento-licitacao",
    expectAsset: "sinapi-desonerado-nao-desonerado",
    expectFamily: "editorial",
  },
  {
    name: "limite_aditivos",
    html: "ferramentas/limite-acrescimos-supressoes/index.html",
    pathname: "/ferramentas/limite-acrescimos-supressoes/",
    pick: (a) => a.href === "/aditivos-obras-publicas/",
    expectDest: "/aditivos-obras-publicas/",
    expectService: "aditivos-obras-publicas",
    expectAsset: "limite-acrescimos-supressoes",
    expectFamily: "tool",
  },
  {
    name: "market_answer_diagnostico",
    html: "inteligencia/valor-tipico-contratos-pavimentacao/index.html",
    pathname: "/inteligencia/valor-tipico-contratos-pavimentacao/",
    pick: (a) => a.href === "/ferramentas/diagnostico-defesa-margem/" && a["data-cta-id"] === "analise-contrato",
    expectDest: "/ferramentas/diagnostico-defesa-margem/",
    expectService: "diagnostico-defesa-margem",
    expectAsset: "valor-tipico-contratos-pavimentacao",
    expectFamily: "market-answer",
  },
  {
    // #390: medicao/glosa has one commercial transfer route from the hub.
    name: "hub_servicos_medicoes_glosas",
    html: "servicos-obras-publicas/index.html",
    pathname: "/servicos-obras-publicas/",
    pick: (a) => a["data-cta-id"] === "hub-servicos-medicoes-glosas",
    expectDest: "/medicoes-glosas-obras-publicas/",
    expectService: "medicoes-glosas-obras-publicas",
    expectAsset: "servicos-obras-publicas",
    expectFamily: "hub",
  },
  {
    name: "hub_problemas_defesa_margem",
    html: "problemas-que-resolvemos/index.html",
    pathname: "/problemas-que-resolvemos/",
    pick: (a) => a["data-cta-id"] === "hub-problemas-defesa-margem",
    expectDest: "/defesa-margem-contratos-publicos/",
    expectService: "defesa-margem-contratos-publicos",
    expectAsset: "problemas-que-resolvemos",
    expectFamily: "hub",
  },
  {
    name: "hub_ferramentas_expansao",
    html: "ferramentas/index.html",
    pathname: "/ferramentas/",
    pick: (a) => a["data-cta-id"] === "ferramentas-hub-diagnostico-expansao",
    expectDest: "/diagnostico-b2g-expansao/",
    expectService: "diagnostico-b2g-expansao",
    expectAsset: "ferramentas-hub",
    expectFamily: "tool",
  },
];

const journeyResults = [];
for (const j of journeys) {
  const html = htmlOf(j.html);
  // Commercial journeys start in the page content. Shared navigation can
  // deliberately link to the same destination without being a conversion.
  const main = html.match(/<main\b[^>]*>[\s\S]*?<\/main>/i);
  if (!main) fail("html_main_missing", { name: j.name, file: j.html });
  const attrs = findAnchor(main[0], j.pick);
  if (!attrs) fail("html_anchor_missing", { name: j.name, file: j.html });
  if (attrs["data-navigation-link"] === "true") fail("journey_selected_navigation", j.name);
  const body = bodyAttrs(html);
  const el = makeEl(attrs, "CTA");
  const driven = driveScript({
    pathname: j.pathname,
    body,
    hrefEls: [el],
    namedEls: attrs["data-event-name"] ? [el] : [],
  });
  el.click();
  await settleAnalyticsFlush();
  const hits = transitionsOf(driven.dataLayer);
  if (hits.length !== 1) fail("journey_event_count", { name: j.name, count: hits.length, events: driven.dataLayer.map((e) => e.event) });
  if (driven.dataLayer.some((event) => /^lead_/.test(event.event))) {
    fail("service_navigation_claimed_lead", { name: j.name, events: driven.dataLayer });
  }
  const ev = hits[0];
  assertMinFields(ev, j.name);
  if (ev.destination_path !== j.expectDest) fail("journey_dest_path", { name: j.name, got: ev.destination_path, expect: j.expectDest });
  if (ev.destination_service_id !== j.expectService) fail("journey_dest_id", { name: j.name, got: ev.destination_service_id });
  if (ev.source_path !== j.pathname) fail("journey_source_path", { name: j.name, got: ev.source_path });
  if (ev.source_asset_id !== j.expectAsset) fail("journey_asset", { name: j.name, got: ev.source_asset_id });
  if (ev.source_asset_family !== j.expectFamily) fail("journey_family", { name: j.name, got: ev.source_asset_family });
  if (ev.destination_path.includes("?") || ev.destination_path.includes("#") || /https?:/i.test(ev.destination_path)) {
    fail("journey_dest_not_canonical", ev);
  }

  const flushed = flushedEvents(driven.fetches).filter((e) => e.event === "content_to_service");
  if (flushed.length !== 1) fail("journey_flush_count", { name: j.name, flushed });
  const payload = flushed[0];
  if (!payload.props || !payload.props.correlation_id) fail("journey_flush_no_correlation_id", payload);
  if (!payload.sid) fail("journey_flush_no_sid", payload);
  const admitted = contract.admitEvent(payload);
  if (!admitted.ok) fail("journey_admit_rejected", { name: j.name, admitted });
  if (admitted.event.event !== "content_to_service") fail("journey_admit_name", admitted.event);
  if (admitted.event.props.destination_service_id !== j.expectService) {
    fail("journey_admit_dest", admitted.event.props);
  }
  if (admitted.event.props.correlation_id !== payload.props.correlation_id) {
    fail("journey_admit_dropped_correlation", admitted.event.props);
  }
  const collectRes = await postCollect([payload]);
  const collectBody = JSON.parse(collectRes.body);
  if (collectRes.statusCode !== 202 || collectBody.accepted !== 1) {
    fail("journey_collect", { name: j.name, collectBody });
  }
  journeyResults.push({
    name: j.name,
    count: hits.length,
    destination_path: ev.destination_path,
    destination_service_id: ev.destination_service_id,
    event_id: ev.event_id,
    href: attrs.href,
    data_cta_id: attrs["data-cta-id"] || "",
    data_asset_id: attrs["data-asset-id"] || body["data-asset-id"] || "",
  });
}

// Moving between tools is discovery, even when CAD/BIM now have source families.
// Exercise real anchors and the emitted bundle as well as server classification.
for (const [origin, destination, cta] of [
  ["/cad/", "/bim/", "cad-ferramentas-bim"],
  ["/bim/", "/cad/", "bim-abrir-dwg"],
  ["/bim/", "/bim/web/ifc-excel.html", "bim-ifc-excel"],
]) {
  const html = htmlOf(`${origin.slice(1)}index.html`);
  const main = html.match(/<main\b[^>]*>[\s\S]*?<\/main>/i);
  const attrs = findAnchor(main[0], (a) => a.href === destination && a["data-cta-id"] === cta);
  if (!attrs) fail("tool_discovery_anchor_missing", { origin, destination });
  const el = makeEl(attrs, "Abrir ferramenta");
  const driven = driveScript({
    pathname: origin, body: bodyAttrs(html), hrefEls: [el],
    namedEls: attrs["data-event-name"] ? [el] : [],
  });
  el.click();
  await settleAnalyticsFlush();
  if (transitionsOf(driven.dataLayer).length || flushedEvents(driven.fetches).some((event) => event.event === "content_to_service")) {
    fail("tool_discovery_became_service", { origin, destination, events: driven.dataLayer });
  }
  if (sourceToService.classifyTransition({ origin_path: origin, href: destination }).event === "content_to_service") {
    fail("server_tool_discovery_became_service", { origin, destination });
  }
}

const guidesHtml = htmlOf("conteudos/index.html");
const sequencesPath = "/sequencias-tecnicas/";
const sequencesAnchor = findAnchor(guidesHtml, (attrs) => attrs.href === sequencesPath);
if (!sequencesAnchor) fail("sequences_discovery_anchor_missing");
const sequencesLink = makeEl(sequencesAnchor, "Sequências técnicas");
const sequencesAnalytics = driveScript({
  pathname: "/conteudos/", body: bodyAttrs(guidesHtml), hrefEls: [sequencesLink],
});
sequencesLink.click();
await settleAnalyticsFlush();
if (transitionsOf(sequencesAnalytics.dataLayer).length ||
    flushedEvents(sequencesAnalytics.fetches).some((event) => event.event === "content_to_service") ||
    sourceToService.classifyTransition({ origin_path: "/conteudos/", href: sequencesPath }).event === "content_to_service") {
  fail("sequences_discovery_became_service");
}

// The same destination in shared navigation must remain a discovery click.
// These shipped links precede the commercial anchors that the journeys above
// exercise, so an unscoped href lookup would silently test the wrong action.
const navigationResults = [];
for (const name of ["condominio_assistencia_pericial", "limite_aditivos"]) {
  const j = journeys.find((journey) => journey.name === name);
  const html = htmlOf(j.html);
  const attrs = findAnchor(html, (a) => a.href === j.expectDest && a["data-navigation-link"] === "true");
  if (!attrs) fail("navigation_fixture_missing", name);
  const el = makeEl(attrs, "Navegação");
  const driven = driveScript({ pathname: j.pathname, body: bodyAttrs(html), hrefEls: [el], namedEls: [el] });
  el.click();
  await settleAnalyticsFlush();
  if (transitionsOf(driven.dataLayer).length !== 0) fail("navigation_became_commercial_transition", name);
  const clicks = driven.dataLayer.filter((event) => event.event === "cta_click");
  if (clicks.length !== 1 || clicks[0].destination_path !== j.expectDest || clicks[0].destination_type !== "route") {
    fail("navigation_route_click", { name, events: driven.dataLayer });
  }
  const flushed = flushedEvents(driven.fetches);
  if (flushed.length !== 1 || flushed[0].event !== "cta_click" || !contract.admitEvent(flushed[0]).ok) {
    fail("navigation_collector_semantics", { name, flushed });
  }
  navigationResults.push({ name, destination_path: j.expectDest, event: "cta_click" });
}

// --- Production identity: flushed click correlation_id joins a lead with no session_id ---
{
  const html = htmlOf("conteudos/sinapi-desonerado-nao-desonerado/index.html");
  const attrs = findAnchor(html, (a) => a.href === "/auditoria-orcamento-licitacao/" && a["data-cta-id"] === "conferir-base-sinapi");
  const el = makeEl(attrs, "CTA");
  const driven = driveScript({
    pathname: "/conteudos/sinapi-desonerado-nao-desonerado/",
    body: bodyAttrs(html),
    hrefEls: [el],
  });
  el.click();
  await settleAnalyticsFlush();
  const payload = flushedEvents(driven.fetches).find((e) => e.event === "content_to_service");
  if (!payload || !payload.props || !payload.props.correlation_id) {
    fail("flush_missing_correlation_id", payload);
  }
  const admitted = contract.admitEvent(payload);
  if (!admitted.ok) fail("flush_admit_rejected", admitted);
  const joined = agg.attributeLeads(
    [{
      lead_id: "L-prod-flush",
      correlation_id: payload.props.correlation_id,
      destination_path: payload.props.destination_path,
      destination_service_id: payload.props.destination_service_id,
      received_at: "2026-08-19T10:05:00Z",
    }],
    [{
      event: admitted.event.event,
      props: admitted.event.props,
      path: admitted.event.path,
      sid: admitted.event.sid,
    }],
  )[0];
  if (joined.discrepancy !== null) fail("flush_correlation_not_joined", joined);
  if (joined.destination_service_id !== "auditoria-orcamento-licitacao") {
    fail("flush_correlation_dest_dropped", joined);
  }
  const assisted = (joined.assisted_paths || []).find((p) => p.role === "transition");
  if (!assisted || assisted.destination_path !== "/auditoria-orcamento-licitacao/") {
    fail("flush_correlation_assisted_lost", joined.assisted_paths);
  }
}

// --- Duplicate listeners: generic href + data-event-name on one physical click ---
{
  const html = htmlOf("conteudos/sinapi-desonerado-nao-desonerado/index.html");
  const attrs = findAnchor(html, (a) => a.href === "/auditoria-orcamento-licitacao/" && a["data-cta-id"] === "conferir-base-sinapi");
  attrs["data-event-name"] = "offer_cta_click";
  const el = makeEl(attrs, "CTA");
  const driven = driveScript({
    pathname: "/conteudos/sinapi-desonerado-nao-desonerado/",
    body: bodyAttrs(html),
    hrefEls: [el],
    namedEls: [el],
  });
  el.click();
  await settleAnalyticsFlush();
  const hits = transitionsOf(driven.dataLayer);
  const ctaClicks = driven.dataLayer.filter((e) => e.event === "cta_click");
  if (hits.length !== 1) fail("duplicate_listener_count", { hits: hits.length, events: driven.dataLayer.map((e) => e.event) });
  if (ctaClicks.length !== 0) fail("duplicate_listener_also_cta", ctaClicks);
  assertMinFields(hits[0], "duplicate_listener");
}

// --- Deliverables evidence: one named CTA click from the shipped bundle ---
{
  const html = htmlOf("entregas/index.html");
  const attrs = findAnchor(
    html,
    (a) => a["data-cta-id"] === "deliverables-open-report",
  );
  if (!attrs) fail("deliverables_open_report_missing");
  if (attrs["data-event-name"] !== "cta_click") {
    fail("deliverables_event_name", attrs);
  }
  const el = makeEl(attrs, "Consultar o relatório completo");
  const driven = driveScript({
    pathname: "/entregas/",
    body: bodyAttrs(html),
    hrefEls: [el],
    namedEls: [el],
  });
  el.click();
  await settleAnalyticsFlush();
  const hits = driven.dataLayer.filter((event) => event.event === "cta_click");
  if (hits.length !== 1) {
    fail("deliverables_cta_click_count", {
      count: hits.length,
      events: driven.dataLayer.map((event) => event.event),
    });
  }
  const event = hits[0];
  if (event.cta_id !== "deliverables-open-report") fail("deliverables_cta_id", event);
  if (event.asset_id !== "entregas-exemplos-hub") fail("deliverables_asset_id", event);
  if (event.source !== "CONFENGE_WEB") fail("deliverables_source", event);
  if (event.page_path !== "/entregas/") fail("deliverables_page_path", event);
  for (const key of ["email", "phone", "cnpj", "document", "nome", "empresa", "query"]) {
    if (Object.prototype.hasOwnProperty.call(event, key)) {
      fail("deliverables_pii_key", { key, event });
    }
  }
  for (const [key, value] of Object.entries(event)) {
    if (typeof value !== "string") continue;
    if (value.includes("@")) fail("deliverables_pii_email_value", { key, value });
    const compact = value.replace(/[\s()+-]/g, "");
    if (/^\d{10,15}$/.test(compact)) {
      fail("deliverables_pii_phone_value", { key, value });
    }
  }

  const flushed = flushedEvents(driven.fetches).filter((item) => item.event === "cta_click");
  if (flushed.length !== 1) fail("deliverables_flush_count", flushed);
  const admitted = contract.admitEvent(flushed[0]);
  if (!admitted.ok) fail("deliverables_collect_rejected", admitted);
  if (admitted.event.props.cta_id !== "deliverables-open-report") {
    fail("deliverables_collect_cta_id", admitted.event.props);
  }
  if (admitted.event.props.asset_id !== "entregas-exemplos-hub") {
    fail("deliverables_collect_asset_id", admitted.event.props);
  }
}

// --- #550 hash-only primary CTAs: each named anchor emits exactly one canonical click ---
for (const target of [
  {
    html: "atrasos-prorrogacao-obras-publicas/index.html",
    pathname: "/atrasos-prorrogacao-obras-publicas/",
    asset_id: "atrasos-prorrogacao-obras-publicas",
    route_family: "atrasos",
  },
  {
    html: "defesa-tecnica-contratos-publicos/index.html",
    pathname: "/defesa-tecnica-contratos-publicos/",
    asset_id: "defesa-tecnica-contratos-publicos",
    route_family: "defesa-tecnica",
  },
  {
    html: "acompanhamento-contratos-obras/index.html",
    pathname: "/acompanhamento-contratos-obras/",
    asset_id: "acompanhamento-contratos-obras",
    route_family: "acompanhamento",
  },
]) {
  const html = htmlOf(target.html);
  const attrs = findAnchor(html, (a) => a["data-cta-id"] === "pillar_hero" && a.href === "#captura-pilar");
  if (!attrs || attrs["data-event-name"] !== "cta_click") fail("hash_primary_cta_missing_event", { target, attrs });
  const el = makeEl(attrs, "Enviar meus dados");
  const driven = driveScript({
    pathname: target.pathname,
    body: bodyAttrs(html),
    hrefEls: [el],
    namedEls: [el],
  });
  el.click();
  await settleAnalyticsFlush();
  const clicks = driven.dataLayer.filter((event) => event.event === "cta_click");
  if (clicks.length !== 1) fail("hash_primary_cta_duplicate", { target, events: driven.dataLayer });
  const click = clicks[0];
  if (click.cta_id !== "pillar_hero" || click.asset_id !== target.asset_id || click.route_family !== target.route_family) {
    fail("hash_primary_cta_context_drift", { target, click });
  }
  const flushed = flushedEvents(driven.fetches).filter((event) => event.event === "cta_click");
  if (flushed.length !== 1 || !contract.admitEvent(flushed[0]).ok) {
    fail("hash_primary_cta_not_admitted_once", { target, flushed });
  }
}

// --- Duplicate event_id on track + collect ---
{
  const driven = driveScript({ pathname: "/conteudos/sinapi-desonerado-nao-desonerado/", body: {}, hrefEls: [] });
  const props = {
    source_path: "/conteudos/sinapi-desonerado-nao-desonerado/",
    source_asset_id: "sinapi-desonerado-nao-desonerado",
    source_asset_family: "editorial",
    destination_path: "/auditoria-orcamento-licitacao/",
    destination_service_id: "auditoria-orcamento-licitacao",
    cta_id: "conferir-base-sinapi",
    route_family: "orcamento-bdi",
    event_id: "e-dup-fixed-key",
  };
  driven.track("content_to_service", props);
  driven.track("content_to_service", props);
  const hits = transitionsOf(driven.dataLayer);
  if (hits.length !== 1) fail("client_duplicate_event_id", { count: hits.length });

  const batch = contract.admitBatch([
    { event: "content_to_service", props, path: props.source_path, sid: "sess-ddddddddddddddddddddddddddd" },
    { event: "content_to_service", props, path: props.source_path, sid: "sess-ddddddddddddddddddddddddddd" },
  ]);
  if (batch.admitted.length !== 1) fail("admit_duplicate_event_id", batch);
  if (!batch.rejected.some((r) => r.reason === "duplicate_event_id")) {
    fail("admit_duplicate_reason", batch.rejected);
  }
  const collectDup = await postCollect([
    { event: "content_to_service", props: { ...props, event_id: "e-collect-dup" }, path: props.source_path, sid: "sess-ddddddddddddddddddddddddddd" },
    { event: "content_to_service", props: { ...props, event_id: "e-collect-dup" }, path: props.source_path, sid: "sess-ddddddddddddddddddddddddddd" },
  ]);
  const collectDupBody = JSON.parse(collectDup.body);
  if (collectDupBody.accepted !== 1 || collectDupBody.rejected !== 1) {
    fail("collect_duplicate_event_id", collectDupBody);
  }
}

// --- External / wa.me / mailto / tel: are not content_to_service ---
{
  const wa = makeEl({ href: "https://wa.me/5548988344559?text=Oi" }, "WhatsApp");
  const mail = makeEl({ href: "mailto:tiago.sasaki@confenge.com.br" }, "Email");
  const tel = makeEl({ href: "tel:+5548988344559" }, "Tel");
  const ext = makeEl({ href: "https://example.com/oferta" }, "External");
  const driven = driveScript({
    pathname: "/conteudos/sinapi-desonerado-nao-desonerado/",
    body: {},
    hrefEls: [ext],
    waEls: [wa],
    mailEls: [mail],
    telEls: [tel],
  });
  wa.click();
  mail.click();
  tel.click();
  ext.click();
  const names = driven.dataLayer.map((e) => e.event);
  if (transitionsOf(driven.dataLayer).length !== 0) fail("channel_emitted_transition", names);
  if (!names.includes("whatsapp_click")) fail("missing_whatsapp_click", names);
  if (!names.includes("email_click")) fail("missing_email_click", names);
  if (!names.includes("outbound_click")) fail("missing_outbound_click", names);
}

// --- Versioned report order entry: one physical click, one enriched event ---
{
  const html = htmlOf("casos/modelo-relatorio-inteligencia-licitacoes/index.html");
  const attrs = findAnchor(html, (a) =>
    a["data-cta-id"] === "report-599-hero" &&
    a["data-next-action-id"] === "contratar_relatorio_inteligencia_599"
  );
  if (!attrs) fail("report_handraise_anchor_missing");
  const el = makeEl(attrs, "Quero meu relatório por R$ 599");
  const driven = driveScript({
    pathname: "/casos/modelo-relatorio-inteligencia-licitacoes/",
    body: bodyAttrs(html),
    hrefEls: [el],
    namedEls: [el],
  });
  el.click();
  const physicalClickEvents = driven.dataLayer.filter((e) =>
    e.event === "whatsapp_click" || e.event === "cta_click"
  );
  if (physicalClickEvents.length !== 1 || physicalClickEvents[0].event !== "cta_click") {
    fail("report_order_entry_dual_count", physicalClickEvents);
  }
  const ev = physicalClickEvents[0];
  const expected = {
    asset_id: "relatorio-inteligencia-licitacoes-demonstrativo",
    route_family: "edital-proposta",
    cta_id: "report-599-hero",
    cta_position: "report_hero",
    cta_kind: "offer",
    offer_id: "handraise-report-intelligence-599-v1",
    next_action_id: "contratar_relatorio_inteligencia_599",
    source: "CONFENGE_WEB",
  };
  for (const [key, value] of Object.entries(expected)) {
    if (ev[key] !== value) fail("report_order_entry_attribution", { key, expected: value, event: ev });
  }
  if (!ev.event_id) fail("report_order_entry_event_id", ev);
  if (!/^(?:c-[a-z0-9-]+|[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12})$/i.test(ev.correlation_id || "")) {
    fail("report_order_entry_journey_correlation", ev);
  }
  if (/^CFG-WA-/i.test(ev.correlation_id || "")) {
    fail("report_order_entry_invented_whatsapp_protocol", ev);
  }
  if (el.attrs.href !== "/comercial/radar-decisorio/") {
    fail("report_order_entry_destination_mutated", { href: el.attrs.href, event: ev });
  }
  const reconciled = contract.reconcileFunnel({ events: [{ event: ev.event, props: ev }] });
  if (reconciled.denominators.engagement !== 1) {
    fail("report_order_entry_engagement_inflated", reconciled);
  }
  const admission = contract.admitEvent({ event: ev.event, props: ev });
  if (!admission.ok) fail("report_order_entry_rejected", admission);
  const admitted = admission.event.props;
  if (
    admitted?.offer_id !== expected.offer_id ||
    admitted?.next_action_id !== expected.next_action_id ||
    admitted?.event_id !== ev.event_id ||
    admitted?.correlation_id !== ev.correlation_id ||
    Object.prototype.hasOwnProperty.call(admitted || {}, "whatsapp_protocol")
  ) {
    fail("report_order_entry_context_dropped", admitted);
  }
  const collectResult = await postCollect([{
    event: ev.event,
    props: ev,
    path: "/casos/modelo-relatorio-inteligencia-licitacoes/",
    sid: "sess-aaaaaaaaaaaaaaaaaaaaaaaaaaa",
  }]);
  const collectBody = JSON.parse(collectResult.body);
  const persisted = collect._recent().slice(-1)[0];
  if (
    collectResult.statusCode !== 202 ||
    collectBody.accepted !== 1 ||
    persisted?.correlation_id !== ev.correlation_id ||
    persisted?.offer_id !== expected.offer_id ||
    persisted?.next_action_id !== expected.next_action_id ||
    persisted?.event_id !== ev.event_id ||
    Object.prototype.hasOwnProperty.call(persisted || {}, "whatsapp_protocol")
  ) {
    fail("report_order_entry_collector_persistence", { collectBody, persisted });
  }
}

// --- Query and fragment stripped from destination_path ---
{
  const html = htmlOf("conteudos/sinapi-desonerado-nao-desonerado/index.html");
  const attrs = findAnchor(html, (a) => a.href === "/auditoria-orcamento-licitacao/" && a["data-cta-id"] === "conferir-base-sinapi");
  attrs.href = "/auditoria-orcamento-licitacao/?utm_source=test#frag";
  const el = makeEl(attrs, "CTA");
  const driven = driveScript({
    pathname: "/conteudos/sinapi-desonerado-nao-desonerado/",
    body: bodyAttrs(html),
    hrefEls: [el],
  });
  el.click();
  const hits = transitionsOf(driven.dataLayer);
  if (hits.length !== 1) fail("query_fragment_count", hits.length);
  if (hits[0].destination_path !== "/auditoria-orcamento-licitacao/") {
    fail("query_fragment_not_stripped", hits[0].destination_path);
  }
  const admitted = contract.admitEvent({
    event: "content_to_service",
    props: {
      source_path: "/conteudos/sinapi-desonerado-nao-desonerado/",
      destination_path: "https://confenge.com.br/auditoria-orcamento-licitacao/?q=secret#x",
      source_asset_id: "sinapi-desonerado-nao-desonerado",
      source_asset_family: "editorial",
    },
    path: "/conteudos/sinapi-desonerado-nao-desonerado/",
  });
  if (!admitted.ok) fail("admit_query_rejected", admitted);
  if (admitted.event.props.destination_path !== "/auditoria-orcamento-licitacao/") {
    fail("admit_query_not_stripped", admitted.event.props.destination_path);
  }
  if (JSON.stringify(admitted.event).includes("secret")) fail("admit_kept_query_text", admitted.event);
}

// --- Unknown destination is UNKNOWN_SERVICE, not a guessed service ---
{
  const el = makeEl({
    href: "/servico-inventado-nao-canônico/",
    "data-asset-id": "sinapi-desonerado-nao-desonerado",
    "data-cta-id": "ghost",
  }, "Ghost");
  const driven = driveScript({
    pathname: "/conteudos/sinapi-desonerado-nao-desonerado/",
    body: { "data-asset-id": "sinapi-desonerado-nao-desonerado" },
    hrefEls: [el],
  });
  el.click();
  const hits = transitionsOf(driven.dataLayer);
  if (hits.length !== 1) fail("unknown_count", { count: hits.length, events: driven.dataLayer.map((e) => e.event) });
  if (hits[0].destination_service_id !== "UNKNOWN_SERVICE") {
    fail("unknown_not_fail_closed", hits[0]);
  }
  if (hits[0].destination_service_id === "auditoria-orcamento-licitacao") {
    fail("unknown_guessed_service", hits[0]);
  }
  const classified = contract.classifyTransition({
    href: "/oferta-fantasma/",
    origin_path: "/conteudos/sinapi-desonerado-nao-desonerado/",
    attributes: { source_asset_id: "sinapi-desonerado-nao-desonerado" },
  });
  if (classified.destination_service_id !== contract.UNKNOWN_SERVICE) {
    fail("classify_unknown", classified);
  }
}

// --- PII / CNPJ / document / raw query rejected or dropped; IDs without document admitted ---
{
  const pii = contract.admitEvent({
    event: "content_to_service",
    props: {
      source_path: "/conteudos/sinapi-desonerado-nao-desonerado/",
      destination_path: "/auditoria-orcamento-licitacao/",
      source_asset_id: "sinapi-desonerado-nao-desonerado",
      destination_service_id: "auditoria-orcamento-licitacao",
      cnpj: "52407089000109",
      document: "edital.pdf",
      query: "sinapi desonerado licitacao",
      email: "alice@example.com",
    },
  });
  if (!pii.ok) fail("pii_keys_should_strip", pii);
  const blob = JSON.stringify(pii.event);
  for (const bad of ["52407089000109", "edital.pdf", "sinapi desonerado licitacao", "alice@example.com"]) {
    if (blob.includes(bad)) fail("pii_value_kept", { bad, event: pii.event });
  }
  if (pii.event.props.cnpj || pii.event.props.document || pii.event.props.query || pii.event.props.email) {
    fail("pii_keys_kept", pii.event.props);
  }
  const tainted = contract.admitEvent({
    event: "content_to_service",
    props: {
      source_path: "/conteudos/sinapi-desonerado-nao-desonerado/",
      destination_path: "/auditoria-orcamento-licitacao/",
      note: "alice@example.com",
    },
  });
  if (!tainted.ok || tainted.event.props.note != null || !tainted.dropped.includes("note")) {
    fail("pii_note_admitted", tainted);
  }
  const idsOnly = contract.admitEvent({
    event: "content_to_service",
    props: {
      source_path: "/inteligencia/valor-tipico-contratos-pavimentacao/",
      source_asset_id: "valor-tipico-contratos-pavimentacao",
      source_asset_family: "market-answer",
      destination_path: "/ferramentas/diagnostico-defesa-margem/",
      destination_service_id: "diagnostico-defesa-margem",
      cta_id: "analise-contrato",
      route_family: "market-answer",
      event_id: "e-ids-only",
    },
    path: "/inteligencia/valor-tipico-contratos-pavimentacao/",
    sid: "sess-bbbbbbbbbbbbbbbbbbbbbbbbbbb",
  });
  if (!idsOnly.ok) fail("ids_without_document_rejected", idsOnly);
  if (idsOnly.event.props.destination_service_id !== "diagnostico-defesa-margem") {
    fail("ids_without_document_dest", idsOnly.event.props);
  }
  if (idsOnly.event.props.cnpj != null || idsOnly.event.props.document != null) {
    fail("ids_grew_document", idsOnly.event.props);
  }
}

// --- Aggregator matrix, denominators, coverage, UNKNOWN, uncollapsed funnel ---
{
  const day = "2026-08-19T10:00:00Z";
  const events = [
    {
      event: "page_view",
      path: "/conteudos/sinapi-desonerado-nao-desonerado/",
      sid: "sess-111111111111111111111111111",
      ts: day,
      props: { page_path: "/conteudos/sinapi-desonerado-nao-desonerado/" },
    },
    {
      event: "page_view",
      path: "/conteudos/sinapi-desonerado-nao-desonerado/",
      sid: "sess-222222222222222222222222222",
      ts: day,
      props: { page_path: "/conteudos/sinapi-desonerado-nao-desonerado/" },
    },
    {
      event: "content_to_service",
      path: "/conteudos/sinapi-desonerado-nao-desonerado/",
      sid: "sess-111111111111111111111111111",
      ts: "2026-08-19T10:01:00Z",
      props: {
        source_path: "/conteudos/sinapi-desonerado-nao-desonerado/",
        source_asset_id: "sinapi-desonerado-nao-desonerado",
        source_asset_family: "editorial",
        destination_path: "/auditoria-orcamento-licitacao/",
        destination_service_id: "auditoria-orcamento-licitacao",
        cta_id: "conferir-base-sinapi",
        event_id: "e-matrix-1",
      },
    },
    {
      event: "content_to_service",
      path: "/conteudos/sinapi-desonerado-nao-desonerado/",
      sid: "sess-222222222222222222222222222",
      ts: "2026-08-19T10:02:00Z",
      props: {
        source_path: "/conteudos/sinapi-desonerado-nao-desonerado/",
        destination_path: "/servico-inventado/",
        destination_service_id: "UNKNOWN_SERVICE",
        event_id: "e-matrix-unknown",
      },
    },
    {
      event: "content_to_service",
      path: "/ferramentas/limite-acrescimos-supressoes/",
      sid: "sess-333333333333333333333333333",
      ts: "2026-08-19T10:03:00Z",
      props: {
        source_path: "/ferramentas/limite-acrescimos-supressoes/",
        source_asset_id: "limite-acrescimos-supressoes",
        source_asset_family: "tool",
        destination_path: "/aditivos-obras-publicas/",
        destination_service_id: "aditivos-obras-publicas",
        event_id: "e-matrix-2",
      },
    },
  ];
  const rolled = agg.aggregateEvents(events);
  if (!rolled.origin_destination || !Array.isArray(rolled.origin_destination.by_day)) {
    fail("matrix_missing", rolled.origin_destination);
  }
  const dayRow = rolled.origin_destination.by_day.find((d) => d.day === "2026-08-19");
  if (!dayRow) fail("matrix_day_missing", rolled.origin_destination);
  const sinapiCell = dayRow.cells.find((c) => c.destination_service_id === "auditoria-orcamento-licitacao");
  if (!sinapiCell) fail("matrix_cell_missing", dayRow.cells);
  if (sinapiCell.count !== 1) fail("matrix_count", sinapiCell);
  if (typeof sinapiCell.rate !== "number") fail("matrix_rate_missing", sinapiCell);
  if (sinapiCell.view_denominator !== 2) fail("matrix_view_denom", sinapiCell);
  if (sinapiCell.engagement_denominator === "UNKNOWN" && sinapiCell.count > 0) {
    fail("matrix_engagement_absent_while_transition", sinapiCell);
  }
  if (typeof dayRow.coverage.known !== "number" || typeof dayRow.coverage.unknown !== "number") {
    fail("matrix_coverage", dayRow.coverage);
  }
  if (dayRow.unknown.destination_service_id < 1) fail("matrix_unknown_hidden", dayRow.unknown);
  const missingDay = rolled.origin_destination.by_day.find((d) => d.day === "2026-08-01");
  if (missingDay) fail("missing_day_materialized", missingDay);
  if (rolled.origin_destination.missing_day !== "UNKNOWN") fail("missing_day_not_unknown");

  const layers = rolled.funnel_layers;
  for (const key of ["transition", "lead", "qualified", "pipeline", "won_lost"]) {
    if (!layers[key]) fail("funnel_layer_missing", { key, layers });
  }
  if (layers.transition.count !== 3) fail("funnel_transition_count", layers.transition);
  if (layers.lead.count !== "UNKNOWN") fail("clicks_inferred_lead", layers.lead);
  if (layers.qualified.count !== "UNKNOWN") fail("clicks_inferred_qualified", layers.qualified);
  if (layers.pipeline.count !== "UNKNOWN") fail("clicks_inferred_pipeline", layers.pipeline);
  if (layers.won_lost.count !== "UNKNOWN") fail("clicks_inferred_won_lost", layers.won_lost);

  const clickOnly = agg.aggregateEvents([
    {
      event: "content_to_service",
      path: "/conteudos/sinapi-desonerado-nao-desonerado/",
      ts: "2026-08-20T00:00:00Z",
      props: {
        source_path: "/conteudos/sinapi-desonerado-nao-desonerado/",
        destination_path: "/auditoria-orcamento-licitacao/",
        destination_service_id: "auditoria-orcamento-licitacao",
        event_id: "e-click-only",
      },
    },
  ]);
  const onlyCell = clickOnly.origin_destination.by_day[0].cells[0];
  if (onlyCell.view_denominator !== "UNKNOWN") fail("absence_as_zero", onlyCell);
  if (onlyCell.rate !== "UNKNOWN") fail("rate_from_absent_views", onlyCell);
  if (clickOnly.funnel_layers.qualified.count !== "UNKNOWN") fail("click_only_qualified", clickOnly.funnel_layers);
  if (clickOnly.funnel_layers.pipeline.count !== "UNKNOWN") fail("click_only_pipeline", clickOnly.funnel_layers);
  if (clickOnly.funnel_layers.won_lost.count !== "UNKNOWN") fail("click_only_won_lost", clickOnly.funnel_layers);

  const withWarmbly = agg.aggregateEvents(events, {
    warmbly: { qualified_lead: 1, pipeline: 1, won: 0, lost: 1, owner: "warmbly" },
  });
  if (withWarmbly.funnel_layers.qualified.count !== 1) fail("warmbly_qualified", withWarmbly.funnel_layers);
  if (withWarmbly.funnel_layers.pipeline.count !== 1) fail("warmbly_pipeline", withWarmbly.funnel_layers);
  if (withWarmbly.funnel_layers.won_lost.lost !== 1) fail("warmbly_lost", withWarmbly.funnel_layers);
  if (withWarmbly.funnel_layers.qualified.derived !== false) fail("qualified_marked_derived");
}

// --- G04-01: cta_clicks counts intent only; navigation is cta_nav_clicks; cta_totals keyed by destination ---
{
  const pillar = "/medicoes-glosas-obras-publicas/";
  const mk = (id, event, props, path = pillar) => ({
    event, path, sid: "sess-cta-agg", ts: "2026-09-18T10:00:00Z", props: { event_id: `e-cta-${id}`, page_path: path, ...props },
  });
  const rolled = agg.aggregateEvents([
    mk(1, "page_view", {}),
    // header 'Solicitar proposta' inherits cta_id=pillar_hero from <body data-cta-id> via closest()
    mk(2, "cta_click", { cta_id: "pillar_hero", cta_position: "inline", destination_type: "route" }),
    mk(3, "cta_click", { cta_id: "pillar_hero", cta_position: "pillar_hero", destination_type: "form" }),
    mk(4, "cta_click", { cta_id: "pillar_hero", cta_position: "pillar_hero", destination_type: "form" }),
    mk(5, "cta_click", { cta_id: "pillar-toc", cta_position: "inline", destination_type: "anchor" }),
    mk(6, "cta_click", { cta_id: "pillar-wa", cta_position: "inline", destination_type: "whatsapp" }),
    // legacy producer without destination_type: still counted as intent, labelled
    mk(7, "cta_click", { cta_id: "segunda-leitura-contrato", cta_position: "money-asset" }, "/ferramentas/diagnostico-defesa-margem/"),
    mk(8, "cta_click", { cta_id: "prose-link", cta_position: "inline", destination_type: "route" }, "/conteudos/documentos-reequilibrio-obra-publica/"),
  ]);
  const day = rolled.daily.find((d) => d.day === "2026-09-18");
  if (!day) fail("cta_agg_day_missing", rolled.daily);
  if (day.cta_clicks !== 4) fail("cta_clicks_intent_only", { cta_clicks: day.cta_clicks, expected: 4 });
  if (day.cta_clicks_legacy_unclassified !== 1) fail("cta_clicks_legacy_labelled", day);
  if (day.cta_nav_clicks !== 3) fail("cta_nav_clicks_separated", { cta_nav_clicks: day.cta_nav_clicks, expected: 3 });
  if (day.by_event.cta_click !== 7) fail("cta_by_event_raw_total", day.by_event);
  const pillarRow = rolled.funnel_by_path.find((r) => r.path === pillar);
  if (!pillarRow || pillarRow.cta_click !== 3 || pillarRow.cta_nav_click !== 2) fail("funnel_by_path_cta_split", pillarRow);
  const proseRow = rolled.funnel_by_path.find((r) => r.path === "/conteudos/documentos-reequilibrio-obra-publica/");
  if (!proseRow || proseRow.cta_click !== 0 || proseRow.cta_nav_click !== 1) fail("funnel_by_path_prose_route_not_intent", proseRow);
  const toolRow = rolled.funnel_by_path.find((r) => r.path === "/ferramentas/diagnostico-defesa-margem/");
  if (!toolRow || toolRow.cta_click !== 1 || toolRow.cta_click_legacy_unclassified !== 1) fail("funnel_by_path_legacy", toolRow);
  const totals = rolled.cta_totals;
  if (totals[`${pillar}|pillar_hero|form`] !== 2) fail("cta_totals_form_bucket", totals);
  if (totals[`${pillar}|pillar_hero|route`] !== 1) fail("cta_totals_route_bucket_separate", totals);
  if (totals[`${pillar}|pillar_hero`] !== undefined) fail("cta_totals_untyped_key_removed", totals);
  if (totals["/ferramentas/diagnostico-defesa-margem/|segunda-leitura-contrato|legacy_unclassified"] !== 1) fail("cta_totals_legacy_label", totals);
  if (!agg.CTA_INTENT_DESTINATIONS || ["form", "whatsapp", "email", "tel"].some((t) => !agg.CTA_INTENT_DESTINATIONS.has(t))
    || agg.CTA_INTENT_DESTINATIONS.has("route") || agg.CTA_INTENT_DESTINATIONS.has("anchor")) {
    fail("cta_intent_destinations_contract", [...(agg.CTA_INTENT_DESTINATIONS || [])]);
  }
}

// --- Assisted destination preserved; query never joins; discrepancy visible ---
{
  const events = [
    {
      event: "page_view",
      path: "/conteudos/sinapi-desonerado-nao-desonerado/",
      sid: "sess-aaaaaaaaaaaaaaaaaaaaaaaaaaa",
      ts: "2026-08-19T10:00:00Z",
      props: { correlation_id: "c-assist" },
    },
    {
      event: "content_to_service",
      path: "/conteudos/sinapi-desonerado-nao-desonerado/",
      sid: "sess-aaaaaaaaaaaaaaaaaaaaaaaaaaa",
      ts: "2026-08-19T10:01:00Z",
      props: {
        source_path: "/conteudos/sinapi-desonerado-nao-desonerado/",
        destination_path: "/auditoria-orcamento-licitacao/",
        destination_service_id: "auditoria-orcamento-licitacao",
        correlation_id: "c-assist",
        event_id: "e-assist",
      },
    },
  ];
  const matched = agg.attributeLeads(
    [{
      lead_id: "L-match",
      session_id: "sess-aaaaaaaaaaaaaaaaaaaaaaaaaaa",
      destination_path: "/auditoria-orcamento-licitacao/",
      destination_service_id: "auditoria-orcamento-licitacao",
      received_at: "2026-08-19T10:05:00Z",
      query: "sinapi desonerado nao deve juntar",
      gsc_query: "sinapi desonerado",
    }],
    events,
  );
  const row = matched[0];
  const trans = (row.assisted_paths || []).find((p) => p.role === "transition");
  if (!trans || trans.destination_path !== "/auditoria-orcamento-licitacao/") {
    fail("assisted_lost_destination", row.assisted_paths);
  }
  if (trans.path === trans.destination_path && trans.path === "/conteudos/sinapi-desonerado-nao-desonerado/") {
    fail("assisted_only_origin", trans);
  }
  if (row.destination_service_id !== "auditoria-orcamento-licitacao") fail("matched_dest_dropped", row);
  const blob = JSON.stringify(row);
  if (blob.includes("sinapi desonerado nao deve juntar") || blob.includes("gsc_query")) {
    fail("query_joined_person", row);
  }

  const missingLeadDest = agg.attributeLeads(
    [{ lead_id: "L-miss", session_id: "sess-aaaaaaaaaaaaaaaaaaaaaaaaaaa", received_at: "2026-08-19T10:05:00Z" }],
    events,
  )[0];
  if (missingLeadDest.discrepancy !== "lead_missing_destination") {
    fail("missing_lead_dest_not_visible", missingLeadDest);
  }
  if (missingLeadDest.destination_service_id !== "UNKNOWN_SERVICE") {
    fail("missing_lead_dest_inferred", missingLeadDest);
  }

  const missingEvent = agg.attributeLeads(
    [{
      lead_id: "L-ev",
      session_id: "sess-eeeeeeeeeeeeeeeeeeeeeeeeeee",
      destination_path: "/aditivos-obras-publicas/",
      received_at: "2026-08-19T10:05:00Z",
    }],
    events,
  )[0];
  if (missingEvent.discrepancy !== "event_missing_transition") fail("missing_event_not_visible", missingEvent);
  if (missingEvent.destination_path !== "UNKNOWN") fail("missing_event_inferred", missingEvent);

  const mismatch = agg.attributeLeads(
    [{
      lead_id: "L-mm",
      session_id: "sess-aaaaaaaaaaaaaaaaaaaaaaaaaaa",
      destination_path: "/aditivos-obras-publicas/",
      destination_service_id: "aditivos-obras-publicas",
      received_at: "2026-08-19T10:05:00Z",
    }],
    events,
  )[0];
  if (mismatch.discrepancy !== "event_lead_mismatch") fail("mismatch_not_visible", mismatch);
  if (mismatch.destination_service_id !== "UNKNOWN_SERVICE") fail("mismatch_inferred", mismatch);

  const prodShape = agg.attributeLeads(
    [{
      lead_id: "L-corr-only",
      correlation_id: "c-assist",
      destination_path: "/auditoria-orcamento-licitacao/",
      destination_service_id: "auditoria-orcamento-licitacao",
      received_at: "2026-08-19T10:05:00Z",
    }],
    events,
  )[0];
  if (prodShape.discrepancy !== null) fail("correlation_only_lead_not_joined", prodShape);
  if (prodShape.destination_service_id !== "auditoria-orcamento-licitacao") {
    fail("correlation_only_dest_dropped", prodShape);
  }
  const prodAssist = (prodShape.assisted_paths || []).find((p) => p.role === "transition");
  if (!prodAssist || prodAssist.destination_path !== "/auditoria-orcamento-licitacao/") {
    fail("correlation_only_assisted_lost", prodShape.assisted_paths);
  }

  const queryJoin = agg.attributeLeads(
    [{
      lead_id: "L-q",
      query: "valor tipico pavimentacao",
      gsc_query: "valor tipico",
      received_at: "2026-08-19T10:05:00Z",
    }],
    events,
  )[0];
  if (queryJoin.discrepancy === null && queryJoin.destination_service_id === "auditoria-orcamento-licitacao") {
    fail("query_used_as_join", queryJoin);
  }
}

{
  const wa = sourceToService.classifyTransition({
    href: "https://wa.me/5548988344559",
    origin_path: "/ferramentas/checklist-reequilibrio/",
  });
  if (wa.kind !== "whatsapp" || wa.event !== "whatsapp_click") {
    fail("whatsapp_without_text_not_click", wa);
  }
  if (wa.event === "lead_persisted" || wa.kind === "lead") {
    fail("whatsapp_must_not_be_receipt", wa);
  }
  const mail = sourceToService.classifyTransition({
    href: "mailto:tiago.sasaki@confenge.com.br",
    origin_path: "/",
  });
  if (mail.event !== "email_click") fail("mailto_not_email_click", mail);
}

console.log("PASS whatsapp_without_message_is_contact_intent_not_receipt");

{
  const merged = sourceToService.mergeAttributionSession(
    { origem: "/ferramentas/x/", utm_source: "gsc", landing_url: "/ferramentas/x/" },
    {
      origem: "/servicos/",
      utm_source: "nav",
      landing_url: "/servicos/",
      estagio: "perícia, assistência técnica ou avaliação",
      jornada: "pericia",
    },
    { internalReferrer: true },
  );
  if (merged.origem !== "/ferramentas/x/" || merged.utm_source !== "gsc") {
    fail("server_merge_origin_lost", merged);
  }
  if (merged.jornada !== "pericia") fail("server_merge_need_frozen", merged);
  const fromLanding = sourceToService.mergeAttributionSession(
    { landing_url: "/ferramentas/x/" },
    { origem: "/inteligencia/y/", landing_url: "/inteligencia/y/" },
    { internalReferrer: true },
  );
  if (fromLanding.landing_url !== "/ferramentas/x/") fail("server_merge_landing_family", fromLanding);
  if (fromLanding.origem !== "/ferramentas/x/") fail("server_merge_origem_not_filled_from_landing", fromLanding);
  if (!sourceToService.isInternalReferrer("https://confenge.com.br/ferramentas/x/")) {
    fail("internal_referrer_miss");
  }
  if (sourceToService.isInternalReferrer("https://www.google.com/")) {
    fail("external_referrer_treated_internal");
  }
  console.log("PASS mergeAttributionSession_first_touch");
}

{
  const empty = agg.countPersistedContactsByServiceOrigin([]);
  if (empty.persisted_count !== "UNKNOWN" || empty.by_service.UNKNOWN !== "UNKNOWN") {
    fail("empty_counts_must_be_UNKNOWN", empty);
  }
  const counted = agg.countPersistedContactsByServiceOrigin([
    {
      lead_id: "lead-aaaaaaaaaaaaaaaaaaaaaaaaaaa",
      status: "persisted",
      estagio: "projeto, revisão ou compatibilização",
      origem: "/ferramentas/checklist-reequilibrio/",
      record_kind: "real",
    },
    {
      lead_id: "lead-bbbbbbbbbbbbbbbbbbbbbbbbbbb",
      status: "persisted_notified",
      estagio: "projeto, revisão ou compatibilização",
      origem: "/ferramentas/checklist-reequilibrio/",
      record_kind: "real",
    },
    {
      lead_id: "lead-ccccccccccccccccccccccccccc",
      status: "persisted",
      record_kind: "real",
    },
    {
      lead_id: "lead-ddddddddddddddddddddddddddd",
      status: "persisted",
      estagio: "perícia, assistência técnica ou avaliação",
      origem: "/conteudos/x/",
      nome: "QA Probe",
      record_kind: "qa",
      test_mode: true,
    },
  ]);
  if (counted.persisted_count !== 3) fail("persisted_count", counted);
  if (counted.by_service["projeto, revisão ou compatibilização"] !== 2) {
    fail("by_service", counted.by_service);
  }
  if (counted.by_service.UNKNOWN !== 1) fail("unknown_service_row", counted);
  if (Object.prototype.hasOwnProperty.call(counted.by_service, "perícia, assistência técnica ou avaliação")) {
    fail("qa_leaked_into_service_counts", counted.by_service);
  }
  if (counted.by_origin["/ferramentas/checklist-reequilibrio/"] !== 2) {
    fail("by_origin", counted.by_origin);
  }
  if (counted.unknown_origin !== 1) fail("unknown_origin_row", counted);
  console.log("PASS countPersistedContactsByServiceOrigin");
}

{
  const jsHref = sourceToService.classifyTransition({
    href: "javascript:alert(1)",
    origin_path: "/",
  });
  if (jsHref && (jsHref.event === "lead_persisted" || jsHref.kind === "lead")) {
    fail("javascript_href_became_lead", jsHref);
  }
  const waPost = sourceToService.classifyTransition({
    href: "https://wa.me/5548988344559?text=pedido",
    origin_path: "/",
  });
  if (waPost.event === "lead_persisted") fail("whatsapp_text_became_receipt", waPost);
  console.log("PASS pos_inb_01_whatsapp_and_javascript_are_not_receipts");
}

// Compartilhar um guia e baixar um arquivo sao uso: nem contato, nem servico.
{
  const pathname = "/conteudos/caminho-critico-cronograma-exemplo/";
  const shareHref = "https://wa.me/?text=Guia%0Ahttps%3A%2F%2Fconfenge.com.br%2Fconteudos%2Fx%2F";
  const share = makeEl({ href: shareHref, "data-event-name": "cta_click", "data-cta-id": "guia-x-compartilhar", "data-cta-position": "article_body" });
  const contact = makeEl({ href: "https://wa.me/5548988344559?text=Ol%C3%A1%2C%20CONFENGE.%20Li%20o%20guia.", "data-cta-position": "article_body" });
  const files = ["xlsx", "docx", "pdf", "csv", "zip", "dwg", "dxf", "ifc"]
    .map((ext) => makeEl({ href: `/downloads/modelo.${ext}?v=2` }));
  files.push(makeEl({ href: "https://confenge.com.br/downloads/modelo.xlsx" }));
  files.push(makeEl({ href: "blob:https://confenge.com.br/3f0c" }));
  const service = makeEl({ href: "/quantitativos-orcamento-obras/" });
  const { dataLayer, api } = driveScript({
    pathname,
    waEls: [share, contact],
    hrefEls: [share, contact, ...files, service],
    namedEls: [share],
  });
  const before = dataLayer.length;
  for (const el of [share, contact, ...files, service]) el.click();
  const events = dataLayer.slice(before);
  const of = (type) => events.filter((e) => e.event === "cta_click" && e.destination_type === type);

  if (of("external").length !== 1 || of("external")[0].cta_id !== "guia-x-compartilhar") fail("share_not_usage", events);
  if (share.attrs.href !== shareHref) fail("share_got_contact_protocol", share.attrs);
  const wa = events.filter((e) => e.event === "whatsapp_click");
  if (wa.length !== 1 || !/CFG-WA-[A-Z0-9]{8}/.test(decodeURIComponent(contact.attrs.href))) {
    fail("contact_click_lost", { wa, href: contact.attrs.href });
  }
  if (of("download").length !== files.length) fail("download_not_classified", events);
  if (of("download")[0].destination_path !== "/downloads/modelo.xlsx/") fail("download_path", of("download")[0]);
  const services = transitionsOf(events);
  if (services.length !== 1 || services[0].destination_path !== "/quantitativos-orcamento-obras/") {
    fail("download_counted_as_service", services);
  }

  for (const el of files) {
    const input = { href: el.attrs.href, origin_path: pathname };
    const client = api.classifyTransition(input);
    const server = sourceToService.classifyTransition(input);
    if (client.kind !== "download" || server.kind !== "download" || client.destination_path !== server.destination_path) {
      fail("download_client_server_drift", { input, client, server });
    }
  }
  const outside = sourceToService.classifyTransition({ href: "https://example.com/a.pdf", origin_path: pathname });
  if (outside.kind !== "external") fail("external_file_not_external", outside);

  // O agregador poe os dois usos em navegacao; so o WhatsApp com numero e intencao.
  const [day] = agg.aggregateEvents(events.map((e) => ({
    event: e.event, day: "2026-12-28", path: pathname, props: { ...e },
  }))).daily;
  if (day.cta_clicks !== 0 || day.cta_nav_clicks !== files.length + 1
    || day.whatsapp_clicks !== 1 || day.content_to_service !== 1) {
    fail("usage_counted_as_intent", day);
  }
  console.log("PASS share_and_download_are_usage");
}

const primary = {
  journeys: journeyResults.map((j) => ({
    name: j.name,
    count: j.count,
    destination_service_id: j.destination_service_id,
    destination_path: j.destination_path,
  })),
  navigation: navigationResults,
  duplicate_listener: 1,
  unknown_service: "UNKNOWN_SERVICE",
  coverage_unknown: true,
};

console.log("ATTRIBUTION_OK", JSON.stringify(primary));
