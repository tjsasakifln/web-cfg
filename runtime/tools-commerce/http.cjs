const { PACKAGES, TERMS, TOOL, MAX_BODY, UUID, REFERRAL, CommerceError, check, loadConfig } = require('./policy.cjs');
const { createLedger, publicOrder } = require('./ledger.cjs');
const { createFirebase } = require('./firebase.cjs');
const { createMercadoPago } = require('./mercado-pago.cjs');
const { modelaReport } = require('./report.cjs');
const { LOCAL_FORMATS, localArtifact } = require('./exports.cjs');
const { ETP_TOOL, ETP_MAX_BODY, ETP_OPERATIONS, ETP_SMALL_OPERATIONS, etpSettings } = require('./etp-policy.cjs');
const { createEtpService } = require('./etp.cjs');

const { configSubscriptions, publicPlans } = require('./subscription-policy.cjs');
const { createSubscriptions } = require('./subscriptions.cjs');
const { parseSubscriptionWebhook } = require('./subscription-provider.cjs');

const HEADERS = { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'private, no-store',
  'X-Content-Type-Options': 'nosniff', 'X-Robots-Tag': 'noindex, nofollow', 'Referrer-Policy': 'no-referrer' };
const reply = (statusCode, json) => ({ statusCode, headers: HEADERS, body: JSON.stringify(json) });
const only = (body, allowed) => check(body && typeof body === 'object' && !Array.isArray(body) &&
  Object.keys(body).every(k => allowed.includes(k)), 'INVALID_REQUEST', 400);
function header(event, name) {
  return Object.entries(event.headers || {}).find(([key]) => key.toLowerCase() === name)?.[1];
}
function bodyOf(event, limit) {
  check(!event.isBase64Encoded && typeof event.body === 'string', 'INVALID_REQUEST', 400);
  check(Buffer.byteLength(event.body) <= limit, 'PAYLOAD_TOO_LARGE', 413);
  check(/^application\/json(?:;|$)/i.test(header(event, 'content-type') || ''), 'INVALID_CONTENT_TYPE', 415);
  try { return JSON.parse(event.body); } catch { check(false, 'INVALID_REQUEST', 400); }
}
const validId = id => typeof id === 'string' && UUID.test(id);
const validProviderId = id => typeof id === 'string' && /^ORD[A-Za-z0-9]{8,70}$/i.test(id);

