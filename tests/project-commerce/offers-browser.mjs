// Hires fixed-price services on a phone viewport against the real HTTP handler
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
const { createServiceAlerts } = require('../../runtime/project-commerce/service-alerts.cjs');
const root = path.resolve(import.meta.dirname, '../..');
const shots = process.env.OFFERS_SHOTS || '';
const catalog = JSON.parse(fs.readFileSync(path.join(root, 'data/commercial/button-offers.v1.json'), 'utf8'));
const storageRoot = fs.mkdtempSync(path.join(os.tmpdir(), 'offers-browser-')); fs.chmodSync(storageRoot, 0o700);
let clock = Date.now(), creations = 0, uploads = true; const facts = new Map(), mail = [];
const config = { mode: 'live', configured: true, purchasesEnabled: true, origin: 'https://confenge.com.br', storageRoot,
  accessToken: 'fixture'.repeat(8), webhookSecret: 'fixture'.repeat(8), sellerId: '123' };
const env = { RESEND_API_KEY: 'x', LEAD_NOTIFY_EMAIL: 'ops@example.com', LEAD_FROM_EMAIL: 'x@example.com' };
const app = createServiceHttp({ config, env, onIncident() {}, clock: () => clock,
  alertsFactory: o => createServiceAlerts({ ...o, fetchImpl: async (u, i) => { mail.push(JSON.parse(i.body)); return { ok: true }; } }),
  providerFactory: () => ({ verifySellerEnvironment: async () => {}, findOrderId: async () => null, getOrder: async id => ({ ...facts.get(id) }),
    async createCheckoutOrder(i) { const providerId = `ORD${String(++creations).padStart(12, '0')}`;
      const fact = { providerId, reference: i.id, amountCents: i.amountCents, currency: 'BRL', state: 'pending', paymentFlow: 'checkout', providerUpdatedAt: clock,
        checkoutUrl: 'https://www.mercadopago.com.br/checkout/v1/redirect?pref_id=x' }; facts.set(providerId, fact); return { ...fact }; } }) });
