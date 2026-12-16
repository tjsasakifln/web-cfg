import assert from "node:assert/strict";
import test from "node:test";
import { evaluateReadiness, loadRuntimeConfig } from "../lib/config.mjs";
import { createFunctionRegistry } from "../lib/functions.mjs";
import { createPortableRuntime } from "../lib/server.mjs";
import {
  FIXTURE_FUNCTIONS,
  isolatedTestEnv,
  startFixtureRuntime,
} from "./helpers.mjs";

test("adapter maps method, body, query, headers and trusted proxy client IP explicitly", async (t) => {
  const marker = "must-not-appear-in-runtime-log";
  const fixture = await startFixtureRuntime();
  t.after(() => fixture.runtime.shutdown("test"));
  const response = await fetch(
    fixture.baseUrl + "/.netlify/functions/echo?one=1&one=2&encoded=a%20b",
    {
      method: "PATCH",
      headers: {
        "content-type": "text/plain",
        "x-forwarded-for": "203.0.113.40, 127.0.0.1",
        "x-test-marker": marker,
      },
      body: "raw-body-" + marker,
    },
  );
  assert.equal(response.status, 207);
  assert.equal(response.headers.get("x-handler"), "echo");
  const body = await response.json();
  assert.equal(body.method, "PATCH");
  assert.equal(body.body, "raw-body-" + marker);
  assert.equal(body.path, "/.netlify/functions/echo");
  assert.equal(body.raw_query, "one=1&one=2&encoded=a%20b");
  assert.deepEqual(body.query, { one: "2", encoded: "a b" });
  assert.deepEqual(body.multi_query, { one: ["1", "2"], encoded: ["a b"] });
  assert.equal(body.headers.forwarded_for, "203.0.113.40, 127.0.0.1");
  assert.equal(body.source_ip, "203.0.113.40");
  assert.equal(response.headers.getSetCookie().length, 2);
  assert.equal(fixture.logs.join("\n").includes(marker), false);
});

test("canonical and legacy aliases execute the same handler", async (t) => {
  const fixture = await startFixtureRuntime();
  t.after(() => fixture.runtime.shutdown("test"));
  const legacy = await fetch(fixture.baseUrl + "/.netlify/functions/echo");
  const canonical = await fetch(fixture.baseUrl + "/api/web/echo");
  assert.equal(legacy.status, 207);
  assert.equal(canonical.status, 207);
  const legacyBody = await legacy.json();
  const canonicalBody = await canonical.json();
  assert.equal(legacyBody.path, "/.netlify/functions/echo");
  assert.equal(canonicalBody.path, "/api/web/echo");
  delete legacyBody.path;
  delete canonicalBody.path;
  assert.deepEqual(legacyBody, canonicalBody);
});

test("untrusted proxy headers are stripped and socket IP becomes client IP", async (t) => {
  const fixture = await startFixtureRuntime({ RUNTIME_TRUST_PROXY: "none" });
  t.after(() => fixture.runtime.shutdown("test"));
  const response = await fetch(fixture.baseUrl + "/api/web/echo", {
    headers: { "x-forwarded-for": "198.51.100.99" },
  });
  const body = await response.json();
  assert.equal(body.headers.forwarded_for, null);
  assert.match(body.headers.client_ip, /^127\./);
  assert.match(body.source_ip, /^127\./);
});

test("missing, schedule-only, oversized and malformed requests fail closed", async (t) => {
  const fixture = await startFixtureRuntime();
  t.after(() => fixture.runtime.shutdown("test"));

  assert.equal((await fetch(fixture.baseUrl + "/api/web/does-not-exist")).status, 404);
  assert.equal(
    (await fetch(fixture.baseUrl + "/.netlify/functions/search-observation-tick")).status,
    404,
  );

  const oversized = await fetch(fixture.baseUrl + "/api/web/echo", {
    method: "POST",
    headers: { "content-type": "text/plain" },
    body: "x".repeat(2048),
  });
  assert.equal(oversized.status, 413);
  assert.equal((await oversized.json()).error, "payload_too_large");

  const malformed = await fetch(fixture.baseUrl + "/api/web/echo", {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: "{\"broken\":",
  });
  assert.equal(malformed.status, 400);
  assert.equal((await malformed.json()).error, "invalid_json");
});

