const test = require('node:test');
const assert = require('node:assert/strict');
const { buildTestAlert, main } = require('../../netlify/functions/lib/lead-alert-test.cjs');
const { buildLeadAlertEmail } = require('../../netlify/functions/lib/lead-delivery.cjs');

const env = {
  LEAD_NOTIFY_EMAIL: 'tiago.sasaki@confenge.com.br',
  LEAD_NOTIFY_CC: 'founder-inbox@example.org',
  LEAD_FROM_EMAIL: 'CONFENGE Leads <leads@confenge.com.br>',
  RESEND_API_KEY: 'fixture-resend-secret',
};

test('the test alert is the real residential template with a marked subject', () => {
  const now = new Date('2026-12-16T15:00:00Z');
  const { record, payload } = buildTestAlert(env, now);
  const real = buildLeadAlertEmail(record, { env });
  assert.deepEqual(payload.to, ['tiago.sasaki@confenge.com.br', 'founder-inbox@example.org']);
  assert.equal(payload.subject, '[TESTE DO AVISO] ' + real.subject);
  assert.match(payload.subject, /Novo pedido de projeto residencial · CONFENGE · teste-aviso-20261216T150000Z/);
  assert.equal(payload.text, real.text);
  assert.equal(payload.reply_to, real.reply_to);
  assert.match(payload.text, /não é cliente/);
});

test('dry run sends nothing and --send posts once with its own idempotency key', async (t) => {
  const originalFetch = global.fetch;
  const originalLog = console.log;
  const calls = [];
  const logs = [];
  global.fetch = async (url, options) => {
    calls.push({ url, options });
    return new Response(JSON.stringify({ id: 'ed3f5122-a032-4fef-b1dd-6ab7baf6b4d4' }), { status: 200 });
  };
  console.log = (line) => logs.push(line);
  t.after(() => { global.fetch = originalFetch; console.log = originalLog; });

  assert.equal(await main([], env), 0);
  assert.equal(calls.length, 0);
  assert.doesNotMatch(logs.join('\n'), /founder-inbox@example\.org|fixture-resend-secret/);

  assert.equal(await main(['--send'], env), 0);
  assert.equal(calls.length, 1);
  assert.equal(calls[0].url, 'https://api.resend.com/emails');
  assert.match(calls[0].options.headers['Idempotency-Key'], /^lead-alert-test\/teste-aviso-/);
  const body = JSON.parse(calls[0].options.body);
  assert.match(body.subject, /^\[TESTE DO AVISO\] /);
});
