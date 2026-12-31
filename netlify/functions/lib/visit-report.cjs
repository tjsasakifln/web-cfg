/**
 * Relatório semanal de visitas e conversão, só com agregados.
 *
 * A unidade é a visita (sid), não a pessoa. Uma visita só entra no número
 * principal com sinal de gente: ação na página, 10 s ou mais, origem externa
 * ou link marcado. O resto aparece à parte, como não confirmado, em vez de
 * inflar o total. Pedido é registro real no servidor; clique nunca vira pedido.
 */
const { entryChannelOf } = require("./analytics-agg.cjs");
const { isFixtureOrSynthetic } = require("./event-contract.cjs");

const DAY = 864e5;
const TZ_OFFSET = 3 * 36e5; // America/Sao_Paulo, UTC-3 sem horário de verão
const REPORT_DAYS = 16; // duas semanas fechadas mais a folga do envio
const BURST_VISITS = 20; // mesmo endereço, mesmo dia, sem nenhuma ação
const SMALL_SAMPLE = 30;

const ACTIONS = new Set([
  "scroll_depth", "cta_click", "sst_cta_click", "whatsapp_click", "sst_whatsapp_click", "email_click",
  "content_to_service", "outbound_click", "internal_search", "proof_expand", "method_open",
  "tool_start", "tool_complete", "tool_download", "tool_copy", "tool_to_whatsapp", "tool_to_form",
  "tool_to_offer", "project_order_step", "valuation_order_step", "lead_form_start", "sst_form_start", "lead_form_step", "lead_form_submit",
  "sst_form_submit", "qualification_stage_select", "qualification_urgency_select",
]);
const DIRECT_CONTACT = new Set(["whatsapp_click", "sst_whatsapp_click", "email_click", "tool_to_whatsapp"]);
const FORM_START = new Set(["lead_form_start", "sst_form_start"]);
const FORM_TRY = new Set(["lead_form_submit", "sst_form_submit"]);
const SOLD = new Set(["proposal", "won"]);

const PROJECT_STEPS = [
  ["started", "Mexeram no cálculo"], ["proposal_requested", "Foram levadas a pedir proposta"],
  ["summary_opened", "Abriram o resumo da contratação"], ["order_created", "Criaram pedido"],
  ["payment_opened", "Seguiram para o pagamento"], ["failed", "Encontraram falha na compra"],
];
// The example report, its PDF and the purchase page of the valuation report.
const SAMPLE_PAGE = "/conteudos/modelo-laudo-avaliacao-imovel/";
const SAMPLE_PDF = "laudo-de-avaliacao-exemplo-ficticio.pdf";
const VALUATION_PAGE = "/avaliacao-imoveis-urbanos/";
const AREA_LABEL = { none: "Área não informada", "up-to-100": "Até 100 m²", "101-250": "101 a 250 m²",
  "251-500": "251 a 500 m²", "501-1000": "501 a 1.000 m²", "over-1000": "Acima de 1.000 m²" };

const CHANNEL_LABEL = {
  google: "Google", other_search: "Outros buscadores", youtube: "YouTube", instagram: "Instagram",
  facebook: "Facebook", tiktok: "TikTok", linkedin: "LinkedIn", whatsapp: "WhatsApp", email: "E-mail",
  ai: "Assistentes de IA", other_referral: "Outros sites", other_campaign: "Outros links marcados",
  unknown: "Sem origem identificada",
};

function namedChannel(value) {
  const v = String(value || "").toLowerCase();
  if (!v) return "";
  if (/youtube|youtu\.be/.test(v)) return "youtube";
  if (/instagram|^ig$/.test(v)) return "instagram";
  if (/facebook|^fb$/.test(v)) return "facebook";
  if (/tiktok/.test(v)) return "tiktok";
  if (/linkedin|lnkd/.test(v)) return "linkedin";
  if (/whatsapp|^wa\.me$/.test(v)) return "whatsapp";
  if (/chatgpt|openai|perplexity|claude|gemini|copilot/.test(v)) return "ai";
  if (/^e-?mail|newsletter|^mail\.|gmail|outlook/.test(v)) return "email";
  return "";
}

