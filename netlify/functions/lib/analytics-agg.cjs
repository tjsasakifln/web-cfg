/**
 * Safe analytics aggregation — no PII, no raw IP hashes in public output.
 * Consumes event batches shaped like collect.cjs accepted events.
 * Funnel layers stay distinct: never collapse page_view/session_start or
 * lead_form_success/lead_persisted, and never derive qualified_lead/pipeline.
 */

const {
  resolveCollectName,
  reconcileFunnel,
  canonicalizePath,
  UNKNOWN_SERVICE,
  acceptWarmblyObservation,
  isFixtureOrSynthetic,
  lookupDestinationServiceId,
  admitEvent,
} = require("./event-contract.cjs");

const FUNNEL_EVENTS = [
  "page_view",
  "session_start",
  "cta_view",
  "cta_click",
  "whatsapp_click",
  "lead_form_start",
  "lead_form_submit",
  "lead_form_success",
  "lead_persisted",
  "content_to_service",
  "web_vital",
];

const MONEY_ASSET_ID = "diagnostico-defesa-margem";
const MONEY_ASSET_ROUTE = "defesa-margem-diagnostico";
const MONEY_ASSET_PATH = "/ferramentas/diagnostico-defesa-margem";
const MONEY_ASSET_EVENT_NAMES = [
  "asset_view",
  "contract_analyzed",
  "cta_view",
  "cta_click",
  "lead_persisted",
];

function dayKey(iso) {
  return String(iso || new Date().toISOString()).slice(0, 10);
}

function weekKey(iso) {
  const d = new Date(iso || Date.now());
  if (Number.isNaN(d.getTime())) return "unknown";
  // ISO week
  const tmp = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()));
  const dayNum = tmp.getUTCDay() || 7;
  tmp.setUTCDate(tmp.getUTCDate() + 4 - dayNum);
  const yearStart = new Date(Date.UTC(tmp.getUTCFullYear(), 0, 1));
  const week = Math.ceil(((tmp - yearStart) / 864e5 + 1) / 7);
  return `${tmp.getUTCFullYear()}-W${String(week).padStart(2, "0")}`;
}

/**
 * Aggregate raw events into daily rollups.
 * @param {Array<{event:string,path?:string,sid?:string,ts?:string,props?:object}>} events
 */
function eventIdOf(ev) {
  return String((ev && ev.props && ev.props.event_id) || "").slice(0, 80);
}

// G04-01: destinos de intencao de um cta_click. Espelha
// data/revops/closed-loop-funnel.v1.json visitor_stage_conditions.cta_click.
const CTA_INTENT_DESTINATIONS = new Set(["form", "whatsapp", "email", "tel"]);
const CTA_LEGACY_UNCLASSIFIED = "legacy_unclassified";
function ctaDestinationType(props) {
  const value = String((props && props.destination_type) || "").trim().toLowerCase().slice(0, 40);
  return value || CTA_LEGACY_UNCLASSIFIED;
}

// Clique de contato e contato recebido ficam em colunas separadas por ativo
// comercial. Um clique no WhatsApp nunca vira contato recebido: a conversa só
// existe para a Warmbly, que a reconhece pelo protocolo CFG-WA do clique.
const CONTACT_CLICK_KIND = { whatsapp_click: "whatsapp", email_click: "email" };
function countContactByAsset(map, canonical, props) {
  const assetId = String((props && props.asset_id) || "").trim().slice(0, 80);
  if (!assetId) return;
  let kind = CONTACT_CLICK_KIND[canonical] || "";
  const destinationType = ctaDestinationType(props);
  if (canonical === "outbound_click" && destinationType === "tel") kind = "tel";
  if (canonical === "cta_click" && destinationType === "form") kind = "form";
  const received = canonical === "lead_persisted";
  if (!kind && !received) return;
  if (!map.has(assetId)) {
    map.set(assetId, {
      asset_id: assetId,
      contact_clicks: { whatsapp: 0, email: 0, tel: 0, form: 0 },
      contact_clicks_total: 0,
      contacts_received: { form: 0, whatsapp: "UNKNOWN" },
    });
  }
  const row = map.get(assetId);
  if (kind) {
    row.contact_clicks[kind] += 1;
    row.contact_clicks_total += 1;
  }
  if (received) row.contacts_received.form += 1;
}

