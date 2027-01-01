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
const { MAX_FILE } = require('../../runtime/project-commerce/service-files.cjs');
const { policy } = PRODUCTS.offers;
const catalog = policy.readOffer();
const MINUTE = 60_000;

function setup(t) {
  const storageRoot = fs.mkdtempSync(path.join(os.tmpdir(), 'confenge-offers-'));
  fs.chmodSync(storageRoot, 0o700); t.after(() => fs.rmSync(storageRoot, { recursive: true, force: true }));
  let time = Date.parse('2026-12-30T17:00:00Z'), reject = false;
  const facts = new Map(), created = [], mail = [];
  const config = { mode: 'live', configured: true, purchasesEnabled: true, origin: 'https://confenge.com.br', storageRoot,
    accessToken: 'fixture'.repeat(8), webhookSecret: 'fixture'.repeat(8), sellerId: '123' };
  const provider = { verifySellerEnvironment: async () => {}, findOrderId: async () => null, getOrder: async id => ({ ...facts.get(id) }),
    async createCheckoutOrder(input) {
      if (reject) throw Error('PROVIDER_UNAVAILABLE');
      created.push(input);
      const fact = { providerId: `ORD${String(created.length).padStart(12, '0')}`, reference: input.id, amountCents: input.amountCents, currency: 'BRL',
        state: 'pending', paymentFlow: 'checkout', providerUpdatedAt: time, checkoutUrl: `https://www.mercadopago.com.br/checkout/v1/redirect?pref_id=${created.length}` };
      facts.set(fact.providerId, fact); return { ...fact };
    } };
  const env = { RESEND_API_KEY: 'x', LEAD_NOTIFY_EMAIL: 'ops@example.com', LEAD_FROM_EMAIL: 'x@example.com' };
  const app = createServiceHttp({ config, env, providerFactory: () => provider, clock: () => time, onIncident() {},
    alertsFactory: o => createServiceAlerts({ ...o, fetchImpl: async (url, init) => { mail.push(JSON.parse(init.body)); return { ok: true }; } }) });
  const call = (method, op, { body, id, token, origin = config.origin, ...query } = {}) => app.api({ httpMethod: method,
    queryStringParameters: { op, id, ...query }, headers: { ...(origin ? { origin } : {}), 'content-type': 'application/json', ...(token ? { authorization: `Bearer ${token}` } : {}) },
    body: body && JSON.stringify(body) }).then(r => ({ code: r.statusCode, raw: r, json: r.isBase64Encoded ? null : JSON.parse(r.body) }));
  const settle = () => new Promise(r => setTimeout(r, 20));
  async function order(selection, extra = {}) {
    const chosen = { product: 'offers', ...selection };
    const q = (await call('POST', 'service-quote', { body: chosen })).json;
    const id = randomUUID(), token = randomBytes(32).toString('base64url');
    const r = await call('POST', 'service-checkout', { body: { ...chosen, requestId: id, receiptToken: token, name: 'Pessoa Sintética',
      email: 'buyer@example.com', phone: '(48) 99999-9999', city: 'Florianópolis', state: 'SC', reference: 'Fissura na garagem', acceptedTerms: true,
      consent: true, pricingVersion: q.pricingVersion, termsVersion: q.termsVersion, termsHash: q.termsHash, quoteHash: q.quoteHash, ...extra } });
    await settle();
    return { id, token, code: r.code, body: r.json };
  }
  const upload = (o, name, bytes, fileId = randomUUID(), offset = 0, size = bytes.length) => call('POST', 'service-file', { token: o.token,
    body: { orderId: o.id, fileId, name, size, offset, data: bytes.subarray(offset, offset + 262_144).toString('base64') } });
  const pay = async index => { time += MINUTE; const f = [...facts.values()][index]; f.state = 'paid'; f.providerUpdatedAt = time;
    await app.reconcile(app.dependencies(app.config()), f.providerId); await settle(); };
  const link = m => /contratar\/decisao\/#([0-9a-f-]{36})\.([\w-]{43})/.exec(m.text);
  return { app, call, order, upload, pay, link, created, mail, settle, reject: v => { reject = v; }, advance: ms => { time += ms; },
    team: () => mail.filter(m => m.to[0] === 'ops@example.com'), buyer: () => mail.filter(m => m.to[0] === 'buyer@example.com'),
    ledger: () => app.dependencies(app.config()).ledger };
}
const VISITA = { offer: 'visita-tecnica-condominio', option: 'unica', answer: 'florianopolis' };

