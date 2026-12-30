import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import vm from 'node:vm';
import { renderIndex, contentPolicy } from '../contract-news/render.mjs';

const require = createRequire(import.meta.url);
const contract = require('../../netlify/functions/lib/event-contract.cjs');
const root = new URL('../../', import.meta.url);
const sharedScript = readFileSync(new URL('script.js', root), 'utf8');
const newsScript = readFileSync(new URL('assets/js/contract-news.js', root), 'utf8');
const markup = renderIndex({ articles: [] }).html;
const sourcePath = '/noticias/contratos-publicos/contrato-de-saneamento-a4d2c93e10b57f68/';
const assetId = 'news-a4d2c93e10b57f68';
const destination = '/acompanhamento-contratos-obras/';

const attributes = tag => Object.fromEntries([...tag.matchAll(/([\w:-]+)="([^"]*)"/g)].map(match => [match[1], match[2]]));

function drive({ pathname = sourcePath, identity = assetId, denied = false, missingTracker = false } = {}) {
  const attrs = attributes(markup.match(/<a\b[^>]*data-news-service-link="true"[^>]*>/)[0]);
  attrs['data-asset-id'] = identity;
  const bodyAttrs = attributes(markup.match(/<body\b[^>]*>/)[0]);
  bodyAttrs['data-asset-id'] = identity;
  const listeners = [];
  const link = {
    textContent: 'Conhecer o apoio a contratos públicos',
    classList: { contains: () => false },
    getAttribute: name => attrs[name] ?? null,
    setAttribute: (name, value) => { attrs[name] = String(value); },
    hasAttribute: name => Object.hasOwn(attrs, name),
    closest: () => null,
    addEventListener(type, fn, capture) { if (type === 'click') listeners.push({ fn, capture: capture === true }); },
  };
  const dataLayer = [], requests = [], timers = [], storage = new Map();
  const document = {
    readyState: 'complete',
    body: { classList: { add() {}, remove() {} }, getAttribute: name => bodyAttrs[name] ?? null },
    documentElement: { scrollHeight: 2000, classList: { replace() {} } },
    head: { appendChild() {} }, referrer: '',
    querySelector: () => null,
    querySelectorAll(selector) {
      if (selector === 'a[href]' || selector.startsWith('a[data-news-service-link=')) return [link];
      return [];
    },
    getElementById: () => null, addEventListener() {},
    createElement: () => ({ setAttribute() {}, querySelector: () => null }),
  };
  const fetch = async (url, options) => { requests.push({ url, body: JSON.parse(options.body) }); return { ok: true, status: 202 }; };
  const window = {
    document, dataLayer, fetch, innerWidth: 1200, innerHeight: 800, scrollY: 0,
    location: { pathname, search: '?email=private%40example.invalid', hash: '' },
    matchMedia: () => ({ matches: false }), addEventListener() {},
    setTimeout: fn => { timers.push(fn); return timers.length; }, clearTimeout() {},
    sessionStorage: { getItem: key => storage.get(key) ?? null, setItem: (key, value) => storage.set(key, String(value)) },
    localStorage: { getItem: key => key === 'confenge_analytics' && denied ? 'denied' : null },
  };
  window.window = window;
  const context = vm.createContext({ window, document, console, URL, URLSearchParams, fetch, navigator: {}, setTimeout: window.setTimeout, clearTimeout: window.clearTimeout });
  vm.runInContext(sharedScript, context);
  assert.equal(typeof window.confengeTrack, 'function');
  if (missingTracker) delete window.confengeTrack;
  vm.runInContext(newsScript, context);
  return {
    dataLayer, requests, link,
    click() {
      const event = { defaultPrevented: false, preventDefault() { this.defaultPrevented = true; } };
      for (const { fn } of [...listeners.filter(row => row.capture), ...listeners.filter(row => !row.capture)]) fn(event);
      return event;
    },
    async flush() {
      for (let round = 0; round < 12 && timers.length; round += 1) {
        const batch = timers.splice(0);
        for (const fn of batch) fn();
        for (let i = 0; i < 6; i += 1) await Promise.resolve();
      }
    },
  };
}

test('news integration preserves the approved shared bundle and uses the existing CSP', () => {
  const frozen = JSON.parse(readFileSync(new URL('data/bofu-dominance/frozen-specs/hashes.json', root), 'utf8'));
  // The IFC and spreadsheet recaptures are historical checkpoints, not
  // necessarily the final two history entries once another tools PR lands.
  // Select them by provenance and scope instead of by an unstable array tail.
  const ifcDimension = '"bim-editor-ifc",';
  assert.equal(sharedScript.split(ifcDimension).length, 2, 'IFC dimension must occur exactly once');
  const currentHash = createHash('sha256').update(sharedScript).digest('hex');
  const analyticsHash = createHash('sha256')
    .update(readFileSync(new URL('js/modules/analytics.js', root))).digest('hex');
  const ifcScope = ['script.js', 'js/modules/analytics.js', 'sitemap.txt', 'sitemap.xml'];
  const sitemapScope = ['sitemap.txt', 'sitemap-index.xml'];
  const toolsScope = ['script.js', 'js/modules/analytics.js'];
  const ifcSource = 'https://github.com/tjsasakifln/web-cfg/pull/859';
  const toolsSource = 'https://github.com/tjsasakifln/web-cfg/pull/865';
  const marketplaceSource = 'https://github.com/tjsasakifln/web-cfg/pull/893';
  const history = frozen.recapture_history;
  const ifcIndex = history.findIndex(entry =>
    entry.recapture_evidence?.pull_request === ifcSource &&
    JSON.stringify(entry.recapture_evidence.changed_protected_paths) === JSON.stringify(ifcScope));
  assert.ok(ifcIndex > 0, 'missing separately audited IFC recapture');
  const beforeIfc = history[ifcIndex - 1];
  const afterIfc = history[ifcIndex];
  const afterSitemaps = history.findLast(entry =>
    entry.recapture_evidence?.pull_request === ifcSource &&
    JSON.stringify(entry.recapture_evidence.changed_protected_paths) === JSON.stringify(sitemapScope));
  assert.ok(afterSitemaps, 'missing separately audited spreadsheet sitemap recapture');
  const afterTools = history.findLast(entry =>
    entry.recapture_evidence?.pull_request === toolsSource &&
    JSON.stringify(entry.recapture_evidence.changed_protected_paths) === JSON.stringify(toolsScope));
  assert.ok(afterTools, 'missing separately audited tool identifiers recapture');
  const afterMarketplace = [...history, frozen].findLast(entry =>
    entry.recapture_evidence?.pull_request === marketplaceSource);
  assert.ok(afterMarketplace, 'missing separately audited marketplace navigation recapture');

  assert.equal(currentHash, frozen.forbidden['script.js']);
  assert.equal(analyticsHash, frozen.forbidden['js/modules/analytics.js']);
  assert.equal(afterIfc.recapture_evidence.human_review_claimed, false);
  assert.equal(afterSitemaps.recapture_evidence.human_review_claimed, false);
  assert.equal(afterTools.recapture_evidence.human_review_claimed, false);
  assert.equal(afterMarketplace.recapture_evidence.human_review_claimed, false);
  assert.deepEqual(afterMarketplace.recapture_evidence.changed_protected_paths, ['script.js']);

  for (const path of ifcScope) {
    assert.ok(beforeIfc.forbidden[path], `missing earlier protected hash: ${path}`);
    assert.notEqual(afterIfc.forbidden[path], beforeIfc.forbidden[path],
      `unmodified protected asset incorrectly claimed by IFC recapture: ${path}`);
    assert.equal(afterIfc.recapture_evidence.changed_protected_hashes[path].previous,
      beforeIfc.forbidden[path]);
    assert.equal(afterIfc.recapture_evidence.changed_protected_hashes[path].current,
      afterIfc.forbidden[path]);
  }
  for (const [path, digest] of Object.entries(afterSitemaps.forbidden)) {
    if (sitemapScope.includes(path)) {
      assert.notEqual(digest, afterIfc.forbidden[path], `unmodified sitemap: ${path}`);
      assert.equal(afterSitemaps.recapture_evidence.changed_protected_hashes[path].previous,
        afterIfc.forbidden[path]);
      assert.equal(afterSitemaps.recapture_evidence.changed_protected_hashes[path].current,
        digest);
    } else {
      assert.equal(digest, afterIfc.forbidden[path], `unexpected historical protected drift: ${path}`);
    }
  }
  for (const [path, digest] of Object.entries(afterTools.forbidden)) {
    if (toolsScope.includes(path)) {
      assert.notEqual(digest, afterSitemaps.forbidden[path],
        `missing recorded tool-script recapture: ${path}`);
      assert.equal(afterTools.recapture_evidence.changed_protected_hashes[path].previous,
        afterSitemaps.forbidden[path]);
      assert.equal(afterTools.recapture_evidence.changed_protected_hashes[path].current,
        digest);
    } else {
      assert.equal(digest, afterSitemaps.forbidden[path],
        `unexpected protected drift after sitemap recapture: ${path}`);
    }
  }
  const { 'script.js': previousScript, ...previousProtected } = afterTools.forbidden;
  const { 'script.js': marketplaceScript, ...marketplaceProtected } = afterMarketplace.forbidden;
  assert.deepEqual(marketplaceProtected, previousProtected);
  assert.notEqual(previousScript, marketplaceScript);
  assert.deepEqual(afterMarketplace.recapture_evidence.changed_protected_hashes['script.js'], {
    previous: previousScript, current: marketplaceScript,
  });
  for (const checkpoint of [afterIfc, afterSitemaps, afterMarketplace]) {
    assert.deepEqual(checkpoint.pillars, beforeIfc.pillars,
      'the six frozen pillars must remain unchanged across those historical checkpoints');
  }
  const switchedPillar = 'medicoes-glosas-obras-publicas';
  const switchedPath = `${switchedPillar}/index.html`;
  const original = beforeIfc.pillars[switchedPillar];
  const checkpoints = [...history, frozen];
  const measurement = checkpoints.find(entry => entry.recapture_reason?.startsWith('PR #918:'));
  assert.ok(measurement, 'missing isolated BOFU provenance for the reviewed measurement update');
  const reviewedMeasurement = measurement.pillars[switchedPillar];
  assert.notEqual(reviewedMeasurement, original);
  const expectedPillars = { ...beforeIfc.pillars, [switchedPillar]: reviewedMeasurement };
  assert.deepEqual(measurement.pillars, expectedPillars);

  const regulated = JSON.parse(readFileSync(new URL('data/organic/single-commercial-route.v1.json', root), 'utf8'));
  const gate = regulated.surfaces.find(row => row.file === switchedPath);
  assert.equal(gate?.role, 'canonical_destination');
  assert.equal(gate?.mutation_state, 'EDITORIAL_AUTHORIZED');
  const measurementHistory = [...gate.expected_sha256_recapture_history, gate];
  assert.ok(measurementHistory.some(entry => entry.expected_sha256 === original));
  assert.ok(measurementHistory.some(entry => entry.expected_sha256 === reviewedMeasurement &&
    entry.expected_sha256_previous === original && entry.expected_sha256_recapture_reason?.startsWith('PR #918:')),
  'the prior reviewed measurement and predecessor must remain in the commercial history');

  // The inbound reconciliation is an explicit review of four pillars, not a
  // general exception for a digest with any non-empty recapture reason.
  const inboundIndex = checkpoints.findIndex(entry => entry.recapture_evidence?.kind === 'inbound-20261128-reconciliation');
  if (inboundIndex !== -1) {
    assert.ok(inboundIndex > 0);
    const inbound = checkpoints[inboundIndex];
    const evidence = inbound.recapture_evidence;
    const inboundPillars = [
      'auditoria-orcamento-licitacao', 'diagnostico-pre-licitacao',
      'medicoes-glosas-obras-publicas', 'reequilibrio-obras-publicas',
    ];
    assert.deepEqual(evidence.origin_pull_requests, [926, 927]);
    assert.equal(evidence.human_review_claimed, false);
    assert.equal(evidence.source_commit, inbound.baseline_commit);
    assert.equal(inbound.previous_baseline_commit, checkpoints[inboundIndex - 1].baseline_commit);
    assert.deepEqual(checkpoints[inboundIndex - 1].pillars, expectedPillars);
    for (const pillar of inboundPillars) {
      const path = `${pillar}/index.html`;
      const digest = inbound.pillars[pillar];
      assert.notEqual(digest, expectedPillars[pillar]);
      assert.deepEqual(evidence.changed_protected_hashes[path], { previous: expectedPillars[pillar], current: digest });
      assert.equal(inbound.forbidden[path], digest);
      expectedPillars[pillar] = digest;
    }
    assert.deepEqual(inbound.pillars, expectedPillars, 'only the four reviewed pillars may change');
    assert.ok(measurementHistory.some(entry => entry.expected_sha256 === expectedPillars[switchedPillar] &&
      entry.expected_sha256_previous === reviewedMeasurement),
    'the inbound measurement digest must keep its reviewed predecessor in the commercial history');
  }

  // Founder decision of 2026-11-29, item 4 ("sim"): the price and deadline
  // already published for D18, D19 and D22 are shown on their own pillars.
  // The founder authorized this amendment on 2026-12-03 for exactly these
  // three pillars; the other three stay frozen at their reviewed digests.
  const founderIndex = checkpoints.findIndex(entry =>
    entry.recapture_evidence?.kind === 'founder-decisions-20261129-b2g-price');
  assert.ok(founderIndex > 0, 'missing provenance for the founder decision that prices three pillars');
  {
    const founder = checkpoints[founderIndex];
    const evidence = founder.recapture_evidence;
    const pricedPillars = [
      'aditivos-obras-publicas', 'medicoes-glosas-obras-publicas', 'reequilibrio-obras-publicas',
    ];
    const inboundMeasurement = expectedPillars[switchedPillar];
    assert.equal(evidence.decision_record, 'docs/seo/2026-11-29-decisoes-do-fundador.md');
    assert.ok(existsSync(new URL(evidence.decision_record, root)));
    assert.equal(evidence.human_review_claimed, false);
    assert.equal(evidence.source_commit, founder.baseline_commit);
    assert.equal(founder.previous_baseline_commit, checkpoints[founderIndex - 1].baseline_commit);
    assert.deepEqual(checkpoints[founderIndex - 1].pillars, expectedPillars);
    for (const pillar of pricedPillars) {
      const path = `${pillar}/index.html`;
      const digest = founder.pillars[pillar];
      assert.notEqual(digest, expectedPillars[pillar]);
      assert.deepEqual(evidence.changed_protected_hashes[path], { previous: expectedPillars[pillar], current: digest });
      assert.equal(founder.forbidden[path], digest);
      expectedPillars[pillar] = digest;
    }
    assert.deepEqual(founder.pillars, expectedPillars, 'only the three priced pillars may change');
    assert.ok(measurementHistory.some(entry => entry.expected_sha256 === expectedPillars[switchedPillar] &&
      entry.expected_sha256_previous === inboundMeasurement),
    'the founder price digest must keep its inbound predecessor in the commercial history');
  }

  // Organic demand campaign of 2026-12-12: the medições pillar answers the
  // "glosa de pagamento" query in title, description and first-contact line.
  // Exactly this pillar may change; price, form and destinations stay put.
  const snippetIndex = checkpoints.findIndex(entry =>
    entry.recapture_evidence?.kind === 'service-page-snippet-first-contact');
  if (snippetIndex !== -1) {
    assert.ok(snippetIndex > 0);
    const snippet = checkpoints[snippetIndex];
    const evidence = snippet.recapture_evidence;
    const digest = snippet.pillars[switchedPillar];
    const previous = expectedPillars[switchedPillar];
    assert.equal(evidence.human_review_claimed, false);
    assert.equal(evidence.source_commit, snippet.baseline_commit);
    assert.equal(snippet.previous_baseline_commit, checkpoints[snippetIndex - 1].baseline_commit);
    assert.deepEqual(checkpoints[snippetIndex - 1].pillars, expectedPillars);
    assert.deepEqual(evidence.changed_protected_paths, [switchedPath]);
    assert.notEqual(digest, previous);
    assert.deepEqual(evidence.changed_protected_hashes[switchedPath], { previous, current: digest });
    assert.equal(snippet.forbidden[switchedPath], digest);
    expectedPillars[switchedPillar] = digest;
    assert.deepEqual(snippet.pillars, expectedPillars, 'only the medições pillar may change');
    assert.ok(measurementHistory.some(entry => entry.expected_sha256 === digest &&
      entry.expected_sha256_previous === previous),
    'the first-contact snippet digest must keep its reviewed predecessor in the commercial history');
  }

  // The 2026-12-13 search and proof update again changes only Medições. Its
  // demonstration link opens the existing public dossier without a form action.
  const proofKind = 'service-page-snippet-demonstrative-proof';
  const proofIndex = checkpoints.findIndex(entry => entry.recapture_evidence?.kind === proofKind);
  assert.ok(proofIndex > snippetIndex && snippetIndex > 0, 'missing the isolated Medições demonstration review');
  assert.equal(checkpoints.findLastIndex(entry => entry.recapture_evidence?.kind === proofKind), proofIndex);
  const proof = checkpoints[proofIndex];
  const proofParent = checkpoints[proofIndex - 1];
  const evidence = proof.recapture_evidence;
  const previous = expectedPillars[switchedPillar];
  const digest = proof.pillars[switchedPillar];
  assert.equal(proof.baseline_commit, '77a51a35d3c7d89d8c6aafab34eaba7e0ca20fba');
  assert.equal(evidence.source_commit, proof.baseline_commit);
  assert.equal(evidence.base_commit, '4bfc3f3cef24bab2eb59e6c8572309a26f6f5f43');
  assert.equal(proof.previous_baseline_commit, proofParent.baseline_commit);
  assert.equal(evidence.human_review_claimed, false);
  assert.equal(previous, 'd86142472389455adfad768f3debca63373a24677533a233ec7184888fc3d6cd');
  assert.equal(digest, 'afc60f1945652631b1f798e85d1ac9326c9d21aec499eee3ebdd95647c81dfe9');
  assert.deepEqual(proofParent.pillars, expectedPillars);
  assert.equal(proofParent.forbidden[switchedPath], previous);
  assert.deepEqual(evidence.changed_protected_paths, [switchedPath]);
  assert.deepEqual(evidence.changed_protected_hashes, { [switchedPath]: { previous, current: digest } });
  assert.deepEqual(proof.forbidden, { ...proofParent.forbidden, [switchedPath]: digest });
  expectedPillars[switchedPillar] = digest;
  assert.deepEqual(proof.pillars, expectedPillars, 'only the medições pillar may change');
  assert.ok(measurementHistory.some(entry => entry.expected_sha256 === digest &&
    entry.expected_sha256_previous === previous),
  'the demonstration digest must keep its reviewed predecessor in the commercial history');

  // The 2026-12-17 opening review changes only Reequilíbrio: H1, purchase
  // questions and conditions. Price, form, events and Medições stay put.
  const openingKind = 'pillar-opening-visitor-decision';
  const openingIndex = checkpoints.findIndex(entry => entry.recapture_evidence?.kind === openingKind);
  if (openingIndex !== -1) {
    assert.ok(openingIndex > proofIndex, 'the opening review must follow the Medições proof review');
    assert.equal(checkpoints.findLastIndex(entry => entry.recapture_evidence?.kind === openingKind), openingIndex);
    const opening = checkpoints[openingIndex];
    const openingParent = checkpoints[openingIndex - 1];
    const openingEvidence = opening.recapture_evidence;
    const openingPillar = 'reequilibrio-obras-publicas';
    const openingPath = `${openingPillar}/index.html`;
    const before = expectedPillars[openingPillar];
    const after = opening.pillars[openingPillar];
    assert.notEqual(after, before);
    assert.equal(openingEvidence.source_commit, opening.baseline_commit);
    assert.equal(opening.previous_baseline_commit, openingParent.baseline_commit);
    assert.equal(openingEvidence.human_review_claimed, false);
    assert.deepEqual(openingParent.pillars, expectedPillars);
    assert.deepEqual(openingEvidence.changed_protected_paths, [openingPath]);
    assert.deepEqual(openingEvidence.changed_protected_hashes, { [openingPath]: { previous: before, current: after } });
    assert.deepEqual(opening.forbidden, { ...openingParent.forbidden, [openingPath]: after });
    expectedPillars[openingPillar] = after;
    assert.deepEqual(opening.pillars, expectedPillars, 'only the reequilíbrio pillar may change');
  }

  // The 2026-12-28 guide campaign changes only the guide library of the
  // pre-bid pillar: one sentence, the count and one item, all leading to the
  // PNCP guide. Offer, conditions, form and contact stay put.
  const pncpKind = 'guias-ubersuggest-pncp';
  const pncpIndex = checkpoints.findIndex(entry => entry.recapture_evidence?.kind === pncpKind);
  assert.ok(pncpIndex > openingIndex, 'missing the isolated PNCP guide review');
  assert.equal(checkpoints.findLastIndex(entry => entry.recapture_evidence?.kind === pncpKind), pncpIndex);
  {
    const pncp = checkpoints[pncpIndex];
    const pncpParent = checkpoints[pncpIndex - 1];
    const pncpEvidence = pncp.recapture_evidence;
    const pncpPillar = 'diagnostico-pre-licitacao';
    const pncpPath = `${pncpPillar}/index.html`;
    const before = expectedPillars[pncpPillar];
    const after = pncp.pillars[pncpPillar];
    assert.equal(before, '66f9faa394a4ff5826efdca95b7c2e11520c8c83b24956941b8ab3b8054e5f77');
    assert.equal(after, '8550a5af065d3c7cf025c1ed0761d3e6df4661069357df2dd74ed99a253cb6aa');
    assert.equal(pncpEvidence.source_commit, pncp.baseline_commit);
    assert.equal(pncp.previous_baseline_commit, pncpParent.baseline_commit);
    assert.equal(pncpEvidence.decision_record, 'docs/seo/2026-12-28-lacunas-ubersuggest.md');
    assert.ok(existsSync(new URL(pncpEvidence.decision_record, root)));
    assert.equal(pncpEvidence.human_review_claimed, false);
    assert.deepEqual(pncpParent.pillars, expectedPillars);
    assert.deepEqual([...pncpEvidence.changed_protected_paths].sort(), [pncpPath, 'sitemap.txt', 'sitemap.xml']);
    const changed = { [pncpPath]: after };
    for (const path of ['sitemap.txt', 'sitemap.xml']) changed[path] = pncp.forbidden[path];
    for (const [path, current] of Object.entries(changed)) {
      assert.deepEqual(pncpEvidence.changed_protected_hashes[path], { previous: pncpParent.forbidden[path], current });
    }
    assert.deepEqual(pncp.forbidden, { ...pncpParent.forbidden, ...changed });
    expectedPillars[pncpPillar] = after;
    assert.deepEqual(pncp.pillars, expectedPillars, 'only the pre-bid pillar may change');
  }
  // Founder request of 2026-12-30: the fixed-price band, with the price and
  // deadline already published for D18, D19 and D22, enters exactly three pillars.
  const bandKind = 'button-offers-band';
  const bandIndex = checkpoints.findIndex(entry => entry.recapture_evidence?.kind === bandKind);
  assert.ok(bandIndex > pncpIndex, 'missing the fixed-price band review');
  assert.equal(checkpoints.findLastIndex(entry => entry.recapture_evidence?.kind === bandKind), bandIndex);
  {
    const band = checkpoints[bandIndex];
    const bandParent = checkpoints[bandIndex - 1];
    const bandEvidence = band.recapture_evidence;
    const bandPillars = ['aditivos-obras-publicas', 'medicoes-glosas-obras-publicas', 'reequilibrio-obras-publicas'];
    const previousMeasurement = expectedPillars[switchedPillar];
    assert.equal(bandEvidence.source_commit, band.baseline_commit);
    assert.equal(band.previous_baseline_commit, bandParent.baseline_commit);
    assert.equal(bandEvidence.decision_record, 'docs/campaigns/2026-12-30-ofertas-de-botao.md');
    assert.ok(existsSync(new URL(bandEvidence.decision_record, root)));
    assert.equal(bandEvidence.human_review_claimed, false);
    assert.deepEqual(bandParent.pillars, expectedPillars);
    assert.deepEqual([...bandEvidence.changed_protected_paths].sort(), bandPillars.map(pillar => `${pillar}/index.html`));
    const changed = {};
    for (const pillar of bandPillars) {
      const path = `${pillar}/index.html`;
      changed[path] = band.pillars[pillar];
      assert.notEqual(changed[path], expectedPillars[pillar]);
      assert.deepEqual(bandEvidence.changed_protected_hashes[path], { previous: expectedPillars[pillar], current: changed[path] });
      const html = readFileSync(new URL(path, root), 'utf8');
      assert.match(html, /<!-- oferta-direta:inicio -->[\s\S]*href="\/contratar\/dossie-de-/);
      expectedPillars[pillar] = changed[path];
    }
    assert.deepEqual(band.forbidden, { ...bandParent.forbidden, ...changed });
    assert.deepEqual(band.pillars, expectedPillars, 'only the three pillars with the band may change');
    assert.ok(measurementHistory.some(entry => entry.expected_sha256 === expectedPillars[switchedPillar] &&
      entry.expected_sha256_previous === previousMeasurement));
  }
  assert.equal(gate.expected_sha256, expectedPillars[switchedPillar]);
  assert.deepEqual(frozen.pillars, expectedPillars, 'no unreviewed pillar may drift');
  for (const [pillar, digest] of Object.entries(expectedPillars)) {
    assert.equal(createHash('sha256').update(readFileSync(new URL(`${pillar}/index.html`, root))).digest('hex'), digest);
  }
  assert.match(markup, /<script defer src="\/script\.js"><\/script><script defer src="\/assets\/js\/contract-news\.js"><\/script>/);
  assert.match(markup, /href="\/acompanhamento-contratos-obras\/" data-cta-id="news-contract-support" data-news-service-link="true"/);
  assert.match(contentPolicy(), /script-src 'self'/);
  assert.doesNotMatch(contentPolicy(), /unsafe-inline|unsafe-eval/);
  assert.doesNotMatch(newsScript, /fetch\(|sendBeacon|dataLayer|preventDefault\(|stopPropagation\(/);
});

test('one native click produces one admitted transition with origin and hashed asset through the shared collector', async () => {
  const app = drive();
  for (let expected = 1; expected <= 2; expected += 1) {
    assert.equal(app.click().defaultPrevented, false, 'the normal anchor remains navigable');
    const transitions = app.dataLayer.filter(row => row.event === 'content_to_service');
    assert.equal(transitions.length, expected, 'the shared listeners must not duplicate the click');
    const event = transitions.at(-1);
    assert.equal(event.source_path, sourcePath);
    assert.equal(event.source_asset_id, assetId);
    assert.equal(event.source_asset_family, 'editorial');
    assert.equal(event.destination_path, destination);
    assert.equal(event.destination_service_id, 'acompanhamento-contratos-obras');
    assert.equal(event.route_family, 'noticias-contratos-publicos');
    assert.equal(event.source, 'CONFENGE_WEB');
    assert.ok(event.event_id && event.session_id);
  }
  await app.flush();
  assert.ok(app.requests.every(row => row.url === '/api/web/collect'));
  const sent = app.requests.flatMap(row => row.body.events).filter(row => row.event === 'content_to_service');
  assert.equal(sent.length, 2);
  for (const event of sent) {
    const admitted = contract.admitEvent(event);
    assert.equal(admitted.ok, true, JSON.stringify(admitted));
    assert.equal(admitted.event.props.source_asset_id, assetId);
    assert.equal(admitted.event.props.destination_service_id, 'acompanhamento-contratos-obras');
    assert.equal(admitted.event.layer, 'engagement');
  }
  assert.doesNotMatch(JSON.stringify(sent), /private|example\.invalid|12345678000195/);
});

test('news clicks respect shared analytics denial and never bypass a missing tracker', async () => {
  for (const options of [{ denied: true }, { missingTracker: true }]) {
    const app = drive(options);
    assert.equal(app.click().defaultPrevented, false);
    await app.flush();
    assert.equal(app.dataLayer.filter(row => row.event === 'content_to_service').length, 0);
    assert.equal(app.requests.flatMap(row => row.body.events).filter(row => row.event === 'content_to_service').length, 0);
  }
});

test('unbound source identity or changed destination cannot be reported as a news-to-service transition', () => {
  for (const options of [{ identity: '12345678000195' }, { pathname: '/noticias/contratos-publicos/12345678000195/' }]) {
    const app = drive(options);
    app.click();
    assert.equal(app.dataLayer.filter(row => row.event === 'content_to_service').length, 0);
  }
  const app = drive();
  app.link.setAttribute('href', '/empresa/');
  app.click();
  assert.equal(app.dataLayer.filter(row => row.event === 'content_to_service').length, 0);
});
