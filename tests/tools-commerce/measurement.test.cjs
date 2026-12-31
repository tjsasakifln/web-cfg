const test = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const { readFileSync, readdirSync } = require('node:fs');
const { resolve, join } = require('node:path');
const { webcrypto } = require('node:crypto');
const { LOCAL_FORMATS } = require('../../runtime/tools-commerce/exports.cjs');
const contract = require('../../netlify/functions/lib/event-contract.cjs');

const root = resolve(__dirname, '../..');
const read = path => readFileSync(join(root, path), 'utf8');
const commerce = contract.getRegistry().events.tool_commerce_step;
const dependencies = ['tool-offers.mjs', 'tool-referral.mjs']
  .map(name => read('assets/js/' + name).replace(/^export /gm, '')).join('\n');
const source = dependencies + '\n' + read('assets/js/tool-credits.mjs')
  .replace(/^import .* from '\.\/tool-(?:referral|offers)\.mjs(?:\?[^']*)?';$/gm, '')
  .replace(/^export /gm, '') + '\nglobalThis.exportFailureReason = exportFailureReason;';

function page(pathname, { tracker, denied = false, optOut = false } = {}) {
  const posts = [], listeners = {}, storage = new Map(denied ? [['confenge_analytics', 'denied']] : []);
  const store = { getItem: key => storage.get(key) ?? null, setItem: (key, value) => storage.set(key, String(value)) };
  const context = { location: new URL(pathname, 'https://confenge.com.br'), crypto: webcrypto, sessionStorage: store, localStorage: store, Blob, URL, Intl,
    // Just enough DOM for the wallet's export notice.
    document: { addEventListener: (type, fn) => { listeners[type] = fn; }, querySelector: () => null,
      createElement: () => ({ append() {}, setAttribute() {}, remove() {} }), head: { append() {} }, body: { append() {} } },
    fetch: async (url, options) => { posts.push({ url, body: JSON.parse(options.body) }); return { ok: true }; } };
  if (tracker) context.confengeTrack = tracker;
  if (optOut) context.CONFENGE_ANALYTICS_OPT_OUT = true;
  context.window = context;
  vm.runInNewContext(source, context, { filename: 'tool-credits.mjs' });
  const events = () => posts.flatMap(post => post.body.events);
  const act = (type, { inMain = true, control = true } = {}) => listeners[type]?.({ type,
    target: { closest: selector => selector === 'main' ? (inMain ? {} : null) : (control ? {} : null) } });
  return { context, posts, events, act };
}

const bimPages = readdirSync(join(root, 'bim/web')).filter(name => name.endsWith('.html'))
  // The portal and the laboratory introduction run no tool and debit no credit.
  .filter(name => !['index.html', 'fotogrametria.html'].includes(name)).map(name => `/bim/web/${name}`);

test('every BIM tool page without the site bundle records an admitted view and first action', () => {
  assert.ok(bimPages.length >= 9);
  const tools = [];
  for (const path of [...bimPages, '/bim/fotogrametria/', '/bim/fotogrametria/index.html']) {
    const p = page(path);
    p.act('click', { inMain: false });
    p.act('click', { control: false });
    p.act('change');
    p.act('click');
    assert.deepEqual(p.events().map(e => e.event), ['tool_view', 'tool_start'], path);
    for (const event of p.events()) {
      assert.equal(contract.admitEvent(event).ok, true, path);
      assert.equal(event.props.schema_version, contract.SCHEMA_VERSION);
      assert.equal(event.props.page_path, path);
      assert.match(event.sid, /^sess-[0-9a-f]{27}$/);
    }
    assert.ok(p.posts.every(post => post.url === '/api/web/collect'));
    tools.push(p.events()[0].props.tool);
  }
  assert.deepEqual([...new Set(tools)].sort(), Object.keys(LOCAL_FORMATS).filter(id => id.startsWith('bim-'))
    // These five live under /ferramentas/, which loads the site bundle.
    .filter(id => !['bim-comparador-geometrico', 'bim-georreferenciador', 'bim-editor-ifc', 'bim-federacao', 'bim-cortes', 'bim-inventario'].includes(id)).sort());
});

test('a BIM commerce step carries only finite fields and passes the collector', () => {
  const p = page('/bim/web/comparar.html');
  p.context.createToolCredits({ toolId: 'bim-comparar', shared: true })
    .commerceStep('export_failed', { failure_reason: 'server_error' });
  const event = p.events().at(-1);
  assert.equal(event.event, 'tool_commerce_step');
  const admitted = contract.admitEvent(event);
  assert.equal(admitted.ok, true, JSON.stringify(admitted));
  assert.equal(admitted.event.props.failure_reason, 'server_error');
  assert.equal(contract.admitEvent({ event: 'tool_commerce_step',
    props: { step: 'export_failed', tool_id: 'bim-comparar', failure_reason: 'senha incorreta de fulano' } }).ok, false);
});