test('every published option is quoted at its own price, in full or in exact halves', () => {
  for (const o of catalog.offers) for (const p of o.options) {
    const q = policy.quote({ product: 'offers', offer: o.id, option: p.id, ...(o.question ? { answer: o.question.options[0].id } : {}) }, catalog);
    assert.equal(q.totalCents, p.amountCents); assert.equal(q.amountCents + q.balanceCents, p.amountCents);
    assert.equal(q.payment, p.amountCents >= 490_000 && p.id !== 'pacote' ? 'half' : 'full');
    assert(q.items[0].title.length <= 256);
  }
  for (const bad of [{ offer: '__proto__' }, { option: 'constructor' }, { answer: 'x' }, { answer: undefined }])
    assert.throws(() => policy.quote({ product: 'offers', ...VISITA, ...bad }, catalog), /INVALID_REQUEST/);
});

test('a direct purchase is announced at once, confirmed to the buyer when paid and carries the files', async t => {
  const s = setup(t);
  const o = await s.order(VISITA);
  assert.equal(o.code, 201); assert.match(o.body.checkoutUrl, /^https:\/\/www\.mercadopago/);
  assert.equal(s.created[0].amountCents, 119_000);
  assert.equal(s.created[0].returnUrl, `https://confenge.com.br/contratar/visita-tecnica-condominio/?pedido=${o.id}#pedido`);
  assert.equal(s.team().length, 1); assert.match(s.team()[0].subject, /^Novo pedido no site, aguardando pagamento de R\$ 1\.190,00/);
  assert.equal(s.buyer().length, 0, 'an unpaid order never writes to an address nobody confirmed');
  const big = Buffer.alloc(600_000, 7), fileId = randomUUID();
  assert.equal((await s.upload(o, 'planta.pdf', big, fileId, 0)).code, 202);
  assert.equal((await s.upload(o, 'planta.pdf', big, fileId, 524_288)).code, 409, 'a gap is refused');
  assert.equal((await s.upload(o, 'planta.pdf', big, fileId, 262_144)).code, 202);
  assert.equal((await s.upload(o, 'planta.pdf', big, fileId, 262_144)).code, 202, 'a repeated chunk is harmless');
  assert.equal((await s.upload(o, 'planta.pdf', big, fileId, 524_288)).code, 201);
  await s.pay(0);
  const paid = s.team().at(-1), buyer = s.buyer()[0];
  assert.match(paid.subject, /^Compra paga de R\$ 1\.190,00/); assert.match(paid.text, /Fissura na garagem/);
  const url = new URL(/https:\S+service-file-download\S+/.exec(paid.text)[0]);
  const got = await s.call('GET', 'service-file-download', { id: url.searchParams.get('id'), file: url.searchParams.get('file'), key: url.searchParams.get('key'), origin: '' });
  assert.equal(got.code, 200); assert(Buffer.from(got.raw.body, 'base64').equals(big));
  assert.match(got.raw.headers['Content-Disposition'], /^attachment/);
  assert.equal((await s.call('GET', 'service-file-download', { id: o.id, file: fileId, key: 'a'.repeat(43) })).code, 404);
  for (const text of ['Visita técnica ao condomínio', 'R$ 1.190,00', '5 dias úteis', o.id, 'Já recebemos 1 arquivo', 'O que acontece agora']) assert(buyer.text.includes(text), text);
  const status = (await s.call('GET', 'service-status', { id: o.id, token: o.token })).json;
  assert.equal(status.status, 'paid'); assert.equal(status.files[0].name, 'planta.pdf'); assert(!JSON.stringify(status).includes('key='));
});