test("only a syntactically authenticated tool export receives the 4 MiB body allowance", async (t) => {
  const fixture = await startFixtureRuntime();
  t.after(() => fixture.runtime.shutdown("test"));
  const limit = 4 * 1024 * 1024;
  const exportBody = JSON.stringify({ report: "x".repeat(limit - 32) });
  assert.ok(Buffer.byteLength(exportBody, "utf8") <= limit);

  const accepted = await fetch(fixture.baseUrl + "/api/web/tool-credits?op=export", {
    method: "POST",
    headers: {
      authorization: "Bearer local.test-token_123",
      "content-type": "application/json",
    },
    body: exportBody,
  });
  assert.equal(accepted.status, 200);
  assert.equal((await accepted.json()).bytes, Buffer.byteLength(exportBody, "utf8"));

  const tooLargeForAccount = await fetch(fixture.baseUrl + "/api/web/tool-credits?op=account", {
    method: "POST",
    headers: {
      authorization: "Bearer local.test-token_123",
      "content-type": "application/json",
    },
    body: "x".repeat(8193),
  });
  assert.equal(tooLargeForAccount.status, 413);

  const tooLargeWithoutBearer = await fetch(fixture.baseUrl + "/api/web/tool-credits?op=export", {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: "x".repeat(8193),
  });
  assert.equal(tooLargeWithoutBearer.status, 413);
});

test("handler timeout returns a bounded response while shutdown still tracks the invocation", async (t) => {
  const fixture = await startFixtureRuntime({ RUNTIME_HANDLER_TIMEOUT_MS: "100" });
  t.after(() => fixture.runtime.shutdown("test"));
  const response = await fetch(fixture.baseUrl + "/api/web/slow?delay=300");
  assert.equal(response.status, 504);
  assert.equal((await response.json()).error, "handler_timeout");
  assert.equal(fixture.runtime.activeHandlers.size, 1);
});

test("the Radar's snapshot budget fits inside its own HTTP deadline", async (t) => {
  const fixture = await startFixtureRuntime({ RUNTIME_HANDLER_TIMEOUT_MS: "100" });
  t.after(() => fixture.runtime.shutdown("test"));
  const response = await fetch(fixture.baseUrl + "/api/web/market-radar?delay=300");
  assert.equal(response.status, 200);
  assert.equal((await response.json()).completed, true);
});

test("health, readiness and identity are honest and identity never exposes secrets", async (t) => {
  const secret = "runtime-secret-marker-778899";
  const fixture = await startFixtureRuntime({
    OPS_TOKEN: secret,
    RESEND_API_KEY: secret,
    NURTURE_TOKEN_SECRET: secret.repeat(2),
  });
  t.after(() => fixture.runtime.shutdown("test"));

  const health = await fetch(fixture.baseUrl + "/healthz");
  assert.equal(health.status, 200);
  assert.equal((await health.json()).status, "live");
  const ready = await fetch(fixture.baseUrl + "/ready");
  assert.equal(ready.status, 200);
  assert.equal((await ready.json()).ok, true);
  const identity = await fetch(fixture.baseUrl + "/runtime-identity");
  assert.equal(identity.status, 200);
  const identityText = await identity.text();
  assert.equal(identityText.includes(secret), false);
  assert.equal(/token|secret|path|dir/i.test(identityText), false);
  const parsed = JSON.parse(identityText);
  assert.match(parsed.release_sha, /^[a-f0-9]{40}$/);
  assert.equal(parsed.storage_backend, "memory");
  assert.equal(parsed.contract_version, "confenge-portable-runtime/v2");
  const wellKnown = await fetch(fixture.baseUrl + "/.well-known/runtime-info.json");
  assert.equal(wellKnown.status, 200);
  assert.deepEqual(await wellKnown.json(), parsed);
});

