/**
 * Confirmation of an isolated low performance score.
 *
 * The rule is proved on both sides: the evaluator is driven with rows, and the
 * real supervisor is driven with an injected measurement child whose scores are
 * chosen per run. A page that is really slow must still fail.
 */
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import {
  CONFIRMATION_RUNS,
  MAX_CONFIRMED_PAGES,
  assessLighthouseTargets as evaluateLighthouseResults,
  needsPerformanceConfirmation,
} from "./lighthouse_thresholds.mjs";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
const PAGE = "/fixture-ordinary/";
const row = (path, run, performance, extra = {}) => ({
  path, run, performance,
  accessibility: 100, best_practices: 100, seo: 100, seo_without_crawlability: 100,
  lcp_ms: 1000, cls: 0, tbt_ms: 0, longest_own_task_ms: 0, dom_elements: 10,
  total_byte_weight: 1000, content_byte_weight: 1000, lcp_network_allowance_ms: 0,
  font_display_score: 1, image_aspect_ratio: 1, image_size_responsive: 1, ...extra,
});
const home = [1, 2, 3].map((run) => row("/", run, 100));
const verdict = (...rows) => evaluateLighthouseResults([...home, ...rows], { homeRuns: 3 });
const page = (...scores) => scores.map((score, index) => row(PAGE, index + 1, score));

// --- Evaluator ---
assert.equal(CONFIRMATION_RUNS, 3);
for (const [scores, ok, why] of [
  [[90], true, "one run on the floor passes, as before"],
  [[88], false, "one unconfirmed low run still fails"],
  [[88, 100, 100], true, "an isolated stall does not decide the page"],
  [[88, 90, 89], false, "the median must meet the floor itself"],
  [[88, 87, 100], false, "one good run out of three is not enough"],
  [[88, 100], false, "an unfinished confirmation fails closed"],
  [[88, 100, 100, 100], false, "sampling beyond the fixed count fails closed"],
  [[95, 80, 100], false, "a page that passed may not be measured again"],
]) assert.equal(verdict(...page(...scores)).ok, ok, `${scores}: ${why}`);
assert.match(verdict(...page(88, 87, 100)).errors.join(), /performance median 88 of 88, 87, 100 < 90/);
assert.equal(verdict(...page(88, 100, 100).slice(1)).ok, false, "dropping the first row fails closed");
assert.equal(
  verdict(row(PAGE, 1, 88), { path: PAGE, run: 2, error: "INVALID" }, row(PAGE, 3, 100)).ok,
  false,
  "a confirmation run that errored fails closed",
);
assert.equal(
  verdict(row(PAGE, 1, 88), row(PAGE, 2, 100, { cls: 0.2 }), row(PAGE, 3, 100)).ok,
  false,
  "every other budget still applies to every row",
);
assert.equal(
  verdict(...[88, 100, 100].map((score, index) => row("/entregas/", index + 1, score))).ok,
  false,
  "critical money routes keep the worst run",
);
assert.equal(needsPerformanceConfirmation(row(PAGE, 1, 89)), true);
for (const other of [row(PAGE, 1, 90), row(PAGE, 2, 80), row("/", 1, 80), row("/entregas/", 1, 80), row(PAGE, 1, undefined), { path: PAGE, run: 1, error: "x" }]) {
  assert.equal(needsPerformanceConfirmation(other), false, JSON.stringify(other));
}
console.log("OK confirmation_evaluator_uses_the_median_and_fails_closed");

// --- Real supervisor, injected scores ---
const OUT = join(ROOT, "docs", "lighthouse-runs");
const work = mkdtempSync(join(tmpdir(), "confenge-lighthouse-confirmation-"));
const label = `confirmation-test-${process.pid}`;
const cleanup = () => {
  for (const name of readdirSync(OUT)) if (name.includes(label)) rmSync(join(OUT, name), { force: true });
};
const template = row("", 0, 100);
const child = join(work, "measure.mjs");
writeFileSync(child, `
import { readFileSync, writeFileSync } from "node:fs";
const [specPath, outcomePath] = process.argv.slice(2);
const spec = JSON.parse(readFileSync(specPath, "utf8"));
if (spec.preflight) {
  writeFileSync(outcomePath, JSON.stringify({ outcome: "MEASURED", phase: "complete", lhr_written: false }));
  process.exit(0);
}
const scores = JSON.parse(process.env.FIXTURE_SCORES);
const performance = spec.path === "/" ? 100 : scores[spec.run - 1];
const row = { ...${JSON.stringify(template)}, path: spec.path, run: spec.run, performance };
writeFileSync(spec.out_json, "{}");
writeFileSync(outcomePath, JSON.stringify({ outcome: "MEASURED", phase: "complete", row, lhr_written: true }));
`);
try {
  for (const [scores, observed, state] of [
    [[100, 1, 1], [100], "MEASURED_PASS"],
    [[88, 100, 100], [88, 100, 100], "MEASURED_PASS"],
    // Below the quality target in the median: reported, no longer blocking.
    [[88, 87, 100], [88, 87, 100], "MEASURED_PASS"],
  ]) {
    const run = spawnSync(process.execPath, [
      "scripts/site/run_lighthouse.mjs", "http://127.0.0.1:9", `--label=${label}`, "--runs=3",
    ], {
      cwd: ROOT, encoding: "utf8", timeout: 120000,
      env: {
        ...process.env,
        LH_TEST_FIXTURE_MODE: "runtime-noindex-evidence",
        LH_TEST_MEASURE_CHILD: child,
        FIXTURE_SCORES: JSON.stringify(scores),
      },
    });
    const summary = JSON.parse(readFileSync(join(OUT, `summary-${label}.json`), "utf8"));
    assert.equal(summary.terminal_state, state, run.stderr);
    assert.equal(run.status, state === "MEASURED_PASS" ? 0 : 1, run.stderr);
    assert.deepEqual(
      summary.results.filter((item) => item.path === PAGE).map((item) => item.performance),
      observed,
      "every measured row stays in the summary, in order",
    );
    assert.equal(summary.evaluation.warnings.some((text) => text.includes("performance median 88")), observed[1] === 87);
    assert.deepEqual(
      summary.performance_confirmations,
      observed.length > 1 ? [{ path: PAGE, performance: observed }] : [],
    );
    // The raw-evidence recompute finds each report by this name.
    assert.deepEqual(
      readdirSync(OUT).filter((name) => name.startsWith(`fixture-ordinary-${label}`)).sort(),
      observed.map((_, index) => `fixture-ordinary-${label}${index ? `-run-${index + 1}` : ""}.json`).sort(),
    );
    cleanup();
  }
} finally {
  cleanup();
  rmSync(work, { recursive: true, force: true });
}
console.log("OK confirmation_supervisor_adds_rows_only_after_a_low_first_run");

// The cap and the lab-only scope live in the supervisor.
const runner = readFileSync(join(ROOT, "scripts/site/run_lighthouse.mjs"), "utf8");
assert.equal(MAX_CONFIRMED_PAGES, 5);
assert.match(runner, /confirmsPerformance = !publicEdge && runtimeContracts\.length === 0/);
assert.match(runner, /confirmedPages\.length < MAX_CONFIRMED_PAGES/);
console.log("LIGHTHOUSE_CONFIRMATION_OK");
