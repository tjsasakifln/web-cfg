/* The server owns price, terms and payment state. This page only collects the
   order and its files, keeps the receipt and shows what the server answers. */
const ENDPOINT = '/api/web/project-orders';
const STORE = 'confenge.offers.receipts.v1';
const UUID = /^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/i;
const TOKEN = /^[A-Za-z0-9_-]{43}$/;
const CHUNK = 262144, MAX_FILE = 20 * 1024 * 1024, MAX_FILES = 10;
const TYPES = /\.(pdf|jpe?g|png|webp|heic|dwg|dxf|ifc|rvt|xlsx?|csv|docx?|zip)$/i;
const $ = id => document.getElementById(id);
export const money = cents => new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL', minimumFractionDigits: cents % 100 ? 2 : 0, maximumFractionDigits: 2 }).format(cents / 100).replace(/\u00a0/g, ' ');

export function paymentUrl(value) {
  try {
    const url = new URL(value);
    return url.protocol === 'https:' && url.host === 'www.mercadopago.com.br' && url.pathname.startsWith('/checkout/') &&
      !url.username && !url.password ? url.href : '';
  } catch { return ''; }
}
export const validReceipt = r => Boolean(r && UUID.test(r.id || '') && TOKEN.test(r.token || ''));
export function fileProblem(files, already = 0) {
  if (files.length + already > MAX_FILES) return 'Envie no máximo 10 arquivos. Se precisar, junte tudo em um ZIP.';
  for (const f of files) {
    if (!TYPES.test(f.name)) return `O arquivo ${f.name} não é aceito. Use PDF, imagem, DWG, IFC, Word, Excel ou ZIP.`;
    if (!f.size) return `O arquivo ${f.name} está vazio.`;
    if (f.size > MAX_FILE) return `O arquivo ${f.name} passa de 20 MB. Envie um menor ou mande depois por e-mail.`;
  }
  return files.reduce((sum, f) => sum + f.size, 0) > 3 * MAX_FILE ? 'Os arquivos somam mais de 60 MB. Envie parte deles depois, por e-mail.' : '';
}
export function explain(code) {
  return { INVALID_REQUEST: 'Confira os dados preenchidos e tente novamente.',
    TERMS_REQUIRED: 'Marque que leu e aceita as condições para seguir.',
    QUOTE_CHANGED: 'As condições foram atualizadas. Recarregue a página e confira antes de seguir.',
    TOO_MANY_REQUESTS: 'Muitas tentativas em sequência. Aguarde um minuto e tente de novo.',
    ORDER_NOT_FOUND: 'Este navegador não tem os dados deste pedido. Se você já pagou, não pague de novo: a confirmação chega no seu e-mail.',
    STORAGE_UNAVAILABLE: 'O navegador não permitiu guardar seu pedido. Saia do modo privado ou contrate pelo WhatsApp. Nada foi cobrado.',
    NETWORK: 'A conexão falhou e nada foi cobrado por esta tela. Toque no botão de novo para continuar o mesmo pedido.',
  }[code] || 'A contratação pelo site está indisponível agora. Fale pelo WhatsApp; nada foi cobrado.';
}
// What happens next, in the order and with the deadlines the page promises.
export function nextSteps(order) {
  const start = `O prazo de ${order.deadlineLabel} conta ${order.startsAfter}.`;
  const files = order.files?.length ? 'Conferimos os arquivos em até um dia útil e avisamos por e-mail se faltar algo.' :
    'Envie os documentos da lista por aqui ou respondendo ao e-mail de confirmação. Conferimos em até um dia útil.';
  return { requested: ['Você recebe agora um e-mail com o resumo do pedido.', 'Respondemos em até um dia útil. Se aceitarmos o caso, o link de pagamento chega por e-mail.', start],
    paid: ['Você recebe agora um e-mail com o resumo e a lista de documentos.', files, start, order.next] }[order.status] || [];
}

