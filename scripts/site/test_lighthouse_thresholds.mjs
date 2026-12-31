import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { execFileSync, spawnSync } from "node:child_process";
import {
  CLS_CAP,
  CONTENT_BYTES_CAP,
  LCP_MS_CAP,
  CRITICAL_MONEY_PATHS,
  DECLARED_CLS_MAX,
  assessLighthouseTargets as evaluateLighthouseResults,
  percentile75,
  readDeclaredBudget,
  seoScoreWithoutCrawlability,
  validateDeclaredBudget,
} from "./lighthouse_thresholds.mjs";
import { ROOT, deriveCoverage, loadPolicy } from "./interface_coverage.mjs";
import { lcpNetworkAllowanceMs } from "./lighthouse_payload.mjs";

const home = (run, performance, tbt_ms, longest_own_task_ms, extra = {}) => ({
  path: "/",
  run,
  performance,
  accessibility: extra.accessibility ?? 100,
  best_practices: extra.best_practices ?? 100,
  seo: extra.seo ?? 100,
  tbt_ms,
  longest_own_task_ms,
  lcp_ms: extra.lcp_ms ?? 1500,
  cls: extra.cls ?? 0,
  dom_elements: extra.dom_elements ?? 500,
  total_byte_weight: extra.total_byte_weight ?? 80 * 1024,
  content_byte_weight: extra.content_byte_weight ?? extra.total_byte_weight ?? 80 * 1024,
  lcp_network_allowance_ms: extra.lcp_network_allowance_ms ?? 0,
  font_display_score: extra.font_display_score ?? 1,
  image_aspect_ratio: 1,
  image_size_responsive: 1,
});

assert.equal(percentile75([55, 135, 42]), 135);

const passing = [home(1, 97, 55, 138), home(2, 95, 135, 185), home(3, 97, 42, 136)];
assert.deepEqual(evaluateLighthouseResults(passing, { homeRuns: 3 }), {
  ok: true,
  errors: [],
  home: {
    expected_runs: 3,
    observed_runs: 3,
    minimum_performance: 95,
    p75_tbt_ms: 135,
    maximum_own_long_task_ms: 185,
    minimum_lcp_ms: 1500,
    maximum_lcp_ms: 1500,
    maximum_lcp_net_ms: 1500,
    maximum_lcp_network_allowance_ms: 0,
    maximum_cls: 0,
  },
});

