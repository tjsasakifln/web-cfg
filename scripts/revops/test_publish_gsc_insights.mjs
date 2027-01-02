#!/usr/bin/env node
import fs from "fs";
import { createRequire } from "module";
import os from "os";
import path from "path";
import {
  contentHash,
  publish,
  restoreHistory,
  rollback,
  validateProducerHistory,
  validatePublishable,
  validateSyncProvenance,
} from "./publish_gsc_insights.mjs";

const require = createRequire(import.meta.url);
const { historyHash, observationHash, validateHistoryState } = require("../../netlify/functions/lib/gsc-history.cjs");
const {
  persistPrivateGscSnapshot,
  readPrivateGscHistory,
  readPrivateGscSnapshot,
} = require("../../netlify/functions/lib/gsc-private-snapshot.cjs");

class MemorySystemStore {
  constructor() {
    this.records = new Map();
  }
  async getSystemRecord(id) {
    return structuredClone(this.records.get(id) || null);
  }
  async putSystemRecord(id, value, { onlyIfNew = false } = {}) {
    if (onlyIfNew && this.records.has(id)) {
      const error = new Error("already_exists");
      error.code = "ALREADY_EXISTS";
      error.existing = structuredClone(this.records.get(id));
      throw error;
    }
    this.records.set(id, structuredClone(value));
    return value;
  }
}

let failed = 0;
function check(name, condition, detail = "") {
  console.log(condition ? "PASS" : "FAIL", name, detail);
  if (!condition) failed += 1;
}

const now = new Date();
const insights = {
  source: "search_analytics_api",
  as_of: now.toISOString().slice(0, 10),
  generated_at: now.toISOString().replace(/\.(\d{3})Z$/, ".$1000+00:00"),
  ready_for_product_decisions: true,
  synthetic: false,
  fixture: false,
  live_baseline_invented: false,
  query_text_redacted: true,
  raw_query_rows_in_git: false,
  "11_emerging_terms": [],
  analyses: [{ query_hash: "sha256:abc123", clicks: 2 }],
};
const asOf = insights.as_of;
const observations = [0, 1, 2].map((offset) => {
  const observation = {
    source: "search_analytics_api",
    synthetic: false,
    complete: true,
    as_of: new Date(Date.parse(`${asOf}T00:00:00Z`) - (2 - offset) * 864e5).toISOString().slice(0, 10),
    start: new Date(Date.parse(`${asOf}T00:00:00Z`) - (29 - offset) * 864e5).toISOString().slice(0, 10),
    end: new Date(Date.parse(`${asOf}T00:00:00Z`) - (2 - offset) * 864e5).toISOString().slice(0, 10),
    observed_dates: Array.from({ length: 28 }, (_, day) =>
      new Date(Date.parse(`${asOf}T00:00:00Z`) - (29 - offset - day) * 864e5).toISOString().slice(0, 10)
    ),
    reprocessed_dates: Array.from({ length: 3 }, (_, day) =>
      new Date(Date.parse(`${asOf}T00:00:00Z`) - (4 - offset - day) * 864e5).toISOString().slice(0, 10)
    ),
    snapshot_sha256: String(offset + 1).repeat(64),
    observed_at: new Date(now.getTime() - (2 - offset) * 864e5)
      .toISOString()
      .replace(/\.(\d{3})Z$/, ".$1000+00:00"),
    run_id: `run-${offset + 1}`,
  };
  observation.observation_id = observationHash(observation);
  return observation;
});
const observedDates = [...new Set(observations.flatMap((observation) => observation.observed_dates))]
  .filter((day) => day <= asOf)
  .slice(-28);
