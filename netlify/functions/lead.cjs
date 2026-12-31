/**
 * Production lead intake — CONFENGE.
 *
 * Contract:
 * 1) Validate + sanitize server-side
 * 2) Rate limit (IP + fingerprint)
 * 3) Turnstile when configured
 * 4) Persist durable record BEFORE success response
 * 5) Authenticated notify + transactional email (best-effort, non-blocking of persist)
 * 6) Public response never includes secrets, topics, tokens, or free-text PII fields
 * 7) Semantic HTTP codes — no 200 when not persisted
 */
const crypto = require("crypto");
const {
  parseBody,
  validateAndNormalize,
  generateLeadId,
  idempotencyKeyFor,
  clientIp,
  technicalFingerprint,
  originAllowed,
  corsHeaders,
  publicSuccessBody,
  publicErrorBody,
  isNativeFormRequest,
  nativeFormFallbackResponse,
  safeLog,
  retentionPolicy,
} = require("./lib/lead-core.cjs");
const { createStore, buildLeadRecord } = require("./lib/lead-store.cjs");
const { rateLimit } = require("./lib/lead-rate-limit.cjs");
const {
  verifyTurnstile,
  deliverAll,
  deliverResendEmail,
  deliverCustomerQuote,
  customerQuoteAllowed,
  NATIVE_OPS_EMAIL,
  READY_PROJECT_OPS_TEMPLATE,
  nativeOpsEmailEnabled,
  deliverQaEmail,
  deliveryTimeoutMs,
} = require("./lib/lead-delivery.cjs");
const {
  authorizeQaEmailRequest,
  qaEmailIdempotencyKey,
  sanitizeProviderId,
} = require("./lib/qa-email.cjs");
const {
  STATUS: HANDOFF_STATUS,
  initialHandoff,
  attemptInboundHandoff,
  postWebIntentToWarmbly,
} = require("./lib/inbound-handoff.cjs");
const resultStore = require("./lib/live-intelligence-result-store.cjs");

// Allow tests to inject store
let _storeOverride = null;
// Coalesce same-process retries for the controlled QA channel. Durable state
// and the provider idempotency key remain the cross-process safeguards.
const qaEmailFlights = new Map();
const QA_EMAIL_LEASE_MARGIN_MS = 5_000;

