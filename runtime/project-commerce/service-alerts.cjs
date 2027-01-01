'use strict';

// Operator alerts for paid service orders. Payment is the source of truth: an
// alert never delays, changes or fails it. Each channel is tracked on the order
// and retried until accepted, so an urgent purchase cannot depend on a single
// webhook, a single inbox or a single delivery attempt.
const { leadNotifyRecipients } = require('../../netlify/functions/lib/lead-delivery.cjs');

const MINUTE = 60_000;
const WINDOW_MS = 7 * 24 * 60 * MINUTE;
const REMINDER_MS = 15 * MINUTE;
// A request without an answer is announced again after three hours, and a
// batch of files one minute after the last one arrived.
const WAITING_MS = 180 * MINUTE;
const DAY = 24 * 60 * MINUTE;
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
  if (order.product === 'offers') return { urgent: false,
    name: `${order.balanceOf ? 'Saldo: ' : ''}${q.offerName}${q.optionLabel ? `, ${q.optionLabel.replace(/^./, c => c.toLowerCase())}` : ''}` };
  if (order.product === 'valuation') return { name: `Laudo de avaliação, ${q.deliveryLabel}`, urgent: q.delivery === 'express' };
  return { name: `Projetos residenciais, ${q.areaM2} m², ${q.deadlineDays} dias`, urgent: q.deadlineDays < 15 };
}

// Every message this order should have produced by `now`, oldest reason first.
function expectedAlerts(order, now) {
  const alerts = [];
  // Every new order is announced when it is registered, paid or not. An order
  // paid before this message left needs only the payment one.
  if (order.announce && !order.balanceOf && !order.paidAt && ['requested', 'creating', 'pending', 'review'].includes(order.status) &&
    !order.decidedAt && now - order.createdAt < DAY) alerts.push('created');
  if (order.status === 'requested' && now - order.createdAt >= WAITING_MS && now - order.createdAt < WINDOW_MS) alerts.push('waiting');
  const last = (order.files || []).at(-1);
  if (last && now - last.at >= MINUTE && now - last.at < WINDOW_MS) alerts.push(`files:${order.files.length}`);
  if (order.paidAt && now - order.paidAt < WINDOW_MS) {
    alerts.push('paid');
    if (order.status === 'paid' && describe(order).urgent && now - order.paidAt >= REMINDER_MS) alerts.push('reminder');
  }
  // Money may have arrived in any order the provider puts on hold, even when it
  // was never confirmed as paid.
  if (order.status === 'review' && order.providerId && now - (order.paidAt || order.createdAt) < WINDOW_MS) alerts.push('review');
  if (order.refundedAt && now - order.refundedAt < WINDOW_MS) alerts.push('refunded');
  for (const r of order.requests || []) if (now - r.createdAt < WINDOW_MS) alerts.push(`request:${r.id}`);
  return alerts;
}

function expectedBuyer(order, now) {
  const recent = at => at && now - at < WINDOW_MS;
  if ((order.announce || order.documents) && order.status === 'paid' && recent(order.paidAt)) return ['paid'];
  if (order.product !== 'offers') return [];
  if (order.status === 'requested' && !order.decidedAt && now - order.createdAt < DAY) return ['requested'];
  if (order.status === 'declined' && recent(order.decidedAt)) return ['declined'];
  if (order.status === 'pending' && order.checkoutUrl && (order.balanceOf || order.decidedAt) && recent(order.checkoutAt)) return ['payment-link'];
  return [];
}

function dueAlerts(order, now, channels) {
  const due = [];
  for (const kind of expectedAlerts(order, now)) for (const channel of channels) {
    const state = order.alerts?.[`${kind}/${channel}`];
    if (!state?.sentAt && !(state?.nextAt > now)) due.push({ kind, channel });
  }
  // The buyer hears from us at every step, so the order goes on even if the
  // tab was closed: request received, answer, payment confirmed, balance due.
  if (channels.includes('email')) for (const kind of expectedBuyer(order, now)) {
    const state = order.alerts?.[`${kind}/buyer`];
    if (!state?.sentAt && !(state?.nextAt > now)) due.push({ kind, channel: 'buyer' });
  }
  return due;
}

