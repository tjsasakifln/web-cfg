'use strict';

const { createMercadoPago, isDefinitiveOrderRejection } = require('../tools-commerce/mercado-pago.cjs');
const { CommerceError, check, UUID, TOKEN, sha, sameSecret, safeText, termsFor, loadServiceConfig } = require('./service-policy.cjs');
const { PRODUCTS, productId } = require('./service-products.cjs');
const { createServiceLedger, publicServiceOrder, providerIdValid } = require('./service-ledger.cjs');
const { createServiceAlerts } = require('./service-alerts.cjs');
const { createServiceFiles } = require('./service-files.cjs');
const { createServiceLinks } = require('./service-links.cjs');

const HEADERS = { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'private, no-store',
  'X-Content-Type-Options': 'nosniff', 'X-Robots-Tag': 'noindex, nofollow', 'Referrer-Policy': 'no-referrer' };
const reply = (statusCode, value) => ({ statusCode, headers: HEADERS, body: JSON.stringify(value) });
const header = (event, name) => Object.entries(event.headers || {}).find(([key]) => key.toLowerCase() === name)?.[1];
const UNAVAILABLE = 'O pagamento online está temporariamente indisponível. A simulação continua disponível e você pode falar com a CONFENGE para contratar.';

function body(event, keys = null, max = 16_384) {
  check(!event.isBase64Encoded && typeof event.body === 'string' && Buffer.byteLength(event.body) <= max,
    'INVALID_REQUEST', 400);
  check(/^application\/json(?:;|$)/i.test(header(event, 'content-type') || ''), 'INVALID_CONTENT_TYPE', 415);
  let value; try { value = JSON.parse(event.body); } catch { check(false, 'INVALID_REQUEST', 400); }
  check(value && typeof value === 'object' && !Array.isArray(value) && (!keys || Object.keys(value).every(k => keys.includes(k))),
    'INVALID_REQUEST', 400);
  return value;
}