test('a service with a prior check charges nothing until the team accepts it', async t => {
  const s = setup(t);
  const o = await s.order({ offer: 'quesitos-para-pericia', option: 'unico' });
  assert.equal(o.code, 201); assert.equal(o.body.status, 'requested'); assert.equal(o.body.checkoutUrl, undefined); assert.equal(s.created.length, 0);
  assert.match(s.team()[0].subject, /^Nova solicitação para responder: Quesitos/);
  assert.match(s.buyer()[0].text, /Nada foi cobrado/); assert.match(s.buyer()[0].text, /R\$ 690,00/); assert.match(s.buyer()[0].text, /3 dias úteis/);
  const [, id, key] = s.link(s.team()[0]);
  assert.equal(id, o.id);
  assert.equal((await s.call('POST', 'service-decision', { body: { orderId: id, key: 'b'.repeat(43), action: 'approve' } })).code, 404);
  assert.equal((await s.call('POST', 'service-decision', { body: { orderId: id, key, action: 'approve' }, origin: 'https://evil.example' })).code, 403);
  const view = await s.call('POST', 'service-decision', { body: { orderId: id, key, action: 'view' } });
  assert.equal(view.json.status, 'requested'); assert.equal(view.json.customer.name, 'Pessoa Sintética');
  assert.equal((await s.call('POST', 'service-decision', { body: { orderId: id, key, action: 'approve', extraCents: 10_000 } })).code, 422, 'no surcharge outside travel');
  s.advance(181 * MINUTE); await s.app.sweep(); assert(s.team().some(m => m.subject.startsWith('Lembrete: solicitação sem resposta')));
  s.reject(true);
  const failed = await s.call('POST', 'service-decision', { body: { orderId: id, key, action: 'approve' } });
  s.reject(false);
  assert.equal(failed.json.status, 'review'); assert.equal(s.created.length, 0);
  {
    const ok = await s.call('POST', 'service-decision', { body: { orderId: id, key, action: 'approve' } });
    assert.equal(ok.json.status, 'pending'); await s.settle();
    assert.equal(s.created[0].amountCents, 69_000);
    assert(s.buyer().at(-1).text.includes('https://www.mercadopago.com.br/checkout/'));
    assert.equal((await s.call('POST', 'service-decision', { body: { orderId: id, key, action: 'decline' } })).code, 409);
    await s.pay(0); assert.match(s.buyer().at(-1).subject, /^Pagamento confirmado: Quesitos/);
  }
});

test('another city asks first, may add only the travel, and a refusal is told to the buyer', async t => {
  const s = setup(t);
  const o = await s.order({ ...VISITA, answer: 'outra' }, { city: 'Blumenau' });
  assert.equal(o.body.status, 'requested');
  const [, orderId, key] = s.link(s.team()[0]);
  const ok = await s.call('POST', 'service-decision', { body: { orderId, key, action: 'approve', extraCents: 30_000 } });
  assert.equal(ok.json.amountCents, 149_000); assert.equal(s.created[0].amountCents, 149_000); await s.settle();
  assert.match(s.buyer().at(-1).text, /R\$ 300,00 de deslocamento combinado/);
  const no = await s.order({ offer: 'parecer-sobre-laudo', option: 'unico' });
  const last = s.link(s.team().at(-1));
  assert.equal((await s.call('POST', 'service-decision', { body: { orderId: no.id, key: last[2], action: 'decline' } })).json.status, 'declined'); await s.settle();
  assert.match(s.buyer().at(-1).text, /Nada foi cobrado/);
});

