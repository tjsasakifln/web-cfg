'use strict'
const { createHash } = require('node:crypto')

const ROLES = Object.freeze({ member: 'provider', customer: 'customer' })
const ENDPOINT = 'https://api.resend.com/emails'

// The token travels in the URL fragment: it reaches the visitor's browser but
// never a web server log, a proxy or a Referer header.
function resetLink(origin, actorType, token) {
  const role = ROLES[actorType]
  if (!role || !/^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$/.test(token || '')) return null
  return `${origin}/profissionais/#nova-senha=${role}.${token}`
}

// Errors carry a code only, never the address, the link or the provider's reply.
async function sendPasswordReset({ entity_id: email, actor_type: actorType, token }, env, fetchImpl = fetch) {
  const url = resetLink(env.MARKETPLACE_PUBLIC_ORIGIN || 'https://confenge.com.br', actorType, token)
  if (!url || typeof email !== 'string' || !/^[^\s@<>,]+@[^\s@<>,]+\.[^\s@<>,]+$/.test(email)) return false
  if (!env.RESEND_API_KEY || !env.MARKETPLACE_MAIL_FROM) throw new Error('password_mail_unconfigured')
  const endpoint = env.NODE_ENV === 'test' && env.MARKETPLACE_TEST_MAIL_ENDPOINT || ENDPOINT
  const text = [
    'Use o link abaixo para criar uma nova senha da sua conta na plataforma de profissionais da CONFENGE.',
    '', url, '',
    'O link vale por 15 minutos e só pode ser usado uma vez.',
    'Se você não pediu esta alteração, ignore este e-mail. Sua senha continua a mesma.',
  ].join('\n')
  const key = createHash('sha256').update(token).digest('hex')
  let failure
  for (let attempt = 0; attempt < 2; attempt++) {
    try {
      const response = await fetchImpl(endpoint, { method: 'POST', redirect: 'error', signal: AbortSignal.timeout(6000),
        headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, 'Content-Type': 'application/json', 'Idempotency-Key': `marketplace-password/${key}` },
        body: JSON.stringify({ from: env.MARKETPLACE_MAIL_FROM, to: [email], subject: 'Crie uma nova senha | CONFENGE', text }) })
      await response.body?.cancel()
      if (response.ok) return true
      failure = `password_mail_http_${response.status}`
      if (response.status < 500 && response.status !== 429) break
    } catch { failure = 'password_mail_unreachable' }
  }
  throw new Error(failure)
}

module.exports = { resetLink, sendPasswordReset }