// Entrada por origem: canal finito a partir do referrer_host do page_view.
// Só o host chega ao coletor; query, UTM e caminho do site de origem não.
// Por isso a linha distingue o canal (Google, YouTube...), nunca um vídeo ou
// uma busca específica. Sem referrer (app do YouTube, digitação, e-mail,
// política do navegador) é "unknown", não "direct" nem zero.
const ENTRY_CHANNELS = ["google", "other_search", "youtube", "social", "whatsapp", "other_referral", "unknown"];
function entryChannelOf(referrerHost) {
  const host = String(referrerHost || "").trim().toLowerCase().replace(/\.$/, "");
  if (!host) return "unknown";
  if (host === "confenge.com.br" || host.endsWith(".confenge.com.br")) return "internal";
  if (/(^|\.)google\.(com|[a-z]{2}|com\.[a-z]{2}|co\.[a-z]{2})$/.test(host) || host === "com.google.android.googlequicksearchbox") return "google";
  if (/(^|\.)(bing\.com|duckduckgo\.com|search\.yahoo\.com|yandex\.[a-z.]+|ecosia\.org|search\.brave\.com)$/.test(host)) return "other_search";
  if (/(^|\.)(youtube\.com|youtu\.be)$/.test(host)) return "youtube";
  if (/(^|\.)(whatsapp\.com|wa\.me)$/.test(host)) return "whatsapp";
  if (/(^|\.)(instagram\.com|facebook\.com|linkedin\.com|lnkd\.in|t\.co|x\.com|twitter\.com|threads\.net|tiktok\.com)$/.test(host)) return "social";
  return "other_referral";
}
function countEntryBySource(map, path, props) {
  const channel = entryChannelOf(props && props.referrer_host);
  if (channel === "internal") return;
  if (!map.has(path)) {
    const row = { path, entries: 0 };
    for (const c of ENTRY_CHANNELS) row[c] = 0;
    map.set(path, row);
  }
  const row = map.get(path);
  row.entries += 1;
  row[channel] += 1;
}

