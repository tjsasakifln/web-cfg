'use strict';

const { HostFileBackend, canonicalJson } = require('../../netlify/functions/lib/host-file-store.cjs');
const { randomUUID } = require('node:crypto');
const { check, sha, sameSecret, termsFor, isComplementary } = require('./service-policy.cjs');
const { PRODUCTS } = require('./service-products.cjs');

const providerIdValid = id => typeof id === 'string' && /^ORD[A-Z0-9]{8,70}$/.test(id);
const clone = value => JSON.parse(JSON.stringify(value));
function offerMessage(order) {
  return { requested: 'Solicitação recebida. Nada foi cobrado. Conferimos o pedido e respondemos por e-mail em até um dia útil.',
    declined: 'Conferimos o pedido e não podemos assumir este caso. Nada foi cobrado. Se quiser conversar sobre outro caminho, fale com a gente.',
    paid: order.balanceOf ? 'Pagamento do saldo confirmado. Obrigado.' :
      'Pagamento confirmado. Conferimos os arquivos em até um dia útil e confirmamos por e-mail o início do prazo.' }[order.status];
}
function publicOffer(order) {
  const q = order.quote;
  return { product: 'offers', offer: q.offer, offerName: q.offerName, optionLabel: q.optionLabel, answerLabel: q.answerLabel || '',
    mode: q.mode, deadlineLabel: q.deadlineLabel, startsAfter: q.startsAfter, totalCents: q.totalCents, balanceCents: q.balanceCents,
    documents: order.documents, next: order.service.next, files: (order.files || []).map(({ id, name, size }) => ({ id, name, size })) };
}
function publicServiceOrder(order) {
  return { id: order.id, status: order.status, items: order.quote.items, amountCents: order.quote.amountCents,
    currency: 'BRL', ...(order.product === 'offers' ? publicOffer(order) : order.product === 'valuation' ? { product: order.product, delivery: order.quote.delivery,
      deliveryLabel: order.quote.deliveryLabel, propertyLabel: order.quote.propertyLabel, purposeLabel: order.quote.purposeLabel } :
      { areaM2: order.quote.areaM2, deadlineDays: order.quote.deadlineDays, ...(order.firstContract ? { firstContract: true } : {}) }),
    createdAt: order.createdAt, paidAt: order.paidAt || null, refundedAt: order.refundedAt || null,
    pricingVersion: order.quote.pricingVersion, termsVersion: order.terms.version, termsHash: order.terms.sha256,
    quoteHash: order.quote.quoteHash,
    terms: order.terms, requests: order.requests || [],
    ...(order.status === 'pending' && !order.hold && order.checkoutUrl ? { checkoutUrl: order.checkoutUrl } : {}),
    message: order.product === 'offers' && offerMessage(order) || (order.status === 'paid' && order.product === 'valuation' ? 'Pagamento confirmado. Envie agora os documentos da lista para iniciar o laudo.' : order.status === 'paid' ? 'Pagamento confirmado. A equipe confere os dados e informa os documentos necessários para iniciar o prazo contratado.' :
      order.status === 'refunded' ? 'Devolução integral confirmada pelo Mercado Pago.' :
        order.status === 'review' || order.status === 'creating' ? 'Estamos conferindo este pedido. Consulte novamente antes de tentar outra compra.' :
          order.status === 'failed' ? 'Esta tentativa não foi concluída. Você pode tentar contratar novamente.' :
            'Pedido registrado. O pagamento ainda precisa ser confirmado pelo Mercado Pago.') };
}

function paymentLink(value) {
  let url; try { url = new URL(value); } catch {}
  check(url && url.protocol === 'https:' && url.host === 'www.mercadopago.com.br' &&
    url.pathname.startsWith('/checkout/') && !url.username && !url.password, 'PAYMENT_MISMATCH', 422);
  return url.href;
}

