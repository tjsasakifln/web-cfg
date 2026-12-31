import assert from "node:assert/strict";
import test from "node:test";
import { buildFunctionInventory } from "../inventory.mjs";

const EXPECTED_FUNCTIONS = [
  "adaptive-intake-config",
  "asaas-webhook",
  "asaas-webhook-sandbox",
  "collect",
  "conversion-intake",
  "correction",
  "engineering-marketplace",
  "engineering-marketplace-connect-webhook",
  "engineering-marketplace-webhook",
  "lead",
  "live-intelligence-analyze",
  "market-answer-intake",
  "market-radar",
  "nurture",
  "offer-checkout",
  "offer-checkout-sandbox",
  "offer-eligibility",
  "offer-terms-accept",
  "ops",
  "project-orders",
  "project-orders-webhook",
  "science-tools",
  "search-observation-tick",
  "tool-credits",
  "tool-credits-webhook",
];
const INVENTORY = buildFunctionInventory();

test("inventory discovers every current file and every top-level handler automatically", () => {
  const inventory = INVENTORY;
  assert.equal(inventory.file_count, 64);
  assert.equal(inventory.function_count, 25);
  assert.equal(inventory.validation.ok, true);
  assert.equal(inventory.validation.loaded_handlers, 25);
  assert.deepEqual(
    inventory.functions.map((entry) => entry.name),
    EXPECTED_FUNCTIONS,
  );
  assert.equal(
    inventory.files.filter((entry) => entry.role === "support_library").length,
    36,
  );
  for (const name of ["market-radar-client", "market-radar-dates", "market-radar-index", "market-radar-worker"]) {
    assert.ok(inventory.files.some((entry) =>
      entry.path === `netlify/functions/lib/${name}.cjs`
      && entry.role === "support_library"));
  }
  assert.ok(
    inventory.files.some((entry) =>
      entry.path === "netlify/functions/lib/gsc-private-snapshot.cjs"
      && entry.role === "support_library"),
  );
  assert.ok(
    inventory.files.some((entry) =>
      entry.path === "netlify/functions/lib/qa-email.cjs"
      && entry.role === "support_library"),
  );
  assert.ok(
    inventory.files.some((entry) =>
      entry.path === "netlify/functions/lib/lead-alert-test.cjs"
      && entry.role === "support_library"),
    "the operator alert test stays a library, never an HTTP function",
  );
  assert.ok(
    inventory.files.some((entry) =>
      entry.path === "netlify/functions/lib/visit-report.cjs"
      && entry.role === "support_library"),
    "the weekly visit report stays a library behind the authenticated ops handler",
  );
  assert.equal(
    inventory.files.filter((entry) => entry.role === "bundled_data").length,
    2,
  );
});

test("inventory classifies frontend, schedules, probes and ops without assuming a short list", () => {
  const inventory = INVENTORY;
  const byName = new Map(inventory.functions.map((entry) => [entry.name, entry]));
  assert.ok(byName.get("lead").consumers.frontend.length > 0);
  assert.ok(byName.get("lead").consumers.workflows_schedules.length > 0);
  assert.ok(byName.get("lead").consumers.probes_tests.length > 0);
  assert.ok(byName.get("ops").consumers.ops.length > 0);
  assert.equal(byName.get("ops").usage_state, "operational_runtime");
  assert.equal(
    byName.get("ops").consumers.frontend?.some((entry) => entry.path.startsWith("ops/")) || false,
    false,
  );
  assert.equal(byName.get("offer-terms-accept").usage_state, "test_or_legacy_only");
  assert.equal(byName.get("asaas-webhook-sandbox").usage_state, "test_or_legacy_only");
  const radar = byName.get("market-radar");
  assert.equal(radar.usage_state, "public_runtime");
  assert.ok(radar.consumers.frontend.some(({ path }) => path === "ferramentas/radar-mercado-publico/index.html"));
  const credits = byName.get("tool-credits");
  assert.equal(credits.usage_state, "public_runtime");
  assert.ok(credits.consumers.frontend.some(({ path }) => path === "assets/js/tool-credits.mjs"));
  const science = byName.get("science-tools");
  assert.equal(science.usage_state, "public_runtime");
  assert.ok(science.consumers.frontend.some(({ path }) => path === "assets/js/science-tools.mjs"));
  // Provider callbacks have no frontend caller; the shared routing regression
  // now exercises this handler directly.
  const creditsWebhook = byName.get("tool-credits-webhook");
  assert.equal(creditsWebhook.usage_state, "test_or_legacy_only");
  assert.equal(creditsWebhook.consumers.frontend?.length ?? 0, 0);
  assert.ok(creditsWebhook.consumers.probes_tests.some(({ path, kinds }) =>
    path === "tests/project-commerce/shared-webhook.test.cjs"
    && kinds.includes("direct_module")));
  assert.equal(byName.get("search-observation-tick").usage_state, "scheduled");
  assert.deepEqual(byName.get("search-observation-tick").schedule, {
    cron: "30 11 * * *",
    timezone: "UTC",
    portable_command: "node runtime/schedule.mjs search-observation-tick",
    timezone_authority: "https://docs.netlify.com/build/functions/scheduled-functions/",
  });
  assert.deepEqual(byName.get("search-observation-tick").routes, []);
});

test("every HTTP function has both migration aliases and scheduled functions have no public route", () => {
  const inventory = INVENTORY;
  for (const entry of inventory.functions) {
    if (entry.schedule) {
      assert.deepEqual(entry.routes, []);
      continue;
    }
    assert.deepEqual(entry.routes, [
      "/.netlify/functions/" + entry.name,
      "/api/web/" + entry.name,
    ]);
  }
});
