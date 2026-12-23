"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const path = require("node:path");
const { createClient } = require("../../netlify/functions/lib/market-radar-client.cjs");

const workerFile = path.join(__dirname, "fake-worker.cjs");

test("bounded queue cancels queued work and timeout kills active native work", async () => {
  const client = createClient({ workerFile, timeoutMs: 1_000, bootTimeoutMs: 1_000, enqueueTimeoutMs: 500, maxQueue: 2, backoffBaseMs: 1 });
  const first = client.request("hang", "x").catch((error) => error);
  const second = client.request("ok", "x").catch((error) => error);
  const excess = await client.request("hang", "x").catch((error) => error);
  assert.equal(excess.code, "radar_busy");
  assert.equal(client.pendingCount(), 2);
  assert.equal((await second).code, "queue_timeout");
  assert.equal((await first).code, "query_timeout");
  assert.equal(client.pendingCount(), 0);
  client.stop();
});

test("successful serialized work leaves no pending requests", async () => {
  const client = createClient({ workerFile, timeoutMs: 500, enqueueTimeoutMs: 500, maxQueue: 3, backoffBaseMs: 1 });
  const [first, second] = await Promise.all([client.request("delay", "x"), client.request("ok", "x")]);
  assert.deepEqual(first, { action: "delay" });
  assert.deepEqual(second, { action: "ok" });
  assert.equal(client.pendingCount(), 0);
  client.stop();
});

test("a warm worker can validate a replacement snapshot beyond the query deadline", async (t) => {
  const client = createClient({ workerFile, timeoutMs: 250, bootTimeoutMs: 1200, enqueueTimeoutMs: 1000 });
  t.after(() => client.stop());
  await client.request("ok", "x");
  assert.deepEqual(await client.request("rollover", "x", { loadMs: 400 }), { action: "rollover" });
  await assert.rejects(client.request("rollover", "x", { loadMs: 80, queryMs: 450 }), { code: "query_timeout" });
});

test("loading notices cannot renew the snapshot deadline", async (t) => {
  const client = createClient({ workerFile, timeoutMs: 250, bootTimeoutMs: 500, enqueueTimeoutMs: 1000 });
  t.after(() => client.stop());
  await client.request("ok", "x");
  await assert.rejects(client.request("rollover", "x", { loadMs: 750, duplicateLoadingMs: 400 }), { code: "snapshot_load_timeout" });
});

test("SQL after a reload only receives the remaining total budget", async (t) => {
  const client = createClient({ workerFile, timeoutMs: 500, bootTimeoutMs: 900, enqueueTimeoutMs: 1000 });
  t.after(() => client.stop());
  await client.request("ok", "x");
  await assert.rejects(client.request("rollover", "x", { loadMs: 600, queryMs: 450 }), { code: "query_timeout" });
});

test("snapshot ready without a reload keeps the warm query deadline", async (t) => {
  const client = createClient({ workerFile, timeoutMs: 100, bootTimeoutMs: 1000, enqueueTimeoutMs: 1000 });
  t.after(() => client.stop());
  await client.request("ok", "x");
  await assert.rejects(client.request("delay", "x", { delayMs: 300 }), { code: "query_timeout" });
});

test("worker crash rejects pending request and enters bounded backoff", async () => {
  const client = createClient({ workerFile, timeoutMs: 500, maxQueue: 2, backoffBaseMs: 20 });
  const error = await client.request("crash", "x").catch((caught) => caught);
  assert.equal(error.code, "worker_failed");
  const backoff = await client.request("ok", "x").catch((caught) => caught);
  assert.equal(backoff.code, "worker_backoff");
  client.stop();
});

test("whoever arrives during the first snapshot load waits for it instead of failing", async (t) => {
  const client = createClient({ workerFile, timeoutMs: 1000, bootTimeoutMs: 5000, enqueueTimeoutMs: 800, loadingEnqueueTimeoutMs: 4000 });
  t.after(() => client.stop());
  const first = client.request("rollover", "x", { loadMs: 1500 });
  const second = client.request("ok", "x");
  assert.deepEqual(await first, { action: "rollover" });
  assert.deepEqual(await second, { action: "ok" });
});

test("the wait for a snapshot load is bounded and leaves room for the query", async (t) => {
  const client = createClient({ workerFile, timeoutMs: 1000, bootTimeoutMs: 5000, enqueueTimeoutMs: 800, loadingEnqueueTimeoutMs: 1000 });
  t.after(() => client.stop());
  const first = client.request("rollover", "x", { loadMs: 1800 });
  await assert.rejects(client.request("ok", "x"), { code: "queue_timeout" });
  assert.deepEqual(await first, { action: "rollover" });
  const { LOADING_QUEUE_TIMEOUT_MS, TIMEOUT_MS, HANDLER_TIMEOUT_MS } = require("../../netlify/functions/lib/market-radar-client.cjs");
  assert.ok(LOADING_QUEUE_TIMEOUT_MS + TIMEOUT_MS < HANDLER_TIMEOUT_MS);
});

test("a visitor who gives up does not discard the snapshot verification (503 of 2026-12-23)", async (t) => {
  const client = createClient({ workerFile, timeoutMs: 400, bootTimeoutMs: 600, enqueueTimeoutMs: 1000, loadingEnqueueTimeoutMs: 3000 });
  t.after(() => client.stop());
  await assert.rejects(client.request("rollover", "x", { loadMs: 1200 }), { code: "snapshot_load_timeout" });
  assert.equal(client.pendingCount(), 0);
  // Same worker, no backoff: the next visitor receives the finished load.
  assert.deepEqual(await client.request("ok", "x"), { action: "ok" });
});

test("a verification that never ends is still killed", async (t) => {
  const client = createClient({ workerFile, timeoutMs: 200, bootTimeoutMs: 300, loadLimitMs: 700, enqueueTimeoutMs: 1000, loadingEnqueueTimeoutMs: 5000, backoffBaseMs: 5000 });
  t.after(() => client.stop());
  await assert.rejects(client.request("rollover", "x", { loadMs: 60_000 }), { code: "snapshot_load_timeout" });
  await assert.rejects(client.request("ok", "x"), { code: "snapshot_load_timeout" });
  await assert.rejects(client.request("ok", "x"), { code: "worker_backoff" });
});

test("keeping warm asks for the snapshot at once and again on schedule", async (t) => {
  const client = createClient({ workerFile, timeoutMs: 500, backoffBaseMs: 1 });
  t.after(() => client.stop());
  const cool = client.keepWarm("x", 50);
  assert.equal(client.pendingCount(), 1);
  while (client.pendingCount()) await new Promise((resolve) => setImmediate(resolve));
  const until = Date.now() + 2000;
  while (!client.pendingCount() && Date.now() < until) await new Promise((resolve) => setImmediate(resolve));
  assert.equal(client.pendingCount(), 1);
  cool();
});