function createServiceLedger({ storageRoot, mode, clock = Date.now, backend: injected } = {}) {
  const backend = injected || new HostFileBackend(storageRoot);
  const orders = backend.namespace(`project-services-${mode}`);
  const rate = backend.namespace(`project-service-rate-${mode}`);
  const own = (id, receiptHash) => {
    const order = orders.get(id);
    check(order && sameSecret(order.receiptHash, receiptHash), 'ORDER_NOT_FOUND', 404);
    return order;
  };
  function previous({ input, receiptHash, requestHash }) {
    const existing = orders.get(input.requestId);
    if (!existing) return null;
    check(sameSecret(existing.receiptHash, receiptHash), 'ORDER_NOT_FOUND', 404);
    check(existing.requestHash === requestHash, 'REQUEST_CONFLICT', 409);
    return existing;
  }
  // Paid orders of complementary projects. A refund does not give the offer
  // back: it is valid once per document.
  const paidComplementary = exceptId => orders.list().map(row => row.value).filter(o => o.id !== exceptId && o.paidAt &&
    !o.product && o.quote.items.some(item => isComplementary(item.id)));
  const phoneKey = value => String(value || '').replace(/\D/g, '').slice(-8);
  function start({ input, receiptHash, requestHash, quote, offer, ip, product = 'projects' }) {
    return backend.withExclusiveLock(() => {
      const old = previous({ input, receiptHash, requestHash });
      if (old) return { created: false, order: old };
      const now = clock();
      const day = new Date(now).toISOString().slice(0, 10);
      const buckets = [
        { key: `buyer-${sha(input.email)}-${day}`, limit: 5 },
        { key: `origin-${sha(ip || 'unknown')}-${day}`, limit: 30 }
      ];
      for (const b of buckets) check((rate.get(b.key)?.count || 0) < b.limit, 'TOO_MANY_REQUESTS', 429);
      let firstContract = null;
      if (quote.firstContract) {
        const paid = paidComplementary();
        check(!paid.some(o => o.customer.document === input.document), 'FIRST_CONTRACT_USED', 409);
        // Older orders carry no document, so the team checks every claim. The
        // same contact in a paid order is a hint, never an automatic refusal.
        firstContract = { status: 'to_review', declaredAt: now, sameContactOrders: paid.filter(o =>
          o.customer.email === input.email || phoneKey(o.customer.phone) === phoneKey(input.phone)).map(o => o.id) };
      }
      const order = { schema: 'confenge.project-service-order/1', id: input.requestId, receiptHash, requestHash,
        source: 'CONFENGE_WEB', kind: PRODUCTS[product].kind, mode, createdAt: now, updatedAt: now,
        ...(product === 'projects' ? {} : { product }), attribution: clone(offer.attribution || PRODUCTS[product].attribution),
        ...(offer.service ? { service: clone(offer.service), route: offer.route } : {}), announce: true,
        ...(offer.documents ? { documents: clone(offer.documents) } : {}),
        customer: { name: input.name, email: input.email, phone: input.phone, city: input.city, state: input.state,
          reference: input.reference, ...(firstContract ? { document: input.document } : {}) },
        ...(firstContract ? { firstContract } : {}), quote: clone(quote), terms: termsFor(offer), supplier: clone(offer.supplier),
        acceptedTermsAt: now, privacyConsentAt: now, status: quote.mode === 'request' ? 'requested' : 'creating', provider: 'mercado_pago', providerId: null,
        nextPollAt: now + 60_000, requests: [], events: [{ type: quote.mode === 'request' ? 'request_received' : 'checkout_started', at: now }],
        nextAction: offer.nextAction || PRODUCTS[product].nextAction };
      orders._putUnlocked(order.id, order, { onlyIfNew: true });
      for (const b of buckets) rate._putUnlocked(b.key, { count: (rate.get(b.key)?.count || 0) + 1, day });
      // A read-back is part of returning a receipt. A storage failure never
      // falls through to the payment provider or a false "received" response.
      const saved = orders.get(order.id);
      check(saved?.requestHash === requestHash, 'PAYMENT_UNAVAILABLE', 503);
      return { created: true, order: saved };
    });
  }
  function uncertain(id) {
    return backend.withExclusiveLock(() => {
      const old = orders.get(id);
      check(old, 'ORDER_NOT_FOUND', 404);
      if (old.status !== 'creating') return old;
      const next = { ...old, status: 'review', reason: 'creation_uncertain', updatedAt: clock(), nextPollAt: clock() + 10_000,
        events: [...old.events, { type: 'creation_uncertain', at: clock() }] };
      orders._putUnlocked(id, next);
      return next;
    });
  }
  function rejected(id) {
    return backend.withExclusiveLock(() => {
      const old = orders.get(id);
      check(old, 'ORDER_NOT_FOUND', 404);
      // A verified webhook may already have bound or paid this order. A
      // creation refusal can close only a still-unbound creating attempt.
      if (old.status !== 'creating' || old.providerId || old.paidAt) return old;
      const now = clock();
      // A request the team accepted stays open: only its payment link failed.
      const next = { ...old, status: old.decidedAt ? 'requested' : 'failed', reason: 'creation_rejected', updatedAt: now,
        events: [...old.events, { type: 'checkout_creation_rejected', at: now }] };
      orders._putUnlocked(id, next);
      return next;
    });
  }
  function shouldPoll(id, receiptHash) {
    return backend.withExclusiveLock(() => {
      const order = own(id, receiptHash);
      if (order.nextPollAt > clock() || ['refunded', 'requested', 'declined'].includes(order.status) ||
          order.status === 'failed' && order.reason === 'creation_rejected' && !order.providerId) return { order, poll: false };
      const next = { ...order, nextPollAt: clock() + 15_000 };
      orders._putUnlocked(id, next);
      return { order: next, poll: true };
    });
  }
  function observe(fact, { creation = false } = {}) {
    check(providerIdValid(fact?.providerId) && typeof fact.reference === 'string' &&
      Number.isSafeInteger(fact.amountCents) && fact.amountCents > 0 && fact.currency === 'BRL' &&
      fact.paymentFlow === 'checkout' && ['pending', 'paid', 'reversed', 'failed', 'review'].includes(fact.state),
    'PAYMENT_MISMATCH', 422);
    return backend.withExclusiveLock(() => {
      const old = orders.get(fact.reference);
      if (!old) return null;
      check(old.quote.amountCents === fact.amountCents && (!old.providerId || old.providerId === fact.providerId),
        'PAYMENT_MISMATCH', 422);
      // A webhook can finish before the original POST returns. A creation
      // response must never overwrite the state independently fetched by GET.
      // It only supplies the payment link, which the webhook may not carry.
      if (creation && old.providerId) {
        if (old.checkoutUrl || !fact.checkoutUrl) return old;
        const linked = { ...old, checkoutUrl: paymentLink(fact.checkoutUrl) };
        orders._putUnlocked(old.id, linked);
        return linked;
      }
      if (fact.providerUpdatedAt !== undefined) check(Number.isFinite(fact.providerUpdatedAt), 'PAYMENT_MISMATCH', 422);
      const explicitRefund = fact.refundAmountKnown === true && Number.isSafeInteger(fact.refundedAmountCents) &&
        fact.refundedAmountCents >= 0 && fact.refundedAmountCents <= fact.amountCents;
      const indeterminateRefund = fact.refundAmountKnown === false || fact.refundAmountKnown === true && !explicitRefund;
      if (old.providerUpdatedAt && fact.providerUpdatedAt && fact.providerUpdatedAt < old.providerUpdatedAt &&
          fact.state !== 'reversed' && !(fact.refundedAmountCents > 0) && !indeterminateRefund) return old;
      if (old.status === 'refunded') return old;
      const now = clock();
      let status = fact.state === 'reversed' ? 'refunded' : fact.state;
      if (creation && status === 'paid') status = 'pending';
      if (old.paidAt && !['paid', 'refunded'].includes(status)) status = 'review';
      // An absent refund field is not evidence that a previously indeterminate
      // reversal disappeared. Keep the hold until explicit, coherent totals.
      const refundUnresolved = indeterminateRefund || Boolean(old.refundUnresolved) && !explicitRefund;
      if (refundUnresolved) status = 'review';
      const observedRefund = explicitRefund ? fact.refundedAmountCents : old.refundedAmountCents || 0;
      if (observedRefund > 0 && observedRefund < fact.amountCents) status = 'review';
      if (old.refundedAmountCents > observedRefund) status = 'review';
      const fingerprint = sha(canonicalJson({ providerId: fact.providerId, status,
        refundAmountKnown: fact.refundAmountKnown ?? null, refundUnresolved, observedRefund, providerStatus: fact.providerStatus || '' }));
      const changed = old.lastFactHash !== fingerprint;
      let checkoutUrl = old.checkoutUrl;
      if (typeof fact.checkoutUrl === 'string') {
        checkoutUrl = paymentLink(fact.checkoutUrl);
      }
      const next = { ...old, status, hold: status === 'review', refundUnresolved, providerId: fact.providerId, checkoutUrl: checkoutUrl || null,
        lastFactHash: fingerprint, updatedAt: now, nextPollAt: now + 15_000,
        refundedAmountCents: Math.max(old.refundedAmountCents || 0, observedRefund),
        ...(fact.providerUpdatedAt ? { providerUpdatedAt: Math.max(old.providerUpdatedAt || 0, fact.providerUpdatedAt) } : {}),
        ...(status === 'paid' && !old.paidAt ? { paidAt: now } : {}),
        ...(status === 'refunded' && !old.refundedAt ? { refundedAt: now } : {}),
        // Two unpaid attempts may be open with the same document: the second one
        // to be paid is marked, because the payment itself cannot be refused.
        ...(status === 'paid' && !old.paidAt && old.firstContract ? { firstContract: { ...old.firstContract,
          sameDocumentOrders: paidComplementary(old.id).filter(o => o.customer.document === old.customer.document).map(o => o.id) } } : {}),
        events: changed ? [...old.events, { type: `payment_${status}`, at: now, providerId: fact.providerId,
          refundUnresolved, refundedAmountCents: Math.max(old.refundedAmountCents || 0, observedRefund) }].slice(-200) : old.events };
      orders._putUnlocked(old.id, next);
      return next;
    });
  }
  function support(id, receiptHash, { requestId, kind, message }) {
    return backend.withExclusiveLock(() => {
      const order = own(id, receiptHash);
      const existing = order.requests.find(r => r.id === requestId);
      if (existing) {
        check(existing.kind === kind && existing.message === message, 'REQUEST_CONFLICT', 409);
        return { created: false, receipt: { id: existing.id, kind: existing.kind, status: existing.status, createdAt: existing.createdAt } };
      }
      check(order.requests.length < 20, 'TOO_MANY_REQUESTS', 429);
      const request = { id: requestId, kind, message, status: 'received', createdAt: clock() };
      const next = { ...order, requests: [...order.requests, request], updatedAt: clock(),
        events: [...order.events, { type: `request_${kind}`, id: requestId, at: clock() }].slice(-200) };
      orders._putUnlocked(id, next);
      return { created: true, receipt: { id: request.id, kind, status: 'received', createdAt: request.createdAt } };
    });
  }
  function addFile(id, receiptHash, file) {
    return backend.withExclusiveLock(() => {
      const order = own(id, receiptHash);
      if ((order.files || []).some(f => f.id === file.id)) return order;
      const next = { ...order, files: [...(order.files || []), file], updatedAt: clock(),
        events: [...order.events, { type: 'file_received', id: file.id, at: clock() }].slice(-200) };
      orders._putUnlocked(id, next);
      return next;
    });
  }
  // The team answers a request once. Accepting opens the payment of the same
  // order; only an amount announced for travel may be added to the price.
  function decide(id, action, extraCents = 0) {
    return backend.withExclusiveLock(() => {
      const order = orders.get(id);
      check(order, 'ORDER_NOT_FOUND', 404);
      // An accepted request whose payment link never came out can be accepted
      // again: the provider key of the order prevents a second payment.
      const unlinked = action === 'approve' && order.status === 'review' && order.decidedAt && !order.providerId;
      check(order.status === 'requested' || unlinked, 'ALREADY_DECIDED', 409);
      const now = clock();
      let quote = order.quote;
      if (action === 'approve' && extraCents) {
        check(order.service?.acceptsExtra === true && !order.decidedAt && Number.isSafeInteger(extraCents) && extraCents > 0 &&
          extraCents <= 1_000_000 && extraCents % 100 === 0, 'INVALID_REQUEST', 422);
        quote = { ...quote, items: [...quote.items, { id: 'deslocamento', title: 'Deslocamento combinado', amountCents: extraCents }],
          amountCents: quote.amountCents + extraCents, totalCents: quote.totalCents + extraCents, extraCents };
      }
      const next = { ...order, quote, status: action === 'approve' ? 'creating' : 'declined', decidedAt: now, checkoutAt: now,
        updatedAt: now, nextPollAt: now + 60_000,
        events: [...order.events, { type: `request_${action === 'approve' ? 'accepted' : 'declined'}`, at: now }] };
      orders._putUnlocked(id, next);
      return next;
    });
  }
  // Second half of a service paid in two parts: its own order, same buyer.
  function balance(id) {
    return backend.withExclusiveLock(() => {
      const order = orders.get(id);
      check(order, 'ORDER_NOT_FOUND', 404);
      check(order.status === 'paid' && !order.balanceOf && order.quote.balanceCents > 0, 'BALANCE_NOT_AVAILABLE', 409);
      const old = order.balanceOrderId && orders.get(order.balanceOrderId);
      if (old && old.status !== 'failed') return { created: false, order: old };
      const now = clock(), q = order.quote;
      const child = { ...clone(order), id: randomUUID(), balanceOf: order.id, createdAt: now, updatedAt: now, checkoutAt: now,
        status: 'creating', providerId: null, nextPollAt: now + 60_000, requests: [], files: [], alerts: {},
        quote: { ...q, items: [{ id: 'saldo', title: `${q.offerName}: saldo na entrega`, amountCents: q.balanceCents }],
          amountCents: q.balanceCents, balanceCents: 0 },
        events: [{ type: 'balance_started', at: now }] };
      for (const key of ['paidAt', 'refundedAt', 'checkoutUrl', 'lastFactHash', 'providerUpdatedAt', 'refundedAmountCents',
        'refundUnresolved', 'hold', 'sweepAt', 'reason', 'decidedAt']) delete child[key];
      orders._putUnlocked(child.id, child, { onlyIfNew: true });
      orders._putUnlocked(id, { ...order, balanceOrderId: child.id, updatedAt: now });
      return { created: true, order: child };
    });
  }
  // Files of orders that never became work leave the server after 30 days.
  function expiredFiles() {
    const limit = clock() - 30 * 86_400_000;
    return orders.list().map(row => row.value).filter(o => o.files?.length && !o.filesRemovedAt &&
      (o.refundedAt ? o.refundedAt < limit : !o.paidAt && o.status !== 'review' && o.updatedAt < limit)).map(o => o.id);
  }
  function filesRemoved(id) {
    return backend.withExclusiveLock(() => orders._putUnlocked(id, { ...orders.get(id), files: [], filesRemovedAt: clock() }));
  }
  function claimAlerts(id, due, delay) {
    return backend.withExclusiveLock(() => {
      const order = orders.get(id);
      check(order, 'ORDER_NOT_FOUND', 404);
      const claimed = due(order);
      if (!claimed.length) return { order, claimed };
      const alerts = { ...order.alerts };
      for (const { kind, channel } of claimed) {
        const key = `${kind}/${channel}`;
        const attempts = (alerts[key]?.attempts || 0) + 1;
        alerts[key] = { attempts, nextAt: clock() + delay(attempts) };
      }
      const next = { ...order, alerts };
      orders._putUnlocked(id, next);
      return { order: next, claimed };
    });
  }
  function alertSent(id, { kind, channel }) {
    return backend.withExclusiveLock(() => {
      const order = orders.get(id);
      check(order, 'ORDER_NOT_FOUND', 404);
      const key = `${kind}/${channel}`;
      const next = { ...order, alerts: { ...order.alerts, [key]: { attempts: order.alerts?.[key]?.attempts || 1, sentAt: clock() } } };
      orders._putUnlocked(id, next);
      return next;
    });
  }
  // Open orders whose provider state is worth reading again without the buyer's
  // browser: every five minutes in the first two hours, then hourly for three days.
  function claimStale(limit = 5) {
    return backend.withExclusiveLock(() => {
      const now = clock();
      const stale = orders.list().map(row => row.value).filter(o => ['creating', 'pending', 'review'].includes(o.status) &&
        now - (o.checkoutAt || o.createdAt) > 60_000 && now - (o.checkoutAt || o.createdAt) < 3 * 86_400_000 && !(o.sweepAt > now)).slice(0, limit);
      return stale.map(o => {
        const next = { ...o, sweepAt: now + (now - (o.checkoutAt || o.createdAt) < 7_200_000 ? 300_000 : 3_600_000) };
        orders._putUnlocked(o.id, next);
        return next;
      });
    });
  }
  function probe() {
    const probes = backend.namespace('project-service-readiness');
    const key = randomUUID();
    probes.put(key, { at: clock(), kind: 'storage_probe' }, { onlyIfNew: true });
    check(probes.get(key)?.kind === 'storage_probe', 'PAYMENT_UNAVAILABLE', 503);
    probes.delete(key);
    return true;
  }
  return { backend, orders, previous, start, own, shouldPoll, observe, uncertain, rejected, support, probe, claimAlerts, alertSent, claimStale,
    addFile, decide, balance, expiredFiles, filesRemoved };
}

module.exports = { createServiceLedger, publicServiceOrder, providerIdValid };
