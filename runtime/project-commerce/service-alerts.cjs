'use strict';

// Operator alerts for paid service orders. Payment is the source of truth: an
// alert never delays, changes or fails it. Each channel is tracked on the order
// and retried until accepted, so an urgent purchase cannot depend on a single
// webhook, a single inbox or a single delivery attempt.
const { leadNotifyRecipients } = require('../../netlify/functions/lib/lead-delivery.cjs');

const MINUTE = 60_000;
const WINDOW_MS = 7 * 24 * 60 * MINUTE;
const REMINDER_MS = 15 * MINUTE;
const TOPIC = /^[A-Za-z0-9_-]{24,64}$/;
const money = cents => `R$ ${(cents / 100).toFixed(2).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, '.')}`;
const retryDelay = attempts => Math.min(60 * MINUTE, MINUTE * 2 ** Math.min(6, Math.max(0, attempts - 1)));

function alertChannels(env = process.env) {
  const email = Boolean(env.RESEND_API_KEY && env.LEAD_NOTIFY_EMAIL && env.LEAD_FROM_EMAIL);
  let push = false;
  try {
    const url = new URL(env.SALE_ALERT_NTFY_ORIGIN || 'https://ntfy.sh');
    // The topic name is the only secret of an open topic; a short or guessable
    // one is treated as not configured. Messages carry no buyer data.
    push = url.protocol === 'https:' && !url.username && !url.password && TOPIC.test(env.SALE_ALERT_NTFY_TOPIC || '');
  } catch { /* invalid origin: channel stays off */ }
  return [...(email ? ['email'] : []), ...(push ? ['push'] : [])];
}

function describe(order) {
  const q = order.quote;
  if (order.product === 'valuation') return { name: `Laudo de avaliação, ${q.deliveryLabel}`, urgent: q.delivery === 'express' };
  return { name: `Projetos residenciais, ${q.areaM2} m², ${q.deadlineDays} dias`, urgent: q.deadlineDays < 15 };
}

// Every message this order should have produced by `now`, oldest reason first.
function expectedAlerts(order, now) {
  const alerts = [];
  if (order.paidAt && now - order.paidAt < WINDOW_MS) {
    alerts.push('paid');
    if (order.status === 'paid' && describe(order).urgent && now - order.paidAt >= REMINDER_MS) alerts.push('reminder');
    if (order.status === 'review') alerts.push('review');
  }
  if (order.refundedAt && now - order.refundedAt < WINDOW_MS) alerts.push('refunded');
  for (const r of order.requests || []) if (now - r.createdAt < WINDOW_MS) alerts.push(`request:${r.id}`);
  return alerts;
}

function dueAlerts(order, now, channels) {
  const due = [];
  for (const kind of expectedAlerts(order, now)) for (const channel of channels) {
    const state = order.alerts?.[`${kind}/${channel}`];
    if (!state?.sentAt && !(state?.nextAt > now)) due.push({ kind, channel });
  }
  return due;
}

function compose(order, kind) {
  const { name, urgent } = describe(order);
  const amount = money(order.quote.amountCents);
  const ref = order.id.slice(0, 8);
  const request = kind.startsWith('request:') && order.requests.find(r => `request:${r.id}` === kind);
  const title = kind === 'paid' ? `${urgent ? 'URGENTE: compra' : 'Compra'} paga de ${amount}` :
    kind === 'reminder' ? `Lembrete: compra urgente paga há 15 minutos, ${amount}` :
      kind === 'review' ? `Conferir pagamento de ${amount}` :
        kind === 'refunded' ? `Pagamento devolvido de ${amount}` :
          request.kind === 'cancellation' ? 'Cliente pediu cancelamento' : 'Cliente pediu atendimento';
  // Push text is safe on a third-party relay and on a lock screen.
  const push = `${name}. Pedido ${ref}. Contato e dados no e-mail.`;
  const c = order.customer;
  const text = [title, '', `Serviço: ${name}`, `Valor: ${amount}`, `Pedido: ${order.id}`, '',
    `Cliente: ${c.name}`, `Telefone: ${c.phone}`, `E-mail: ${c.email}`, `Local: ${c.city}/${c.state}`,
    ...(c.reference ? ['', 'Informações do cliente:', c.reference] : []),
    ...(request ? ['', 'Mensagem do cliente:', request.message || 'Sem mensagem.'] : []), '',
    kind === 'paid' || kind === 'reminder' ?
      'Próximo passo: falar com o cliente agora, conferir os documentos e confirmar por escrito o início do prazo.' :
      'Próximo passo: abrir o pedido e responder ao cliente.'].join('\n');
  return { title, push, text, replyTo: c.email, urgent: urgent || kind === 'reminder' };
}

function createServiceAlerts({ env = process.env, fetchImpl = globalThis.fetch, clock = Date.now,
  onIncident = () => {} } = {}) {
  const channels = () => alertChannels(env);
  async function send(order, { kind, channel }) {
    const m = compose(order, kind);
    const response = channel === 'email' ?
      await fetchImpl('https://api.resend.com/emails', { method: 'POST', redirect: 'error', signal: AbortSignal.timeout(8000),
        headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, 'Content-Type': 'application/json',
          'Idempotency-Key': `service-alert/${order.id}/${kind}` },
        body: JSON.stringify({ from: env.LEAD_FROM_EMAIL, to: leadNotifyRecipients(env), reply_to: m.replyTo,
          subject: `${m.title} · pedido ${order.id.slice(0, 8)}`, text: m.text }) }) :
      await fetchImpl(new URL('/', env.SALE_ALERT_NTFY_ORIGIN || 'https://ntfy.sh').href, { method: 'POST', redirect: 'error',
        signal: AbortSignal.timeout(8000), headers: { 'Content-Type': 'application/json',
          ...(env.SALE_ALERT_NTFY_TOKEN ? { Authorization: `Bearer ${env.SALE_ALERT_NTFY_TOKEN}` } : {}) },
        body: JSON.stringify({ topic: env.SALE_ALERT_NTFY_TOPIC, title: m.title, message: m.push,
          priority: m.urgent || kind === 'paid' ? 5 : 4, tags: ['moneybag'] }) });
    await response?.body?.cancel?.();
    if (!response?.ok) throw Error('ALERT_REFUSED');
  }
  // Claim first, send second: two overlapping runs cannot send the same alert,
  // and a crash between both steps only delays it to the next attempt.
  async function deliver(ledger, orderId) {
    const active = channels();
    if (!active.length) { onIncident('SALE_ALERT_NOT_CONFIGURED'); return { sent: 0, failed: 0 }; }
    const { order, claimed } = ledger.claimAlerts(orderId, value => dueAlerts(value, clock(), active), retryDelay);
    const results = await Promise.all(claimed.map(async alert => {
      try { await send(order, alert); ledger.alertSent(orderId, alert); return true; }
      catch { onIncident('SALE_ALERT_DELIVERY_FAILED'); return false; }
    }));
    return { sent: results.filter(Boolean).length, failed: results.filter(ok => !ok).length };
  }
  return { channels, deliver };
}

module.exports = { createServiceAlerts, alertChannels, dueAlerts, compose, describe, money, retryDelay, REMINDER_MS };
