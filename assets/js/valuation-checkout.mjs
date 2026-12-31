/* The server owns price, terms and payment state. This page only collects the
   order, keeps the receipt of the buyer and shows what the server answers. */
const ENDPOINT = '/api/web/project-orders';
const STORE = 'confenge.valuation.receipts.v1';
const UUID = /^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/i;
const TOKEN = /^[A-Za-z0-9_-]{43}$/;
const $ = id => document.getElementById(id);
const money = cents => new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(cents / 100);
const form = typeof document === 'undefined' ? null : $('vc-form');

export function paymentUrl(value) {
  try {
    const url = new URL(value);
    return url.protocol === 'https:' && url.host === 'www.mercadopago.com.br' && url.pathname.startsWith('/checkout/') &&
      !url.username && !url.password ? url.href : '';
  } catch { return ''; }
}
export const validReceipt = r => Boolean(r && UUID.test(r.id || '') && TOKEN.test(r.token || ''));
export function explain(code) {
  return { INVALID_REQUEST: 'Confira os dados preenchidos e tente novamente.',
    TERMS_REQUIRED: 'Marque que leu e aceita as condições para seguir.',
    QUOTE_CHANGED: 'As condições foram atualizadas. Recarregue a página e confira antes de pagar.',
    TOO_MANY_REQUESTS: 'Muitas tentativas em sequência. Aguarde um minuto e tente de novo.',
    ORDER_NOT_FOUND: 'Este navegador não tem os dados deste pedido. Se você já pagou, não pague de novo: a confirmação e a lista de documentos chegam no seu e-mail.',
    STORAGE_UNAVAILABLE: 'O navegador não permitiu guardar seu pedido. Saia do modo privado ou compre pelo WhatsApp. Nada foi cobrado.',
    NETWORK: 'A conexão falhou e nada foi cobrado por esta tela. Toque em pagar de novo para continuar o mesmo pedido.',
  }[code] || 'O pagamento online está indisponível agora. Compre pelo WhatsApp; nada foi cobrado.';
}

async function api(op, { body, id, token } = {}) {
  const url = new URL(ENDPOINT, location.origin);
  url.searchParams.set('op', op);
  if (id) url.searchParams.set('id', id);
  if (op === 'service-config') url.searchParams.set('product', 'valuation');
  let response, data;
  try {
    response = await fetch(url, { method: body ? 'POST' : 'GET', cache: 'no-store', credentials: 'same-origin',
      signal: AbortSignal.timeout(25000), body: body ? JSON.stringify(body) : undefined,
      headers: { Accept: 'application/json', ...(body ? { 'Content-Type': 'application/json' } : {}),
        ...(token ? { Authorization: `Bearer ${token}` } : {}) } });
    data = await response.json();
  } catch { throw Object.assign(Error('NETWORK'), { code: 'NETWORK' }); }
  if (!response.ok) throw Object.assign(Error(data.error), { code: data.error });
  return data;
}
function receipts() {
  try { return JSON.parse(localStorage.getItem(STORE) || '{}') || {}; } catch { return {}; }
}
function remember(receipt) {
  try {
    localStorage.setItem(STORE, JSON.stringify({ ...receipts(), [receipt.id]: receipt, active: receipt.id }));
    if (receipts()[receipt.id]?.token !== receipt.token) throw Error();
  } catch { throw Object.assign(Error(), { code: 'STORAGE_UNAVAILABLE' }); }
}
function forgetActive() {
  try { const all = receipts(); delete all.active; localStorage.setItem(STORE, JSON.stringify(all)); } catch { /* nothing stored */ }
}
function newReceipt() {
  const bytes = crypto.getRandomValues(new Uint8Array(32));
  return { id: crypto.randomUUID(), token: btoa(String.fromCharCode(...bytes)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '') };
}

const FAILURE = { PURCHASES_PAUSED: 'unavailable', PAYMENT_UNAVAILABLE: 'unavailable', QUOTE_CHANGED: 'quote_changed',
  TOO_MANY_REQUESTS: 'rate_limited', STORAGE_UNAVAILABLE: 'storage', NETWORK: 'network' };
const observed = new Set();
function observeStep(step, failure) {
  const key = `${step}:${failure || ''}`;
  if (observed.has(key)) return true;
  try {
    if (typeof window.confengeTrack !== 'function') return false;
    window.confengeTrack('valuation_order_step', { step, delivery: form.querySelector('[name=delivery]:checked')?.value || 'unknown',
      ...(failure ? { failure_reason: failure } : {}) });
    observed.add(key);
    return true;
  } catch { return false; /* Measurement never interferes with the purchase. */ }
}
function observePaid(id) {
  const key = `confenge:laudo-pago:${id}`;
  try { if (!localStorage.getItem(key) && observeStep('payment_confirmed')) localStorage.setItem(key, '1'); } catch { /* not measured */ }
}

