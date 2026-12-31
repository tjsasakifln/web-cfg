/**
 * Authenticated ops notification + transactional email.
 * Never uses public unauthenticated ntfy topics or FormSubmit as primary.
 * All credentials from environment only.
 */
const crypto = require("crypto");
const {
  qaEmailIdempotencyKey,
  sanitizeProviderId,
} = require("./qa-email.cjs");
const { safeLog } = require("./lead-core.cjs");
const { isCommercialReal, effectiveRecordKind } = require("./record-kind.cjs");
const {
  hasExplicitConsent,
  specializedQaTechnicalContextSha256,
  specializedQaWireTechnicalContextSha256,
} = require("./inbound-handoff.cjs");
const { teamQuoteLines, composeCustomerQuote } = require("./project-quote.cjs");

const NATIVE_OPS_EMAIL = "native_ops_email_v1";
const READY_PROJECT_OPS_TEMPLATE = "ready_project_ops_email_v1";

function nativeOpsEmailConfigured(env = process.env) {
  return (
    env.LEAD_NATIVE_OPS_EMAIL === "1" &&
    !String(env.CONFENGE_INBOUND_WEBHOOK_URL || "").trim() &&
    !String(env.CONFENGE_INBOUND_WEBHOOK_SECRET || "").trim() &&
    /^[a-z0-9._+-]+@confenge\.com\.br$/i.test(String(env.LEAD_NOTIFY_EMAIL || "").trim()) &&
    String(env.RESEND_API_KEY || "").trim().length >= 8
  );
}

function nativeOpsEmailEnabled(record, env = process.env) {
  return Boolean(
    record?.source === "CONFENGE_WEB" &&
    nativeOpsEmailConfigured(env) &&
    /^[a-z0-9][a-z0-9._:-]{7,159}$/i.test(String(record.lead_id || "")) &&
    isCommercialReal(record) &&
    hasExplicitConsent(record)
  );
}

function skipNonReal(record, channel) {
  if (isCommercialReal(record)) return null;
  return {
    channel,
    status: "skipped",
    reason: "non_real",
    kind: effectiveRecordKind(record),
  };
}

const MAX_ATTEMPTS = 3;
// Total wall-clock budget for one delivery channel (all retries included).
// The browser aborts the POST at 15 s (js/modules/form.js); the Warmbly
// handoff (CONFENGE_INBOUND_TIMEOUT_MS, 8 s) runs concurrently with the
// notifications since 2026-09-18 (lead.cjs), so the post-persist step costs
// max(8 s, this budget), not the sum. A provider that hangs must still never
// consume more than this. A channel that runs out of budget reports status
// "error"; the record is already durable and the visitor still receives the
// 201 — the drain retry (reconcileEmailDeliveries) picks the e-mail up later.
const DEFAULT_DELIVERY_TIMEOUT_MS = 5000;

function deliveryTimeoutMs(env = process.env) {
  const raw = Number(env.LEAD_DELIVERY_TIMEOUT_MS);
  if (!Number.isFinite(raw) || raw <= 0) return DEFAULT_DELIVERY_TIMEOUT_MS;
  return Math.min(30000, Math.max(100, Math.floor(raw)));
}

// Deadlines are measured on the monotonic clock: a wall-clock step (NTP
// correction, VM resume — observed as +46 s jumps on WSL2 while testing) must
// not expire a budget early or extend it. Callers build a deadline with
// `monotonicNow() + deliveryTimeoutMs()`.
function monotonicNow() {
  return typeof performance !== "undefined" && typeof performance.now === "function"
    ? performance.now()
    : Date.now();
}

function isAbortError(err) {
  return Boolean(err && (err.name === "AbortError" || err.code === "delivery_timeout"));
}

/**
 * fetch bound to a deadline shared by every attempt of one channel. `deadline`
 * is an absolute monotonicNow() value in ms; when it has already passed the call fails
 * immediately with a delivery_timeout error instead of opening a connection.
 *
 * The deadline covers the BODY as well as the headers: with `parse: "json"`
 * the body is consumed here, while the AbortController is still armed, and the
 * result carries `data` (parsed JSON or `{}`). A provider that answers 200 and
 * then stalls the body (half-open connection, slow trailer) would otherwise
 * hang the POST for as long as the socket lived — the browser side already
 * obeys this rule (tests/intake/test_mv03_adaptive_intake.mjs: the timer is
 * stood down only after `response.text()` resolved). The read is raced
 * against the same deadline so the bound holds even for a fetch whose body
 * stream ignores the signal.
 */
async function fetchWithDeadline(url, init, deadline, { parse = null } = {}) {
  const remaining = deadline - monotonicNow();
  if (remaining <= 0) {
    const err = new Error("delivery_timeout");
    err.code = "delivery_timeout";
    throw err;
  }
  const controller = typeof AbortController !== "undefined" ? new AbortController() : null;
  let expire = null;
  const expired = new Promise((_resolve, reject) => {
    expire = () => {
      if (controller) controller.abort();
      const err = new Error("delivery_timeout");
      err.code = "delivery_timeout";
      reject(err);
    };
  });
  expired.catch(() => {});
  const timer = setTimeout(expire, remaining);
  try {
    const res = await Promise.race([
      fetch(url, { ...init, signal: controller ? controller.signal : undefined }),
      expired,
    ]);
    if (parse === "json") {
      const data = await Promise.race([res.json().catch(() => ({})), expired]);
      return { ok: res.ok, status: res.status, data };
    }
    return res;
  } catch (err) {
    if (isAbortError(err)) {
      const timeout = new Error("delivery_timeout");
      timeout.code = "delivery_timeout";
      throw timeout;
    }
    throw err;
  } finally {
    clearTimeout(timer);
  }
}

function isProductionProfile(env = process.env) {
  const nodeEnv = String(env.NODE_ENV || "").toLowerCase();
  const context = String(env.CONTEXT || env.NETLIFY_CONTEXT || "").toLowerCase();
  return nodeEnv === "production" || context === "production";
}