test("Netcup production profile rejects any upstream port except the integrated 18100 contract", () => {
  const env = isolatedTestEnv({
    NODE_ENV: "production",
    RUNTIME_PROFILE: "netcup-production",
    RUNTIME_PORT: "8787",
  });
  const config = loadRuntimeConfig({ env, nodeVersion: "v22.23.2" });
  assert.ok(config.errors.includes("netcup_runtime_port_contract_mismatch"));
});

test("Netcup production adapter normalizes CONTEXT before loading handlers", () => {
  const env = isolatedTestEnv({
    NODE_ENV: "production",
    RUNTIME_PROFILE: "netcup-production",
    RUNTIME_PORT: "18100",
    CONTEXT: "",
  });
  const config = loadRuntimeConfig({ env, nodeVersion: "v22.23.2" });
  assert.equal(config.env.CONTEXT, "production");
});

test("Node 24 is supported locally and the Netcup profile requires Node 22", () => {
  const registry = { definitions: [{}], loadedCount: 1, errors: [] };
  const local = isolatedTestEnv();
  const netcup = isolatedTestEnv({
    NODE_ENV: "production",
    RUNTIME_PROFILE: "netcup-production",
    RUNTIME_PORT: "18100",
  });
  for (const [env, nodeVersion, code] of [
    [local, "v24.12.0", "ok"],
    [local, "v25.0.0", "node_22_or_24_required"],
    [netcup, "v22.23.2", "ok"],
    [netcup, "v24.12.0", "node_22_required"],
  ]) {
    const config = loadRuntimeConfig({ env, nodeVersion });
    const readiness = evaluateReadiness(config, registry, { deep: false });
    assert.deepEqual(readiness.checks.find((item) => item.name === "node_runtime"), {
      name: "node_runtime", ok: code === "ok", code,
    });
  }
});

test("production readiness fails closed on an invalid inbound handoff secret", () => {
  const env = isolatedTestEnv({
    NODE_ENV: "production",
    RUNTIME_PROFILE: "netcup-production",
    RUNTIME_PORT: "18100",
    CONFENGE_INBOUND_WEBHOOK_URL: "https://api.confenge.com.br/api/v1/webhooks/confenge/inbound",
    CONFENGE_INBOUND_WEBHOOK_SECRET: "too-short",
  });
  const config = loadRuntimeConfig({ env, nodeVersion: "v22.23.2" });
  const readiness = evaluateReadiness(config, {
    definitions: [{}],
    loadedCount: 1,
    errors: [],
  });
  assert.deepEqual(
    readiness.checks.find((item) => item.name === "inbound_handoff_config"),
    { name: "inbound_handoff_config", ok: false, code: "secret_too_short" },
  );
  assert.equal(readiness.ok, false);
});

test("native inbound readiness requires an explicitly configured internal alert with no retired credentials", () => {
  const base = isolatedTestEnv({
    NODE_ENV: "production",
    RUNTIME_PROFILE: "netcup-production",
    RUNTIME_PORT: "18100",
    CONFENGE_INBOUND_WEBHOOK_URL: "",
    CONFENGE_INBOUND_WEBHOOK_SECRET: "",
    LEAD_NATIVE_OPS_EMAIL: "1",
    LEAD_NOTIFY_EMAIL: "ops@confenge.com.br",
    RESEND_API_KEY: "re_native_fixture",
  });
  const registry = { definitions: [{}], loadedCount: 1, errors: [] };
  const inbound = (env) => evaluateReadiness(
    loadRuntimeConfig({ env, nodeVersion: "v22.23.2" }),
    registry,
    { deep: false },
  ).checks.find(({ name }) => name === "inbound_handoff_config");
  assert.deepEqual(inbound(base), { name: "inbound_handoff_config", ok: true, code: "ok" });
  for (const override of [
    { LEAD_NATIVE_OPS_EMAIL: "0" },
    { LEAD_NOTIFY_EMAIL: "external@example.com" },
    { RESEND_API_KEY: "" },
    { CONFENGE_INBOUND_WEBHOOK_SECRET: "retired-fixture" },
    { CONFENGE_INBOUND_WEBHOOK_URL: "https://not-confenge.example/webhook" },
  ]) assert.equal(inbound({ ...base, ...override }).ok, false);
});