function aggregateEvents(events, opts) {
  const byDay = new Map();
  const sessions = new Map(); // day -> Set sid
  const paths = new Map(); // day -> path -> counts
  const ctas = new Map();
  const clusters = new Map();
  const journeys = new Map();
  const vitals = { lcp: [], inp: [], cls: [], ttfb: [] };
  const seenIds = new Set();
  const toolCommerce = new Map();
  const toolWorkflow = new Map();
  const contactByAsset = new Map();
  const entriesBySource = new Map();

  for (const ev of events || []) {
    const eid = eventIdOf(ev);
    if (eid) {
      if (seenIds.has(eid)) continue;
      seenIds.add(eid);
    }
    const rawName = String(ev.event || "");
    const name = resolveCollectName(rawName) || "";
    if (!name) continue;
    const day = dayKey(ev.ts);
    const path = String(ev.path || ev.props?.page_path || "/").slice(0, 180);
    const sid = String(ev.sid || "").slice(0, 32);
    const props = ev.props || {};
    if (name === "tool_workflow_step") {
      const admitted = admitEvent(ev);
      if (!admitted.ok) continue;
      const { tool_id, step, entry, device, format, input, size_band, duration_band, failure_reason } = admitted.event.props;
      const key = [day, tool_id, step, entry, device, format, input, size_band, duration_band, failure_reason].join("|");
      if (!toolWorkflow.has(key)) {
        toolWorkflow.set(key, { day, tool_id, step, entry, device, format, input, size_band, duration_band, ...(failure_reason ? { failure_reason } : {}), count: 0 });
      }
      toolWorkflow.get(key).count += 1;
    }
    if (name === "tool_commerce_step") {
      const admitted = admitEvent(ev);
      if (admitted.ok) {
        const dimensions = admitted.event.props;
        const key = `${day}|${dimensions.tool_id}`;
        if (!toolCommerce.has(key)) toolCommerce.set(key, { day, tool_id: dimensions.tool_id, steps: {} });
        const row = toolCommerce.get(key);
        row.steps[dimensions.step] = (row.steps[dimensions.step] || 0) + 1;
        if (dimensions.step === "export_failed" && dimensions.failure_reason) {
          row.failure_reasons ||= {};
          row.failure_reasons[dimensions.failure_reason] = (row.failure_reasons[dimensions.failure_reason] || 0) + 1;
        }
      }
    }

    if (!byDay.has(day)) {
      byDay.set(day, {
        day,
        events: 0,
        by_event: {},
        unique_sessions: 0,
        page_views: 0,
        cta_clicks: 0,
        cta_clicks_legacy_unclassified: 0,
        cta_nav_clicks: 0,
        whatsapp_clicks: 0,
        form_starts: 0,
        form_success: 0,
        content_to_service: 0,
      });
    }
    const dayRow = byDay.get(day);
    dayRow.events += 1;
    dayRow.by_event[name] = (dayRow.by_event[name] || 0) + 1;

    if (sid) {
      if (!sessions.has(day)) sessions.set(day, new Set());
      sessions.get(day).add(sid);
    }

    if (!paths.has(day)) paths.set(day, new Map());
    const pm = paths.get(day);
    if (!pm.has(path)) {
      pm.set(path, {
        path,
        page_view: 0,
        cta_click: 0,
        cta_click_legacy_unclassified: 0,
        cta_nav_click: 0,
        whatsapp_click: 0,
        form_start: 0,
        form_success: 0,
        content_to_service: 0,
      });
    }
    const pr = pm.get(path);

    const canonical = name;
    if (canonical === "page_view") {
      dayRow.page_views += 1;
      pr.page_view += 1;
      countEntryBySource(entriesBySource, path, props);
    }
    if (canonical === "cta_click") {
      // G04-01: cta_clicks/cta_click contam so intencao (form, whatsapp, email,
      // tel). route/anchor/external e navegacao e vai para cta_nav_clicks.
      // Sem destination_type e legado nao classificado: conta como intencao
      // (serie historica) e a chave de cta_totals o rotula.
      const destinationType = ctaDestinationType(props);
      if (destinationType === CTA_LEGACY_UNCLASSIFIED || CTA_INTENT_DESTINATIONS.has(destinationType)) {
        dayRow.cta_clicks += 1;
        pr.cta_click += 1;
        if (destinationType === CTA_LEGACY_UNCLASSIFIED) {
          dayRow.cta_clicks_legacy_unclassified += 1;
          pr.cta_click_legacy_unclassified += 1;
        }
      } else {
        dayRow.cta_nav_clicks += 1;
        pr.cta_nav_click += 1;
      }
      // G04-06: o emissor envia cta_position (nunca `position`); a chave inclui a
      // rota para nao fundir seis pilares num unico balde pillar_hero, e o
      // destino para nao fundir o header de navegacao (cta_id herdado do body)
      // com o CTA de captura da mesma rota.
      const cta = String(props.cta_id || props.cta_position || props.position || "unknown").slice(0, 80);
      const ctaKey = `${String(path || "").slice(0, 120)}|${cta}|${destinationType}`;
      ctas.set(ctaKey, (ctas.get(ctaKey) || 0) + 1);
    }
    // cta_click ja foi contado acima (intencao ou navegacao): nao dobrar na rota do ativo.
    if (canonical !== "cta_click" && MONEY_ASSET_EVENT_NAMES.includes(canonical) && isMoneyAssetEvent(ev)) {
      pr[canonical] = (pr[canonical] || 0) + 1;
    }
    if (canonical === "whatsapp_click") {
      dayRow.whatsapp_clicks += 1;
      pr.whatsapp_click += 1;
    }
    if (canonical === "lead_form_start") {
      dayRow.form_starts += 1;
      pr.form_start += 1;
    }
    if (canonical === "lead_persisted") {
      dayRow.form_success += 1;
      pr.form_success += 1;
    }
    if (canonical === "content_to_service") {
      dayRow.content_to_service += 1;
      pr.content_to_service += 1;
    }
    countContactByAsset(contactByAsset, canonical, props);

    const cluster = String(props.cluster || props.content_cluster || "").slice(0, 80);
    if (cluster) clusters.set(cluster, (clusters.get(cluster) || 0) + 1);
    const journey = String(props.jornada || props.journey || "").slice(0, 40);
    if (journey) journeys.set(journey, (journeys.get(journey) || 0) + 1);

    if (name === "web_vital") {
      const metric = String(props.metric || props.name || "").toLowerCase();
      const value = Number(props.value);
      if (Number.isFinite(value) && vitals[metric]) vitals[metric].push(value);
    }
  }

  for (const [day, set] of sessions) {
    const row = byDay.get(day);
    if (row) row.unique_sessions = set.size;
  }

  const daily = [...byDay.values()].sort((a, b) => a.day.localeCompare(b.day));
  const funnel_by_path = [];
  for (const [day, pm] of paths) {
    for (const row of pm.values()) {
      funnel_by_path.push({ day, ...row });
    }
  }

  const warmbly = opts && opts.warmbly;
  return {
    generated_at: new Date().toISOString(),
    daily,
    funnel_by_path: funnel_by_path.sort((a, b) => b.page_view - a.page_view).slice(0, 500),
    cta_totals: Object.fromEntries([...ctas.entries()].sort((a, b) => b[1] - a[1]).slice(0, 50)),
    cluster_totals: Object.fromEntries([...clusters.entries()].sort((a, b) => b[1] - a[1]).slice(0, 50)),
    journey_totals: Object.fromEntries(journeys),
    tool_commerce: {
      measurement: "observed_steps_not_revenue",
      rows: [...toolCommerce.values()].sort((a, b) => a.day.localeCompare(b.day) || a.tool_id.localeCompare(b.tool_id)),
    },
    tool_workflow: {
      measurement: "observed_attempt_steps_not_unique_people",
      rows: [...toolWorkflow.values()].sort((a, b) => a.day.localeCompare(b.day) || a.tool_id.localeCompare(b.tool_id)),
    },
    web_vitals: summarizeVitals(vitals),
    contact_by_asset: {
      measurement: "contact_click_is_not_contact_received",
      note:
        "contact_clicks conta a intenção (clique em WhatsApp, e-mail, telefone ou formulário). contacts_received.form conta só lead_persisted. A conversa de WhatsApp recebida é observada pela Warmbly com o protocolo CFG-WA do clique e fica UNKNOWN aqui.",
      rows: [...contactByAsset.values()].sort((a, b) => b.contact_clicks_total - a.contact_clicks_total || a.asset_id.localeCompare(b.asset_id)),
    },
    entries_by_source: {
      measurement: "page_view_with_external_or_missing_referrer_by_channel",
      note:
        "Entradas por página e canal, pelo host de origem do page_view. Distingue o canal, não o vídeo nem a busca. unknown reúne app sem referrer, acesso direto e navegador que omite a origem; não é zero do canal. Navegação interna fica fora.",
      channels: ENTRY_CHANNELS,
      rows: [...entriesBySource.values()].sort((a, b) => b.entries - a.entries || a.path.localeCompare(b.path)).slice(0, 500),
    },
    origin_destination: buildOriginDestinationMatrix(events),
    funnel_layers: buildFunnelLayers(events, warmbly),
    attribution_note:
      "Search Console queries are aggregate; never join a single GSC query to an individual lead. Attribution is first/last touch path cohort only. Missing series stay UNKNOWN, never numeric zero.",
    funnel: reconcileFunnel({ events, warmbly }),
  };
}