/** Link marcado vale mais que o site de origem, que os aplicativos escondem. */
function channelOf({ source, referrer, app }) {
  if (source) {
    const named = namedChannel(source);
    if (named) return named;
    if (/^google/.test(source)) return "google";
    if (/^bing/.test(source)) return "other_search";
    return "other_campaign";
  }
  const named = namedChannel(referrer);
  if (named) return named;
  const byHost = entryChannelOf(referrer);
  if (byHost !== "unknown" && byHost !== "internal") return byHost === "social" ? "other_referral" : byHost;
  return app ? namedChannel(app) || "unknown" : "unknown";
}

function localDay(ts) {
  const t = typeof ts === "number" ? ts : Date.parse(ts || "");
  return Number.isFinite(t) ? new Date(t - TZ_OFFSET).toISOString().slice(0, 10) : "";
}

function buildVisits(events) {
  const visits = new Map();
  const seen = new Set();
  for (const ev of events || []) {
    const props = (ev && ev.props) || {};
    const sid = String((ev && ev.sid) || "");
    const at = Date.parse((ev && ev.ts) || "");
    if (!sid || !Number.isFinite(at) || isFixtureOrSynthetic(ev) || isFixtureOrSynthetic(props)) continue;
    if (props.event_id) {
      if (seen.has(props.event_id)) continue;
      seen.add(props.event_id);
    }
    let v = visits.get(sid);
    if (!v) {
      v = { sid, first: at, last: at, landingAt: Infinity, landing: "", names: new Set(), paths: new Set(),
        address: ev.ip_hash || "", source: "", content: "", referrer: "", app: "", device: "unknown",
        automated: false, team: false, contactPaths: new Set(), antibot: false, formError: false, backendError: false,
        projectSteps: new Set(), projectArea: "none", valuationSteps: new Set(), sampleDownload: false };
      visits.set(sid, v);
    }
    const path = String(ev.path || props.page_path || "/").slice(0, 180);
    v.first = Math.min(v.first, at);
    v.last = Math.max(v.last, at);
    v.names.add(ev.event);
    if (ev.event === "page_view") {
      v.paths.add(path);
      if (at < v.landingAt) { v.landingAt = at; v.landing = path; }
    }
    if (ev.event === "session_start" && props.landing_page) { v.landing = String(props.landing_page).slice(0, 180); v.landingAt = -1; }
    v.source = v.source || props.entry_source || "";
    v.content = v.content || props.entry_content || props.entry_campaign || "";
    if (props.referrer_host && entryChannelOf(props.referrer_host) !== "internal") v.referrer = v.referrer || props.referrer_host;
    const client = ev.client || {};
    if (client.device) v.device = client.device;
    if (client.app) v.app = client.app;
    if (client.automated === true || props.automation === "webdriver") v.automated = true;
    if (props.audience === "team") v.team = true;
    if (DIRECT_CONTACT.has(ev.event) || FORM_START.has(ev.event)) v.contactPaths.add(path);
    if (ev.event === "project_order_step") {
      v.projectSteps.add(props.step);
      if (props.area_band && props.area_band !== "none") v.projectArea = props.area_band;
    }
    if (ev.event === "valuation_order_step") v.valuationSteps.add(props.step);
    if (String(props.destination_path || "").includes(SAMPLE_PDF)) v.sampleDownload = true;
    if (ev.event === "lead_form_error") {
      v.formError = true;
      if (props.validation_category === "antibot_pending") v.antibot = true;
    }
    if (ev.event === "lead_form_backend_error") {
      v.backendError = true;
      if (props.error_code === "anti_abuse") v.antibot = true;
    }
  }
  const quiet = new Map();
  for (const v of visits.values()) {
    v.day = localDay(v.first);
    v.acted = [...v.names].some((name) => ACTIONS.has(name));
    v.channel = channelOf(v);
    if (!v.acted && v.address) {
      const key = `${v.address}|${v.day}`;
      quiet.set(key, (quiet.get(key) || 0) + 1);
    }
  }
  for (const v of visits.values()) {
    const burst = !v.acted && quiet.get(`${v.address}|${v.day}`) >= BURST_VISITS;
    v.kind = v.team ? "team"
      : v.automated || burst ? "automated"
        : v.acted || v.last - v.first >= 1e4 || v.channel !== "unknown" ? "person" : "unconfirmed";
  }
  return [...visits.values()];
}

