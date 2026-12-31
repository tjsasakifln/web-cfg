'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { randomUUID, randomBytes, createHmac } = require('node:crypto');
const { createServiceHttp } = require('../../runtime/project-commerce/service-http.cjs');
const { readOffer, termsFor, quote } = require('../../runtime/project-commerce/service-policy.cjs');
const { createServiceAlerts, alertChannels } = require('../../runtime/project-commerce/service-alerts.cjs');
const { createMercadoPago } = require('../../runtime/tools-commerce/mercado-pago.cjs');

const ENV = { RESEND_API_KEY: 'fixture-key', LEAD_NOTIFY_EMAIL: 'ops@example.com', LEAD_NOTIFY_CC: 'owner@example.com',
  LEAD_FROM_EMAIL: 'CONFENGE <x@example.com>', SALE_ALERT_NTFY_TOPIC: 'fixture_topic_with_enough_entropy' };
const selection = { areaM2: 100, deadlineDays: 60, disciplines: ['eletrica'], floors: 1,
  buildingType: 'new-residential', terrain: 'flat-or-gentle' };

function setup(t, env = ENV) {
  const storageRoot = fs.mkdtempSync(path.join(os.tmpdir(), 'confenge-service-alerts-'));
  fs.chmodSync(storageRoot, 0o700);
  t.after(() => fs.rmSync(storageRoot, { recursive: true, force: true }));
  let time = Date.parse('2026-12-29T17:00:00Z');
  const offer = readOffer();
  const config = { mode: 'live', configured: true, purchasesEnabled: true, origin: 'https://confenge.com.br', storageRoot,
    accessToken: 'fixture'.repeat(8), webhookSecret: 'fixture-webhook-secret'.repeat(2), sellerId: '123' };
  const facts = new Map(); const calls = []; const incidents = [];
  let refuse = () => false;
  const parser = createMercadoPago({ ...config, mode: 'sandbox', sandboxPayerEmail: 'test_payer@example.com',
    fetchImpl: () => { throw Error('NETWORK_FORBIDDEN'); } });
  const provider = { verifySellerEnvironment: async () => {}, parseWebhook: parser.parseWebhook,
    async createCheckoutOrder(input) {
      const fact = { providerId: 'ORD000000000001', reference: input.id, amountCents: input.amountCents, currency: 'BRL',
        state: 'pending', paymentFlow: 'checkout', providerUpdatedAt: time,
        checkoutUrl: 'https://www.mercadopago.com.br/checkout/v1/redirect?pref_id=test' };
      facts.set(fact.providerId, fact); return { ...fact };
    },
    getOrder: async id => ({ ...facts.get(id) }), findOrderId: async () => 'ORD000000000001' };
  const fetchImpl = async (url, init) => { calls.push({ url, init, body: JSON.parse(init.body) });
    return { ok: !refuse(url), body: null }; };
  const app = createServiceHttp({ config, env, offerLoader: () => offer, providerFactory: () => provider, clock: () => time,
    alertsFactory: o => createServiceAlerts({ ...o, fetchImpl }), onIncident: code => incidents.push(code) });
  const id = randomUUID(), receiptToken = randomBytes(32).toString('base64url');
  const post = (op, payload, token) => app.api({ httpMethod: 'POST', queryStringParameters: { op },
    headers: { origin: config.origin, 'content-type': 'application/json', ...(token ? { authorization: `Bearer ${token}` } : {}) },
    body: JSON.stringify(payload) });
  const buy = (extra = {}) => { const s = { ...selection, ...extra }; return post('service-checkout', { ...s, requestId: id, receiptToken,
    name: 'Comprador sintético', email: 'buyer@example.com', phone: '(48) 99999-9999', city: 'Florianópolis', state: 'SC',
    reference: 'Terreno de esquina', acceptedTerms: true, consent: true, pricingVersion: offer.version,
    termsVersion: offer.terms.version, termsHash: termsFor(offer).sha256, quoteHash: quote(s, offer).quoteHash }); };
  const pay = (state = 'paid') => Object.assign(facts.get('ORD000000000001'), { state, providerUpdatedAt: time });
  const webhook = () => { const requestId = randomUUID(), ts = String(Math.floor(time / 1000));
    const v1 = createHmac('sha256', config.webhookSecret).update(`id:ord000000000001;request-id:${requestId};ts:${ts};`).digest('hex');
    return app.webhook({ httpMethod: 'POST', body: '{}', queryStringParameters: { 'data.id': 'ORD000000000001' },
      headers: { 'x-request-id': requestId, 'x-signature': `ts=${ts},v1=${v1}` } }); };
  return { app, buy, pay, webhook, post, id, receiptToken, calls, incidents, config,
    refuse: fn => { refuse = fn; }, advance: ms => { time += ms; }, settle: () => new Promise(r => setTimeout(r, 30)),
    order: () => app.dependencies(config).ledger.orders.get(id) };
}
// Founder request of 30/12/2026: every new order is announced at once, before
// payment, and the buyer of a project also gets a confirmation e-mail.
const about = (s, word) => s.calls.filter(c => (c.body.title || c.body.subject).includes(word));
const isPush = c => new URL(c.url).origin === 'https://ntfy.sh';