let history = {
  schema: "confenge_private_gsc_history_v1",
  contract_version: "gsc-readiness/v2",
  window_days: 28,
  minimum_distinct_as_of: 3,
  max_as_of_lag_days: 14,
  created_at: observations[0].observed_at,
  updated_at: observations[2].observed_at,
  parent_state_sha256: null,
  observations,
  last_attempt: {
    attempted_at: observations[2].observed_at,
    run_id: "run-3",
    outcome: "OBSERVATION_MERGED",
    as_of: asOf,
    snapshot_sha256: observations[2].snapshot_sha256,
    reason_codes: [],
  },
  last_known_good: {
    observation_id: observations[2].observation_id,
    snapshot_sha256: observations[2].snapshot_sha256,
    as_of: asOf,
    observed_at: observations[2].observed_at,
  },
  readiness: {
    ready_for_product_decisions: true,
    status: "READY",
    access_mode: "READ_WRITE",
    reason_codes: [],
    window_start: observedDates[0],
    window_end: asOf,
    observed_dates: observedDates,
    missing_dates: [],
    distinct_as_of: 3,
    freshness_as_of: asOf,
  },
};
history.state_sha256 = historyHash(history);
insights.readiness_contract_version = "gsc-readiness/v2";
insights.history_state_sha256 = history.state_sha256;
insights.snapshot_sha256 = history.last_known_good.snapshot_sha256;
check("history_contract_valid", validateHistoryState(history).ok);