const has = (v, set) => [...v.names].some((name) => set.has(name));

function countBy(rows, keyOf) {
  const map = new Map();
  for (const row of rows) map.set(keyOf(row), (map.get(keyOf(row)) || 0) + 1);
  return map;
}

function summarize(visits, leads, from, to) {
  const inWeek = visits.filter((v) => v.day >= from && v.day <= to);
  const people = inWeek.filter((v) => v.kind === "person");
  const newLeads = leads.filter((l) => { const d = localDay(l.received_at); return d >= from && d <= to; });
  const bySid = new Map(visits.map((v) => [v.sid, v]));
  const leadChannel = (l) => {
    const visit = l.session_id && bySid.get(String(l.session_id));
    if (visit) return visit.channel;
    let host = "";
    try { host = l.referrer ? new URL(l.referrer).hostname : ""; } catch { /* sem origem */ }
    return channelOf({ source: String(l.utm_source || "").toLowerCase(), referrer: host });
  };
  const leadsBy = countBy(newLeads, leadChannel);
  const group = (keyOf) => {
    const rows = new Map();
    for (const v of people) {
      const key = keyOf(v);
      if (!key) continue;
      const row = rows.get(key) || { key, visits: 0, acted: 0, contact: 0 };
      row.visits += 1;
      if (v.acted) row.acted += 1;
      if (v.contactPaths.size) row.contact += 1;
      rows.set(key, row);
    }
    return [...rows.values()].sort((a, b) => b.visits - a.visits || (a.key < b.key ? -1 : 1));
  };
  const channels = group((v) => v.channel).map((r) => ({ ...r, requests: leadsBy.get(r.key) || 0 }));
  for (const [key, requests] of leadsBy) {
    if (!channels.some((c) => c.key === key)) channels.push({ key, visits: 0, acted: 0, contact: 0, requests });
  }
  const contactPages = new Map();
  for (const v of people) for (const p of v.contactPaths) contactPages.set(p, (contactPages.get(p) || 0) + 1);
  const count = (test) => people.filter(test).length;
  return {
    from, to,
    visits: people.length,
    excluded: {
      unconfirmed: inWeek.filter((v) => v.kind === "unconfirmed").length,
      automated: inWeek.filter((v) => v.kind === "automated").length,
      team: inWeek.filter((v) => v.kind === "team").length,
    },
    acted: count((v) => v.acted),
    several_pages: count((v) => v.paths.size > 1),
    contact: count((v) => v.contactPaths.size > 0),
    direct_contact: count((v) => has(v, DIRECT_CONTACT)),
    form_started: count((v) => has(v, FORM_START)),
    form_tried: count((v) => has(v, FORM_TRY)),
    form_blocked_antibot: count((v) => v.antibot),
    form_backend_error: count((v) => v.backendError),
    form_error: count((v) => v.formError),
    tool_started: count((v) => v.names.has("tool_start") || v.names.has("tool_workflow_step")),
    requests: newLeads.length,
    projects: {
      visits: count((v) => v.paths.has("/projetos-prontos/") || v.projectSteps.size > 0),
      ...Object.fromEntries(PROJECT_STEPS.map(([step]) => [step, count((v) => v.projectSteps.has(step))])),
      areas: group((v) => (v.projectSteps.size ? v.projectArea : "")).map(({ key, visits: n }) => ({ key, visits: n })),
    },
    valuation: channels.map(({ key }) => {
      const n = (test) => count((v) => v.channel === key && test(v));
      return { key, sample: n((v) => v.paths.has(SAMPLE_PAGE)), downloads: n((v) => v.sampleDownload), offer: n((v) => v.paths.has(VALUATION_PAGE)),
        started: n((v) => v.valuationSteps.has("started")), orders: n((v) => v.valuationSteps.has("order_created")), paid: n((v) => v.valuationSteps.has("payment_confirmed")) };
    }).filter((r) => r.sample || r.downloads || r.offer || r.orders || r.paid),
    channels,
    devices: group((v) => v.device),
    landings: group((v) => v.landing).slice(0, 12),
    marked_links: group((v) => (v.content ? `${CHANNEL_LABEL[v.channel]}: ${v.content}` : "")).slice(0, 10),
    contact_pages: [...contactPages].map(([key, contact]) => ({ key, contact })).sort((a, b) => b.contact - a.contact).slice(0, 8),
  };
}

