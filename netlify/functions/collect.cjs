/**
 * First-party analytics collector — no PII.
 * Accepts a batch and persists minimized events in the selected durable adapter.
 * Third-party export is deliberately absent; see the versioned #247 decision.
 */
const crypto = require("crypto");
const { corsHeaders, clientIp, safeLog, ALLOWED_ORIGINS } = require("./lib/lead-core.cjs");
const { admitEvent, admitBatch, scrubProps } = require("./lib/event-contract.cjs");
const {
  resolveStorageConfig,
  createHostBackend,
  loadLegacyNetlifyStore,
  storageReadiness,
} = require("./lib/storage-config.cjs");

const seenEventIds = new Set();
const MAX_SEEN_EVENT_IDS = 4000;

const MAX_EVENTS = 25;
const MAX_BODY = 16 * 1024;
let blobStoreForTests = null;
const CANONICAL_PUBLIC_ORIGINS = new Set([
  "https://confenge.com.br",
  "https://www.confenge.com.br",
]);

function isProductionProfile(env = process.env) {
  const nodeEnv = String(env.NODE_ENV || "").trim().toLowerCase();
  const context = String(env.CONTEXT || env.NETLIFY_CONTEXT || "").trim().toLowerCase();
  return nodeEnv === "production" || context === "production";
}

function unavailablePersistenceResult(accepted) {
  if (!isProductionProfile()) {
    return { handled: true, accepted, duplicates: [], failures: [] };
  }
  return {
    handled: true,
    accepted: [],
    duplicates: [],
    failures: accepted,
  };
}

function collectorOriginAllowed(origin, env = process.env) {
  const allowed = isProductionProfile(env) ? CANONICAL_PUBLIC_ORIGINS : ALLOWED_ORIGINS;
  return allowed.has(origin);
}

function originOk(event) {
  const h = event.headers || {};
  const origin = String(h.origin || h.Origin || "").trim();
  if (origin) {
    return collectorOriginAllowed(origin)
      ? { ok: true, origin }
      : { ok: false, origin: "https://confenge.com.br" };
  }
  const referer = String(h.referer || h.Referer || "").trim();
  if (referer) {
    try {
      const u = new URL(referer);
      const base = `${u.protocol}//${u.host}`;
      return collectorOriginAllowed(base)
        ? { ok: true, origin: base }
        : { ok: false, origin: "https://confenge.com.br" };
    } catch {
      return { ok: false, origin: "https://confenge.com.br" };
    }
  }
  return isProductionProfile() || process.env.LEAD_REQUIRE_ORIGIN === "1"
    ? { ok: false, origin: "https://confenge.com.br" }
    : { ok: true, origin: "https://confenge.com.br" };
}

/**
 * Reduz o user-agent a classes finitas no recebimento. O texto original não é
 * gravado. Robôs que se declaram ficam separados das visitas.
 */
function clientClass(event) {
  const h = event.headers || {};
  const ua = String(h["user-agent"] || h["User-Agent"] || "").slice(0, 400);
  const app = /Instagram/i.test(ua) ? "instagram"
    : /FBAN|FBAV|FB_IAB/i.test(ua) ? "facebook"
      : /musical_ly|Bytedance|TikTok/i.test(ua) ? "tiktok"
        : /LinkedInApp/i.test(ua) ? "linkedin" : "";
  const automated = !ua
    || /(?<!cu)bot\b|(?<!cu)bot[/;_-]|crawl|spider|slurp|headless|lighthouse|pagespeed|google-|googleother|bingpreview|facebookexternalhit|python|curl|wget|node-fetch|undici|axios|phantom|selenium|playwright|puppeteer|gptbot|claude|perplexity|bytespider|semrush|ahrefs|uptime|monitor/i.test(ua);
  const device = !ua ? "unknown"
    : /iPad|Tablet|Android(?!.*Mobile)/i.test(ua) ? "tablet"
      : /Mobi|iPhone|Android/i.test(ua) ? "mobile" : "desktop";
  return { device, ...(app ? { app } : {}), ...(automated ? { automated: true } : {}) };
}

function scrubPropsCompat(props) {
  return scrubProps(props);
}

// In-memory ring for cold-start diagnostics (not durable alone)
const recent = [];
function pushRecent(ev) {
  recent.push(ev);
  if (recent.length > 200) recent.shift();
}