check("publishable_redacted_snapshot", validatePublishable(insights).as_of === insights.as_of);
const producerShapedInsights = {
  ...insights,
  counts: {
    returned_rows: 65,
    branded_rows: 4,
    nonbranded_rows: 61,
  },
  analyses: {
    "3_commercial_demand_without_page_join": [
      { query_hash: "sha256:abc123", impressions: 2 },
    ],
    legacy_entity_demand_still_ranking: [],
  },
};
check(
  "producer_shaped_redacted_snapshot_publishable",
  validatePublishable(producerShapedInsights).as_of === producerShapedInsights.as_of,
);
try {
  validatePublishable({ ...insights, counts: { queries: 65 } });
  check("ambiguous_aggregate_query_key_rejected", false);
} catch (error) {
  check(
    "ambiguous_aggregate_query_key_rejected",
    error.message === "gsc_insights_sensitive_field",
    error.message,
  );
}
const syncState = {
  schema_version: "gsc-sync-state/v1",
  manifest_schema_version: "gsc_snapshot_manifest_v1",
  source: "search_analytics_api",
  synthetic: false,
  fixture: false,
  live_baseline_invented: false,
  truncated: false,
  ready_for_product_decisions: true,
  as_of: insights.as_of,
  last_sync_at: insights.generated_at,
  promote_insights: true,
  history_state_sha256: history.state_sha256,
  manifest_sha256: history.last_known_good.snapshot_sha256,
};
check("current_sync_provenance", validateSyncProvenance(insights, syncState, history));
const repeatedSyncAt = new Date(now.getTime() + 60_000).toISOString();
const repeatedAttemptAt = new Date(now.getTime() + 60_002).toISOString();
const repeatedHistory = structuredClone(history);
repeatedHistory.last_attempt = {
  ...repeatedHistory.last_attempt,
  attempted_at: repeatedAttemptAt,
  outcome: "SNAPSHOT_REPEATED",
  reason_codes: ["snapshot_repeated"],
};
check(
  "repeated_snapshot_accepts_existing_observation",
  validateProducerHistory({ ...syncState, last_sync_at: repeatedSyncAt }, repeatedHistory).hasProducerSnapshot,
);
try {
  validateProducerHistory(
    { ...syncState, last_sync_at: new Date(now.getTime() + 120_000).toISOString() },
    repeatedHistory,
  );
  check("repeated_snapshot_requires_latest_attempt_time", false);
} catch (error) {
  check(
    "repeated_snapshot_requires_latest_attempt_time",
    error.message === "gsc_sync_producer_history_mismatch",
    error.message,
  );
}
for (const [name, patch] of [
  ["fixture_snapshot_rejected", { fixture: true }],
  ["invented_baseline_rejected", { live_baseline_invented: true }],
]) {
  try {
    validatePublishable({ ...insights, ...patch });
    check(name, false);
  } catch (error) {
    check(name, error.message === "gsc_insights_not_product_ready", error.message);
  }
}
try {
  validateSyncProvenance(insights, { ...syncState, fixture: true }, history);
  check("fixture_sync_provenance_rejected", false);
} catch (error) {
  check("fixture_sync_provenance_rejected", error.message === "gsc_insights_sync_provenance_invalid", error.message);
}
try {
  validatePublishable({ ...insights, query: "private raw query" });
  check("raw_query_rejected", false);
} catch (error) {
  check("raw_query_rejected", error.message === "gsc_insights_sensitive_field", error.message);
}
try {
  validatePublishable({ ...insights, analyses: [{ search_term: "private nested term" }] });
  check("nested_raw_search_term_rejected", false);
} catch (error) {
  check("nested_raw_search_term_rejected", error.message === "gsc_insights_sensitive_field", error.message);
}
try {
  validatePublishable({ ...insights, analyses: [{ note: "contact me at private@example.com" }] });
  check("email_like_value_rejected", false);
} catch (error) {
  check("email_like_value_rejected", error.message === "gsc_insights_sensitive_field", error.message);
}
try {
  validatePublishable({ ...insights, analyses: [{ contactPhoneNumber: "redacted" }] });
  check("dynamic_pii_key_rejected", false);
} catch (error) {
  check("dynamic_pii_key_rejected", error.message === "gsc_insights_sensitive_field", error.message);
}
try {
  validatePublishable({ ...insights, analyses: [{ note: "+55 (48) 99999-0000" }] });
  check("phone_like_value_rejected", false);
} catch (error) {
  check("phone_like_value_rejected", error.message === "gsc_insights_sensitive_field", error.message);
}
// 2026-12-30: this real article id holds twelve digits in a row and blocked
// the daily publication on 29 and 30 December.
const newsRoute = "https://confenge.com.br/noticias/contratos-publicos/";
for (const page of [
  `${newsRoute}estudos-e-modelagem-de-projetos-de-parceria-em-sao-paulo-a35d567928507741/`,
  "/noticias/contratos-publicos/obra-em-sao-paulo-1234567890123456/",
]) {
  let accepted = true;
  try { validatePublishable({ ...insights, analyses: [{ page }] }); } catch { accepted = false; }
  check(`generated_news_id_accepted ${page.slice(-18)}`, accepted);
}
for (const page of [
  `${newsRoute}ligue-48999990000-a35d567928507741/`,
  `${newsRoute}ligue-48999990000/`,
  "https://confenge.com.br/contato/obra-a35d567928507741/",
  "https://example.com/noticias/contratos-publicos/obra-a35d567928507741/",
]) {
  let rejected = false;
  try { validatePublishable({ ...insights, analyses: [{ page }] }); }
  catch (error) { rejected = error.message === "gsc_insights_sensitive_field"; }
  check(`phone_like_url_still_rejected ${page.slice(8, 60)}`, rejected);
}
try {
  validatePublishable({
    ...insights,
    analyses: [{ page: "https://confenge.com.br/path?email=private%40example.com" }],
  });
  check("sensitive_url_rejected", false);
} catch (error) {
  check("sensitive_url_rejected", error.message === "gsc_insights_sensitive_field", error.message);
}
try {
  validatePublishable(
    { ...insights, as_of: "2025-01-01", generated_at: "2025-01-02T00:00:00Z" },
    { now }
  );
  check("stale_snapshot_rejected", false);
} catch (error) {
  check("stale_snapshot_rejected", error.message === "gsc_insights_stale", error.message);
}

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "gsc-publish-test-"));
const input = path.join(tmp, "insights.json");
const statePath = path.join(tmp, "last_sync.json");
const historyPath = path.join(tmp, "history.json");
fs.writeFileSync(input, JSON.stringify(insights), "utf8");
fs.writeFileSync(statePath, JSON.stringify(syncState), "utf8");
fs.writeFileSync(historyPath, JSON.stringify(history), "utf8");
const sha = contentHash(insights);
let posted = false;
let postedHistory = null;
let postedProducer = null;
const fakeFetch = async (url, options = {}) => {
  if (url.includes("gsc_insights_ingest")) {
    posted = true;
    const body = JSON.parse(options.body);
    postedHistory = body.history;
    postedProducer = body.producer;
    return new Response(
      JSON.stringify({
        ok: true,
        durable: true,
        status: "CURRENT",
        promoted: true,
        content_carried_forward: false,
        content_sha256: contentHash(body.insights),
        history_state_sha256: body.history.state_sha256,
        producer_manifest_sha256: body.producer.manifest_sha256,
        consumer_manifest_sha256: body.producer.manifest_sha256,
      }),
      { status: 200 }
    );
  }
  if (url.includes("gsc_history")) {
    return new Response(
      JSON.stringify({
        ok: true,
        history: postedHistory || history,
        meta: {
          state_sha256: (postedHistory || history).state_sha256,
          manifest_sha256: postedProducer?.manifest_sha256 || syncState.manifest_sha256,
          as_of: postedProducer?.as_of || syncState.as_of,
          delivery_source: "durable_store",
        },
      }),
      { status: 200 },
    );
  }
  return new Response(
    JSON.stringify({
      ok: true,
      status: "CURRENT",
      meta: {
        as_of: insights.as_of,
        delivery_source: "durable_store",
        content_sha256: sha,
        snapshot_content_sha256: sha,
        history_state_sha256: history.state_sha256,
        delivered_history_state_sha256: history.state_sha256,
        source_history_state_sha256: history.state_sha256,
        content_carried_forward: false,
        ready_for_product_decisions: true,
        producer_manifest_sha256: syncState.manifest_sha256,
        consumer_manifest_sha256: syncState.manifest_sha256,
        latest_attempt_manifest_sha256: syncState.manifest_sha256,
        latest_attempt_as_of: syncState.as_of,
        latest_attempt_produced_at: syncState.last_sync_at,
        latest_attempt_ingested_at: now.toISOString(),
        latest_attempt_source_freshness: { status: "CURRENT", reason_codes: [] },
        producer_as_of: insights.as_of,
        consumer_as_of: insights.as_of,
        source_freshness: { status: "CURRENT", reason_codes: [] },
        published_at: now.toISOString(),
      },
    }),
    { status: 200 }
  );
};
const proof = await publish({
  input,
  syncStatePath: statePath,
  historyStatePath: historyPath,
  baseUrl: "https://confenge.com.br",
  token: "test-token-at-least-16-chars",
  fetchImpl: fakeFetch,
});
check("publisher_posts", posted);
check("publisher_posts_versioned_producer", postedProducer?.schema_version === "gsc-sync-state/v1");
check("publisher_read_after_write_proof", proof.ok && proof.status === "CURRENT" && proof.content_sha256 === sha, proof.content_sha256);
check("publisher_history_read_after_write", proof.history_state_sha256 === history.state_sha256);
check("publisher_manifest_hash_parity", proof.producer_manifest_sha256 === proof.consumer_manifest_sha256 && proof.consumer_manifest_sha256 === syncState.manifest_sha256);
check("publisher_as_of_parity", proof.producer_as_of === proof.consumer_as_of && proof.consumer_as_of === syncState.as_of);