function seriesOrUnknown(present, count) {
  if (!present) return "UNKNOWN";
  return count;
}

function buildOriginDestinationMatrix(events) {
  const days = new Map();
  const seenIds = new Set();
  for (const ev of events || []) {
    const eid = eventIdOf(ev);
    if (eid) {
      if (seenIds.has(eid)) continue;
      seenIds.add(eid);
    }
    const name = resolveCollectName(String((ev && ev.event) || "")) || "";
    if (!name) continue;
    const day = dayKey(ev.ts);
    if (!days.has(day)) {
      days.set(day, {
        day,
        views: new Map(),
        views_present: new Set(),
        engagement: new Map(),
        engagement_present: new Set(),
        cells: new Map(),
      });
    }
    const row = days.get(day);
    const origin = canonicalizePath(
      (ev.props && ev.props.source_path) || ev.path || (ev.props && ev.props.page_path) || "",
    );
    if (name === "page_view" || name === "service_page_view" || name === "editorial_page_view"
      || name === "asset_view" || name === "answer_view" || name === "tool_view") {
      if (origin) {
        row.views_present.add(origin);
        row.views.set(origin, (row.views.get(origin) || 0) + 1);
      }
    }
    if (name === "cta_click" || name === "cta_view" || name === "scroll_depth"
      || name === "content_to_service" || name === "whatsapp_click" || name === "email_click"
      || name === "outbound_click" || name === "tool_start") {
      if (origin) {
        row.engagement_present.add(origin);
        row.engagement.set(origin, (row.engagement.get(origin) || 0) + 1);
      }
    }
    if (name !== "content_to_service") continue;
    const props = ev.props || {};
    const sourcePath = canonicalizePath(props.source_path || ev.path || "") || origin;
    const destPath = canonicalizePath(props.destination_path || "");
    const destId = props.destination_service_id
      || lookupDestinationServiceId(destPath)
      || UNKNOWN_SERVICE;
    const key = `${sourcePath}|${destPath}|${destId}`;
    if (!row.cells.has(key)) {
      row.cells.set(key, {
        source_path: sourcePath,
        source_asset_id: String(props.source_asset_id || props.asset_id || "").slice(0, 80) || null,
        source_asset_family: String(props.source_asset_family || props.asset_family || "").slice(0, 80) || null,
        destination_path: destPath || null,
        destination_service_id: destId,
        count: 0,
      });
    }
    row.cells.get(key).count += 1;
  }

  const by_day = [];
  for (const row of [...days.values()].sort((a, b) => a.day.localeCompare(b.day))) {
    const cells = [];
    let known = 0;
    let unknown = 0;
    for (const cell of row.cells.values()) {
      const viewDenom = seriesOrUnknown(row.views_present.has(cell.source_path), row.views.get(cell.source_path) || 0);
      const engDenom = seriesOrUnknown(
        row.engagement_present.has(cell.source_path),
        row.engagement.get(cell.source_path) || 0,
      );
      const rate = typeof viewDenom === "number" && viewDenom > 0
        ? Math.round((cell.count / viewDenom) * 10000) / 10000
        : "UNKNOWN";
      if (cell.destination_service_id === UNKNOWN_SERVICE || !cell.destination_path) unknown += cell.count;
      else known += cell.count;
      cells.push({
        ...cell,
        rate,
        view_denominator: viewDenom,
        engagement_denominator: engDenom,
      });
    }
    const total = known + unknown;
    by_day.push({
      day: row.day,
      cells: cells.sort((a, b) => b.count - a.count),
      coverage: total
        ? { known, unknown, ratio: Math.round((known / total) * 10000) / 10000 }
        : { known: "UNKNOWN", unknown: "UNKNOWN", ratio: "UNKNOWN" },
      unknown: total ? { destination_service_id: unknown } : { destination_service_id: "UNKNOWN" },
    });
  }

  return {
    by_day,
    missing_day: "UNKNOWN",
    note: "Days or origin series not present in the batch are absent, not zero. UNKNOWN_SERVICE is fail-closed.",
  };
}

