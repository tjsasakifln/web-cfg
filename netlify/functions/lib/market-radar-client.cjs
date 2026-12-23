"use strict";

const { Worker } = require("node:worker_threads");
const path = require("node:path");

const DEFAULT_ROOT = "/var/lib/confenge-market-radar";
const MAX_QUEUE = 4;
const TIMEOUT_MS = 15_000;
const SNAPSHOT_TIMEOUT_MS = 50_000;
const QUEUE_TIMEOUT_MS = 5_000;
// Whoever arrives while the first snapshot is being verified waits for it: the
// wait plus a full query still fits in HANDLER_TIMEOUT_MS.
const LOADING_QUEUE_TIMEOUT_MS = 40_000;
// A visitor stops waiting after SNAPSHOT_TIMEOUT_MS, but the verification goes on:
// killing it threw the work away, and every new visitor started from zero.
const LOAD_LIMIT_MS = 5 * 60_000;
const KEEP_WARM_MS = 10 * 60_000;
const HANDLER_TIMEOUT_MS = SNAPSHOT_TIMEOUT_MS + QUEUE_TIMEOUT_MS + 2_000;

function unavailable(code = "data_unavailable", status = 503, message = "Dados do radar indisponíveis.") {
  return Object.assign(new Error(message), { code, status });
}

function createClient({
  workerFile = path.join(__dirname, "market-radar-worker.cjs"),
  timeoutMs = TIMEOUT_MS,
  bootTimeoutMs = SNAPSHOT_TIMEOUT_MS,
  loadLimitMs = LOAD_LIMIT_MS,
  enqueueTimeoutMs = QUEUE_TIMEOUT_MS,
  loadingEnqueueTimeoutMs = LOADING_QUEUE_TIMEOUT_MS,
  maxQueue = MAX_QUEUE,
  backoffBaseMs = 250,
} = {}) {
  let worker = null;
  let sequence = 0;
  let failures = 0;
  let retryAt = 0;
  let warmed = false;
  // What the worker is doing now. Its guard is the only deadline that kills it.
  let task = null;
  const pending = new Map();

  function rejectPending(reason) {
    for (const request of pending.values()) {
      clearTimeout(request.timer);
      clearTimeout(request.enqueueTimer);
      request.reject(reason);
    }
    pending.clear();
  }

  function stop(reason, { terminate = true } = {}) {
    const current = worker;
    worker = null;
    warmed = false;
    finishTask();
    const termination = terminate && current ? current.terminate().catch(() => {}) : Promise.resolve();
    rejectPending(reason);
    failures = Math.min(6, failures + 1);
    retryAt = Date.now() + Math.min(30_000, backoffBaseMs * (2 ** failures));
    return termination;
  }

  function finishTask() {
    clearTimeout(task?.timer);
    task = null;
  }

  function guard(id, phase, ms, code) {
    clearTimeout(task?.timer);
    task = { id, phase, code, deadline: performance.now() + ms };
    task.timer = setTimeout(() => stop(unavailable(code)), ms);
    task.timer.unref();
  }

  /** Rejects one visitor and leaves the worker alone. */
  function abandon(id, reason) {
    const request = pending.get(id);
    if (!request) return;
    pending.delete(id);
    clearTimeout(request.timer);
    clearTimeout(request.enqueueTimer);
    try { worker?.postMessage({ id, cancel: true }); } catch {}
    if (pending.size === 0) worker?.unref();
    request.reject(reason);
  }

  function limitWait(id, request, code) {
    clearTimeout(request.timer);
    request.timer = setTimeout(() => abandon(id, unavailable(code)), Math.max(1, Math.ceil(request.snapshotDeadline - performance.now())));
    request.timer.unref();
  }

  function start() {
    if (worker) return worker;
    if (Date.now() < retryAt) throw unavailable("worker_backoff");
    const instance = new Worker(workerFile);
    instance.on("message", (message) => {
      if (worker !== instance) return;
      const { id } = message;
      const request = pending.get(id);
      if (task?.id === id && performance.now() >= task.deadline) {
        stop(unavailable(task.code));
        return;
      }
      if (message.started) {
        guard(id, "running", warmed ? timeoutMs : bootTimeoutMs, "query_timeout");
        if (request) {
          clearTimeout(request.enqueueTimer);
          request.snapshotDeadline = performance.now() + bootTimeoutMs;
        }
        return;
      }
      if (message.phase) {
        if (task?.id !== id) return;
        if (message.phase === "snapshot_loading" && task.phase === "running") {
          guard(id, "loading", loadLimitMs, "snapshot_load_timeout");
          if (request) limitWait(id, request, "snapshot_load_timeout");
        } else if (message.phase === "snapshot_ready" && task.phase === "loading") {
          warmed = true;
          guard(id, "query", timeoutMs, "query_timeout");
          // The visitor keeps the original deadline; only the reason changes.
          if (request) limitWait(id, request, "query_timeout");
        }
        return;
      }
      if (task?.id === id) finishTask();
      failures = 0;
      if (message.ok) warmed = true;
      if (!request) return;
      pending.delete(id);
      clearTimeout(request.timer);
      clearTimeout(request.enqueueTimer);
      if (pending.size === 0) instance.unref();
      if (message.ok) request.resolve(message.value);
      else request.reject(unavailable(message.error, message.status, message.message));
    });
    instance.on("error", () => {
      if (worker === instance) stop(unavailable("worker_failed"));
    });
    instance.on("exit", () => {
      if (worker !== instance) return;
      stop(unavailable("worker_failed"), { terminate: false });
    });
    instance.unref();
    worker = instance;
    return worker;
  }

  function request(action, root, filters) {
    if (pending.size >= maxQueue) return Promise.reject(unavailable("radar_busy", 503, "O radar está ocupado. Tente novamente."));
    let target;
    try { target = start(); } catch (error) { return Promise.reject(error); }
    const id = ++sequence;
    return new Promise((resolve, reject) => {
      const entry = { resolve, reject, timer: null, enqueueTimer: null };
      const giveUp = () => abandon(id, unavailable("queue_timeout", 503, "A fila do radar excedeu o tempo disponível."));
      const wait = (ms, next) => {
        entry.enqueueTimer = setTimeout(next, ms);
        entry.enqueueTimer.unref();
      };
      wait(enqueueTimeoutMs, () => {
        const extra = loadingEnqueueTimeoutMs - enqueueTimeoutMs;
        if (task?.phase === "loading" && extra > 0) wait(extra, giveUp);
        else giveUp();
      });
      pending.set(id, entry);
      target.ref();
      target.postMessage({ id, action, root, filters });
    });
  }

  /** Prepares each snapshot before a visitor needs it. Returns the stop function. */
  function keepWarm(root, everyMs = KEEP_WARM_MS) {
    const visit = () => { request("meta", root).catch(() => {}); };
    visit();
    const timer = setInterval(visit, everyMs);
    timer.unref();
    return () => clearInterval(timer);
  }

  return { request, keepWarm, stop: () => stop(unavailable("radar_stopped")), pendingCount: () => pending.size };
}

const singleton = createClient();
module.exports = { request: singleton.request, keepWarm: singleton.keepWarm, stop: singleton.stop, createClient, DEFAULT_ROOT, MAX_QUEUE, TIMEOUT_MS, LOADING_QUEUE_TIMEOUT_MS, HANDLER_TIMEOUT_MS };
