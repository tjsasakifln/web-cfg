const { test, beforeEach, afterEach } = require('node:test');
const assert = require('node:assert/strict');
process.env.NODE_ENV = 'test';
const { MemoryStore } = require('../../netlify/functions/lib/lead-store.cjs');
const endpoint = require('../../netlify/functions/lead.cjs');
const limiter = require('../../netlify/functions/lib/lead-rate-limit.cjs');
const { reconcileEmailDeliveries } = require('../../netlify/functions/lib/lead-delivery.cjs');
const { readOffer, quote } = require('../../runtime/project-commerce/service-policy.cjs');

const ENV = { RESEND_API_KEY: 'fixture-resend-secret', LEAD_NOTIFY_EMAIL: 'tiago.sasaki@confenge.com.br',
  LEAD_FROM_EMAIL: 'CONFENGE Leads <leads@confenge.com.br>', TURNSTILE_SECRET_KEY: 'fixture-turnstile' };
const saved = {}, realFetch = global.fetch;
let store, mails, customerStatus, human, seq = 0;
const money = cents => new RegExp((cents / 100).toLocaleString('pt-BR', { minimumFractionDigits: 2 }).replace('.', '\\.'));

beforeEach(() => {
  for (const [k, v] of Object.entries(ENV)) { saved[k] = process.env[k]; process.env[k] = v; }
  store = new MemoryStore(); endpoint.setStoreForTests(store); limiter._reset();
  mails = []; customerStatus = 200; human = true;
  global.fetch = async (url, options) => {
    if (String(url).includes('siteverify')) return Response.json({ success: human, hostname: 'confenge.com.br' });
    assert.equal(url, 'https://api.resend.com/emails');
    const mail = { key: options.headers['Idempotency-Key'], ...JSON.parse(options.body) };
    assert.equal((await store.list()).length >= 1, true, 'the request is durable before any e-mail');
    mails.push(mail);
    return Response.json({ id: 'mail-1' }, { status: mail.key.startsWith('customer-quote/') ? customerStatus : 200 });
  };
});
afterEach(() => { global.fetch = realFetch; for (const [k, v] of Object.entries(saved)) { if (v === undefined) delete process.env[k]; else process.env[k] = v; } });

const selection = { quote_area_m2: '150', quote_deadline_days: '60', quote_disciplines: 'arquitetura,estrutura', quote_floors: '2',
  quote_building_type: 'new-residential', quote_terrain: 'flat-or-gentle' };
const body = (extra = {}) => ({ nome: 'Maria do Vale', email: 'maria@example.com', telefone: '48988887777', consentimento: true,
  turnstile_token: 'ok', intent: 'ready_project_interest', route_family: 'ready_projects', project_kind: 'custom', city: 'Blumenau', uf: 'SC',
  mensagem: 'Texto livre do visitante www.golpe.example', idempotency_key: `fe-00000000-0000-4000-8000-${String(++seq).padStart(12, '0')}`,
  ...selection, ...extra });
const post = data => endpoint.handler({ httpMethod: 'POST', headers: { origin: 'https://confenge.com.br',
  'content-type': 'application/json', 'x-forwarded-for': `192.0.2.${seq % 250}` }, body: JSON.stringify(data) });
const customer = () => mails.filter(m => m.key.startsWith('customer-quote/'));
const team = () => mails.filter(m => m.key.startsWith('lead-email/'));

test('a request inside the table gives the checkout price to the customer and to the team', async () => {
  const res = await post(body());
  assert.equal(res.statusCode, 201, res.body);
  const expected = quote({ areaM2: 150, deadlineDays: 60, disciplines: ['arquitetura', 'estrutura'], floors: 2,
    buildingType: 'new-residential', terrain: 'flat-or-gentle' }, readOffer()).amountCents;
  const [mail] = customer();
  assert.deepEqual(mail.to, ['maria@example.com']);
  assert.equal(mail.from, 'CONFENGE <leads@confenge.com.br>');
  assert.match(mail.subject, money(expected));
  assert.match(mail.text, /O seu projeto custa/);
  assert.match(mail.text, /projetos-prontos\/\?area=150&prazo=60/);
  assert.match(mail.text, /Premissas do preço/); assert.match(mail.text, /O que está incluído/); assert.match(mail.text, /O que não está incluído/);
  assert.match(mail.text, /wa\.me\/5548988344559/);
  assert.doesNotMatch(mail.text, /golpe|Texto livre|Maria|Blumenau/, 'nothing typed by the visitor is repeated');
  const [alert] = team();
  assert.match(alert.text, money(expected));
  for (const part of [/150 m²/, /Projeto arquitetônico/, /Projeto estrutural/, /60 dias/, /compra online: dentro da tabela/, /wa\.me\/5548988887777/]) assert.match(alert.text, part);
  const [lead] = await store.list();
  assert.equal(lead.delivery.customer_quote.status, 'ok');
  assert.doesNotMatch(res.body, /maria@|amount/);
});