function hasExplicitPort(rawUrl) {
  const authority = String(rawUrl || "").match(/^https:\/\/([^/?#]*)/i)?.[1] || "";
  const hostPort = authority.split("@").pop() || "";
  if (hostPort.startsWith("[")) return /^\[[^\]]+\]:\d+$/.test(hostPort);
  return /:\d+$/.test(hostPort);
}

function validatePiiDestination(rawUrl, allowedHostsRaw, env = process.env) {
  const raw = String(rawUrl || "").trim();
  if (!raw || raw.length > 2048) return { ok: false, reason: "invalid_url" };
  let parsed;
  try {
    parsed = new URL(raw);
  } catch {
    return { ok: false, reason: "invalid_url" };
  }
  if (parsed.protocol !== "https:") return { ok: false, reason: "https_required" };
  if (parsed.username || parsed.password) return { ok: false, reason: "embedded_credentials" };
  if (parsed.port || hasExplicitPort(raw)) return { ok: false, reason: "port_not_allowed" };
  if (parsed.search || parsed.hash) return { ok: false, reason: "query_or_fragment_not_allowed" };
  const allowedHosts = String(allowedHostsRaw || "")
    .split(",")
    .map((host) => host.trim().toLowerCase())
    .filter(Boolean);
  if (isProductionProfile(env) && !allowedHosts.length) {
    return { ok: false, reason: "host_allowlist_required" };
  }
  if (allowedHosts.length && !allowedHosts.includes(parsed.hostname.toLowerCase())) {
    return { ok: false, reason: "host_not_allowed" };
  }
  return { ok: true, url: parsed.toString() };
}

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

async function withBackoff(fn, attempts = MAX_ATTEMPTS) {
  let lastErr;
  let lastHttp;
  for (let i = 0; i < attempts; i++) {
    try {
      return await fn(i);
    } catch (err) {
      lastErr = err;
      // A timed-out request may already have been accepted by the provider
      // (an e-mail can be sent even when the response never arrives), so a
      // retry would risk a duplicate and would also exceed the channel budget.
      if (isAbortError(err)) {
        // The deadline expired after a real HTTP answer (e.g. 500 at 4.9 s,
        // then no time left for attempt 2): keep that status for the operator
        // instead of reporting a bare timeout.
        if (Number.isFinite(lastHttp) && !Number.isFinite(err.status)) err.last_http = lastHttp;
        break;
      }
      // A provider answer that cannot change on retry (Resend 409
      // invalid_idempotent_request: same key, different payload) is final.
      if (err && err.retryable === false) break;
      if (Number.isFinite(err && err.status)) lastHttp = err.status;
      if (i < attempts - 1) await sleep(100 * 2 ** i);
    }
  }
  throw lastErr;
}

function failureReason(err) {
  if (err && err.reason) return String(err.reason).slice(0, 40);
  if (!isAbortError(err)) return "upstream_error";
  return Number.isFinite(err && err.last_http) ? "timeout_after_http" : "timeout";
}

function failureHttp(err) {
  if (Number.isFinite(err && err.status)) return err.status;
  if (Number.isFinite(err && err.last_http)) return err.last_http;
  return undefined;
}

/**
 * Verify Cloudflare Turnstile token when secret configured.
 * If secret not set: skip (dev) unless LEAD_REQUIRE_TURNSTILE=1.
 */
async function verifyTurnstile(token, ip) {
  const secret = process.env.TURNSTILE_SECRET_KEY;
  if (!secret) {
    if (process.env.LEAD_REQUIRE_TURNSTILE === "1") {
      return { ok: false, error: "turnstile_not_configured" };
    }
    return { ok: true, skipped: true };
  }
  if (!token) {
    return { ok: false, error: "turnstile_missing" };
  }
  const body = new URLSearchParams();
  body.set("secret", secret);
  body.set("response", token);
  if (ip && ip !== "unknown") body.set("remoteip", ip);

  // Bounded like every other external call of the POST: a hanging siteverify
  // used to hold the request open until the browser's 15 s abort, before any
  // record existed. On timeout the answer is 403 anti_abuse; the front resets
  // the widget and the visitor retries with a fresh token (nothing was
  // written, so there is nothing to replay).
  let res;
  try {
    res = await fetchWithDeadline(
      "https://challenges.cloudflare.com/turnstile/v0/siteverify",
      {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: body.toString(),
      },
      monotonicNow() + deliveryTimeoutMs(),
      { parse: "json" },
    );
  } catch (err) {
    safeLog("warn", "turnstile_siteverify_failed", {
      code: err && err.message ? String(err.message).slice(0, 80) : "error",
    });
    return { ok: false, error: isAbortError(err) ? "turnstile_timeout" : "turnstile_unreachable" };
  }
  if (res.data && res.data.success) return { ok: true };
  return { ok: false, error: "turnstile_failed" };
}

/**
 * Authenticated webhook (Slack/Discord/custom). HMAC optional.
 * Body contains operational fields including contact for ops — over TLS to private endpoint.
 * Never log the body.
 */
async function deliverOpsWebhook(record) {
  const skip = skipNonReal(record, "ops_webhook");
  if (skip) return skip;
  const url = process.env.OPS_WEBHOOK_URL;
  if (!url) {
    return { channel: "ops_webhook", status: "skipped", reason: "not_configured" };
  }
  const destination = validatePiiDestination(
    url,
    process.env.OPS_WEBHOOK_ALLOWED_HOSTS,
  );
  if (!destination.ok) {
    safeLog("error", "ops_webhook_misconfigured", { reason: destination.reason });
    return { channel: "ops_webhook", status: "error", reason: "misconfigured" };
  }
  const payload = {
    type: "confenge.lead",
    lead_id: record.lead_id,
    received_at: record.received_at,
    journey: record.jornada,
    stage: record.estagio,
    urgency: record.urgencia,
    name: record.nome,
    phone: record.telefone,
    email: record.email,
    company: record.empresa,
    origin: record.origem,
    landing_page: record.landing_page,
    utm_source: record.utm_source,
    utm_medium: record.utm_medium,
    utm_campaign: record.utm_campaign,
    content_cluster: record.content_cluster,
    whatsapp_deeplink: record.telefone
      ? `https://wa.me/${record.telefone.startsWith("55") ? record.telefone : `55${record.telefone}`}?text=${encodeURIComponent(`Olá, ref. protocolo ${record.lead_id}`)}`
      : null,
  };
  const body = JSON.stringify(payload);
  const headers = {
    "Content-Type": "application/json",
    "User-Agent": "confenge-lead/1.0",
    "X-Confenge-Lead-Id": record.lead_id,
  };
  const secret = process.env.OPS_WEBHOOK_SECRET;
  if (secret) {
    const sig = crypto.createHmac("sha256", secret).update(body).digest("hex");
    headers["X-Confenge-Signature"] = `sha256=${sig}`;
  }
  // Optional Authorization bearer
  if (process.env.OPS_WEBHOOK_BEARER) {
    headers.Authorization = `Bearer ${process.env.OPS_WEBHOOK_BEARER}`;
  }

  const deadline = monotonicNow() + deliveryTimeoutMs();
  return withBackoff(async () => {
    const res = await fetchWithDeadline(destination.url, { method: "POST", headers, body }, deadline);
    if (!res.ok) {
      const err = new Error(`webhook_http_${res.status}`);
      err.status = res.status;
      throw err;
    }
    return { channel: "ops_webhook", status: "ok", http: res.status };
  }).catch((err) => {
    safeLog("error", "ops_webhook_failed", {
      lead_id: record.lead_id,
      code: err && err.message ? String(err.message).slice(0, 80) : "error",
    });
    return {
      channel: "ops_webhook",
      status: "error",
      reason: failureReason(err),
    };
  });
}

/**
 * Authenticated ntfy (optional): only when NTFY_URL is full URL with access token header.
 * No default public topic. NTFY_TOKEN required if NTFY_URL set.
 */
async function deliverNtfyAuth(record) {
  const skip = skipNonReal(record, "ntfy");
  if (skip) return skip;
  const url = process.env.NTFY_URL; // full URL e.g. https://ntfy.sh/private-topic — must be env, never hardcoded
  const token = process.env.NTFY_TOKEN;
  if (!url) return { channel: "ntfy", status: "skipped", reason: "not_configured" };
  if (!token) {
    safeLog("error", "ntfy_misconfigured", { reason: "token_missing" });
    return { channel: "ntfy", status: "error", reason: "misconfigured" };
  }
  const destination = validatePiiDestination(url, process.env.NTFY_ALLOWED_HOSTS);
  if (!destination.ok) {
    safeLog("error", "ntfy_misconfigured", { reason: destination.reason });
    return { channel: "ntfy", status: "error", reason: "misconfigured" };
  }
  // Never put full PII in title; body for private authenticated topic only
  const message = [
    `lead_id=${record.lead_id}`,
    `when=${record.received_at}`,
    `journey=${record.jornada}`,
    `stage=${record.estagio}`,
    `name=${record.nome}`,
    record.telefone ? `phone=${record.telefone}` : null,
    record.email ? `email=${record.email}` : null,
    record.origem ? `origin=${record.origem}` : null,
  ]
    .filter(Boolean)
    .join("\n");

  const deadline = monotonicNow() + deliveryTimeoutMs();
  return withBackoff(async () => {
    const res = await fetchWithDeadline(destination.url, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
        Title: `CONFENGE lead · ${record.jornada}`.slice(0, 120),
        Priority: record.jornada === "contrato" ? "high" : "default",
        Tags: "briefcase",
        "Content-Type": "text/plain; charset=utf-8",
      },
      body: message,
    }, deadline);
    if (!res.ok) {
      const err = new Error(`ntfy_http_${res.status}`);
      err.status = res.status;
      throw err;
    }
    return { channel: "ntfy", status: "ok", http: res.status };
  }).catch((err) => {
    safeLog("error", "ntfy_failed", {
      lead_id: record.lead_id,
      code: err && err.message ? String(err.message).slice(0, 80) : "error",
    });
    return { channel: "ntfy", status: "error", reason: failureReason(err) };
  });
}