test('a paid order is announced once by e-mail to both inboxes and once by push, without buyer data in the push', async t => {
  const s = setup(t);
  assert.equal((await s.buy()).statusCode, 201);
  await s.settle(); assert.equal(about(s, 'Novo pedido no site').length, 2, 'a new order is announced before payment'); s.calls.length = 0;
  s.advance(60_000); s.pay();
  assert.equal((await s.webhook()).statusCode, 200); await s.settle();
  await s.webhook(); await s.app.sweep(); await s.settle();
  assert.equal(s.calls.length, 3);
  const push = s.calls.find(isPush).body, email = s.calls.find(c => !isPush(c) && c.body.subject.startsWith('Compra')).body;
  const buyer = s.calls.find(c => c.body.to?.[0] === 'buyer@example.com').body;
  assert.match(buyer.subject, /^Pagamento confirmado/); assert(buyer.text.includes(termsFor(readOffer()).text));
  assert.equal(push.priority, 5); assert.match(push.title, /^Compra paga de R\$ /);
  assert.doesNotMatch(JSON.stringify(push), /sintético|buyer@|99999|Florianópolis|esquina/);
  assert.deepEqual(email.to, ['ops@example.com', 'owner@example.com']);
  assert.equal(email.reply_to, 'buyer@example.com');
  for (const text of ['Comprador sintético', '(48) 99999-9999', 'Terreno de esquina', s.id]) assert(email.text.includes(text));
});

test('a refused channel is retried until accepted and the other channel is not repeated', async t => {
  const s = setup(t); await s.buy(); await s.settle(); s.calls.length = 0; s.advance(60_000); s.pay();
  s.refuse(url => url.includes('resend'));
  assert.equal((await s.webhook()).statusCode, 200, 'alert failure never fails the payment confirmation');
  await s.settle(); assert.equal(s.order().status, 'paid');
  assert(s.incidents.includes('SALE_ALERT_DELIVERY_FAILED'));
  s.refuse(() => false); s.advance(61_000); await s.app.sweep(); s.advance(600_000); await s.app.sweep();
  assert.equal(s.calls.filter(isPush).length, 1);
  assert.equal(about(s, 'Compra paga').filter(c => !isPush(c)).length, 2);
  assert(s.order().alerts['paid/email'].sentAt);
});

test('a purchase whose webhook was lost and whose browser closed is still found and announced', async t => {
  const s = setup(t); await s.buy(); await s.settle(); s.calls.length = 0; s.pay(); s.advance(61_000);
  await s.app.sweep(); await s.settle();
  assert.equal(s.order().status, 'paid'); assert.equal(s.calls.length, 3);
});

test('customer requests are announced and a missing configuration is reported, never hidden', async t => {
  const s = setup(t); await s.buy(); s.advance(60_000); s.pay(); await s.webhook(); await s.settle();
  const requestId = randomUUID();
  assert.equal((await s.post('service-support', { orderId: s.id, requestId, kind: 'cancellation', message: '' }, s.receiptToken)).statusCode, 201);
  await s.settle();
  assert.equal(s.calls.filter(c => c.body.title === 'Cliente pediu cancelamento').length, 1);
  const bare = setup(t, {}); await bare.buy(); bare.advance(60_000); bare.pay(); await bare.webhook(); await bare.settle();
  assert.equal(bare.order().status, 'paid'); assert(bare.incidents.includes('SALE_ALERT_NOT_CONFIGURED'));
  assert.deepEqual(alertChannels({ SALE_ALERT_NTFY_TOPIC: 'confenge' }), [], 'a guessable topic is refused');
});

test('the server sweeps orders on its own only in production, one run at a time', async () => {
  const { watchServiceOrders } = await import('../../runtime/server.mjs');
  const { NETCUP_RUNTIME_PROFILE } = await import('../../runtime/lib/identity.mjs');
  let runs = 0, active = 0, overlap = false;
  const service = { async sweep() { runs++; overlap ||= ++active > 1; await new Promise(r => setTimeout(r, 25)); active--; } };
  await watchServiceOrders({ production: false, identity: { profile: 'local' } }, service, { everyMs: 5 })();
  assert.equal(runs, 0);
  const stop = watchServiceOrders({ production: true, identity: { profile: NETCUP_RUNTIME_PROFILE } }, service, { everyMs: 5 });
  await new Promise(r => setTimeout(r, 90)); await stop();
  const total = runs; assert(total >= 2); assert.equal(overlap, false);
  await new Promise(r => setTimeout(r, 30)); assert.equal(runs, total, 'no run starts after shutdown');
});

test('a paid order within five days is urgent and reminds the team after fifteen minutes', async t => {
  const s = setup(t); await s.buy({ deadlineDays: 5 }); s.advance(60_000); s.pay(); await s.webhook(); await s.settle();
  assert(s.calls.some(c => isPush(c) && c.body.title.startsWith('URGENTE: compra paga')));
  s.advance(16 * 60_000); await s.app.sweep(); await s.app.sweep();
  assert.equal(s.calls.filter(c => isPush(c) && c.body.title.startsWith('Lembrete')).length, 1);
});
