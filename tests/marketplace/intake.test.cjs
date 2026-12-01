'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { mkdtempSync, readFileSync, rmSync } = require('node:fs');
const { tmpdir } = require('node:os');
const { join, resolve } = require('node:path');
const { randomUUID } = require('node:crypto');

test('the unsigned marketplace form writes one attributed private lead before confirming', async t => {
  const { parse } = await import('parse5');
  const root = resolve(__dirname, '../..');
  const html = parse(readFileSync(join(root, 'profissionais/index.html'), 'utf8'));
  const attrs = element => Object.fromEntries((element.attrs || []).map(({ name, value }) => [name, value]));
  function* elements(node) {
    if (node.tagName) yield node;
    for (const child of node.childNodes || []) yield* elements(child);
  }
  const form = [...elements(html)].find(node => node.tagName === 'form' && Object.hasOwn(attrs(node), 'data-capture-form'));
  assert.equal(attrs(form).action, '/api/web/lead');
  assert.equal(attrs(form)['data-receipt-required'], 'true');
  const attribution = Object.fromEntries([...elements(form)].map(attrs)
    .filter(field => field.type === 'hidden' && field.name && field.value)
    .map(field => [field.name, field.value]));
  const stage = [...elements(form)].map(attrs).find(field => field['data-journey'] === 'obra');
  assert.ok(stage?.value);

  process.env.NODE_ENV = 'test';
  for (const key of ['CONTEXT', 'RUNTIME_PROFILE', 'NTFY_URL', 'NTFY_TOKEN', 'NTFY_TOPIC', 'FORMSUBMIT_URL', 'RESEND_API_KEY', 'OPS_WEBHOOK_URL', 'CONFENGE_INBOUND_WEBHOOK_URL', 'CONFENGE_INBOUND_WEBHOOK_SECRET', 'TURNSTILE_SECRET_KEY', 'LEAD_REQUIRE_TURNSTILE']) {
    delete process.env[key];
  }
  const { handler, setStoreForTests } = require('../../netlify/functions/lead.cjs');
  const { FileStore } = require('../../netlify/functions/lib/lead-store.cjs');
  const directory = mkdtempSync(join(tmpdir(), 'confenge-marketplace-intake-'));
  const store = new FileStore(directory, { releaseRoot: root });
  t.after(() => { setStoreForTests(null); rmSync(directory, { recursive: true, force: true }); });
  setStoreForTests(store);

  const input = {
    ...attribution,
    nome: 'Solicitante de teste', telefone: '48999990000', estagio: stage.value, jornada: stage['data-journey'],
    mensagem: 'Precisamos de vistoria de uma infiltração em Florianópolis, SC.', consentimento: 'true',
    idempotency_key: 'fe-' + randomUUID(),
  };
  const submit = body => handler({ httpMethod: 'POST', headers: { 'content-type': 'application/json',
    origin: 'https://confenge.com.br', 'user-agent': 'marketplace-intake-test', 'x-forwarded-for': '192.0.2.10',
    'idempotency-key': body.idempotency_key }, body: JSON.stringify(body) });

  const refused = await submit({ ...input, consentimento: false });
  assert.equal(refused.statusCode, 400);
  assert.equal((await store.list()).length, 0);
  const first = await submit(input);
  assert.equal(first.statusCode, 201, first.body);
  const receipt = JSON.parse(first.body);
  assert.equal(receipt.ok, true);
  assert.ok(receipt.lead_id);
  assert.doesNotMatch(first.body, /48999990000|Solicitante de teste|infiltração/);
  const persisted = new FileStore(directory, { releaseRoot: root });
  const lead = await persisted.get(receipt.lead_id);
  assert.equal(lead.source, 'CONFENGE_WEB');
  assert.equal(lead.route_family, 'marketplace-engenharia');
  assert.equal(lead.asset_id, 'engineering-marketplace');
  assert.equal(lead.cta_id, 'marketplace-demand-submit');
  assert.equal(lead.jornada, 'obra');
  assert.equal(lead.mensagem, input.mensagem);
  assert.equal(lead.seller_id, undefined);
  assert.equal(lead.customer_id, undefined);
  assert.equal(lead.consentimento, true);

  const replay = await submit(input);
  assert.equal(replay.statusCode, 200, replay.body);
  assert.equal(JSON.parse(replay.body).lead_id, receipt.lead_id);
  assert.equal((await persisted.list()).length, 1);
});
