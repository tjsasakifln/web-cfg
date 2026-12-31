import { readFileSync } from "node:fs";

/**
 * CLS budget (issue #508).
 *
 * `performance_budget.cls_max` in data/site/design-system.json is the single
 * declared number. It is enforced in two places against two different
 * measurements, and neither of them is a guess:
 *
 *  - here, against the live headless-Chrome run CI performs on the built _site
 *    (`npm run test:lighthouse`, then `LH_REQUIRE_RAW_EVIDENCE=1 npm run
 *    test:lighthouse-gates`);
 *  - in scripts/site/audit_performance.py, against the committed rows in
 *    docs/lighthouse-runs/summary.json, per route.
 *
 * CLS_CAP mirrors the Python cap: the declaration may tighten the release gate
 * that already exists, never loosen it.
 */
export const CLS_CAP = 0.05;
// Content payload and LCP budgets for the critical money routes. Like CLS_CAP,
// these are CEILINGS: data/site/design-system.json may declare a tighter
// number, never a looser one. Loosening requires editing this file, in a
// reviewed commit, together with the justification in budget_notes.
export const CONTENT_BYTES_CAP = 150 * 1024;
export const LCP_MS_CAP = 2000;
const DESIGN_SYSTEM_URL = new URL("../../data/site/design-system.json", import.meta.url);

/** Read and validate the declared budget. Fail closed on a missing or raised key. */
export function readDeclaredBudget(url = DESIGN_SYSTEM_URL) {
  return validateDeclaredBudget(
    JSON.parse(readFileSync(url, "utf8")).performance_budget || {},
  );
}

/** Pure validation, so a negative test can drive it without touching disk. */
export function validateDeclaredBudget(budget) {
  const clsMax = Number(budget.cls_max);
  if (!Number.isFinite(clsMax)) {
    throw new Error("design-system.json performance_budget.cls_max is missing");
  }
  if (clsMax > CLS_CAP) {
    throw new Error(`declared cls_max ${clsMax} exceeds cap ${CLS_CAP}`);
  }
  const contentBytesMax = Number(budget.critical_content_bytes_max);
  if (!Number.isFinite(contentBytesMax)) {
    throw new Error("design-system.json performance_budget.critical_content_bytes_max is missing");
  }
  if (contentBytesMax > CONTENT_BYTES_CAP) {
    throw new Error(`declared critical_content_bytes_max ${contentBytesMax} exceeds cap ${CONTENT_BYTES_CAP}`);
  }
  const lcpMax = Number(budget.critical_lcp_max_ms);
  if (!Number.isFinite(lcpMax)) {
    throw new Error("design-system.json performance_budget.critical_lcp_max_ms is missing");
  }
  if (lcpMax > LCP_MS_CAP) {
    throw new Error(`declared critical_lcp_max_ms ${lcpMax} exceeds cap ${LCP_MS_CAP}`);
  }
  const notes = budget.budget_notes || {};
  for (const key of ["content_bytes", "lcp"]) {
    if (typeof notes[key] !== "string" || notes[key].trim().length < 40) {
      throw new Error(`design-system.json performance_budget.budget_notes.${key} must record the justification of the declared number`);
    }
  }
  return { clsMax, contentBytesMax, lcpMax };
}

const DECLARED = readDeclaredBudget();
export const DECLARED_CLS_MAX = DECLARED.clsMax;
export const DECLARED_CONTENT_BYTES_MAX = DECLARED.contentBytesMax;
export const DECLARED_LCP_MAX_MS = DECLARED.lcpMax;

export function percentile75(values) {
  const ordered = values
    .filter((value) => Number.isFinite(value))
    .slice()
    .sort((a, b) => a - b);
  if (!ordered.length) return null;
  return ordered[Math.ceil(ordered.length * 0.75) - 1];
}

