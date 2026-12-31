/**
 * Relatório semanal: só conta como visita o acesso com sinal de gente, atribui
 * a origem pelo link marcado antes do site de origem e nunca chama clique de pedido.
 */
import assert from "assert/strict";
import path from "path";
import { createRequire } from "module";
import { fileURLToPath } from "url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const require = createRequire(import.meta.url);
const { buildVisitReport, renderVisitReport, channelOf } = require(path.join(root, "netlify/functions/lib/visit-report.cjs"));

const NOW = Date.parse("2027-01-11T04:07:00Z"); // segunda-feira, 01h07 em São Paulo
let n = 0;
const ev = (sid, event, ts, props = {}, extra = {}) => ({ sid, event, ts, path: extra.path || "/", ip_hash: extra.ip || `ip-${sid}`,
  client: extra.client, props: { event_id: `evt-${(n += 1)}`, ...props } });
const DAY = "2027-01-06T15:00:00Z";
const events = [
  // YouTube pelo link marcado, sem site de origem, com clique no WhatsApp
  ev("yt", "page_view", DAY, { entry_source: "youtube", entry_content: "steel-frame-longo" }),
  ev("yt", "whatsapp_click", "2027-01-06T15:00:30Z"),
  // aplicativo do Instagram sem site de origem
  ev("ig", "page_view", DAY, {}, { client: { device: "mobile", app: "instagram" } }),
  // sem origem e sem ação: não confirmado
  ev("ghost", "page_view", DAY),
  // sem origem, mas ficou 12 s
  ev("stay", "page_view", DAY), ev("stay", "web_vital", "2027-01-06T15:00:12Z"),
  // robô declarado, mesmo com rolagem; equipe, mesmo com clique
  ev("bot", "page_view", DAY, { referrer_host: "www.google.com" }, { client: { device: "desktop", automated: true } }),
  ev("bot", "scroll_depth", DAY),
  ev("wd", "page_view", DAY, { automation: "webdriver", referrer_host: "www.google.com" }),
  ev("team", "page_view", DAY, { audience: "team" }), ev("team", "whatsapp_click", DAY),
  // preso na verificação antirrobô
  ev("stuck", "page_view", DAY, { referrer_host: "www.google.com.br" }, { path: "/pgr/" }),
  ev("stuck", "lead_form_start", DAY, {}, { path: "/pgr/" }),
  ev("stuck", "lead_form_error", DAY, { validation_category: "antibot_pending" }, { path: "/pgr/" }),
  // simulador de projetos: calculou 300 m² e abriu o resumo
  ev("stay", "project_order_step", "2027-01-06T15:00:13Z", { step: "started", area_band: "251-500" }, { path: "/projetos-prontos/" }),
  ev("stay", "project_order_step", "2027-01-06T15:00:14Z", { step: "summary_opened", area_band: "251-500" }, { path: "/projetos-prontos/" }),
  // laudo: abriu o exemplo, baixou o PDF, foi à compra, criou pedido e pagou
  ev("yt", "page_view", DAY, {}, { path: "/conteudos/modelo-laudo-avaliacao-imovel/" }),
  ev("yt", "cta_click", DAY, { destination_type: "download", destination_path: "/assets/avaliacao-imobiliaria/laudo-de-avaliacao-exemplo-ficticio.pdf/" }, { path: "/conteudos/modelo-laudo-avaliacao-imovel/" }),
  ev("yt", "page_view", DAY, {}, { path: "/avaliacao-imoveis-urbanos/" }),
  ...["started", "order_created", "payment_opened", "payment_confirmed"].map((step) => ev("yt", "valuation_order_step", DAY, { step, delivery: "standard" }, { path: "/avaliacao-imoveis-urbanos/" })),
  // domingo 23h30 em São Paulo ainda é a semana fechada; segunda 00h30 já não é
  ev("sunday", "page_view", "2027-01-11T02:30:00Z", { referrer_host: "www.bing.com" }),
  ev("monday", "page_view", "2027-01-11T03:30:00Z", { referrer_host: "www.bing.com" }),
  // semana anterior
  ev("old", "page_view", "2026-12-30T15:00:00Z", { referrer_host: "www.google.com" }),
  // fixture nunca conta
  ev("fix", "page_view", DAY, { synthetic: true, referrer_host: "www.google.com" }),
];
// rajada: 20 visitas mudas do mesmo endereço no mesmo dia, mesmo com origem declarada
for (let i = 0; i < 20; i += 1) events.push(ev(`burst-${i}`, "page_view", DAY, { referrer_host: "www.google.com" }, { ip: "same" }));
events.push(events[0]); // reenvio do mesmo evento

