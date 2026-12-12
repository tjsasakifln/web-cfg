const assert = require('node:assert/strict');
const { test } = require('node:test');
const { createCommerceHttp } = require('../../runtime/tools-commerce/http.cjs');

const env = { RESEND_API_KEY: 're_test', LEAD_NOTIFY_EMAIL: 'ops@example.test', LEAD_FROM_EMAIL: 'site@example.test' };
const now = Date.parse('2026-12-11T12:00:00Z');
const fact = { providerId: 'ORD01ABCDEFGH', reference: '7d1c3f0e-2b4a-4c5d-9e8f-0a1b2c3d4e5f', amountCents: 1490, currency: 'BRL', state: 'paid' };
const provider = { getOrder: async () => fact };
const paid = { id: '7d1c3f0e-2b4a-4c5d-9e8f-0a1b2c3d4e5f', status: 'paid', packageId: 'creditos-1', paymentFlow: 'pix', amountCents: 1490, paidAt: now - 1000, updatedAt: now - 1000 };

function harness(order, mode = 'live', extra = {}) {
  const sent = [];
  const http = createCommerceHttp({ env: { ...env, ...extra }, config: { mode }, clock: () => now,
    fetchImpl: async (url, init) => { sent.push({ url, init }); return { body: null }; } });
  return { http, sent, dep: { provider, ledger: { observe: async () => order } } };
}
const settle = () => new Promise(resolve => setImmediate(resolve));

test('a fresh live sale sends one operator alert without account data', async () => {
  const { http, sent, dep } = harness(paid);
  assert.equal(await http.reconcile(dep, 'ORD01ABCDEFGH'), paid);
  await settle();
  assert.equal(sent.length, 1);
  assert.equal(sent[0].url, 'https://api.resend.com/emails');
  assert.equal(sent[0].init.headers['Idempotency-Key'], 'tools-sale/7d1c3f0e-2b4a-4c5d-9e8f-0a1b2c3d4e5f/paid');
  const body = JSON.parse(sent[0].init.body);
  assert.match(body.subject, /venda confirmada de R\$ 14,90/);
  assert.match(body.text, /creditos-1/);
  assert.doesNotMatch(body.text, /accountId|@/);
});

test('reversals alert; pending, stale, sandbox and unconfigured orders stay silent', async () => {
  const reversed = harness({ ...paid, status: 'reversed', updatedAt: now - 5000 });
  await reversed.http.reconcile(reversed.dep, 'ORD01ABCDEFGH'); await settle();
  assert.match(JSON.parse(reversed.sent[0].init.body).subject, /estornado/);
  for (const [order, mode, extra] of [[{ ...paid, status: 'pending' }, 'live'], [{ ...paid, paidAt: now - 3_600_000 }, 'live'],
    [paid, 'sandbox'], [paid, 'live', { RESEND_API_KEY: '' }], [null, 'live']]) {
    const h = harness(order, mode, extra);
    await h.http.reconcile(h.dep, 'ORD01ABCDEFGH'); await settle();
    assert.equal(h.sent.length, 0);
  }
});

test('an alert failure never breaks reconciliation', async () => {
  const http = createCommerceHttp({ env, config: { mode: 'live' }, clock: () => now, fetchImpl: () => { throw new Error('down'); } });
  assert.equal(await http.reconcile({ provider, ledger: { observe: async () => paid } }, 'ORD01ABCDEFGH'), paid);
});