test('the minimal sender respects opt-out, stays on BIM pages and yields to the site bundle', () => {
  for (const [path, options] of [['/bim/web/regua.html', { denied: true }], ['/bim/web/regua.html', { optOut: true }],
    ['/cad/freecad/', {}], ['/ferramentas/radier-solo-elastico/', {}], ['/bim/web/index.html', {}]]) {
    const p = page(path, options);
    p.act('change');
    p.context.createToolCredits({ toolId: 'bim-regua', shared: true }).commerceStep('wallet_view');
    assert.deepEqual(p.posts, [], path);
  }
  const tracked = [];
  const p = page('/bim/web/regua.html', { tracker: (name, props) => tracked.push([name, props.step]) });
  p.context.createToolCredits({ toolId: 'bim-regua', shared: true }).commerceStep('wallet_view');
  assert.deepEqual(tracked, [['tool_commerce_step', 'wallet_view']]);
  assert.deepEqual(p.posts, []);
});

test('every export failure maps to a registered finite reason', () => {
  const { exportFailureReason } = page('/ferramentas/').context;
  const cases = [
    [{ error: 'ACCOUNT_CHANGED', status: 409 }, 'delivery', 'account_changed'],
    [{ error: 'ACCOUNT_BLOCKED', status: 409 }, 'request', 'account_blocked'],
    [{ error: 'ACCOUNT_LINK_REQUIRED', status: 409 }, 'request', 'account_link_required'],
    [{ error: 'EXPORT_PAUSED', status: 503 }, 'request', 'exports_paused'],
    [{ error: 'COMMERCE_UNAVAILABLE', status: 503 }, 'request', 'service_unavailable'],
    [{ error: 'TOO_MANY_REQUESTS', status: 429 }, 'request', 'rate_limited'],
    [{ error: 'REQUEST_CONFLICT', status: 409 }, 'request', 'request_conflict'],
    [{ error: 'INVALID_EXPORT', status: 422 }, 'request', 'request_rejected'],
    [{ error: 'toString', status: 500 }, 'request', 'server_error'],
    [new TypeError('Failed to fetch'), 'request', 'network'],
    [{ code: 'auth/network-request-failed' }, 'request', 'network'],
    [new TypeError('local'), 'prepare', 'client_error'],
    [new Error('Comprovante'), 'receipt', 'invalid_receipt'],
    [new Error('disco cheio de fulano'), 'delivery', 'delivery_error'],
    [undefined, 'request', 'client_error'],
  ];
  for (const [error, stage, expected] of cases) {
    assert.equal(exportFailureReason(error, stage), expected, `${error?.error || error?.message} @ ${stage}`);
    assert.ok(commerce.property_allowlist.failure_reason.includes(expected), expected);
  }
});

test('a failed export records why through the real delivery path', async () => {
  const seen = [];
  const p = page('/ferramentas/radier-solo-elastico/', { tracker: (name, props) => seen.push([name, props.step, props.failure_reason]) });
  const wallet = config => p.context.createToolCredits({ toolId: 'radier-solo-elastico', shared: true,
    fetchImpl: async () => config });
  const off = { ok: true, status: 200, json: async () => ({ enabled: false }) };
  await wallet(off).deliverLocal({ format: 'csv', content: 'x', requireEntitlement: true, deliver() {} });
  await wallet(off).deliverLocal({ format: 'csv', content: 'x', deliver() { throw new Error('arquivo de fulano'); } });
  await wallet({ ok: false, status: 503, json: async () => ({ error: 'COMMERCE_UNAVAILABLE' }) })
    .deliverLocal({ format: 'csv', content: 'x', deliver() {} });
  assert.deepEqual(seen.filter(([, step]) => step === 'export_failed').map(([, , reason]) => reason),
    ['service_unavailable', 'delivery_error', 'service_unavailable']);
});

function sources(directory, found = []) {
  for (const entry of readdirSync(join(root, directory), { withFileTypes: true })) {
    const path = `${directory}/${entry.name}`;
    if (entry.isDirectory()) { if (!['vendor', 'runtime', 'workbench', 'node_modules'].includes(entry.name)) sources(path, found); }
    else if (/\.(m?js|html)$/.test(entry.name)) found.push(path);
  }
  return found;
}

