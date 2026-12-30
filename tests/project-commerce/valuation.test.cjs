'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { randomUUID, randomBytes } = require('node:crypto');
const { createServiceHttp } = require('../../runtime/project-commerce/service-http.cjs');
const { createServiceAlerts } = require('../../runtime/project-commerce/service-alerts.cjs');
const { PRODUCTS } = require('../../runtime/project-commerce/service-products.cjs');
const { termsFor } = require('../../runtime/project-commerce/service-policy.cjs');
const { policy } = PRODUCTS.valuation;
const root = path.resolve(__dirname, '../..');
const selection = { product: 'valuation', delivery: 'express', propertyType: 'casa', purpose: 'inventario' };

function setup(t) {
  const storageRoot = fs.mkdtempSync(path.join(os.tmpdir(), 'confenge-valuation-'));
  fs.chmodSync(storageRoot, 0o700); t.after(() => fs.rmSync(storageRoot, { recursive: true, force: true }));
  let time = Date.parse('2026-12-29T17:00:00Z'), fact = null; const created = [], mail = [];
  const config = { mode: 'live', configured: true, purchasesEnabled: true, origin: 'https://confenge.com.br', storageRoot,
    accessToken: 'fixture'.repeat(8), webhookSecret: 'fixture'.repeat(8), sellerId: '123' };
  const provider = { verifySellerEnvironment: async () => {}, findOrderId: async () => 'ORD000000000009', getOrder: async () => ({ ...fact }),
    async createCheckoutOrder(input) { created.push(input);
      return fact = { providerId: 'ORD000000000009', reference: input.id, amountCents: input.amountCents, currency: 'BRL', state: 'pending',
        paymentFlow: 'checkout', providerUpdatedAt: time, checkoutUrl: 'https://www.mercadopago.com.br/checkout/v1/redirect?pref_id=x' }; } };
  const env = { RESEND_API_KEY: 'x', LEAD_NOTIFY_EMAIL: 'ops@example.com', LEAD_FROM_EMAIL: 'x@example.com' };
  const app = createServiceHttp({ config, env, providerFactory: () => provider, clock: () => time, onIncident() {},
    alertsFactory: o => createServiceAlerts({ ...o, fetchImpl: async (url, init) => { mail.push(JSON.parse(init.body)); return { ok: true }; } }) });
  const call = (method, op, { body, id, token, product } = {}) => app.api({ httpMethod: method, queryStringParameters: { op, id, product },
    headers: { origin: config.origin, 'content-type': 'application/json', ...(token ? { authorization: `Bearer ${token}` } : {}) },
    body: body && JSON.stringify(body) });
  return { app, call, created, mail, pay: () => { time += 60_000; fact.state = 'paid'; fact.providerUpdatedAt = time; } };
}
async function purchase(s, extra = {}) {
  const q = JSON.parse((await s.call('POST', 'service-quote', { body: selection })).body);
  const id = randomUUID(), token = randomBytes(32).toString('base64url');
  const response = await s.call('POST', 'service-checkout', { body: { ...selection, requestId: id, receiptToken: token, name: 'Pessoa Sintética',
    email: 'buyer@example.com', phone: '(11) 99999-9999', city: 'Manaus', state: 'AM', acceptedTerms: true, consent: true,
    pricingVersion: q.pricingVersion, termsVersion: q.termsVersion, termsHash: q.termsHash, quoteHash: q.quoteHash, ...extra } });
  return { id, token, response, body: JSON.parse(response.body) };
}

test('both deliveries charge exactly the published price and 24 hours costs twice', () => {
  const offer = policy.readOffer();
  assert.equal(policy.quote({ ...selection, delivery: 'standard' }, offer).amountCents, 89900);
  assert.equal(policy.quote(selection, offer).amountCents, 179800);
  for (const patch of [{ delivery: '48h' }, { propertyType: 'rural' }, { purpose: 'constructor' }, { product: 'projects' }])
    assert.throws(() => policy.quote({ ...selection, ...patch }, offer), /INVALID_REQUEST/);
});

