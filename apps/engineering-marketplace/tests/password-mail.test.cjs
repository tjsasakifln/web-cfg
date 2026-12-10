'use strict'
const test = require('node:test')
const assert = require('node:assert/strict')
const { resetLink, sendPasswordReset } = require('../config/password-mail.cjs')
const token = 'head.body.sign'
const env = { RESEND_API_KEY: 'fixture', MARKETPLACE_MAIL_FROM: 'CONFENGE <ops@example.test>' }
const data = { entity_id: 'pessoa@example.test', actor_type: 'member', token }

test('the reset link keeps the token in the fragment and accepts only marketplace accounts', () => {
  assert.equal(resetLink('https://confenge.com.br', 'member', token), 'https://confenge.com.br/profissionais/#nova-senha=provider.head.body.sign')
  assert.equal(resetLink('https://confenge.com.br', 'user', token), null)
  assert.equal(resetLink('https://confenge.com.br', 'customer', 'x" onclick'), null)
})
test('the message goes only to the account address and retries once with the same key', async () => {
  const calls = []
  const sent = await sendPasswordReset(data, env, async (url, options) => { calls.push({ url, ...options, body: JSON.parse(options.body) }); return new Response('{}', { status: calls.length === 1 ? 500 : 200 }) })
  assert.equal(sent, true); assert.equal(calls.length, 2)
  assert.equal(calls[0].url, 'https://api.resend.com/emails'); assert.deepEqual(calls[0].body.to, [data.entity_id])
  assert.equal(calls[0].headers['Idempotency-Key'], calls[1].headers['Idempotency-Key'])
  assert.ok(!calls[0].headers['Idempotency-Key'].includes(token))
})
test('the test endpoint is ignored in production and failures expose no private data', async () => {
  let target
  await sendPasswordReset(data, { ...env, NODE_ENV: 'production', MARKETPLACE_TEST_MAIL_ENDPOINT: 'http://127.0.0.1:1' }, async url => { target = url; return new Response('{}') })
  assert.equal(target, 'https://api.resend.com/emails')
  await assert.rejects(sendPasswordReset(data, env, async () => { throw new Error(data.entity_id + token) }), error => error.message === 'password_mail_unreachable')
  await assert.rejects(sendPasswordReset(data, {}, async () => new Response('{}')), /password_mail_unconfigured/)
  assert.equal(await sendPasswordReset({ ...data, actor_type: 'user' }, env), false)
})