// Real repeated-snapshot shape: sync and history timestamps come from two
// consecutive clock reads, while the durable consumer must carry forward the
// exact last known insights and advance only the history envelope.
{
  const store = new MemorySystemStore();
  await persistPrivateGscSnapshot(
    store,
    {
      producer: {
        schema_version: syncState.schema_version,
        manifest_schema_version: syncState.manifest_schema_version,
        manifest_sha256: syncState.manifest_sha256,
        as_of: syncState.as_of,
        produced_at: history.last_attempt.attempted_at,
        source: "search_analytics_api",
      },
      history,
      insights,
    },
    { now },
  );
  const repeated = structuredClone(history);
  repeated.parent_state_sha256 = history.state_sha256;
  repeated.updated_at = repeatedAttemptAt;
  repeated.last_attempt = {
    ...repeated.last_attempt,
    attempted_at: repeatedAttemptAt,
    run_id: "run-repeated-real-shape",
    outcome: "SNAPSHOT_REPEATED",
    reason_codes: ["snapshot_repeated"],
  };
  repeated.state_sha256 = historyHash(repeated);
  const repeatedSync = {
    ...syncState,
    last_sync_at: repeatedSyncAt,
    promote_insights: false,
    history_state_sha256: repeated.state_sha256,
  };
  const repeatedStatePath = path.join(tmp, "last_sync_repeated.json");
  const repeatedHistoryPath = path.join(tmp, "history_repeated.json");
  fs.writeFileSync(repeatedStatePath, JSON.stringify(repeatedSync), "utf8");
  fs.writeFileSync(repeatedHistoryPath, JSON.stringify(repeated), "utf8");
  const ingestNow = new Date(Date.parse(repeatedAttemptAt) + 1000);
  const integratedFetch = async (url, options = {}) => {
    if (url.includes("gsc_insights_ingest")) {
      const body = JSON.parse(options.body);
      const receipt = await persistPrivateGscSnapshot(store, body, { now: ingestNow });
      return new Response(JSON.stringify(receipt), { status: 200 });
    }
    if (url.includes("gsc_history")) {
      const result = await readPrivateGscHistory(store, { now: ingestNow });
      return new Response(JSON.stringify(result), { status: 200 });
    }
    const result = await readPrivateGscSnapshot(store, { now: ingestNow });
    return new Response(JSON.stringify(result), { status: 200 });
  };
  const repeatedProof = await publish({
    input,
    syncStatePath: repeatedStatePath,
    historyStatePath: repeatedHistoryPath,
    baseUrl: "https://confenge.com.br",
    token: "test-token-at-least-16-chars",
    fetchImpl: integratedFetch,
  });
  check(
    "repeated_snapshot_publish_persist_readback",
    repeatedProof.status === "CURRENT" &&
      repeatedProof.promoted === true &&
      repeatedProof.durable_snapshot_promoted === true &&
      repeatedProof.insights_regenerated === false &&
      repeatedProof.content_carried_forward === true &&
      repeatedProof.history_state_sha256 === repeated.state_sha256 &&
      repeatedProof.content_sha256 === contentHash(insights) &&
      repeatedProof.producer_as_of === syncState.as_of &&
      repeatedProof.consumer_as_of === syncState.as_of,
    repeatedProof,
  );
}