/**
 * Resend `Idempotency-Key` for the lead notification (docs reconfirmed
 * 2026-09-18: header ≤ 256 chars, kept 24 h; same key + same payload → the
 * original id without a second send; same key + different payload → 409
 * invalid_idempotent_request; two in-flight requests with the same key → 409
 * concurrent_idempotent_requests). One key per lead_id, shared by the capture
 * path and the drain retry, so a send that timed out after the provider had
 * already accepted it can be retried without a duplicate e-mail.
 */
function emailIdempotencyKey(record) {
  const id = String((record && record.lead_id) || "").trim();
  if (!id) return null;
  return `lead-email/${id}`.slice(0, 256);
}

// Resend error `name` values on HTTP 409 for idempotent requests.
const RESEND_IDEMPOTENCY_ERRORS = Object.freeze({
  invalid_idempotent_request: { reason: "payload_mismatch", retryable: false },
  concurrent_idempotent_requests: { reason: "concurrent_idempotent", retryable: true },
});

const EMAIL_ADDRESS = /^[^\s@<>,;"]{1,64}@[a-z0-9.-]{1,190}\.[a-z]{2,24}$/i;
const MAX_NOTIFY_RECIPIENTS = 3;

/**
 * Where the operator alert goes. LEAD_NOTIFY_EMAIL stays the primary company
 * inbox; LEAD_NOTIFY_CC (comma-separated, from the host env only) adds the
 * founder's personal inbox so a request is seen even when the company mailbox
 * is not open. Invalid or duplicate entries are dropped, never sent.
 */
function leadNotifyRecipients(env = process.env, { nativeOps = false } = {}) {
  const primary = nativeOps
    ? String(env.LEAD_NOTIFY_EMAIL).trim()
    : String(env.LEAD_NOTIFY_EMAIL || env.OPS_EMAIL || "tiago.sasaki@confenge.com.br").trim();
  if (nativeOps) return [primary];
  const recipients = [primary];
  for (const raw of String(env.LEAD_NOTIFY_CC || "").split(",")) {
    const address = raw.trim();
    if (!address || !EMAIL_ADDRESS.test(address)) continue;
    if (recipients.some((known) => known.toLowerCase() === address.toLowerCase())) continue;
    recipients.push(address);
    if (recipients.length >= MAX_NOTIFY_RECIPIENTS) break;
  }
  return recipients;
}

const READY_PROJECT_LABELS = Object.freeze({
  kind: { license: "projeto pronto", adaptation: "adaptação de projeto pronto", complementary: "projetos complementares", custom: "projeto sob medida" },
  lot_status: { owned: "já tem o terreno", buying: "está comprando", searching: "procurando terreno", unknown: "não informado" },
  bedrooms: { "2": "2", "3": "3", other: "outro número", unknown: "não informado" },
  build_when: { "0_6m": "até 6 meses", "6_12m": "de 6 a 12 meses", over_12m: "mais de 12 meses", unknown: "não informado" },
});

function readyProjectLabel(field, value) {
  return (READY_PROJECT_LABELS[field] && READY_PROJECT_LABELS[field][value]) || value;
}

function readyProjectInterestLines(interest) {
  if (!interest || typeof interest !== "object") return [];
  const lot = interest.lot_width_m && interest.lot_depth_m
    ? `${interest.lot_width_m} m × ${interest.lot_depth_m} m`
    : interest.lot_width_m
    ? `frente de ${interest.lot_width_m} m`
    : null;
  const place = [interest.city, interest.uf].filter(Boolean).join("/");
  return [
    interest.kind ? `Interesse: ${readyProjectLabel("kind", interest.kind)}` : null,
    interest.product_id ? `Projeto consultado: ${interest.product_id}` : null,
    place ? `Município do terreno: ${place}` : null,
    lot ? `Terreno: ${lot}` : null,
    interest.lot_status ? `Situação do terreno: ${readyProjectLabel("lot_status", interest.lot_status)}` : null,
    interest.bedrooms ? `Dormitórios: ${readyProjectLabel("bedrooms", interest.bedrooms)}` : null,
    interest.build_when ? `Quer construir em: ${readyProjectLabel("build_when", interest.build_when)}` : null,
  ].filter(Boolean);
}

/**
 * Pure builder of the operator alert (recipients, reply-to, subject, text).
 * Shared by the capture path, the drain retry and the ops test CLI, so the
 * test message is byte-for-byte the template a real request receives.
 */
function buildLeadAlertEmail(record, { env = process.env, nativeOps = false } = {}) {
  const to = leadNotifyRecipients(env, { nativeOps });
  const projectAlert = record.ops_alert_template === READY_PROJECT_OPS_TEMPLATE;
  const subject = (projectAlert
    ? `Novo pedido de projeto residencial · CONFENGE · ${record.lead_id}`
    : nativeOps
    ? `Novo pedido no formulário CONFENGE · ${record.lead_id}`
    : `Lead CONFENGE [${record.jornada}] ${record.estagio} · ${record.lead_id}`).slice(0, 120);
  if (nativeOps) {
    return {
      to,
      reply_to: undefined,
      subject,
      text: `Um pedido foi registrado pelo site CONFENGE.\nProtocolo: ${record.lead_id}\nAbra a fila autenticada para consultar: https://confenge.com.br/ops/`,
    };
  }
  const reply_to = record.email || undefined;
  if (projectAlert) {
    const text = [
      "Novo pedido de projeto residencial pelo site. Responda a este e-mail para falar com o cliente.",
      "",
      `Protocolo: ${record.lead_id}`,
      `Recebido: ${record.received_at}`,
      `Nome: ${record.nome}`,
      record.telefone ? `WhatsApp: ${record.telefone}` : null,
      record.email ? `E-mail: ${record.email}` : null,
      ...teamQuoteLines(record),
      ...readyProjectInterestLines(record.project_interest),
      record.landing_page ? `Página: ${record.landing_page}` : null,
      record.utm_source ? `utm_source: ${record.utm_source}` : null,
      record.utm_campaign ? `utm_campaign: ${record.utm_campaign}` : null,
      record.mensagem ? `Mensagem: ${record.mensagem}` : null,
      "",
      "Painel: https://confenge.com.br/ops/#projetos-prontos",
    ]
      .filter((l) => l !== null)
      .join("\n");
    return { to, reply_to, subject, text };
  }
  const text = [
    `Protocolo: ${record.lead_id}`,
    `Recebido: ${record.received_at}`,
    `Jornada: ${record.jornada}`,
    `Estágio: ${record.estagio}`,
    `Nome: ${record.nome}`,
    record.telefone ? `WhatsApp: ${record.telefone}` : null,
    record.email ? `E-mail: ${record.email}` : null,
    record.empresa ? `Empresa: ${record.empresa}` : null,
    record.urgencia ? `Urgência: ${record.urgencia}` : null,
    record.faixa_contrato ? `Faixa de contrato: ${record.faixa_contrato}` : null,
    record.risco_em_jogo ? `Risco em jogo: ${record.risco_em_jogo}` : null,
    record.frequencia ? `Frequência: ${record.frequencia}` : null,
    record.maturidade_documental ? `Documentos: ${record.maturidade_documental}` : null,
    record.capacidade_interna ? `Capacidade: ${record.capacidade_interna}` : null,
    record.landing_page ? `Landing: ${record.landing_page}` : null,
    record.utm_source ? `utm_source: ${record.utm_source}` : null,
    record.utm_medium ? `utm_medium: ${record.utm_medium}` : null,
    record.utm_campaign ? `utm_campaign: ${record.utm_campaign}` : null,
    ...teamQuoteLines(record),
    record.mensagem ? `Mensagem: ${record.mensagem}` : null,
    "",
    "— Enviado pelo pipeline de leads confenge.com.br (Resend).",
  ]
    .filter((l) => l !== null)
    .join("\n");
  return { to, reply_to, subject, text };
}

const CUSTOMER_QUOTE_WINDOW_MS = 24 * 60 * 60 * 1000;
const CUSTOMER_QUOTE_MAX_PER_ADDRESS = 3;
const mailbox = (value) => {
  const [local, domain] = String(value || "").trim().toLowerCase().split("@");
  return `${String(local).split("+")[0]}@${domain}`;
};

/** One price e-mail per request, and few per address whatever the network. */
async function customerQuoteAllowed(store, record, { env = process.env, now = Date.now() } = {}) {
  if (!record || !record.project_quote || !isCommercialReal(record) || !hasExplicitConsent(record)) return false;
  if (!EMAIL_ADDRESS.test(String(record.email || "")) || !env.RESEND_API_KEY) return false;
  try {
    const recent = (await store.list()).filter((lead) => lead && lead.customer_quote_email === true &&
      mailbox(lead.email) === mailbox(record.email) && now - Date.parse(lead.received_at) < CUSTOMER_QUOTE_WINDOW_MS);
    return recent.length < CUSTOMER_QUOTE_MAX_PER_ADDRESS;
  } catch {
    return false;
  }
}

/** Price to the customer. Never throws; the request is already durable. */
async function deliverCustomerQuote(record, { env = process.env } = {}) {
  if (!record || record.customer_quote_email !== true || !record.project_quote || !isCommercialReal(record)) {
    return { status: "skipped", reason: "not_eligible" };
  }
  if (!env.RESEND_API_KEY) return { status: "skipped", reason: "not_configured" };
  const address = String(env.LEAD_FROM_EMAIL || "leads@confenge.com.br").match(/[^\s<>]+@[^\s<>]+/)[0];
  const idempotencyKey = `customer-quote/${record.lead_id}`.slice(0, 256);
  try {
    const body = JSON.stringify({ from: `CONFENGE <${address}>`, ...composeCustomerQuote(record) });
    const deadline = monotonicNow() + deliveryTimeoutMs();
    return await withBackoff(async () => {
      const res = await fetchWithDeadline("https://api.resend.com/emails", {
        method: "POST",
        headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, "Content-Type": "application/json", "Idempotency-Key": idempotencyKey },
        body,
      }, deadline, { parse: "json" });
      if (!res.ok) {
        const err = new Error(`resend_http_${res.status}`);
        err.status = res.status;
        const classified = res.status === 409 ? RESEND_IDEMPOTENCY_ERRORS[res.data && res.data.name] : undefined;
        if (classified) Object.assign(err, classified);
        throw err;
      }
      const providerId = sanitizeProviderId(res.data && res.data.id);
      return { status: "ok", http: res.status, ...(providerId ? { provider_id: providerId } : {}) };
    });
  } catch (err) {
    safeLog("error", "customer_quote_failed", { lead_id: record.lead_id, reason: failureReason(err) });
    return { status: "error", reason: failureReason(err), ...(failureHttp(err) ? { http: failureHttp(err) } : {}) };
  }
}