/** Só aponta o que a contagem sustenta; não atribui causa. */
function findings(week, sales) {
  const out = [];
  if (week.form_blocked_antibot) out.push(`${week.form_blocked_antibot} visita(s) ficaram presas na verificação antirrobô do formulário.`);
  if (week.form_started > week.requests) out.push(`${week.form_started} visita(s) começaram o formulário e ${week.requests} pedido(s) chegaram.`);
  const silent = week.landings.filter((l) => l.visits >= 10 && !l.contact).slice(0, 3);
  for (const l of silent) out.push(`${l.key} recebeu ${l.visits} visitas e nenhuma tentou contato.`);
  if (sales.without_progress) out.push(`${sales.without_progress} pedido(s) continuam sem andamento registrado. Sem isso, não dá para saber o que virou contrato.`);
  return out;
}

function buildVisitReport(events, leads, { now = Date.now() } = {}) {
  const visits = buildVisits(events);
  const real = leads || [];
  const today = Date.parse(`${localDay(now)}T00:00:00Z`);
  const day = (n) => new Date(today - n * DAY).toISOString().slice(0, 10);
  const week = summarize(visits, real, day(7), day(1));
  const previous = summarize(visits, real, day(14), day(8));
  const stage = (l) => l.commercial_stage || l.status || "lead_persisted";
  const sales = {
    requests_total: real.length,
    proposals: real.filter((l) => SOLD.has(stage(l))).length,
    contracts: real.filter((l) => stage(l) === "won").length,
    without_progress: real.filter((l) => stage(l) === "lead_persisted").length,
  };
  return { ok: true, generated_at: new Date(now).toISOString(), time_zone: "America/Sao_Paulo",
    week, previous, sales, findings: findings(week, sales) };
}

const esc = (value) => String(value).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const br = (iso) => iso.split("-").reverse().slice(0, 2).join("/");
const share = (part, whole) => (whole >= SMALL_SAMPLE ? `${Math.round((part / whole) * 100)}%` : "");

function table(head, rows) {
  if (!rows.length) return "<p>Nenhum registro na semana.</p>";
  const cell = (tag, v, i) => `<${tag} style="padding:6px 10px;border-bottom:1px solid #d7dee4;text-align:${i ? "right" : "left"}">${esc(v)}</${tag}>`;
  return `<table style="border-collapse:collapse;font-size:14px"><tr>${head.map((h, i) => cell("th", h, i)).join("")}</tr>${rows
    .map((r) => `<tr>${r.map((v, i) => cell("td", v, i)).join("")}</tr>`).join("")}</table>`;
}