async function api(op, { body, id, token } = {}) {
  const url = new URL(ENDPOINT, location.origin);
  url.searchParams.set('op', op);
  if (id) url.searchParams.set('id', id);
  if (op === 'service-config') url.searchParams.set('product', 'offers');
  let response, data;
  try {
    response = await fetch(url, { method: body ? 'POST' : 'GET', cache: 'no-store', credentials: 'same-origin',
      signal: AbortSignal.timeout(op === 'service-file' ? 60000 : 25000), body: body ? JSON.stringify(body) : undefined,
      headers: { Accept: 'application/json', ...(body ? { 'Content-Type': 'application/json' } : {}),
        ...(token ? { Authorization: `Bearer ${token}` } : {}) } });
    data = await response.json();
  } catch { throw Object.assign(Error('NETWORK'), { code: 'NETWORK' }); }
  if (!response.ok) throw Object.assign(Error(data.error), { code: data.error });
  return data;
}
function receipts() { try { return JSON.parse(localStorage.getItem(STORE) || '{}') || {}; } catch { return {}; } }
function remember(receipt, offer) {
  try {
    localStorage.setItem(STORE, JSON.stringify({ ...receipts(), [receipt.id]: receipt, [`active:${offer}`]: receipt.id }));
    if (receipts()[receipt.id]?.token !== receipt.token) throw Error();
  } catch { throw Object.assign(Error(), { code: 'STORAGE_UNAVAILABLE' }); }
}
function forgetActive(offer) {
  try { const all = receipts(); delete all[`active:${offer}`]; localStorage.setItem(STORE, JSON.stringify(all)); } catch { /* nothing stored */ }
}
function newReceipt() {
  const bytes = crypto.getRandomValues(new Uint8Array(32));
  return { id: crypto.randomUUID(), token: btoa(String.fromCharCode(...bytes)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '') };
}
const encode = async blob => {
  const bytes = new Uint8Array(await blob.arrayBuffer());
  let text = '';
  for (let i = 0; i < bytes.length; i += 32768) text += String.fromCharCode(...bytes.subarray(i, i + 32768));
  return btoa(text);
};
async function sendFile(file, receipt, progress) {
  file.uploadId ||= crypto.randomUUID();
  for (let offset = 0; offset < file.size; offset += CHUNK) {
    const body = { orderId: receipt.id, fileId: file.uploadId, name: file.name, size: file.size, offset, data: await encode(file.slice(offset, offset + CHUNK)) };
    for (let attempt = 0; ; attempt++) {
      try { await api('service-file', { token: receipt.token, body }); break; } catch (error) {
        if (error.code !== 'NETWORK' || attempt > 2) throw error;
        await new Promise(r => setTimeout(r, 1000 * (attempt + 1)));
      }
    }
    progress(Math.min(1, (offset + CHUNK) / file.size));
  }
}