/** Same bounded retry of the team's e-mail, with the provider's idempotency key. */
async function reconcileCustomerQuotes(store, leads, { now, limit, env }) {
  const out = { attempted: 0, delivered: 0 };
  for (const lead of leads) {
    if (out.attempted >= limit || !env.RESEND_API_KEY) break;
    const due = (record) => {
      const state = record && record.delivery && record.delivery.customer_quote;
      const age = now.getTime() - Date.parse(record && record.received_at);
      // Two minutes leave the request that captured it time to finish.
      return Boolean(record && record.customer_quote_email === true && state && ["pending", "error"].includes(state.status) &&
        state.reason !== "payload_mismatch" && (state.attempts || 0) < MAX_ATTEMPTS && age > 120000 && age < CUSTOMER_QUOTE_WINDOW_MS);
    };
    if (!due(lead)) continue;
    const fresh = await store.get(lead.lead_id).catch(() => null);
    if (!due(fresh)) continue;
    out.attempted += 1;
    const result = await deliverCustomerQuote(fresh, { env });
    if (result.status === "ok") out.delivered += 1;
    const latest = (await store.get(lead.lead_id).catch(() => null)) || fresh;
    await store.update(lead.lead_id, { delivery: { ...(latest.delivery || {}),
      customer_quote: { ...result, attempts: (fresh.delivery.customer_quote.attempts || 0) + 1 } } }).catch(() => {});
  }
  return out;
}

