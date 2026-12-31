// Buys the valuation report on a phone viewport against the real HTTP handler
// with a synthetic payment provider. No external request leaves the machine.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import puppeteer from 'puppeteer-core';
const require = createRequire(import.meta.url);
const { createServiceHttp } = require('../../runtime/project-commerce/service-http.cjs');
const root = path.resolve(import.meta.dirname, '../..');
const shots = process.env.VALUATION_SHOTS || '';
const storageRoot = fs.mkdtempSync(path.join(os.tmpdir(), 'valuation-browser-')); fs.chmodSync(storageRoot, 0o700);
let fact, enabled = true, outage = false, creations = 0, offline = false, clock = Date.now();
const config = { mode: 'live', configured: true, get purchasesEnabled() { return enabled; }, origin: 'https://confenge.com.br', storageRoot,
  accessToken: 'fixture'.repeat(8), webhookSecret: 'fixture'.repeat(8), sellerId: '123' };
const app = createServiceHttp({ config, env: {}, onIncident() {}, clock: () => clock, providerFactory: () => ({ verifySellerEnvironment: async () => {},
  findOrderId: async () => 'ORD000000000009', getOrder: async () => { if (outage) throw Error('provider down'); return { ...fact }; },
  async createCheckoutOrder(i) { creations++; return fact = { providerId: 'ORD000000000009', reference: i.id, amountCents: i.amountCents, currency: 'BRL', state: 'pending',
    paymentFlow: 'checkout', providerUpdatedAt: clock, checkoutUrl: 'https://www.mercadopago.com.br/checkout/v1/redirect?pref_id=x' }; } }) });