const form = typeof document === 'undefined' ? null : $('ct-form');
if (form) {
  const offer = form.dataset.offer;
  let config = null, attempt = null, current = null, order = null, polls = 0, timer = 0, busy = false, last = '';
  const pay = $('ct-pay'), note = $('ct-message');
  const say = text => { note.textContent = text; note.hidden = !text; };
  const chosen = () => form.querySelector('[name=option]:checked') || form.querySelector('input[type=hidden][name=option]');
  const answer = () => form.elements.answer?.selectedOptions[0];
  const isRequest = () => chosen().dataset.mode === 'request' || answer()?.dataset.mode === 'request';
  const due = () => Number(chosen().dataset.amount) / (chosen().dataset.payment === 'half' ? 2 : 1);
  function label() {
    pay.textContent = isRequest() ? 'Enviar pedido, sem pagar agora' : `Contratar e pagar ${money(due())}`;
    const text = answer()?.dataset.note || (chosen().dataset.mode === 'request' ? form.dataset.reason : '') ||
      (chosen().dataset.payment === 'half' ? `Preço total de ${money(Number(chosen().dataset.amount))}: metade agora e metade na entrega.` : '');
    $('ct-mode').textContent = text; $('ct-mode').hidden = !text;
  }
  const release = () => { busy = false; pay.disabled = false; label(); };
  const help = text => { const url = new URL($('ct-order-help').href); url.searchParams.set('text', text); $('ct-order-help').href = url.href; };
  function unknown(text, id, retry) {
    form.hidden = true; $('pedido').hidden = false; $('ct-order-state').textContent = text;
    $('ct-order-refresh').hidden = !retry; $('ct-order-new').hidden = retry;
    help(`Olá, CONFENGE. Preciso de ajuda com o meu pedido ${id}.`);
  }
  const list = (node, values) => node.replaceChildren(...values.map(v => Object.assign(document.createElement('li'), { textContent: v })));
  function show(next, focus) {
    order = next; last = order.status;
    $('ct-order-refresh').hidden = false;
    if (['failed', 'declined'].includes(order.status)) { attempt = null; forgetActive(offer); }
    $('pedido').hidden = false; form.hidden = order.status !== 'failed';
    $('ct-order-title').textContent = { paid: 'Contratado. Obrigado!', requested: 'Pedido recebido. Obrigado!' }[order.status] || 'Seu pedido';
    $('ct-order-state').textContent = order.message;
    const facts = [['Serviço', [order.offerName, order.optionLabel].filter(Boolean).join(': ')],
      ['Preço', `${money(order.totalCents)}${order.balanceCents ? `, com ${money(order.amountCents)} agora e ${money(order.balanceCents)} na entrega` : ''}`],
      ['Prazo', `${order.deadlineLabel} ${order.startsAfter}`], ['Número do pedido', order.id]];
    $('ct-order-facts').replaceChildren(...facts.map(([term, value]) => {
      const row = document.createElement('div'), dt = document.createElement('dt'), dd = document.createElement('dd');
      dt.textContent = `${term}:`; dd.textContent = value; row.append(dt, dd); return row;
    }));
    const steps = nextSteps(order); $('ct-order-now').hidden = !steps.length; list($('ct-order-steps'), steps);
    $('ct-order-files').hidden = !['paid', 'requested', 'pending'].includes(order.status);
    list($('ct-order-list'), (order.files || []).map(f => `${f.name}, recebido`));
    help(`Olá, CONFENGE. Fiz um pedido pelo site: ${order.offerName}. Pedido ${order.id}.`);
    const url = paymentUrl(order.checkoutUrl);
    $('ct-order-pay').hidden = !url;
    if (url) $('ct-order-pay').href = url; else $('ct-order-pay').removeAttribute('href');
    $('ct-order-new').hidden = !['paid', 'declined', 'cancelled', 'refunded', 'pending', 'requested'].includes(order.status);
    $('ct-support').hidden = order.status === 'failed';
    if (focus) { $('pedido').scrollIntoView({ block: 'start' }); $('ct-order-title').focus({ preventScroll: true }); }
    clearTimeout(timer);
    if (['pending', 'review', 'creating'].includes(order.status) && ++polls < 20) timer = setTimeout(() => refresh(false), 6000);
  }
  async function refresh(focus) {
    if (!validReceipt(current)) return;
    try { show(await api('service-status', { id: current.id, token: current.token }), focus); } catch (error) {
      if (error.code === 'ORDER_NOT_FOUND') {
        if (!requested) { forgetActive(offer); current = null; attempt = null; $('pedido').hidden = true; form.hidden = false; return; }
        unknown(`${explain(error.code)} Pedido ${current.id}.`, current.id, false); return;
      }
      if (['paid', 'requested'].includes(last)) return;
      unknown(`Não conseguimos consultar seu pedido agora. Se você já pagou, não pague de novo. Toque em “Atualizar situação” em instantes. Pedido ${current.id}.`, current.id, true);
    }
  }
  const query = new URL(location.href).searchParams.get('pedido') || '';
  const requested = UUID.test(query) ? query.toLowerCase() : '';
  const phone = form.elements.phone;
  const checkPhone = () => { const d = phone.value.replace(/\D/g, '').replace(/^0+/, '').replace(/^55(?=\d{10,11}$)/, '');
    phone.setCustomValidity(!phone.value || /^[1-9]\d{9,10}$/.test(d) ? '' : 'Informe o DDD e o número.'); return d; };
  function firstInvalid() {
    checkPhone();
    let first = null;
    for (const field of form.querySelectorAll('input:not([type=hidden]):not([type=file]), select, textarea')) {
      const ok = field.checkValidity() && !(field.required && field.type !== 'checkbox' && !field.value.trim());
      field.setAttribute('aria-invalid', String(!ok));
      if (!ok) first ||= field;
    }
    return first;
  }
  async function upload(files, tell) {
    for (const [i, file] of files.entries())
      await sendFile(file, current, part => tell(`Enviando ${files.length > 1 ? `arquivo ${i + 1} de ${files.length}` : 'o arquivo'}: ${Math.round(part * 100)}%`));
  }

  form.addEventListener('input', event => { event.target.removeAttribute('aria-invalid'); say(''); label(); });
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (busy) return;
    const invalid = firstInvalid(), files = [...$('ct-files').files];
    if (invalid) {
      say(invalid.name === 'acceptedTerms' ? explain('TERMS_REQUIRED') : `${invalid.value ? 'Confira' : 'Preencha'}: ${form.querySelector(`label[for="${invalid.id}"]`)?.firstChild.textContent.trim() || 'a opção'}`);
      invalid.focus(); return;
    }
    const problem = fileProblem(files);
    if (problem) { say(problem); $('ct-files').focus(); return; }
    busy = true; pay.disabled = true; pay.textContent = 'Registrando o pedido...'; say('');
    try {
      config ||= await api('service-config');
      if (!config.purchasesEnabled) { config = null; throw Object.assign(Error(), { code: 'PAYMENT_UNAVAILABLE' }); }
      const data = Object.fromEntries(new FormData(form));
      const selection = { product: 'offers', offer, option: data.option, ...(data.answer ? { answer: data.answer } : {}) };
      const quote = await api('service-quote', { body: selection });
      if (quote.amountCents !== due() || quote.mode !== (isRequest() ? 'request' : 'pay')) throw Object.assign(Error(), { code: 'QUOTE_CHANGED' });
      const base = { ...selection, name: data.name.trim(), email: data.email.trim(), phone: checkPhone(), city: data.city.trim(),
        state: data.state, reference: data.reference.trim(), acceptedTerms: true, consent: true, pricingVersion: quote.pricingVersion,
        termsVersion: quote.termsVersion, termsHash: quote.termsHash, quoteHash: quote.quoteHash };
      const fingerprint = JSON.stringify(base);
      // The same data reuses the same order, so a retry never charges twice.
      if (attempt?.fingerprint !== fingerprint) attempt = { fingerprint, receipt: newReceipt() };
      current = attempt.receipt; remember(current, offer);
      let saved = await api('service-checkout', { body: { ...base, requestId: current.id, receiptToken: current.token } });
      if (saved.status === 'failed') { attempt = null; forgetActive(offer); throw Object.assign(Error(), { code: 'PAYMENT_UNAVAILABLE' }); }
      let lost = false;
      try { await upload(files, text => { pay.textContent = text; }); } catch { lost = true; }
      const url = paymentUrl(saved.checkoutUrl);
      // A file that failed never blocks the order: it can be sent again below.
      if (url && !lost) { last = 'pending'; location.assign(url); return; }
      if (files.length) saved = await api('service-status', { id: current.id, token: current.token }).catch(() => saved);
      polls = 0; show(saved, true);
      if (lost) $('ct-files-state').textContent = 'Seu pedido foi registrado, mas nem todos os arquivos chegaram. Escolha de novo abaixo ou mande por e-mail.';
    } catch (error) { say(explain(error.code)); if (error.code === 'QUOTE_CHANGED') config = null; }
    release();
  });
  $('ct-more').addEventListener('change', async () => {
    const files = [...$('ct-more').files], state = $('ct-files-state');
    const problem = fileProblem(files, order?.files?.length || 0);
    if (!files.length) return;
    if (problem) { state.textContent = problem; return; }
    try {
      await upload(files, text => { state.textContent = text; });
      $('ct-more').value = ''; await refresh(false); state.textContent = 'Arquivos recebidos.';
    } catch { state.textContent = 'O envio falhou. Tente de novo ou mande por e-mail.'; }
  });
  addEventListener('pageshow', event => { if (event.persisted && current) { release(); polls = 0; refresh(true); } });
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible' && current && !['paid', 'requested'].includes(last) && (last || !busy)) { release(); polls = 0; refresh(false); }
  });
  $('ct-order-refresh').addEventListener('click', () => { polls = 0; refresh(false); });
  $('ct-order-new').addEventListener('click', () => {
    clearTimeout(timer); forgetActive(offer); current = null; attempt = null; last = ''; $('pedido').hidden = true; form.hidden = false; $('ct-files').value = '';
    $('contratar').scrollIntoView({ block: 'start' });
  });
  let request = null;
  $('ct-support-form').addEventListener('submit', async event => {
    event.preventDefault();
    const kind = $('ct-support-kind').value, message = $('ct-support-message').value.trim();
    if (kind === 'support' && !message) { $('ct-support-status').textContent = 'Escreva sua mensagem.'; return; }
    if (request?.kind !== kind || request.message !== message) request = { kind, message, requestId: crypto.randomUUID() };
    try {
      const saved = await api('service-support', { token: current.token, body: { ...request, orderId: current.id } });
      $('ct-support-status').textContent = `Mensagem registrada. Protocolo ${saved.id}.`;
    } catch { $('ct-support-status').textContent = 'Não conseguimos registrar agora. Tente de novo ou fale pelo WhatsApp.'; }
  });

  const wanted = new URL(location.href).searchParams.get('opcao');
  const preset = wanted && [...form.querySelectorAll('input[type=radio][name=option]')].find(i => i.value === wanted);
  if (preset) preset.checked = true;
  $('ct-fields').disabled = false; label();
  const saved = receipts();
  current = saved[requested || saved[`active:${offer}`]] || null;
  if (validReceipt(current)) { form.hidden = true; refresh(Boolean(requested)); }
  else if (requested) { unknown(`${explain('ORDER_NOT_FOUND')} Pedido ${requested}.`, requested, false); $('pedido').scrollIntoView({ block: 'start' }); }
}
