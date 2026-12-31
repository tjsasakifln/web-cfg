// Browser contract of /projeto-estrutural-residencial/: video match, the three
// steps and the payload. The lead endpoint is answered locally; nothing is sent.
import assert from 'node:assert/strict';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import puppeteer from 'puppeteer-core';
import { resolveChromePath } from '../../scripts/site/resolve_chrome.mjs';
import { steadyClicks } from '../steady-click.mjs';

const root = path.resolve(import.meta.dirname, '../..');
const route = '/projeto-estrutural-residencial/';
const publicRoot = fs.existsSync(path.join(root, '_site', route, 'index.html')) ? path.join(root, '_site') : root;
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.avif': 'image/avif', '.woff2': 'font/woff2' };
const leads = [];
const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://local');
  let body = '';
  for await (const chunk of req) body += chunk;
  if (req.method === 'POST' || url.pathname.startsWith('/api/') || url.pathname.startsWith('/.netlify/')) {
    const isLead = req.method === 'POST' && /\/lead$/.test(url.pathname);
    if (isLead) leads.push(JSON.parse(body));
    res.writeHead(isLead ? 201 : 200, { 'Content-Type': 'application/json' });
    res.end(isLead ? '{"ok":true,"lead_id":"CFG-TESTE"}' : '{"enabled":false}');
    return;
  }
  let file = path.resolve(publicRoot, '.' + decodeURIComponent(url.pathname));
  if (file.startsWith(publicRoot + path.sep) && fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
  if (!file.startsWith(publicRoot + path.sep) || !fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'Content-Type': types[path.extname(file)] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(res);
});
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
const origin = `http://127.0.0.1:${server.address().port}/`;
const base = origin + route.slice(1);
const browser = await puppeteer.launch({ executablePath: resolveChromePath(), headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage'] });

const open = async (query, width = 375, height = 812) => {
  const page = steadyClicks(await browser.newPage());
  page.errors = [];
  page.on('pageerror', error => page.errors.push(String(error)));
  // Same boundary as the other browser suites: no third party. The release
  // build carries the real anti-abuse key, and that widget rightly holds robots.
  await page.setRequestInterception(true);
  page.on('request', request => (/^(data|blob):/.test(request.url()) || request.url().startsWith(origin) ? request.continue() : request.abort()));
  await page.setViewport({ width, height });
  await page.goto(base + query, { waitUntil: 'load' });
  await page.waitForSelector('#formulario-contato[data-brief-ready]');
  return page;
};
const wa = (page, selector) => page.$eval(selector, link => new URL(link.href).searchParams.get('text'));
const label = page => page.$eval('[data-topic-match-label]', node => node.textContent);

try {
  // Steel frame video on a phone: the rate per m² does not apply, so the first
  // card shows the proposal route instead of the amount.
  let page = await open('?utm_source=youtube&utm_medium=video&utm_content=steel-frame-longo');
  assert.equal(await label(page), 'Você veio do vídeo sobre steel frame.');
  assert.match(await wa(page, '.sl-hero__actions .sl-wa'), /Vi o vídeo de vocês sobre steel frame\./);
  assert.match(await wa(page, 'a[data-cta-id$="offer-review-whatsapp"]'), /steel frame\. Quero uma segunda opinião/);
  const prices = await page.$$eval('.sl-offer .sl-price strong', nodes => nodes.map(n => n.getBoundingClientRect().bottom));
  assert.equal(prices.length, 2);
  const rateCard = () => page.$eval('.sl-offer', card => card.textContent);
  assert.match(await rateCard(), /Preço por proposta/);
  assert.doesNotMatch(await rateCard(), /R\$/);
  assert.equal(await page.$eval('[data-rate-cta]', a => a.getAttribute('href')), '#formulario-contato');
  const shown = sel => page.$eval(sel, n => getComputedStyle(n).display !== 'none');
  assert.equal(await shown('[data-hero-simulator]'), false);
  assert.equal(await shown('[data-hero-form]'), true);
  assert.ok(prices.every(bottom => bottom <= 812), `both offers in the phone fold: ${prices}`);

  // A topic opened by its anchor replaces the context without claiming a video.
  await page.evaluate(() => { location.hash = '#muro-de-arrimo'; });
  await page.waitForFunction(() => document.querySelector('[data-topic-link="muro-de-arrimo"]').hasAttribute('aria-current'));
  assert.equal(await label(page), 'Seu tema: muro de arrimo.');
  assert.doesNotMatch(await wa(page, '.sl-hero__actions .sl-wa'), /vídeo/);
  assert.equal(await page.$eval('[name="tema"]', n => n.value), 'muro de arrimo');

  // A conventional topic brings the published rate and its simulator back.
  await page.evaluate(() => { location.hash = '#casa-terrea'; });
  await page.waitForFunction(() => /A partir de R\$/.test(document.querySelector('.sl-offer').textContent));
  assert.match(await page.$eval('[data-rate-cta]', a => a.getAttribute('href')), /^\/projetos-prontos\//);
  assert.equal(await shown('[data-hero-simulator]'), true);
  assert.equal(await shown('[data-hero-form]'), false);

  // A general button keeps the service of the topic that brought the visitor.
  page = await open('?utm_source=youtube&utm_content=tirar-parede-longo');
  await page.click('a[data-cta-id$="hero-form"]');
  assert.equal(await page.$eval('#brief-need', n => n.value), 'existente');

  // So does the proposal button of the first card, even after another choice.
  await page.click('a[data-cta-id$="offer-review-form"]');
  assert.equal(await page.$eval('#brief-need', n => n.value), 'revisao');
  await page.click('[data-rate-cta]');
  assert.equal(await page.$eval('#brief-need', n => n.value), 'existente');

  // Three steps: click, Enter, back, validation, then one request.
  page = await open('?utm_source=youtube&utm_content=laje-de-isopor-longo');
  // The longer card, with the published rate, must also leave room for both.
  assert.ok(await page.$$eval('.sl-offer .sl-price strong', nodes => nodes.every(n => n.getBoundingClientRect().bottom <= 812)));
  const active = () => page.$eval('.sl-step.is-active', n => n.dataset.briefStep);
  await page.click('[data-brief-step="1"] [data-brief-next]');
  assert.equal(await active(), '2');
  await page.type('#brief-city', 'Joinville');
  await page.keyboard.press('Enter');
  assert.equal(await active(), '3');
  await page.click('[data-brief-step="3"] [data-brief-back]');
  assert.equal(await active(), '2');
  await page.click('[data-brief-step="2"] [data-brief-next]');
  await page.click('[data-brief-step="3"] [type=submit]');
  await page.waitForFunction(() => document.querySelector('#form-status').textContent.trim());
  assert.equal(leads.length, 0);
  await page.type('#nome', 'Pessoa de Teste');
  await page.type('#telefone', '(48) 99999-0000');
  await page.click('#consentimento');
  await page.click('[data-brief-step="3"] [type=submit]');
  await page.waitForFunction(() => /CFG-TESTE/.test(document.querySelector('#form-status').textContent));
  assert.equal(leads.length, 1);
  assert.equal(leads[0].mensagem, 'Necessidade: Projeto estrutural novo\nTema: Laje treliçada\nLocal da obra: Joinville\nOrigem: YouTube (laje-de-isopor-longo)');
  assert.equal(leads[0].tema, 'laje treliçada com isopor');
  assert.deepEqual(page.errors, []);

  // The calculator answers as the visitor types, and says what is out of range.
  page = await open('');
  const total = () => page.$eval('[data-calc-total]', node => node.textContent.replace(/\s/g, ' '));
  assert.equal(await total(), 'R$ 2.080,13');
  await page.$eval('#calc-area', node => { node.value = ''; });
  await page.type('#calc-area', '200');
  await page.select('#calc-days', '15');
  assert.equal(await total(), 'R$ 4.515,00');
  await page.type('#calc-area', '0');
  assert.equal(await total(), 'Informe uma área de 50 a 1.000 m².');
  assert.equal(await page.$eval('#calc-area', node => node.getAttribute('aria-invalid')), 'true');
  assert.deepEqual(page.errors, []);

  // No sideways scroll on the narrowest phones.
  page = await open('', 320, 640);
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  console.log('STRUCTURAL_RESIDENTIAL_BROWSER_OK');
} finally {
  await browser.close();
  server.close();
}