function createServiceHttp({ env = process.env, config: injected, offerLoader = product => PRODUCTS[product].policy.readOffer(),
  providerFactory = createMercadoPago, ledgerFactory = createServiceLedger, clock = Date.now,
  alertsFactory = createServiceAlerts, onIncident = code => console.error(`project_service:${code}`) } = {}) {
  const config = () => injected || loadServiceConfig(env);
  let deps;
  const volatileLimits = new Map();
  function throttle(event, kind) {
    const ip = event.requestContext?.identity?.sourceIp || header(event, 'client-ip') || 'unknown';
    const key = `${sha(ip)}:${kind}`;
    let entry = volatileLimits.get(key);
    if (!entry || clock() - entry.at >= 60_000) {
      if (volatileLimits.size >= 5000) volatileLimits.delete(volatileLimits.keys().next().value);
      volatileLimits.set(key, entry = { count: 0, at: clock() });
    }
    check(++entry.count <= ({ checkout: 15, file: 400 }[kind] || 60), 'TOO_MANY_REQUESTS', 429);
    return ip;
  }
  function dependencies(cfg) {
    check(cfg.mode !== 'off' && cfg.configured, 'PAYMENT_UNAVAILABLE', 503);
    deps ||= { ledger: ledgerFactory({ storageRoot: cfg.storageRoot, mode: cfg.mode, clock }),
      provider: providerFactory({ accessToken: cfg.accessToken, webhookSecret: cfg.webhookSecret,
        sellerId: cfg.sellerId, mode: cfg.mode, sandboxPayerEmail: cfg.sandboxPayerEmail }),
      links: createServiceLinks({ secret: cfg.webhookSecret }), files: createServiceFiles({ storageRoot: cfg.storageRoot, mode: cfg.mode, clock }),
      alerts: null };
    if (cfg.mode === 'live') deps.alerts ||= alertsFactory({ env, clock, onIncident, links: deps.links });
    return deps;
  }
  function failure(error) {
    if (error instanceof CommerceError) return reply(error.status, { error: error.message,
      ...(error.status === 503 ? { message: UNAVAILABLE } : {}) });
    onIncident('PAYMENT_UNAVAILABLE');
    return reply(503, { error: 'PAYMENT_UNAVAILABLE', message: UNAVAILABLE });
  }
  // Never awaited by a payment response: the minute sweep retries what fails.
  function alertOrder(dep, order) {
    if (!order || !dep.alerts || !dep.alerts.pending(order)) return Promise.resolve(null);
    return dep.alerts.deliver(dep.ledger, order.id).catch(() => { onIncident('SALE_ALERT_FAILED'); return null; });
  }
  async function sweep() {
    const cfg = config();
    if (cfg.mode !== 'live' || !cfg.configured) return { skipped: true };
    const dep = dependencies(cfg);
    const stale = dep.ledger.claimStale();
    let failed = 0;
    for (const order of stale) {
      try { await refresh(dep, order); } catch { failed++; onIncident('SERVICE_SWEEP_RECONCILE_FAILED'); }
    }
    for (const { value } of dep.ledger.orders.list()) await alertOrder(dep, value);
    for (const id of dep.ledger.expiredFiles()) {
      try { dep.files.remove(id); dep.ledger.filesRemoved(id); } catch { onIncident('SERVICE_FILES_EXPIRY_FAILED'); }
    }
    return { reconciled: stale.length - failed, failed };
  }
  async function reconcile(dep, providerId) {
    check(providerIdValid(providerId), 'PAYMENT_MISMATCH', 422);
    await dep.provider.verifySellerEnvironment();
    const fact = await dep.provider.getOrder(providerId);
    check(fact.providerId === providerId, 'PAYMENT_MISMATCH', 422);
    const order = dep.ledger.observe(fact);
    void alertOrder(dep, order);
    return order;
  }
  async function refresh(dep, order) {
    const providerId = order.providerId || await dep.provider.findOrderId({ reference: order.id, createdAt: order.checkoutAt || order.createdAt });
    if (!providerId) return dep.ledger.uncertain(order.id);
    const next = await reconcile(dep, providerId);
    check(next?.id === order.id, 'PAYMENT_MISMATCH', 422);
    return next;
  }
  function observeSharedWebhook(fact, sourceConfig) {
    const cfg = config();
    // Internal handoff only: the tools webhook has verified its signature,
    // seller and GET response, and found no corresponding tools order. Exact
    // credentials bind that fact to this same application and environment;
    // another seller, token or webhook secret must use its own callback.
    if (fact?.paymentFlow !== 'checkout' || !cfg.configured || !['live', 'sandbox'].includes(cfg.mode) || !sourceConfig ||
        sourceConfig.mode !== cfg.mode || sourceConfig.sellerId !== cfg.sellerId ||
        !['accessToken', 'webhookSecret'].every(key =>
          typeof sourceConfig[key] === 'string' && sourceConfig[key].length > 0 &&
          typeof cfg[key] === 'string' && cfg[key].length > 0 &&
          sameSecret(sha(sourceConfig[key]), sha(cfg[key])))) return null;
    // Pausing new purchases must not stop payment/reversal reconciliation.
    // Reuse the verified fact; do not fetch the provider's order a second time.
    const dep = dependencies(cfg);
    const order = dep.ledger.observe(fact);
    void alertOrder(dep, order);
    return order;
  }
  function requireOrigin(event, cfg) {
    const origin = header(event, 'origin');
    // Quotes remain available without payment credentials, but requests must
    // originate on the canonical site (or the explicitly configured sandbox).
    check(origin === (cfg.origin || 'https://confenge.com.br'), 'ORIGIN_FORBIDDEN', 403);
  }

  async function api(event) {
    try {
      const q = event.queryStringParameters || {};
      check((event.multiValueQueryStringParameters?.op || []).length <= 1 &&
        (event.multiValueQueryStringParameters?.id || []).length <= 1, 'INVALID_REQUEST', 400);
      const methods = { 'service-config': 'GET', 'service-quote': 'POST', 'service-checkout': 'POST',
        'service-status': 'GET', 'service-support': 'POST', 'service-file': 'POST',
        'service-file-download': 'GET', 'service-decision': 'POST' };
      check(Object.hasOwn(methods, q.op), 'NOT_FOUND', 404);
      check(event.httpMethod === methods[q.op], 'METHOD_NOT_ALLOWED', 405);
      // The product comes from the query of read-only calls and from the body of
      // purchases; anything unknown is refused before an offer is loaded.
      if (['service-status', 'service-support', 'service-file'].includes(q.op)) return await ownedOrder(event, q);
      if (q.op === 'service-file-download') return download(event, q);
      if (q.op === 'service-decision') return await decision(event);
      const input = event.httpMethod === 'POST' ? body(event) : null;
      const productName = productId(input ? input.product : q.product);
      check(productName, 'INVALID_REQUEST', 422);
      const product = PRODUCTS[productName], { policy } = product;
      const offer = offerLoader(productName);
      if (q.op === 'service-config') {
        throttle(event, 'config');
        let ready = false;
        try {
          const cfg = config();
          if (cfg.mode !== 'off' && cfg.configured && cfg.purchasesEnabled && safeText(offer.supplier.address, 20, 500)) {
            const dep = dependencies(cfg);
            await dep.provider.verifySellerEnvironment();
            // Verify persistence before advertising an available checkout.
            dep.ledger.probe();
            ready = true;
          }
        } catch { onIncident('CHECKOUT_READINESS_FAILED'); }
        return reply(200, { enabled: true, purchasesEnabled: ready, pricing: policy.publicPricing(offer), ...(offer.terms ? { terms: termsFor(offer) } : {}),
          supplier: offer.supplier, ...(offer.scope ? { scope: offer.scope } : {}), ...(offer.documents ? { documents: offer.documents } : {}),
          contactUrl: product.contactUrl,
          ...(!ready ? { message: UNAVAILABLE } : {}) });
      }
      const cfg = config();
      requireOrigin(event, cfg);
      if (q.op === 'service-quote') {
        throttle(event, 'quote');
        check(Object.keys(input).every(k => policy.SELECTION_KEYS.includes(k)), 'INVALID_REQUEST', 400);
        return reply(200, policy.quote(input, offer, clock()));
      }
      const dep = dependencies(cfg);
      const ip = throttle(event, 'checkout');
      check(Object.keys(input).every(k => policy.CHECKOUT_KEYS.includes(k)), 'INVALID_REQUEST', 400);
      {
        const normalized = policy.normalizeCheckout(input);
        const existing = dep.ledger.previous(normalized);
        if (existing) return reply(existing.status === 'creating' ? 202 : 200, publicServiceOrder(existing));
        check(cfg.purchasesEnabled, 'PURCHASES_PAUSED', 503);
        check(safeText(offer.supplier.address, 20, 500), 'PAYMENT_UNAVAILABLE', 503);
        const selection = policy.quote(normalized.input, offer, clock());
        check(normalized.input.pricingVersion === selection.pricingVersion &&
          normalized.input.termsVersion === selection.termsVersion && normalized.input.termsHash === selection.termsHash &&
          normalized.input.quoteHash === selection.quoteHash,
        'QUOTE_CHANGED', 409);
        // The first-contract price needs the document that is used only once and
        // the buyer's own statement; neither is asked for at the regular price.
        if (selection.firstContract) {
          check(normalized.input.document, 'DOCUMENT_INVALID', 422);
          check(normalized.input.firstContractDeclaration === true, 'DECLARATION_REQUIRED', 422);
        }
        if (selection.mode !== 'request') await dep.provider.verifySellerEnvironment();
        const sold = policy.snapshot ? policy.snapshot(selection, offer) : offer;
        const { created, order } = dep.ledger.start({ ...normalized, quote: selection, offer: sold, ip, product: productName });
        if (created) void alertOrder(dep, order);
        if (!created) return reply(order.status === 'creating' ? 202 : 200, publicServiceOrder(order));
        if (order.status === 'requested') return reply(201, publicServiceOrder(order));
        const { statusCode, order: next } = await openPayment(dep, order);
        return reply(statusCode, publicServiceOrder(next));
      }
    } catch (error) { return failure(error); }
  }

  // Creates the Mercado Pago payment of an order already stored.
  async function openPayment(dep, order) {
    const product = PRODUCTS[order.product || 'projects'];
    try {
      const fact = await dep.provider.createCheckoutOrder({ id: order.id, amountCents: order.quote.amountCents,
        email: order.customer.email, label: product.label(order.quote),
        items: order.quote.items.map(item => ({ title: item.title, amountCents: item.amountCents, quantity: 1 })),
        returnUrl: `https://confenge.com.br${order.route || product.route}?pedido=${order.id}#pedido` });
      check(fact.reference === order.id, 'PAYMENT_MISMATCH', 422);
      return { statusCode: 201, order: dep.ledger.observe(fact, { creation: true }) };
    } catch (error) {
      if (isDefinitiveOrderRejection(error)) {
        onIncident('CHECKOUT_CREATION_REJECTED');
        return { statusCode: 200, order: dep.ledger.rejected(order.id) };
      }
      onIncident('CHECKOUT_CREATION_UNCERTAIN');
      return { statusCode: 202, order: dep.ledger.uncertain(order.id) };
    }
  }

  function download(event, q) {
    const dep = dependencies(config());
    throttle(event, 'status');
    check(UUID.test(q.id || '') && UUID.test(q.file || ''), 'FILE_NOT_FOUND', 404);
    const id = q.id.toLowerCase(), file = q.file.toLowerCase();
    check(dep.links.validFile(id, file, q.key), 'FILE_NOT_FOUND', 404);
    const record = dep.ledger.orders.get(id)?.files?.find(f => f.id === file);
    check(record, 'FILE_NOT_FOUND', 404);
    return { statusCode: 200, isBase64Encoded: true, body: dep.files.read(id, file).toString('base64'),
      headers: { ...HEADERS, 'Content-Type': 'application/octet-stream', 'Content-Security-Policy': "sandbox; default-src 'none'",
        'Content-Disposition': `attachment; filename*=UTF-8''${encodeURIComponent(record.name).replace(/['()*]/g, c => `%${c.charCodeAt(0).toString(16)}`)}` } };
  }

  // Answer of the team to a request, through the signed link in its alert.
  // Reading the link never changes anything; only the button does.
  async function decision(event) {
    const cfg = config();
    requireOrigin(event, cfg);
    const dep = dependencies(cfg);
    throttle(event, 'status');
    const input = body(event, ['orderId', 'key', 'action', 'extraCents']);
    check(UUID.test(input.orderId || '') && ['view', 'approve', 'decline', 'balance'].includes(input.action), 'INVALID_REQUEST', 422);
    const id = input.orderId.toLowerCase();
    check(dep.links.validDecision(id, input.key), 'ORDER_NOT_FOUND', 404);
    let order = dep.ledger.orders.get(id);
    check(order, 'ORDER_NOT_FOUND', 404);
    if (input.action === 'decline') order = dep.ledger.decide(id, 'decline');
    if (input.action === 'approve') {
      check(cfg.purchasesEnabled, 'PURCHASES_PAUSED', 503);
      await dep.provider.verifySellerEnvironment();
      ({ order } = await openPayment(dep, dep.ledger.decide(id, 'approve', input.extraCents)));
    }
    let balance = order.balanceOrderId ? dep.ledger.orders.get(order.balanceOrderId) : null;
    if (input.action === 'balance') {
      check(cfg.purchasesEnabled, 'PURCHASES_PAUSED', 503);
      await dep.provider.verifySellerEnvironment();
      const started = dep.ledger.balance(id);
      balance = started.created ? (await openPayment(dep, started.order)).order : started.order;
      void alertOrder(dep, balance);
    }
    void alertOrder(dep, order);
    return reply(200, { ...publicServiceOrder(order), customer: order.customer, acceptsExtra: Boolean(order.service?.acceptsExtra && !order.decidedAt),
      files: (order.files || []).map(f => ({ name: f.name, size: f.size, url: dep.links.fileUrl(id, f.id) })),
      ...(balance ? { balance: publicServiceOrder(balance) } : {}) });
  }

  async function ownedOrder(event, q) {
      const cfg = config();
      if (event.httpMethod === 'POST') requireOrigin(event, cfg);
      const dep = dependencies(cfg);
      if (q.op !== 'service-file') throttle(event, 'status');
      const match = /^Bearer ([A-Za-z0-9_-]{43})$/.exec(header(event, 'authorization') || '');
      check(match && TOKEN.test(match[1]), 'ORDER_NOT_FOUND', 404);
      const receiptHash = sha(match[1]);
      if (q.op === 'service-file') {
        throttle(event, 'file');
        const input = body(event, ['orderId', 'fileId', 'name', 'size', 'offset', 'data'], 400_000);
        check(UUID.test(input.orderId || ''), 'INVALID_REQUEST', 422);
        const id = input.orderId.toLowerCase(), order = dep.ledger.own(id, receiptHash);
        check(order.product === 'offers' && !order.balanceOf && !['failed', 'declined', 'refunded'].includes(order.status), 'FILES_CLOSED', 409);
        const file = dep.files.append(order, input);
        if (file) dep.ledger.addFile(id, receiptHash, file);
        return reply(file ? 201 : 202, { fileId: input.fileId, complete: Boolean(file) });
      }
      if (q.op === 'service-support') {
        const input = body(event, ['orderId', 'requestId', 'kind', 'message']);
        check(UUID.test(input.orderId || '') && UUID.test(input.requestId || '') &&
          ['support', 'cancellation'].includes(input.kind) && typeof input.message === 'string' &&
          input.message.length <= 2000 && (input.kind === 'cancellation' || input.message.trim().length > 0) &&
          !/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/.test(input.message), 'INVALID_REQUEST', 422);
        const result = dep.ledger.support(input.orderId.toLowerCase(), receiptHash,
          { ...input, requestId: input.requestId.toLowerCase(), message: input.message.trim() });
        void alertOrder(dep, dep.ledger.orders.get(input.orderId.toLowerCase()));
        return reply(result.created ? 201 : 200, result.receipt);
      }
      check(UUID.test(q.id || ''), 'ORDER_NOT_FOUND', 404);
      const { order, poll } = dep.ledger.shouldPoll(q.id.toLowerCase(), receiptHash);
      if (!poll) return reply(200, publicServiceOrder(order));
      // A provider outage must not hide from a buyer an order already stored.
      try { return reply(200, publicServiceOrder(await refresh(dep, order))); }
      catch { onIncident('SERVICE_STATUS_REFRESH_FAILED'); return reply(200, publicServiceOrder(dep.ledger.orders.get(order.id))); }
  }

  async function webhook(event) {
    try {
      const cfg = config();
      check(event.httpMethod === 'POST', 'METHOD_NOT_ALLOWED', 405);
      check(!event.isBase64Encoded && Buffer.byteLength(event.body || '') <= 65_536 &&
        (event.multiValueQueryStringParameters?.['data.id'] || []).length <= 1, 'INVALID_WEBHOOK', 400);
      const dep = dependencies(cfg);
      let providerId;
      try { ({ providerId } = dep.provider.parseWebhook({ headers: event.headers, query: event.queryStringParameters || {} })); }
      catch { check(false, 'INVALID_WEBHOOK', 401); }
      const order = await reconcile(dep, providerId);
      return reply(200, { received: true, matched: Boolean(order) });
    } catch (error) { return failure(error); }
  }
  return { api, webhook, config, dependencies, reconcile, observeSharedWebhook, sweep };
}

module.exports = { createServiceHttp, projectServiceHttp: createServiceHttp() };