if (form) {
  let config = null, attempt = null, current = null, polls = 0, timer = 0, busy = false, last = '';
  const pay = $('vc-pay'), note = $('vc-message');
  document.querySelector('[data-open-terms]')?.addEventListener('click', () => { $('condicoes-da-compra').open = true; });
  const say = text => { note.textContent = text; note.hidden = !text; };
  const label = () => { pay.textContent = `Pagar ${form.elements.delivery ? form.querySelector('[name=delivery]:checked').dataset.amount : ''}`; };

  const release = () => { busy = false; pay.disabled = false; label(); };
  const sendWith = text => { const url = new URL($('vc-order-send').href); url.searchParams.set('text', text); return url.href; };
  // While the state of an order is unknown, the page never offers a new payment.
  function unknown(text, id, retry) {
    form.hidden = true; $('pedido').hidden = false; $('vc-order-state').textContent = text;
    $('vc-order-refresh').hidden = !retry; $('vc-order-new').hidden = retry;
    $('vc-order-help').hidden = false;
    $('vc-order-help').href = sendWith(`Olá, CONFENGE. Preciso de ajuda com o meu pedido do laudo de avaliação. Pedido ${id}.`);
  }
  function show(order, focus) {
    if (order.status === 'paid') observePaid(order.id);
    last = order.status; $('vc-order-refresh').hidden = false; $('vc-order-help').hidden = true;
    if (order.status === 'failed') { attempt = null; forgetActive(); }
    $('pedido').hidden = false;
    form.hidden = ['paid', 'pending', 'review', 'creating', 'refunded'].includes(order.status);
    $('vc-order-title').textContent = order.status === 'paid' ? 'Pagamento confirmado' : 'Seu pedido';
    $('vc-order-state').textContent = order.message;
    const facts = [['Serviço', `${order.items[0].title}. ${order.propertyLabel}.`], ['Valor', money(order.amountCents)], ['Número do pedido', order.id]];
    $('vc-order-facts').replaceChildren(...facts.map(([term, value]) => {
      const row = document.createElement('div'), dt = document.createElement('dt'), dd = document.createElement('dd');
      dt.textContent = `${term}:`; dd.textContent = value; row.append(dt, dd); return row;
    }));
    $('vc-order-paid').hidden = order.status !== 'paid';
    $('vc-order-send').href = sendWith(`Olá, CONFENGE. Comprei o laudo de avaliação pelo site e vou enviar os documentos. Pedido ${order.id}.`);
    const url = paymentUrl(order.checkoutUrl);
    $('vc-order-pay').hidden = !url;
    if (url) $('vc-order-pay').href = url; else $('vc-order-pay').removeAttribute('href');
    $('vc-order-new').hidden = !['paid', 'failed', 'cancelled', 'refunded', 'pending'].includes(order.status);
    $('vc-support').hidden = false;
    if (focus) { $('pedido').scrollIntoView({ block: 'start' }); $('vc-order-title').focus({ preventScroll: true }); }
    clearTimeout(timer);
    if (['pending', 'review', 'creating'].includes(order.status) && ++polls < 20) timer = setTimeout(() => refresh(false), 6000);
  }
  async function refresh(focus) {
    if (!validReceipt(current)) return;
    try { show(await api('service-status', { id: current.id, token: current.token }), focus); }
    catch (error) {
      if (error.code === 'ORDER_NOT_FOUND') {
        // The server never accepted this order and the page was not opened for
        // it: clear the leftover and let the visitor buy.
        if (!requested) { forgetActive(); current = null; attempt = null; $('pedido').hidden = true; form.hidden = false; return; }
        unknown(`${explain(error.code)} Pedido ${current.id}.`, current.id, false); return;
      }
      if (last === 'paid') return;
      unknown(`Não conseguimos consultar seu pedido agora. Se você já pagou, não pague de novo. Toque em “Atualizar situação” em instantes. Pedido ${current.id}.`, current.id, true);
    }
  }
  const requested = UUID.test(new URL(location.href).searchParams.get('pedido') || '') ?
    new URL(location.href).searchParams.get('pedido').toLowerCase() : '';
  const phone = form.elements.phone;
  const checkPhone = () => { const d = phone.value.replace(/\D/g, '').replace(/^0+/, '').replace(/^55(?=\d{10,11}$)/, '');
    phone.setCustomValidity(!phone.value || /^[1-9]\d{9,10}$/.test(d) ? '' : 'Informe o DDD e o número.'); return d; };
  function firstInvalid() {
    checkPhone();
    let first = null;
    for (const field of form.querySelectorAll('input, select')) {
      const ok = field.checkValidity();
      field.setAttribute('aria-invalid', String(!ok));
      if (!ok) first ||= field;
    }
    return first;
  }

  form.addEventListener('input', event => { event.target.removeAttribute('aria-invalid'); say(''); label(); observeStep('started'); });
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (busy) return;
    const invalid = firstInvalid();
    if (invalid) {
      say(invalid.name === 'acceptedTerms' ? explain('TERMS_REQUIRED') : `${invalid.value ? 'Confira' : 'Preencha'}: ${form.querySelector(`label[for="${invalid.id}"]`)?.textContent || 'o prazo de entrega'}.`);
      invalid.focus(); return;
    }
    busy = true; pay.disabled = true; pay.textContent = 'Abrindo o pagamento...'; say('');
    try {
      config ||= await api('service-config');
      if (!config.purchasesEnabled) config = null;
      if (!config) throw Object.assign(Error(), { code: 'PAYMENT_UNAVAILABLE' });
      const data = Object.fromEntries(new FormData(form));
      const selection = { product: 'valuation', delivery: data.delivery, propertyType: data.propertyType, purpose: data.purpose };
      const quote = await api('service-quote', { body: selection });
      const shown = form.querySelector('[name=delivery]:checked').dataset.amount.replace(/\D/g, '');
      if (Number(shown) * 100 !== quote.amountCents) throw Object.assign(Error(), { code: 'QUOTE_CHANGED' });
      const base = { ...selection, name: data.name.trim(), email: data.email.trim(), phone: checkPhone(), city: data.city.trim(),
        state: data.state, acceptedTerms: true, consent: true, pricingVersion: quote.pricingVersion,
        termsVersion: quote.termsVersion, termsHash: quote.termsHash, quoteHash: quote.quoteHash };
      const fingerprint = JSON.stringify(base);
      // The same data reuses the same order, so a retry never charges twice.
      if (attempt?.fingerprint !== fingerprint) attempt = { fingerprint, receipt: newReceipt() };
      current = attempt.receipt; remember(current);
      const order = await api('service-checkout', { body: { ...base, requestId: current.id, receiptToken: current.token } });
      observeStep('order_created');
      const url = paymentUrl(order.checkoutUrl);
      if (url) { last = 'pending'; observeStep('payment_opened'); location.assign(url); return; }
      if (order.status === 'failed') { attempt = null; forgetActive(); throw Object.assign(Error(), { code: 'PAYMENT_UNAVAILABLE' }); }
      polls = 0; show(order, true);
    } catch (error) { observeStep('failed', FAILURE[error.code] || 'rejected'); say(explain(error.code)); if (error.code === 'QUOTE_CHANGED') config = null; }
    release();
  });
  // Coming back from Mercado Pago with the browser button restores the page as it was.
  addEventListener('pageshow', event => { if (event.persisted && current) { release(); polls = 0; refresh(true); } });
  // Same return when the payment opened in an app and this page stayed alive.
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible' && current && last !== 'paid' && (last || !busy)) { release(); polls = 0; refresh(false); }
  });
  $('vc-order-refresh').addEventListener('click', () => { polls = 0; refresh(false); });
  $('vc-order-new').addEventListener('click', () => {
    clearTimeout(timer); forgetActive(); current = null; attempt = null; last = ''; $('pedido').hidden = true; form.hidden = false;
    $('comprar').scrollIntoView({ block: 'start' });
  });
  let request = null;
  $('vc-support-form').addEventListener('submit', async event => {
    event.preventDefault();
    const kind = $('vc-support-kind').value, message = $('vc-support-message').value.trim();
    if (kind === 'support' && !message) { $('vc-support-status').textContent = 'Escreva sua mensagem.'; return; }
    if (request?.kind !== kind || request.message !== message) request = { kind, message, requestId: crypto.randomUUID() };
    try {
      const saved = await api('service-support', { token: current.token, body: { ...request, orderId: current.id } });
      $('vc-support-status').textContent = `Solicitação registrada. Protocolo ${saved.id}.`;
    } catch (error) { $('vc-support-status').textContent = 'Não conseguimos registrar agora. Tente de novo ou fale pelo WhatsApp.'; }
  });

  label();
  $('vc-fields').disabled = false;
  const saved = receipts();
  current = saved[requested || saved.active] || null;
  if (validReceipt(current)) { form.hidden = true; refresh(Boolean(requested)); }
  else if (requested) {
    unknown(`${explain('ORDER_NOT_FOUND')} Pedido ${requested}.`, requested, false);
    $('pedido').scrollIntoView({ block: 'start' });
  }
}