function observedWonLost(warmbly) {
  const unknown = {
    count: "UNKNOWN",
    won: "UNKNOWN",
    lost: "UNKNOWN",
    source: "warmbly",
    derived: false,
  };
  if (!warmbly || typeof warmbly !== "object" || Array.isArray(warmbly)) return unknown;
  if (isFixtureOrSynthetic(warmbly)) return { ...unknown, reason: "fixture_or_synthetic" };
  const owner = String(warmbly.owner || "warmbly").toLowerCase();
  if (owner !== "warmbly") return { ...unknown, reason: "wrong_owner" };
  const hasWon = Object.prototype.hasOwnProperty.call(warmbly, "won");
  const hasLost = Object.prototype.hasOwnProperty.call(warmbly, "lost");
  const hasCombined = Object.prototype.hasOwnProperty.call(warmbly, "won_lost");
  if (!hasWon && !hasLost && !hasCombined) return unknown;
  const won = hasWon ? warmbly.won : "UNKNOWN";
  const lost = hasLost ? warmbly.lost : "UNKNOWN";
  let count = "UNKNOWN";
  if (hasCombined) count = warmbly.won_lost;
  else if (Number.isFinite(Number(won)) && Number.isFinite(Number(lost))) count = Number(won) + Number(lost);
  return { count, won, lost, source: "warmbly", derived: false };
}

function buildFunnelLayers(events, warmbly) {
  const seenIds = new Set();
  let transitionPresent = false;
  let leadPresent = false;
  let transition = 0;
  let lead = 0;
  for (const ev of events || []) {
    const eid = eventIdOf(ev);
    if (eid) {
      if (seenIds.has(eid)) continue;
      seenIds.add(eid);
    }
    const name = resolveCollectName(String((ev && ev.event) || "")) || "";
    if (name === "content_to_service") {
      transitionPresent = true;
      transition += 1;
    }
    if (name === "lead_persisted") {
      leadPresent = true;
      lead += 1;
    }
  }
  const observation = acceptWarmblyObservation(warmbly || {});
  return {
    transition: {
      count: seriesOrUnknown(transitionPresent, transition),
      source: "content_to_service",
      derived: false,
    },
    lead: {
      count: seriesOrUnknown(leadPresent, lead),
      source: "lead_persisted",
      derived: false,
    },
    qualified: {
      count: observation.accepted && observation.qualified_lead !== "UNKNOWN"
        ? observation.qualified_lead
        : "UNKNOWN",
      source: "warmbly",
      derived: false,
    },
    pipeline: {
      count: observation.accepted && observation.pipeline !== "UNKNOWN"
        ? observation.pipeline
        : "UNKNOWN",
      source: "warmbly",
      derived: false,
    },
    won_lost: observedWonLost(warmbly),
  };
}

