/**
 * Unit test: shipped script.js track() must not push PII-like params.
 * Runs the real script in a minimal browser sandbox (vm).
 */
import fs from "fs";
import vm from "vm";
import { URLSearchParams } from "url";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, "../..");
const code = fs.readFileSync(path.join(root, "script.js"), "utf8");
const analyticsSource = fs.readFileSync(path.join(root, "js/modules/analytics.js"), "utf8");

if (!analyticsSource.includes("'/api/web/collect'") || analyticsSource.includes("'/.netlify/functions/collect'")) {
  console.error("FAIL: browser analytics must use the canonical Netcup collector route");
  process.exit(1);
}

const dataLayer = [];
const sessionValues = new Map();
const sessionStorage = {
  getItem: (key) => sessionValues.get(key) || null,
  setItem: (key, value) => sessionValues.set(key, String(value)),
};
const document = {
  readyState: "complete",
  querySelector: () => null,
  querySelectorAll: () => [],
  getElementById: () => null,
  documentElement: { scrollHeight: 2000 },
  addEventListener: () => {},
  body: { classList: { remove() {}, add() {} } },
};
const windowObj = {
  dataLayer,
  // This is the only deferred event shape allowed before form.js publishes
  // confengeTrack. Extra keys, PII and malformed records must not survive.
  confengeDeferredEvents: [
    { event: "tool_referral_visit", props: { touch_outcome: "accepted", storage_mode: "memory" } },
    { event: "tool_referral_visit", props: { touch_outcome: "accepted", storage_mode: "persistent", ref: "never-admit" } },
    { event: "tool_referral_visit", props: { touch_outcome: "ignored", storage_mode: "memory" } },
  ],
  matchMedia: () => ({ matches: false }),
  location: {
    pathname: "/conteudos/sinapi-desonerado-nao-desonerado/",
    search: "",
    hash: "",
  },
  document,
  addEventListener: () => {},
  innerHeight: 800,
  scrollY: 0,
  sessionStorage,
  crypto: { randomUUID: () => "8e0bdd75-a332-45d8-8ec9-5d98843f0000" },
  CONFENGE_DEBUG_ANALYTICS: false,
};
windowObj.window = windowObj;

const sandbox = { window: windowObj, document, console, URLSearchParams, sessionStorage };
vm.createContext(sandbox);
vm.runInContext(code, sandbox);

const deferredVisits = sandbox.window.dataLayer.filter((event) => event.event === "tool_referral_visit");
if (deferredVisits.length !== 1 || deferredVisits[0].storage_mode !== "memory" || JSON.stringify(deferredVisits[0]).includes("never-admit")) {
  console.error("FAIL: deferred referral event must replay once with its finite no-PII shape", deferredVisits);
  process.exit(1);
}
if (!Array.isArray(sandbox.window.confengeDeferredEvents) || sandbox.window.confengeDeferredEvents.length !== 0) {
  console.error("FAIL: deferred referral queue must be consumed", sandbox.window.confengeDeferredEvents);
  process.exit(1);
}

const optOutWindow = {
  ...windowObj,
  dataLayer: [],
  confengeDeferredEvents: [
    { event: "tool_referral_visit", props: { touch_outcome: "accepted", storage_mode: "persistent" } },
  ],
  localStorage: { getItem: (key) => key === "confenge_analytics" ? "denied" : null },
};
optOutWindow.window = optOutWindow;
const optOutSandbox = { window: optOutWindow, document, console, URLSearchParams, sessionStorage };
vm.createContext(optOutSandbox);
vm.runInContext(code, optOutSandbox);
if (optOutWindow.dataLayer.some((event) => event.event === "tool_referral_visit") || optOutWindow.confengeDeferredEvents.length !== 0) {
  console.error("FAIL: deferred referral event must respect analytics opt-out and still be cleared", optOutWindow);
  process.exit(1);
}

const track = sandbox.window.confengeTrack;
if (typeof track !== "function") {
  console.error("FAIL: confengeTrack not exported");
  process.exit(1);
}
const sessionId = sandbox.window.confengeSessionId;
if (typeof sessionId !== "function") {
  console.error("FAIL: confengeSessionId not exported");
  process.exit(1);
}
const firstSessionId = sessionId();
if (!/^sess-[0-9a-f]{27}$/.test(firstSessionId) || sessionId() !== firstSessionId) {
  console.error("FAIL: stable non-PII session id", firstSessionId, sessionId());
  process.exit(1);
}

