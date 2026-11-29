/**
 * Contact context follows an explicit home-form choice while first-touch
 * provenance remains intact.  This runs the source assembly in a VM so a
 * pending script.js rebuild cannot hide a source regression.
 */
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const source = ["analytics", "nav", "offer-fit", "form"]
  .map((name) => fs.readFileSync(path.join(root, "js/modules", `${name}.js`), "utf8")
    .replace(/^\/\* MODULE[\s\S]*?\*\/\r?\n/, ""))
  .join("\n");

const laborTheme = "Assistência técnica em perícias de insalubridade e periculosidade";
const automaticMessage = (theme) => `Demanda relacionada a: ${theme}.\n\nContexto:\n`;
const servicesHtml = fs.readFileSync(path.join(root, "servicos/index.html"), "utf8");
const laborCtaTag = servicesHtml.match(/<a\b(?=[^>]*data-hub-link="servicos-sst-labor-assistance")[^>]*>/i)?.[0] || "";
const laborHtml = fs.readFileSync(path.join(root, "assistencia-tecnica-pericia-trabalhista/index.html"), "utf8");
const laborFormCtaTag = laborHtml.match(/<a\b(?=[^>]*data-cta-id="assistencia-tecnica-pericia-trabalhista-contact-calm")[^>]*>/i)?.[0] || "";
const sstLandingTag = servicesHtml.match(/<a\b(?=[^>]*data-hub-link="servicos-sst-landing")[^>]*>/i)?.[0] || "";
const sstHtml = fs.readFileSync(path.join(root, "seguranca-trabalho-apoio-tecnico/index.html"), "utf8");
const sstUnsureTag = sstHtml.match(/<a\b(?=[^>]*data-tema="Não sei exatamente qual documento de SST preciso")[^>]*>/i)?.[0] || "";
const attrsOf = (tag) => Object.fromEntries([...tag.matchAll(/([\w-]+)="([^"]*)"/g)].map(([, key, value]) => [key, value]));
const laborCtaAttrs = attrsOf(laborCtaTag);
const laborFormCtaAttrs = attrsOf(laborFormCtaTag);
const sstLandingAttrs = attrsOf(sstLandingTag);
const sstUnsureAttrs = attrsOf(sstUnsureTag);
const clickDataset = (attrs) => ({
  journey: attrs["data-journey"], routeFamily: attrs["data-route-family"], tema: attrs["data-tema"],
  origem: attrs["data-origem"], originUrl: attrs["data-origin-url"], assetId: attrs["data-asset-id"],
});

function boot({ search = "", stored = {}, storageDenied = false, stageValue = "perícia, assistência técnica ou avaliação", pathname = "/", hasForm = true, windowName = "", referrer = "https://confenge.com.br/servicos/", origin = "https://confenge.com.br" } = {}) {
  const fields = {};
  const listeners = new Map();
  const stage = {
    value: stageValue,
    options: [
      { value: "ainda não sei qual serviço", dataset: { journey: "outro" } },
      { value: "projeto, revisão ou compatibilização", dataset: { journey: "projeto" } },
      { value: "perícia, assistência técnica ou avaliação", dataset: { journey: "pericia" } },
      { value: "avaliação de imóvel", dataset: { journey: "avaliacao" } },
      { value: "quantitativos ou orçamento", dataset: { journey: "orcamento" } },
      { value: "contrato em execução", dataset: { journey: "contrato" } },
      { value: "problema urgente em contrato", dataset: { journey: "contrato" } },
    ],
    addEventListener(type, fn) { (listeners.get(`stage:${type}`) || listeners.set(`stage:${type}`, []).get(`stage:${type}`)).push(fn); },
    dispatchEvent(event) { for (const fn of listeners.get(`stage:${event.type}`) || []) fn(event); },
    get selectedIndex() { return this.options.findIndex((option) => option.value === this.value); },
  };
  const makeField = (name, value = "") => ({ name, type: "hidden", value, dataset: {} });
  Object.assign(fields, {
    jornada: makeField("jornada"),
    tema: makeField("tema"),
    origem: makeField("origem", "/"),
    landing_page: makeField("landing_page"),
    asset_id: makeField("asset_id", "home-institutional"),
    cta_id: makeField("cta_id", "home-proposal-submit"),
    route_family: makeField("route_family", "home"),
    utm_source: makeField("utm_source"),
    utm_medium: makeField("utm_medium"),
    utm_campaign: makeField("utm_campaign"),
  });
  const message = { value: "", dataset: {}, focus() {}, setAttribute() {}, getAttribute() { return ""; } };
  const formAttrs = { name: "diagnostico-confenge", "data-form-multistep": "false" };
  const form = {
    dataset: {},
    querySelector(selector) {
      const s = String(selector);
      if (s === "#estagio") return stage;
      if (s === "#mensagem") return message;
      if (s === "#jornada-hidden, input[name=\"jornada\"]") return fields.jornada;
      const match = s.match(/^input\[name="([^"]+)"\]$/);
      return match ? fields[match[1]] || null : null;
    },
    querySelectorAll() { return []; },
    appendChild(element) { fields[element.name] = element; },
    addEventListener(type, fn) { (listeners.get(type) || listeners.set(type, []).get(type)).push(fn); },
    dispatchEvent(event) { for (const fn of listeners.get(event.type) || []) fn(event); },
    getAttribute(name) { return formAttrs[name] || null; },
    setAttribute(name, value) { formAttrs[name] = String(value); },
    checkValidity: () => true,
  };
  const store = { ...stored };
  const sessionStorage = storageDenied ? {
    getItem() { throw new Error("storage denied"); },
    setItem() { throw new Error("storage denied"); },
    removeItem() { throw new Error("storage denied"); },
  } : {
    getItem: (key) => (Object.hasOwn(store, key) ? store[key] : null),
    setItem: (key, value) => { store[key] = String(value); },
    removeItem: (key) => { delete store[key]; },
  };
  const documentListeners = [];
  const document = {
    readyState: "complete",
    referrer,
    body: { dataset: {}, classList: { add() {}, remove() {} }, getAttribute: () => null },
    documentElement: { scrollHeight: 1000, style: {}, classList: { replace() {} } },
    querySelector(selector) { return hasForm && String(selector).startsWith("form[name=") ? form : null; },
    querySelectorAll: () => [],
    getElementById: (id) => (id === "mensagem" ? message : null),
    createElement: () => ({ name: "", type: "", value: "", dataset: {}, setAttribute(name, value) { this[name] = String(value); } }),
    addEventListener(type, fn) { documentListeners.push({ type, fn }); },
  };
  const window = {
    window: null,
    document,
    location: { pathname, search, hash: "", origin, hostname: new URL(origin).hostname, href: `${origin}${pathname}${search}` },
    name: windowName,
    sessionStorage,
    dataLayer: [],
    crypto: { randomUUID: () => "00000000-0000-4000-8000-000000000099" },
    matchMedia: () => ({ matches: false }),
    addEventListener() {}, removeEventListener() {},
    innerHeight: 800, innerWidth: 1200, scrollY: 0,
    setTimeout: () => 0, clearTimeout() {},
  };
  window.window = window;
  vm.runInContext(source, vm.createContext({ window, document, sessionStorage, URLSearchParams, URL, Event: class { constructor(type) { this.type = type; } }, console }));
  const click = (dataset, href) => {
    const anchor = {
      dataset,
      closest: (selector) => (String(selector).includes("a[href]") ? anchor : null),
      getAttribute: (name) => (name === "href" ? href : null),
    };
    documentListeners.filter(({ type }) => type === "click").forEach(({ fn }) => fn({ target: anchor }));
  };
  return { fields, form, message, stage, store, sessionStorage, window, click };
}

function changeNeed(runtime, value) {
  runtime.stage.value = value;
  runtime.stage.dispatchEvent(new Event("change"));
}

const firstTouch = JSON.stringify({
  tema: laborTheme,
  jornada: "pericia",
  origem: "/servicos/",
  landing_url: "/servicos/",
  utm_source: "gsc",
  utm_medium: "organic",
  utm_campaign: "sst",
});

// A new project request must replace a prior dispute/SST need while keeping
// first-touch acquisition. Exercise each shipped tool CTA through the contact
// page and its real shared-form destination, not only the analytics event.
{
  const triageHtml = fs.readFileSync(path.join(root, "triagem-tecnica/index.html"), "utf8");
  const formLink = attrsOf(triageHtml.match(/<a\b(?=[^>]*data-cta-id="contact-shared-form")[^>]*>/i)?.[0] || "");
  assert.equal(formLink.href, "/#contato");
  for (const slug of [
    "memorial-de-calculo", "propriedades-de-secoes", "secao-de-concreto-armado",
    "trelicas-e-porticos", "geotecnia-cpt-estacas", "conforto-termico",
    "energia-solar-fotovoltaica", "modelador-parametrico-3d",
  ]) {
    const toolPath = `/ferramentas/${slug}/`;
    const html = fs.readFileSync(path.join(root, toolPath, "index.html"), "utf8");
    const tag = html.match(new RegExp(`<a\\b(?=[^>]*data-cta-id="tool-contact-${slug}")[^>]*>`, "i"))?.[0] || "";
    const attrs = attrsOf(tag);
    assert.equal(attrs.href, "/triagem-tecnica/", `${slug}: contact route`);
    assert.ok(attrs["data-tema"], `${slug}: contextual request`);
    const tool = boot({
      pathname: toolPath, hasForm: false,
      stored: { confenge_pseo_attribution: firstTouch },
    });
    tool.click(clickDataset(attrs), attrs.href);
    const triage = boot({
      pathname: "/triagem-tecnica/", hasForm: false,
      referrer: `https://confenge.com.br${toolPath}`, stored: tool.store,
    });
    triage.click(clickDataset(formLink), formLink.href);
    const home = boot({
      pathname: "/", stageValue: "", stored: triage.store,
      referrer: "https://confenge.com.br/triagem-tecnica/",
    });
    assert.equal(home.fields.tema.value, attrs["data-tema"], slug);
    assert.equal(home.fields.jornada.value, "projeto", `${slug}: previous need must be replaced`);
    assert.equal(home.stage.value, "projeto, revisão ou compatibilização", slug);
    assert.equal(home.message.value, automaticMessage(attrs["data-tema"]), slug);
    assert.equal(home.fields.origem.value, "/servicos/", `${slug}: first-touch origin`);
    assert.equal(home.fields.landing_page.value, "/servicos/", `${slug}: first-touch landing`);
    assert.equal(home.fields.utm_source.value, "gsc", slug);
    assert.equal(home.fields.utm_campaign.value, "sst", `${slug}: acquisition campaign is not current need`);
    assert.equal(home.fields.source_origin_asset_id.value, slug, `${slug}: tool provenance`);
  }
}

{
  // Exercise the generated clean service CTA that leaves for the form (the
  // hero and header open the on-page contact section) and its data-* listener across
  // Google -> article -> service -> home. Current service attribution must
  // coexist with the article's first-touch origin, never overwrite it.
  const projectHtml = fs.readFileSync(path.join(root, "projeto-eletrico/index.html"), "utf8");
  const projectTag = projectHtml.match(/<a\b(?=[^>]*data-cta-id="electrical-project-final")[^>]*>/i)?.[0] || "";
  const projectAttrs = attrsOf(projectTag);
  assert.ok(projectAttrs.href, "generated project form CTA missing");
  const href = projectAttrs.href.replace(/&amp;/g, "&");
  const destination = new URL(href, "https://confenge.com.br");
  assert.equal(destination.pathname, "/");
  assert.equal(destination.hash, "#contato");
  assert.equal(destination.search, "");
  const articlePath = "/conteudos/como-contratar-projetos-complementares/";
  const article = boot({ pathname: articlePath, hasForm: false, referrer: "https://www.google.com/" });
  const project = boot({
    pathname: "/projeto-eletrico/", hasForm: false,
    referrer: `https://confenge.com.br${articlePath}`, stored: article.store,
  });
  project.click(clickDataset(projectAttrs), href);
  const home = boot({
    search: destination.search, stageValue: "", stored: project.store,
    referrer: "https://confenge.com.br/projeto-eletrico/",
  });
  assert.equal(home.fields.origem.value, articlePath);
  assert.equal(home.fields.landing_page.value, articlePath);
  assert.equal(home.fields.landing_url.value, articlePath);
  assert.equal(home.fields.referrer.value, "https://www.google.com/");
  assert.equal(home.fields.source_origin_route_family.value, "electrical-project");
  assert.equal(home.fields.source_origin_asset_id.value, "electrical-project");
  assert.equal(home.fields.jornada.value, "projeto");
  assert.equal(home.stage.value, "projeto, revisão ou compatibilização");
  assert.equal(home.fields.tema.value, "projeto elétrico");

  // With storage blocked, the same-window click carries public metadata via
  // the existing one-hop window.name fallback, not through a query URL.
  const deniedProject = boot({
    pathname: "/projeto-eletrico/", hasForm: false, storageDenied: true,
    referrer: "https://www.google.com/",
  });
  deniedProject.click(clickDataset(projectAttrs), href);
  assert.match(deniedProject.window.name, /^confenge:public-context:/);
  const deniedHome = boot({
    search: destination.search, stageValue: "", storageDenied: true,
    referrer: "https://confenge.com.br/projeto-eletrico/",
    windowName: deniedProject.window.name,
  });
  assert.equal(deniedHome.fields.origem.value, "/projeto-eletrico/");
  assert.equal(deniedHome.fields.source_origin_route_family.value, "electrical-project");
  assert.equal(deniedHome.fields.source_origin_asset_id.value, "electrical-project");
  assert.equal(deniedHome.fields.jornada.value, "projeto");
  assert.equal(deniedHome.stage.value, "projeto, revisão ou compatibilização");
  assert.equal(deniedHome.fields.tema.value, "projeto elétrico");
  assert.equal(deniedHome.window.name, "");
}

{
  const runtime = boot({ stored: { confenge_pseo_attribution: firstTouch } });
  assert.equal(runtime.message.value, automaticMessage(laborTheme));
  changeNeed(runtime, "avaliação de imóvel");
  assert.equal(runtime.fields.jornada.value, "avaliacao");
  assert.equal(runtime.fields.tema.value, "");
  assert.equal(runtime.message.value, "");
  const stored = JSON.parse(runtime.store.confenge_pseo_attribution);
  assert.equal(stored.tema, undefined);
  assert.equal(stored.jornada, undefined);
  assert.equal(stored.origem, "/servicos/");
  assert.equal(stored.landing_url, "/servicos/");
  assert.equal(stored.utm_source, "gsc");
}

{
  const runtime = boot({ stored: { confenge_pseo_attribution: firstTouch } });
  runtime.message.value = `${automaticMessage(laborTheme)}Caso descrito pelo visitante.`;
  changeNeed(runtime, "quantitativos ou orçamento");
  assert.equal(runtime.fields.jornada.value, "orcamento");
  assert.equal(runtime.fields.tema.value, "");
  assert.equal(runtime.message.value, "Caso descrito pelo visitante.");
  assert.doesNotMatch(runtime.message.value, /Assistência técnica trabalhista/);
}

{
  const contractTouch = JSON.stringify({
    tema: laborTheme,
    jornada: "contrato",
    origem: "/servicos/",
    landing_url: "/servicos/",
    utm_source: "gsc",
  });
  const runtime = boot({ stored: { confenge_pseo_attribution: contractTouch }, stageValue: "" });
  assert.equal(runtime.stage.value, "contrato em execução");
  changeNeed(runtime, "problema urgente em contrato");
  assert.equal(runtime.fields.jornada.value, "contrato");
  assert.equal(runtime.fields.tema.value, "");
  assert.equal(runtime.message.value, "");
}

{
  const prior = boot({ stored: { confenge_pseo_attribution: firstTouch } });
  changeNeed(prior, "avaliação de imóvel");
  const genericRevisit = boot({ stored: prior.store });
  assert.equal(genericRevisit.fields.tema.value, "");
  const specializedRevisit = boot({ search: "?tema=Documenta%C3%A7%C3%A3o+t%C3%A9cnica+de+SST&jornada=sst", stored: prior.store });
  assert.equal(specializedRevisit.fields.tema.value, "Documentação técnica de SST");
  assert.equal(specializedRevisit.fields.jornada.value, "sst");
}

{
  const runtime = boot({
    search: `?tema=${encodeURIComponent(laborTheme)}&jornada=pericia&utm_source=gsc`,
    storageDenied: true,
  });
  changeNeed(runtime, "avaliação de imóvel");
  assert.equal(runtime.fields.jornada.value, "avaliacao");
  assert.equal(runtime.fields.tema.value, "");
  assert.equal(runtime.message.value, "");
}

{
  // Direct entry identifies the dedicated owner even without CTA metadata.
  const directLabor = boot({
    pathname: "/assistencia-tecnica-pericia-trabalhista/", hasForm: false,
    referrer: "https://www.google.com/",
  });
  assert.equal(
    JSON.parse(directLabor.store.confenge_pseo_attribution).route_family,
    "assistencia-tecnica-pericia-trabalhista",
  );
  const directValuation = boot({
    pathname: "/avaliacao-imoveis-urbanos/", hasForm: false,
    referrer: "https://www.google.com/",
  });
  assert.equal(
    JSON.parse(directValuation.store.confenge_pseo_attribution).route_family,
    "avaliacao-imoveis-urbanos",
  );

  // /servicos/ → dedicated labor page → home form. With storage denied,
  // both same-origin hops carry only approved public context and keep the
  // first landing while the dedicated page becomes the service provenance.
  const source = boot({ pathname: "/servicos/", hasForm: false, storageDenied: true });
  assert.equal(laborCtaAttrs.href, "/assistencia-tecnica-pericia-trabalhista/");
  assert.equal(laborFormCtaAttrs.href, "/#contato");
  source.click(clickDataset(laborCtaAttrs), laborCtaAttrs.href);
  assert.match(source.window.name, /^confenge:public-context:/);
  assert.equal(source.window.location.search, "");
  const carried = JSON.parse(source.window.name.slice("confenge:public-context:".length));
  assert.deepEqual(Object.keys(carried.context).sort(), ["asset_id", "jornada", "landing_url", "origem", "route_family", "tema"]);
  assert.equal(carried.source_origin, "https://confenge.com.br");
  assert.equal(carried.context.referrer, undefined);
  assert.equal(carried.context.utm_source, undefined);

  const laborPage = boot({
    pathname: "/assistencia-tecnica-pericia-trabalhista/", hasForm: false,
    storageDenied: true, referrer: "https://confenge.com.br/servicos/",
    windowName: source.window.name,
  });
  laborPage.click(clickDataset(laborFormCtaAttrs), laborFormCtaAttrs.href);
  const destination = boot({
    pathname: "/", storageDenied: true,
    referrer: "https://confenge.com.br/assistencia-tecnica-pericia-trabalhista/",
    windowName: laborPage.window.name,
  });
  assert.equal(destination.fields.jornada.value, "pericia");
  assert.equal(destination.fields.tema.value, laborTheme);
  assert.equal(destination.fields.origem.value, "/servicos/");
  assert.equal(destination.fields.landing_url.value, "/servicos/");
  assert.equal(destination.fields.landing_page.value, "/servicos/");
  assert.equal(destination.fields.source_origin_asset_id.value, "labor_sst_technical_assistance");
  assert.equal(destination.fields.source_origin_route_family.value, "assistencia-tecnica-pericia-trabalhista");
  assert.equal(destination.message.value, automaticMessage(laborTheme));
  assert.equal(destination.window.name, "");

  // Two real CTAs: /servicos/ → SST landing → /#contato. The second CTA
  // supplies the current topic, while origin/landing remain first-touch.
  assert.equal(sstLandingAttrs.href, "/seguranca-trabalho-apoio-tecnico/");
  assert.equal(sstUnsureAttrs.href, "/#contato");
  const deniedA = boot({ pathname: "/servicos/", hasForm: false, storageDenied: true });
  deniedA.click(clickDataset(sstLandingAttrs), sstLandingAttrs.href);
  const deniedB = boot({
    pathname: "/seguranca-trabalho-apoio-tecnico/", hasForm: false, storageDenied: true,
    referrer: "https://confenge.com.br/servicos/", windowName: deniedA.window.name,
  });
  deniedB.click(clickDataset(sstUnsureAttrs), sstUnsureAttrs.href);
  const deniedHome = boot({
    pathname: "/", storageDenied: true,
    referrer: "https://confenge.com.br/seguranca-trabalho-apoio-tecnico/", windowName: deniedB.window.name,
  });
  assert.equal(deniedHome.fields.origem.value, "/servicos/");
  assert.equal(deniedHome.fields.landing_url.value, "/servicos/");
  assert.equal(deniedHome.fields.tema.value, sstUnsureAttrs["data-tema"]);
  assert.equal(deniedHome.fields.jornada.value, "sst");

  const availableA = boot({ pathname: "/servicos/", hasForm: false });
  availableA.click(clickDataset(sstLandingAttrs), sstLandingAttrs.href);
  const availableB = boot({
    pathname: "/seguranca-trabalho-apoio-tecnico/", hasForm: false,
    referrer: "https://confenge.com.br/servicos/", stored: availableA.store,
  });
  availableB.click(clickDataset(sstUnsureAttrs), sstUnsureAttrs.href);
  const availableHome = boot({
    pathname: "/", referrer: "https://confenge.com.br/seguranca-trabalho-apoio-tecnico/", stored: availableB.store,
  });
  assert.equal(availableHome.fields.origem.value, "/servicos/");
  assert.equal(availableHome.fields.landing_url.value, "/servicos/");
  assert.equal(availableHome.fields.tema.value, sstUnsureAttrs["data-tema"]);
  assert.equal(availableHome.fields.jornada.value, "sst");

  const prefix = "confenge:public-context:";
  const saved = JSON.parse(source.window.name.slice(prefix.length));
  const cases = [
    { name: "external_referrer", referrer: "https://example.invalid/servicos/", saved },
    { name: "absent_referrer", referrer: "", saved },
    { name: "wrong_source_path", referrer: "https://confenge.com.br/outra-rota/", saved },
    { name: "future_timestamp", referrer: "https://confenge.com.br/servicos/", saved: { ...saved, saved_at: Date.now() + 60 * 1000 } },
    { name: "expired_timestamp", referrer: "https://confenge.com.br/servicos/", saved: { ...saved, saved_at: Date.now() - (10 * 60 * 1000 + 1) } },
    { name: "http_origin", origin: "http://confenge.com.br", referrer: "https://confenge.com.br/servicos/", saved },
    { name: "www_origin", origin: "https://www.confenge.com.br", referrer: "https://confenge.com.br/servicos/", saved },
    { name: "port_origin", origin: "https://confenge.com.br:8443", referrer: "https://confenge.com.br/servicos/", saved },
  ];
  for (const invalid of cases) {
    const rejected = boot({
      pathname: "/",
      storageDenied: true,
      referrer: invalid.referrer,
      origin: invalid.origin,
      windowName: `${prefix}${JSON.stringify(invalid.saved)}`,
    });
    assert.equal(rejected.fields.tema.value, "", invalid.name);
    assert.equal(rejected.window.name, "", `${invalid.name}_cleared`);
  }
}

console.log("stale need context: source assembly checks passed");