// A failed attempt is still durably published and proven against the latest
// history while the previously current insights remain available read-only.
{
  const store = new MemorySystemStore();
  await persistPrivateGscSnapshot(
    store,
    {
      producer: {
        schema_version: syncState.schema_version,
        manifest_schema_version: syncState.manifest_schema_version,
        manifest_sha256: syncState.manifest_sha256,
        as_of: syncState.as_of,
        produced_at: history.last_attempt.attempted_at,
        source: "search_analytics_api",
      },
      history,
      insights,
    },
    { now },
  );
  const failedAt = new Date(now.getTime() + 180_002).toISOString();
  const failedSyncAt = new Date(now.getTime() + 180_000).toISOString();
  const failedHistory = structuredClone(history);
  failedHistory.parent_state_sha256 = history.state_sha256;
  failedHistory.updated_at = failedAt;
  failedHistory.last_attempt = {
    attempted_at: failedAt,
    run_id: "run-failed-real-shape",
    outcome: "RUN_FAILED",
    as_of: null,
    snapshot_sha256: null,
    reason_codes: ["dependency_unavailable", "last_known_good_available"],
  };
  failedHistory.readiness = {
    ...failedHistory.readiness,
    ready_for_product_decisions: false,
    status: "STALE",
    access_mode: "READ_ONLY",
    reason_codes: ["dependency_unavailable", "last_known_good_available"],
  };
  failedHistory.state_sha256 = historyHash(failedHistory);
  const failedSync = {
    ...syncState,
    as_of: null,
    manifest_sha256: null,
    last_sync_at: failedSyncAt,
    promote_insights: false,
    ready_for_product_decisions: false,
    history_state_sha256: failedHistory.state_sha256,
  };
  const failedStatePath = path.join(tmp, "last_sync_failed.json");
  const failedHistoryPath = path.join(tmp, "history_failed.json");
  fs.writeFileSync(failedStatePath, JSON.stringify(failedSync), "utf8");
  fs.writeFileSync(failedHistoryPath, JSON.stringify(failedHistory), "utf8");
  const ingestNow = new Date(Date.parse(failedAt) + 1000);
  const integratedFetch = async (url, options = {}) => {
    if (url.includes("gsc_insights_ingest")) {
      const receipt = await persistPrivateGscSnapshot(
        store,
        JSON.parse(options.body),
        { now: ingestNow },
      );
      return new Response(JSON.stringify(receipt), { status: 200 });
    }
    if (url.includes("gsc_history")) {
      return new Response(
        JSON.stringify(await readPrivateGscHistory(store, { now: ingestNow })),
        { status: 200 },
      );
    }
    return new Response(
      JSON.stringify(await readPrivateGscSnapshot(store, { now: ingestNow })),
      { status: 200 },
    );
  };
  const failedProof = await publish({
    input,
    syncStatePath: failedStatePath,
    historyStatePath: failedHistoryPath,
    baseUrl: "https://confenge.com.br",
    token: "test-token-at-least-16-chars",
    fetchImpl: integratedFetch,
  });
  check(
    "failed_snapshot_publish_persist_readback",
    failedProof.status === "STALE" &&
      failedProof.ok === false &&
      failedProof.durable === true &&
      failedProof.promoted === false &&
      failedProof.insights_regenerated === false &&
      failedProof.content_carried_forward === false &&
      failedProof.history_state_sha256 === failedHistory.state_sha256 &&
      failedProof.delivered_history_state_sha256 === history.state_sha256,
    failedProof,
  );
}

