/** Clarity boundary with the real tag: consent, masking, exclusions and withdrawal. Uploads are captured and aborted. */
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { extname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { gunzipSync } from 'node:zlib';
import puppeteer from 'puppeteer-core';

const root = resolve(fileURLToPath(new URL('../..', import.meta.url)));
const publicRoot = process.env.SITE_ROOT ? resolve(root, process.env.SITE_ROOT) : root;
const csp = readFileSync(join(root, '_headers'), 'utf8').match(/^\s*Content-Security-Policy:\s*(.+)$/m)?.[1];
const chrome = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
assert(existsSync(chrome), `Chrome not found: ${chrome}`);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.png': 'image/png', '.avif': 'image/avif', '.woff2': 'font/woff2' };
const server = createServer((req, res) => {
  const { pathname } = new URL(req.url, 'http://localhost');
  let file = join(publicRoot, pathname);
  if (file.startsWith(publicRoot) && existsSync(file) && statSync(file).isDirectory()) file = join(file, 'index.html');
  const found = file.startsWith(publicRoot) && existsSync(file);
  if (!found) file = join(publicRoot, '404.html');
  res.writeHead(found ? 200 : 404, { 'content-type': types[extname(file)] || 'application/octet-stream', 'content-security-policy': csp.replace('; upgrade-insecure-requests', '') });
  res.end(readFileSync(file));
});
await new Promise((done) => server.listen(0, '127.0.0.1', done));
const base = `http://127.0.0.1:${server.address().port}`;
const browser = await puppeteer.launch({ executablePath: chrome, headless: true, args: ['--no-sandbox', '--disable-background-networking', '--no-first-run'] });
const sleep = (ms) => new Promise((done) => setTimeout(done, ms));
const NOTICE = '#confenge-measurement-notice';
const isClarity = (url) => /(^|\.)clarity\.ms$/.test(new URL(url).hostname);

async function open(width = 1280, height = 800) {
  const context = await browser.createBrowserContext();
  const page = await context.newPage();
  await page.setViewport({ width, height });
  const seen = { clarity: [], uploads: [], errors: [], bing: 0 };
  page.on('pageerror', (error) => seen.errors.push(error.message));
  await page.setRequestInterception(true);
  page.on('request', (request) => {
    const url = request.url();
    if (/^(data|blob):/.test(url)) return request.continue();
    if (new URL(url).origin === base) return request.method() === 'GET' ? request.continue() : request.abort('blockedbyclient');
    if (/bing\.com$/.test(new URL(url).hostname)) seen.bing += 1;
    if (isClarity(url)) {
      seen.clarity.push(url);
      if (/\/collect/.test(new URL(url).pathname)) seen.uploads.push(request);
      else if (/^https:\/\/(www\.clarity\.ms\/tag\/101htbw88t5|scripts\.clarity\.ms\/)/.test(url)) return request.continue();
    }
    return request.abort('blockedbyclient');
  });
  return { page, seen, context };
}
async function payload(request) {
  const raw = request.postData() ?? await request.fetchPostData() ?? '';
  const bytes = Buffer.from(raw, 'latin1');
  if (bytes[0] === 0x1f && bytes[1] === 0x8b) return gunzipSync(bytes).toString('utf8');
  return raw;
}
const until = async (test, message, ms = 20000) => {
  const end = Date.now() + ms;
  while (Date.now() < end) { if (await test()) return; await sleep(100); }
  assert.fail(message);
};

const results = {};
const cases = {
  async grantMaskWithdraw() {
    const { page, seen, context } = await open();
    // Gzip hides the payload from interception; without it Clarity uploads plain JSON.
    await page.evaluateOnNewDocument(() => { delete window.CompressionStream; });
    await page.goto(`${base}/?utm_source=youtube&utm_medium=social`, { waitUntil: 'load' });
    await page.waitForSelector(NOTICE, { timeout: 8000 });
    assert.equal(seen.clarity.length, 0, 'no Clarity request before consent');
    const buttons = await page.$$eval(`${NOTICE} button`, (all) => all.map((b) => ({ text: b.textContent, h: b.getBoundingClientRect().height, bg: getComputedStyle(b).backgroundColor, weight: getComputedStyle(b).fontWeight })));
    assert.deepEqual(buttons.map((b) => b.text), ['Permitir', 'Não permitir']);
    assert(buttons.every((b) => b.h >= 44) && buttons[0].bg === buttons[1].bg && buttons[0].weight === buttons[1].weight, 'both choices have equal prominence');
    await page.click(`${NOTICE} button`);
    assert.equal(await page.$(NOTICE), null, 'choice closes the notice');
    await until(() => seen.uploads.length > 0, `the real tag must attempt an upload: ${JSON.stringify(seen.clarity)}`);
    const body = (await Promise.all(seen.uploads.map(payload))).join('\n');
    assert(body.length > 500, 'upload payload must be readable');
    assert(body.includes('utm_source=youtube'), 'payload must be decoded, otherwise the masking check proves nothing');
    const words = await page.evaluate(() => [...document.querySelectorAll('h1,h2,main p')].map((n) => n.textContent.trim()).filter((t) => t.length > 24).slice(0, 25));
    assert(words.length > 5);
    const leaked = words.filter((text) => body.includes(text.slice(0, 24)));
    assert.deepEqual(leaked, [], 'page text must reach Clarity masked');
    assert.equal(await page.evaluate(() => localStorage.getItem('confenge_clarity_consent')), 'granted');
    await page.evaluate(() => [...document.querySelectorAll('#confenge-analytics-preference button')].at(-1).click());
    await sleep(2500);
    const before = seen.uploads.length;
    await page.mouse.move(300, 300); await page.mouse.click(600, 300); await page.evaluate(() => window.scrollBy(0, 600));
    await sleep(3000);
    assert.equal(seen.uploads.length, before, 'withdrawal stops recording');
    const cookies = (await context.cookies()).filter((c) => /^_cl(ck|sk)$/.test(c.name) && c.value);
    assert.deepEqual(cookies, [], 'withdrawal clears Clarity cookies');
    assert.equal(seen.bing, 0, 'advertising cookie sync stays blocked');
    assert.deepEqual(seen.errors, []);
    results.uploads = before; results.payload_chars = body.length;
  },
  async refuse() {
    const { page, seen } = await open(390, 844);
    await page.goto(`${base}/`, { waitUntil: 'load' });
    await page.waitForSelector(NOTICE, { timeout: 8000 });
    const overlap = await page.evaluate((selector) => {
      const a = document.querySelector(selector).getBoundingClientRect();
      const b = document.querySelector('.whatsapp-float')?.getBoundingClientRect();
      return { fits: a.left >= 0 && a.right <= innerWidth && a.height < innerHeight * 0.4, hit: Boolean(b && b.width && a.right > b.left && a.left < b.right && a.bottom > b.top && a.top < b.bottom) };
    }, NOTICE);
    assert.deepEqual(overlap, { fits: true, hit: false }, 'mobile notice fits and leaves WhatsApp free');
    await page.$$eval(`${NOTICE} button`, (all) => all[1].click());
    await page.reload({ waitUntil: 'load' });
    await sleep(5000);
    assert.equal(await page.$(NOTICE), null, 'refusal is not asked again');
    assert.equal(seen.clarity.length, 0, 'refusal never loads Clarity');
  },
  async earlierGoogleGrant() {
    const { page, seen } = await open();
    await page.evaluateOnNewDocument(() => localStorage.setItem('confenge_google_analytics_consent', 'granted'));
    await page.goto(`${base}/`, { waitUntil: 'load' });
    await page.waitForSelector(NOTICE, { timeout: 8000 });
    assert.equal(seen.clarity.length, 0, 'a GA4 grant does not cover Clarity');
  },
  ...Object.fromEntries([['tool', '/ferramentas/orcamento-de-obras/'], ['cad', '/cad/'], ['personalData', '/?email=ana@example.test'], ['unknownQuery', '/?token=abc'], ['privateHash', '/#id=123']].map(([name, path]) => [name, async () => {
    const { page, seen } = await open();
    await page.evaluateOnNewDocument(() => localStorage.setItem('confenge_clarity_consent', 'granted'));
    await page.goto(base + path, { waitUntil: 'load' });
    await sleep(4500);
    assert.equal(seen.clarity.length, 0, `${path} must never load Clarity`);
    assert.equal(await page.$(NOTICE), null, `${path} must not show the notice`);
  }])),
};
try {
  const failures = [];
  await Promise.all(Object.entries(cases).map(([name, run]) => run().catch((error) => failures.push(`${name}: ${error.message}`))));
  assert.deepEqual(failures, []);
  console.log('CLARITY_CONSENT_HEADLESS_OK', JSON.stringify({ cases: Object.keys(cases).length, ...results }));
} finally {
  await browser.close();
  await new Promise((done) => server.close(done));
}