const runWithBlockedSessionStorage = (uuid) => {
  const blockedStorage = {
    getItem: () => { throw new Error("storage blocked"); },
    setItem: () => { throw new Error("storage blocked"); },
  };
  const isolatedWindow = {
    ...windowObj,
    dataLayer: [],
    sessionStorage: blockedStorage,
    crypto: { randomUUID: () => uuid },
  };
  isolatedWindow.window = isolatedWindow;
  const isolatedSandbox = {
    window: isolatedWindow,
    document,
    console,
    URLSearchParams,
    sessionStorage: blockedStorage,
  };
  vm.createContext(isolatedSandbox);
  vm.runInContext(code, isolatedSandbox);
  return [isolatedWindow.confengeSessionId(), isolatedWindow.confengeSessionId()];
};
const blockedSessionA = runWithBlockedSessionStorage("8e0bdd75-a332-45d8-8ec9-5d98843f0001");
const blockedSessionB = runWithBlockedSessionStorage("8e0bdd75-a332-45d8-8ec9-5d98843f0002");
if (
  blockedSessionA[0] !== blockedSessionA[1]
  || blockedSessionB[0] !== blockedSessionB[1]
  || blockedSessionA[0] === blockedSessionB[0]
) {
  console.error("FAIL: storage-blocked sessions must stay page-stable without becoming global constants", {
    blockedSessionA,
    blockedSessionB,
  });
  process.exit(1);
}

const waProtocol = sandbox.window.__CONFENGE_EVENT_CONTRACT?.appendWhatsappProtocol;
if (typeof waProtocol !== "function") {
  console.error("FAIL: WhatsApp protocol helper not exported");
  process.exit(1);
}
const waAttrs = { href: "https://wa.me/5548988344559?text=Mensagem%20existente" };
const waLink = {
  getAttribute: (key) => waAttrs[key] || "",
  setAttribute: (key, value) => { waAttrs[key] = value; },
};
const protocol = waProtocol(waLink, "e-session-abcdef12");
if (protocol !== "CFG-WA-ABCDEF12" || !decodeURIComponent(waAttrs.href.replace(/\+/g, "%20")).includes("Mensagem existente\nProtocolo CONFENGE: CFG-WA-ABCDEF12")) {
  console.error("FAIL: WhatsApp protocol not appended", { protocol, waAttrs });
  process.exit(1);
}
waProtocol(waLink, "e-session-12345678");
const decodedWa = decodeURIComponent(waAttrs.href.replace(/\+/g, "%20"));
if (!decodedWa.includes("CFG-WA-12345678") || decodedWa.includes("CFG-WA-ABCDEF12")) {
  console.error("FAIL: WhatsApp protocol not replaced idempotently", decodedWa);
  process.exit(1);
}

track("whatsapp_click", {
  page_path: "/x",
  cta_label: "ok",
  email: "should@not.pass",
  phone: "+5548999999999",
  long: "x".repeat(200),
});

const last = sandbox.window.dataLayer[sandbox.window.dataLayer.length - 1];
if (!last || last.event !== "whatsapp_click") {
  console.error("FAIL: event not pushed", last);
  process.exit(1);
}
if (last.email || last.phone || last.long) {
  console.error("FAIL: PII leaked", last);
  process.exit(1);
}
if (last.cta_label !== "ok" || last.page_path !== "/x") {
  console.error("FAIL: safe params missing", last);
  process.exit(1);
}
if (last.session_id !== firstSessionId) {
  console.error("FAIL: analytics event missing stable session id", last);
  process.exit(1);
}