export const CRITICAL_MONEY_PATHS = new Set([
  "/",
  "/entregas/",
  "/conteudos/documentos-reequilibrio-obra-publica/",
  "/diretoria-b2g/",
  "/ferramentas/diagnostico-defesa-margem/",
  "/diagnostico-b2g-expansao/",
  "/casos/",
  "/especialista/tiago-jun-sasaki/",
]);

/**
 * Confirmation of an isolated low performance score (2026-12-28).
 *
 * An ordinary page is measured once. On that day two CI runs
 * failed on three different pages (scores 85, 87 and 88, each with a single
 * 0.55-0.73 s main-thread stall) that scored 100 in the neighbouring runs. One
 * sample cannot tell a stalled runner from a slow page, so an ordinary page
 * below the floor is measured again until it has exactly CONFIRMATION_RUNS
 * rows, and the MEDIAN of all of them, first one included, meets the same
 * floor or the gate fails.
 *
 * What keeps this from being a retry for a favorable sample: every row stays in
 * the summary, the number of rows is fixed in advance, a page that passed is
 * never measured again, and every other budget still applies to each row.
 * Critical money routes keep their three runs and their worst-run rule, except
 * for LCP: see judgeLcp.
 */
export const CONFIRMATION_RUNS = 3;
/** Above this many low pages the slowdown is not isolated: no more are
 * confirmed and their first score stands as the failure. */
export const MAX_CONFIRMED_PAGES = 5;

/**
 * LCP verdict of one critical route over all of its rows (2026-12-30).
 *
 * The simulated LCP jumps between two values on an unchanged artifact: in the
 * three qualifications of 8e66505da, /ferramentas/diagnostico-defesa-margem/
 * gave 1053, 1051 and 2136 ms and /diagnostico-b2g-expansao/ gave 1201, 2014
 * and 1200 ms, while Chrome really painted the high ones at 59 and 135 ms. With
 * the worst run deciding, one such jump blocked the release.
 *
 * With exactly CONFIRMATION_RUNS measured rows the MEDIAN meets the budget, so
 * a route that is slow in two of three runs still fails. Any other number of
 * rows, or a row without a finite LCP, falls back to the worst value (NaN when
 * unmeasured), which fails closed. The rows are fixed in advance and all of
 * them stay in the summary; the budget itself does not move.
 */
export function judgeLcp(rows) {
  const net = rows.map((row) => (Number.isFinite(row.lcp_ms) ? row.lcp_ms : NaN)
    - (Number(row.lcp_network_allowance_ms) || 0));
  if (!net.length) return { rule: "worst", net_ms: null };
  if (net.length !== CONFIRMATION_RUNS || !net.every(Number.isFinite)) {
    return { rule: "worst", net_ms: Math.max(...net) };
  }
  return { rule: "median", net_ms: net.slice().sort((a, b) => a - b)[(CONFIRMATION_RUNS - 1) / 2] };
}

function lcpFailure(rows, maxMs) {
  const { rule, net_ms: netMs } = judgeLcp(rows);
  if (netMs !== null && netMs <= maxMs) return null;
  const measured = rows.map((row) => {
    const allowance = Number(row.lcp_network_allowance_ms) || 0;
    return `${row.lcp_ms}ms${allowance ? ` (network allowance ${allowance}ms)` : ""}`;
  });
  return `${rule} of ${measured.join(", ") || "no runs"}`;
}

export function needsPerformanceConfirmation(row, options = {}) {
  const floor = Number(options.performanceFloor ?? 90);
  const criticalPaths = options.criticalPaths || CRITICAL_MONEY_PATHS;
  return !row.error
    && row.run === 1
    && !criticalPaths.has(row.path)
    && Number.isFinite(row.performance)
    && row.performance < floor;
}