const types = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.mjs': 'text/javascript', '.png': 'image/png', '.svg': 'image/svg+xml', '.woff2': 'font/woff2' };
const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://x');
  if (url.pathname === '/api/web/project-orders') {
    let body = ''; for await (const c of req) body += c;
    const out = await app.api({ httpMethod: req.method, queryStringParameters: Object.fromEntries(url.searchParams), headers: { ...req.headers, origin: config.origin }, body });
    res.writeHead(out.statusCode, out.headers); return res.end(out.body);
  }
  let file = path.join(root, url.pathname); if (file.endsWith('/')) file += 'index.html';
  if (!fs.existsSync(file)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': types[path.extname(file)] || 'application/octet-stream' }); res.end(fs.readFileSync(file));
}).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const base = `http://127.0.0.1:${server.address().port}`;
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH || '/usr/bin/google-chrome', headless: true, args: ['--no-sandbox'] });
try {
  const page = await browser.newPage(); const errors = []; let external = '';
  page.on('pageerror', e => errors.push(e.message));
  await page.setRequestInterception(true);
  page.on('request', r => { if (offline && r.url().includes('/api/web/')) return r.abort(); if (r.url().startsWith(base) || r.url().startsWith('data:')) return r.continue();
    if (r.isNavigationRequest()) { external = r.url(); return r.respond({ status: 200, contentType: 'text/html', body: 'pagamento sintetico' }); } r.abort(); });
  const shot = async name => { if (shots) await page.screenshot({ path: path.join(shots, `${name}.png`) }); };
  for (const width of [360, 390, 1280]) {
    await page.setViewport({ width, height: 844 });
    await page.goto(`${base}/avaliacao-imoveis-urbanos/`, { waitUntil: 'load' });
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true, `overflow at ${width}`);
    if (width === 1280) { await page.$eval('#comprar', n => n.scrollIntoView()); await shot('compra-1280'); }
  }
  await page.setViewport({ width: 390, height: 844 });
  await page.goto(`${base}/avaliacao-imoveis-urbanos/`, { waitUntil: 'load' });
  const buy = await page.$eval('[data-cta-id$="-hero-buy"]', n => n.getBoundingClientRect().bottom);
  assert(buy < 844, 'the purchase button is on the first screen'); await shot('topo-390');
  await page.click('[data-cta-id$="-hero-buy"]'); await new Promise(r => setTimeout(r, 700)); await shot('compra-390');
  const steps = []; await page.exposeFunction('seenStep', (name, data) => { if (name === 'valuation_order_step') steps.push(data); });
  await page.evaluateOnNewDocument(() => Object.defineProperty(window, 'confengeTrack', { get: () => (name, data) => window.seenStep(name, data), set() {} }));
  await page.evaluate(() => { window.confengeTrack = (name, data) => window.seenStep(name, data); });
  await page.click('#vc-pay');
  assert.match(await page.$eval('#vc-message', n => n.textContent), /Tipo de imóvel/);
  await page.click('[name=delivery][value=express]'); assert.equal(await page.$eval('#vc-pay', n => n.textContent), 'Pagar R$ 1.798');
  await page.select('#vc-type', 'casa'); await page.select('#vc-purpose', 'inventario'); await page.type('#vc-city', 'Manaus'); await page.select('#vc-state', 'AM');
  await page.type('#vc-name', 'Pessoa Sintética'); await page.type('#vc-phone', '(11) 9 9999-9999'); await page.type('#vc-email', 'buyer@example.com');
  await page.click('#vc-pay'); assert.match(await page.$eval('#vc-message', n => n.textContent), /condições/);
  await page.click('#vc-terms'); assert.equal(await page.$eval('#vc-message', n => n.hidden), true); await page.$eval('#vc-city', n => n.scrollIntoView()); await shot('preenchido-390');
  await Promise.all([page.waitForNavigation({ timeout: 15000 }), page.click('#vc-pay')]);
  assert.match(external, /^https:\/\/www\.mercadopago\.com\.br\/checkout\//); assert.equal(creations, 1);
  assert.deepEqual(steps.map(x => x.step), ['started', 'order_created', 'payment_opened']); assert(steps.every(x => Object.keys(x).join() === 'step,delivery'));
  fact.state = 'paid'; fact.providerUpdatedAt = clock += 60_000;
  await page.goto(`${base}/avaliacao-imoveis-urbanos/?pedido=${fact.reference}#pedido`, { waitUntil: 'load' });
  await page.waitForFunction(() => !document.getElementById('vc-order-paid').hidden, { timeout: 10000 });
  await page.reload({ waitUntil: 'load' }); await page.waitForFunction(() => !document.getElementById('vc-order-paid').hidden, { timeout: 10000 });
  assert.equal(steps.filter(x => x.step === 'payment_confirmed').length, 1, 'a paid order is measured once');
  assert.equal(await page.$eval('#vc-form', n => n.hidden), true);
  assert.equal(await page.$eval('#vc-order-pay', n => getComputedStyle(n).display), 'none', 'a paid order offers no second payment');
  const send = new URL(await page.$eval('#vc-order-send', n => n.href)); assert.equal(send.host, 'wa.me');
  assert(send.searchParams.get('text').includes(fact.reference)); assert.doesNotMatch(send.href, /buyer|99999|Sint/); await new Promise(r => setTimeout(r, 300)); await shot('pago-390');
  const visible = id => page.$eval(id, n => Boolean(n.getClientRects().length));
  const consult = async () => { clock += 60_000; await page.goto(`${base}/avaliacao-imoveis-urbanos/`, { waitUntil: 'load' }); await new Promise(r => setTimeout(r, 500)); };
  // The provider is down: a buyer who already paid still sees the paid order.
  outage = true; await consult();
  assert.match(await page.$eval('#vc-order-title', n => n.textContent), /confirmado/); assert.equal(await visible('#vc-pay'), false);
  // The site is unreachable: nothing says "não foi cobrado" and no new payment is offered.
  offline = true; await consult();
  assert.match(await page.$eval('#vc-order-state', n => n.textContent), /não pague de novo/); assert.equal(await visible('#vc-pay'), false);
  offline = false; outage = false; await page.click('#vc-order-refresh');
  await page.waitForFunction(() => !document.getElementById('vc-order-paid').hidden, { timeout: 10000 });
  await page.evaluate(() => localStorage.clear());
  await page.goto(`${base}/avaliacao-imoveis-urbanos/?pedido=${fact.reference}`, { waitUntil: 'load' });
  assert.match(await page.$eval('#vc-order-state', n => n.textContent), /não pague de novo/);
  assert.equal(await visible('#vc-pay'), false); assert.equal(await visible('#vc-order-help'), true); await shot('outro-navegador-390');
  await page.click('#vc-order-new'); assert.equal(await visible('#vc-pay'), true);
  enabled = false; await page.goto(`${base}/avaliacao-imoveis-urbanos/`, { waitUntil: 'load' });
  await page.select('#vc-type', 'casa'); await page.select('#vc-purpose', 'venda'); await page.type('#vc-city', 'Manaus'); await page.select('#vc-state', 'AM');
  await page.type('#vc-name', 'Pessoa Sintética'); await page.type('#vc-phone', '11999999999'); await page.type('#vc-email', 'buyer@example.com'); await page.click('#vc-terms'); await page.click('#vc-pay');
  await page.waitForFunction(() => /indisponível/.test(document.getElementById('vc-message').textContent), { timeout: 10000 });
  assert.equal(creations, 1);
  // Purchases resume without a reload; a refused attempt can be paid again at the first tap.
  enabled = true;
  await Promise.all([page.waitForNavigation({ timeout: 15000 }), page.click('#vc-pay')]); assert.equal(creations, 2);
  await consult(); assert.equal(await visible('#vc-order-pay'), true); assert.equal(await visible('#vc-pay'), false);
  // Coming back from the payment app updates a page that stayed alive.
  fact.state = 'failed'; fact.providerUpdatedAt = clock += 60_000; await page.evaluate(() => document.dispatchEvent(new Event('visibilitychange')));
  await page.waitForFunction(() => /tentar/.test(document.getElementById('vc-order-state').textContent), { timeout: 5000 });
  fact.state = 'failed'; fact.providerUpdatedAt = clock += 60_000; assert.equal(await visible('#vc-pay'), true);
  assert.deepEqual(errors, []);
  console.log('valuation purchase: ok');
} finally { await browser.close(); server.close(); fs.rmSync(storageRoot, { recursive: true, force: true }); }
