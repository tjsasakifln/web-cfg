'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const http = require('node:http');
const { readFileSync } = require('node:fs');
const { resolve } = require('node:path');
const { profilePath } = require('../../runtime/marketplace/profile-path.cjs');

const root = resolve(__dirname, '../..');
const full = { id: 'sel_01ABCDEFGHJKMNPQ4G0THA', name: 'Ação & Estruturas <b>', description: 'Projetos estruturais em concreto e aço, com compatibilização entre disciplinas, memorial de cálculo e acompanhamento das dúvidas da obra até a conclusão.',
  website_url: 'https://example.test/?a=1&b=2', rating: null, review_count: 0, reviews: [],
  profile: { city: 'Navegantes', uf: 'SC', registration: '000-0', registration_board: 'CREA', modalities: ['remoto', 'presencial'], specialties: ['projetar_revisar_compatibilizar'], portfolio_url: null } };
const thin = { ...full, id: 'sel_01ABCDEFGHJKMNPQTHIN0001', name: 'Curto', description: 'Projetos.' };

async function site(t, providers, options = {}) {
  const { createMarketplaceProfiles } = await import('../../runtime/marketplace/profiles.mjs');
  let now = 1_800_000_000_000, calls = 0, current = providers;
  const gateway = { api: async event => { calls++; assert.equal(event.queryStringParameters.op, 'providers');
    if (current === null) return { statusCode: 503, body: '{}' };
    const offset = Number(event.queryStringParameters.offset);
    return { statusCode: 200, body: JSON.stringify({ providers: current.slice(offset, offset + 24), count: current.length }) }; } };
  const serve = createMarketplaceProfiles({ gateway, shellPath: resolve(root, 'profissionais/index.html'), clock: () => now, ...options });
  const server = http.createServer((req, res) => void serve(req, res));
  await new Promise(ready => server.listen(0, '127.0.0.1', ready)); t.after(() => server.close());
  const get = (path, init) => fetch(`http://127.0.0.1:${server.address().port}${path}`, { redirect: 'manual', ...init });
  return { get, calls: () => calls, set: value => { current = value; }, advance: ms => { now += ms; } };
}

test('an approved profile is a complete indexable page that escapes what the professional wrote', async t => {
  const app = await site(t, [full, thin]);
  const path = profilePath(full);
  assert.equal(path, '/profissionais/perfil/acao-estruturas-b-pq4g0tha/');
  const response = await app.get(path), html = await response.text();
  assert.equal(response.status, 200); assert.equal(response.headers.get('x-robots-tag'), null);
  assert.match(html, /<link rel="canonical" href="https:\/\/confenge\.com\.br\/profissionais\/perfil\/acao-estruturas-b-pq4g0tha\/">/);
  assert.match(html, /name="robots" content="index,follow/);
  assert.match(html, /<h1>Ação &amp; Estruturas &lt;b&gt;<\/h1>/); assert.doesNotMatch(html, /Estruturas <b>/);
  assert.match(html, /rel="nofollow ugc noopener noreferrer"/); assert.match(html, /site-header/); assert.match(html, /site-footer/);
  assert.equal(html.match(/<h1/g).length, 1); assert.equal(html.match(/<main/g).length, 1);
  assert.doesNotMatch(html, /marketplace\.mjs/, 'The interactive module needs the search page markup');
  assert.ok(html.match(/<title>([^<]*)</)[1].replace(/&\w+;/g, 'x').length <= 65);
  const jsonld = html.match(/<script type="application\/ld\+json">(.*?)<\/script>/)[1];
  const graph = JSON.parse(jsonld)['@graph'];
  assert.equal(graph[1].aggregateRating, undefined, 'No rating without real reviews');
  const digest = require('node:crypto').createHash('sha256').update(jsonld).digest('base64');
  assert.ok(response.headers.get('content-security-policy').includes(`'sha256-${digest}'`));
  const cached = await app.get(path, { headers: { 'if-none-match': response.headers.get('etag') } }); assert.equal(cached.status, 304);
  assert.equal(app.calls(), 1);
});

test('only useful approved profiles reach the sitemap and withdrawn ones disappear', async t => {
  const app = await site(t, [full, thin]);
  const xml = await (await app.get('/profissionais/perfil/sitemap.xml')).text();
  assert.equal(xml.match(/<loc>/g).length, 1); assert.ok(xml.includes(profilePath(full)));
  assert.match(await (await app.get(profilePath(thin))).text(), /content="noindex,follow"/);
  app.set([thin]); app.advance(60_001);
  const gone = await app.get(profilePath(full)); assert.equal(gone.status, 404); assert.match(gone.headers.get('x-robots-tag'), /noindex/);
  app.set(null); app.advance(60_001);
  assert.equal((await app.get(profilePath(thin))).status, 503);
});

test('old names move to the current address and unknown addresses stay out', async t => {
  const app = await site(t, [full]);
  const moved = await app.get('/profissionais/perfil/nome-antigo-pq4g0tha/'); assert.equal(moved.status, 308); assert.equal(moved.headers.get('location'), profilePath(full));
  assert.equal((await app.get('/profissionais/perfil/')).headers.get('location'), '/profissionais/');
  for (const path of ['/profissionais/perfil/ninguem-00000000/', '/profissionais/perfil/%2e%2e/', '/profissionais/perfil/sel_01ABC/']) assert.equal((await app.get(path)).status, 404);
  assert.equal((await app.get(profilePath(full), { method: 'POST' })).status, 405);
});

test('profiles use the search labels and pass through every listing page', async t => {
  const { AREAS } = await import('../../runtime/marketplace/profiles.mjs');
  const ui = readFileSync(resolve(root, 'assets/marketplace/marketplace.mjs'), 'utf8');
  for (const [id, label] of AREAS) assert.ok(ui.includes(`['${id}', '${label}']`), id);
  const many = Array.from({ length: 30 }, (_, n) => ({ ...full, id: `sel_01ABCDEFGHJKMNPQ${String(n).padStart(8, '0')}` }));
  const app = await site(t, many);
  assert.equal((await app.get(profilePath(many[29]))).status, 200); assert.equal(app.calls(), 2);
});

test('the host proxies exactly the profile namespace', async () => {
  const { buildHostContract } = await import('../../scripts/migration/netcup/lib/contract.mjs');
  const { renderRuntimeLocations } = await import('../../scripts/migration/netcup/lib/nginx.mjs');
  const { contract } = buildHostContract(root);
  const section = renderRuntimeLocations(contract).split('location ^~ /profissionais/perfil/ {')[1].split('\n}\n')[0];
  assert.match(section, /proxy_pass http:\/\/confenge_web_runtime;/);
  assert.doesNotMatch(section, /add_header (?:Content-Security-Policy|Cache-Control|X-Robots-Tag|Content-Type)/i);
  contract.runtime.marketplaceProfilePrefix = '/profissionais/';
  assert.throws(() => renderRuntimeLocations(contract));
});