function renderVisitReport(report) {
  const { week: w, previous: p, sales } = report;
  const steps = [
    ["Visitas com sinal de gente", "visits"], ["Interagiram com a página", "acted"], ["Viram mais de uma página", "several_pages"],
    ["Clicaram em WhatsApp ou e-mail", "direct_contact"], ["Começaram o formulário", "form_started"],
    ["Tentaram enviar o formulário", "form_tried"], ["Pedidos recebidos", "requests"],
  ];
  const blocks = (label, html) => `<h2 style="font-size:17px;margin:26px 0 8px">${label}</h2>${html}`;
  const html = `<div style="font-family:Arial,sans-serif;color:#07162b;max-width:680px;line-height:1.45">
<h1 style="font-size:21px">Visitas e contatos do site, ${br(w.from)} a ${br(w.to)}</h1>
<p><strong>${w.visits} visitas</strong> (semana anterior: ${p.visits}), <strong>${w.contact} tentaram contato</strong> e <strong>${w.requests} pedido(s)</strong> recebido(s).</p>
${report.findings.length ? blocks("O que pede atenção", `<ul>${report.findings.map((f) => `<li>${esc(f)}</li>`).join("")}</ul>`) : ""}
${blocks("Da visita ao pedido", table(["Etapa", "Semana", "Anterior", "% das visitas"], steps.map(([label, k]) => [label, w[k], p[k], share(w[k], w.visits)])))}
${blocks("De onde vieram", table(["Origem", "Visitas", "Anterior", "Tentaram contato", "Pedidos"], w.channels.map((c) => [CHANNEL_LABEL[c.key] || c.key, c.visits, (p.channels.find((x) => x.key === c.key) || { visits: 0 }).visits, c.contact, c.requests])))}
${blocks("Vídeos e links marcados", table(["Link", "Visitas", "Tentaram contato"], w.marked_links.map((c) => [c.key, c.visits, c.contact])))}
${blocks("Páginas de entrada", table(["Página", "Visitas", "Interagiram", "Tentaram contato"], w.landings.map((c) => [c.key, c.visits, c.acted, c.contact])))}
${blocks("Páginas onde tentaram contato", table(["Página", "Visitas"], w.contact_pages.map((c) => [c.key, c.contact])))}
${blocks("Laudo de avaliação, por origem", table(["Origem", "Abriram o exemplo", "Baixaram o PDF", "Foram à compra", "Começaram a compra", "Criaram pedido", "Pagaram"], w.valuation.map((c) => [CHANNEL_LABEL[c.key] || c.key, c.sample, c.downloads, c.offer, c.started, c.orders, c.paid])))}
${blocks("Simulador de projetos residenciais", table(["Etapa", "Semana", "Anterior"], [["Visitas à página", w.projects.visits, p.projects.visits], ...PROJECT_STEPS.map(([k, label]) => [label, w.projects[k], p.projects[k]]), ...w.projects.areas.map((a) => [`Área calculada: ${AREA_LABEL[a.key] || a.key}`, a.visits, (p.projects.areas.find((x) => x.key === a.key) || { visits: 0 }).visits])]))}
${blocks("Problemas no formulário", table(["Problema", "Semana", "Anterior"], [["Visitas com campo ou verificação pendente", w.form_error, p.form_error], ["Presas na verificação antirrobô", w.form_blocked_antibot, p.form_blocked_antibot], ["Erro ao receber o pedido", w.form_backend_error, p.form_backend_error]]))}
${blocks("Aparelho", table(["Aparelho", "Visitas", "Tentaram contato"], w.devices.map((c) => [{ mobile: "Celular", desktop: "Computador", tablet: "Tablet", unknown: "Não registrado" }[c.key], c.visits, c.contact])))}
${blocks("Do pedido ao contrato, desde o início", table(["Situação", "Total"], [["Pedidos reais recebidos", sales.requests_total], ["Com proposta", sales.proposals], ["Contratos fechados", sales.contracts], ["Sem andamento registrado", sales.without_progress]]))}
<h2 style="font-size:17px;margin:26px 0 8px">Quanto confiar</h2>
<p>Fora do total: ${w.excluded.unconfirmed} acesso(s) sem sinal de gente, ${w.excluded.automated} automático(s) e ${w.excluded.team} da equipe. Uma mesma pessoa que volta conta como nova visita. Clique no WhatsApp não prova que a conversa começou. Percentuais só aparecem com ${SMALL_SAMPLE} visitas ou mais.</p>
<p>Gravações e mapas de calor: <a href="https://clarity.microsoft.com/projects/view/101htbw88t5/dashboard">painel do Clarity</a>, só com quem aceitou a medição.</p>
</div>`;
  return { subject: `Site CONFENGE: ${w.visits} visitas e ${w.requests} pedido(s), ${br(w.from)} a ${br(w.to)}`, html };
}

module.exports = { buildVisitReport, renderVisitReport, buildVisits, channelOf, REPORT_DAYS };