/**
 * Resend transactional email (CONFENGE domain).
 *
 * The payload is a pure function of the stored record and the env destination
 * (from/to): nothing time-varying (no `new Date()`), otherwise the
 * Idempotency-Key would be rejected on retry. A changed LEAD_NOTIFY_EMAIL /
 * LEAD_FROM_EMAIL inside the 24 h window therefore surfaces as
 * reason=payload_mismatch, not as a silent second e-mail.
 */
async function deliverResendEmail(record, { env = process.env } = {}) {
  const skip = skipNonReal(record, "email");
  if (skip) return skip;
  const nativeOps = record.ops_alert_mode === NATIVE_OPS_EMAIL;
  if (nativeOps && !nativeOpsEmailEnabled(record, env)) {
    return { channel: "email", status: "skipped", reason: "native_ops_disabled" };
  }
  const apiKey = nativeOps ? String(env.RESEND_API_KEY || "").trim() : env.RESEND_API_KEY;
  const from =
    env.LEAD_FROM_EMAIL || "CONFENGE Leads <leads@confenge.com.br>";
  if (!apiKey) {
    return { channel: "email", status: "skipped", reason: "not_configured" };
  }
  const { to, reply_to, subject, text } = buildLeadAlertEmail(record, { env, nativeOps });

  const idempotencyKey = emailIdempotencyKey(record);
  const deadline = monotonicNow() + deliveryTimeoutMs();
  return withBackoff(async () => {
    // Headers AND body inside the channel deadline (parse: "json"): a Resend
    // that answers 200 and stalls the body must not outlive the budget.
    const res = await fetchWithDeadline("https://api.resend.com/emails", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${apiKey}`,
        "Content-Type": "application/json",
        ...(idempotencyKey ? { "Idempotency-Key": idempotencyKey } : {}),
      },
      body: JSON.stringify({
        from,
        to,
        reply_to,
        subject,
        text,
      }),
    }, deadline, { parse: "json" });
    if (!res.ok) {
      const err = new Error(`resend_http_${res.status}`);
      err.status = res.status;
      // Provider error code (never PII): lets the caller tell "same key,
      // different payload" (final) from "same key, still in flight" (retry
      // later, the other request will carry the message).
      const name = res.data && typeof res.data.name === "string" ? res.data.name.slice(0, 60) : "";
      const classified = res.status === 409 ? RESEND_IDEMPOTENCY_ERRORS[name] : undefined;
      if (classified) {
        err.reason = classified.reason;
        err.retryable = classified.retryable;
      }
      throw err;
    }
    const data = res.data || {};
    return {
      channel: "email",
      status: "ok",
      http: res.status,
      provider_id: data.id ? String(data.id).slice(0, 64) : undefined,
      idempotency_key: idempotencyKey || undefined,
    };
  }).catch((err) => {
    safeLog("error", "email_failed", {
      lead_id: record.lead_id,
      code: err && err.message ? String(err.message).slice(0, 80) : "error",
      reason: err && err.reason ? String(err.reason).slice(0, 40) : undefined,
    });
    return {
      channel: "email",
      status: "error",
      reason: failureReason(err),
      http: failureHttp(err),
      idempotency_key: idempotencyKey || undefined,
    };
  });
}

/**
 * One-shot QA inbox verification. This channel is deliberately separate from
 * `delivery.email`: it accepts only an authenticated synthetic record after a
 * delivered Warmbly handoff receipt, never includes submitted contact fields,
 * and is not consumed by the commercial e-mail drain.
 */
async function deliverQaEmail(record, { authorized = false, expectedSha = "", handoffDelivered = false } = {}) {
  const channel = "qa_email";
  const idempotencyKey = qaEmailIdempotencyKey(record);
  const wireContextSha256 = String(record?.handoff?.technical_context_sha256 || "");
  const persistedContextSha256 = specializedQaTechnicalContextSha256(record);
  const expectedWireContextSha256 = specializedQaWireTechnicalContextSha256(record);
  if (
    authorized !== true ||
    !record ||
    record.record_kind !== "synthetic" ||
    record.synthetic_probe_authenticated !== true ||
    record.next_action !== "exclude_from_commercial" ||
    !/^[0-9a-f]{64}$/.test(wireContextSha256) ||
    wireContextSha256 !== expectedWireContextSha256 ||
    !/^[0-9a-f]{64}$/.test(String(persistedContextSha256 || ""))
  ) {
    return { channel, status: "blocked", reason: "qa_guard_failed" };
  }
  if (handoffDelivered !== true) {
    return { channel, status: "blocked", reason: "handoff_not_delivered" };
  }
  if (!idempotencyKey || !/^[0-9a-f]{40}$/.test(String(expectedSha || ""))) {
    return { channel, status: "blocked", reason: "qa_identity_invalid" };
  }

  const apiKey = process.env.RESEND_API_KEY;
  const to = String(process.env.LEAD_NOTIFY_EMAIL || "").trim();
  const from = process.env.LEAD_FROM_EMAIL || "CONFENGE Leads <leads@confenge.com.br>";
  if (!apiKey || !to) {
    return { channel, status: "blocked", reason: "not_configured", idempotency_key: idempotencyKey };
  }

  const subject = `[TESTE CONTROLADO] CONFENGE ${record.lead_id}`.slice(0, 160);
  const text = [
    "Teste controlado do pipeline de notificação da CONFENGE.",
    `Protocolo sintético: ${record.lead_id}`,
    `Release: ${expectedSha}`,
    `Contexto técnico persistido SHA-256: ${persistedContextSha256}`,
    `Contexto técnico entregue SHA-256: ${wireContextSha256}`,
    "Sem dados de contato ou mensagem do formulário.",
  ].join("\n");
  const deadline = monotonicNow() + deliveryTimeoutMs();
  return withBackoff(async () => {
    const res = await fetchWithDeadline("https://api.resend.com/emails", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${apiKey}`,
        "Content-Type": "application/json",
        "Idempotency-Key": idempotencyKey,
      },
      body: JSON.stringify({ from, to: [to], subject, text }),
    }, deadline, { parse: "json" });
    if (!res.ok) {
      const err = new Error(`resend_http_${res.status}`);
      err.status = res.status;
      const name = res.data && typeof res.data.name === "string" ? res.data.name.slice(0, 60) : "";
      const classified = res.status === 409 ? RESEND_IDEMPOTENCY_ERRORS[name] : undefined;
      if (classified) {
        err.reason = classified.reason;
        // A concurrent request with the same QA key means another invocation
        // owns the provider call. Retrying inside this request only creates
        // more 409s; the durable in-flight receipt is recovered by replay.
        err.retryable = classified.reason === "concurrent_idempotent"
          ? false
          : classified.retryable;
      }
      throw err;
    }
    const providerId = sanitizeProviderId(res.data && res.data.id);
    return {
      channel,
      status: "ok",
      http: res.status,
      ...(providerId ? { provider_id: providerId } : {}),
      idempotency_key: idempotencyKey,
    };
  }).catch((err) => {
    safeLog("error", "qa_email_failed", {
      lead_id: record.lead_id,
      code: err && err.message ? String(err.message).slice(0, 80) : "error",
      reason: err && err.reason ? String(err.reason).slice(0, 40) : undefined,
    });
    return {
      channel,
      status: "error",
      reason: failureReason(err),
      http: failureHttp(err),
      idempotency_key: idempotencyKey,
    };
  });
}

