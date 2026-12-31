import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { loadRuntimeConfig } from "./lib/config.mjs";
import { createFunctionRegistry } from "./lib/functions.mjs";
import { createStructuredLogger } from "./lib/logger.mjs";
import { NETCUP_RUNTIME_PROFILE } from "./lib/identity.mjs";
import { createPortableRuntime } from "./lib/server.mjs";
import marketRadar from "../netlify/functions/lib/market-radar-client.cjs";
import serviceCommerce from "./project-commerce/service-http.cjs";

/** The market radar verifies a 2.3 GB snapshot: do it before a visitor asks. */
export function warmMarketRadar(config, client = marketRadar) {
  if (!config.production || config.identity.profile !== NETCUP_RUNTIME_PROFILE) return async () => {};
  const cool = client.keepWarm(client.DEFAULT_ROOT);
  return async () => { cool(); await client.stop(); };
}

/** Paid service orders are announced and retried every minute, even without a webhook. */
export function watchServiceOrders(config, service = serviceCommerce.projectServiceHttp, {
  everyMs = 60_000, logger = () => {},
} = {}) {
  if (!config.production || config.identity.profile !== NETCUP_RUNTIME_PROFILE) return async () => {};
  let running = null;
  const timer = setInterval(() => {
    running ||= Promise.resolve().then(() => service.sweep())
      .catch(() => logger("error", "service_order_sweep_failed", { error_code: "SERVICE_SWEEP_FAILED" }))
      .finally(() => { running = null; });
  }, everyMs);
  timer.unref();
  return async () => { clearInterval(timer); await running; };
}

export async function main() {
  const logger = createStructuredLogger();
  const config = loadRuntimeConfig();
  const registry = createFunctionRegistry({
    functionsDir: config.functionsDir,
    netlifyTomlPath: config.netlifyTomlPath,
  });
  const runtime = createPortableRuntime({ config, registry, logger });

  try {
    await runtime.listen();
  } catch (error) {
    const failures = Array.isArray(error && error.failures) ? error.failures : [];
    logger("error", "runtime_start_refused", {
      status: 78,
      error_code: failures.join(",") || "listen_failed",
      environment: config.identity.environment,
      profile: config.identity.profile,
      storage_backend: config.identity.storage_backend,
    });
    process.exitCode = 78;
    return null;
  }

  const stopMarketRadar = warmMarketRadar(config);
  const stopServiceOrders = watchServiceOrders(config, undefined, { logger });
  let stopping = false;
  const stop = async (signal) => {
    if (stopping) return;
    stopping = true;
    const result = await runtime.shutdown(signal);
    await Promise.all([stopMarketRadar(), stopServiceOrders()]);
    if (!result.ok) process.exit(1);
  };
  process.once("SIGTERM", () => void stop("SIGTERM"));
  process.once("SIGINT", () => void stop("SIGINT"));
  return runtime;
}

const invokedPath = process.argv[1] ? resolve(process.argv[1]) : "";
if (invokedPath && invokedPath === fileURLToPath(import.meta.url)) {
  await main();
}