const isTest = order => /^teste\b/i.test(order.customer.name);
const buyerName = order => /^[\p{L}][\p{L}\s'.-]{1,59}$/u.test(order.customer.name) ? `Olá, ${order.customer.name}.` : 'Olá.';
const kilobytes = size => size >= 1_048_576 ? `${(size / 1_048_576).toFixed(1).replace('.', ',')} MB` : `${Math.max(1, Math.round(size / 1024))} KB`;

const DISCOUNT = { 'first-contract': 'primeira contratação', 'plan-model': 'modelo de planta' };
const projectItems = order => order.quote.items.map(i => `• ${i.title}: ${money(i.amountCents)}${i.discountPercent ?
  ` (tabela ${money(i.listAmountCents)}, ${i.discountPercent}% de desconto, ${DISCOUNT[i.discountReason]})` : ''}`);
function firstContractReview(order) {
  const f = order.firstContract;
  if (!f) return [];
  return ['', 'CONFERIR: oferta de primeira contratação de projetos complementares.',
    `CPF ou CNPJ declarado: ${order.customer.document}`,
    f.sameDocumentOrders?.length ? `ATENÇÃO: este documento já tem pedido pago com projetos complementares: ${f.sameDocumentOrders.join(', ')}` :
      'Nenhum pedido pago no site com este documento.',
    ...(f.sameContactOrders?.length ? [`Mesmo e-mail ou telefone em pedido pago anterior: ${f.sameContactOrders.join(', ')}`] : []),
    'Pedidos antigos não guardam CPF ou CNPJ: confira também os contratos feitos fora do site.',
    'Envie a prévia do lançamento antes do detalhamento. O cliente tem 3 dias úteis para aprovar ou pedir a devolução integral desses projetos.'];
}

function compose(order, kind, links) {
  const { name, urgent } = describe(order);
  const amount = money(order.quote.amountCents);
  const ref = order.id.slice(0, 8);
  const request = kind.startsWith('request:') && order.requests.find(r => `request:${r.id}` === kind);
  const title = (isTest(order) ? '[TESTE] ' : '') + (kind === 'created' ?
    order.status === 'requested' ? `Nova solicitação para responder: ${name}` : `Novo pedido no site, aguardando pagamento de ${amount}` :
    kind === 'waiting' ? `Lembrete: solicitação sem resposta há 3 horas: ${name}` :
      kind.startsWith('files:') ? `Arquivos recebidos: ${name}` : kind === 'paid' ? `${urgent ? 'URGENTE: compra' : 'Compra'} paga de ${amount}` :
    kind === 'reminder' ? `Lembrete: compra urgente paga há 15 minutos, ${amount}` :
      kind === 'review' ? `Conferir pagamento de ${amount}` :
        kind === 'refunded' ? `Pagamento devolvido de ${amount}` :
          request.kind === 'cancellation' ? 'Cliente pediu cancelamento' : 'Cliente pediu atendimento');
  // Push text is safe on a third-party relay and on a lock screen.
  const push = `${name}. Pedido ${ref}. Contato e dados no e-mail.`;
  const c = order.customer;
  const q = order.quote, offer = order.product === 'offers';
  const text = [title, '', `Serviço: ${name}`, `Valor: ${amount}`,
    ...(order.product ? [] : projectItems(order)),
    ...(offer && q.totalCents !== q.amountCents ? [`Preço total: ${money(q.totalCents)}, metade agora e metade na entrega`] : []),
    ...(offer ? [`Prazo publicado: ${q.deadlineLabel} ${q.startsAfter}`, ...(q.answerLabel ? [`${q.questionLabel} ${q.answerLabel}`] : [])] : []),
    `Situação: ${{ requested: 'aguarda sua resposta, nada foi cobrado', creating: 'abrindo o pagamento', pending: 'aguardando pagamento',
      paid: 'pago', review: 'pagamento em conferência', refunded: 'devolvido', declined: 'recusado', failed: 'não concluído' }[order.status]}`,
    `Pedido: ${order.id}`, '',
    `Cliente: ${c.name}`, `Telefone: ${c.phone}`, `E-mail: ${c.email}`, `Local: ${c.city}/${c.state}`,
    ...(order.quote.propertyLabel ? [`Imóvel: ${order.quote.propertyLabel}`, `Finalidade: ${order.quote.purposeLabel}`] : []),
    ...firstContractReview(order),
    ...(c.reference ? ['', `${order.service?.detailsLabel || 'Informações do cliente'}:`, c.reference] : []),
    ...(order.files?.length ? ['', 'Arquivos do cliente (abra só se reconhecer o pedido):',
      ...order.files.map(f => `${f.name}, ${kilobytes(f.size)}\n${links ? links.fileUrl(order.id, f.id) : ''}`)] : []),
    ...(links && offer && order.status === 'requested' ? ['', 'Aceitar e enviar o link de pagamento, ou recusar:', links.decisionUrl(order.id)] : []),
    ...(links && offer && kind === 'paid' && q.balanceCents > 0 ? ['', `Na entrega, cobre o saldo de ${money(q.balanceCents)} por aqui:`, links.decisionUrl(order.id)] : []),
    ...(request ? ['', 'Mensagem do cliente:', request.message || 'Sem mensagem.'] : []), '',
    order.balanceOf ? 'Saldo recebido. Emita a nota, se ainda faltar.' : order.status === 'requested' ?
      'Próximo passo: conferir e responder em até um dia útil, que é o prazo prometido na página.' :
      kind === 'created' ? 'Próximo passo: aguardar o pagamento. Você recebe outro aviso quando ele for confirmado.' : kind === 'paid' || kind === 'reminder' ?
      'Próximo passo: falar com o cliente agora, conferir os documentos e confirmar por escrito o início do prazo.' :
      'Próximo passo: abrir o pedido e responder ao cliente.'].join('\n');
  return { title, push, text, replyTo: c.email, urgent: urgent || kind === 'reminder' };
}

function composeOfferBuyer(order, kind) {
  const q = order.quote, s = order.supplier, ref = order.id.slice(0, 8), prefix = isTest(order) ? '[TESTE] ' : '';
  const contact = 'Dúvidas? Responda a este e-mail ou chame no WhatsApp (48) 98834-4559, informando o número do pedido.';
  const facts = [`Serviço: ${q.offerName}`, ...(q.optionLabel ? [`Opção: ${q.optionLabel}`] : []),
    `Preço: ${money(q.totalCents)}${q.payment === 'half' ? ', metade na contratação e metade na entrega' : ''}`,
    `Prazo: ${q.deadlineLabel} ${q.startsAfter}`, `Pedido: ${order.id}`, ...(order.service.priceNote ? [order.service.priceNote] : [])];
  const list = ['O que precisamos receber:', ...order.documents.map(d => `• ${d}`),
    order.files?.length ? `Já recebemos ${order.files.length === 1 ? '1 arquivo' : `${order.files.length} arquivos`} pelo site. Se faltar algum item da lista, responda a este e-mail com ele.` :
      'Responda a este e-mail com os arquivos.'];
  const terms = ['Condições aceitas:', '', order.terms.text, '', s.legalName, `CNPJ ${s.registration}`];
  const messages = {
    requested: { subject: `Recebemos sua solicitação: ${q.offerName}`, text: ['Recebemos sua solicitação. Nada foi cobrado.', '', ...facts, '',
      'O que acontece agora: conferimos o pedido e respondemos em até um dia útil. Se pudermos assumir, você recebe aqui o link de pagamento.', '', ...list, '', contact, '', ...terms] },
    declined: { subject: 'Resposta à sua solicitação', text: ['Conferimos sua solicitação e não podemos assumir este caso. Nada foi cobrado.', '', ...facts, '', contact] },
    'payment-link': order.balanceOf ?
      { subject: `Saldo de ${money(q.amountCents)}: ${q.offerName}`, text: [`O serviço chegou à entrega. O saldo combinado é de ${money(q.amountCents)}.`, '', 'Pague por este link do Mercado Pago:', order.checkoutUrl, '', ...facts, '', contact] } :
      { subject: `Pedido aceito: ${q.offerName}`, text: ['Podemos assumir o seu caso.', '',
        `Valor a pagar agora: ${money(q.amountCents)}${q.extraCents ? `, com ${money(q.extraCents)} de deslocamento combinado` : ''}`,
        'Pague por este link do Mercado Pago:', order.checkoutUrl, '', ...facts, '', ...list, '', contact] },
    paid: order.balanceOf ?
      { subject: `Saldo recebido: ${q.offerName}`, text: [`Recebemos o saldo de ${money(q.amountCents)}. Obrigado.`, '', `Serviço: ${q.offerName}`, `Pedido: ${order.id}`, '', contact] } :
      { subject: `Pagamento confirmado: ${q.offerName}`, text: [`Seu pagamento de ${money(q.amountCents)} foi confirmado.`, '', ...facts, '', ...list, '',
        'O que acontece agora: conferimos os arquivos em até um dia útil e confirmamos por escrito o início do prazo.', '', contact, '', ...terms] }
  };
  const m = messages[kind];
  return { subject: `${prefix}${m.subject} · pedido ${ref}`, text: [buyerName(order), '', ...m.text].join('\n') };
}

function composeProjectBuyer(order) {
  const { name } = describe(order), s = order.supplier;
  return { subject: `${isTest(order) ? '[TESTE] ' : ''}Pagamento confirmado: projetos residenciais · pedido ${order.id.slice(0, 8)}`,
    text: [buyerName(order), '', `Seu pagamento de ${money(order.quote.amountCents)} foi confirmado.`, `Serviço: ${name}`,
      ...projectItems(order), `Pedido: ${order.id}`, '',
      'O que acontece agora: em até dois dias úteis você recebe a lista de documentos do seu projeto. O prazo contratado começa quando eles estiverem completos.', '',
      ...(order.firstContract ? ['Aprove a prévia ou receba 100% de volta: enviamos a prévia do lançamento dos projetos complementares antes do detalhamento. Você tem 3 dias úteis após recebê-la para pedir a devolução integral do valor desses projetos. Isso se soma ao direito legal de 7 dias.', ''] : []),
      'Dúvidas? Responda a este e-mail ou chame no WhatsApp (48) 98834-4559, informando o número do pedido.', '',
      'Condições aceitas na compra:', '', order.terms.text, '', s.legalName, `CNPJ ${s.registration}`].join('\n') };
}

function composeBuyer(order, kind = 'paid') {
  if (order.product === 'offers') return composeOfferBuyer(order, kind);
  if (order.product !== 'valuation') return composeProjectBuyer(order);
  const { name } = describe(order);
  const s = order.supplier;
  return { subject: `Pagamento confirmado: envie os documentos do laudo · pedido ${order.id.slice(0, 8)}`,
    text: [`Olá, ${order.customer.name}.`, '', `Seu pagamento de ${money(order.quote.amountCents)} foi confirmado.`,
      `Serviço: ${name}`, `Pedido: ${order.id}`, '', 'Para iniciar o laudo, envie:',
      ...order.documents.map(d => `• ${d}`), '',
      'Responda a este e-mail com os arquivos ou envie pelo WhatsApp (48) 98834-4559, informando o número do pedido.',
      'Conferimos cada envio em até um dia útil e confirmamos por escrito o início do prazo.', '',
      'Condições aceitas na compra:', '', order.terms.text, '', s.legalName, `CNPJ ${s.registration}`].join('\n') };
}

function createServiceAlerts({ env = process.env, fetchImpl = globalThis.fetch, clock = Date.now,
  onIncident = () => {}, links = null } = {}) {
  const channels = () => alertChannels(env);
  async function send(order, { kind, channel }) {
    const m = compose(order, kind, links);
    const resend = payload => fetchImpl('https://api.resend.com/emails', { method: 'POST', redirect: 'error',
      signal: AbortSignal.timeout(8000), headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`,
        'Content-Type': 'application/json', 'Idempotency-Key': `service-alert/${order.id}/${kind}/${channel}` },
      body: JSON.stringify({ from: env.LEAD_FROM_EMAIL, ...payload }) });
    const response = channel === 'buyer' ?
      await resend({ to: [order.customer.email], reply_to: order.supplier.email, ...composeBuyer(order, kind) }) : channel === 'email' ?
      await resend({ to: leadNotifyRecipients(env), reply_to: m.replyTo,
        subject: `${m.title} · pedido ${order.id.slice(0, 8)}`, text: m.text }) :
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
  const pending = order => { const active = channels();
    return dueAlerts(order, clock(), active.length ? active : ['email']).length > 0; };
  return { channels, deliver, pending };
}

module.exports = { createServiceAlerts, alertChannels, dueAlerts, compose, composeBuyer, describe, money, retryDelay, REMINDER_MS };