test('no tool page emits an event name the collector would discard', () => {
  const unknown = [];
  for (const path of ['assets', 'ferramentas', 'cad', 'bim', 'avaliacao-imoveis-urbanos', 'scripts/bim/overrides/web'].flatMap(dir => sources(dir))) {
    const text = read(path);
    for (const match of text.matchAll(/\b(?:confengeTrack(?:\?\.)?|measure|observe)\s*\(\s*['"]([a-z][a-z0-9_]+)['"]/g)) {
      if (!contract.resolveCollectName(match[1])) unknown.push(`${path}: ${match[1]}`);
    }
  }
  assert.deepEqual(unknown, []);
});

test('the generators named in the funnel emit usage events without visitor content', () => {
  const files = { 'ferramentas/planilhas/app.mjs': 'planilhas-engenharia', 'assets/market-radar/radar.mjs': 'radar-mercado-publico',
    'avaliacao-imoveis-urbanos/inferencia/app.mjs': 'modela-memoria', 'ferramentas/gerador-etp/etp.mjs': 'gerador-etp' };
  for (const [path, tool] of Object.entries(files)) {
    const text = read(path);
    for (const name of ['tool_view', 'tool_start', 'tool_complete', 'tool_download']) {
      assert.ok(text.includes(`'${name}'`) || text.includes(`"${name}"`), `${path}: ${name}`);
      assert.ok(contract.getRegistry().events[name].producers.includes(path), `${name} producer: ${path}`);
    }
    // The measuring function takes a name only: its properties are fixed literals.
    const sender = text.match(/const measure ?= ?\(?name\)? ?=> ?\{ ?try ?\{ ?window\.confengeTrack\?\.\(name, ?\{([^}]*)\}\)/);
    assert.ok(sender, path);
    assert.match(sender[1].replace(/\s/g, ''), new RegExp(`^tool:['"]${tool}['"](,model_id:model\\.slug)?$`), path);
  }
});

test('the CAD steps carry a finite reason, and every mirror agrees on it', () => {
  const workflow = contract.getRegistry().events.tool_workflow_step.property_allowlist;
  const producer = read('assets/js/aec-tool-metrics.mjs');
  const reasons = [...producer.match(/FAILURE_REASONS = Object\.freeze\(\[([^\]]+)/)[1].matchAll(/'([a-z_]+)'/g)].map(match => match[1]);
  assert.deepEqual(workflow.failure_reason, reasons);
  const client = read('js/modules/analytics.js');
  const mirror = client.slice(client.indexOf('TOOL_WORKFLOW_PROPERTIES = {'), client.indexOf('TOOL_COMMERCE_PROPERTIES = {'));
  for (const [key, values] of Object.entries(workflow)) {
    const listed = [...mirror.match(new RegExp(`\\b${key}: \\[([^\\]]+)`))[1].matchAll(/'([^']+)'/g)].map(match => match[1]);
    assert.deepEqual(listed, values, key);
  }
  // Every reason the editor can raise is one the collector admits.
  const raised = [...(read('cad/host-protocol.mjs') + read('cad/editor.js'))
    .matchAll(/(?:drawingError\(|reason: |reason \|\|=? |step = )'([a-z_]+)'/g)].map(match => match[1]);
  assert.ok(raised.length > 10);
  for (const reason of raised) assert.ok(reasons.includes(reason), reason);
  const props = { tool_id: 'cad-editor', step: 'failed', entry: 'other', device: 'compact', format: 'dwg', input: 'file',
    duration_band: 'under-30s', failure_reason: 'too_large' };
  assert.equal(contract.admitEvent({ event: 'tool_workflow_step', props }).ok, true);
  assert.equal(contract.admitEvent({ event: 'tool_workflow_step', props: (({ failure_reason, ...rest }) => ({ ...rest, step: 'left' }))(props) }).ok, true);
  assert.equal(contract.admitEvent({ event: 'tool_workflow_step', props: { ...props, failure_reason: 'planta do cliente.dwg' } }).ok, false);
});

test('calculators without a lifecycle of their own are measured by the shared page module', () => {
  const module = read('assets/tool-showcase/showcase.mjs');
  const slugs = [...module.match(/LIFECYCLE_BY_PAGE = new Set\(\[([^\]]+)/)[1].matchAll(/'([a-z0-9-]+)'/g)].map(match => match[1]);
  assert.ok(slugs.length > 20);
  for (const slug of slugs) {
    const html = read(`ferramentas/${slug}/index.html`);
    assert.match(html, /\/assets\/tool-showcase\/showcase\.mjs/, slug);
    assert.doesNotMatch(html, /tool_start|bindToolLifecycle/, `${slug} would be counted twice`);
    assert.equal(contract.admitEvent({ event: 'tool_start', props: { tool: slug } }).ok, true);
  }
});