/**
 * Run all delivery channels. Persist-before-call is caller's responsibility.
 * Failures do not throw — return status map for audit.
 *
 * The channels are independent, so they run concurrently: the worst case for
 * the whole step is one channel budget (LEAD_DELIVERY_TIMEOUT_MS), not the sum.
 *
 * The returned map is for the durable store only. `email.provider_id` and
 * `email.http` are the provider's message id and HTTP status — not PII — and
 * exist so an operator can correlate a lead_id with Resend GET /emails/{id}
 * from the host. The public 201/200 body is built by publicSuccessBody, a
 * positive whitelist that only carries the status strings; nothing here may be
 * spread into that body.
 */
async function deliverAll(record) {
  const [opsResult, ntfyResult, emailResult] = await Promise.all([
    deliverOpsWebhook(record),
    deliverNtfyAuth(record),
    deliverResendEmail(record),
  ]);
  const notifyResults = [opsResult, ntfyResult];
  const notifyOk = notifyResults.some((r) => r.status === "ok");
  const notifySkipped = notifyResults.every((r) => r.status === "skipped");
  const email = { status: emailResult.status };
  if (emailResult.reason) email.reason = String(emailResult.reason).slice(0, 40);
  if (Number.isFinite(emailResult.http)) email.http = emailResult.http;
  if (emailResult.provider_id) email.provider_id = String(emailResult.provider_id).slice(0, 64);
  if (emailResult.idempotency_key) email.idempotency_key = String(emailResult.idempotency_key).slice(0, 256);
  return {
    notify: {
      status: notifyOk ? "ok" : notifySkipped ? "skipped" : "error",
      channels: notifyResults.map((r) => ({
        channel: r.channel,
        status: r.status,
        reason: r.reason || undefined,
        // never return URL/topic/token
      })),
    },
    email,
  };
}