// Explicit idempotency keys minted by our own browser code, and nothing else.
// These are the only keys whose stored receipt may be replayed before the
// Turnstile gate (see the pre-verify block in the handler). Shapes:
//   js/modules/form.js        fe-<uuid v4> | fe-<u32b36>-<u32b36>-<u32b36>-<u32b36>
//                             | fe-<Date.now b36>-<Math.random b36>
//   assets/js/adaptive-intake triage-<uuid v4> | triage-<Date.now b36>-<Math.random b36>
// Anything else (probe stamps, harness argv, bare timestamps, idk:-wrapped
// values) is an explicit key for persistence only and still needs Turnstile.
const CLIENT_REPLAY_KEY =
  /^(?:fe|triage)-(?:[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|[0-9a-z]{1,7}-[0-9a-z]{1,7}-[0-9a-z]{1,7}-[0-9a-z]{1,7}|[0-9a-z]{7,9}-[0-9a-z]{1,12})$/i;

function adaptiveIdempotencyMaterialHash(lead) {
  if (!lead || lead.adaptive_intake !== true) return null;
  const material = {
    intake_contract_version: lead.intake_contract_version || null,
    intake_pin_hash: lead.intake_pin_hash || null,
    admission_policy_hash: lead.admission_policy_hash || null,
    need_code: lead.need_code || null,
    nucleus_id: lead.nucleus_id || null,
    offer_candidate_id: lead.offer_candidate_id || null,
    source_asset_id: lead.source_asset_id || lead.asset_id || null,
    source_origin_asset_id: lead.source_origin_asset_id || null,
    source_origin_route_family: lead.source_origin_route_family || null,
    nome: lead.nome || null,
    telefone: lead.telefone || null,
    email: lead.email || null,
    empresa: lead.empresa || null,
    canal_preferido: lead.canal_preferido || null,
    location_material: lead.location_material === true,
    city: lead.city || null,
    uf: lead.uf || null,
    route_family: lead.route_family || lead.landing_family || null,
    cta_id: lead.cta_id || null,
    utm_source: lead.utm_source || null,
    utm_medium: lead.utm_medium || null,
    utm_campaign: lead.utm_campaign || null,
    utm_content: lead.utm_content || null,
    utm_term: lead.utm_term || null,
    consentimento: lead.consentimento === true,
  };
  return crypto.createHash("sha256").update(JSON.stringify(material)).digest("hex");
}

const STANDARD_IDEMPOTENCY_MATERIAL_FIELDS = Object.freeze([
  "nome", "telefone", "email", "empresa", "estagio", "jornada", "urgencia",
  "mensagem", "consentimento", "deliverable_id", "analysis_cutoff",
  "opportunity_deadline", "contract_event", "contract_stage", "procurement_object",
  "procurement_stage", "procurement_regulation", "funding_source",
  "contract_value_band", "lot_count", "execution_regime", "decision_intent",
  "faixa_contrato", "risco_em_jogo", "frequencia", "maturidade_documental",
  "capacidade_interna", "public_contract_id", "public_entity_id", "public_id_slug",
  "cnpj", "offer_id", "terms_id", "document_intent", "intent_kind", "canal_seguro",
  "radar_params", "project_interest", "project_quote_selection",
]);

function standardIdempotencyMaterialHash(lead) {
  if (!lead || lead.adaptive_intake === true) return null;
  const material = {};
  for (const field of STANDARD_IDEMPOTENCY_MATERIAL_FIELDS) {
    // Preserve pre-launch hashes for every existing, non-residential form.
    if (field === "project_interest" && !lead.project_interest) continue;
    if (field === "project_quote_selection" &&
        (!lead[field] || !Object.values(lead[field]).some((v) => (Array.isArray(v) ? v.length : v)))) continue;
    if (field === "radar_params" && lead.radar_params) {
      const radar = lead.radar_params;
      material[field] = {
        schema: radar.schema || "",
        offer_id: radar.offer_id || "",
        cnpj: radar.cnpj || "",
        recorte: radar.recorte || "",
        uf: radar.uf || "",
        cidade_base: radar.cidade_base || "",
        raio_km: radar.raio_km == null ? null : radar.raio_km,
        segmentos: Array.isArray(radar.segmentos)
          ? [...new Set(radar.segmentos.map(String))].sort()
          : [],
        acervo_tecnico: radar.acervo_tecnico || "",
        email_entrega: radar.email_entrega || "",
      };
      continue;
    }
    material[field] = Object.prototype.hasOwnProperty.call(lead, field) ? lead[field] : null;
  }
  return crypto.createHash("sha256").update(JSON.stringify(material)).digest("hex");
}

function idempotencyMaterialHashFor(lead) {
  return lead && lead.adaptive_intake === true
    ? adaptiveIdempotencyMaterialHash(lead)
    : standardIdempotencyMaterialHash(lead);
}

function setStoreForTests(store) {
  _storeOverride = store;
}

async function getStore(event) {
  if (_storeOverride) return _storeOverride;
  return createStore({ event });
}

exports.setStoreForTests = setStoreForTests;
exports.CLIENT_REPLAY_KEY = CLIENT_REPLAY_KEY;

function qaEmailState(result, authorization, previous = {}) {
  const providerId = sanitizeProviderId(result && result.provider_id);
  const next = {
    ...previous,
    status: (result && result.status) || "blocked",
    attempts: result && result.status === "blocked" ? Number(previous.attempts || 0) : 1,
    release_sha: authorization.expected_sha,
    ...(result && result.reason ? { reason: String(result.reason).slice(0, 40) } : {}),
    ...(result && Number.isFinite(result.http) ? { http: result.http } : {}),
    ...(providerId ? { provider_id: providerId } : {}),
    ...(result && result.idempotency_key
      ? { idempotency_key: String(result.idempotency_key).slice(0, 256) }
      : {}),
  };
  if (!result || !result.reason) delete next.reason;
  if (["ok", "blocked", "error", "manual_reconcile"].includes(next.status)) {
    next.flight_token = null;
    next.lease_until = null;
  }
  return next;
}

function mergeQaEmailState(current = {}, patch = {}) {
  const currentStatus = String(current.status || "");
  const patchStatus = String(patch.status || "");
  // Provider success is terminal. A late concurrent response must never
  // downgrade its durable receipt. Manual reconciliation is likewise not
  // reopened automatically after the provider idempotency window expires.
  if (currentStatus === "ok" && patchStatus !== "ok") return current;
  if (
    currentStatus === "manual_reconcile" &&
    !["ok", "manual_reconcile"].includes(patchStatus)
  ) {
    return current;
  }
  const merged = { ...current, ...patch };
  if (patchStatus === "ok") delete merged.reason;
  return merged;
}

async function persistQaEmailState(
  store,
  record,
  patch,
  maxAttempts = 3,
  { ownerToken = null } = {},
) {
  let lastError = null;
  for (let attempt = 0; attempt < maxAttempts; attempt++) {
    try {
      if (typeof store.updateQaEmailState !== "function") {
        throw new Error("qa_email_atomic_update_unsupported");
      }
      const updated = await store.updateQaEmailState(
        record.lead_id,
        (currentQa) => {
          if (
            ownerToken &&
            patch.status !== "ok" &&
            currentQa.flight_token !== ownerToken
          ) {
            return currentQa;
          }
          return mergeQaEmailState(currentQa, patch);
        },
      );
      if (updated) return updated;
      lastError = new Error("qa_email_record_missing");
    } catch (err) {
      lastError = err;
    }
  }
  safeLog("error", "qa_email_state_update_failed", {
    lead_id: record.lead_id,
    code: lastError && lastError.message ? String(lastError.message).slice(0, 80) : "error",
  });
  return null;
}

async function runQaEmailWithDurableState(store, record, authorization) {
  const current = (await store.get(record.lead_id).catch(() => null)) || record;
  const previous = (current.delivery && current.delivery.qa_email) || {};
  if (!["pending", "in_flight"].includes(String(previous.status || "pending"))) {
    return { record: current, result: previous, receipt_persisted: true, attempted: false };
  }

  if (previous.status === "in_flight") {
    const startedAt = Date.parse(String(previous.started_at || ""));
    const providerWindowSafe = Number.isFinite(startedAt) && Date.now() - startedAt < 23 * 60 * 60 * 1000;
    if (!providerWindowSafe) {
      const result = { status: "manual_reconcile", reason: "provider_window_expired" };
      const updated = await persistQaEmailState(
        store,
        current,
        qaEmailState(result, authorization, previous),
      );
      return {
        record: updated || current,
        result,
        receipt_persisted: Boolean(updated),
        attempted: false,
      };
    }
    const leaseUntil = Date.parse(String(previous.lease_until || ""));
    if (Number.isFinite(leaseUntil) && leaseUntil > Date.now()) {
      return {
        record: current,
        result: { status: "in_flight", reason: "active_delivery_lease" },
        receipt_persisted: true,
        attempted: false,
        pending: true,
      };
    }
  }

  const handoffStatus = current.handoff && current.handoff.status;
  if (handoffStatus === HANDOFF_STATUS.PENDING) {
    return {
      record: current,
      result: { status: "pending", reason: "handoff_pending" },
      receipt_persisted: true,
      attempted: false,
      pending: true,
    };
  }
  if (handoffStatus !== HANDOFF_STATUS.DELIVERED) {
    const result = { status: "blocked", reason: "handoff_not_delivered" };
    const updated = await persistQaEmailState(
      store,
      current,
      qaEmailState(result, authorization, previous),
    );
    return { record: updated || current, result, receipt_persisted: Boolean(updated), attempted: false };
  }

  // Write the intent before crossing the provider boundary. If the process
  // stops after Resend accepts the request, replay sees `in_flight` and uses
  // the same provider idempotency key to recover the receipt without a second
  // message.
  const flightToken = crypto.randomBytes(16).toString("hex");
  const leaseUntil = new Date(
    Date.now() + deliveryTimeoutMs() + QA_EMAIL_LEASE_MARGIN_MS,
  ).toISOString();
  let inFlight = null;
  try {
    if (typeof store.updateQaEmailState !== "function") {
      throw new Error("qa_email_atomic_update_unsupported");
    }
    inFlight = await store.updateQaEmailState(current.lead_id, (fresh = {}) => {
      if (!["pending", "in_flight"].includes(String(fresh.status || "pending"))) {
        return fresh;
      }
      const freshLeaseUntil = Date.parse(String(fresh.lease_until || ""));
      if (
        fresh.status === "in_flight" &&
        fresh.flight_token &&
        fresh.flight_token !== flightToken &&
        Number.isFinite(freshLeaseUntil) &&
        freshLeaseUntil > Date.now()
      ) {
        return fresh;
      }
      return mergeQaEmailState(fresh, {
        ...fresh,
        status: "in_flight",
        attempts: 1,
        started_at: fresh.started_at || previous.started_at || new Date().toISOString(),
        release_sha: authorization.expected_sha,
        idempotency_key: fresh.idempotency_key || previous.idempotency_key || qaEmailIdempotencyKey(current),
        flight_token: flightToken,
        lease_until: leaseUntil,
      });
    });
  } catch (err) {
    safeLog("error", "qa_email_lease_failed", {
      lead_id: current.lead_id,
      code: err && err.message ? String(err.message).slice(0, 80) : "error",
    });
  }
  if (!inFlight) {
    return {
      record: current,
      result: { status: "blocked", reason: "qa_state_persist_failed" },
      receipt_persisted: false,
      attempted: false,
    };
  }
  const claimedState = (inFlight.delivery && inFlight.delivery.qa_email) || {};
  if (claimedState.flight_token !== flightToken) {
    return {
      record: inFlight,
      result: claimedState,
      receipt_persisted: true,
      attempted: false,
      pending: ["pending", "in_flight"].includes(String(claimedState.status || "")),
    };
  }

  const result = await deliverQaEmail(inFlight, {
    authorized: true,
    expectedSha: authorization.expected_sha,
    handoffDelivered: true,
  });
  if (result.status === "error" && result.reason === "concurrent_idempotent") {
    const pendingResult = {
      ...result,
      status: "in_flight",
      reason: "provider_processing",
      flight_token: flightToken,
      lease_until: leaseUntil,
    };
    const updated = await persistQaEmailState(
      store,
      inFlight,
      qaEmailState(pendingResult, authorization, inFlight.delivery.qa_email || previous),
      3,
      { ownerToken: flightToken },
    );
    const durable = (updated && updated.delivery && updated.delivery.qa_email) || {};
    return {
      record: updated || inFlight,
      result: durable.status ? durable : pendingResult,
      receipt_persisted: Boolean(updated),
      attempted: true,
      pending: ["pending", "in_flight"].includes(String(durable.status || "in_flight")),
    };
  }
  safeLog("info", "qa_email_attempt", {
    lead_id: current.lead_id,
    status: result.status,
    reason: result.reason || null,
    http: Number.isFinite(result.http) ? result.http : null,
  });
  const updated = await persistQaEmailState(
    store,
    inFlight,
    qaEmailState(result, authorization, inFlight.delivery.qa_email || previous),
    3,
    { ownerToken: flightToken },
  );
  const durableResult = (updated && updated.delivery && updated.delivery.qa_email) || result;
  return {
    record: updated || inFlight,
    result: durableResult,
    receipt_persisted: Boolean(updated),
    attempted: true,
    pending: ["pending", "in_flight"].includes(String(durableResult.status || "")),
  };
}

async function attemptQaEmailWithDurableState(store, record, authorization) {
  const key = String(record && record.lead_id || "");
  const active = qaEmailFlights.get(key);
  if (active) return active;
  const flight = runQaEmailWithDurableState(store, record, authorization);
  qaEmailFlights.set(key, flight);
  try {
    return await flight;
  } finally {
    if (qaEmailFlights.get(key) === flight) qaEmailFlights.delete(key);
  }
}

exports.handler = async (event) => {
  const originCheck = originAllowed(event);
  const headers = corsHeaders(originCheck.origin);

  if (event.httpMethod === "OPTIONS") {
    return { statusCode: 204, headers, body: "" };
  }
  if (event.httpMethod !== "POST") {
    return {
      statusCode: 405,
      headers,
      body: JSON.stringify(publicErrorBody({ error: "method_not_allowed", message: "Método não permitido." })),
    };
  }

  if (!originCheck.ok) {
    safeLog("warn", "origin_denied", {});
    return {
      statusCode: originCheck.status || 403,
      headers,
      body: JSON.stringify(
        publicErrorBody({ error: originCheck.error, message: originCheck.message }),
      ),
    };
  }

  const parsed = parseBody(event);
  if (!parsed.ok) {
    return {
      statusCode: parsed.status || 400,
      headers,
      body: JSON.stringify(
        publicErrorBody({
          error: parsed.error,
          message:
            parsed.error === "payload_too_large"
              ? "Payload muito grande."
              : parsed.error === "file_payload_rejected"
                ? "Anexos não são aceitos por este formulário. Solicite um canal seguro para envio."
                : parsed.error === "unsupported_media_type"
                  ? "Tipo de conteúdo não suportado."
                : "Requisição inválida.",
        }),
      ),
    };
  }

  const validated = validateAndNormalize(parsed.data);
  if (validated.honeypot) {
    // Silent success for bots — no persist, no delivery, fake id shape
    const fake = generateLeadId("honeypot");
    return {
      statusCode: 200,
      headers,
      body: JSON.stringify(
        publicSuccessBody({
          lead_id: fake,
          received_at: new Date().toISOString(),
          journey: "operacao",
          stage_category: "suppressed",
          status: "suppressed",
        }),
      ),
    };
  }
  // CONTEXTO-CAPTURA-02: envio nativo do formulario (sem JavaScript, logo sem
  // token do Turnstile) recebe uma pagina minima com os canais, nao JSON cru.
  // Nada e persistido por este caminho; o Turnstile continua obrigatorio e a
  // resposta JSON dos clientes JS nao muda. Depois do honeypot (bot continua
  // recebendo o 200 silencioso) e antes de qualquer detalhe de validacao.
  if (!originCheck.probe && isNativeFormRequest(event, parsed.data)) {
    safeLog("warn", "native_form_fallback", {});
    return nativeFormFallbackResponse(headers);
  }
  if (!validated.ok) {
    return {
      statusCode: validated.status || 400,
      headers,
      body: JSON.stringify(
        publicErrorBody({ error: validated.error, message: validated.message, field: validated.field }),
      ),
    };
  }

  const lead = validated.lead;
  const ip = clientIp(event);
  const fingerprint = technicalFingerprint(event, lead);

  const rl = rateLimit({ ip, fingerprint });
  if (!rl.allowed) {
    safeLog("warn", "rate_limited", { reason: rl.reason, fp: fingerprint });
    return {
      statusCode: 429,
      headers: {
        ...headers,
        "Retry-After": String(rl.retryAfter || 60),
      },
      body: JSON.stringify(
        publicErrorBody({
          error: "rate_limited",
          message: "Muitas tentativas. Aguarde um momento e tente novamente.",
        }),
      ),
    };
  }

  const store = await getStore(event);
  if (!store) {
    safeLog("error", "store_unavailable", {});
    return {
      statusCode: 503,
      headers,
      body: JSON.stringify(
        publicErrorBody({
          error: "store_unavailable",
          message: "Serviço temporariamente indisponível. Use o WhatsApp ou tente em instantes.",
        }),
      ),
    };
  }

  // Production profile: never acknowledge success on ephemeral store
  try {
    const { isProductionProfile, assertProductionStorePolicy } = require("./lib/lead-store.cjs");
    const pol = assertProductionStorePolicy(process.env, event);
    if (!pol.ok) {
      safeLog("error", "store_policy_violation", { code: pol.code });
      return {
        statusCode: 503,
        headers,
        body: JSON.stringify(
          publicErrorBody({
            error: "store_unavailable",
            message: "Serviço temporariamente indisponível. Use o WhatsApp ou tente em instantes.",
          }),
        ),
      };
    }
    if (store.ephemeral && isProductionProfile()) {
      safeLog("error", "store_ephemeral_blocked_production", {});
      return {
        statusCode: 503,
        headers,
        body: JSON.stringify(
          publicErrorBody({
            error: "store_unavailable",
            message: "Serviço temporariamente indisponível. Use o WhatsApp ou tente em instantes.",
          }),
        ),
      };
    }
  } catch (_) { /* keep legacy path */ }
  // Ephemeral memory without explicit allow is only for tests
  if (store.ephemeral && process.env.LEAD_ALLOW_MEMORY_FALLBACK !== "1" && process.env.NODE_ENV !== "test") {
    safeLog("error", "store_ephemeral_blocked", {});
    return {
      statusCode: 503,
      headers,
      body: JSON.stringify(
        publicErrorBody({
          error: "store_unavailable",
          message: "Serviço temporariamente indisponível. Use o WhatsApp ou tente em instantes.",
        }),
      ),
    };
  }

  const headerIdem =
    (event.headers && (event.headers["idempotency-key"] || event.headers["Idempotency-Key"])) ||
    lead.idempotency_key;
  const idemKey = idempotencyKeyFor(lead, headerIdem || null);
  lead.idempotency_key = idemKey;
  const idempotencyMaterialHash = idempotencyMaterialHashFor(lead);

  // Deterministic id from idempotency key — same key always same lead_id even if
  // the idempotency map read is eventually consistent on first retry.
  const lead_id = generateLeadId(`idem|${idemKey}`, { deterministic: true });

  // Validate the request envelope before every possible idempotent return.
  // The stored record is validated again on a hit; this transient shape only
  // represents the classification that an authenticated probe will receive.
  const qaEmailPreflight = authorizeQaEmailRequest({
    event,
    originCheck,
    record: {
      lead_id,
      record_kind: originCheck.probe ? "synthetic" : "real",
      synthetic_probe_authenticated: originCheck.probe === true,
      next_action: originCheck.probe ? "exclude_from_commercial" : undefined,
    },
    env: process.env,
  });
  const qaDenied = (authorization) => {
    safeLog("warn", "qa_email_authorization_denied", {
      reason: authorization.reason,
    });
    return {
      statusCode: authorization.status || 403,
      headers,
      body: JSON.stringify(publicErrorBody({
        error: "qa_email_denied",
        message: "A verificação controlada de e-mail não foi autorizada.",
      })),
    };
  };
  if (qaEmailPreflight.requested && !qaEmailPreflight.ok) {
    return qaDenied(qaEmailPreflight);
  }

  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const idempotentOk = (rec) => {
    const storedMaterialHash = rec && rec.adaptive_intake === true
      ? rec.idempotency_material_hash
      : rec && (
        rec.radar_params
          ? standardIdempotencyMaterialHash(rec)
          : (rec.idempotency_material_hash || standardIdempotencyMaterialHash(rec))
      );
    if (idempotencyMaterialHash && rec && (
      Boolean(rec.adaptive_intake) !== Boolean(lead.adaptive_intake) ||
      !storedMaterialHash ||
      storedMaterialHash !== idempotencyMaterialHash
    )) {
      return {
        statusCode: 409,
        headers,
        body: JSON.stringify(publicErrorBody({
          error: "idempotency_conflict",
          message: "Esta tentativa pertence a outro pedido. Recarregue a página para iniciar um novo registro.",
        })),
      };
    }
    return {
      statusCode: 200,
      headers,
      body: JSON.stringify(
        publicSuccessBody({
        lead_id: rec.lead_id,
        received_at: rec.received_at,
        journey: rec.jornada,
        stage_category: rec.estagio,
        status: rec.status || "persisted",
        notify_status: rec.delivery?.notify?.status,
        email_status: rec.delivery?.email?.status,
        idempotent: true,
        document_intent: rec.document_intent,
        nucleus_id: rec.nucleus_id,
        qualification_state: rec.qualification_state,
        conflict_status: rec.conflict_status,
        // Correlation comes from the stored record, never from the request.
        correlation_id: rec.radar_params ? rec.radar_params.correlation_id : undefined,
        external_reference: rec.radar_params ? rec.external_reference : undefined,
        delivery_business_days: rec.radar_params
          ? rec.radar_params.delivery_clock && rec.radar_params.delivery_clock.business_days
          : undefined,
        }),
      ),
    };
  };

  const idempotentQaAware = async (rec) => {
    if (!qaEmailPreflight.requested) return idempotentOk(rec);
    const authorization = authorizeQaEmailRequest({
      event,
      originCheck,
      record: rec,
      env: process.env,
    });
    if (!authorization.ok) return qaDenied(authorization);

    const state = rec && rec.delivery && rec.delivery.qa_email;
    if (state && ["pending", "in_flight"].includes(state.status)) {
      const recovered = await attemptQaEmailWithDurableState(store, rec, authorization);
      if (recovered.pending) {
        return {
          statusCode: 409,
          headers,
          body: JSON.stringify(publicErrorBody({
            error: "qa_email_pending",
            message: "A verificação controlada ainda está em processamento. Tente novamente.",
          })),
        };
      }
      if (!recovered.receipt_persisted) {
        return {
          statusCode: 503,
          headers,
          body: JSON.stringify(publicErrorBody({
            error: "qa_email_receipt_unconfirmed",
            message: "O recibo da verificação controlada ainda não foi confirmado. Tente novamente.",
          })),
        };
      }
      return idempotentOk(recovered.record);
    }
    return idempotentOk(rec);
  };

  // Idempotent replay BEFORE the anti-abuse gate, only for an explicit client
  // key minted by our own front (CLIENT_REPLAY_KEY). A browser that timed out
  // at 15 s and retries reuses the same key (js/modules/form.js,
  // assets/js/adaptive-intake.js) but its Turnstile token was already consumed
  // by the first POST, so verifying the token first would answer 403
  // "anti_abuse" for a record that is durably stored — contradicting the
  // receipt the same client is entitled to. Security rationale for skipping
  // the challenge here:
  //   - the reply is exactly the receipt already returned to the holder of
  //     that key (idempotentOk: lead_id, status, non-PII categories); no field
  //     of the stored record beyond that projection is exposed;
  //   - the gate is the SHAPE of the key, not merely its presence:
  //     idempotencyKeyFor accepts any non-empty string, and producers other
  //     than the browser use short or derivable keys (the synthetic probe used
  //     `synthetic-probe-<Date.now()>`, harnesses take the key from argv). Only
  //     the shapes the front mints from crypto.randomUUID / getRandomValues /
  //     Math.random pass; every other explicit key, and the content-bucket
  //     key (derivable from a person's name/phone/e-mail, an unauthenticated
  //     existence oracle), stays behind Turnstile;
  //   - origin, payload validation and the IP/fingerprint rate limit already
  //     ran above, and this path performs at most two store reads (idem map,
  //     then the deterministic lead_id; no retry loop) so an unauthenticated
  //     POST cannot buy 600 ms of store I/O;
  //   - a miss falls through to Turnstile unchanged; nothing is written here.
  // Trade-off accepted: getStore and the store policy run before Turnstile
  // because this replay needs the store; an unauthenticated POST therefore
  // sees 503 store_unavailable instead of 403 when the store is down. That
  // only reveals that the endpoint is degraded (the same signal /obrigado and
  // ops health already expose), never any record.
  if (headerIdem && CLIENT_REPLAY_KEY.test(String(headerIdem).trim())) {
    try {
      const existing = await store.getByIdempotency(idemKey);
      const rec = existing && existing.lead_id ? existing : await store.get(lead_id);
      if (rec && rec.lead_id) {
        safeLog("info", "lead_idempotent_hit", {
          lead_id: rec.lead_id,
          via: existing && existing.lead_id ? "idem_map_pre_verify" : "deterministic_id_pre_verify",
          attempt: 0,
        });
        return await idempotentQaAware(rec);
      }
    } catch (err) {
      safeLog("error", "idempotency_lookup_failed", {
        stage: "pre_verify",
        code: err && err.message ? String(err.message).slice(0, 80) : "error",
      });
    }
  }

  // A synthetic probe proves itself with LEAD_PROBE_SECRET: a 32+ character
  // server-side secret, compared in constant time, that no browser ever holds.
  // Turnstile proves the opposite thing — that a human browser solved a
  // challenge — which a probe by definition is not and cannot be. Requiring it
  // of the probe made the only non-fabricating way to exercise inbound
  // plumbing in production impossible, so first-touch persistence and the
  // Warmbly handoff could no longer be verified without inventing a real lead.
  // Probe records are already tagged SYNTHETIC-PROBE and never reach commercial
  // totals.
  const turnstile = originCheck.probe
    ? { ok: true, skipped: true, reason: "synthetic_probe" }
    : await verifyTurnstile(lead.turnstile_token, ip);
  if (!turnstile.ok) {
    safeLog("warn", "turnstile_rejected", { error: turnstile.error });
    return {
      statusCode: 403,
      headers,
      body: JSON.stringify(
        publicErrorBody({
          error: "anti_abuse",
          message: "Falha na verificação antiabuso. Recarregue a página e tente novamente.",
        }),
      ),
    };
  }



  // Paid parameter orders (Radar Decisório): mint the payment correlation from
  // the idempotency key so a retry reconciles against the same payment, and
  // fail closed if the `cfg:{offer_id}:{correlation_id}` policy cannot be met.
  // Nothing is emitted to the visitor before the durable persist succeeds.
  let radarPublic = null;
  if (lead.radar_params) {
    try {
      const radar = require("./lib/radar-params.cjs");
      const correlationId = radar.correlationIdFor(idemKey);
      const ref = radar.buildExternalReference(lead.radar_params.offer_id, correlationId);
      if (!ref.ok) throw new Error(ref.error || "external_reference_invalid");
      lead.radar_params = {
        ...lead.radar_params,
        correlation_id: correlationId,
        external_reference: ref.external_reference,
      };
      lead.external_reference = ref.external_reference;
      radarPublic = {
        correlation_id: correlationId,
        external_reference: ref.external_reference,
        delivery_business_days: radar.DELIVERY_CLOCK.business_days,
      };
      safeLog("info", "radar_params_correlated", {
        offer_id: lead.radar_params.offer_id,
        recorte: lead.radar_params.recorte,
        uf: lead.radar_params.uf,
        segment_count: (lead.radar_params.segmentos || []).length,
      });
    } catch (err) {
      safeLog("error", "radar_correlation_failed", {
        code: err && err.message ? String(err.message).slice(0, 80) : "error",
      });
      return {
        statusCode: 503,
        headers,
        body: JSON.stringify(
          publicErrorBody({
            error: "radar_correlation_failed",
            message: "Não foi possível registrar os parâmetros do Radar. O pagamento não foi liberado.",
          }),
        ),
      };
    }
  }

  // Brief read-retry: Blobs eventual consistency can miss a just-written key on the
  // immediate second POST. Must return 200 + idempotent:true without re-delivery.
  try {
    let hit = null;
    for (let attempt = 0; attempt < 4 && !hit; attempt++) {
      if (attempt > 0) await sleep(100 * attempt);
      const existing = await store.getByIdempotency(idemKey);
      if (existing && existing.lead_id) {
        hit = { rec: existing, via: "idem_map", attempt };
        break;
      }
      const byId = await store.get(lead_id);
      if (byId && byId.lead_id) {
        hit = { rec: byId, via: "deterministic_id", attempt };
        break;
      }
    }
    if (hit) {
      safeLog("info", "lead_idempotent_hit", {
        lead_id: hit.rec.lead_id,
        via: hit.via,
        attempt: hit.attempt,
      });
      return await idempotentQaAware(hit.rec);
    }
  } catch (err) {
    safeLog("error", "idempotency_lookup_failed", {
      code: err && err.message ? String(err.message).slice(0, 80) : "error",
    });
  }

  const received_at = new Date().toISOString();
  const ip_hash = crypto.createHash("sha256").update(ip + (process.env.IP_HASH_SALT || "confenge")).digest("hex").slice(0, 16);

  if (lead.project_quote_selection) {
    try {
      lead.project_quote = require("./lib/project-quote.cjs").buildProjectQuote(lead.project_quote_selection);
    } catch (err) {
      // A pricing problem never costs the request itself.
      safeLog("error", "project_quote_failed", { lead_id, code: String((err && err.code) || "error").slice(0, 40) });
    }
  }
  const record = buildLeadRecord({
    lead_id,
    lead,
    received_at,
    ip_hash,
    fingerprint,
    status: "persisted",
    headers: event.headers || {},
  });
  if (idempotencyMaterialHash) record.idempotency_material_hash = idempotencyMaterialHash;
  // Probe identity is established by the constant-time server credential, not
  // by user-controlled names, emails or record_kind fields. Force the durable
  // classification so even a human-looking probe payload can never enter the
  // commercial queue. This marker is intentionally store/server-only.
  if (originCheck.probe) {
    record.record_kind = "synthetic";
    record.record_kind_signals = [
      ...new Set([...(record.record_kind_signals || []), "authenticated_probe"]),
    ];
    record.record_kind_classified_at = received_at;
    record.synthetic_probe_authenticated = true;
    record.next_action = "exclude_from_commercial";
    record.audit = [
      ...(record.audit || []),
      {
        at: received_at,
        event: "record_kind",
        from: null,
        to: "synthetic",
        signals: ["authenticated_probe"],
        actor: "system",
        note: "server_authenticated_probe",
      },
    ];
  }
  record.retention = retentionPolicy();
  record.handoff = initialHandoff(process.env, record);
  if (record.record_kind === "real" && record.route_family === "ready_projects" && record.project_interest) {
    // The durable template also binds the payload used by delivery reconciliation.
    record.ops_alert_template = READY_PROJECT_OPS_TEMPLATE;
  }
  if (nativeOpsEmailEnabled(record)) {
    // Stamp before the durable write so the existing bounded retry mechanism
    // can recover the exact alert without changing how older records were sent.
    record.ops_alert_mode = NATIVE_OPS_EMAIL;
  }
  // Persist-only probe: the operator asked for a durable record and nothing
  // else. The row is born terminal (SKIPPED, next_attempt_at null) before it
  // touches the store, so no crash window, restart or scheduled drain can ever
  // transport it to Warmbly. Authenticated synthetic transport happens only
  // synchronously at capture, under explicit operator action, and this header
  // is the explicit action that withholds it.
  const persistOnlyProbe = Boolean(
    originCheck.probe &&
      event.headers &&
      String(
        event.headers["x-confenge-probe-persist-only"] ||
          event.headers["X-Confenge-Probe-Persist-Only"] ||
          "",
      ) === "1",
  );
  if (persistOnlyProbe) {
    record.persist_only_probe = true;
    record.handoff = {
      target: "warmbly_inbound",
      status: HANDOFF_STATUS.SKIPPED,
      reason: "persist_only_probe",
      attempts: 0,
      last_error: null,
      next_attempt_at: null,
    };
  }

  // A QA inbox verification is request-scoped and fails closed. The normal
  // synthetic probe remains unchanged unless the explicit header is present.
  // Authorization happens before the first durable write, so a stale release,
  // wrong ops token or recipient override cannot leave a half-authorized row.
  const qaEmailAuthorization = authorizeQaEmailRequest({
    event,
    originCheck,
    record,
    env: process.env,
  });
  if (qaEmailAuthorization.requested && !qaEmailAuthorization.ok) {
    return qaDenied(qaEmailAuthorization);
  }
  if (qaEmailAuthorization.ok) {
    record.delivery.qa_email = {
      status: "pending",
      attempts: 0,
      idempotency_key: qaEmailIdempotencyKey(record),
      release_sha: qaEmailAuthorization.expected_sha,
    };
  }

  // Decided before the durable write, so the team's alert says whether the
  // customer gets the price and a retry repeats exactly the same message.
  if (turnstile.ok && !turnstile.skipped && await customerQuoteAllowed(store, record)) {
    record.customer_quote_email = true;
    record.delivery = { ...(record.delivery || {}), customer_quote: { status: "pending", attempts: 0 } };
  }

  // Load establishment_digest from live-intelligence result if available.
  // This is server-side only and used for identity resolution in handoff.
  if (lead.analysis_id && resultStore.isResultToken(lead.analysis_id)) {
    try {
      const stored = resultStore.loadResult(lead.analysis_id, {
        event,
        includePrivate: true,
      });
      if (stored && stored._private && stored._private._establishment_digest) {
        record._establishment_digest = stored._private._establishment_digest;
      }
    } catch (err) {
      // Non-blocking: establishment_digest is enrichment, not required
      safeLog("warn", "establishment_digest_load_failed", {
        analysis_id: String(lead.analysis_id || "").slice(0, 12),
        error: (err && err.message) ? String(err.message).slice(0, 80) : "unknown",
      });
    }
  }

  // Safe operational log: kind only, never PII
  safeLog("info", "lead_record_kind", {
    lead_id,
    record_kind: record.record_kind || "real",
    classifier: (record.record_kind_signals || []).length ? "signals" : "default",
  });

  try {
    // Create-only: if the deterministic id already exists (lookup missed, race, or
    // retry), do not overwrite and do not re-run delivery — return 200 idempotent.
    await store.put(record, { onlyIfNew: true });
    // Read-back (retry) — if put did not throw, do not hard-fail on momentary
    // eventual-consistency miss. Deterministic lead_id keeps retries convergent.
    let verified = await store.get(lead_id);
    if (!verified || verified.lead_id !== lead_id) {
      await sleep(250);
      verified = await store.get(lead_id);
    }
    if (!verified || verified.lead_id !== lead_id) {
      if (lead.adaptive_intake) throw new Error("adaptive_persist_readback_missing");
      safeLog("warn", "persist_verify_miss_soft", { lead_id });
    }
    try {
      const again = await store.getByIdempotency(idemKey);
      if (!again || again.lead_id !== lead_id) {
        safeLog("warn", "idem_map_verify_miss", { lead_id });
      }
    } catch {
      /* non-fatal */
    }
  } catch (err) {
    if (err && err.code === "ALREADY_EXISTS") {
      let existing = err.existing || null;
      if (!existing || !existing.lead_id) {
        for (let attempt = 0; attempt < 4 && (!existing || !existing.lead_id); attempt++) {
          if (attempt > 0) await sleep(100 * attempt);
          existing = await store.get(lead_id).catch(() => null);
        }
      }
      if (existing && existing.lead_id) {
        safeLog("info", "lead_idempotent_hit", { lead_id: existing.lead_id, via: "only_if_new" });
        return await idempotentQaAware(existing);
      }
      if (lead.adaptive_intake) {
        return { statusCode: 503, headers, body: JSON.stringify(publicErrorBody({
          error: "persist_unconfirmed", message: "O registro ainda não foi confirmado. Tente novamente.",
        })) };
      }
      // Key exists (412) but body not yet readable — still must not re-deliver.
      safeLog("info", "lead_idempotent_hit", { lead_id, via: "only_if_new_body_pending" });
      if (qaEmailPreflight.requested) {
        return {
          statusCode: 503,
          headers,
          body: JSON.stringify(publicErrorBody({
            error: "qa_email_receipt_unconfirmed",
            message: "O registro da verificação controlada ainda não foi confirmado. Tente novamente.",
          })),
        };
      }
      return {
        statusCode: 200,
        headers,
        body: JSON.stringify(
          publicSuccessBody({
            lead_id,
            received_at: new Date().toISOString(),
            journey: record.jornada,
            stage_category: record.estagio,
            status: "persisted",
            notify_status: "pending",
            email_status: "pending",
            idempotent: true,
            document_intent: record.document_intent,
            nucleus_id: record.nucleus_id,
            qualification_state: record.qualification_state,
            conflict_status: record.conflict_status,
            ...(radarPublic || {}),
          }),
        ),
      };
    }
    // Race: another request may have written the same deterministic id
    try {
      const raced = await store.get(lead_id);
      if (raced && raced.lead_id === lead_id) {
        safeLog("info", "lead_idempotent_race", { lead_id });
        return await idempotentQaAware(raced);
      }
    } catch {
      /* fall through */
    }
    safeLog("error", "persist_failed", {
      code: err && err.message ? String(err.message).slice(0, 120) : "error",
      name: err && err.name ? String(err.name).slice(0, 40) : undefined,
    });
    return {
      statusCode: 503,
      headers,
      body: JSON.stringify(
        publicErrorBody({
          error: "persist_failed",
          message: "Não foi possível registrar a solicitação. Tente novamente ou use o WhatsApp.",
        }),
      ),
    };
  }

  safeLog("info", "lead_persisted", {
    lead_id,
    journey: record.jornada,
    stage_len: (record.estagio || "").length,
    has_phone: Boolean(record.telefone),
    has_email: Boolean(record.email),
    utm_source: record.utm_source || null,
    handoff: record.handoff && record.handoff.status,
  });

  // Warmbly inbound after persist + outbox row. Failures never drop the lead
  // or change the visitor capture response. A persist-only probe was persisted
  // already terminal (SKIPPED / persist_only_probe) and never crosses.
  //
  // The Warmbly calls (handoff, web-intent) and the notification channels
  // (deliverAll) are independent: the handoff patches only `{handoff}` and
  // writes it itself; deliverAll writes nothing. They run concurrently so the
  // POST's worst case is siteverify + max(CONFENGE_INBOUND_TIMEOUT_MS,
  // LEAD_DELIVERY_TIMEOUT_MS) + store (≈ 5 + 8 + 0.5 s), inside the browser's
  // 15 s abort, instead of the serial sum (≈ 18 s, 26 s with intent_kind).
  // The delivery `store.update` below runs only after BOTH settled, so the
  // two store writes never overlap on a backend without a record lock.
  const warmblyTask = async () => {
    if (persistOnlyProbe) {
      safeLog("info", "synthetic_probe_persist_only", { lead_id });
      return;
    }
    await Promise.allSettled([
      (async () => {
        try {
          await attemptInboundHandoff(store, record);
        } catch (err) {
          safeLog("error", "inbound_handoff_unexpected", {
            lead_id,
            code: err && err.message ? String(err.message).slice(0, 80) : "error",
          });
        }
      })(),
      (async () => {
        // Web-intent delivery (if intent_kind is set) — non-blocking, no store write
        if (!record.intent_kind) return;
        try {
          const webIntentResult = await postWebIntentToWarmbly({
            intent_kind: record.intent_kind,
            email: record.email,
            nome: record.nome,
            company_ref: record.company_ref,
            opportunity_id: record.opportunity_id,
            topic: record.topic,
            cadence: record.cadence,
            consent_checked: record.consentimento === "on" || record.consentimento === true,
            consent_at: record.consent_at,
            evidence: record.evidence,
          });
          safeLog("info", "web_intent_delivery_attempted", {
            lead_id,
            intent_kind: record.intent_kind,
            status: webIntentResult.status,
            http: webIntentResult.http || null,
            error: webIntentResult.last_error || null,
          });
        } catch (err) {
          safeLog("error", "web_intent_delivery_unexpected", {
            lead_id,
            intent_kind: record.intent_kind,
            code: err && err.message ? String(err.message).slice(0, 80) : "error",
          });
        }
      })(),
    ]);
  };

  // Delivery after persist — failures update status, never drop the lead
  const deliveryTask = async () => {
    try {
      if (record.adaptive_intake === true) {
        const email = record.ops_alert_mode === NATIVE_OPS_EMAIL
          ? await deliverResendEmail(record)
          : { status: "skipped_adaptive" };
        return { notify: { status: "skipped_adaptive" }, email };
      }
      return await deliverAll(record);
    } catch (err) {
      safeLog("error", "delivery_unexpected", {
        lead_id,
        code: err && err.message ? String(err.message).slice(0, 80) : "error",
      });
      return {
        notify: { status: "error" },
        email: { status: "error" },
      };
    }
  };

  const [, deliverySettled, customerQuoteSettled] = await Promise.allSettled([
    warmblyTask(), deliveryTask(), record.customer_quote_email ? deliverCustomerQuote(record) : null,
  ]);
  const customerQuote = record.customer_quote_email
    ? customerQuoteSettled.value || { status: "error", reason: "unexpected" }
    : null;
  // deliveryTask never rejects (deliverAll errors are mapped above); keep the
  // fallback so an unexpected rejection still yields a truthful "error" state.
  const delivery =
    deliverySettled.status === "fulfilled" && deliverySettled.value
      ? deliverySettled.value
      : { notify: { status: "error" }, email: { status: "error" } };

  // Normalize channel statuses for public non-PII surface
  const notify_status = delivery?.notify?.status || "pending";
  const email_status = delivery?.email?.status || "pending";

  // The controlled QA message is intentionally serial after the Warmbly
  // branch: a durable DELIVERED handoff receipt is the server-side second
  // proof that auto-send-off transport completed before any inbox check.
  let qaEmail = null;
  let qaReceiptPersisted = true;
  let qaEmailPending = false;
  if (qaEmailAuthorization.ok) {
    const qaOutcome = await attemptQaEmailWithDurableState(
      store,
      record,
      qaEmailAuthorization,
    );
    qaEmail = qaOutcome.result;
    qaReceiptPersisted = qaOutcome.receipt_persisted;
    qaEmailPending = qaOutcome.pending === true;
  }

  let deliveryStatusUpdated = false;
  let deliveryUpdateError = null;
  for (let attempt = 0; attempt < 3 && !deliveryStatusUpdated; attempt++) {
    try {
      const current = (await store.get(lead_id)) || record;
      await store.update(lead_id, {
        delivery: {
          ...(current.delivery || {}),
          notify: {
            status: notify_status,
            attempts: 1,
            channels: delivery.notify.channels,
          },
          email: {
            status: email_status,
            attempts: 1,
            // Provider correlation handle for the operator (Resend message id and
            // HTTP status): store-only, read through authenticated ops, never
            // part of the public body (publicSuccessBody whitelist).
            ...(delivery?.email?.reason ? { reason: delivery.email.reason } : {}),
            ...(Number.isFinite(delivery?.email?.http) ? { http: delivery.email.http } : {}),
            ...(delivery?.email?.provider_id ? { provider_id: delivery.email.provider_id } : {}),
            // Resend Idempotency-Key used for this record (lead-email/<lead_id>):
            // a retry with the same key inside the provider's 24 h window returns
            // the original message id instead of a second e-mail, so the
            // operator (and the drain retry) know a resend is safe.
            ...(delivery?.email?.idempotency_key ? { idempotency_key: delivery.email.idempotency_key } : {}),
          },
          ...(customerQuote ? { customer_quote: { ...customerQuote, attempts: 1 } } : {}),
        },
        status:
          notify_status === "ok" || email_status === "ok" ? "persisted_notified" : "persisted",
        audit: [
          ...(current.audit || []),
          {
            at: new Date().toISOString(),
            event: "delivery_attempt",
            notify: notify_status,
            email: email_status,
            ...(customerQuote ? { customer_quote: customerQuote.status } : {}),
            ...(qaEmailAuthorization.ok ? { qa_email: qaEmail?.status || "blocked" } : {}),
          },
        ],
      });
      deliveryStatusUpdated = true;
    } catch (err) {
      deliveryUpdateError = err;
    }
  }
  if (!deliveryStatusUpdated) {
    safeLog("error", "delivery_status_update_failed", {
      lead_id,
      code: deliveryUpdateError && deliveryUpdateError.message
        ? String(deliveryUpdateError.message).slice(0, 80)
        : "error",
    });
  }

  if (qaEmailAuthorization.ok && !qaReceiptPersisted) {
    return {
      statusCode: 503,
      headers,
      body: JSON.stringify(publicErrorBody({
        error: "qa_email_receipt_unconfirmed",
        message: "O recibo da verificação controlada ainda não foi confirmado. Tente novamente.",
      })),
    };
  }

  if (qaEmailAuthorization.ok && qaEmailPending) {
    return {
      statusCode: 409,
      headers,
      body: JSON.stringify(publicErrorBody({
        error: "qa_email_pending",
        message: "A verificação controlada ainda está em processamento. Tente novamente.",
      })),
    };
  }

  // Success: durable persist confirmed (email/notify optional but status always reported)
  return {
    statusCode: 201,
    headers,
    body: JSON.stringify(
      publicSuccessBody({
        lead_id,
        received_at,
        journey: record.jornada,
        stage_category: record.estagio,
        status:
          notify_status === "ok" || email_status === "ok" ? "persisted_notified" : "persisted",
        notify_status,
        email_status,
        document_intent: record.document_intent,
        nucleus_id: record.nucleus_id,
        qualification_state: record.qualification_state,
        conflict_status: record.conflict_status,
        // Fail-closed contract: the visitor only ever learns the payment
        // correlation on this path, after the record is durably stored.
        ...(radarPublic || {}),
      }),
    ),
  };
};