const criticalPage = (path, performance, cls, extra = {}) => ({
  path,
  run: 1,
  performance,
  accessibility: 100,
  best_practices: 100,
  seo: 100,
  tbt_ms: 40,
  longest_own_task_ms: 40,
  cls,
  lcp_ms: extra.lcp_ms ?? 1600,
  dom_elements: extra.dom_elements ?? 500,
  total_byte_weight: extra.total_byte_weight ?? 80 * 1024,
  content_byte_weight: extra.content_byte_weight ?? extra.total_byte_weight ?? 80 * 1024,
  font_display_score: extra.font_display_score ?? 1,
  ...extra,
  image_aspect_ratio: 1,
  image_size_responsive: 1,
});
assert.equal(
  evaluateLighthouseResults([...passing, criticalPage("/entregas/", 99, 0.06)], { homeRuns: 3 }).ok,
  false,
  "CLS above 0.05 must fail closed",
);
assert.equal(
  evaluateLighthouseResults([...passing, criticalPage("/entregas/", 94, 0)], { homeRuns: 3 }).ok,
  false,
  "critical route performance below 95 must fail closed",
);
assert.equal(
  evaluateLighthouseResults(
    [...passing, criticalPage("/entregas/", 95, 0, { lcp_ms: 2001 })],
    { homeRuns: 3 },
  ).ok,
  false,
  "critical route LCP above 2 seconds must fail closed",
);
assert.equal(
  evaluateLighthouseResults(
    [...passing, criticalPage("/entregas/", 95, 0, { tbt_ms: 201 })],
    { homeRuns: 3 },
  ).ok,
  false,
  "critical route TBT above 200ms must fail closed",
);
assert.equal(
  evaluateLighthouseResults(
    // /entregas/ carries its own catalogue budget, so prove the shared 800
    // default still fails closed on a money route that uses it.
    [...passing, criticalPage("/casos/", 95, 0, { dom_elements: 801 })],
    { homeRuns: 3 },
  ).ok,
  false,
  "critical route DOM above 800 elements must fail closed",
);
assert.equal(
  evaluateLighthouseResults(
    [...passing, criticalPage("/entregas/", 95, 0, { total_byte_weight: 150 * 1024 + 1 })],
    { homeRuns: 3 },
  ).ok,
  false,
  "critical route payload above 150 KiB must fail closed",
);
assert.equal(
  evaluateLighthouseResults(
    [
      ...passing,
      criticalPage("/entregas/", 99, 0, { run: 1 }),
      criticalPage("/entregas/", 99, 0, { run: 2 }),
    ],
    { homeRuns: 3, criticalRuns: 3 },
  ).ok,
  false,
  "missing critical-route repetition must fail closed",
);
const entregas = (performance) => ({
  path: "/entregas/",
  run: 1,
  performance,
  accessibility: 100,
  best_practices: 100,
  seo: 100,
  tbt_ms: 40,
  longest_own_task_ms: 80,
  lcp_ms: 1600,
  dom_elements: 500,
  total_byte_weight: 80 * 1024,
  content_byte_weight: 80 * 1024,
  font_display_score: 1,
  cls: 0,
  image_aspect_ratio: 1,
  image_size_responsive: 1,
});
assert.equal(
  evaluateLighthouseResults([...passing, entregas(95)], { homeRuns: 3, criticalRuns: 1 }).ok,
  true,
);
assert.equal(
  evaluateLighthouseResults([...passing, entregas(94)], { homeRuns: 3, criticalRuns: 1 }).ok,
  false,
  "/entregas/ performance 94 must fail the critical-route 95 floor",
);
assert.equal(
  evaluateLighthouseResults(
    [
      ...passing,
      {
        path: "/termos-de-uso/",
        run: 1,
        performance: 90,
        accessibility: 100,
        best_practices: 100,
        seo: 100,
        tbt_ms: 10,
        longest_own_task_ms: 20,
        lcp_ms: 1200,
        cls: 0,
        image_aspect_ratio: 1,
        image_size_responsive: 1,
      },
    ],
    { homeRuns: 3 },
  ).ok,
  true,
  "non-critical family performance floor stays 90",
);
assert.equal(
  evaluateLighthouseResults(
    [...passing, criticalPage("/ops/", 100, 0, { accessibility: 89, best_practices: 90, seo: 58 })],
    { homeRuns: 3, seoExemptPages: new Set(["/ops/"]) },
  ).ok,
  true,
  "seo-exempt noindex utilities are not scored on accessibility/SEO",
);
const runtimeNoindex = "/oportunidades/00394429000100-1-002200/2026/";
assert.equal(
  evaluateLighthouseResults(
    [...passing, criticalPage(runtimeNoindex, 100, 0, { seo: 70, seo_without_crawlability: 100 })],
    { homeRuns: 3, seoOnlyExemptPages: new Set([runtimeNoindex]) },
  ).ok,
  true,
  "a fully proven runtime NOINDEX route may waive only the aggregate SEO floor",
);
assert.equal(
  evaluateLighthouseResults(
    [...passing, criticalPage(runtimeNoindex, 100, 0, { seo: 70, seo_without_crawlability: 100, accessibility: 94 })],
    { homeRuns: 3, seoOnlyExemptPages: new Set([runtimeNoindex]) },
  ).ok,
  false,
  "runtime NOINDEX never waives accessibility",
);
assert.equal(
  evaluateLighthouseResults(
    [...passing, criticalPage(runtimeNoindex, 100, 0, { seo: 70, seo_without_crawlability: 100, best_practices: 94 })],
    { homeRuns: 3, seoOnlyExemptPages: new Set([runtimeNoindex]) },
  ).ok,
  false,
  "runtime NOINDEX never waives best practices",
);
assert.equal(
  evaluateLighthouseResults([...passing, criticalPage(runtimeNoindex, 100, 0, { seo: 70 })], { homeRuns: 3 }).ok,
  false,
  "an INDEX or otherwise unproven route still fails a low SEO score",
);
assert.equal(
  evaluateLighthouseResults(
    [...passing, criticalPage(runtimeNoindex, 100, 0, { seo: 70, seo_without_crawlability: 90 })],
    { homeRuns: 3, seoOnlyExemptPages: new Set([runtimeNoindex]) },
  ).ok,
  false,
  "runtime NOINDEX waives only is-crawlable, not another weighted SEO regression",
);
assert.equal(
  evaluateLighthouseResults(
    [...passing, criticalPage("/ops/", 100, 0, { accessibility: 89 })],
    { homeRuns: 3 },
  ).ok,
  false,
  "non-exempt pages still fail closed on accessibility",
);

for (const [name, rows] of [
  ["missing repetition", passing.slice(0, 2)],
  ["performance regression", [home(1, 97, 55, 138), home(2, 94, 80, 150), home(3, 97, 42, 136)]],
  ["accessibility regression", [home(1, 97, 55, 138), home(2, 97, 80, 150, { accessibility: 96 }), home(3, 97, 42, 136)]],
  ["best-practices regression", [home(1, 97, 55, 138), home(2, 97, 80, 150, { best_practices: 99 }), home(3, 97, 42, 136)]],
  ["SEO regression", [home(1, 97, 55, 138), home(2, 97, 80, 150, { seo: 99 }), home(3, 97, 42, 136)]],
  ["TBT regression", [home(1, 97, 30, 120), home(2, 97, 200, 150), home(3, 97, 220, 180)]],
  ["long-task regression", [home(1, 97, 30, 120), home(2, 97, 40, 201), home(3, 97, 35, 140)]],
  ["LCP regression", [home(1, 97, 55, 138, { lcp_ms: 2001 }), home(2, 95, 135, 185, { lcp_ms: 2100 }), home(3, 97, 42, 136, { lcp_ms: 2200 })]],
  ["LCP median-of-3 above budget", [home(1, 97, 55, 138, { lcp_ms: 1500 }), home(2, 95, 135, 185, { lcp_ms: 2001 }), home(3, 97, 42, 136, { lcp_ms: 2300 })]],
  ["CLS regression", [home(1, 97, 55, 138, { cls: 0.06 }), home(2, 95, 135, 185), home(3, 97, 42, 136)]],
]) {
  assert.equal(
    evaluateLighthouseResults(rows, { homeRuns: 3 }).ok,
    false,
    `${name} must fail closed`,
  );
}