/** Host-owned durable analytics. */
function persistAnalyticsLocal(accepted, event) {
  const cfg = resolveStorageConfig(process.env, event);
  if (!cfg.ok || cfg.backend !== "filesystem" || !accepted.length) {
    return { handled: false, accepted, duplicates: [], failures: [] };
  }
  const opened = createHostBackend(process.env, { event });
  if (!opened.backend) return unavailablePersistenceResult(accepted);
  const store = opened.backend.namespace("analytics-events");
  const day = new Date().toISOString().slice(0, 10);
  const persisted = [];
  const duplicates = [];
  const failures = [];
  for (const event of accepted) {
    const eventId = String(event.props?.event_id || "").slice(0, 80);
    const key = eventId
      ? `id:${crypto.createHash("sha256").update(eventId).digest("hex")}`
      : `day:${day}:${Date.now()}:${crypto.randomBytes(8).toString("hex")}`;
    try {
      const result = store.put(key, { events: [event] }, { onlyIfNew: Boolean(eventId) });
      if (eventId && !result.inserted) {
        duplicates.push(event);
        continue;
      }
      persisted.push(event);
    } catch (err) {
      safeLog("warn", "analytics_local_store_skip", { reason: String(err?.code || "write_failed").slice(0, 64) });
      failures.push(event);
    }
  }
  return { handled: true, accepted: persisted, duplicates, failures };
}

async function persistAnalyticsBlobs(accepted, event) {
  if (!accepted.length) {
    return { handled: true, accepted, duplicates: [], failures: [] };
  }
  if (process.env.LEAD_STORE === "memory") {
    return unavailablePersistenceResult(accepted);
  }
  let store;
  try {
    if (blobStoreForTests) {
      store = blobStoreForTests;
    } else {
      const cfg = resolveStorageConfig(process.env, event);
      if (!cfg.ok || cfg.backend !== "netlify-blobs") return unavailablePersistenceResult(accepted);
      store = loadLegacyNetlifyStore("confenge-analytics", process.env, event);
    }
  } catch {
    safeLog("warn", "analytics_store_skip", { reason: "store_unavailable" });
    return unavailablePersistenceResult(accepted);
  }
  const day = new Date().toISOString().slice(0, 10);
  const persisted = [];
  const duplicates = [];
  const failures = [];
  for (const analyticsEvent of accepted) {
    const eventId = String(analyticsEvent.props?.event_id || "").slice(0, 80);
    const key = eventId
      ? `events/by-id/id-${crypto.createHash("sha256").update(eventId).digest("hex")}`
      : `events/${day}/${Date.now()}-${crypto.randomBytes(8).toString("hex")}`;
    try {
      if (eventId) {
        const result = await store.set(key, JSON.stringify({ events: [analyticsEvent] }), {
          onlyIfNew: true,
          contentType: "application/json",
        });
        if (result?.modified === false) {
          duplicates.push(analyticsEvent);
          continue;
        }
      } else {
        await store.setJSON(key, { events: [analyticsEvent] });
      }
      persisted.push(analyticsEvent);
    } catch (err) {
      if (eventId && /precondition|412|if-none-match/i.test(String(err?.message || err))) {
        duplicates.push(analyticsEvent);
      } else {
        safeLog("warn", "analytics_store_skip", { reason: "write_failed" });
        // A write exception is never proof of persistence. This used to count
        // events without an event_id as accepted, so the collector could reply
        // 202 after setJSON had failed and silently lose the measurement. Keep
        // the row retryable and return the same fail-closed 503 used for an
        // identified event. (The production filesystem adapter already follows
        // this rule; this closes the legacy/preview adapter gap.)
        failures.push(analyticsEvent);
      }
    }
  }
  return { handled: true, accepted: persisted, duplicates, failures };
}