test('outside the table the value is a reference that states what is missing', async () => {
  await post(body({ quote_area_m2: '1.200', quote_floors: 'other', quote_terrain: 'other', quote_building_type: 'other' }));
  const [mail] = customer();
  assert.match(mail.subject, /^Referência de preço/);
  assert.match(mail.text, /ainda não é o preço fechado/);
  assert.match(mail.text, /Falta confirmar para fechar o preço/);
  assert.doesNotMatch(mail.text, /O seu projeto custa|Para contratar com esses dados/);
  assert.match(team()[0].text, /não é preço fechado[\s\S]*área maior[\s\S]*mais de dois pavimentos[\s\S]*reforma[\s\S]*terreno inclinado/);
});

test('without an area the customer gets the table and what to inform', async () => {
  await post(body(Object.fromEntries(Object.keys(selection).map(k => [k, '']))));
  assert.match(customer()[0].text, /R\$ 14,90 por m²/);
  assert.match(customer()[0].text, /a área construída total/);
  await post(body({ email: 'outra@example.com', ...Object.fromEntries(Object.keys(selection).map(k => [k, ''])), quote_area_m2: '120' }));
  assert.match(customer()[1].text, /Referência da tabela para 120 m²/);
});

test('a repeated request sends one e-mail and an address gets at most three a day', async () => {
  const data = body();
  assert.equal((await post(data)).statusCode, 201);
  assert.equal((await post(data)).statusCode, 200);
  assert.equal(customer().length, 1);
  for (let i = 0; i < 4; i++) assert.equal((await post(body({ email: `maria+${i}@example.com`, mensagem: `outro ${i}` }))).statusCode, 201);
  assert.equal(customer().length, 3);
  assert.equal(team().length, 5, 'the team hears about every request');
  assert.match(team()[4].text, /O cliente não recebe o preço por e-mail/);
});

test('tampered amounts and fields never reach the price', async () => {
  const res = await post(body({ project_quote: { amount_cents: 1 }, total: '1', customer_quote_email: true,
    quote_disciplines: 'arquitetura,<b>x</b>', quote_deadline_days: '-3', quote_model_id: '10x20-popular-terrea-50' }));
  assert.equal(res.statusCode, 201, res.body);
  assert.equal((await post(body({ amount_cents: 1 }))).statusCode, 422);
  const expected = quote({ areaM2: 150, deadlineDays: 28, disciplines: ['arquitetura'], floors: 2,
    buildingType: 'new-residential', terrain: 'flat-or-gentle' }, readOffer()).amountCents;
  assert.match(customer()[0].subject, money(expected));
  assert.doesNotMatch(JSON.stringify(customer()[0]), /<b>/);
});

test('a failed e-mail keeps the request and is tried again with the same key', async () => {
  customerStatus = 500;
  const res = await post(body());
  assert.equal(res.statusCode, 201);
  let [lead] = await store.list();
  assert.equal(lead.delivery.customer_quote.status, 'error');
  assert.equal(lead.delivery.email.status, 'ok');
  customerStatus = 200;
  const later = new Date(Date.now() + 10 * 60_000);
  assert.equal((await reconcileEmailDeliveries(store, { now: later })).customer_quotes.delivered, 1);
  assert.equal((await reconcileEmailDeliveries(store, { now: later })).customer_quotes.attempted, 0);
  [lead] = await store.list();
  assert.equal(lead.delivery.customer_quote.status, 'ok');
  assert.equal(new Set(customer().map(m => JSON.stringify(m))).size, 1);
});

test('no e-mail without the anti-robot check, consent or a saved request', async () => {
  human = false;
  assert.equal((await post(body())).statusCode, 403);
  human = true;
  assert.equal((await post(body({ consentimento: false }))).statusCode, 400);
  delete process.env.TURNSTILE_SECRET_KEY;
  assert.equal((await post(body())).statusCode, 201);
  assert.equal(customer().length, 0, 'an unverified request is registered but sends nothing to third parties');
  process.env.TURNSTILE_SECRET_KEY = ENV.TURNSTILE_SECRET_KEY;
  store.put = async () => { throw new Error('controlled disk failure'); };
  assert.ok((await post(body())).statusCode >= 500);
  assert.equal(customer().length, 0);
});

test('the structural page prices only a house project', async () => {
  const base = { intent: '', route_family: 'structural-residential', asset_id: 'structural-residential', estagio: 'projeto, revisão ou compatibilização',
    jornada: 'projeto', project_kind: undefined, city: undefined, uf: undefined, ...Object.fromEntries(Object.keys(selection).map(k => [k, undefined])) };
  await post(body({ ...base, quote_area_m2: '150', quote_disciplines: 'estrutura', quote_building_type: 'new-residential', quote_system: 'conventional' }));
  assert.match(customer()[0].subject, /^Referência de preço do seu projeto ·/);
  assert.match(customer()[0].text, /R\$ 1\.254,00/);
  assert.match(customer()[0].text, /quantos pavimentos/);
  assert.match(customer()[0].text, /Este valor não inclui: Projeto arquitetônico/);
  assert.match(customer()[0].text, /projetos-prontos\/\?area=150/);
  await post(body({ ...base, email: 'outra@example.com', quote_other_service: '1' }));
  await post(body({ ...base, email: 'terceira@example.com' }));
  assert.equal(customer().length, 1);
  assert.equal(team().length, 3);
});