function summarizeVitals(vitals) {
  const out = {};
  for (const [k, arr] of Object.entries(vitals)) {
    if (!arr.length) {
      out[k] = { n: 0, p75: null, avg: null };
      continue;
    }
    const sorted = arr.slice().sort((a, b) => a - b);
    const p75 = sorted[Math.min(sorted.length - 1, Math.floor(sorted.length * 0.75))];
    const avg = arr.reduce((s, v) => s + v, 0) / arr.length;
    out[k] = {
      n: arr.length,
      p75: Math.round(p75 * 1000) / 1000,
      avg: Math.round(avg * 1000) / 1000,
    };
  }
  return out;
}

function permittedLeadKey(lead) {
  if (!lead || typeof lead !== "object") return null;
  const sid = lead.session_id || lead.sid;
  if (sid) return { type: "sid", value: String(sid) };
  const corr = lead.correlation_id;
  if (corr) return { type: "correlation_id", value: String(corr) };
  return null;
}

function eventsForLead(lead, bySid, byCorr) {
  const key = permittedLeadKey(lead);
  if (!key) return [];
  if (key.type === "sid") return bySid.get(key.value) || [];
  return byCorr.get(key.value) || [];
}

function transitionFromEvents(evs) {
  const hits = [];
  for (const e of evs || []) {
    const name = resolveCollectName(String(e.event || "")) || e.event;
    if (name !== "content_to_service") continue;
    const props = e.props || {};
    hits.push({
      destination_path: canonicalizePath(props.destination_path || "") || null,
      destination_service_id: props.destination_service_id || lookupDestinationServiceId(props.destination_path) || UNKNOWN_SERVICE,
      source_path: canonicalizePath(props.source_path || e.path || "") || null,
    });
  }
  return hits[hits.length - 1] || null;
}

function reconcileLeadDestination(lead, evs) {
  const transition = transitionFromEvents(evs);
  const leadDestPath = canonicalizePath(lead && lead.destination_path) || null;
  const leadDestId = (lead && lead.destination_service_id) || null;
  const leadHasDest = !!(leadDestPath || leadDestId);
  if (transition && leadHasDest) {
    const samePath = !leadDestPath || leadDestPath === transition.destination_path;
    const sameId = !leadDestId || leadDestId === transition.destination_service_id;
    if (samePath && sameId) {
      return {
        destination_path: transition.destination_path,
        destination_service_id: transition.destination_service_id,
        discrepancy: null,
      };
    }
    return {
      destination_path: "UNKNOWN",
      destination_service_id: UNKNOWN_SERVICE,
      discrepancy: "event_lead_mismatch",
    };
  }
  if (transition && !leadHasDest) {
    return {
      destination_path: "UNKNOWN",
      destination_service_id: UNKNOWN_SERVICE,
      discrepancy: "lead_missing_destination",
    };
  }
  if (!transition && leadHasDest) {
    return {
      destination_path: "UNKNOWN",
      destination_service_id: UNKNOWN_SERVICE,
      discrepancy: "event_missing_transition",
    };
  }
  return {
    destination_path: "UNKNOWN",
    destination_service_id: UNKNOWN_SERVICE,
    discrepancy: "UNKNOWN",
  };
}

/**
 * First/last touch path attribution for leads using session/correlation IDs.
 * Never joins a GSC/query string to a person or lead. Cohort-level only (no PII).
 */