// CI replaces summary.json with fresh measured evidence. Read the committed
// historical snapshot from the checked-out Git object, never the worktree's
// overwritten runtime report. The two must remain separate.
const committedSummary = JSON.parse(execFileSync(
  "git", ["show", "HEAD:docs/lighthouse-runs/summary.json"], { encoding: "utf8" },
));
const measuredSummary = JSON.parse(
  readFileSync(new URL("../../docs/lighthouse-runs/summary.json", import.meta.url), "utf8"),
);
const runnerSource = readFileSync(new URL("./run_lighthouse.mjs", import.meta.url), "utf8");
assert.match(
  runnerSource,
  /const FINAL_REPEATED_RUNS = 3;[\s\S]*configuredRuns \|\| FINAL_REPEATED_RUNS/,
  "the default Lighthouse command must collect the three runs required by final evidence",
);
assert.match(
  runnerSource,
  /diagnosticRunCount && !evidenceLabel[\s\S]*diagnostic-only and requires --label/,
  "a non-final run count must be explicitly labelled and cannot overwrite final evidence",
);
assert.match(
  runnerSource,
  /diagnostic completed; evidence is labelled and is not final/,
  "diagnostic evidence must not be reported as a passing final gate",
);
const unlabelledDiagnostic = spawnSync(
  process.execPath,
  [fileURLToPath(new URL("./run_lighthouse.mjs", import.meta.url)), "--runs=1"],
  { encoding: "utf8", env: { ...process.env, LH_HOME_RUNS: "" } },
);
assert.notEqual(
  unlabelledDiagnostic.status,
  0,
  "an explicit one-run diagnostic must not masquerade as final evidence",
);
assert.match(
  `${unlabelledDiagnostic.stdout}\n${unlabelledDiagnostic.stderr}`,
  /diagnostic-only and requires --label/,
  "the rejected diagnostic must explain how to keep its evidence separate",
);
assert.doesNotMatch(
  runnerSource,
  /retry:\s*["']home_lcp|retriesLeft|LH_HOME_LCP_MAX_MS/,
  "Lighthouse evidence must not discard a failing home run and retry for a favorable sample",
);
// The only permitted re-attempt is an instrument failure raised before any
// measurement existed; it must be bounded and must never replace a recorded
// row. These properties are asserted behaviourally in test_lighthouse_infra.mjs
// (the supervisor is driven against injected failures); what is checked here is
// that the runner keeps no in-process measurement path that could reintroduce
// them, and that a recorded row is never removed.
assert.doesNotMatch(runnerSource, /results\.(pop|splice)\(/, "a recorded row must never be discarded");
assert.doesNotMatch(
  runnerSource,
  /await lighthouse\(/,
  "the supervisor must not measure in its own process; every measurement runs in a disposable child",
);
assert.match(
  runnerSource,
  /runMeasurement\(/,
  "measurements must go through the supervised subprocess contract",
);
assert.match(
  runnerSource,
  /preflight: true[\s\S]*for \(const path of RUN_PAGES\)/,
  "a score-independent browser preflight must precede every measured matrix",
);
assert.match(
  runnerSource,
  /summary\.terminal_state[\s\S]*writeFileSync\(join\(OUT, summaryName\)/,
  "a terminal summary naming the run's outcome must be written on every path",
);
// The browser now lives in the disposable measurement child, so the isolation
// properties are asserted against that source.
const childSource = readFileSync(new URL("./lighthouse_measure_child.mjs", import.meta.url), "utf8");
assert.match(
  childSource,
  /--user-data-dir=\$\{profileDir\}/,
  "Chromium profiles must stay in the isolated temporary directory",
);
assert.match(
  childSource,
  /--disable-quic/,
  "the edge must be measured over the protocol Lantern models",
);
const interfaceCoverage = deriveCoverage({ policy: loadPolicy(), siteRoot: ROOT });
assert.equal(interfaceCoverage.lighthouse.runtime_families.length, 1);
assert.deepEqual(
  committedSummary.coverage.runtime_families,
  interfaceCoverage.lighthouse.runtime_families,
  "package evidence must declare the post-stage runtime family without marking it measured",
);
assert.equal(
  committedSummary.coverage.runtime_evidence,
  null,
  "the package matrix cannot claim evidence for an overlay that is added only during stage",
);
for (const runtimeFamily of interfaceCoverage.lighthouse.runtime_families) {
  const routePattern = new RegExp(runtimeFamily.route_pattern);
  assert(
    !(committedSummary.coverage.pages || []).some((path) => routePattern.test(path)),
    `package Lighthouse pages contain a virtual runtime representative for ${runtimeFamily.id}`,
  );
  assert(
    !(committedSummary.results || []).some((row) => routePattern.test(row.path)),
    `package Lighthouse rows claim runtime evidence for ${runtimeFamily.id}`,
  );
}
const seoExempt = new Set(interfaceCoverage.lighthouse.seo_exempt_pages || []);
const seoOnlyExempt = new Set(interfaceCoverage.lighthouse.seo_only_exempt_pages || []);
const historicalSeoOnlyExempt = new Set(committedSummary.coverage.seo_only_exempt_pages || []);
assert.deepEqual(historicalSeoOnlyExempt, new Set(["/noticias/contratos-publicos/"]),
  "the immutable November 19 Lighthouse snapshot must preserve its original noindex allowance");
assert.deepEqual(new Set([...seoOnlyExempt].filter((route) => !historicalSeoOnlyExempt.has(route))),
  // 2026-12-30: /contratar/ is noindex by design (the service page owns the
  // search intent). Only is-crawlable is excluded; both are measured in CI.
  new Set(["/contratar/decisao/", "/contratar/visita-tecnica-condominio/",
    "/ferramentas/analises-de-obra/", "/ferramentas/medir-planta-pdf/workbench/"]),
  "new noindex workspaces must receive live Lighthouse measurement");
const measuredPages = interfaceCoverage.lighthouse.pages.filter((path) => !seoExempt.has(path));
// The committed November 19 matrix is immutable. The current CI Lighthouse
// run measures additional canonical families from the live derived policy.
// A page that the snapshot measured under an SEO exemption (it was noindex
// then) has no historical SEO verdict to inherit. Once it becomes indexable
// it leaves the historical matrix and needs fresh CI measurement instead.
// A migrated canonical URL needs its own fresh evidence as well.
const historicalSeoExempt = new Set(committedSummary.coverage.seo_exempt_pages || []);
const historicalMeasuredPages = measuredPages.filter((path) =>
  (committedSummary.coverage.pages || []).includes(path) && !historicalSeoExempt.has(path));
const engineeringSoftwareMeasuredPages = [
  "/servicos/software-sob-medida-engenharia/",
  "/conteudos/automatizar-planilhas-de-engenharia/",
];
assert.deepEqual(
  measuredPages.filter((path) => !historicalMeasuredPages.includes(path)),
  [
    "/profissionais/",
    ...engineeringSoftwareMeasuredPages,
    "/conteudos/comparar-propostas-execucao-obra/",
    "/sequencias-tecnicas/",
    "/ferramentas/analises-de-obra/",
    "/conteudos/laudo-de-reforma/",
    "/projeto-estrutural-residencial/",
    "/projetos/infraestrutura/",
    "/ferramentas/converter-shp-geojson/",
    "/ferramentas/medir-planta-pdf/workbench/",
    "/contratar/visita-tecnica-condominio/",
    "/contratar/decisao/",
    "/conteudos/documentos-reequilibrio-obra-publica/",
  ],
  "CI must measure each current addition and migrated canonical outside the historical matrix",
);
const expectedRows = historicalMeasuredPages.flatMap((path) =>
  CRITICAL_MONEY_PATHS.has(path)
    ? [`${path}#1`, `${path}#2`, `${path}#3`]
    : [`${path}#1`],
);
const committedMeasured = new Set(
  (committedSummary.results || [])
    .filter((row) => historicalMeasuredPages.includes(row.path))
    .map((row) => `${row.path}#${row.run}`),
);
assert.deepEqual(
  [...committedMeasured].sort(),
  expectedRows.sort(),
  "committed Lighthouse evidence must cover the measured (non-seo-exempt) CI matrix",
);
for (const path of historicalMeasuredPages) {
  assert(
    (committedSummary.coverage.pages || []).includes(path),
    `committed evidence missing measured page ${path}`,
  );
}
assert.deepEqual(
  committedSummary.coverage.thresholds,
  interfaceCoverage.lighthouse.thresholds,
  "committed evidence must preserve the declared thresholds",
);
const committedEvaluation = evaluateLighthouseResults(committedSummary.results, {
  homeRuns: 3,
  criticalRuns: 3,
  imageGatePages: new Set(committedSummary.coverage.image_gate_pages),
  seoExemptPages: new Set(committedSummary.coverage.seo_exempt_pages),
  seoOnlyExemptPages: new Set(committedSummary.coverage.seo_only_exempt_pages || []),
  thresholds: committedSummary.coverage.thresholds,
});
assert.deepEqual(
  committedSummary.evaluation,
  committedEvaluation,
  "committed Lighthouse summary must be recomputable from its rows",
);
const liveMeasuredEvaluation = evaluateLighthouseResults(
  (committedSummary.results || []).filter((row) => historicalMeasuredPages.includes(row.path)),
  {
    homeRuns: 3,
    criticalRuns: 3,
    imageGatePages: new Set(interfaceCoverage.lighthouse.image_gate_pages),
    seoExemptPages: seoExempt,
    seoOnlyExemptPages: seoOnlyExempt,
    thresholds: interfaceCoverage.lighthouse.thresholds,
  },
);
assert.equal(
  liveMeasuredEvaluation.ok,
  true,
  `measured (non-seo-exempt) committed rows must pass current gates: ${liveMeasuredEvaluation.errors.join("; ")}`,
);

// Fresh evidence is independently recomputed and must cover every current
// representative, including the new noindex workspace. Historical assertions
// above continue to protect the original November snapshot unchanged.
if (process.env.LH_REQUIRE_RAW_EVIDENCE === "1") {
  assert.deepEqual(
    new Set(measuredSummary.coverage.pages || []),
    new Set(interfaceCoverage.lighthouse.pages || []),
    "fresh Lighthouse evidence must cover the full current interface matrix",
  );
  assert.deepEqual(
    new Set(measuredSummary.coverage.seo_only_exempt_pages || []),
    seoOnlyExempt,
    "fresh Lighthouse evidence must preserve the current noindex classifications",
  );
  const measuredEvaluation = evaluateLighthouseResults(measuredSummary.results, {
    measuredPages: measuredSummary.coverage.measured_pages,
    homeRuns: 3,
    criticalRuns: 3,
    imageGatePages: new Set(measuredSummary.coverage.image_gate_pages),
    seoExemptPages: new Set(measuredSummary.coverage.seo_exempt_pages),
    seoOnlyExemptPages: new Set(measuredSummary.coverage.seo_only_exempt_pages || []),
    thresholds: measuredSummary.coverage.thresholds,
  });
  assert.deepEqual(measuredSummary.evaluation, measuredEvaluation,
    "fresh Lighthouse verdict must be recomputable from the raw measured rows");
  assert.equal(measuredEvaluation.ok, true,
    `fresh Lighthouse gates failed: ${measuredEvaluation.errors.join("; ")}`);
  assert(
    measuredSummary.results.some((row) => row.path === "/ferramentas/analises-de-obra/" && row.run === 1),
    "the new workspace must have real Lighthouse evidence",
  );
  assert(
    measuredSummary.results.some((row) => row.path === "/ferramentas/medir-planta-pdf/workbench/" && row.run === 1),
    "the runtime workbench must have real Lighthouse evidence",
  );
  const marketplaceRow = measuredSummary.results.find((row) => row.path === "/profissionais/" && row.run === 1);
  assert(marketplaceRow, "the newly indexable marketplace must have real Lighthouse evidence");
  assert(marketplaceRow.seo >= interfaceCoverage.lighthouse.thresholds.seo,
    `the newly indexable marketplace must pass the SEO gate live: seo ${marketplaceRow.seo}`);
  for (const path of engineeringSoftwareMeasuredPages) {
    const row = measuredSummary.results.find((entry) => entry.path === path && entry.run === 1);
    assert(row, `${path} must have fresh Lighthouse evidence`);
    assert(row.seo >= interfaceCoverage.lighthouse.thresholds.seo, `${path} must pass the SEO gate live`);
  }
}
for (const row of process.env.LH_REQUIRE_RAW_EVIDENCE === "1" ? measuredSummary.results : []) {
  assert.equal(row.status, undefined, `committed Lighthouse evidence contains an error for ${row.path}`);
  const slug = row.path === "/" ? "home" : row.path.replace(/\//g, "_").replace(/^_|_$/g, "");
  // Run 1 of an ordinary page has no suffix; its confirmation runs do.
  const filename = CRITICAL_MONEY_PATHS.has(row.path) || row.run > 1
    ? `${slug}-run-${row.run}.json`
    : `${slug}.json`;
  const report = JSON.parse(
    readFileSync(new URL(`../../docs/lighthouse-runs/${filename}`, import.meta.url), "utf8"),
  );
  const categories = report.categories || {};
  const audits = report.audits || {};
  if (seoOnlyExempt.has(row.path)) {
    assert.equal(row.seo_without_crawlability, seoScoreWithoutCrawlability(categories.seo, audits),
      `summary.json narrow SEO score does not match ${filename}`);
  }
  const ownLongTasks = (audits["long-tasks"]?.details?.items || [])
    .filter((item) => String(item.url || "").startsWith(measuredSummary.base))
    .map((item) => Number(item.duration) || 0);
  const expected = {
    performance: Math.round((categories.performance?.score || 0) * 100),
    accessibility: Math.round((categories.accessibility?.score || 0) * 100),
    best_practices: Math.round((categories["best-practices"]?.score || 0) * 100),
    seo: Math.round((categories.seo?.score || 0) * 100),
    tbt_ms: audits["total-blocking-time"]?.numericValue,
    lcp_ms: audits["largest-contentful-paint"]?.numericValue,
    cls: audits["cumulative-layout-shift"]?.numericValue,
    longest_own_task_ms: Math.max(0, ...ownLongTasks),
    dom_elements: audits["dom-size-insight"]?.numericValue,
    total_byte_weight: audits["total-byte-weight"]?.numericValue,
    render_blocking_savings_ms: audits["render-blocking-insight"]?.metricSavings?.LCP || 0,
    image_delivery_savings_bytes:
      audits["image-delivery-insight"]?.details?.debugData?.wastedBytes || 0,
    font_display_score: audits["font-display-insight"]?.score,
    benchmark_index: report.environment?.benchmarkIndex,
  };
  for (const [field, value] of Object.entries(expected)) {
    assert.equal(
      row[field],
      value,
      `summary.json ${field} does not match ${filename}`,
    );
  }
  // The budgets moved to derived quantities; they must stay recomputable.
  const runtimeMode = Boolean(measuredSummary.coverage?.runtime_evidence);
  assert.equal(
    row.lcp_network_allowance_ms,
    lcpNetworkAllowanceMs({ audits, runtimeMode }).allowance_ms,
    `summary.json lcp_network_allowance_ms does not match ${filename}`,
  );
  assert.ok(Array.isArray(row.payload_details) && row.payload_details.length === row.payload_requests, `summary.json payload_details missing for ${row.path}`);
  assert.equal(
    row.content_byte_weight,
    row.payload_details.reduce((sum, item) => sum + item.content_bytes, 0),
    `summary.json content_byte_weight is not the sum of its persisted requests for ${row.path}`,
  );
  const firstParty = new Set((audits["network-requests"]?.details?.items || []).filter((item) => item.statusCode === 200 && String(item.url).startsWith(measuredSummary.base)).map((item) => item.url));
  assert.equal(row.payload_details.length, firstParty.size, `summary.json payload_details do not cover the artifact's first-party requests for ${row.path}`);
}

// --- #508: the CLS budget is one declared number, enforced on live Chrome ---
//
// `performance_budget.cls_max` in data/site/design-system.json is read here and
// applied to the rows `npm run test:lighthouse` produces from headless Chrome
// against the built _site. scripts/site/audit_performance.py reads the same key
// and applies it to the committed rows in docs/lighthouse-runs/summary.json.
// Nothing below hardcodes 0.05 as the source of truth.
{
  const declared = JSON.parse(
    readFileSync(new URL("../../data/site/design-system.json", import.meta.url), "utf8"),
  ).performance_budget;
  assert.equal(
    DECLARED_CLS_MAX,
    declared.cls_max,
    "the CLS gate must read design-system.json, not a hardcoded literal",
  );
  assert.equal(readDeclaredBudget().clsMax, declared.cls_max);
  assert.ok(declared.cls_max <= CLS_CAP, "cls_max must not be loosened past the release gate");
  assert.ok(
    Number.isFinite(declared.font_total_gzip_kb_max) && Number.isFinite(declared.font_files_max),
    "the font budget keys must exist alongside cls_max",
  );

  // A declaration that loosens or removes the gate must not load at all.
  assert.throws(
    () => validateDeclaredBudget({ cls_max: CLS_CAP + 0.01 }),
    /exceeds cap/,
    "raising cls_max above the release gate must fail closed",
  );
  assert.throws(
    () => validateDeclaredBudget({}),
    /cls_max is missing/,
    "a performance_budget without cls_max must fail closed",
  );

  // And the declared number must actually bite on a measured row.
  const row = (cls) => ({
    path: "/entregas/",
    run: 1,
    performance: 100,
    accessibility: 100,
    best_practices: 100,
    seo: 100,
    tbt_ms: 10,
    longest_own_task_ms: 10,
    lcp_ms: 1000,
    dom_elements: 500,
    total_byte_weight: 1000,
    content_byte_weight: 1000,
    font_display_score: 1,
    image_aspect_ratio: 1,
    image_size_responsive: 1,
    cls,
  });
  const clsErrors = (cls, options = {}) =>
    evaluateLighthouseResults([row(cls)], { homeRuns: 0, criticalRuns: 1, ...options })
      .errors.filter((error) => error.startsWith("/entregas/: CLS"));
  assert.equal(clsErrors(DECLARED_CLS_MAX).length, 0, "a row exactly on the budget passes");
  assert.ok(clsErrors(DECLARED_CLS_MAX + 0.01).length > 0, "a row above the budget must fail");
  // Tightening the declaration tightens the gate, with no other edit.
  assert.ok(
    clsErrors(0.02, { clsMax: 0.01 }).length > 0,
    "a tighter declared cls_max must reject a row the looser one accepted",
  );
  assert.equal(clsErrors(0.02, { clsMax: 0.03 }).length, 0);
  console.log("OK declared_cls_budget_is_read_and_bites");
}

// --- 2026-09-10: payload is CONTENT bytes; LCP carries a measured network allowance ---
{
  const row = (extra) => criticalPage("/entregas/", 100, 0, extra);
  const payloadErrors = (extra) =>
    evaluateLighthouseResults([row(extra)], { homeRuns: 0, criticalRuns: 1 })
      .errors.filter((error) => error.includes("payload"));
  // Headers are not content: the same artifact must pass with any header overhead.
  assert.equal(payloadErrors({ total_byte_weight: 201033, content_byte_weight: 150000 }).length, 0,
    "header overhead in transferSize must not fail the content budget");
  assert.ok(payloadErrors({ total_byte_weight: 150000, content_byte_weight: 153601 }).length > 0,
    "content above the budget fails even when transfer is small");
  assert.ok(payloadErrors({ total_byte_weight: 150000, content_byte_weight: undefined }).length > 0,
    "a row without a content measurement fails closed");
  assert.equal(payloadErrors({ total_byte_weight: 150000, content_byte_weight: 153600 }).length, 0,
    "a row exactly on the content budget passes");
  const lcpErrors = (extra) =>
    evaluateLighthouseResults([row(extra)], { homeRuns: 0, criticalRuns: 1 })
      .errors.filter((error) => error.includes("critical LCP"));
  assert.ok(lcpErrors({ lcp_ms: 2400 }).length > 0, "lab mode: no allowance, 2400 fails");
  assert.equal(lcpErrors({ lcp_ms: 2400, lcp_network_allowance_ms: 500 }).length, 0,
    "runtime mode: the measured network allowance is subtracted");
  assert.ok(lcpErrors({ lcp_ms: 2600, lcp_network_allowance_ms: 500 }).length > 0,
    "the allowance never hides an artifact regression");
  assert.match(lcpErrors({ lcp_ms: 2600, lcp_network_allowance_ms: 500 })[0], /network allowance 500ms/);
  // The aggregated home gate applies the same allowance (runtime run 34517284468
  // failed only here: per-row LCP passed net of allowance, the home maximum did not).
  const homeRuns = [home(1, 98, 55, 100, { lcp_ms: 1835, lcp_network_allowance_ms: 606 }), home(2, 98, 62, 112, { lcp_ms: 2264, lcp_network_allowance_ms: 599 }), home(3, 98, 60, 100, { lcp_ms: 2258, lcp_network_allowance_ms: 598 })];
  const homeEval = evaluateLighthouseResults(homeRuns, { homeRuns: 3 });
  assert.equal(homeEval.errors.filter((e) => e.includes("LCP")).length, 0, JSON.stringify(homeEval.errors));
  assert.equal(homeEval.home.maximum_lcp_net_ms, 2264 - 599);
  const homeRegressed = evaluateLighthouseResults(homeRuns.map((r) => ({ ...r, lcp_ms: r.lcp_ms + 400 })), { homeRuns: 3 });
  assert.ok(homeRegressed.errors.some((e) => e.startsWith("home: LCP")), "the home gate still bites net of allowance");
  // The declared numbers are ceilings: loosening throws, tightening bites.
  const declared = JSON.parse(readFileSync(new URL("../../data/site/design-system.json", import.meta.url), "utf8")).performance_budget;
  assert.equal(declared.critical_content_bytes_max, CONTENT_BYTES_CAP);
  assert.equal(declared.critical_lcp_max_ms, LCP_MS_CAP);
  assert.throws(() => validateDeclaredBudget({ ...declared, critical_content_bytes_max: CONTENT_BYTES_CAP + 1 }), /exceeds cap/);
  assert.throws(() => validateDeclaredBudget({ ...declared, critical_lcp_max_ms: LCP_MS_CAP + 1 }), /exceeds cap/);
  assert.throws(() => validateDeclaredBudget({ ...declared, budget_notes: { ...declared.budget_notes, content_bytes: "" } }), /justification/);
  assert.ok(payloadErrors({ content_byte_weight: 140000 }).length === 0);
  assert.ok(evaluateLighthouseResults([row({ content_byte_weight: 140000 })], { homeRuns: 0, criticalRuns: 1, criticalByteWeightMax: 130000 })
    .errors.some((error) => error.includes("payload")), "a tighter declared content budget must bite");
  // Fail closed on missing measurements (run 34517284468 failed only on CLS:
  // a row that lost its CLS or performance audit must not pass silently).
  const missingCls = evaluateLighthouseResults([{ ...home(1, 98, 55, 100), cls: undefined }, home(2, 98, 55, 100), home(3, 98, 55, 100)], { homeRuns: 3 });
  assert.ok(missingCls.errors.some((e) => /CLS was not measured|home: CLS/.test(e)), JSON.stringify(missingCls.errors));
  const missingPerf = evaluateLighthouseResults([home(1, undefined, 55, 100), home(2, 98, 55, 100), home(3, 98, 55, 100)], { homeRuns: 3 });
  assert.ok(missingPerf.errors.some((e) => /performance was not measured|minimum performance/.test(e)), JSON.stringify(missingPerf.errors));
  const nanLcp = evaluateLighthouseResults([{ ...home(1, 98, 55, 100), lcp_ms: NaN }, home(2, 98, 55, 100), home(3, 98, 55, 100)], { homeRuns: 3, criticalPaths: new Set(["/entregas/"]) });
  assert.ok(nanLcp.errors.some((e) => e.startsWith("home: LCP")), "a home row without LCP fails the aggregate even outside the critical set");
  console.log("OK content_bytes_and_network_allowance");
}

// --- 2026-12-30: the median of the three critical runs meets the LCP budget ---
{
  const PATH = "/ferramentas/diagnostico-defesa-margem/";
  const lcp = (values, extra = {}) => values.map((lcp_ms, index) => ({ ...criticalPage(PATH, 99, 0, { lcp_ms, ...extra }), run: index + 1 }));
  const evaluate = (rows) => evaluateLighthouseResults([...passing, ...rows], { homeRuns: 3, criticalRuns: 3 });
  for (const [values, ok, why] of [
    [[1052.7, 1050.8, 2135.8], true, "the isolated jump of run 52693454116 does not decide"],
    [[2000, 1000, 9000], true, "the median exactly on the budget passes"],
    [[1051, 2001, 2136], false, "a route slow in two of three runs fails"],
    [[2100, 2100, 2100], false, "a slow route fails"],
    [[1051, 2136], false, "an unfinished measurement fails closed"],
    [[1051, 1051, 1051, 2136], false, "sampling beyond the fixed count fails closed"],
    [[1051, 1051, undefined], false, "a row without LCP fails closed"],
  ]) assert.equal(evaluate(lcp(values)).ok, ok, `${values}: ${why}`);
  assert.match(evaluate(lcp([1051, 2001, 2136])).errors.join(), /critical LCP median of 1051ms, 2001ms, 2136ms > 2000ms/);
  const [first, second] = lcp([1051, 1051]);
  assert.equal(evaluate([first, second, { path: PATH, run: 3, error: "INVALID" }]).ok, false, "an errored run fails closed");
  // Two rows only: the worst decides, even when the count itself is accepted.
  assert.equal(evaluateLighthouseResults([...passing, ...lcp([1051, 2136])], { homeRuns: 3, criticalRuns: 2 }).ok, false);
  // The median is for LCP alone.
  for (const extra of [{ tbt_ms: 201 }, { cls: 0.06 }, { performance: 94 }, { dom_elements: 801 }]) {
    const rows = lcp([1051, 1051, 1051]);
    Object.assign(rows[2], extra);
    assert.equal(evaluate(rows).ok, false, `one row still fails: ${JSON.stringify(extra)}`);
  }
  const homeOf = (...values) => evaluateLighthouseResults(values.map((lcp_ms, index) => home(index + 1, 98, 55, 100, { lcp_ms })), { homeRuns: 3 });
  const jump = homeOf(2074, 1201, 1201);
  assert.equal(jump.ok, true, JSON.stringify(jump.errors));
  assert.equal(jump.home.maximum_lcp_net_ms, 2074, "the high row stays visible in the evidence");
  assert.ok(homeOf(2074, 2074, 1201).errors.some((error) => error.startsWith("home: LCP")));
  console.log("OK critical_lcp_median_ignores_one_jump_and_fails_closed");
}

console.log("LIGHTHOUSE_THRESHOLDS_OK");

// Per-route DOM budget: /entregas/ is the catalogue, so its element count
// scales with the published inventory rather than page weight. Every other
// money route must keep the shared 800 budget.
{
  const base = {
    performance: 100, lcp_ms: 1000, tbt_ms: 10, total_byte_weight: 1000, content_byte_weight: 1000,
    accessibility: 100, best_practices: 100, seo: 100,
  };
  const domErrors = (path, dom) => {
    const out = evaluateLighthouseResults(
      [{ ...base, path, dom_elements: dom }],
      { criticalRoutes: new Set([path]), homeRuns: 1, criticalRuns: 1 },
    );
    const errors = Array.isArray(out) ? out : out.errors || [];
    return errors.filter((e) => String(e).includes("DOM"));
  };
  // 1063 e a contagem real medida pelo Lighthouse na rota depois da remocao do
  // wrapper capability-item__copy e do <small> redundante (2026-08-30); 1101 e
  // um elemento acima do teto de 1100. As duas sondas cercam o orcamento, entao
  // ele continua mordendo e nao pode ser elevado sem que este teste seja movido
  // junto, de proposito e a vista.
  assert.equal(domErrors("/entregas/", 1063).length, 0, "entregas within its catalogue budget");
  assert.ok(domErrors("/entregas/", 1101).length > 0, "entregas budget still fails closed");
  assert.equal(domErrors("/casos/", 700).length, 0, "other money routes pass under 800");
  assert.ok(domErrors("/casos/", 850).length > 0, "other money routes keep the 800 budget");
  console.log("OK per_route_dom_budget");
}