/** Performance verdict of one ordinary page over all of its rows. */
function ordinaryPerformanceErrors(path, rows, floor) {
  const scores = rows.map((row) => row.performance);
  if (rows.length === 1) {
    return scores[0] < floor ? [`${path}: performance ${scores[0]} < ${floor}`] : [];
  }
  const ordered = rows.every((row, index) => !row.error && row.run === index + 1);
  if (rows.length !== CONFIRMATION_RUNS || !ordered || !scores.every(Number.isFinite)) {
    return [`${path}: performance confirmation requires exactly ${CONFIRMATION_RUNS} measured runs, observed ${rows.filter((row) => !row.error).length} of ${rows.length}`];
  }
  if (scores[0] >= floor) {
    return [`${path}: performance was repeated although the first run (${scores[0]}) met ${floor}`];
  }
  const median = scores.slice().sort((a, b) => a - b)[(CONFIRMATION_RUNS - 1) / 2];
  return median < floor
    ? [`${path}: performance median ${median} of ${scores.join(", ")} < ${floor}`]
    : [];
}

export function seoScoreWithoutCrawlability(category, audits) {
  const refs = (category?.auditRefs || []).filter(
    (ref) => ref.id !== "is-crawlable" && Number(ref.weight) > 0,
  );
  if (refs.some((ref) => {
    const audit = audits?.[ref.id];
    return !audit || (!Number.isFinite(audit.score) && audit.scoreDisplayMode !== "notApplicable");
  })) return null;
  const scored = refs.filter((ref) => Number.isFinite(audits[ref.id]?.score));
  const weight = scored.reduce((total, ref) => total + Number(ref.weight), 0);
  if (weight <= 0) return null;
  return Math.round(100 * scored.reduce(
    (total, ref) => total + Number(ref.weight) * Number(audits[ref.id].score),
    0,
  ) / weight);
}

/**
 * A page is unusable when even its best run takes this long to paint its main
 * content or blocks the main thread this long, or when it could not be measured
 * at all. This is the only speed criterion that blocks (founder decision,
 * 31/12/2026). Every other target below is a warning.
 */
export const UNUSABLE_LCP_MS = 6000;
export const UNUSABLE_TBT_MS = 3000;

export function evaluateLighthouseResults(results, options = {}) {
  const errors = [];
  const paths = new Set([...results.map((row) => row.path), ...(options.measuredPages || [])]);
  if (!paths.size) errors.push("no page was measured");
  for (const path of paths) {
    const rows = results.filter((row) => row.path === path && !row.error
      && Number.isFinite(row.lcp_ms) && Number.isFinite(row.tbt_ms));
    if (!rows.length) {
      errors.push(`${path}: no completed measurement`);
      continue;
    }
    const lcp = Math.min(...rows.map((row) => row.lcp_ms - (Number(row.lcp_network_allowance_ms) || 0)));
    const tbt = Math.min(...rows.map((row) => row.tbt_ms));
    if (lcp > UNUSABLE_LCP_MS) errors.push(`${path}: best LCP ${lcp}ms > ${UNUSABLE_LCP_MS}ms`);
    if (tbt > UNUSABLE_TBT_MS) errors.push(`${path}: best TBT ${tbt}ms > ${UNUSABLE_TBT_MS}ms`);
  }
  const targets = assessLighthouseTargets(results, options);
  return { ok: errors.length === 0, errors, warnings: targets.errors, home: targets.home };
}