exports.handler = async (event) => {
  const originCheck = originOk(event);
  const origin = originCheck.origin;
  const headers = {
    ...corsHeaders(origin),
    "Access-Control-Allow-Headers": "Content-Type, Accept",
  };

  if (event.httpMethod === "OPTIONS") {
    return { statusCode: 204, headers, body: "" };
  }
  if (event.httpMethod === "GET") {
    const persistence = storageReadiness(process.env, {
      event,
      deep: false,
    });
    const ready = persistence.ok || !isProductionProfile();
    // Health + minimal ops count (no event payloads)
    return {
      statusCode: ready ? 200 : 503,
      headers,
      body: JSON.stringify({
        ok: ready,
        collector: "confenge-first-party",
        storage: { ok: persistence.ok, backend: persistence.backend || null, code: persistence.code || null },
        recent_buffer: recent.length,
        ts: new Date().toISOString(),
      }),
    };
  }
  if (event.httpMethod !== "POST") {
    return {
      statusCode: 405,
      headers,
      body: JSON.stringify({ ok: false, error: "method_not_allowed" }),
    };
  }
  if (!originCheck.ok) {
    safeLog("warn", "analytics_origin_denied", {});
    return {
      statusCode: 403,
      headers,
      body: JSON.stringify({ ok: false, error: "origin_denied" }),
    };
  }

  let raw = event.body || "";
  if (event.isBase64Encoded) raw = Buffer.from(raw, "base64").toString("utf8");
  if (Buffer.byteLength(raw, "utf8") > MAX_BODY) {
    return {
      statusCode: 413,
      headers,
      body: JSON.stringify({ ok: false, error: "payload_too_large" }),
    };
  }

  let payload;
  try {
    payload = JSON.parse(raw || "{}");
  } catch {
    return {
      statusCode: 400,
      headers,
      body: JSON.stringify({ ok: false, error: "invalid_json" }),
    };
  }

  const events = Array.isArray(payload.events)
    ? payload.events
    : payload.event
      ? [payload]
      : [];
  if (!events.length || events.length > MAX_EVENTS) {
    return {
      statusCode: 400,
      headers,
      body: JSON.stringify({ ok: false, error: "invalid_events" }),
    };
  }

  const ip = clientIp(event);
  const ip_hash = crypto
    .createHash("sha256")
    .update(ip + (process.env.IP_HASH_SALT || "confenge"))
    .digest("hex")
    .slice(0, 12);

  const client = clientClass(event);
  const accepted = [];
  const rejected = [];
  // Admission uses a candidate set. Durable failures must remain retryable in
  // this warm instance, so event IDs reach the live cache only after persist.
  const candidateSeenEventIds = new Set(seenEventIds);
  const batch = admitBatch(events, candidateSeenEventIds);
  for (const row of batch.rejected) {
    rejected.push({
      event: String((row && row.event) || "").slice(0, 64),
      reason: row.reason || "rejected",
    });
  }
  for (const admitted of batch.admitted) {
    const safe = {
      event: admitted.event.event,
      schema_version: admitted.event.schema_version,
      source: admitted.event.source,
      layer: admitted.event.layer,
      owner: admitted.event.owner,
      alias_from: admitted.event.alias_from,
      props: admitted.event.props,
      path: admitted.event.path,
      ts: new Date().toISOString(),
      ip_hash,
      sid: admitted.event.sid,
      client,
    };
    accepted.push(safe);

  }

  let durable = persistAnalyticsLocal(accepted, event);
  if (!durable.handled) durable = await persistAnalyticsBlobs(accepted, event);
  const finalAccepted = durable.accepted;
  for (const duplicate of durable.duplicates) {
    rejected.push({
      event: duplicate.event,
      reason: "duplicate_event_id",
    });
  }
  for (const failed of durable.failures) {
    rejected.push({
      event: failed.event,
      reason: "durable_store_unavailable",
    });
  }
  for (const row of [...finalAccepted, ...durable.duplicates]) {
    const eventId = String(row.props?.event_id || "").slice(0, 80);
    if (eventId) seenEventIds.add(eventId);
  }
  if (seenEventIds.size > MAX_SEEN_EVENT_IDS) {
    const extra = seenEventIds.size - MAX_SEEN_EVENT_IDS;
    let dropped = 0;
    for (const id of seenEventIds) {
      if (dropped >= extra) break;
      seenEventIds.delete(id);
      dropped += 1;
    }
  }
  for (const safe of finalAccepted) {
    pushRecent({
      event: safe.event,
      path: safe.path,
      ts: safe.ts,
      layer: safe.layer,
      alias_from: safe.alias_from,
      correlation_id: safe.props && safe.props.correlation_id,
      idempotency_key: safe.props && safe.props.idempotency_key,
      event_id: safe.props && safe.props.event_id,
      offer_id: safe.props && safe.props.offer_id,
      next_action_id: safe.props && safe.props.next_action_id,
    });
  }

  const durableStoreFailed = durable.failures.length > 0;
  safeLog(durableStoreFailed ? "warn" : "info", "analytics_batch", {
    count: finalAccepted.length,
    rejected: rejected.length,
    durable_store_failed: durableStoreFailed,
  });

  return {
    statusCode: durableStoreFailed ? 503 : 202,
    headers,
    body: JSON.stringify({
      ok: !durableStoreFailed,
      ...(durableStoreFailed ? { error: "durable_store_unavailable" } : {}),
      accepted: finalAccepted.length,
      rejected: rejected.length,
      rejected_events: rejected,
    }),
  };
};

// test helper
exports._recent = () => recent.slice();
exports.clientClass = clientClass;
exports._scrubProps = scrubPropsCompat;
exports._admitEvent = admitEvent;
exports._setBlobStoreForTests = (store) => {
  blobStoreForTests = store || null;
};
