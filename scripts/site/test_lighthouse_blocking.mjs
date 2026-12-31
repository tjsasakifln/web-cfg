import assert from "node:assert/strict";
import {
  UNUSABLE_LCP_MS, UNUSABLE_TBT_MS, evaluateLighthouseResults,
} from "./lighthouse_thresholds.mjs";

const row = (extra = {}) => ({ path: "/x/", run: 1, performance: 40, accessibility: 80, best_practices: 80, seo: 80, cls: 0.4, lcp_ms: 4500, tbt_ms: 900, ...extra });

const slow = evaluateLighthouseResults([row()], { homeRuns: 0 });
assert.equal(slow.ok, true, "a slow but usable page is a warning");
assert(slow.warnings.length > 0, "the missed targets are still reported");

for (const extra of [{ lcp_ms: UNUSABLE_LCP_MS + 1 }, { tbt_ms: UNUSABLE_TBT_MS + 1 }, { error: "crashed" }, { lcp_ms: NaN }]) {
  assert.equal(evaluateLighthouseResults([row(extra)]).ok, false, JSON.stringify(extra));
}
assert.equal(evaluateLighthouseResults([row({ lcp_ms: 9000 }), row({ run: 2 })]).ok, true, "one bad run does not decide");
assert.equal(evaluateLighthouseResults([row()], { measuredPages: ["/x/", "/lost/"] }).ok, false, "a page that was never measured blocks");
assert.equal(evaluateLighthouseResults([]).ok, false);
console.log("OK lighthouse_blocks_only_unusable_pages");