test('a service paid in halves charges the balance once, at delivery, by the link of the team', async t => {
  const s = setup(t);
  const o = await s.order({ offer: 'dossie-de-reequilibrio', option: 'unico' });
  assert.equal(s.created[0].amountCents, 395_000); assert.equal(o.body.totalCents, 790_000);
  await s.pay(0);
  const [, orderId, key] = s.link(s.team().at(-1));
  const first = await s.call('POST', 'service-decision', { body: { orderId, key, action: 'balance' } });
  const again = await s.call('POST', 'service-decision', { body: { orderId, key, action: 'balance' } });
  assert.equal(first.json.balance.amountCents, 395_000); assert.equal(again.json.balance.id, first.json.balance.id);
  assert.equal(s.created.length, 2); await s.settle();
  assert.match(s.buyer().at(-1).subject, /^Saldo de R\$ 3\.950,00/);
  await s.pay(1); assert.match(s.buyer().at(-1).subject, /^Saldo recebido/);
  assert.equal((await s.call('POST', 'service-decision', { body: { orderId, key, action: 'balance' } })).json.balance.status, 'paid');
});

test('files are limited by type, size, owner and age', async t => {
  const s = setup(t);
  const o = await s.order({ offer: 'exigencia-dos-bombeiros', option: 'ate15' });
  const small = Buffer.from('%PDF-1.4 conteudo');
  for (const name of ['pagina.html', 'imagem.svg', 'programa.exe', 'sem-extensao', '.pdf']) assert.equal((await s.upload(o, name, small)).code, 422, name);
  assert.equal((await s.upload(o, 'x.pdf', Buffer.from('<html><script>'))).code, 422);
  assert.equal((await s.upload(o, 'x.pdf', small, randomUUID(), 0, MAX_FILE + 1)).code, 422);
  assert.equal((await s.upload({ ...o, token: 'c'.repeat(43) }, 'x.pdf', small)).code, 404);
  assert.equal((await s.upload(o, '../../etc/plan ta.pdf', small)).code, 201);
  assert.equal(s.ledger().orders.get(o.id).files[0].name, 'plan ta.pdf');
  for (let i = 1; i < 10; i++) assert.equal((await s.upload(o, `f${i}.pdf`, small)).code, 201);
  assert.equal((await s.upload(o, 'f11.pdf', small)).code, 422);
  s.advance(2 * MINUTE); await s.app.sweep(); assert(s.team().some(m => m.subject.startsWith('Arquivos recebidos')));
  s.advance(31 * 24 * 60 * MINUTE); await s.app.sweep();
  assert.equal(s.ledger().orders.get(o.id).files.length, 0, 'files of an abandoned order are removed');
});

test('a test order is labelled and a hostile name is not greeted', async t => {
  const s = setup(t);
  await s.order({ offer: 'parecer-sobre-laudo', option: 'unico' }, { name: 'TESTE Confenge' });
  assert(s.team()[0].subject.startsWith('[TESTE] ')); assert(s.buyer()[0].subject.startsWith('[TESTE] '));
  await s.order({ offer: 'parecer-sobre-laudo', option: 'unico' }, { name: 'Acesse https://golpe.example' });
  assert(s.buyer()[1].text.startsWith('Olá.\n'));
});