test("a retired Warmbly transport is ready only with the e-mail alert configured", () => {
  const base = isolatedTestEnv({
    NODE_ENV: "production",
    RUNTIME_PROFILE: "netcup-production",
    RUNTIME_PORT: "18100",
    CONFENGE_INBOUND_WEBHOOK_URL: "",
    CONFENGE_INBOUND_WEBHOOK_SECRET: "",
    CONFENGE_INBOUND_RETIRED: "1",
    LEAD_NOTIFY_EMAIL: "ops@confenge.com.br",
    LEAD_NOTIFY_CC: "founder-inbox@example.org",
    RESEND_API_KEY: "re_retired_fixture",
  });
  const registry = { definitions: [{}], loadedCount: 1, errors: [] };
  const inbound = (env) => evaluateReadiness(
    loadRuntimeConfig({ env, nodeVersion: "v22.23.2" }),
    registry,
    { deep: false },
  ).checks.find(({ name }) => name === "inbound_handoff_config");
  assert.deepEqual(inbound(base), { name: "inbound_handoff_config", ok: true, code: "ok" });
  assert.equal(inbound({ ...base, CONFENGE_INBOUND_RETIRED: "" }).ok, false, "unset transport without the explicit flag stays not ready");
  for (const override of [
    { LEAD_NOTIFY_EMAIL: "external@example.com" },
    { RESEND_API_KEY: "" },
    { CONFENGE_INBOUND_WEBHOOK_SECRET: "half-removed" },
  ]) assert.deepEqual(inbound({ ...base, ...override }), { name: "inbound_handoff_config", ok: false, code: "email_alert_config_invalid" });
});

test("runtime logs never echo PII embedded in an unmatched URL path", async (t) => {
  const fixture = await startFixtureRuntime();
  t.after(() => fixture.runtime.shutdown("test"));
  const encodedEmail = encodeURIComponent("private.person@example.com");
  const encodedPhone = encodeURIComponent("+55 (11) 98888-7766");
  const response = await fetch(`${fixture.baseUrl}/missing/${encodedEmail}/${encodedPhone}`);
  assert.equal(response.status, 404);
  const logs = fixture.logs.join("\n");
  assert.equal(logs.includes("private.person@example.com"), false);
  assert.equal(logs.includes("98888"), false);
  const requestLog = fixture.logs.map((line) => JSON.parse(line)).find((row) => row.event === "runtime_request");
  assert.equal(requestLog.route, "unmatched");
});

test("production startup is refused when critical requirements are absent", async () => {
  const env = isolatedTestEnv({
    NODE_ENV: "production",
    LEAD_STORE: "",
    RUNTIME_FUNCTIONS_DIR: "",
    RUNTIME_PORT: "",
    RUNTIME_RELEASE_SHA: "",
    RUNTIME_BUILD_TIMESTAMP: "",
  }, {
    ...process.env,
    GITHUB_SHA: "a".repeat(40),
    COMMIT_REF: "b".repeat(40),
    RELEASE_SHA: "c".repeat(40),
    BUILD_TIMESTAMP: "2026-08-26T21:00:00Z",
  });
  const config = loadRuntimeConfig({ env, nodeVersion: "v22.23.2" });
  const registry = createFunctionRegistry({
    functionsDir: FIXTURE_FUNCTIONS,
    netlifyTomlPath: config.netlifyTomlPath,
  });
  const runtime = createPortableRuntime({
    config,
    registry,
    logger: () => {},
  });
  await assert.rejects(
    runtime.listen(),
    (error) => {
      assert.equal(error.code, "runtime_startup_refused");
      assert.ok(error.failures.includes("storage_backend_unconfigured"));
      assert.ok(error.failures.includes("release_sha_required"));
      assert.ok(error.failures.includes("runtime_port_required_in_production"));
      assert.ok(error.failures.includes("public_artifact_hash_required"));
      assert.ok(error.failures.includes("release_bundle_hash_required"));
      return true;
    },
  );
});