// ---------------------------------------------------------------------------
// Drain-based e-mail retry (consumer: ops `drain_inbound`, called daily by
// .github/workflows/revops-scheduled.yml → scripts/revops/scheduled_daily.mjs).
//
// The capture path never retries a timed-out send (the provider may already
// have accepted it). This pass re-attempts, with the SAME Idempotency-Key,
// the real records whose e-mail is still `error`/`pending` (a process that
// died between persist and delivery leaves `pending`): inside Resend's 24 h
// window a key that already carried a message returns the original id, so
// "timeout that actually sent" converges on that id instead of a duplicate.
//
// Limits (stated, not hidden): 24 h window from received_at; at most
// EMAIL_RETRY_MAX_ATTEMPTS total attempts; no exactly-once — two drains that
// overlap inside the in-flight stamp window are deduplicated by the provider
// (same id, or 409 concurrent_idempotent_requests), not by this store, which
// has no compare-and-set. Out-of-window, exhausted or payload-mismatch rows
// are only counted (`email_reconcile_required`), never re-sent blindly.
// ---------------------------------------------------------------------------
const EMAIL_IDEMPOTENCY_WINDOW_MS = 24 * 60 * 60 * 1000;
const EMAIL_RETRY_MAX_ATTEMPTS = MAX_ATTEMPTS;
// A claim older than this is treated as abandoned (function died mid-send).
const EMAIL_RETRY_IN_FLIGHT_MS = 2 * 60 * 1000;
const EMAIL_RETRYABLE_STATUSES = new Set(["error", "pending"]);

function parseIso(value) {
  const t = Date.parse(value || "");
  return Number.isFinite(t) ? t : NaN;
}

/**
 * Classify one record for the drain pass. Pure; no I/O; no PII in the result.
 * @returns {{ class: "ignore"|"in_flight"|"retry"|"reconcile_required", reason?: string }}
 */
function classifyEmailRetry(record, now = new Date(), env = process.env) {
  if (!record || !record.lead_id) return { class: "ignore", reason: "no_lead_id" };
  if (!isCommercialReal(record)) return { class: "ignore", reason: "non_real" };
  const nativeOps = record.ops_alert_mode === NATIVE_OPS_EMAIL;
  if (nativeOps && !nativeOpsEmailEnabled(record, env)) {
    return { class: "ignore", reason: "native_ops_disabled" };
  }
  if (record.adaptive_intake === true && !nativeOps) return { class: "ignore", reason: "adaptive" };
  const email = (record.delivery && record.delivery.email) || {};
  const status = email.status || "pending";
  if (!EMAIL_RETRYABLE_STATUSES.has(status)) return { class: "ignore", reason: `status_${status}` };
  if (email.reason === "payload_mismatch") return { class: "reconcile_required", reason: "payload_mismatch" };
  const received = parseIso(record.received_at);
  if (!Number.isFinite(received)) return { class: "reconcile_required", reason: "received_at_invalid" };
  if (now.getTime() - received > EMAIL_IDEMPOTENCY_WINDOW_MS) {
    return { class: "reconcile_required", reason: "window_expired" };
  }
  const attempts = Number.isFinite(Number(email.attempts)) ? Number(email.attempts) : 0;
  if (attempts >= EMAIL_RETRY_MAX_ATTEMPTS) return { class: "reconcile_required", reason: "attempts_exhausted" };
  const inFlight = parseIso(email.retry_in_flight_at);
  if (Number.isFinite(inFlight) && now.getTime() - inFlight < EMAIL_RETRY_IN_FLIGHT_MS) {
    return { class: "in_flight", reason: "claimed" };
  }
  return { class: "retry", reason: status, attempts };
}

function emptyEmailRetrySummary() {
  return {
    configured: true,
    scanned: 0,
    candidates: 0,
    attempted: 0,
    delivered: 0,
    retryable: 0,
    in_flight: 0,
    deferred: 0,
    email_reconcile_required: 0,
    reconcile_reasons: {},
  };
}

function countReason(target, reason) {
  const key = String(reason || "unknown").slice(0, 40);
  target[key] = (target[key] || 0) + 1;
}

/**
 * Re-attempt the lead e-mail for eligible records. Never throws; never
 * returns or logs to/email/phone/message. `limit` bounds sends per pass.
 */