const firstObservation = structuredClone(observations[0]);
let preThresholdHistory = {
  schema: "confenge_private_gsc_history_v1",
  contract_version: "gsc-readiness/v2",
  window_days: 28,
  minimum_distinct_as_of: 3,
  max_as_of_lag_days: 14,
  created_at: firstObservation.observed_at,
  updated_at: firstObservation.observed_at,
  parent_state_sha256: null,
  observations: [firstObservation],
  last_attempt: {
    attempted_at: firstObservation.observed_at,
    run_id: firstObservation.run_id,
    outcome: "OBSERVATION_MERGED",
    as_of: firstObservation.as_of,
    snapshot_sha256: firstObservation.snapshot_sha256,
    reason_codes: ["history_store_empty", "minimum_distinct_as_of"],
  },
  last_known_good: null,
  readiness: {
    ready_for_product_decisions: false,
    status: "UNKNOWN",
    access_mode: "NONE",
    reason_codes: ["minimum_distinct_as_of"],
    window_start: firstObservation.start,
    window_end: firstObservation.as_of,
    observed_dates: firstObservation.observed_dates,
    missing_dates: [],
    distinct_as_of: 1,
    freshness_as_of: firstObservation.as_of,
  },
};
preThresholdHistory.state_sha256 = historyHash(preThresholdHistory);
const preThresholdSync = {
  ...syncState,
  as_of: firstObservation.as_of,
  last_sync_at: firstObservation.observed_at,
  ready_for_product_decisions: false,
  promote_insights: false,
  history_state_sha256: preThresholdHistory.state_sha256,
  manifest_sha256: firstObservation.snapshot_sha256,
};
const preThresholdStatePath = path.join(tmp, "last_sync_pre_threshold.json");
const preThresholdHistoryPath = path.join(tmp, "history_pre_threshold.json");
fs.writeFileSync(preThresholdStatePath, JSON.stringify(preThresholdSync), "utf8");
fs.writeFileSync(preThresholdHistoryPath, JSON.stringify(preThresholdHistory), "utf8");
let preThresholdPosted = null;
const preThresholdSnapshotSha = "f".repeat(64);
const preThresholdProof = await publish({
  input,
  syncStatePath: preThresholdStatePath,
  historyStatePath: preThresholdHistoryPath,
  baseUrl: "https://confenge.com.br",
  token: "test-token-at-least-16-chars",
  fetchImpl: async (url, options = {}) => {
    if (url.includes("gsc_insights_ingest")) {
      preThresholdPosted = JSON.parse(options.body);
      return new Response(JSON.stringify({
        ok: true,
        durable: true,
        status: "UNKNOWN",
        promoted: false,
        content_carried_forward: false,
        content_sha256: null,
        history_state_sha256: preThresholdHistory.state_sha256,
        delivered_history_state_sha256: null,
        source_history_state_sha256: null,
        content_carried_forward: false,
        snapshot_sha256: preThresholdSnapshotSha,
        producer_manifest_sha256: preThresholdPosted.producer.manifest_sha256,
        consumer_manifest_sha256: preThresholdPosted.producer.manifest_sha256,
        as_of: preThresholdPosted.producer.as_of,
      }), { status: 200 });
    }
    if (url.includes("gsc_history")) {
      return new Response(JSON.stringify({
        ok: true,
        status: "UNKNOWN",
        history: preThresholdHistory,
        meta: {
          state_sha256: preThresholdHistory.state_sha256,
          manifest_sha256: preThresholdSync.manifest_sha256,
          as_of: preThresholdSync.as_of,
          delivery_source: "durable_store",
        },
      }), { status: 200 });
    }
    return new Response(JSON.stringify({
      ok: false,
      status: "UNKNOWN",
      access_mode: "NONE",
      meta: {
        as_of: preThresholdSync.as_of,
        delivery_source: "durable_store",
        history_state_sha256: preThresholdHistory.state_sha256,
        content_carried_forward: false,
        ready_for_product_decisions: false,
        latest_attempt_snapshot_sha256: preThresholdSnapshotSha,
        latest_attempt_manifest_sha256: preThresholdSync.manifest_sha256,
        latest_attempt_as_of: preThresholdSync.as_of,
        latest_attempt_produced_at: preThresholdSync.last_sync_at,
        latest_attempt_ingested_at: now.toISOString(),
        latest_attempt_source_freshness: { status: "CURRENT", reason_codes: [] },
        source_freshness: { status: "CURRENT", reason_codes: [] },
      },
    }), { status: 200 });
  },
});
check(
  "pre_threshold_publisher_keeps_producer_manifest",
  preThresholdPosted?.producer?.manifest_sha256 === preThresholdSync.manifest_sha256 &&
    preThresholdPosted?.producer?.as_of === preThresholdSync.as_of &&
    preThresholdPosted?.insights === undefined,
);
check(
  "pre_threshold_publisher_proves_durable_unknown",
  preThresholdProof.status === "UNKNOWN" &&
    preThresholdProof.durable === true &&
    preThresholdProof.promoted === false &&
    preThresholdProof.snapshot_sha256 === preThresholdSnapshotSha &&
    preThresholdProof.producer_manifest_sha256 === preThresholdSync.manifest_sha256 &&
    preThresholdProof.source_freshness?.status === "CURRENT",
);