function attributeLeads(leads, events) {
  const bySid = new Map();
  const byCorr = new Map();
  for (const ev of events || []) {
    const sid = String(ev.sid || "");
    if (sid) {
      if (!bySid.has(sid)) bySid.set(sid, []);
      bySid.get(sid).push(ev);
    }
    const corr = ev.props && ev.props.correlation_id;
    if (corr) {
      const c = String(corr);
      if (!byCorr.has(c)) byCorr.set(c, []);
      byCorr.get(c).push(ev);
    }
  }
  for (const arr of bySid.values()) {
    arr.sort((a, b) => String(a.ts).localeCompare(String(b.ts)));
  }
  for (const arr of byCorr.values()) {
    arr.sort((a, b) => String(a.ts).localeCompare(String(b.ts)));
  }

  const rows = [];
  for (const lead of leads || []) {
    const landing = lead.landing_page || null;
    const evs = eventsForLead(lead, bySid, byCorr);
    const first = evs.find((e) => e.event === "page_view") || evs[0];
    const last = [...evs].reverse().find((e) => e.event === "page_view") || evs[evs.length - 1];
    const assisted = [];
    const seenAssist = new Set();
    for (const e of evs) {
      const name = resolveCollectName(String(e.event || "")) || e.event;
      if (name === "page_view") {
        const path = e.path;
        const key = `view:${path}`;
        if (path && !seenAssist.has(key)) {
          seenAssist.add(key);
          assisted.push({ path, role: "view" });
        }
      }
      if (name === "content_to_service") {
        const props = e.props || {};
        const origin = canonicalizePath(props.source_path || e.path || "");
        const dest = canonicalizePath(props.destination_path || "") || null;
        const service = props.destination_service_id || lookupDestinationServiceId(dest) || UNKNOWN_SERVICE;
        const key = `t:${origin}->${dest}`;
        if (!seenAssist.has(key)) {
          seenAssist.add(key);
          assisted.push({
            path: origin,
            destination_path: dest,
            destination_service_id: service,
            role: "transition",
          });
        }
      }
    }
    const dest = reconcileLeadDestination(lead, evs);

    let first_to_lead_hours = null;
    if (first?.ts && lead.received_at) {
      first_to_lead_hours =
        Math.round(((Date.parse(lead.received_at) - Date.parse(first.ts)) / 36e5) * 10) / 10;
    }
    let lead_to_proposal_hours = null;
    const propHist = (lead.stage_history || []).find((h) => h.to === "proposal");
    if (propHist?.at && lead.received_at) {
      lead_to_proposal_hours =
        Math.round(((Date.parse(propHist.at) - Date.parse(lead.received_at)) / 36e5) * 10) / 10;
    }
    let proposal_to_contract_hours = null;
    const wonHist = (lead.stage_history || []).find((h) => h.to === "won");
    if (wonHist?.at && propHist?.at) {
      proposal_to_contract_hours =
        Math.round(((Date.parse(wonHist.at) - Date.parse(propHist.at)) / 36e5) * 10) / 10;
    }

    rows.push({
      lead_id: lead.lead_id,
      first_touch_path: canonicalizePath(first?.path || landing || "") || landing,
      last_touch_path: canonicalizePath(last?.path || landing || "") || landing,
      assisted_paths: assisted.slice(0, 20),
      destination_path: dest.destination_path,
      destination_service_id: dest.destination_service_id,
      discrepancy: dest.discrepancy,
      commercial_stage: lead.commercial_stage || lead.status,
      first_to_lead_hours,
      lead_to_proposal_hours,
      proposal_to_contract_hours,
      content_cluster: lead.content_cluster || null,
      jornada: lead.jornada || null,
    });
  }
  return rows;
}

function isMoneyAssetEvent(ev) {
  const props = (ev && ev.props) || {};
  const asset = String(props.asset_id || "");
  const route = String(props.route_family || "");
  const path = String((ev && ev.path) || props.page_path || "");
  return (
    asset === MONEY_ASSET_ID ||
    route === MONEY_ASSET_ROUTE ||
    path.includes(MONEY_ASSET_PATH)
  );
}

function isMoneyAssetLead(lead) {
  if (!lead || typeof lead !== "object") return false;
  const landing = String(lead.landing_page || lead.origem || "");
  return (
    lead.asset_id === MONEY_ASSET_ID ||
    lead.route_family === MONEY_ASSET_ROUTE ||
    landing.includes(MONEY_ASSET_PATH)
  );
}

/**
 * Operational chain for Diagnóstico de Defesa de Margem.
 * Event counts from collect; handoff counts from persisted leads.
 * Never includes nome/email/telefone/mensagem.
 */