const leads = [
  { received_at: DAY, session_id: "yt", commercial_stage: "lead_persisted" },
  { received_at: "2026-11-10T15:00:00Z", session_id: "gone", commercial_stage: "won" },
];
const report = buildVisitReport(events, leads, { now: NOW });
const { week, previous, sales } = report;
assert.deepEqual([week.from, week.to, previous.from, previous.to], ["2027-01-04", "2027-01-10", "2026-12-28", "2027-01-03"]);
assert.equal(week.visits, 5, "yt, ig, stay, stuck e sunday");
assert.deepEqual(week.excluded, { unconfirmed: 1, automated: 22, team: 1 });
assert.equal(previous.visits, 1);
const channel = (key) => week.channels.find((c) => c.key === key);
assert.deepEqual(channel("youtube"), { key: "youtube", visits: 1, acted: 1, contact: 1, requests: 1 });
assert.equal(channel("instagram").visits, 1);
assert.equal(channel("google").visits, 1);
assert.equal(channel("unknown").visits, 1);
assert.equal(week.channels.reduce((t, c) => t + c.visits, 0), week.visits, "as origens somam o total");
assert.equal(week.marked_links[0].key, "YouTube: steel-frame-longo");
assert.equal(week.direct_contact, 1, "clique da equipe não conta");
assert.equal(week.form_blocked_antibot, 1);
assert.equal(week.requests, 1, "pedido é registro no servidor");
assert.deepEqual(week.projects, { visits: 1, started: 1, proposal_requested: 0, summary_opened: 1, order_created: 0,
  payment_opened: 0, failed: 0, areas: [{ key: "251-500", visits: 1 }] });
assert.deepEqual(week.valuation, [{ key: "youtube", sample: 1, downloads: 1, offer: 1, started: 1, orders: 1, paid: 1 }]);
assert.deepEqual(sales, { requests_total: 2, proposals: 1, contracts: 1, without_progress: 1 });
assert.ok(report.findings.some((f) => /antirrobô/.test(f)));

assert.equal(channelOf({ source: "chatgpt.com" }), "ai");
assert.equal(channelOf({ referrer: "com.google.android.youtube" }), "youtube");
assert.equal(channelOf({ referrer: "l.instagram.com" }), "instagram");
assert.equal(channelOf({ referrer: "confenge.com.br" }), "unknown");
assert.equal(channelOf({ source: "parceiro", referrer: "www.google.com" }), "other_campaign", "link marcado prevalece");

const mail = renderVisitReport(report);
assert.match(mail.subject, /5 visitas e 1 pedido/);
assert.ok(!/%</.test(mail.html), "sem percentual em amostra pequena");
const hostile = renderVisitReport(buildVisitReport([ev("x", "page_view", DAY, { entry_source: "youtube", entry_content: "<img src=x>" })], [], { now: NOW }));
assert.ok(!hostile.html.includes("<img"), "texto vindo do link é escapado");
const empty = buildVisitReport([], [], { now: NOW });
assert.equal(empty.week.visits, 0);
assert.match(renderVisitReport(empty).html, /Nenhum registro na semana/);

// O coletor guarda só classes finitas do navegador, nunca o texto original.
process.env.LEAD_STORE = "memory";
const collect = require(path.join(root, "netlify/functions/collect.cjs"));
assert.equal(typeof collect.clientClass, "function");
const ua = (value) => collect.clientClass({ headers: { "user-agent": value } });
const PHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148";
assert.deepEqual(ua(`${PHONE} Instagram 350.0`), { device: "mobile", app: "instagram" });
assert.deepEqual(ua("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/143.0 Safari/537.36"), { device: "desktop" });
assert.equal(ua("Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)").automated, true);
assert.equal(ua("Mozilla/5.0 HeadlessChrome/143.0").automated, true);
assert.equal(ua("").automated, true);
assert.equal(ua("Mozilla/5.0 (Linux; Android 14; CUBOT X70) AppleWebKit/537.36 Chrome/143.0 Mobile Safari/537.36").automated, undefined, "celular Cubot não é robô");
console.log("visit_report OK");