const mismatchedPreThresholdStatePath = path.join(tmp, "last_sync_pre_threshold_mismatch.json");
fs.writeFileSync(
  mismatchedPreThresholdStatePath,
  JSON.stringify({ ...preThresholdSync, manifest_sha256: "e".repeat(64) }),
  "utf8",
);
let mismatchedPreThresholdFetches = 0;
try {
  await publish({
    input,
    syncStatePath: mismatchedPreThresholdStatePath,
    historyStatePath: preThresholdHistoryPath,
    baseUrl: "https://confenge.com.br",
    token: "test-token-at-least-16-chars",
    fetchImpl: async () => {
      mismatchedPreThresholdFetches += 1;
      throw new Error("unexpected_fetch");
    },
  });
  check("pre_threshold_publisher_rejects_history_mismatch", false);
} catch (error) {
  check(
    "pre_threshold_publisher_rejects_history_mismatch",
    error.message === "gsc_sync_producer_history_mismatch" && mismatchedPreThresholdFetches === 0,
    error.message,
  );
}

const oversizedInput = path.join(tmp, "insights_oversized.json");
fs.writeFileSync(
  oversizedInput,
  JSON.stringify({ ...insights, analyses: { rows: Array.from({ length: 20000 }, () => ({ status: "join_absent", impressions: 1 })) } }),
  "utf8",
);
let oversizedFetches = 0;
let oversizedError = "";
try {
  await publish({
    input: oversizedInput,
    syncStatePath: statePath,
    historyStatePath: historyPath,
    baseUrl: "https://confenge.com.br",
    token: "test-token-at-least-16-chars",
    fetchImpl: async () => {
      oversizedFetches += 1;
      throw new Error("unexpected_fetch");
    },
  });
} catch (error) {
  oversizedError = error.message;
}
check(
  "oversized_payload_named_before_sending",
  /^gsc_insights_payload_over_limit:\d+:524288$/.test(oversizedError) && oversizedFetches === 0,
  oversizedError,
);