function summarizeMoneyAssetLoop(events, leads) {
  const event_counters = {
    asset_view: 0,
    contract_analyzed: 0,
    cta_view: 0,
    cta_click: 0,
    lead_persisted: 0,
  };
  for (const ev of events || []) {
    const name = resolveCollectName(String((ev && ev.event) || "")) || "";
    if (!(name in event_counters)) continue;
    if (isMoneyAssetEvent(ev)) event_counters[name] += 1;
  }

  const handoff = {
    delivered: 0,
    blocked: 0,
    pending: 0,
    retryable: 0,
    skipped: 0,
    dead: 0,
  };
  let persisted = 0;
  for (const lead of leads || []) {
    if (!isMoneyAssetLead(lead)) continue;
    persisted += 1;
    const status = String((lead.handoff && lead.handoff.status) || "").toUpperCase();
    if (status === "DELIVERED") handoff.delivered += 1;
    else if (status === "BLOCKED") handoff.blocked += 1;
    else if (status === "PENDING") handoff.pending += 1;
    else if (status === "RETRYABLE") handoff.retryable += 1;
    else if (status === "SKIPPED") handoff.skipped += 1;
    else if (status === "DEAD") handoff.dead += 1;
  }

  return {
    asset_id: MONEY_ASSET_ID,
    route_family: MONEY_ASSET_ROUTE,
    events: {
      ...event_counters,
      // Compatibility key: same persist count, not a second denominator.
      lead_created: event_counters.lead_persisted,
    },
    lead_created_persisted: persisted,
    handoff,
  };
}

function serviceKeyForContact(lead) {
  const raw = String(
    (lead && (lead.estagio || lead.jornada || lead.deliverable_id)) || "",
  ).trim();
  return raw || "UNKNOWN";
}

function originKeyForContact(lead) {
  const path = canonicalizePath(
    (lead && (lead.origem || lead.origin_url || lead.landing_url || lead.landing_page)) || "",
  );
  return path || "UNKNOWN";
}

function isPersistedContact(lead) {
  if (!lead || !lead.lead_id) return false;
  const status = String(lead.status || "").toLowerCase();
  return !status || status.startsWith("persist") || status === "received";
}

/**
 * Minimal ops query: persisted commercial contacts by requested service and
 * first-touch origin. Missing series are omitted / UNKNOWN — never numeric zero
 * for a service or origin that did not appear. QA/synthetic stay out.
 */
function countPersistedContactsByServiceOrigin(leads) {
  const { filterCommercialLeads } = require("./record-kind.cjs");
  const commercial = filterCommercialLeads(leads);
  const persisted = commercial.filter(isPersistedContact);

  if (!persisted.length) {
    return {
      persisted_count: "UNKNOWN",
      by_service: { UNKNOWN: "UNKNOWN" },
      by_origin: { UNKNOWN: "UNKNOWN" },
      by_pair: { "UNKNOWN|UNKNOWN": "UNKNOWN" },
      unknown_service: "UNKNOWN",
      unknown_origin: "UNKNOWN",
      note: "No persisted commercial contacts in this batch. Missing series are UNKNOWN, never numeric zero.",
    };
  }

  const by_service = {};
  const by_origin = {};
  const by_pair = {};
  let unknown_service = 0;
  let unknown_origin = 0;
  for (const lead of persisted) {
    const service = serviceKeyForContact(lead);
    const origin = originKeyForContact(lead);
    if (service === "UNKNOWN") unknown_service += 1;
    if (origin === "UNKNOWN") unknown_origin += 1;
    by_service[service] = (by_service[service] || 0) + 1;
    by_origin[origin] = (by_origin[origin] || 0) + 1;
    const pair = `${service}|${origin}`;
    by_pair[pair] = (by_pair[pair] || 0) + 1;
  }

  return {
    persisted_count: persisted.length,
    by_service,
    by_origin,
    by_pair,
    unknown_service,
    unknown_origin,
    note: "Durably persisted commercial contacts. Series not present are omitted, not zero. Rows without service or origin use UNKNOWN.",
  };
}

module.exports = {
  FUNNEL_EVENTS,
  MONEY_ASSET_ID,
  MONEY_ASSET_ROUTE,
  MONEY_ASSET_EVENT_NAMES,
  dayKey,
  weekKey,
  aggregateEvents,
  CTA_INTENT_DESTINATIONS,
  CTA_LEGACY_UNCLASSIFIED,
  attributeLeads,
  entryChannelOf,
  buildOriginDestinationMatrix,
  buildFunnelLayers,
  reconcileLeadDestination,
  summarizeVitals,
  isMoneyAssetEvent,
  isMoneyAssetLead,
  summarizeMoneyAssetLoop,
  countPersistedContactsByServiceOrigin,
  serviceKeyForContact,
  originKeyForContact,
};
