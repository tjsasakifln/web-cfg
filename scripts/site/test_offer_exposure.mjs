/** An offer counts as seen after one continuous second on screen, once, without personal data. */
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

let observed, tick, onVisibility;
const timers = new Map();
let nextTimer = 0;
const link = { dataset: { ctaId: "cad-bar-software", ctaPosition: "cad_bar" }, href: "/x?email=a@b.c" };
Object.assign(globalThis, {
  document: { hidden: false, querySelectorAll: () => [], addEventListener: (_, fn) => { onVisibility = fn; } },
  window: {}, location: { pathname: "/cad/" }, matchMedia: () => ({ matches: false }),
  IntersectionObserver: class {
    constructor(fn) { observed = fn; }
    observe() {} unobserve() { this.done = true; }
  },
  setTimeout: (fn, ms) => { timers.set(++nextTimer, { fn, ms }); return nextTimer; },
  clearTimeout: (id) => timers.delete(id),
});
tick = () => { for (const [id, { fn, ms }] of [...timers]) { assert.equal(ms, 1000); timers.delete(id); fn(); } };
const source = await readFile(new URL("../../assets/js/offer-exposure.mjs", import.meta.url), "utf8");
const { observeOffers } = await import(`data:text/javascript,${encodeURIComponent(source)}`);

const events = [];
observeOffers({ querySelectorAll: () => [link] }, (...args) => events.push(args));
const see = (ratio) => observed([{ target: link, isIntersecting: ratio > 0, intersectionRatio: ratio }]);

see(0.2); tick(); assert.equal(events.length, 0, "a sliver is not a view");
see(0.8); see(0); tick(); assert.equal(events.length, 0, "leaving before one second is not a view");
see(1); document.hidden = true; onVisibility(); tick();
assert.equal(events.length, 0, "a background tab is not a view");
document.hidden = false; onVisibility(); tick();
assert.deepEqual(events, [["cta_view", {
  page_path: "/cad/", cta_id: "cad-bar-software", cta_position: "cad_bar", device_context: "desktop",
}]]);
onVisibility(); tick(); assert.equal(events.length, 1, "one view per page load");
console.log("PASS offer exposure");