async function reconcileEmailDeliveries(store, { now = new Date(), limit = 20, env = process.env } = {}) {
  const summary = emptyEmailRetrySummary();
  if (!store || typeof store.list !== "function" || typeof store.update !== "function") {
    return { ok: false, error: "store_list_unavailable", ...summary };
  }
  const boundedLimit = Math.min(50, Math.max(1, Number(limit || 20)));
  const leads = await store.list();
  summary.scanned = Array.isArray(leads) ? leads.length : 0;
  summary.configured = Boolean(env.RESEND_API_KEY);

  for (const lead of leads || []) {
    const cls = classifyEmailRetry(lead, now, env);
    if (cls.class === "ignore") continue;
    if (cls.class === "reconcile_required") {
      summary.email_reconcile_required += 1;
      countReason(summary.reconcile_reasons, cls.reason);
      continue;
    }
    if (cls.class === "in_flight") {
      summary.in_flight += 1;
      continue;
    }
    summary.candidates += 1;
    // Without a provider key there is nothing truthful to attempt: the row
    // stays as it is and the count tells the operator what is waiting.
    if (!summary.configured) continue;
    if (summary.attempted >= boundedLimit) {
      summary.deferred += 1;
      continue;
    }

    const leadId = String(lead.lead_id);
    // Claim: re-read, stamp a per-pass token and bump attempts, re-read again.
    // A second drain that stamped after us owns the row (token mismatch) and
    // we step back; the provider key covers the interleaving this cannot.
    const fresh = (await store.get(leadId).catch(() => null)) || lead;
    const freshCls = classifyEmailRetry(fresh, now, env);
    if (freshCls.class !== "retry") {
      if (freshCls.class === "in_flight") summary.in_flight += 1;
      continue;
    }
    const token = crypto.randomUUID();
    const claimedAttempts = (freshCls.attempts || 0) + 1;
    const freshDelivery = fresh.delivery || {};
    try {
      await store.update(leadId, {
        delivery: {
          ...freshDelivery,
          email: {
            ...(freshDelivery.email || {}),
            attempts: claimedAttempts,
            retry_in_flight_at: now.toISOString(),
            retry_token: token,
          },
        },
      });
    } catch (err) {
      safeLog("error", "email_retry_claim_failed", {
        lead_id: leadId,
        code: err && err.message ? String(err.message).slice(0, 80) : "error",
      });
      continue;
    }
    const claimed = await store.get(leadId).catch(() => null);
    if (!claimed || !claimed.delivery || !claimed.delivery.email || claimed.delivery.email.retry_token !== token) {
      summary.in_flight += 1;
      continue;
    }

    summary.attempted += 1;
    const result = await deliverResendEmail(claimed, { env });
    safeLog("info", "email_retry_attempt", {
      lead_id: leadId,
      status: result.status,
      reason: result.reason || null,
      http: Number.isFinite(result.http) ? result.http : null,
      attempts: claimedAttempts,
    });

    // Never clobber a success written by a concurrent pass with our failure.
    const latest = (await store.get(leadId).catch(() => null)) || claimed;
    const latestEmail = (latest.delivery && latest.delivery.email) || {};
    if (latestEmail.status === "ok" && result.status !== "ok") {
      summary.in_flight += 1;
      continue;
    }
    const nextEmail = {
      ...latestEmail,
      status: result.status,
      attempts: claimedAttempts,
      retry_in_flight_at: null,
      retry_token: null,
      last_retry_at: now.toISOString(),
    };
    delete nextEmail.reason;
    delete nextEmail.http;
    if (result.reason) nextEmail.reason = String(result.reason).slice(0, 40);
    if (Number.isFinite(result.http)) nextEmail.http = result.http;
    if (result.provider_id) nextEmail.provider_id = String(result.provider_id).slice(0, 64);
    if (result.idempotency_key) nextEmail.idempotency_key = String(result.idempotency_key).slice(0, 256);
    const patch = {
      delivery: { ...(latest.delivery || {}), email: nextEmail },
      audit: [
        ...(Array.isArray(latest.audit) ? latest.audit : []),
        {
          at: now.toISOString(),
          event: "email_retry",
          email: result.status,
          reason: result.reason || undefined,
          attempts: claimedAttempts,
        },
      ],
    };
    // `status` doubles as the commercial-stage fallback (lead-stages.cjs):
    // only promote the capture-level value, never a stage set by ops.
    if (result.status === "ok" && latest.status === "persisted") patch.status = "persisted_notified";
    try {
      await store.update(leadId, patch);
    } catch (err) {
      safeLog("error", "email_retry_status_update_failed", {
        lead_id: leadId,
        code: err && err.message ? String(err.message).slice(0, 80) : "error",
      });
    }
    if (result.status === "ok") {
      summary.delivered += 1;
    } else if (result.reason === "payload_mismatch" || claimedAttempts >= EMAIL_RETRY_MAX_ATTEMPTS) {
      summary.email_reconcile_required += 1;
      countReason(summary.reconcile_reasons, result.reason === "payload_mismatch" ? "payload_mismatch" : "attempts_exhausted");
    } else {
      summary.retryable += 1;
    }
  }
  summary.customer_quotes = await reconcileCustomerQuotes(store, leads || [], { now, limit: boundedLimit, env });
  return { ok: true, ...summary };
}

module.exports = {
  NATIVE_OPS_EMAIL,
  READY_PROJECT_OPS_TEMPLATE,
  buildLeadAlertEmail,
  leadNotifyRecipients,
  nativeOpsEmailConfigured,
  nativeOpsEmailEnabled,
  verifyTurnstile,
  deliverOpsWebhook,
  deliverNtfyAuth,
  deliverResendEmail,
  deliverQaEmail,
  deliverAll,
  deliverCustomerQuote,
  customerQuoteAllowed,
  withBackoff,
  validatePiiDestination,
  deliveryTimeoutMs,
  fetchWithDeadline,
  monotonicNow,
  emailIdempotencyKey,
  classifyEmailRetry,
  reconcileEmailDeliveries,
  EMAIL_IDEMPOTENCY_WINDOW_MS,
  EMAIL_RETRY_MAX_ATTEMPTS,
  EMAIL_RETRY_IN_FLIGHT_MS,
};