/** Quality targets. Reported as warnings; they do not stop a release. */
export function assessLighthouseTargets(results, options = {}) {
  const homeRuns = Number(options.homeRuns || 1);
  const imageGatePages = options.imageGatePages || new Set();
  const seoExemptPages = options.seoExemptPages || new Set();
  const seoOnlyExemptPages = options.seoOnlyExemptPages || new Set();
  const criticalRoutes = options.criticalRoutes || new Set(["/entregas/"]);
  const criticalPaths = options.criticalPaths || CRITICAL_MONEY_PATHS;
  const criticalPerformance = Number(options.criticalPerformance || 95);
  const homeLcpMaxMs = Number(options.homeLcpMaxMs || DECLARED_LCP_MAX_MS);
  const homeClsMax = Number(options.homeClsMax ?? DECLARED_CLS_MAX);
  const clsMax = Number(options.clsMax ?? DECLARED_CLS_MAX);
  const thresholds = {
    performance: 90,
    accessibility: 95,
    best_practices: 95,
    seo: 95,
    ...(options.thresholds || {}),
  };
  const errors = [];

  for (const row of results) {
    if (row.error) {
      errors.push(`${row.path} run ${row.run || 1}: ${row.error}`);
      continue;
    }
    if (!seoExemptPages.has(row.path) && !Number.isFinite(row.accessibility)) {
      errors.push(`${row.path}: accessibility was not measured`);
    } else if (!seoExemptPages.has(row.path) && row.accessibility < thresholds.accessibility) {
      errors.push(`${row.path}: accessibility ${row.accessibility} < ${thresholds.accessibility}`);
    }
    if (!seoExemptPages.has(row.path) && !Number.isFinite(row.best_practices)) {
      errors.push(`${row.path}: best-practices was not measured`);
    } else if (!seoExemptPages.has(row.path) && row.best_practices < thresholds.best_practices) {
      errors.push(`${row.path}: best-practices ${row.best_practices} < ${thresholds.best_practices}`);
    }
    const seoScore = seoOnlyExemptPages.has(row.path) ? row.seo_without_crawlability : row.seo;
    if (!seoExemptPages.has(row.path) && !Number.isFinite(seoScore)) {
      errors.push(`${row.path}: SEO score was not measured`);
    } else if (!seoExemptPages.has(row.path) && seoScore < thresholds.seo) {
      errors.push(`${row.path}: seo ${seoScore} < ${thresholds.seo}`);
    }
    if (row.path !== "/" && (criticalPaths.has(row.path) || criticalRoutes.has(row.path))) {
      const floor = criticalRoutes.has(row.path)
        ? Math.max(thresholds.performance, criticalPerformance)
        : thresholds.performance;
      if (row.performance < floor) {
        errors.push(`${row.path}: performance ${row.performance} < ${floor}`);
      }
    }
    // Fail closed: a row without a CLS or performance measurement is not a pass.
    if (!Number.isFinite(row.cls)) {
      errors.push(`${row.path}: CLS was not measured`);
    } else if (row.cls > clsMax) {
      errors.push(`${row.path}: CLS ${row.cls} > ${clsMax}`);
    }
    if (!Number.isFinite(row.performance)) {
      errors.push(`${row.path}: performance was not measured`);
    }
    if (
      imageGatePages.has(row.path)
      && (row.image_aspect_ratio !== 1 || row.image_size_responsive !== 1)
    ) {
      errors.push(`${row.path}: responsive image audit failed`);
    }
  }

  const ordinaryRows = new Map();
  for (const row of results) {
    if (row.path === "/" || criticalPaths.has(row.path) || criticalRoutes.has(row.path)) continue;
    ordinaryRows.set(row.path, [...(ordinaryRows.get(row.path) || []), row]);
  }
  for (const [path, rows] of ordinaryRows) {
    errors.push(...ordinaryPerformanceErrors(path, rows, thresholds.performance));
  }

  const home = results.filter((row) => row.path === "/" && !row.error);
  const homeGate = {
    expected_runs: homeRuns,
    observed_runs: home.length,
    minimum_performance: home.length ? Math.min(...home.map((row) => row.performance)) : null,
    p75_tbt_ms: percentile75(home.map((row) => row.tbt_ms)),
    maximum_own_long_task_ms: home.length
      ? Math.max(...home.map((row) => row.longest_own_task_ms || 0))
      : null,
    minimum_lcp_ms: home.length
      ? Math.min(...home.map((row) => Number(row.lcp_ms) || 0))
      : null,
    maximum_lcp_ms: home.length
      ? Math.max(...home.map((row) => Number(row.lcp_ms) || 0))
      : null,
    // LCP net of the measured network allowance (0 in lab mode), see
    // lighthouse_payload.mjs. The maximum is evidence; the budget is applied
    // by judgeLcp.
    // A home row without a finite LCP cannot lower the maximum: it becomes NaN
    // and fails the comparison below (fail closed).
    maximum_lcp_net_ms: home.length
      ? Math.max(...home.map((row) => (Number.isFinite(row.lcp_ms) ? row.lcp_ms : NaN) - (Number(row.lcp_network_allowance_ms) || 0)))
      : null,
    maximum_lcp_network_allowance_ms: home.length
      ? Math.max(...home.map((row) => Number(row.lcp_network_allowance_ms) || 0))
      : null,
    maximum_cls: home.length
      ? Math.max(...home.map((row) => (Number.isFinite(row.cls) ? row.cls : NaN)))
      : null,
  };
  if (home.length !== homeRuns) {
    errors.push(`home: expected ${homeRuns} Lighthouse runs, observed ${home.length}`);
  }
  const criticalPerfMin = options.criticalPerfMin ?? 95;
  const criticalRuns = Number(options.criticalRuns || 1);
  const criticalLcpMaxMs = options.criticalLcpMaxMs ?? DECLARED_LCP_MAX_MS;
  const criticalTbtMaxMs = options.criticalTbtMaxMs ?? 200;
  const criticalDomMax = options.criticalDomMax ?? 800;
  // Per-route DOM budget. /entregas/ is the catalogue: its element count scales
  // with the published inventory (8 offers plus the 54-capability roll), not
  // with page weight, so the shared 800 budget cannot express it. Every other
  // money route keeps 800, and LCP, TBT and payload budgets are unchanged here.
  //
  // 1100 -> 1150 em 2026-08-30 (#530), depois revertido para 1100 no mesmo dia
  // (#531/#532). #530 tinha exposto decisao, trabalho comprimido, artefato e
  // razao do preco nas oito ofertas via .vitrine-item__facts, elevando a
  // contagem medida para 1125. Nesta mesma data, render_public_catalog.mjs
  // parou de emitir o wrapper <span class="capability-item__copy"> (54 nos) e
  // o <small> redundante nas 8 linhas PUBLISHED (8 nos): -62 tags de abertura
  // na fonte. O Lighthouse dom_elements medido em /entregas/ apos o corte caiu
  // para 1063 (medicao direta com run_lighthouse.mjs --only=/entregas/,
  // confirmada por document.body.getElementsByTagName('*').length+1 = 1062 via
  // Puppeteer headless contra _site/). Isso fica abaixo do teto de 1100
  // original, entao o afrouxamento de #530 deixou de ser necessario e o teto
  // volta a 1100, com 37 elementos de folga sobre o medido.
  const criticalDomMaxByPath = { "/entregas/": 1100, ...(options.criticalDomMaxByPath || {}) };
  const domMaxFor = (path) => criticalDomMaxByPath[path] ?? criticalDomMax;
  const criticalByteWeightMax = options.criticalByteWeightMax ?? DECLARED_CONTENT_BYTES_MAX;
  // `measuredPages` is the set the run was supposed to cover. Without it a
  // critical money route that produced NO row at all — dropped by --only, or
  // abandoned when the run ran out of budget — used to pass unnoticed, because
  // `observed > 0` excused a total absence while catching a partial one.
  // Absent evidence is not satisfied evidence.
  const measuredPages = options.measuredPages ? new Set(options.measuredPages) : null;
  for (const path of criticalPaths) {
    const rows = results.filter((row) => row.path === path);
    const observed = rows.filter((row) => !row.error).length;
    const expected = path === "/" ? homeRuns : criticalRuns;
    if (observed === 0 && rows.length === 0) {
      // Only a caller that declared what it set out to measure can distinguish
      // "this route was legitimately outside this run" from "this route was
      // silently lost". The runner always declares it; a caller that does not
      // gets the previous, weaker reading rather than a false failure.
      if (measuredPages && measuredPages.has(path)) {
        errors.push(`${path}: expected ${expected} critical runs, observed none`);
      }
      continue;
    }
    if (observed !== expected) {
      errors.push(`${path}: expected ${expected} critical runs, observed ${observed}`);
    }
    // The LCP budget is the artifact's render path under the simulated mobile
    // network. In runtime mode the row carries the MEASURED network allowance
    // (document server latency + TLS RTT, see lighthouse_payload.mjs); in lab
    // mode it is 0. The budget itself never moves.
    const failure = observed && lcpFailure(rows.filter((row) => !row.error), criticalLcpMaxMs);
    if (failure) errors.push(`${path}: critical LCP ${failure} > ${criticalLcpMaxMs}ms`);
  }
  for (const row of results) {
    if (row.error) continue;
    if (!criticalPaths.has(row.path)) continue;
    if (row.performance < criticalPerfMin) {
      errors.push(`${row.path}: critical performance ${row.performance} < ${criticalPerfMin}`);
    }
    if (!Number.isFinite(row.tbt_ms) || row.tbt_ms > criticalTbtMaxMs) {
      errors.push(`${row.path}: critical TBT ${row.tbt_ms}ms > ${criticalTbtMaxMs}ms`);
    }
    const domMax = domMaxFor(row.path);
    if (!Number.isFinite(row.dom_elements) || row.dom_elements > domMax) {
      errors.push(`${row.path}: critical DOM ${row.dom_elements} > ${domMax} elements`);
    }
    // Content bytes (compressed bodies, no headers): the same quantity on the
    // lab server and on the edge. Fail closed when the measurement is absent.
    if (!Number.isFinite(row.content_byte_weight)) {
      errors.push(`${row.path}: critical payload content bytes were not measured (total transfer ${row.total_byte_weight})`);
    } else if (row.content_byte_weight > criticalByteWeightMax) {
      errors.push(
        `${row.path}: critical payload ${row.content_byte_weight} content bytes > ${criticalByteWeightMax} bytes (transfer ${row.total_byte_weight})`,
      );
    }
    if (row.font_display_score !== 1) {
      errors.push(`${row.path}: font-display score ${row.font_display_score} must equal 1`);
    }
  }
  if (homeGate.minimum_performance == null || homeGate.minimum_performance < 95) {
    errors.push(`home: minimum performance ${homeGate.minimum_performance} < 95`);
  }
  const minimumHomeAccessibility = home.length
    ? Math.min(...home.map((row) => row.accessibility))
    : null;
  const minimumHomeBestPractices = home.length
    ? Math.min(...home.map((row) => row.best_practices))
    : null;
  const minimumHomeSeo = home.length ? Math.min(...home.map((row) => row.seo)) : null;
  if (minimumHomeAccessibility == null || minimumHomeAccessibility < 97) {
    errors.push(`home: minimum accessibility ${minimumHomeAccessibility} < 97`);
  }
  if (minimumHomeBestPractices == null || minimumHomeBestPractices < 100) {
    errors.push(`home: minimum best-practices ${minimumHomeBestPractices} < 100`);
  }
  if (minimumHomeSeo == null || minimumHomeSeo < 100) {
    errors.push(`home: minimum SEO ${minimumHomeSeo} < 100`);
  }
  if (homeGate.p75_tbt_ms == null || homeGate.p75_tbt_ms >= 200) {
    errors.push(`home: p75 TBT ${homeGate.p75_tbt_ms}ms must be < 200ms`);
  }
  if (homeGate.maximum_own_long_task_ms == null || homeGate.maximum_own_long_task_ms > 200) {
    errors.push(
      `home: maximum own long task ${homeGate.maximum_own_long_task_ms}ms must be <= 200ms`,
    );
  }
  const homeLcpFailure = lcpFailure(home, homeLcpMaxMs);
  if (homeLcpFailure) errors.push(`home: LCP ${homeLcpFailure} must be <= ${homeLcpMaxMs}ms`);
  if (homeGate.maximum_cls == null || !Number.isFinite(homeGate.maximum_cls) || homeGate.maximum_cls > homeClsMax) {
    errors.push(`home: CLS ${homeGate.maximum_cls} must be <= ${homeClsMax}`);
  }

  return { ok: errors.length === 0, errors, home: homeGate };
}
