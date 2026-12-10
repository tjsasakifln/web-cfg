import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { extname, join, resolve, sep } from 'node:path';
import { createRequire } from 'node:module';
import puppeteer from 'puppeteer-core';

// Isolated browser fixtures. No provider, review, account or payment is seeded
// into the product. The real engineering domain validates form submissions.
const root = process.cwd();
const require = createRequire(import.meta.url);
const axeSource = readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const axeViewports = JSON.parse(readFileSync(join(root, 'data/quality/interface-coverage-policy.json'), 'utf8')).axe.viewports;
const axeStates = ['unavailable', 'demand', 'registration', 'request', 'profile', 'quote', 'review', 'password-forgot', 'password-reset'];
const expectedAxeAudits = axeStates.flatMap(stateName => axeViewports.map(viewport => `${stateName}/${viewport.id}`)).sort();
const axeAudits = [];
// Keep the same rules and blocking impacts as scripts/site/audit_axe.mjs.
const axeOptions = {
  runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'] },
  rules: { 'label-content-name-mismatch': { enabled: true } },
};
const domain = require('../../apps/engineering-marketplace/config/domain.cjs');
const canonicalIntents = require('../../apps/engineering-marketplace/config/intents.json').intents.map(item => item.intent_family);
const chrome = process.env.CHROME_PATH;
assert.ok(chrome && existsSync(chrome), 'CHROME_PATH must point to an installed Chromium');
const report = join(root, 'build/reports/marketplace');
mkdirSync(report, { recursive: true });
const terms = 'marketplace-engenharia-v1';
const calls = [];
const leadCalls = [];
const runtimeErrors = [];
const navigationAttempts = [];
let enabled = false;
let paymentsEnabled = false;
let commissionBps = 1000;
let session = { authenticated: false };
let contracts = [];
let checkoutUrl = 'https://untrusted.example.invalid/pay';
let checkoutError = '';
let delayRequests = false;
let catalogEmpty = false;
let profileVisibility = 'published';
let leadResponse = { status: 200, data: { ok: true } };
const provider = {
  id: 'sel_frontendtest', name: 'Perfil de teste <img src=x onerror=alert(1)>',
  description: 'Perfil exclusivo de teste de navegador, usado para verificar a apresentação segura dos dados.',
  website_url: 'javascript:alert(1)', phone: '+5548999990000', rating: 5, review_count: 0, reviews: [],
  profile: { city: 'Florianópolis', uf: 'SC', registration_board: 'CREA', registration: 'TESTE123',
    modalities: ['remoto'], specialties: [canonicalIntents[0]], portfolio_url: 'https://example.invalid/portfolio' },
};
const originalProvider = structuredClone(provider);
function account(role) {
  return role === 'provider'
    ? { authenticated: true, role, seller: { id: provider.id, name: provider.name }, sellers: [{ id: provider.id, name: provider.name }] }
    : { authenticated: true, role: 'customer', user: { id: 'cus_frontendtest', first_name: 'Cliente', last_name: 'Teste', email: 'cliente@example.invalid' } };
}
const json = (res, status, data) => { res.writeHead(status, { 'content-type': 'application/json', 'cache-control': 'no-store' }); res.end(JSON.stringify(data)); };
async function api(req, res, url) {
  let raw = ''; for await (const chunk of req) raw += chunk;
  const body = JSON.parse(raw || '{}'), op = url.searchParams.get('op');
  calls.push({ op, method: req.method, body, query: Object.fromEntries(url.searchParams) });
  if (op === 'config') return json(res, 200, { enabled, terms_version: terms, paymentsEnabled: paymentsEnabled && commissionBps !== null, commission_bps: commissionBps });
  if (op === 'session') return json(res, 200, session);
  if (op === 'providers') {
    const q = url.searchParams.get('q');
    if (q === 'failure') return json(res, 503, { error: 'MARKETPLACE_UNAVAILABLE' });
    if (q === 'old') await new Promise(resolve => setTimeout(resolve, 150));
    if (profileVisibility !== 'published' || (catalogEmpty && !q)) return json(res, 200, { providers: [], count: 0, limit: 12, offset: 0 });
    return json(res, 200, { providers: q === 'empty' ? [] : [{ ...provider, name: q === 'current' ? 'Consulta mais recente' : q === 'old' ? 'Consulta ultrapassada' : provider.name }], count: q === 'empty' ? 0 : 1, limit: 12, offset: 0 });
  }
  if (op === 'provider') return profileVisibility === 'published' && url.searchParams.get('id') === provider.id
    ? json(res, 200, { provider }) : json(res, 404, { error: 'NOT_FOUND' });
  if (op === 'register' || op === 'login') {
    if (op === 'register') {
      assert.equal(body.consent, true); assert.equal(body.terms_version, terms); assert.ok(body.password.length >= 12);
      if (body.role === 'provider') profileVisibility = 'missing';
    }
    session = account(body.role); return json(res, op === 'register' ? 201 : 200, session);
  }
  if (op === 'password-forgot') return json(res, 200, { requested: true });
  if (op === 'password-reset') return body.token === 'used.link.token' ? json(res, 422, { error: 'RESET_LINK_INVALID' }) : json(res, 200, { updated: true });
  if (op === 'logout') { session = { authenticated: false }; return json(res, 200, { authenticated: false }); }
  if (!session.authenticated) return json(res, 401, { error: 'AUTH_REQUIRED' });
  if (op === 'vendor-profile') {
    assert.equal(session.role, 'provider');
    if (req.method === 'POST') { Object.assign(provider, domain.validateProfile(body)); profileVisibility = 'pending'; }
    const profile = profileVisibility === 'missing' ? { id: provider.id, name: provider.name } : provider;
    return json(res, 200, { provider: { ...profile, verified: profileVisibility === 'published', status: profileVisibility === 'published' ? 'open' : 'pending_approval' } });
  }
  if (op === 'request') {
    assert.equal(session.role, 'customer');
    const valid = domain.validateRequest(body);
    const request = { ...valid, id: `ereq_frontend${contracts.length + 1}`, customer_id: 'cus_frontendtest', status: 'requested', revision: 0, created_at: '2026-11-12T12:00:00Z' };
    contracts.push(request); return json(res, 201, { request });
  }
  if (op === 'requests') {
    const snapshot = JSON.parse(JSON.stringify(contracts));
    if (delayRequests) await new Promise(resolve => setTimeout(resolve, 250));
    return json(res, 200, { requests: snapshot, count: snapshot.length });
  }
  if (op === 'request-action') {
    const request = contracts.find(item => item.id === body.id); assert.ok(request);
    const { id, ...input } = body;
    const actor = { role: session.role, id: 'cus_frontendtest', sellerId: provider.id, commissionBps,
      providerProfile: { id: provider.id, name: provider.name, registration_board: provider.profile.registration_board, registration: provider.profile.registration } };
    try { Object.assign(request, domain.applyAction(request, actor, input)); }
    catch (error) { return json(res, error.status || 422, { error: error.status === 409 ? 'REQUEST_CONFLICT' : 'INVALID_REQUEST' }); }
    if (input.action === 'review') { provider.reviews = [request.review]; provider.review_count = 1; provider.rating = request.review.rating; }
    return json(res, 200, { request });
  }
  if (op === 'checkout') return checkoutError ? json(res, 409, { error: checkoutError }) : json(res, 200, { url: checkoutUrl });
  if (op === 'connect') return json(res, 200, { url: 'https://connect.stripe.com/setup/test' });
  return json(res, 404, { error: 'NOT_FOUND' });
}
const types = { '.html': 'text/html', '.mjs': 'text/javascript', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json' };
const firstDemandIds = /id="(market-profile-(?:extras|progress|copy(?:-fallback)?|public-link|sharing|share-status))"/g;
async function receiveLead(req, res) {
  let raw = ''; for await (const chunk of req) raw += chunk;
  assert.equal(req.method, 'POST');
  leadCalls.push({ payload: JSON.parse(raw), idempotencyKey: req.headers['idempotency-key'] });
  return json(res, leadResponse.status, leadResponse.data);
}
const server = createServer((req, res) => {
  const url = new URL(req.url, 'http://localhost');
  if (url.pathname === '/api/web/engineering-marketplace') {
    void api(req, res, url).catch(error => { runtimeErrors.push(error.message); json(res, 500, { error: 'INVALID_REQUEST' }); }); return;
  }
  if (url.pathname === '/api/web/lead') {
    void receiveLead(req, res).catch(error => { runtimeErrors.push(error.message); json(res, 500, { ok: false }); }); return;
  }
  if (url.pathname.startsWith('/api/')) return json(res, 200, { enabled: false });
  const path = resolve(root, `.${decodeURIComponent(url.pathname)}`, url.pathname.endsWith('/') ? 'index.html' : '');
  if (!path.startsWith(root + sep) || !existsSync(path) || !statSync(path).isFile()) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'content-type': types[extname(path)] || 'application/octet-stream' });
  if (url.pathname === '/profissionais/' && url.searchParams.has('legacy-markup')) {
    // Model an older cached page without the new profile widgets.
    return res.end(readFileSync(path, 'utf8').replace(firstDemandIds, 'id="legacy-$1"'));
  }
  res.end(readFileSync(path));
});
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
const origin = `http://127.0.0.1:${server.address().port}`;
const url = `${origin}/profissionais/`;
const browser = await puppeteer.launch({ executablePath: chrome, headless: true, args: ['--no-sandbox'] });
const page = await browser.newPage();
page.setDefaultTimeout(10_000);
page.on('pageerror', error => runtimeErrors.push(error.message));
await page.setRequestInterception(true);
page.on('request', request => {
  if (request.url().startsWith(origin) || request.url().startsWith('data:')) return void request.continue();
  if (request.isNavigationRequest()) navigationAttempts.push(request.url());
  void request.abort();
});
const fill = (selector, value) => page.locator(selector).fill(value);
const checked = async (selector, desired = true) => { if (await page.$eval(selector, input => input.checked) !== desired) await page.click(selector); };
const visible = selector => page.waitForSelector(selector, { visible: true });
const tab = async name => { await page.click(`#market-tab-${name}`); await visible(`#market-panel-${name}`); };
const latest = op => calls.filter(call => call.op === op).at(-1);
const count = op => calls.filter(call => call.op === op).length;
const submit = selector => page.click(`${selector} button[type=submit]`);
async function login(role) {
  await tab('account');
  if (await page.$eval('#market-account-view', node => !node.hidden)) { await page.click('#market-logout'); await visible('#market-auth-view'); }
  await page.click('#market-mode-login'); await checked(`#market-auth-form input[value=${role}]`);
  await fill('#market-auth-form input[name=email]', `${role}@example.invalid`);
  await fill('#market-password', 'browser-test-password');
  await submit('#market-auth-form'); await visible('#market-account-view');
  if (role === 'provider') await page.waitForFunction(() => !document.querySelector('#market-profile-form > fieldset').disabled);
}
async function geometry(width) {
  await page.setViewport({ width, height: 900 });
  const result = await page.evaluate(() => ({ overflow: document.documentElement.scrollWidth > innerWidth,
    badTargets: [...document.querySelectorAll('.marketplace button')].filter(node => node.getBoundingClientRect().width && node.getBoundingClientRect().height < 43).map(node => node.textContent) }));
  assert.equal(result.overflow, false, `No horizontal overflow at ${width}px`);
  assert.deepEqual(result.badTargets, [], `Touchable buttons at ${width}px`);
}
async function capture(filename) {
  await page.evaluate(async () => {
    document.activeElement?.blur?.();
    window.scrollTo({ top: 0, left: 0, behavior: 'instant' });
    await new Promise(resolve => requestAnimationFrame(resolve));
  });
  await page.waitForFunction(() => scrollX === 0 && scrollY === 0);
  await page.screenshot({ path: join(report, filename), fullPage: true });
}
async function auditAccessibility(stateName, visibleSelector) {
  assert.ok(axeStates.includes(stateName), 'Accessibility state belongs to the required journey');
  const originalViewport = page.viewport();
  try {
    for (const viewport of axeViewports) {
      // Changing isMobile/hasTouch makes Puppeteer reload the document. Preserve
      // its emulation and audit the actual authenticated state at policy widths,
      // heights and DPR instead of replacing it with a freshly logged-out page.
      await page.setViewport({ ...originalViewport, width: viewport.width, height: viewport.height,
        deviceScaleFactor: viewport.device_scale_factor || 1 });
      await visible(visibleSelector);
      if (stateName === 'unavailable') assert.equal(await page.$eval('#market-workbench', node => node.hidden), true);
      else await page.waitForFunction(selector => {
        const form = document.querySelector(selector);
        return form?.matches('form') && form.dataset.busy !== 'true'
          && [...form.querySelectorAll('input,select,textarea')].some(control => !control.matches(':disabled')
            && control.getBoundingClientRect().width > 0 && control.getBoundingClientRect().height > 0);
      }, {}, visibleSelector);
      await page.mouse.move(0, 0);
      await page.evaluate(async () => {
        document.activeElement?.blur?.();
        await document.fonts.ready;
        await Promise.all(document.getAnimations()
          .filter(animation => Number.isFinite(animation.effect?.getComputedTiming().endTime))
          .map(animation => animation.finished.catch(() => {})));
      });
      const identity = await page.$eval(visibleSelector, surface => {
        const control = surface.querySelector('input:not([type=checkbox],[type=radio])');
        const primary = surface.querySelector('.button-primary');
        const logo = document.querySelector('.site-header .brand img');
        return {
          logo: logo?.naturalWidth > 0 && logo.alt.includes('CONFENGE'),
          menu: document.querySelector('.menu-toggle')?.textContent.trim() === 'Menu',
          type: getComputedStyle(document.querySelector('main h1')).fontFamily.startsWith('"Archivo Var"'),
          field: !control || getComputedStyle(control).fontFamily.startsWith('"Archivo Var"'),
          action: !primary || getComputedStyle(primary).fontFamily.startsWith('"Archivo Var"'),
          fits: document.documentElement.scrollWidth <= innerWidth,
        };
      });
      assert.deepEqual(identity, { logo: true, menu: true, type: true, field: true, action: true, fits: true },
        `CONFENGE design system at ${stateName}/${viewport.id}`);
      const filename = `axe-${stateName}-${viewport.id}`;
      await capture(`${filename}.png`);
      await page.addScriptTag({ content: axeSource });
      const results = await page.evaluate(options => window.axe.run(document, options), axeOptions);
      const counts = { critical: 0, serious: 0, moderate: 0, minor: 0 };
      for (const violation of results.violations) counts[violation.impact] = (counts[violation.impact] || 0) + 1;
      const blocking = counts.critical + counts.serious;
      // Keep every finding and target, without copying form values or node HTML.
      const findings = items => items.map(item => ({ id: item.id, impact: item.impact,
        description: item.description, help: item.help, help_url: item.helpUrl,
        nodes: item.nodes.map(node => ({ target: node.target, failure_summary: node.failureSummary })) }));
      const evidence = {
        schema_version: 'marketplace-accessibility-state-v1', generated_at: new Date().toISOString(),
        route: '/profissionais/', fixture_only: true, state: stateName, scope: 'document',
        required_visible: visibleSelector, viewport: { id: viewport.id, ...page.viewport(),
          isMobile: Boolean(page.viewport().isMobile), hasTouch: Boolean(page.viewport().hasTouch) },
        viewport_policy: 'data/quality/interface-coverage-policy.json',
        axe_version: results.testEngine.version, options: axeOptions, blocking_impacts: ['critical', 'serious'],
        counts, blocking, screenshot: `${filename}.png`, violations: findings(results.violations),
        incomplete: findings(results.incomplete), passed_rules: results.passes.map(item => item.id),
        inapplicable_rules: results.inapplicable.map(item => item.id),
      };
      writeFileSync(join(report, `${filename}.json`), `${JSON.stringify(evidence, null, 2)}\n`);
      axeAudits.push({ state: stateName, viewport: viewport.id, counts, blocking, report: `${filename}.json` });
      assert.equal(blocking, 0, `No critical/serious axe violations in ${stateName}/${viewport.id}: ${results.violations
        .filter(item => ['critical', 'serious'].includes(item.impact)).map(item => item.id).join(', ')}`);
    }
  } finally {
    await page.setViewport(originalViewport);
  }
}
try {
  await page.setViewport({ width: 1280, height: 900 });
  await page.goto(url, { waitUntil: 'networkidle0' });
  await visible('#market-unavailable-actions');
  assert.equal(await page.$eval('#market-workbench', node => node.hidden), true);
  assert.equal(await page.$eval('meta[name=robots]', node => node.content), 'index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1');
  assert.equal(await page.$eval('#market-unavailable-actions a', node => node.getAttribute('href')), '#contratar');
  assert.equal(count('providers'), 0, 'Disabled service does not pretend to search');
  const registrationPath = '/profissionais/#cadastro-profissional';
  for (const menu of ['.desktop-nav', '.mobile-nav']) {
    assert.deepEqual(await page.$$eval(`${menu} [data-nav-group=servicos] [data-nav-destination]`, links => links
      .filter(link => link.dataset.navDestination === 'marketplace' || link.dataset.navDestination === 'cadastro-profissional')
      .map(link => link.getAttribute('href'))), ['/profissionais/', registrationPath]);
  }
  assert.equal(await page.$eval('[data-cta-id=marketplace-provider-signup-footer]', link => link.getAttribute('href')), registrationPath);
  await capture('unavailable-desktop.png');
  await auditAccessibility('unavailable', '#market-unavailable-actions');

  const noScript = await browser.newPage();
  try {
    await noScript.setJavaScriptEnabled(false);
    await noScript.goto(`${url}#contratar`);
    await noScript.waitForSelector('#contratar .form-nojs-note', { visible: true });
    assert.equal(await noScript.$eval('#formulario-contato fieldset', node => getComputedStyle(node).display), 'none');
    assert.equal(await noScript.$eval('#contratar .market-actions a', link => new URL(link.href).hostname), 'wa.me');
  } finally { await noScript.close(); }

  await page.click('#market-unavailable-actions a');
  assert.equal(new URL(page.url()).hash, '#contratar');
  await page.waitForFunction(() => {
    const top = document.querySelector('#contratar').getBoundingClientRect().top;
    return scrollY > 0 && top >= 0 && top < innerHeight / 2;
  });
  // Move like a keyboard visitor before resetting scroll for audit screenshots.
  await page.keyboard.press('Tab');
  const intake = '#formulario-contato';
  assert.equal(await page.$eval(`${intake} select`, node => node.value), 'ainda não sei qual serviço');
  assert.match(await page.$eval(`${intake} textarea`, node => node.placeholder), /O que precisa avançar/);
  const formFollowsExplanation = () => page.evaluate(() => document.querySelector('#formulario-contato').getBoundingClientRect().top
    >= document.querySelector('#market-demand-title').getBoundingClientRect().bottom);
  await page.setViewport({ width: 390, height: 844 });
  assert.equal(await formFollowsExplanation(), true, 'Mobile shows the intake explanation before its fields');
  await page.setViewport({ width: 1280, height: 900 });
  await auditAccessibility('demand', intake);
  const brief = 'Precisamos de uma vistoria em Florianópolis, SC, por causa de infiltração.';
  await page.select(`${intake} select[name=estagio]`, 'obra ou imóvel para inspecionar ou documentar');
  await fill(`${intake} textarea[name=mensagem]`, brief);
  await fill(`${intake} input[name=nome]`, 'Solicitante do teste');
  await fill(`${intake} input[name=email]`, 'demanda@example.invalid');
  await submit(intake);
  assert.equal(leadCalls.length, 0, 'Demand requires explicit request consent');
  await checked(`${intake} input[name=consentimento]`); await submit(intake);
  await page.waitForFunction(() => document.querySelector('#form-status').classList.contains('is-error'));
  assert.equal(leadCalls.length, 1);
  assert.doesNotMatch(await page.$eval('#form-status', element => element.textContent), /foi registrada|Protocolo:/i);
  assert.equal(await page.$eval(`${intake} textarea`, element => element.value), brief, 'An unconfirmed request keeps the brief for retry');
  await visible('#form-status [data-wa-fallback]');
  leadResponse = { status: 201, data: { ok: true, lead_id: 'lead-marketplace-test-001' } };
  await submit(intake);
  await page.waitForFunction(() => document.querySelector('#form-status').textContent.includes('lead-marketplace-test-001'));
  assert.equal(leadCalls.length, 2);
  const [first, retry] = leadCalls;
  assert.ok(first.idempotencyKey);
  assert.equal(retry.idempotencyKey, first.idempotencyKey, 'An unchanged retry uses the same idempotency key');
  assert.equal(retry.payload.asset_id, 'engineering-marketplace');
  assert.equal(retry.payload.cta_id, 'marketplace-demand-submit');
  assert.equal(retry.payload.route_family, 'marketplace-engenharia');
  assert.equal(retry.payload.jornada, 'obra');
  assert.equal(retry.payload.seller_id, undefined);
  assert.deepEqual(calls.map(call => call.op), ['config'], 'Demand capture works without any marketplace account or catalog call');
  assert.doesNotMatch(await page.evaluate(() => JSON.stringify([localStorage, sessionStorage])), /demanda@example\.invalid|Solicitante do teste|infiltração/);

  enabled = true; await page.click('#market-retry'); await visible('.market-provider-card');
  await page.goto(`${origin}${registrationPath}`, { waitUntil: 'networkidle0' });
  await visible('#market-auth-form');
  assert.equal(await page.$eval('#market-auth-form input[value=provider]', node => node.checked), true);
  assert.equal(await page.$eval('#market-mode-register', node => node.getAttribute('aria-pressed')), 'true');
  await page.goto(url, { waitUntil: 'networkidle0' });
  // An empty catalog routes demand to the intake and recruits professionals instead of ending the visit.
  catalogEmpty = true; await page.reload({ waitUntil: 'networkidle0' }); await visible('.market-empty--catalog');
  assert.equal(await page.$eval('#market-search-form', node => node.hidden), true, 'Empty catalog hides a search that cannot return results');
  assert.equal(await page.$eval('.market-empty--catalog a.button-primary', node => node.getAttribute('href')), '#contratar');
  assert.equal(await page.$eval('.market-empty--catalog a.button-primary', node => node.dataset.ctaId), 'marketplace-empty-intake');
  await page.click('.market-empty--catalog a.button-primary');
  assert.equal(new URL(page.url()).hash, '#contratar');
  await visible(intake);
  // The anchor scrolls smoothly; a click aimed mid-scroll lands elsewhere.
  await page.evaluate(() => document.querySelector('.market-empty--catalog button').scrollIntoView({ block: 'center', behavior: 'instant' }));
  await page.evaluate(async () => { let last; do { last = scrollY; await new Promise(resolve => setTimeout(resolve, 150)); } while (scrollY !== last); });
  await page.click('.market-empty--catalog button');
  assert.equal(await page.$eval('#market-tab-account', node => node.getAttribute('aria-selected')), 'true', 'Empty catalog invites professionals to register');
  assert.equal(await page.$eval('#market-auth-form input[value=provider]', node => node.checked), true);
  assert.equal(await page.$eval('#market-mode-register', node => node.getAttribute('aria-pressed')), 'true');
  await fill('#market-auth-form input[name=first_name]', 'Engenheira'); await fill('#market-auth-form input[name=last_name]', 'Teste');
  await fill('#market-auth-form input[name=name]', 'Perfil para revisão');
  await fill('#market-auth-form input[name=email]', 'nova-profissional@example.invalid'); await fill('#market-password', 'browser-test-password');
  await checked('#market-auth-form input[name=consent]'); await submit('#market-auth-form');
  await visible('#market-profile-progress');
  assert.equal(latest('register').body.role, 'provider');
  assert.equal(await page.$eval('#market-profile-progress [aria-current=step]', node => node.textContent), 'Enviar perfil');
  assert.equal(await page.evaluate(() => document.activeElement.id), 'market-profile-title');
  assert.equal(await page.$eval('#market-profile-extras', node => node.open), false);
  assert.equal(await page.$eval('#market-profile-sharing', node => node.hidden), true);
  await fill('#market-profile-form input[name=name]', 'Perfil para revisão');
  await fill('#market-profile-form textarea[name=description]', 'Faço revisão de projetos e entrego o registro de ajustes e o memorial.');
  await fill('#market-profile-form input[name=city]', 'Florianópolis');
  await page.select('#market-profile-uf', 'SC');
  await fill('#market-profile-form input[name=registration]', 'TESTE123');
  await checked('#market-profile-form input[name=modalities][value=remoto]');
  await checked(`#market-profile-form input[name=specialties][value=${canonicalIntents[0]}]`);
  await checked('#market-profile-form input[name=consent]'); await submit('#market-profile-form');
  await page.waitForFunction(() => document.querySelector('#market-profile-visibility').textContent.includes('em revisão'));
  assert.equal(await page.$eval('#market-profile-progress [aria-current=step]', node => node.textContent), 'Revisão e publicação');
  assert.equal(await page.$eval('#market-profile-sharing', node => node.hidden), true, 'A pending profile does not offer a public link');
  const shareHash = `#perfil=${provider.id}`;
  await page.goto(`${url}${shareHash}`);
  await page.waitForFunction(() => document.querySelector('#market-search-status').textContent.includes('não está disponível'));
  assert.equal(await page.$eval('#market-provider-view', node => node.hidden), true, 'A pending profile is inaccessible by direct link');

  // Simulate the independent operator approval and reread the real public projection.
  profileVisibility = 'published'; catalogEmpty = false;
  await page.goto(`${url}#minha-conta`); await page.reload({ waitUntil: 'domcontentloaded' });
  await visible('#market-profile-sharing');
  const shareLink = await page.$eval('#market-profile-public-link', link => link.href);
  assert.equal(shareLink, `${url}${shareHash}`);
  assert.equal(await page.$eval('#market-connect', node => node.disabled), true);
  session = { authenticated: false }; await page.goto(shareLink); await page.reload({ waitUntil: 'networkidle0' });
  await visible('#market-provider-name');
  assert.equal(await page.$eval('#market-provider-name', node => node.textContent), 'Perfil para revisão');
  assert.equal(await page.$eval('#market-provider-view a[href="#contratar"]', link => link.textContent), 'Enviar demanda à CONFENGE');
  Object.assign(provider, structuredClone(originalProvider));
  await page.goto(url, { waitUntil: 'networkidle0' }); await page.reload({ waitUntil: 'networkidle0' }); await visible('.market-provider-card');
  assert.equal(await page.$eval('#market-search-form', node => node.hidden), false, 'Search returns once profiles exist');
  assert.match(await page.$eval('.market-provider-card', node => node.textContent), /Ainda sem avaliações/);
  assert.equal(await page.$$eval('.market-provider-card img', nodes => nodes.length), 0, 'Provider text is not executable HTML');
  assert.deepEqual(await page.$$eval('#market-request-intent option[value]:not([value=""])', nodes => nodes.map(node => node.value)), canonicalIntents, 'Public category IDs match the backend subset');
  for (const width of [320, 390, 768, 1280]) await geometry(width);
  await capture('search-desktop.png');
  await page.focus('#market-tab-search'); await page.keyboard.press('ArrowRight');
  assert.equal(await page.$eval('#market-tab-account', node => node.getAttribute('aria-selected')), 'true', 'Tabs support keyboard navigation');
  await tab('search');
  await fill('#market-query', 'empty'); await submit('#market-search-form'); await page.waitForFunction(() => document.querySelector('#market-provider-list').textContent.includes('Nenhum perfil'));
  await fill('#market-query', 'failure'); await submit('#market-search-form'); await page.waitForFunction(() => document.querySelector('#market-search-status').dataset.tone === 'error');
  await fill('#market-query', 'old'); await submit('#market-search-form');
  await fill('#market-query', 'current'); await page.$eval('#market-search-form', form => form.requestSubmit());
  await page.waitForFunction(() => document.querySelector('#market-provider-list').textContent.includes('Consulta mais recente'));
  await new Promise(resolve => setTimeout(resolve, 180));
  assert.doesNotMatch(await page.$eval('#market-provider-list', node => node.textContent), /ultrapassada/, 'Stale search response is discarded');
  await fill('#market-query', ''); await submit('#market-search-form'); await visible('.market-provider-card button');
  await page.click('.market-provider-card button'); await visible('#market-provider-view');
  assert.equal(await page.$$eval('#market-provider-detail a', nodes => nodes.length), 1, 'Unsafe provider URL is omitted');
  assert.equal(await page.$eval('#market-provider-detail a', node => node.href), 'https://example.invalid/portfolio');
  assert.match(await page.$eval('#market-provider-detail', node => node.textContent), /Registro informado/);
  await page.click('#market-request-start'); await page.click('#market-request-login');
  await page.click('#market-mode-register'); await checked('#market-auth-form input[value=customer]');
  await fill('#market-auth-form input[name=first_name]', 'Cliente'); await fill('#market-auth-form input[name=last_name]', 'Teste');
  await fill('#market-auth-form input[name=email]', 'cliente@example.invalid'); await fill('#market-password', 'browser-test-password');
  await auditAccessibility('registration', '#market-auth-form');
  const registrationsBeforeConsent = count('register');
  await submit('#market-auth-form'); assert.equal(count('register'), registrationsBeforeConsent, 'Registration requires consent');
  await checked('#market-auth-form input[name=consent]'); await submit('#market-auth-form'); await visible('#market-request-form');
  assert.equal(latest('register').body.consent, true); assert.equal(latest('register').body.terms_version, terms);
  assert.deepEqual(await page.$$eval('#market-request-intent option[value]:not([value=""])', nodes => nodes.map(node => node.value)), provider.profile.specialties, 'Only the selected professional specialties can receive requests');
  await fill('#market-request-form input[name=title]', 'Projeto estrutural para revisão');
  await page.select('#market-request-intent', canonicalIntents[0]);
  await fill('#market-request-form textarea[name=description]', 'Preciso de revisão dos projetos estruturais e relatório técnico das interferências identificadas.');
  await fill('#market-request-form input[name=location]', 'Florianópolis, SC');
  await auditAccessibility('request', '#market-request-form');
  await submit('#market-request-form'); assert.equal(count('request'), 0, 'Request requires explicit consent');
  await checked('#market-request-form input[name=consent]'); await submit('#market-request-form'); await visible('.market-request-card');
  assert.equal(latest('request').body.terms_version, terms); assert.equal(contracts[0].status, 'requested');
  assert.equal(await page.$$eval('[data-action=quote],[data-action=complete],[data-action=review]', nodes => nodes.length), 0);

  await login('provider');
  assert.equal(await page.$eval('#market-auth-form input[name=email]', node => node.value), 'provider@example.invalid');
  assert.equal(await page.$eval('#market-password', node => node.value), '', 'Password cleared after authentication');
  await fill('#market-profile-form input[name=name]', 'Profissional de teste');
  await fill('#market-profile-form textarea[name=description]', 'Perfil exclusivo de teste para projetos e revisões técnicas de estruturas.');
  const profileSaves = () => calls.filter(call => call.op === 'vendor-profile' && call.method === 'POST').length;
  const savesBeforeUnsafeUrl = profileSaves();
  await fill('#market-profile-form input[name=website_url]', 'http://example.invalid');
  await checked('#market-profile-form input[name=consent]'); await submit('#market-profile-form');
  await page.waitForFunction(() => document.querySelector('#market-profile-form [data-form-status]').textContent.includes('https://'));
  assert.equal(profileSaves(), savesBeforeUnsafeUrl);
  await fill('#market-profile-form input[name=website_url]', 'https://example.invalid');
  await submit('#market-profile-form'); await page.waitForFunction(() => document.querySelector('#market-profile-form [data-form-status]').dataset.tone === 'success');
  assert.equal(await page.$eval('#market-profile-sharing', node => node.hidden), true, 'An edit clears publication until reviewed again');
  assert.equal(latest('vendor-profile').body.consent, true); assert.deepEqual(latest('vendor-profile').body.profile.specialties, [canonicalIntents[0]]);
  await auditAccessibility('profile', '#market-profile-form');
  await geometry(390); await capture('provider-mobile.png'); await geometry(1280);
  assert.equal(await page.$eval('#market-connect', node => node.disabled), true, 'Unavailable payments cannot start onboarding');
  await tab('requests'); await visible('[data-action=quote]');
  const quote = '[data-action=quote]';
  await fill(`${quote} input[name=amount]`, '12.34');
  await fill(`${quote} textarea[name=scope]`, 'Revisão dos projetos estruturais, relatório técnico e reunião de apresentação dos resultados.');
  await fill(`${quote} input[name=deadline]`, '2099-12-31');
  await checked(`${quote} input[name=confirmed]`); await submit(quote);
  await page.waitForFunction(() => document.querySelector('[data-action=quote] [data-form-status]').textContent.includes('2.500,00'));
  assert.equal(count('request-action'), 0, 'Ambiguous money notation is rejected');
  await fill(`${quote} input[name=amount]`, '1.234,56');
  assert.match(await page.$eval(quote, node => node.textContent), /123,45.*1\.111,11/s, 'Exact fee and professional share are shown before quote');
  await auditAccessibility('quote', quote);
  await checked(`${quote} input[name=confirmed]`, false); await submit(quote); assert.equal(count('request-action'), 0, 'Provider commission acceptance is required');
  await checked(`${quote} input[name=confirmed]`); await submit(quote); await page.waitForFunction(() => document.querySelector('.market-state')?.textContent === 'Proposta recebida');
  assert.equal(latest('request-action').body.amount_cents, 123456); assert.equal(latest('request-action').body.deadline, '2099-12-31');
  assert.equal(latest('request-action').body.expected_commission_bps, 1000);
  assert.equal(contracts[0].proposal.fee_cents, 12345);

  await login('customer'); await tab('requests'); await visible('[data-action=accept]');
  assert.match(await page.$eval('.market-request-reference', node => node.textContent), /Protocolo ereq_frontend1.*Revisão 1/);
  assert.match(await page.$eval('.market-contract-identity', node => node.textContent), /Profissional de teste.*CREA TESTE123/s, 'The professional identity is visible before acceptance');
  const seenRevision = contracts[0].revision;
  Object.assign(contracts[0], domain.applyAction(contracts[0], { role: 'provider', sellerId: provider.id, commissionBps,
    providerProfile: { id: provider.id, name: provider.name, registration_board: provider.profile.registration_board, registration: provider.profile.registration } },
    { action: 'quote', amount_cents: 125000, scope: 'Revisão estrutural atualizada com memorial e reunião de entrega dos resultados.', deadline: '2099-12-31', expected_commission_bps: commissionBps }));
  await checked('[data-action=accept] input[name=confirmed]'); await submit('[data-action=accept]');
  await page.waitForFunction(() => document.querySelector('[data-action=accept] [data-form-status]').dataset.tone === 'error');
  assert.equal(latest('request-action').body.revision, seenRevision, 'Acceptance sends the revision the customer actually read');
  assert.equal(contracts[0].status, 'quoted', 'Changed quotation is not accepted');
  await page.click('#market-refresh-requests'); await page.waitForFunction(() => document.querySelector('.market-price')?.textContent.includes('1.250,00'));
  await checked('[data-action=accept] input[name=confirmed]'); await submit('[data-action=accept]');
  await page.waitForFunction(() => document.querySelector('.market-state')?.textContent === 'Proposta aceita');
  assert.equal(latest('request-action').body.revision, contracts[0].revision);
  assert.match(await page.$eval('#market-request-list', node => node.textContent), /pagamento online ainda não está disponível/);
  assert.equal(count('checkout'), 0);

  paymentsEnabled = true;
  await page.evaluate(() => history.replaceState(null, '', '#contratacoes'));
  await page.reload({ waitUntil: 'domcontentloaded' }); await visible('.market-request-card');
  const checkoutReturn = `${url}?session_id=cs_test_browser#contratacoes`;
  await page.evaluate(returnUrl => history.replaceState(null, '', returnUrl), checkoutReturn);
  await page.reload({ waitUntil: 'domcontentloaded' }); await visible('.market-request-card');
  assert.equal(contracts[0].status, 'accepted');
  assert.equal(await page.$eval('.market-state', node => node.textContent), 'Proposta aceita', 'Payment return URL cannot fabricate paid status');
  assert.match(await page.$eval('#market-request-list', node => node.textContent), /sem aguardar a conclusão/, 'Payment timing is explicit before checkout');
  await page.click('.market-request-action button');
  await page.waitForFunction(() => document.querySelector('.market-request-action [role=status]').textContent.includes('confirmar a resposta'));
  assert.equal(page.url(), checkoutReturn); assert.deepEqual(navigationAttempts, [], 'Untrusted payment redirect is refused');
  checkoutError = 'PAYMENT_RECONCILIATION_REQUIRED'; await page.click('.market-request-action button');
  await page.waitForFunction(() => document.querySelector('.market-request-action button')?.textContent === 'Pagamento em conferência');
  assert.equal(await page.$eval('.market-request-action button', node => node.disabled), true, 'An interrupted payment requires reconciliation before another attempt');
  checkoutError = ''; await page.reload({ waitUntil: 'networkidle0' }); await visible('.market-request-card');
  checkoutUrl = 'https://checkout.stripe.com/c/pay/test';
  await Promise.all([page.waitForRequest(request => request.url() === checkoutUrl), page.click('.market-request-action button')]);
  assert.deepEqual(latest('checkout').body, { id: contracts[0].id });
  assert.deepEqual(navigationAttempts, [checkoutUrl], 'Only the expected payment host may be opened');

  // Verified payment is a fixture from the server. The UI itself never moves it.
  contracts[0].status = 'paid'; contracts[0].payment = { status: 'paid', amount_cents: 125000, fee_cents: 12500 };
  await page.goto(url, { waitUntil: 'networkidle0' }); await login('provider'); await tab('requests'); await visible('[data-action=deliver]');
  await fill('[data-action=deliver] textarea[name=note]', 'Relatório e memorial entregues para conferência no endereço informado ao cliente.');
  await submit('[data-action=deliver]'); await page.waitForFunction(() => document.querySelector('.market-state')?.textContent === 'Entrega disponível');
  await login('customer'); await tab('requests'); await visible('[data-action=complete]');
  await checked('[data-action=complete] input[name=confirmed]'); await submit('[data-action=complete]'); await visible('[data-action=review]');
  await page.select('[data-action=review] select[name=rating]', '5');
  await fill('[data-action=review] textarea[name=note]', 'Entrega de teste conferida <img src=x onerror=alert(1)>');
  await auditAccessibility('review', '[data-action=review]');
  await submit('[data-action=review]'); await page.waitForFunction(() => !document.querySelector('[data-action=review]'));
  assert.equal(contracts[0].review.rating, 5); assert.equal(await page.$$eval('.market-request-card img', nodes => nodes.length), 0);
  await geometry(390); await capture('completed-mobile.png');

  // A stale private response must not reappear after logout.
  delayRequests = true; await tab('requests'); await tab('account'); await page.click('#market-logout'); await visible('#market-auth-view');
  await new Promise(resolve => setTimeout(resolve, 300)); delayRequests = false;
  assert.equal(await page.$eval('#market-request-list', node => node.children.length), 0);
  assert.equal(await page.$eval('#market-auth-form input[name=email]', node => node.value), '', 'Account data is cleared at logout');
  assert.equal(await page.$eval('#market-password', node => node.value), '');
  const storage = await page.evaluate(() => JSON.stringify({ local: { ...localStorage }, session: { ...sessionStorage } }));
  assert.doesNotMatch(storage, /browser-test-password|cliente@example\.invalid|provider@example\.invalid/, 'No marketplace credentials or personal fields in browser storage');

  // Password recovery: request, single-use link, new password. No token stays in the address.
  session = { authenticated: false };
  await page.click('#market-mode-login'); await checked('#market-auth-form input[value=provider]');
  await fill('#market-auth-form input[name=email]', 'provider@example.invalid'); await page.click('#market-forgot-open'); await visible('#market-forgot-form');
  assert.equal(await page.$eval('#market-auth-form', node => node.hidden), true);
  await geometry(390); await auditAccessibility('password-forgot', '#market-forgot-form');
  await submit('#market-forgot-form'); await page.waitForSelector('#market-forgot-form [data-form-status][data-tone=success]', { visible: true });
  assert.deepEqual(latest('password-forgot').body, { role: 'provider', email: 'provider@example.invalid' });
  await page.goto('about:blank'); await page.goto(`${origin}/profissionais/#nova-senha=provider.used.link.token`, { waitUntil: 'networkidle0' }); await visible('#market-reset-form');
  assert.equal(new URL(page.url()).hash, '', 'The link leaves the address bar at once');
  await geometry(390); await auditAccessibility('password-reset', '#market-reset-form');
  await fill('#market-new-password', 'uma-nova-senha-longa'); await fill('#market-reset-form input[name=confirmation]', 'outra-senha-diferente');
  await submit('#market-reset-form'); await page.waitForSelector('#market-reset-form [data-tone=error]', { visible: true });
  assert.equal(count('password-reset'), 0, 'Different passwords are not sent');
  await fill('#market-reset-form input[name=confirmation]', 'uma-nova-senha-longa'); await submit('#market-reset-form');
  await page.waitForFunction(() => /já foi usado/.test(document.querySelector('#market-reset-form [data-form-status]').textContent));
  await page.evaluate(() => { location.hash = '#nova-senha=provider.fresh.link.token'; });
  await page.waitForFunction(() => location.hash === ''); await visible('#market-reset-form');
  await fill('#market-new-password', 'uma-nova-senha-longa'); await fill('#market-reset-form input[name=confirmation]', 'uma-nova-senha-longa'); await submit('#market-reset-form');
  await visible('#market-auth-form');
  assert.deepEqual(latest('password-reset').body, { role: 'provider', token: 'fresh.link.token', password: 'uma-nova-senha-longa' });
  assert.equal(await page.$eval('#market-auth-form input[value=provider]', node => node.checked), true);
  assert.doesNotMatch(await page.evaluate(() => JSON.stringify([localStorage, sessionStorage, document.querySelector('#market-new-password').value])), /fresh\.link|senha-longa/);

  session = account('provider'); commissionBps = null; contracts[0].status = 'requested'; contracts[0].proposal = null;
  const sessionReadsBeforeReturn = count('session');
  await page.goto(`${url}#minha-conta`, { waitUntil: 'networkidle0' });
  // A hash-only navigation keeps the logged-out document. An external Connect
  // return loads a new document, so reload explicitly and verify its session.
  await page.reload({ waitUntil: 'networkidle0' });
  assert.ok(count('session') > sessionReadsBeforeReturn, 'Connect return reloads the authenticated session');
  await visible('#market-account-view');
  await page.waitForFunction(() => !document.querySelector('#market-profile-form > fieldset').disabled);
  assert.equal(await page.$eval('#market-tab-account', node => node.getAttribute('aria-selected')), 'true', 'Connect return opens the account');
  await tab('requests'); await visible('.market-request-card');
  assert.equal(await page.$$eval('[data-action=quote]', nodes => nodes.length), 0, 'Undefined commission cannot be silently accepted');
  assert.match(await page.$eval('#market-request-list', node => node.textContent), /definição das condições comerciais/);

  const cachedPage = `${url}?legacy-markup`;
  session = { authenticated: false };
  await page.goto(`${cachedPage}#cadastro-profissional`, { waitUntil: 'domcontentloaded' });
  await visible('#market-auth-form');
  assert.equal(await page.$eval('#market-auth-heading', node => node.textContent), 'Crie sua conta profissional');
  session = account('provider'); profileVisibility = 'published';
  await page.goto(`${cachedPage}#minha-conta`, { waitUntil: 'domcontentloaded' });
  await page.reload({ waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => !document.querySelector('#market-profile-form > fieldset').disabled);
  assert.match(await page.$eval('#market-profile-visibility', node => node.textContent), /publicado/);

  assert.deepEqual(runtimeErrors, [], `No browser/server errors: ${runtimeErrors.join(', ')}`);
  assert.deepEqual(axeAudits.map(item => `${item.state}/${item.viewport}`).sort(), expectedAxeAudits,
    'Every required accessibility state is audited at every policy viewport');
  console.log('Marketplace browser checks passed: demand receipt without an account or catalog, professional review and private/public link states, canonical categories, safe rendering, proposal and payment gates, responsive layout and accessibility at mobile/desktop widths.');
} catch (error) {
  await capture('failure.png').catch(() => {});
  throw error;
} finally {
  try {
    const complete = JSON.stringify(axeAudits.map(item => `${item.state}/${item.viewport}`).sort()) === JSON.stringify(expectedAxeAudits);
    const blocking = axeAudits.reduce((total, item) => total + item.blocking, 0);
    writeFileSync(join(report, 'axe-summary.json'), `${JSON.stringify({
      schema_version: 'marketplace-accessibility-summary-v1', fixture_only: true,
      complete, ok: complete && blocking === 0,
      expected_audits: expectedAxeAudits.length, completed_audits: axeAudits.length,
      blocking, audits: axeAudits,
    }, null, 2)}\n`);
  } finally {
    try { await browser.close(); }
    finally { await new Promise(resolve => server.close(resolve)); }
  }
}
