/**
 * No navegador real: a visita leva só os códigos curtos do link, a equipe se
 * marca pelo endereço e quem fica preso na verificação antirrobô ganha saída.
 */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import puppeteer from 'puppeteer-core';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml' };
const executablePath = [process.env.CHROME_PATH, '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium'].find((p) => p && fs.existsSync(p));
assert.ok(executablePath, 'Chrome não encontrado; defina CHROME_PATH');

const server = http.createServer((req, res) => {
  if (req.method === 'POST') { res.writeHead(202); res.end('{"ok":true}'); return; }
  let file = path.join(ROOT, path.normalize(new URL(req.url, 'http://x').pathname));
  if (file.startsWith(ROOT) && fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
  if (!file.startsWith(ROOT) || !fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'content-type': TYPES[path.extname(file)] || 'application/octet-stream' });
  res.end(fs.readFileSync(file));
});
await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const base = `http://127.0.0.1:${server.address().port}`;
const browser = await puppeteer.launch({ executablePath, headless: true, args: ['--no-sandbox'] });
const open = async (page, target) => {
  await page.goto('about:blank');
  await page.goto(base + target, { waitUntil: 'load' });
  await page.waitForFunction(() => (window.dataLayer || []).some((e) => e.event === 'page_view'));
  return page.evaluate(() => window.dataLayer.find((e) => e.event === 'page_view'));
};
const newPage = async () => {
  const page = await (await browser.createBrowserContext()).newPage();
  await page.setRequestInterception(true);
  page.on('request', (r) => (r.url().startsWith(base) || r.url() === 'about:blank' ? r.continue() : r.abort()));
  return page;
};
try {
  const page = await newPage();
  let view = await open(page, '/?utm_source=YouTube&utm_medium=video&utm_campaign=longos&utm_content=steel-frame-longo&utm_term=joao%40x.com');
  assert.deepEqual([view.entry_source, view.entry_medium, view.entry_campaign, view.entry_content], ['youtube', 'video', 'longos', 'steel-frame-longo']);
  assert.ok(!JSON.stringify(view).includes('joao'));
  assert.equal(view.automation, 'webdriver', 'navegador automatizado se declara');
  assert.equal(view.audience, undefined);
  view = await open(page, '/?utm_source=ana%40x.com&utm_campaign=48988344559&utm_content=' + 'a'.repeat(90));
  for (const key of ['entry_source', 'entry_campaign', 'entry_content']) assert.equal(view[key], undefined, key);
  assert.equal((await open(page, '/#medicao-equipe')).audience, 'team');
  assert.equal((await open(page, '/')).audience, 'team', 'vale nas próximas visitas');
  assert.equal((await open(page, '/#medicao-visitante')).audience, undefined);

  const form = await newPage();
  await form.setViewport({ width: 390, height: 844 });
  await open(form, '/');
  await form.evaluate(() => {
    window.turnstile = { render() {}, reset() {} };
    document.getElementById('turnstile-slot').hidden = false;
    document.getElementById('nome').value = 'Teste';
    document.getElementById('email').value = 'teste@example.com';
    const stage = document.getElementById('estagio');
    stage.value = [...stage.options].find((o) => o.value).value;
    document.getElementById('consentimento').checked = true;
  });
  const attempt = () => form.evaluate(() => {
    document.getElementById('estagio').form.requestSubmit();
    const status = document.getElementById('form-status');
    return { text: status.textContent, links: [...status.querySelectorAll('a')].map((a) => a.getAttribute('href')),
      errors: window.dataLayer.filter((e) => e.event === 'lead_form_error').map((e) => e.validation_category) };
  });
  const first = await attempt();
  assert.match(first.text, /Conclua a verificação/);
  assert.deepEqual(first.links, [], 'a primeira tentativa só aponta a verificação');
  await new Promise((resolve) => setTimeout(resolve, 4500));
  assert.equal(await form.$('#confenge-measurement-notice'), null, 'o aviso não cobre quem usa o formulário');
  const second = await attempt();
  assert.deepEqual(second.errors, ['antibot_pending', 'antibot_pending']);
  assert.equal(second.links.length, 2);
  assert.match(second.links[0], /^https:\/\/wa\.me\/\d+/);
  assert.match(second.links[1], /^mailto:/);
  assert.equal((await attempt()).links.length, 2, 'não acumula links');
  if (process.env.SHOT) await form.screenshot({ path: process.env.SHOT });
  console.log('visit_entry_headless OK');
} finally {
  await browser.close();
  server.close();
}