const types = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.mjs': 'text/javascript', '.png': 'image/png', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.webp': 'image/webp', '.avif': 'image/avif', '.jpg': 'image/jpeg' };
const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://x');
  if (url.pathname === '/api/web/project-orders') {
    let body = ''; for await (const c of req) body += c;
    if (!uploads && url.searchParams.get('op') === 'service-file') { res.writeHead(503, { 'Content-Type': 'application/json' }); return res.end('{"error":"FILES_UNAVAILABLE"}'); }
    const out = await app.api({ httpMethod: req.method, queryStringParameters: Object.fromEntries(url.searchParams), headers: { ...req.headers, origin: config.origin }, body });
    res.writeHead(out.statusCode, out.headers); return res.end(out.isBase64Encoded ? Buffer.from(out.body, 'base64') : out.body);
  }
  let file = path.join(root, url.pathname); if (file.endsWith('/')) file += 'index.html';
  if (!fs.existsSync(file)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': types[path.extname(file)] || 'application/octet-stream' }); res.end(fs.readFileSync(file));
}).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const base = `http://127.0.0.1:${server.address().port}`;
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH || '/usr/bin/google-chrome', headless: true, args: ['--no-sandbox'] });
const plan = path.join(storageRoot, 'planta teste.pdf'); fs.writeFileSync(plan, Buffer.concat([Buffer.from('%PDF-1.4 '), Buffer.alloc(700_000, 65)]));
const wait = ms => new Promise(r => setTimeout(r, ms));
try {
  const page = await browser.newPage(); const errors = []; let external = '';
  page.on('pageerror', e => errors.push(e.message)); page.on('dialog', d => d.accept());
  await page.setRequestInterception(true);
  page.on('request', r => { if (r.url().startsWith(base) || r.url().startsWith('data:')) return r.continue();
    if (r.isNavigationRequest()) { external = r.url(); return r.respond({ status: 200, contentType: 'text/html', body: 'pagamento sintetico' }); } r.abort(); });
  const shot = async (name, fullPage = false) => { if (shots) await page.screenshot({ path: path.join(shots, `${name}.png`), fullPage }); };
  const text = id => page.$eval(id, n => n.textContent);
  const settle = async () => { await wait(150); };
  // Every page fits a small phone, shows price and button on the first screen
  // and names every option with the amount the server charges.
  for (const o of catalog.offers) {
    await page.setViewport({ width: 360, height: 740 });
    await page.goto(`${base}/contratar/${o.id}/`, { waitUntil: 'load' });
    const seen = await page.evaluate(() => ({ fits: document.documentElement.scrollWidth <= innerWidth,
      button: document.querySelector('.ct-hero .button-primary').getBoundingClientRect().bottom, enabled: !document.getElementById('ct-fields').disabled }));
    assert(seen.fits, `overflow in ${o.id}`); assert(seen.enabled); if (seen.button > 740) console.log(`note: button below 740 px in ${o.id}: ${Math.round(seen.button)}`);
    assert(seen.button < 860, `${o.id}: hiring button far from the first screen (${seen.button})`);
  }
  for (const route of ['/contratar/', '/contratar/visita-tecnica-condominio/', '/engenharia-condominios/', '/projetos/estruturas/', '/entregas/', '/medicoes-glosas-obras-publicas/', '/conteudos/laudo-de-reforma/', '/defesa-margem-contratos-publicos/']) for (const width of [360, 1280]) {
    await page.setViewport({ width, height: 844 }); await page.goto(`${base}${route}`, { waitUntil: 'load' });
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `overflow ${route} at ${width}`);
    if (await page.$('.ct-band')) await page.$eval('.ct-band', n => n.scrollIntoView({ block: 'center' }));
    await settle(); await shot(`${route.replaceAll('/', '_')}${width}`, route.startsWith('/contratar/'));
  }
  await page.setViewport({ width: 390, height: 844 });
  const fill = async (name = 'Pessoa Sintética') => {
    await page.type('#ct-name', name); await page.type('#ct-phone', '(48) 9 9999-9999'); await page.type('#ct-email', 'buyer@example.com');
    await page.type('#ct-city', 'Florianópolis'); await page.select('#ct-state', 'SC'); };
  // 1. Pay now, with a file.
  await page.goto(`${base}/contratar/visita-tecnica-condominio/`, { waitUntil: 'load' });
  await page.click('#ct-pay'); assert.match(await text('#ct-message'), /Onde fica o prédio/);
  await page.select('#ct-answer', 'outra'); assert.equal(await text('#ct-pay'), 'Enviar pedido, sem pagar agora'); assert.match(await text('#ct-mode'), /só paga se concordar/);
  await page.select('#ct-answer', 'florianopolis'); assert.equal(await text('#ct-pay'), 'Contratar e pagar R$ 1.190');
  await fill(); await page.type('#ct-details', 'Fissura na garagem'); await (await page.$('#ct-files')).uploadFile(plan);
  await page.click('#ct-pay'); assert.match(await text('#ct-message'), /condições/);
  await page.click('#ct-terms'); await page.$eval('#ct-email', n => n.scrollIntoView()); await shot('form-390');
  await Promise.all([page.waitForNavigation({ timeout: 20000 }), page.click('#ct-pay')]);
  assert.match(external, /^https:\/\/www\.mercadopago\.com\.br\/checkout\//); assert.equal(creations, 1);
  const fact = facts.get('ORD000000000001'); fact.state = 'paid'; fact.providerUpdatedAt = clock += 60_000;
  await page.goto(`${base}/contratar/visita-tecnica-condominio/?pedido=${fact.reference}#pedido`, { waitUntil: 'load' });
  await page.waitForFunction(() => /Contratado/.test(document.getElementById('ct-order-title').textContent), { timeout: 10000 });
  assert.match(await text('#ct-order-list'), /planta teste\.pdf, recebido/); assert.match(await text('#ct-order-steps'), /um dia útil/);
  assert.equal(await page.$eval('#ct-order-pay', n => getComputedStyle(n).display), 'none', 'a paid order offers no second payment');
  await page.$eval('#pedido', n => n.scrollIntoView()); await settle(); await shot('pago-390', true);
  await (await page.$('#ct-more')).uploadFile(plan); await page.waitForFunction(() => /Arquivos recebidos/.test(document.getElementById('ct-files-state').textContent), { timeout: 10000 });
  // 2. Prior check, and files that do not arrive never lose the request.
  uploads = false;
  await page.goto(`${base}/contratar/parecer-sobre-laudo/`, { waitUntil: 'load' });
  assert.equal(await text('#ct-pay'), 'Enviar pedido, sem pagar agora'); await shot('parecer-390', true);
  await fill('TESTE Confenge'); await page.type('#ct-details', 'Autor A, réu B, prazo 20/01'); await (await page.$('#ct-files')).uploadFile(plan); await page.click('#ct-terms');
  await page.click('#ct-pay'); await page.waitForFunction(() => /Pedido recebido/.test(document.getElementById('ct-order-title').textContent), { timeout: 20000 });
  assert.match(await text('#ct-order-state'), /Nada foi cobrado/); assert.match(await text('#ct-files-state'), /nem todos os arquivos chegaram/); assert.equal(creations, 1);
  await settle(); await shot('pedido-390'); uploads = true;
  // 3. The team opens the signed link of the alert and accepts.
  const alert = mail.find(m => m.to[0] === 'ops@example.com' && /^\[TESTE\] Nova solicitação/.test(m.subject));
  const link = /https:\/\/confenge\.com\.br(\/contratar\/decisao\/#\S+)/.exec(alert.text)[1];
  await page.goto(`${base}${link}`, { waitUntil: 'load' }); await page.waitForFunction(() => !document.getElementById('dc-answer').hidden, { timeout: 10000 });
  assert.match(await text('#dc-facts'), /Autor A/); assert.equal(await page.$eval('#dc-extra-row', n => n.hidden), true); await shot('decisao-390', true);
  await page.click('#dc-approve'); await page.waitForFunction(() => /Aceito/.test(document.getElementById('dc-state').textContent), { timeout: 10000 });
  assert.equal(creations, 2); await settle(); assert(mail.some(m => m.to[0] === 'buyer@example.com' && /Pedido aceito/.test(m.subject)));
  // 4. A larger service says how it is split, and the option in the link is chosen.
  await page.goto(`${base}/contratar/estudo-inicial-de-projeto/?opcao=1501a3000`, { waitUntil: 'load' });
  assert.equal(await text('#ct-pay'), 'Contratar e pagar R$ 2.495'); assert.match(await text('#ct-mode'), /R\$ 4\.990: metade agora/); await shot('estudo-390', true);
  assert.deepEqual(errors, []);
  if (shots) fs.writeFileSync(path.join(shots, 'mail.json'), JSON.stringify(mail, null, 1));
  console.log('offers browser: ok');
} finally { await browser.close(); server.close(); fs.rmSync(storageRoot, { recursive: true, force: true }); }