function createCommerceHttp({ env = process.env, config: injectedConfig, firebaseFactory = createFirebase,
  providerFactory = createMercadoPago, etpProvider, etpRenderer, clock = Date.now, onIncident = code => console.error(`tool_commerce:${code}`),
  fetchImpl = globalThis.fetch } = {}) {
  let dependencies;
  const usage = new Map();
  const config = () => { const cfg = injectedConfig || loadConfig(env); return { ...cfg, subscriptions: configSubscriptions(env, cfg) }; };
  function throttle(uid, op) {
    const at = clock();
    const key = `${uid}:${op}`;
    let entry = usage.get(key);
    if (!entry || at - entry.since >= 60_000) {
      if (usage.size >= 5000) usage.delete(usage.keys().next().value);
      entry = { since: at, count: 0 }; usage.set(key, entry);
    }
    check(++entry.count <= (op === 'export' || op === 'export-local' ? 20 : 30), 'TOO_MANY_REQUESTS', 429);
  }
  function getDependencies(cfg) {
    if (!dependencies) {
      const firebase = firebaseFactory(cfg);
      dependencies = { ...firebase, ledger: createLedger({ db: firebase.db, mode: cfg.mode, identityKey: cfg.identityKey, clock, experiment: cfg.subscriptions?.experiment, economics: cfg.subscriptions?.economics, requireConsent: Boolean(cfg.subscriptions?.integration || cfg.subscriptions?.experiment || env.TOOLS_COMMERCE_EXPORT_CONSENT === '1') }),
        provider: cfg.accessToken ? providerFactory({ accessToken: cfg.accessToken, webhookSecret: cfg.webhookSecret,
          mode: cfg.mode, sellerId: cfg.sellerId, sandboxPayerEmail: cfg.sandboxPayerEmail }) : null };
      dependencies.etp = createEtpService({ db: firebase.db, cfg, ledger: dependencies.ledger, clock,
        provider: etpProvider, renderer: etpRenderer, notify: onIncident });
      if (cfg.accessToken) dependencies.subscriptions = createSubscriptions({ db: firebase.db, cfg, clock, accountActive: firebase.accountActive, verifySeller: () => dependencies.provider.verifySellerEnvironment() });
    }
    return dependencies;
  }
  function failure(error) {
    if (error instanceof CommerceError) return reply(error.status, { error: error.message });
    onIncident('UNAVAILABLE');
    return reply(503, { error: 'COMMERCE_UNAVAILABLE' });
  }
  function verifyOrigin(event, cfg) {
    if (cfg.mode === 'live') check(header(event, 'origin') === 'https://confenge.com.br', 'ORIGIN_FORBIDDEN', 403);
    else if (cfg.mode === 'emulator') check(/^http:\/\/(?:127\.0\.0\.1|localhost)(?::\d{2,5})?$/.test(header(event, 'origin') || ''), 'ORIGIN_FORBIDDEN', 403);
    else if (env.TOOLS_COMMERCE_SANDBOX_ORIGIN) check(header(event, 'origin') === env.TOOLS_COMMERCE_SANDBOX_ORIGIN, 'ORIGIN_FORBIDDEN', 403);
  }
  async function readPaymentFact(provider, id) {
    check(validProviderId(id), 'INVALID_PROVIDER_ORDER', 422);
    const fact = await provider.getOrder(id);
    check(fact?.providerId?.toLowerCase() === id.toLowerCase() && validId(fact.reference) &&
      Number.isSafeInteger(fact.amountCents) && fact.amountCents > 0 && fact.currency === 'BRL' &&
      ['pending', 'paid', 'reversed', 'failed', 'review'].includes(fact.state), 'PAYMENT_MISMATCH', 422);
    return fact;
  }
  // Operator alert for each live sale or reversal. Without it a paid order
  // waits unseen until someone queries the ledger. Carries the order id,
  // package and amount only (no account or payer data), never delays or fails
  // the payment path, and the Resend idempotency key keeps webhook and polling
  // from sending the same alert twice.
  function alertSale(order) { try { sendSaleAlert(order); } catch { /* alerting never affects payment */ } }
  function sendSaleAlert(order) {
    const key = env.RESEND_API_KEY, to = env.LEAD_NOTIFY_EMAIL, from = env.LEAD_FROM_EMAIL;
    if (!order || !['paid', 'reversed'].includes(order.status) || typeof fetchImpl !== 'function') return;
    if (!key || !to || !from || !validId(order.id)) return;
    const at = order.status === 'paid' ? order.paidAt : order.updatedAt;
    if (!(clock() - at < 30 * 60_000)) return;
    const cfg = config();
    if (cfg.mode !== 'live') return;
    const amount = (Number(order.amountCents) / 100).toFixed(2).replace('.', ',');
    const paid = order.status === 'paid';
    const subject = paid ? `Ferramentas: venda confirmada de R$ ${amount}` : `Ferramentas: pagamento estornado de R$ ${amount}`;
    const text = [paid ? 'Um pagamento de créditos foi confirmado e creditado na carteira.' : 'Um pagamento de créditos foi estornado; o saldo foi retirado da carteira.',
      `Pacote: ${order.packageId || 'não informado'}`, `Meio: ${order.paymentFlow || 'pix'}`, `Valor: R$ ${amount}`, `Pedido: ${order.id}`,
      'Próximo passo: conferir o recebimento no Mercado Pago e registrar a nota fiscal conforme a regra combinada com a contabilidade.'].join('\n');
    void Promise.resolve().then(() => fetchImpl('https://api.resend.com/emails', { method: 'POST', redirect: 'error', signal: AbortSignal.timeout(6000),
      headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json', 'Idempotency-Key': `tools-sale/${order.id}/${order.status}` },
      body: JSON.stringify({ from, to: [to], subject, text }) }))
      .then(response => response?.body?.cancel?.()).catch(() => {});
  }

  async function reconcile({ provider, ledger }, id, options) {
    const order = await ledger.observe(await readPaymentFact(provider, id), options);
    alertSale(order);
    return order;
  }

  async function api(event) {
    try {
      const cfg = config();
      const q = event.queryStringParameters || {};
      const method = event.httpMethod;
      const etp = etpSettings(env, cfg);
      if (q.op === 'config' && method === 'GET') {
        if (cfg.mode === 'off') return reply(200, { enabled: false });
        return reply(200, { enabled: true, firebase: cfg.firebase, ...(cfg.authEmulator ? { authEmulator: cfg.authEmulator } : {}),
          tools: [TOOL, ...(cfg.sharedExportsEnabled ? Object.keys(LOCAL_FORMATS) : []), ...(etp.enabled ? [ETP_TOOL] : [])],
          etpEnabled: etp.enabled,
          exportAuthorization: true, packages: PACKAGES, plans: publicPlans(cfg.subscriptions, PACKAGES), termsVersion: TERMS, termsUrl: '/termos-de-uso/#creditos-ferramentas',
          purchasesEnabled: cfg.purchasesEnabled, exportsPaused: cfg.exportsPaused,
          sharedExportsEnabled: Boolean(cfg.sharedExportsEnabled), checkoutEnabled: Boolean(cfg.checkoutEnabled),
          authProviders: cfg.authProviders || [] });
      }
      if (cfg.mode === 'off') return reply(404, { error: 'FEATURE_DISABLED' });
      const expected = { account: ['GET', 'POST'], orders: ['POST'], order: ['GET'], export: ['POST'], 'export-local': ['POST'], 'export-quote': ['POST'], subscription: ['GET','POST'], 'subscription-cancel': ['POST'], ...Object.fromEntries(ETP_OPERATIONS.map(op => [op, ['POST']])) };
      if (!Object.hasOwn(expected, q.op)) return reply(404, { error: 'NOT_FOUND' });
      check(expected[q.op].includes(method), 'METHOD_NOT_ALLOWED', 405);
      const authHeader = header(event, 'authorization');
      const bearer = typeof authHeader === 'string' && /^Bearer ([A-Za-z0-9._-]{1,8192})$/.exec(authHeader);
      check(bearer, 'AUTH_REQUIRED', 401);
      if (method === 'POST') verifyOrigin(event, cfg);
      const dep = getDependencies(cfg);
      const user = await dep.authenticate(bearer[1]);
      throttle(user.uid, q.op);
      const { ledger, provider } = dep;
      if (ETP_OPERATIONS.includes(q.op)) {
        const output = await dep.etp.handle(q.op, user, bodyOf(event, ETP_SMALL_OPERATIONS.includes(q.op) ? 4096 : ETP_MAX_BODY), etp);
        return reply(output.statusCode, output.body);
      }
      if (q.op === 'account') {
        if (method === 'GET') return reply(200, await ledger.account(user.uid));
        const input = bodyOf(event, 8192);
        only(input, ['referralCode']);
        check(input.referralCode === undefined || typeof input.referralCode === 'string' && REFERRAL.test(input.referralCode), 'INVALID_REFERRAL', 422);
        return reply(200, await ledger.register({ ...user, referralCode: input.referralCode }));
      }
      if (q.op === 'subscription' || q.op === 'subscription-cancel') {
        check(dep.subscriptions, 'FEATURE_DISABLED', 404);
        if (q.op === 'subscription-cancel') return reply(200, await dep.subscriptions.cancel(user));
        if (method === 'GET') return reply(200, await dep.subscriptions.status(user, { refresh: q.refresh === '1' }));
        check(cfg.subscriptions.enabled && cfg.subscriptions.visible, 'PURCHASES_PAUSED', 503);
        const input = bodyOf(event,8192); only(input,['offerId','termsVersion','termsHash','accepted']);
        return reply(201,await dep.subscriptions.start(user,input));
      }
      if (q.op === 'order') {
        check(validId(q.id), 'ORDER_NOT_FOUND', 404);
        const { order, poll } = await ledger.getOrder(user.uid, q.id, Boolean(provider));
        if (poll) {
          const id = order.providerId || await provider.findOrderId({ reference: order.id, createdAt: order.createdAt });
          if (!id) return reply(200, publicOrder(await ledger.markCreationUnknown(order.id)));
          const fresh = await reconcile(dep, id);
          check(fresh?.id === order.id, 'PAYMENT_MISMATCH', 422);
          return reply(200, publicOrder(fresh));
        }
        return reply(200, publicOrder(order));
      }
      if (q.op === 'orders') {
        check(cfg.purchasesEnabled && provider, 'PURCHASES_PAUSED', 503);
        const input = bodyOf(event, 8192);
        only(input, ['packageId', 'requestId', 'termsVersion', 'paymentFlow']);
        check(validId(input.requestId), 'INVALID_REQUEST_ID', 422);
        check(input.paymentFlow === undefined || input.paymentFlow === 'pix' ||
          (input.paymentFlow === 'checkout' && cfg.checkoutEnabled), 'INVALID_PAYMENT_METHOD', 422);
        await provider.verifySellerEnvironment();
        const { created, order } = await ledger.startOrder({ uid: user.uid, ...input });
        if (!created) return reply(200, publicOrder(order));
        const checkout = order.paymentFlow === 'checkout';
        try {
          const details = { id: order.id, amountCents: order.amountCents, email: user.email,
            label: `${order.credits} ${order.credits === 1 ? 'crédito' : 'créditos'} para exportar — CONFENGE` };
          const fact = checkout ? await provider.createCheckoutOrder({ ...details,
            returnUrl: 'https://confenge.com.br/ferramentas/#meus-creditos' }) : await provider.createOrder(details);
          check(validProviderId(fact.providerId) && fact.reference === order.id, 'PAYMENT_MISMATCH', 422);
          return reply(201, publicOrder(await ledger.observe(fact, { creation: true })));
        } catch {
          onIncident(checkout ? 'CHECKOUT_CREATION_REVIEW' : 'PIX_CREATION_REVIEW');
          return reply(202, publicOrder(await ledger.markCreationUnknown(order.id)));
        }
      }
      check(!cfg.exportsPaused, 'EXPORT_PAUSED', 503);
      if(q.op==='export-quote') {
        const input=bodyOf(event,MAX_BODY);
        only(input,['toolId','requestId','payload']);
        check(validId(input.requestId),'INVALID_EXPORT',422);
        check(input.toolId===TOOL||cfg.sharedExportsEnabled,'FEATURE_DISABLED',404);
        check(input.toolId===TOOL||Buffer.byteLength(event.body||'')<=2048,'PAYLOAD_TOO_LARGE',413);
        const artifact=input.toolId===TOOL?modelaReport(input.payload,cfg.identityKey):localArtifact(input.toolId,input.payload,cfg.identityKey);
        return reply(200,await ledger.quoteExport({uid:user.uid,toolId:input.toolId,requestId:input.requestId,digest:artifact.digest,format:input.toolId===TOOL?'json':input.payload.format,bytes:input.toolId===TOOL?Buffer.byteLength(JSON.stringify(input.payload)):input.payload.bytes}));
      }
      if (q.op === 'export-local') {
        check(cfg.sharedExportsEnabled, 'FEATURE_DISABLED', 404);
        const input = bodyOf(event, 2048);
        only(input, ['toolId', 'requestId', 'payload', 'authorization']);
        check(validId(input.requestId), 'INVALID_EXPORT', 422);
        const artifact = localArtifact(input.toolId, input.payload, cfg.identityKey);
        const emission = await ledger.completeExport({
          uid: user.uid, toolId: input.toolId, requestId: input.requestId, digest: artifact.digest, authorization: input.authorization, format:input.payload.format, bytes:input.payload.bytes,
        });
        return reply(200, artifact.receipt(emission));
      }
      const input = bodyOf(event, MAX_BODY);
      only(input, ['toolId', 'requestId', 'payload', 'authorization']);
      check(input.toolId === TOOL && validId(input.requestId), 'INVALID_EXPORT', 422);
      const artifact = modelaReport(input.payload, cfg.identityKey);
      const emission = await ledger.completeExport({ uid: user.uid, toolId: TOOL, requestId: input.requestId, digest: artifact.digest, authorization: input.authorization, format:'json', bytes:Buffer.byteLength(JSON.stringify(input.payload)) });
      return { statusCode: 200, headers: { ...HEADERS, 'Content-Disposition': 'attachment; filename="modela-pro-memoria.json"' },
        body: artifact.render(emission) };
    } catch (error) { return failure(error); }
  }

  async function webhook(event, { onUnmatchedOrder } = {}) {
    try {
      const cfg = config();
      if (cfg.mode === 'off' || !cfg.accessToken || !cfg.webhookSecret) return reply(404, { error: 'FEATURE_DISABLED' });
      check(event.httpMethod === 'POST', 'METHOD_NOT_ALLOWED', 405);
      check(!event.isBase64Encoded && Buffer.byteLength(event.body || '') <= 64 * 1024, 'PAYLOAD_TOO_LARGE', 413);
      const dep = getDependencies(cfg);
      const query = event.queryStringParameters || {};
      check((event.multiValueQueryStringParameters?.['data.id'] || []).length <= 1, 'INVALID_WEBHOOK', 401);
      // Existing Orders notifications retain their original path. Subscription
      // events are independently signature-verified and persisted before processing.
      const subscriptionEvent = !validProviderId(query['data.id'])&&cfg.subscriptions.integration
        ?parseSubscriptionWebhook(event,cfg.webhookSecret):null;
      if (subscriptionEvent && dep.subscriptions) {
        await dep.subscriptions.webhook(subscriptionEvent);
        return reply(200,{received:true});
      }
      let providerId;
      try { ({ providerId } = dep.provider.parseWebhook({ headers: event.headers, query })); }
      catch { check(false, 'INVALID_WEBHOOK', 401); }
      let fact;
      let order;
      try {
        await dep.provider.verifySellerEnvironment();
        fact = await readPaymentFact(dep.provider, providerId);
        order = await dep.ledger.observe(fact);
        alertSale(order);
      }
      catch (error) {
        if (!(error instanceof CommerceError) || error.status >= 500) throw error;
        // Permanent inconsistencies require reconciliation by the operator. Never credit from them.
        onIncident('PAYMENT_RECONCILIATION_MISMATCH');
        return reply(200, { received: true });
      }
      // The shared application can also sell residential services. Only an
      // authenticated GET with no tools order may reach another ledger. Keep
      // its errors outside the tools mismatch acknowledgement, so a failed
      // service write is retried instead of being silently acknowledged.
      if (order === null && typeof onUnmatchedOrder === 'function') await onUnmatchedOrder(fact, cfg);
      return reply(200, { received: true });
    } catch (error) { return failure(error); }
  }
  return { api, webhook, reconcile, config, getDependencies };
}

module.exports = { createCommerceHttp, commerceHttp: createCommerceHttp() };