track("whatsapp_click", {
  page_path: "/contato?email=should-not-pass%40example.com#mensagem",
  nested: { email: "should-not-pass@example.com" },
  list: ["should-not-pass@example.com"],
  count: 2,
  accepted: true,
});
const pathOnly = sandbox.window.dataLayer[sandbox.window.dataLayer.length - 1];
if (pathOnly.page_path !== "/contato" || pathOnly.nested || pathOnly.list) {
  console.error("FAIL: page path/query or non-primitive params leaked", pathOnly);
  process.exit(1);
}
if (pathOnly.count !== 2 || pathOnly.accepted !== true) {
  console.error("FAIL: safe primitive analytics params were lost", pathOnly);
  process.exit(1);
}
for (const unsafePath of ["/contato/ana%40example.test/", "/contato/ana%2540example.test/", "//tracker.example/collect", "/\\tracker", "/contato%0Aemail@example.test"]) {
  track("whatsapp_click", { page_path: unsafePath });
  const rejectedPath = sandbox.window.dataLayer[sandbox.window.dataLayer.length - 1];
  if (rejectedPath.page_path !== windowObj.location.pathname || JSON.stringify(rejectedPath).includes("ana%40example") || JSON.stringify(rejectedPath).includes("email@example")) {
    console.error("FAIL: unsafe or decoded-PII page path leaked", { unsafePath, rejectedPath });
    process.exit(1);
  }
}
for (const unsafeTopic of ["ana%2540example.test", "ana%40example.test%ZZ", "ana%2525252540example.test"]) {
  track("whatsapp_click", { page_path: "/", topic: unsafeTopic });
  const encodedParam = sandbox.window.dataLayer[sandbox.window.dataLayer.length - 1];
  if (encodedParam.topic) {
    console.error("FAIL: encoded or malformed PII parameter leaked", { unsafeTopic, encodedParam });
    process.exit(1);
  }
}
if (/plausible/.test(analyticsSource) || analyticsSource.includes("window.gtag(")) {
  console.error("FAIL: analytics must not forward the first-party queue to an ambient third-party tag");
  process.exit(1);
}

track("lead_form_submit", {
  page_path: "/",
  journey: "contrato",
  stage_category: "problema urgente em contrato",
  nome: "Alice",
  email: "alice@example.com",
  telefone: "48988887777",
  mensagem: "conteudo sensivel do edital",
  empresa: "Construtora X",
});
const sub = sandbox.window.dataLayer[sandbox.window.dataLayer.length - 1];
if (sub.nome || sub.email || sub.telefone || sub.mensagem || sub.empresa) {
  console.error("FAIL: PII field names not stripped", sub);
  process.exit(1);
}
if (sub.journey !== "contrato" || sub.stage_category !== "problema urgente em contrato") {
  console.error("FAIL: safe enums missing", sub);
  process.exit(1);
}

track("lead_persisted", {
  page_path: "/",
  lead_id: "48999990000",
});
const taintedId = sandbox.window.dataLayer[sandbox.window.dataLayer.length - 1];
if (taintedId.lead_id) {
  console.error("FAIL: PII-like value leaked through an identifier field", taintedId);
  process.exit(1);
}

const beforeMalformed = sandbox.window.dataLayer.length;
track("lead_persisted", {
  page_path: "/",
  lead_id: "Joao Silva",
  free_text: "detalhes confidenciais",
});
if (sandbox.window.dataLayer.length !== beforeMalformed) {
  console.error("FAIL: malformed entity id event must fail closed", sandbox.window.dataLayer.at(-1));
  process.exit(1);
}