const restoredPath = path.join(tmp, "restored-history.json");
const restored = await restoreHistory({
  output: restoredPath,
  baseUrl: "https://confenge.com.br",
  token: "test-token-at-least-16-chars",
  fetchImpl: fakeFetch,
});
check("history_restore_hash_verified", restored.state_sha256 === history.state_sha256);
check("history_restore_written", fs.existsSync(restoredPath));

const emptyRestore = await restoreHistory({
  output: restoredPath,
  baseUrl: "https://confenge.com.br",
  token: "test-token-at-least-16-chars",
  fetchImpl: async () => new Response(JSON.stringify({ ok: false, error: "gsc_history_empty" }), { status: 404 }),
});
check("empty_store_bootstraps_fail_closed", emptyRestore.empty === true && !fs.existsSync(restoredPath));

const rollbackTarget = "d".repeat(64);
let rollbackMethod = null;
const rollbackReceipt = await rollback({
  snapshotSha256: rollbackTarget,
  reason: "operator_selected_known_good",
  baseUrl: "https://confenge.com.br",
  token: "test-token-at-least-16-chars",
  fetchImpl: async (url, options = {}) => {
    if (url.includes("gsc_insights_rollback")) {
      rollbackMethod = options.method;
      const body = JSON.parse(options.body);
      return new Response(JSON.stringify({
        ok: true,
        durable: true,
        status: "STALE",
        rolled_back_to_snapshot_sha256: body.snapshot_sha256,
        producer_manifest_sha256: syncState.manifest_sha256,
        consumer_manifest_sha256: syncState.manifest_sha256,
      }), { status: 200 });
    }
    return new Response(JSON.stringify({
      ok: false,
      status: "STALE",
      access_mode: "READ_ONLY",
      meta: {
        delivery_source: "durable_store",
        snapshot_sha256: rollbackTarget,
        producer_manifest_sha256: syncState.manifest_sha256,
        consumer_manifest_sha256: syncState.manifest_sha256,
      },
    }), { status: 200 });
  },
});
check("rollback_uses_authenticated_post", rollbackMethod === "POST");
check("rollback_selects_exact_snapshot", rollbackReceipt.rolled_back_to_snapshot_sha256 === rollbackTarget);
check("rollback_preserves_stale_signal", rollbackReceipt.status === "STALE");
fs.rmSync(tmp, { recursive: true, force: true });

if (failed) process.exit(1);
console.log("GSC_INSIGHTS_PUBLISH_TEST_OK");