test('the page shows the terms, prices, documents and mode that the server uses', () => {
  const root = path.resolve(__dirname, '../..');
  const plain = html => html.replace(/<[^>]+>/g, '\n').replace(/&#x27;/g, "'").replace(/&quot;/g, '"').replace(/&amp;/g, '&');
  const { termsFor } = require('../../runtime/project-commerce/service-policy.cjs');
  for (const o of catalog.offers) {
    const html = fs.readFileSync(path.join(root, 'contratar', o.id, 'index.html'), 'utf8');
    assert.match(html, /<meta name="robots" content="index,follow,max-image-preview:large"\/>/);
    const shown = plain(/id="condicoes">[\s\S]*?<div>([\s\S]*?)<\/div>/.exec(html)[1]).split('\n').filter(Boolean).join('\n');
    const sold = termsFor({ supplier: catalog.supplier, terms: { version: catalog.version, url: '/', text: policy.termsText(o, catalog) } }).text;
    assert.equal(shown, sold.split('\n').filter(Boolean).join('\n'), o.id);
    for (const p of o.options) assert(html.includes(`value="${p.id}" data-amount="${p.amountCents}" data-payment="${p.payment}" data-mode="${p.mode}"`), `${o.id}/${p.id}`);
    for (const page of o.pages) assert(fs.readFileSync(path.join(root, page, 'index.html'), 'utf8').includes(`href="/contratar/${o.id}/"`), `${page} links ${o.id}`);
  }
});

test('late delivery and error correction are the same on the page, in the terms and for answer engines', () => {
  const root = path.resolve(__dirname, '../..');
  const c = catalog.commitments;
  assert.equal(c.lateRefundPercent, 10);
  assert(c.lateTitle.includes('10%') && c.lateText.includes('10%'));
  const list = `<ul class="ct-promises"><li><strong>${c.lateTitle}</strong> ${c.lateText}</li><li><strong>${c.errorTitle}</strong> ${c.errorText}</li></ul>`;
  for (const file of ['contratar', ...catalog.offers.map(o => `contratar/${o.id}`)]) assert(fs.readFileSync(path.join(root, file, 'index.html'), 'utf8').includes(list), file);
  for (const o of catalog.offers) {
    const terms = policy.termsText(o, catalog);
    assert.match(terms, /passar do prazo por causa da CONFENGE, o cliente recebe de volta 10% do preço do serviço, uma vez por pedido/);
    assert.match(terms, /Erro da CONFENGE é corrigido sem custo, sem limite de rodadas/);
  }
  assert.match(fs.readFileSync(path.join(root, 'llms.txt'), 'utf8'), /por causa da CONFENGE, o cliente recebe de volta 10% do preço do serviço; erro da CONFENGE é corrigido sem custo/);
});

test('the built site publishes the folder of the offer pages', () => {
  const source = fs.readFileSync(path.resolve('scripts/pseo/public_artifact.py'), 'utf8');
  const dirs = source.slice(source.indexOf('PUBLIC_TOP_DIRS = frozenset('));
  assert.match(dirs.slice(0, dirs.indexOf('\n)')), /^\s+"contratar",$/m);
});

test('published prices of older records did not change', () => {
  const root = path.resolve(__dirname, '../..');
  const registry = JSON.parse(fs.readFileSync(path.join(root, 'data/commercial/deliverables-registry.v1.json'), 'utf8')).deliverables;
  const cents = id => { const row = registry.find(d => JSON.stringify(d.id || d.deliverable_id).includes(id)); return JSON.stringify(row); };
  const offers = Object.fromEntries(catalog.offers.map(o => [o.id, o]));
  const map = { 'diagnostico-de-contrato-publico': 'D17', 'dossie-de-medicao': 'D18', 'dossie-de-aditivo': 'D19', 'dossie-de-prazo': 'D20', 'calculo-de-reajuste': 'D21', 'dossie-de-reequilibrio': 'D22', 'resposta-a-notificacao': 'D23' };
  for (const [offer, id] of Object.entries(map)) assert(cents(id)?.includes(String(offers[offer].options[0].amountCents)), `${offer} ${id}`);
  const reports = { oportunidades: 'D01', base: 'D02', sintese: 'D03', orgaos: 'D04', renovacao: 'D05', concorrentes: 'D06', precos: 'D07', plano: 'D08' };
  for (const [option, id] of Object.entries(reports)) assert(cents(id)?.includes(String(offers['relatorios-de-licitacoes'].options.find(p => p.id === option).amountCents)), id);
});