test('a published price that differs from the charged price stops the sale', t => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'valuation-price-')); t.after(() => fs.rmSync(dir, { recursive: true }));
  const price = JSON.parse(fs.readFileSync(path.join(root, 'data/commercial/urban-property-valuation-public-price.v1.json')));
  for (const change of [p => { p.published_price.amount_cents++; }, p => { p.checkout_authorized = false; }]) {
    const next = structuredClone(price); change(next); const file = path.join(dir, 'p.json'); fs.writeFileSync(file, JSON.stringify(next));
    assert.throws(() => policy.readOffer(undefined, file), /INVALID_SERVICE_OFFER/);
  }
});

test('the report is bought online, paid, announced as urgent and the buyer receives the document list', async t => {
  const s = setup(t);
  const config = JSON.parse((await s.call('GET', 'service-config', { product: 'valuation' })).body);
  assert.equal(config.purchasesEnabled, true); assert.equal(config.documents.length, 5);
  const order = await purchase(s);
  assert.equal(order.response.statusCode, 201);
  assert.match(order.body.checkoutUrl, /^https:\/\/www\.mercadopago\.com\.br\/checkout\//);
  assert.equal(s.created[0].amountCents, 179800);
  assert.equal(s.created[0].returnUrl, `https://confenge.com.br/avaliacao-imoveis-urbanos/?pedido=${order.id}#pedido`);
  s.pay(); await s.app.sweep();
  const status = JSON.parse((await s.call('GET', 'service-status', { id: order.id, token: order.token })).body);
  assert.equal(status.status, 'paid'); assert.match(status.message, /Envie agora os documentos/);
  await s.app.sweep();
  assert.equal(s.mail.length, 3);
  assert.match(s.mail[0].subject, /^Novo pedido no site, aguardando pagamento/);
  const team = s.mail.find(m => m.to[0] === 'ops@example.com' && /paga de/.test(m.subject)), buyer = s.mail.find(m => m.to[0] === 'buyer@example.com');
  assert.match(team.subject, /^URGENTE: compra paga de R\$ 1\.798,00/); assert.match(team.text, /Finalidade: Inventário/);
  assert.match(buyer.text, /Carnê do IPTU/); assert(buyer.text.includes(termsFor(policy.readOffer()).text));
  const saved = s.app.dependencies(s.app.config()).ledger.orders.get(order.id);
  assert.equal(saved.kind, 'urban_property_valuation'); assert.equal(saved.attribution.nucleus_id, 'property_valuation');
});

test('unknown products, foreign fields and missing consent are refused before payment', async t => {
  const s = setup(t);
  assert.equal((await s.call('GET', 'service-config', { product: '__proto__' })).statusCode, 422);
  assert.equal((await purchase(s, { areaM2: 100 })).response.statusCode, 400);
  assert.equal((await purchase(s, { acceptedTerms: false })).body.error, 'TERMS_REQUIRED');
  assert.equal((await purchase(s, { quoteHash: 'a'.repeat(64) })).body.error, 'QUOTE_CHANGED');
  assert.equal(s.created.length, 0);
});

test('the page shows the same prices, terms and documents that the server uses', () => {
  const page = fs.readFileSync(path.join(root, 'avaliacao-imoveis-urbanos/index.html'), 'utf8');
  const offer = policy.readOffer();
  const text = page.slice(page.indexOf('id="condicoes-da-compra"')).split('</details>')[0].replace(/<[^>]+>/g, '\n').replace(/\s+/g, ' ');
  for (const paragraph of termsFor(offer).text.split('\n\n')) assert(text.includes(paragraph.replace(/\s+/g, ' ')), paragraph.slice(0, 60));
  for (const d of offer.documents) assert(page.includes(d));
  assert(page.includes('data-amount="R$ 899"') && page.includes('data-amount="R$ 1.798"'));
});