// A transport failure must retry the exact same client event IDs. The collector
// deduplicates those IDs if it persisted before a lost response, so retrying a
// 503 does not create a second measurement.
const runRetryProbe = async ({ status, optOut = false, extraEvents = 0 } = {}) => {
  const timers = [];
  const calls = [];
  const retryDocument = {
    readyState: "complete",
    querySelector: () => null,
    querySelectorAll: () => [],
    getElementById: () => null,
    addEventListener: () => {},
    documentElement: { scrollHeight: 2000 },
    body: { classList: { remove() {}, add() {} }, getAttribute: () => null },
  };
  const retryWindow = {
    dataLayer: [],
    location: { pathname: "/", search: "", hash: "" },
    document: retryDocument,
    matchMedia: () => ({ matches: false }),
    addEventListener: () => {},
    innerHeight: 800,
    scrollY: 0,
    sessionStorage: { getItem: () => null, setItem: () => {} },
    crypto: { randomUUID: () => "9e0bdd75-a332-45d8-8ec9-5d98843f0000" },
  };
  retryWindow.window = retryWindow;
  const retryFetch = (url, init) => {
    calls.push({ url, init });
    const responseStatus = Array.isArray(status)
      ? status[Math.min(calls.length - 1, status.length - 1)]
      : status;
    return Promise.resolve({ status: responseStatus });
  };
  const retrySandbox = {
    window: retryWindow,
    document: retryDocument,
    console,
    URLSearchParams,
    sessionStorage: retryWindow.sessionStorage,
    fetch: retryFetch,
    navigator: {},
    setTimeout(fn) { timers.push(fn); return timers.length; },
    clearTimeout() {},
  };
  retryWindow.fetch = retryFetch;
  vm.createContext(retrySandbox);
  vm.runInContext(code, retrySandbox);
  for (let i = 0; i < extraEvents; i += 1) {
    retryWindow.confengeTrack("whatsapp_click", { page_path: "/", cta_position: `probe_${i}` });
  }
  if (optOut) retryWindow.CONFENGE_ANALYTICS_OPT_OUT = true;
  const runTimer = async () => {
    const timer = timers.shift();
    if (timer) timer();
    for (let i = 0; i < 4; i += 1) await Promise.resolve();
  };
  for (let i = 0; i < 12 && timers.length; i += 1) await runTimer();
  return { calls, timers };
};
const retried = await runRetryProbe({ status: [503, 202] });
if (retried.calls.length !== 2) {
  console.error("FAIL: 503 analytics batch was not retried once", retried.calls);
  process.exit(1);
}
const retryIds = retried.calls.map((call) => JSON.parse(call.init.body).events.map((event) => event.props.event_id));
if (!retryIds[0].length || JSON.stringify(retryIds[0]) !== JSON.stringify(retryIds[1]) || !retryIds[0].every((id) => /^evt-/.test(id))) {
  console.error("FAIL: analytics retry did not preserve generated event IDs", retryIds);
  process.exit(1);
}
const clientFailure = await runRetryProbe({ status: 400 });
if (clientFailure.calls.length !== 1) {
  console.error("FAIL: permanent 4xx analytics response must not retry", clientFailure.calls);
  process.exit(1);
}
const optedOut = await runRetryProbe({ status: 503, optOut: true });
if (optedOut.calls.length !== 0) {
  console.error("FAIL: analytics opt-out must discard queued events", optedOut.calls);
  process.exit(1);
}
// GA4 is absent until explicit grant, uses its own queue, and only receives a
// projected public event shape. This is a DOM/network mock; no Google request
// is made by the test.
{
  const gaStorage = new Map();
  const gaScripts = [];
  const footer = { appendChild() {} };
  const gaCanonical = { href: "https://confenge.com.br/" };
  const gaDocument = {
    readyState: "complete", documentElement: { scrollHeight: 2000 }, referrer: "https://referrer.example/?email=blocked@example.test",
    body: { classList: { remove() {}, add() {} }, getAttribute: () => null },
    head: { appendChild(node) { gaScripts.push(node); } },
    querySelector: (selector) => selector === "footer" ? footer : (selector === 'link[rel="canonical"][href]' ? gaCanonical : null),
    querySelectorAll: () => [], getElementById: () => null, addEventListener() {},
    createTextNode: () => ({}),
    createElement: () => ({ setAttribute() {}, addEventListener() {}, appendChild() {}, classList: {}, hidden: false }),
  };
  const gaWindow = {
    dataLayer: [], location: { pathname: "/contato?email=blocked@example.test", search: "?email=blocked@example.test", hash: "#x" },
    document: gaDocument, matchMedia: () => ({ matches: false }), addEventListener() {}, innerHeight: 800, scrollY: 0,
    sessionStorage: { getItem: () => null, setItem: () => {} },
    localStorage: { getItem: (k) => gaStorage.get(k) || null, setItem: (k, v) => gaStorage.set(k, String(v)) },
  };
  gaWindow.window = gaWindow;
  const gaSandbox = { window: gaWindow, document: gaDocument, console, URL, URLSearchParams, sessionStorage: gaWindow.sessionStorage, localStorage: gaWindow.localStorage, navigator: {}, setTimeout: () => 0, clearTimeout() {} };
  vm.createContext(gaSandbox); vm.runInContext(code, gaSandbox);
  if (gaScripts.length || gaWindow.confengeGaQueue) {
    console.error("FAIL: Google Analytics loaded before explicit consent", { gaScripts, queue: gaWindow.confengeGaQueue }); process.exit(1);
  }
  gaWindow.confengeTrack("tool_commerce_step", {
    step: "pricing_view", tool_id: "shared-wallet", package_id: "creditos-1",
    order_id: "private-order", uid: "private-account", receipt_id: "private-receipt",
    file_hash: "private-file", input: "private-input", email: "private@example.test",
    event_id: "private-id", page_path: "/private-account/", balance: 200,
  });
  const privateSafe = gaWindow.dataLayer.filter((entry) => entry.event === "tool_commerce_step");
  if (gaScripts.length || gaWindow.confengeGaQueue || privateSafe.length !== 1
      || JSON.stringify(privateSafe).includes("private") || "balance" in privateSafe[0]
      || !/^evt-/.test(privateSafe[0].event_id)) {
    console.error("FAIL: commerce event consent or finite projection", { privateSafe }); process.exit(1);
  }
  const validCount = gaWindow.dataLayer.length;
  for (const props of [
    { step: "payment_confirmed", tool_id: "customer-account" },
    { step: "paid_from_redirect", tool_id: "shared-wallet" },
    { step: "wallet_view", tool_id: "shared-wallet", payment_flow: "private@example.test" },
    { step: "wallet_view", tool_id: "shared-wallet", package_id: "creditos-1000" },
    { step: "wallet_view" },
  ]) gaWindow.confengeTrack("tool_commerce_step", props);
  if (gaWindow.dataLayer.length !== validCount) {
    console.error("FAIL: invalid commerce dimensions entered the client queue"); process.exit(1);
  }
  gaWindow.confengeSetGoogleAnalyticsConsent("granted");
  gaWindow.confengeTrack("lead_form_submit", { page_path: "/contato?email=blocked@example.test", route_family: "contact", lead_id: "lead-0123456789abcdef0123456789a", mensagem: "private" });
  const gaQueue = gaWindow.confengeGaQueue || [];
  const gaText = JSON.stringify(gaQueue);
  if (gaScripts.length !== 1 || !/gtag\/js\?id=G-MT2G5L4KBR&l=confengeGaQueue/.test(gaScripts[0].src || "") || gaText.includes("blocked@example") || gaText.includes("lead-") || gaText.includes("private") || gaText.includes("session_id") || !gaQueue.some((item) => item[0] === "event" && item[1] === "lead_form_submit")) {
    console.error("FAIL: GA4 consent projection leaked or did not load safely", { gaScripts, gaQueue }); process.exit(1);
  }
  const pageViewsAfterGrant = gaQueue.filter((item) => item[0] === "event" && item[1] === "page_view").length;
  if (pageViewsAfterGrant !== 1) {
    console.error("FAIL: initial GA4 grant must emit exactly one manual page view", { pageViewsAfterGrant, gaQueue }); process.exit(1);
  }
  const expectedConsent = JSON.stringify({ analytics_storage: "denied", ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied" });
  // Non-campaign query keys never reach GA4; an external referrer is reduced
  // to its origin, without the path or query that carried the e-mail.
  const expectedProjection = JSON.stringify({ page_location: "https://confenge.com.br/", page_referrer: "https://referrer.example/", page_title: "CONFENGE" });
  const initialConsent = gaQueue.find((item) => item[0] === "consent" && item[1] === "default");
  const grantedConsent = gaQueue.find((item) => item[0] === "consent" && item[1] === "update");
  const config = gaQueue.find((item) => item[0] === "config");
  const projectedEvents = gaQueue.filter((item) => item[0] === "event");
  if (!initialConsent || !grantedConsent || JSON.stringify(initialConsent[2]) !== expectedConsent || JSON.stringify(grantedConsent[2]) !== expectedConsent.replace('"analytics_storage":"denied"', '"analytics_storage":"granted"') || !config || config[1] !== "G-MT2G5L4KBR" || config[2].allow_google_signals !== false || config[2].send_page_view !== false || JSON.stringify({ page_location: config[2].page_location, page_referrer: config[2].page_referrer, page_title: config[2].page_title }) !== expectedProjection || projectedEvents.some((item) => JSON.stringify(item[2]) !== expectedProjection)) {
    console.error("FAIL: GA4 consent or event projection changed", { gaQueue }); process.exit(1);
  }
  const beforeCommerce = gaQueue.length;
  gaWindow.confengeTrack("tool_commerce_step", { step: "order_started", tool_id: "bim-ifc-excel",
    package_id: "creditos-3", payment_flow: "pix", order_id: "private-order", value: 3990 });
  gaWindow.confengeTrack("tool_complete", { tool: "private-customer-input", result: 600, uid: "private-uid" });
  if (gaQueue.length !== beforeCommerce) {
    console.error("FAIL: first-party tool observations changed the external analytics export contract"); process.exit(1);
  }
  const beforeRevoke = gaQueue.length;
  gaWindow.confengeSetGoogleAnalyticsConsent("denied");
  const afterRevoke = gaQueue.length;
  gaWindow.confengeTrack("cta_click", { page_path: "/", cta_id: "hero" });
  gaWindow.confengeTrack("tool_commerce_step", { step: "payment_confirmed", tool_id: "shared-wallet", payment_flow: "pix" });
  if (gaQueue.length !== afterRevoke || afterRevoke !== beforeRevoke + 1 || gaWindow[`ga-disable-G-MT2G5L4KBR`] !== true) {
    console.error("FAIL: revoked GA4 consent still exported an event", { beforeRevoke, afterRevoke, gaQueue }); process.exit(1);
  }
  gaWindow.confengeSetGoogleAnalyticsConsent("granted");
  gaWindow.confengeTrack("lead_form_success", { page_path: "/", lead_id: "lead-0123456789abcdef0123456789a", receipt_id: "private-receipt" });
  const regrantedPageViews = gaQueue.filter((item) => item[0] === "event" && item[1] === "page_view").length;
  if (gaScripts.length !== 1 || regrantedPageViews !== 2 || !gaQueue.some((item) => item[0] === "event" && item[1] === "lead_form_success") || JSON.stringify(gaQueue).includes("private-receipt")) {
    console.error("FAIL: GA4 regrant did not restore only the safe projection", { gaScripts, gaQueue }); process.exit(1);
  }
  gaCanonical.href = "https://confenge.com.br/cliente/ana%2540example.test/?email=secret@example.test";
  gaWindow.confengeTrack("cta_click", { page_path: "/cliente/ana-silva/" });
  const fallbackEvent = gaQueue[gaQueue.length - 1];
  if (fallbackEvent[0] !== "event" || fallbackEvent[1] !== "cta_click" || JSON.stringify(fallbackEvent[2]) !== JSON.stringify({ page_location: "https://confenge.com.br/404.html", page_referrer: "https://referrer.example/", page_title: "CONFENGE" })) {
    console.error("FAIL: GA4 must use only a canonical published path or the 404 fallback", { fallbackEvent }); process.exit(1);
  }
  const beforeMasterOptOut = gaQueue.length;
  gaWindow.CONFENGE_ANALYTICS_OPT_OUT = true;
  gaWindow.confengeTrack("cta_click", { page_path: "/", cta_id: "hero" });
  const afterMasterOptOut = gaQueue.length;
  gaWindow.confengeTrack("cta_click", { page_path: "/", cta_id: "hero" });
  if (afterMasterOptOut !== beforeMasterOptOut + 1 || gaQueue.length !== afterMasterOptOut || gaWindow[`ga-disable-G-MT2G5L4KBR`] !== true) {
    console.error("FAIL: master opt-out did not revoke GA4 before early return", { beforeMasterOptOut, afterMasterOptOut, gaQueue }); process.exit(1);
  }
}
// GA4 campaign attribution: utm_* and gclid survive in page_location; every
// other query key is dropped, and the referrer leaves only as an external origin.
function gaCampaignProjection({ search, referrer, canonical = "https://confenge.com.br/medicoes-glosas-obras-publicas/" }) {
  const storage = new Map();
  const doc = {
    readyState: "complete", documentElement: { scrollHeight: 2000 }, referrer,
    body: { classList: { remove() {}, add() {} }, getAttribute: () => null },
    head: { appendChild() {} },
    querySelector: (selector) => selector === 'link[rel="canonical"][href]' ? { href: canonical } : null,
    querySelectorAll: () => [], getElementById: () => null, addEventListener() {},
    createTextNode: () => ({}),
    createElement: () => ({ setAttribute() {}, addEventListener() {}, appendChild() {}, classList: {}, hidden: false }),
  };
  const win = {
    dataLayer: [], location: { pathname: new URL(canonical).pathname, search, hash: "#secao" },
    document: doc, matchMedia: () => ({ matches: false }), addEventListener() {}, innerHeight: 800, scrollY: 0,
    sessionStorage: { getItem: () => null, setItem: () => {} },
    localStorage: { getItem: (k) => storage.get(k) || null, setItem: (k, v) => storage.set(k, String(v)) },
  };
  win.window = win;
  const sandbox = { window: win, document: doc, console, URL, URLSearchParams, sessionStorage: win.sessionStorage, localStorage: win.localStorage, navigator: {}, setTimeout: () => 0, clearTimeout() {} };
  vm.createContext(sandbox); vm.runInContext(code, sandbox);
  win.confengeSetGoogleAnalyticsConsent("granted");
  win.confengeTrack("cta_click", { page_path: "/medicoes-glosas-obras-publicas/", cta_id: "hero" });
  const queue = win.confengeGaQueue || [];
  const config = queue.find((item) => item[0] === "config");
  const events = queue.filter((item) => item[0] === "event");
  return { config: config && config[2], names: events.map((item) => item[1]), events: events.map((item) => item[2]) };
}
{
  const kept = gaCampaignProjection({
    search: "?utm_source=youtube&utm_medium=video&utm_campaign=glosas-medicao&utm_content=short_01&utm_term=glosa%20de%20medicao&utm_id=lancamento-dez&gclid=Cj0KCQiA-abc_DEF123",
    referrer: "https://www.youtube.com/watch?v=abc123&list=private",
  });
  const expectedLocation = "https://confenge.com.br/medicoes-glosas-obras-publicas/?utm_source=youtube&utm_medium=video&utm_campaign=glosas-medicao&utm_term=glosa+de+medicao&utm_content=short_01&utm_id=lancamento-dez&gclid=Cj0KCQiA-abc_DEF123";
  const projections = [kept.config, ...kept.events];
  if (!kept.config || kept.names.filter((name) => name === "page_view").length !== 1 || !kept.names.includes("cta_click") || projections.some((item) => item.page_location !== expectedLocation || item.page_referrer !== "https://www.youtube.com/" || item.page_title !== "CONFENGE")) {
    console.error("FAIL: GA4 must keep utm_* and gclid in page_location and send the external referrer origin", { kept }); process.exit(1);
  }
}
{
  const dropped = gaCampaignProjection({
    search: "?email=ana@example.test&nome=Ana&telefone=48999990000&q=glosa&fbclid=abc123&utm_source=ana%40example.test&utm_campaign=48999990000&utm_medium=%3Cscript%3E&utm_content=" + "x".repeat(101) + "&gclid=short&UTM_SOURCE=upper",
    referrer: "https://confenge.com.br/conteudos/?email=ana@example.test",
  });
  const text = JSON.stringify(dropped);
  const projections = [dropped.config, ...dropped.events];
  if (!dropped.config || projections.some((item) => item.page_location !== "https://confenge.com.br/medicoes-glosas-obras-publicas/" || item.page_referrer !== "" || item.page_title !== "CONFENGE")
      || /ana|example|4899999|fbclid|nome|telefone|script|xxxx|upper|secao/i.test(text)) {
    console.error("FAIL: GA4 exported a non-campaign query key, an unsafe campaign value or an internal referrer", { dropped }); process.exit(1);
  }
  for (const referrer of ["http://localhost:8080/admin", "https://192.168.0.10/painel", "https://www.confenge.com.br/contato/", "android-app://com.google.android.gm/", "not a url"]) {
    const local = gaCampaignProjection({ search: "", referrer });
    if ([local.config, ...local.events].some((item) => item.page_referrer !== "")) {
      console.error("FAIL: GA4 referrer must be empty for internal, local or non-web referrers", { referrer, local }); process.exit(1);
    }
  }
}
const drained = await runRetryProbe({ status: [503, 202], extraEvents: 30 });
const drainedEvents = drained.calls.flatMap((call) => JSON.parse(call.init.body).events);
const drainedIds = new Set(drainedEvents.map((event) => event.props.event_id));
if (drained.calls.length < 3 || drainedIds.size !== 32) {
  console.error("FAIL: retried analytics queue above one batch did not drain", { calls: drained.calls.length, ids: drainedIds.size });
  process.exit(1);
}

console.log("ANALYTICS_UNIT_OK", JSON.stringify({ last, pathOnly, submit: sub, whatsapp_protocol: protocol, retried: retryIds[0].length, drained: drained.calls.length }));
