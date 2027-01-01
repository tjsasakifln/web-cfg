/* A browser estimate is never a charge. Every purchase uses a server quote. */
const ENDPOINT = '/api/web/project-orders';
const STORAGE_KEY = 'confenge.project-services.receipts.v1';
const UUID = /^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/i;
const TOKEN = /^[A-Za-z0-9_-]{43}$/;
const money = value => new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(value / 100);
const number = value => new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 2 }).format(value);
const $ = id => document.getElementById(id);
const form = typeof document === 'undefined' ? null : $('rp-service-form');

// A published plan model keeps its discount only with its own area and floors.
export function planModel(pricing, selection) {
  const models = pricing?.planModels?.models;
  const model = selection.modelId && models && Object.hasOwn(models, selection.modelId) ? models[selection.modelId] : null;
  return model && model.areaM2 === selection.areaM2 && model.floors === selection.floors ? model : null;
}

const COMPLEMENTARY = ['estrutura', 'eletrica', 'hidrossanitario'];

/** The offer covers the whole last day in São Paulo. The server clock decides the charge. */
export const firstContractActive = (pricing, now = Date.now()) => Boolean(pricing?.firstContract) && now < Date.parse(pricing.firstContract.endsAt);

/** Discount rounded to the nearest cent, half a cent in favour of the customer. */
const discountOf = (cents, percent) => Math.floor((cents * percent + 50) / 100);

export function estimateProject(pricing, selection, now = Date.now()) {
  const area = Math.round(selection.areaM2 * 100);
  const days = selection.deadlineDays;
  if (!Number.isSafeInteger(area) || Math.abs(selection.areaM2 * 100 - area) > 0.000001 || area < pricing.areaMin * 100 || area > pricing.areaMax * 100 ||
      !Number.isInteger(days) || days < pricing.deadlineMin || days > pricing.deadlineMax) return null;
  const model = planModel(pricing, selection);
  if (selection.modelId && !model) return null;
  const count = selection.disciplines.filter(id => COMPLEMENTARY.includes(id)).length;
  const firstContract = selection.firstContract === true && count > 0 && firstContractActive(pricing, now);
  const firstPercent = firstContract ? pricing.firstContract.percentByCount[count - 1] : 0;
  const modelPercent = model ? pricing.planModels.discountPercent : 0;
  const items = pricing.disciplines.filter(d => selection.disciplines.includes(d.id)).map(d => {
    const band = (d.caps || []).find(c => area > c.aboveM2 * 100 && area <= c.upToM2 * 100);
    const metered = Math.max(d.minCents, Math.floor((area * d.rateCents + 50) / 100));
    const baseAmountCents = band ? Math.min(metered, band.maxCents) : metered;
    const ref = d.deadlineReferenceDays;
    const [up, down] = ref ? days >= ref ? [1, 1] : [(85 * days + 1350) * ref, days * (85 * ref + 1350)] : [85 * days + 1350, 100 * days];
    const listAmountCents = Math.floor((2 * baseAmountCents * up + down) / (2 * down));
    const offered = COMPLEMENTARY.includes(d.id) ? firstPercent : 0;
    const discountPercent = Math.max(offered, modelPercent);
    if (!discountPercent) return { id: d.id, title: d.title, baseAmountCents, amountCents: listAmountCents };
    return { id: d.id, title: d.title, baseAmountCents, listAmountCents, discountPercent,
      discountReason: offered >= modelPercent ? 'first-contract' : 'plan-model', amountCents: listAmountCents - discountOf(listAmountCents, discountPercent) };
  });
  return { items, firstContract, amountCents: items.reduce((total, item) => total + item.amountCents, 0) };
}

/** Same formula for areas outside the table. The server computes it again. */
export function referenceProject(pricing, selection) {
  if (!(selection.areaM2 > 0) || selection.areaM2 > 2000) return null;
  return estimateProject({ ...pricing, areaMin: 0, areaMax: 2000 }, { ...selection, modelId: undefined, firstContract: false });
}

/** What the page sends with a request: choices only, never an amount. */
const CHOICE_FIELD = { 'rp-area': 'quote_area_m2', 'rp-deadline': 'quote_deadline_days', 'rp-floors': 'quote_floors',
  'rp-building-type': 'quote_building_type', 'rp-terrain': 'quote_terrain' };

export function quoteFields(selection) {
  return {
    quote_area_m2: selection.areaM2 > 0 ? String(selection.areaM2) : '',
    quote_deadline_days: String(selection.deadlineDays || ''),
    quote_disciplines: selection.disciplines.join(','),
    quote_floors: [1, 2].includes(selection.floors) ? String(selection.floors) : 'other',
    quote_building_type: selection.buildingType,
    quote_terrain: selection.terrain,
    quote_model_id: selection.modelId || '',
  };
}

/** Selection carried by a link from the price e-mail or another page. */
export function selectionFromUrl(search, pricing) {
  const params = new URLSearchParams(search);
  const area = Number(params.get('area')), days = Number(params.get('prazo'));
  const ids = (params.get('disciplinas') || '').split(',').filter(id => pricing.disciplines.some(d => d.id === id));
  const pick = (key, allowed) => allowed.includes(params.get(key)) ? params.get(key) : '';
  const model = params.get('modelo') || '';
  return {
    area: area >= pricing.areaMin && area <= pricing.areaMax ? area : null,
    days: Number.isInteger(days) && days >= pricing.deadlineMin && days <= pricing.deadlineMax ? days : null,
    disciplines: ids, floors: pick('pavimentos', ['1', '2']), terrain: pick('terreno', ['flat-or-gentle']),
    model: pricing.planModels && Object.hasOwn(pricing.planModels.models, model) ? model : '',
  };
}

export function paymentDestination(value) {
  try {
    const url = new URL(value);
    return url.protocol === 'https:' && url.host === 'www.mercadopago.com.br' && url.pathname.startsWith('/checkout/') &&
      !url.username && !url.password ? url.href : '';
  } catch { return ''; }
}

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function message(node, text) {
  node.textContent = text || '';
  node.hidden = !text;
}

function listItems(node, items) {
  node.replaceChildren();
  for (const item of items) {
    const row = element('li');
    const price = element('strong', money(item.amountCents));
    if (item.listAmountCents > item.amountCents) price.prepend(element('s', money(item.listAmountCents), 'rp-list-price'), ' ');
    row.append(element('span', item.title), price);
    node.append(row);
  }
}

function fact(node, label, value) {
  const row = element('div');
  row.append(element('dt', label), element('dd', value));
  node.append(row);
}

function requestError(code) {
  const error = new Error(code);
  error.code = code;
  return error;
}

async function api(op, { method = 'GET', body, id, token } = {}) {
  const url = new URL(ENDPOINT, location.origin);
  url.searchParams.set('op', op);
  if (id) url.searchParams.set('id', id);
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 25000);
  try {
    const headers = { Accept: 'application/json' };
    if (body) headers['Content-Type'] = 'application/json';
    if (token) headers.Authorization = `Bearer ${token}`;
    const response = await fetch(url, { method, headers, body: body ? JSON.stringify(body) : undefined,
      credentials: 'same-origin', cache: 'no-store', referrerPolicy: 'same-origin', signal: controller.signal });
    const data = await response.json();
    if (!response.ok) throw requestError(typeof data.error === 'string' ? data.error : 'NETWORK_ERROR');
    return data;
  } catch (error) {
    if (error.code) throw error;
    throw requestError('NETWORK_ERROR');
  } finally { clearTimeout(timeout); }
}

function explain(error) {
  const copy = {
    OUTSIDE_SERVICE_SCOPE: 'Este caso precisa de uma proposta específica. Fale com a CONFENGE pelo formulário abaixo; nenhum pagamento foi iniciado.',
    INVALID_REQUEST: 'Confira os dados preenchidos, a área, as disciplinas e o prazo antes de continuar.',
    DOCUMENT_INVALID: 'Confira o CPF ou CNPJ. Ele é necessário para usar a oferta de primeira contratação.',
    DECLARATION_REQUIRED: 'Marque a declaração de primeira contratação para usar o desconto.',
    FIRST_CONTRACT_USED: 'A oferta de primeira contratação já foi usada com este CPF ou CNPJ. O desconto foi retirado. Clique em “Atualizar resumo” para conferir o preço normal.',
    FIRST_CONTRACT_ENDED: 'A oferta de primeira contratação terminou. O total foi atualizado para o preço normal. Revise novamente a contratação.',
    TERMS_REQUIRED: 'Leia as condições e marque os aceites antes de seguir para o pagamento.',
    QUOTE_CHANGED: 'As condições da oferta foram atualizadas. Revise novamente a contratação antes de pagar.',
    REQUEST_CONFLICT: 'Já existe uma tentativa de pedido com estes dados de acesso. Atualize sua situação ou procure o atendimento antes de iniciar outra compra.',
    PURCHASES_PAUSED: 'A contratação online está temporariamente pausada. Seu cálculo continua disponível e o atendimento pode orientar o próximo passo.',
    PAYMENT_UNAVAILABLE: 'O pagamento online está temporariamente indisponível. Seu cálculo continua disponível. Fale com a CONFENGE pelo formulário abaixo.',
    TOO_MANY_REQUESTS: 'Recebemos várias solicitações em sequência. Aguarde um minuto e tente novamente.',
    ORDER_NOT_FOUND: 'Não foi possível localizar o pedido com este arquivo de acesso. Confira o arquivo ou fale com o atendimento. Se acabou de iniciar o pedido, aguarde antes de tentar novamente.',
    STORAGE_UNAVAILABLE: 'Não foi possível guardar o acesso ao pedido nesta aba. Habilite o armazenamento do navegador ou use o atendimento. Nenhum pagamento foi iniciado.',
    NETWORK_ERROR: 'Não foi possível conferir a resposta do servidor. Se você iniciou um pedido, atualize a situação antes de tentar outra compra.',
  };
  return copy[error?.code] || 'Não foi possível concluir esta etapa. Tente novamente ou fale com a CONFENGE pelo atendimento.';
}

// Measurement of the simulator: step and area band only, never what was typed.
export function areaBand(value) {
  const area = Number(value);
  if (!Number.isFinite(area) || area <= 0) return 'none';
  return area <= 100 ? 'up-to-100' : area <= 250 ? '101-250' : area <= 500 ? '251-500' : area <= 1000 ? '501-1000' : 'over-1000';
}

const FAILURE = {
  PURCHASES_PAUSED: 'unavailable', PAYMENT_UNAVAILABLE: 'unavailable', QUOTE_CHANGED: 'quote_changed',
  REQUEST_CONFLICT: 'conflict', TOO_MANY_REQUESTS: 'rate_limited', STORAGE_UNAVAILABLE: 'storage', NETWORK_ERROR: 'network',
};
const observedSteps = new Set();
function observeStep(step, failure) {
  const key = failure ? `${step}:${failure}` : step;
  if (observedSteps.has(key)) return;
  try {
    if (typeof window.confengeTrack !== 'function') return;
    window.confengeTrack('project_order_step', { step, area_band: areaBand($('rp-area').value), ...(failure ? { failure_reason: failure } : {}) });
    observedSteps.add(key);
  } catch { /* Measurement never interferes with the purchase. */ }
}
const observeFailure = error => observeStep('failed', FAILURE[error?.code] || 'rejected');

function readRecords() {
  try {
    const value = JSON.parse(sessionStorage.getItem(STORAGE_KEY) || '{}');
    return value && typeof value === 'object' && !Array.isArray(value) ? value : {};
  } catch { return {}; }
}

function validReceipt(value) {
  return value && typeof value === 'object' && !Array.isArray(value) &&
    Object.hasOwn(value, 'id') && typeof value.id === 'string' && UUID.test(value.id) &&
    Object.hasOwn(value, 'receiptToken') && typeof value.receiptToken === 'string' && TOKEN.test(value.receiptToken);
}

export function receiptFromStore(records, requestedId = '') {
  if (!records || typeof records !== 'object' || Array.isArray(records)) return null;
  const id = typeof requestedId === 'string' && UUID.test(requestedId) ? requestedId.toLowerCase() :
    Object.hasOwn(records, 'active') ? records.active : '';
  if (typeof id !== 'string' || !UUID.test(id) || !Object.hasOwn(records, id)) return null;
  const record = records[id];
  if (!validReceipt(record) || record.id.toLowerCase() !== id.toLowerCase()) return null;
  // Restore only an owned credential, never an inherited receiver or a cached
  // payment claim. The status is independently fetched from the server.
  return { id: record.id.toLowerCase(), receiptToken: record.receiptToken };
}

function saveRecord(record, active = true) {
  if (!validReceipt(record)) throw requestError('STORAGE_UNAVAILABLE');
  try {
    const records = readRecords();
    records[record.id] = record;
    if (active) records.active = record.id;
    const saved = JSON.stringify(records);
    if (saved.length > 500000) throw new Error('Storage full');
    sessionStorage.setItem(STORAGE_KEY, saved);
    const readback = readRecords()[record.id];
    if (readback?.receiptToken !== record.receiptToken) throw new Error('Storage unavailable');
  } catch { throw requestError('STORAGE_UNAVAILABLE'); }
}

function generateReceipt() {
  if (!window.crypto?.getRandomValues || !window.crypto?.randomUUID) throw requestError('STORAGE_UNAVAILABLE');
  const bytes = window.crypto.getRandomValues(new Uint8Array(32));
  const receiptToken = btoa(String.fromCharCode(...bytes)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  return { id: window.crypto.randomUUID(), receiptToken };
}

if (form) {
  let pricing;
  try { pricing = JSON.parse($('rp-pricing').textContent); } catch { pricing = null; }
  let config = null;
  let configRequest = null;
  let proposalContext = '';
  let confirmed = null;
  let confirmedSelection = '';
  let quoteSequence = 0;
  let busy = false;
  let currentRecord = null;
  let currentOrder = null;
  let checkoutAttempt = null;
  let supportAttempt = null;
  let polling = false;
  let importBusy = false;
  let supportBusy = false;
  let orderSequence = 0;

  let firstContractEnded = false;
  let chosenModel = '';
  let chosenModelLabel = '';
  const select = () => {
    const selection = {
      areaM2: Number($('rp-area').value), deadlineDays: Number($('rp-deadline').value),
      disciplines: [...form.querySelectorAll('input[name="disciplines"]:checked')].map(input => input.value),
      floors: Number($('rp-floors').value), buildingType: $('rp-building-type').value, terrain: $('rp-terrain').value,
    };
    if ($('rp-first-contract').checked && !firstContractEnded && firstContractActive(pricing) && selection.disciplines.some(id => COMPLEMENTARY.includes(id))) selection.firstContract = true;
    // Editing area or floors turns the choice into a custom project without the model discount.
    return chosenModel && planModel(pricing, { ...selection, modelId: chosenModel }) ? { ...selection, modelId: chosenModel } : selection;
  };
  const enquiry = $('formulario-contato');
  // Only what the visitor chose goes with the form. The simulator opens with an
  // example (100 m², one storey, architecture): as a choice, it would price the
  // wrong house in the e-mail.
  const chosen = new Set();
  let sharedArea = '';
  function shareSelection(everything = false) {
    if (!enquiry) return;
    const typed = enquiry.querySelector('[name="quote_area_m2"]');
    const selection = select();
    for (const [name, value] of Object.entries(quoteFields(selection))) {
      if (!everything && !chosen.has(name) && name !== 'quote_model_id') continue;
      if (name === 'quote_area_m2') {
        // An area typed in the form itself is newer than the simulator's.
        if (typed && (everything || [sharedArea, ''].includes(typed.value))) { typed.value = value; sharedArea = value; }
        continue;
      }
      let input = enquiry.querySelector(`[name="${name}"]`);
      if (!input) {
        input = Object.assign(document.createElement('input'), { type: 'hidden', name });
        enquiry.append(input);
      }
      input.value = value;
    }
  }
  const sameSelection = () => confirmed && confirmedSelection === JSON.stringify(select());

  function eligibility(selection) {
    if (!pricing) return { kind: 'config', message: 'Clique em revisar para consultar as condições da contratação.' };
    if (!$('rp-area').value.trim() || !Number.isFinite(selection.areaM2)) {
      return { kind: 'input', field: 'rp-area', message: 'Informe a área construída total para continuar.' };
    }
    const conditions = [];
    const areaRange = `${number(pricing.areaMin)} a ${number(pricing.areaMax)} m²`;
    if (selection.areaM2 < pricing.areaMin || selection.areaM2 > pricing.areaMax) conditions.push(`área fora de ${areaRange}`);
    if (![1, 2].includes(selection.floors)) conditions.push('outro número de pavimentos');
    if (selection.buildingType !== 'new-residential') conditions.push('reforma ou outro tipo de obra');
    if (selection.terrain === 'other') conditions.push('terreno inclinado, com contenções ou ainda não definido');
    if (conditions.length) return { kind: 'scope', message: `Sua seleção inclui: ${conditions.join('; ')}. Vamos preparar uma proposta para essas condições. Continue no botão abaixo.` };
    if (!selection.disciplines.length) return { kind: 'input', field: 'rp-arquitetura', message: 'Selecione ao menos uma disciplina para calcular seu projeto.' };
    if (!selection.terrain) return { kind: 'input', field: 'rp-terrain', message: 'Selecione as condições do terreno para revisar a contratação.' };
    if (!$('rp-area').validity.valid) return { kind: 'input', field: 'rp-area', message: `Informe a área com até duas casas decimais, de ${areaRange}.` };
    return null;
  }

  function updateActions() {
    const issue = eligibility(select());
    const needsReview = !sameSelection();
    $('rp-review-button').disabled = busy;
    $('rp-pay-button').disabled = busy || (!needsReview && !config?.purchasesEnabled);
    $('rp-new-order').disabled = busy || polling || importBusy;
    if (!busy) {
      $('rp-review-button').textContent = issue?.kind === 'scope' ? 'Solicitar proposta para meu caso' : 'Revisar minha contratação';
      $('rp-pay-button').textContent = needsReview ? 'Atualizar resumo' : 'Criar pedido para pagar';
    }
  }

  // Regular price, discount and total, always in this order.
  function breakdown(items) {
    const regular = items.reduce((total, item) => total + (item.listAmountCents || item.amountCents), 0);
    const discount = regular - items.reduce((total, item) => total + item.amountCents, 0);
    const first = items.filter(item => item.discountReason === 'first-contract');
    const label = first.length && first.length === items.filter(item => item.discountPercent).length ?
      `Desconto da primeira contratação (${first[0].discountPercent}%)` : 'Descontos';
    return { regular, discount, label };
  }

  function renderOffer(selection, estimate) {
    const count = selection.disciplines.filter(id => COMPLEMENTARY.includes(id)).length;
    const active = !firstContractEnded && firstContractActive(pricing);
    for (const node of document.querySelectorAll('[data-first-contract]')) node.hidden = !active;
    const { regular, discount, label } = breakdown(estimate?.items || []);
    $('rp-breakdown').hidden = !discount;
    $('rp-regular-total').textContent = money(regular);
    $('rp-discount-label').textContent = label;
    $('rp-discount-total').textContent = `− ${money(discount)}`;
    if (!active) return;
    const percent = pricing.firstContract.percentByCount;
    $('rp-first-contract-note').textContent = !count ? 'Inclua o projeto estrutural, elétrico ou hidrossanitário para usar a oferta.' :
      count === percent.length ? `${percent[count - 1]}% de desconto nos três projetos complementares.` :
        `${percent[count - 1]}% de desconto com ${count === 1 ? 'um projeto complementar' : 'dois projetos complementares'}. Com ${count === 1 ? 'dois' : 'três'}, o desconto é de ${percent[count]}%.`;
  }

  function deadlineNote(selection, estimate) {
    if (!estimate?.items.length) return 'O total é a soma das disciplinas escolhidas.';
    const reference = Math.max(...pricing.disciplines.map(d => d.deadlineReferenceDays || 0));
    const architecture = selection.disciplines.includes('arquitetura');
    const longest = architecture ? pricing.deadlineMax : reference;
    const saving = selection.deadlineDays < longest ? estimate.amountCents - estimateProject(pricing, { ...selection, deadlineDays: longest }).amountCents : 0;
    if (saving > 0) return `Com ${longest} dias, este projeto fica ${money(saving)} mais econômico.`;
    return architecture ? 'Você escolheu o menor valor desta faixa de prazo.' : `De ${reference} a ${pricing.deadlineMax} dias, o preço é o mesmo.`;
  }

  function renderEstimate() {
    if (!pricing) { updateActions(); return; }
    const selection = select();
    const issue = eligibility(selection);
    const needsProposal = issue?.kind === 'scope';
    // Each card shows the regular price: the offer depends on how many are chosen.
    const all = estimateProject(pricing, { ...selection, firstContract: false, disciplines: pricing.disciplines.map(d => d.id) });
    const selected = estimateProject(pricing, selection);
    const reference = needsProposal && selection.disciplines.length ? referenceProject(pricing, selection) : null;
    const referenceAll = reference && referenceProject(pricing, { ...selection, disciplines: pricing.disciplines.map(d => d.id) });
    $('rp-deadline-output').textContent = `${selection.deadlineDays} dias`;
    $('rp-deadline').setAttribute('aria-valuetext', `${selection.deadlineDays} dias corridos`);
    $('rp-summary-area').textContent = Number.isFinite(selection.areaM2) ? `${number(selection.areaM2)} m²` : 'Informe a área';
    $('rp-summary-deadline').previousElementSibling.textContent = needsProposal ? 'Prazo desejado' : 'Prazo de elaboração';
    $('rp-summary-deadline').textContent = `${selection.deadlineDays} dias corridos`;
    for (const button of form.querySelectorAll('[data-deadline]')) button.setAttribute('aria-pressed', String(Number(button.dataset.deadline) === selection.deadlineDays));
    for (const node of form.querySelectorAll('[data-discipline-price]')) {
      const item = all?.items.find(item => item.id === node.dataset.disciplinePrice);
      node.textContent = needsProposal ? (reference ? money(referenceAll.items.find(item => item.id === node.dataset.disciplinePrice).amountCents) : 'Sob proposta') : item ? money(item.amountCents) : 'Sob consulta';
    }
    if (needsProposal && !reference) {
      $('rp-summary-items').replaceChildren(...pricing.disciplines.filter(d => selection.disciplines.includes(d.id)).map(d => element('li', d.title)));
    } else listItems($('rp-summary-items'), (reference || selected)?.items || []);
    $('rp-total').previousElementSibling.textContent = needsProposal ? 'Referência, a confirmar' : 'Total das disciplinas';
    $('rp-total').textContent = needsProposal ? reference ? money(reference.amountCents) : 'Sob proposta' : selected && selection.disciplines.length ? money(selected.amountCents) : 'Selecione seu projeto';
    renderOffer(selection, needsProposal ? null : selected);
    $('rp-savings').textContent = needsProposal ? reference ? 'Valor da tabela de casa nova em terreno plano, com a sua área. Não é o preço fechado: a proposta confirma o valor e o prazo do seu caso.' : 'O valor e o prazo serão definidos na proposta para o seu caso.' : deadlineNote(selection, selected);
    const modelNote = $('rp-model-note');
    if (modelNote) {
      const discount = pricing.planModels?.discountPercent;
      modelNote.hidden = !selection.modelId || needsProposal;
      modelNote.textContent = !selection.modelId ? '' : selected?.items.some(item => item.discountReason === 'first-contract') ?
        `${chosenModelLabel}: em cada disciplina vale o maior desconto, o do modelo (${discount}%) ou o da primeira contratação.` :
        `${chosenModelLabel}: ${discount}% de desconto em cada disciplina.`;
    }
    $('rp-included-note').hidden = needsProposal;
    $('rp-payment-availability').hidden = needsProposal;
    message($('rp-eligibility'), issue?.message);
    updateActions();
  }

  function invalidate() {
    // Only a deliberate change is sent; the initial values are examples.
    shareSelection();
    quoteSequence++;
    confirmed = null;
    confirmedSelection = '';
    $('rp-accept-terms').checked = false;
    message($('rp-review-message'), '');
    if (!$('rp-purchase-details').hidden) {
      message($('rp-checkout-message'), 'Você alterou a configuração. Clique em “Atualizar resumo” abaixo para conferir as novas condições antes de pagar.');
      $('rp-confirmed-summary').replaceChildren(element('p', 'Configuração alterada. O resumo precisa ser atualizado.', 'rp-hint'));
    }
    renderEstimate();
  }

  function renderConfirmed(quote) {
    const container = $('rp-confirmed-summary');
    const facts = element('dl', undefined, 'rp-summary-facts');
    fact(facts, 'Área construída', `${number(quote.areaM2)} m²`);
    fact(facts, 'Prazo', `${quote.deadlineDays} dias corridos`);
    const items = element('ul', undefined, 'rp-summary-items');
    listItems(items, quote.items);
    const total = element('p', 'Total ', 'rp-confirmed-total');
    total.append(element('strong', money(quote.amountCents)));
    const split = breakdown(quote.items);
    if (split.discount) {
      fact(facts, 'Preço normal', money(split.regular));
      fact(facts, split.label, `− ${money(split.discount)}`);
    }
    $('rp-first-contract-fields').hidden = !quote.firstContract;
    for (const id of ['rp-customer-document', 'rp-first-contract-declaration']) $(id).required = Boolean(quote.firstContract);
    const guarantee = element('p', 'Aprove a prévia ou receba 100% de volta. Enviamos a prévia do lançamento dos projetos complementares antes do detalhamento, e você tem 3 dias úteis após recebê-la para pedir a devolução integral desses projetos.', 'rp-small');
    const note = element('p', 'Elaboração sob encomenda. Um prazo único para todas as disciplinas. Lista de insumos em até 2 dias úteis após pagamento. Com pagamento confirmado e documentos completos, o prazo começa até o terceiro dia útil; o aviso por escrito registra o início e a data final. Nos prazos de 5 a 14 dias, cada etapa leva até 1 dia útil. Inclui ART ou RRT de projeto e duas rodadas de ajustes. Sem taxas, levantamentos em campo ou aprovação administrativa.', 'rp-small');
    container.replaceChildren(facts, items, total, ...(quote.firstContract ? [guarantee] : []), note);
    $('rp-terms-text').textContent = config.terms.text;
    const supplier = config.supplier;
    if (supplier?.legalName && supplier?.registration) {
      const text = `${supplier.legalName} · CNPJ ${supplier.registration}.${supplier.address ? ` Endereço cadastral e fiscal: ${supplier.address}.` : ''}${supplier.serviceLocation ? ` ${supplier.serviceLocation}` : ''}`;
      for (const node of document.querySelectorAll('[data-project-supplier]')) node.textContent = text;
    }
  }

  function loadConfig() {
    if (configRequest) return configRequest;
    configRequest = (async () => {
      try {
        const result = await api('service-config');
        if (!result.pricing || !Array.isArray(result.pricing.disciplines) || !result.terms?.text || !/^[a-f0-9]{64}$/.test(result.terms.sha256 || '')) throw requestError('PAYMENT_UNAVAILABLE');
        config = result;
        pricing = result.pricing;
        $('rp-payment-availability').textContent = result.purchasesEnabled ?
          'Pagamento pelo Mercado Pago. Confira as condições antes de confirmar.' :
          'Pagamento online temporariamente indisponível. Você pode calcular, revisar o escopo e falar com a CONFENGE.';
      } catch {
        config = null;
        $('rp-payment-availability').textContent = 'Não foi possível conferir o pagamento online. Clique em “Revisar minha contratação” para tentar novamente.';
      }
      renderEstimate();
    })().finally(() => { configRequest = null; });
    return configRequest;
  }

  function requestProposal() {
    observeStep('proposal_requested');
    const selection = select();
    shareSelection(true);
    const option = id => $(id).selectedOptions[0]?.textContent || 'Não informado';
    const context = ['Solicitação de proposta pelo simulador.',
      `Área construída: ${number(selection.areaM2)} m².`, `Pavimentos: ${option('rp-floors')}.`,
      `Tipo de obra: ${option('rp-building-type')}.`, `Terreno: ${option('rp-terrain')}.`,
      `Disciplinas: ${pricing.disciplines.filter(d => selection.disciplines.includes(d.id)).map(d => d.title).join(', ') || 'A definir'}.`,
      `Prazo desejado: ${selection.deadlineDays} dias.`].join('\n');
    const reference = $('mensagem');
    const previous = reference.value;
    const value = proposalContext && previous.includes(proposalContext) ? previous.replace(proposalContext, context) :
      previous.trim() ? `${context}\n\n${previous}` : context;
    if (value.length <= reference.maxLength) { reference.value = value; proposalContext = context; }
    $('project_kind').value = 'custom';
    reference.closest('details').open = true;
    $('nome').focus({ preventScroll: true });
    $('nome').scrollIntoView({ behavior: 'auto', block: 'center' });
  }

  function guideSelection(issue) {
    message($('rp-eligibility'), issue.message);
    if (issue.kind === 'scope') requestProposal();
    else if (issue.field) {
      $(issue.field).focus({ preventScroll: true });
      $(issue.field).scrollIntoView({ behavior: 'auto', block: 'center' });
    }
  }

  function showReviewError(text) {
    message($('rp-review-message'), text);
    if (!$('rp-purchase-details').hidden) message($('rp-checkout-message'), text);
  }

  async function review() {
    if (busy) return;
    const selection = select();
    const issue = eligibility(selection);
    message($('rp-review-message'), '');
    if (issue && issue.kind !== 'config') { guideSelection(issue); return; }
    const sequence = ++quoteSequence;
    confirmed = null;
    confirmedSelection = '';
    $('rp-accept-terms').checked = false;
    busy = true;
    $('rp-review-button').textContent = 'Conferindo o resumo...';
    updateActions();
    try {
      if (!config?.purchasesEnabled) await loadConfig();
      if (!config) { observeStep('failed', 'network'); showReviewError('A consulta do pagamento não respondeu. Tente revisar novamente ou use o atendimento abaixo.'); return; }
      if (sequence !== quoteSequence || JSON.stringify(selection) !== JSON.stringify(select())) return;
      const currentIssue = eligibility(selection);
      if (currentIssue) { guideSelection(currentIssue); return; }
      const result = await api('service-quote', { method: 'POST', body: selection });
      if (sequence !== quoteSequence || JSON.stringify(selection) !== JSON.stringify(select())) return;
      if (selection.firstContract && !result.firstContract) {
        firstContractEnded = true;
        renderEstimate();
        throw requestError('FIRST_CONTRACT_ENDED');
      }
      if (!Array.isArray(result.items) || !Number.isSafeInteger(result.amountCents) || result.amountCents <= 0 || result.currency !== 'BRL' ||
          result.items.length !== selection.disciplines.length || new Set(result.items.map(item => item.id)).size !== result.items.length ||
          result.items.some(item => !selection.disciplines.includes(item.id) || !Number.isSafeInteger(item.amountCents) || item.amountCents <= 0) ||
          result.items.reduce((total, item) => total + item.amountCents, 0) !== result.amountCents ||
          !/^[a-f0-9]{64}$/.test(result.quoteHash || '') ||
          result.termsHash !== config.terms.sha256 || result.termsVersion !== config.terms.version || result.pricingVersion !== config.pricing.version) {
        await loadConfig();
        throw requestError('QUOTE_CHANGED');
      }
      confirmed = result;
      confirmedSelection = JSON.stringify(selection);
      $('rp-accept-terms').checked = false;
      renderConfirmed(result);
      observeStep('summary_opened');
      $('rp-purchase-details').hidden = false;
      message($('rp-checkout-message'), config.purchasesEnabled ? '' : 'Seu resumo está disponível. O pagamento online está temporariamente indisponível; fale com a CONFENGE para contratar.');
      $('rp-purchase-title').focus({ preventScroll: true });
      $('rp-purchase-details').scrollIntoView({ behavior: 'auto', block: 'start' });
    } catch (error) {
      observeFailure(error);
      showReviewError(explain(error));
      if (error.code === 'QUOTE_CHANGED') { confirmed = null; confirmedSelection = ''; $('rp-accept-terms').checked = false; }
    }
    finally { busy = false; updateActions(); }
  }

  function selectedReference() {
    const parts = [];
    if ($('rp-condominium').value) parts.push(`Condomínio: ${$('rp-condominium').value}.`);
    if ($('rp-lot-measures').value.trim()) parts.push(`Medidas informadas: ${$('rp-lot-measures').value.trim()}.`);
    if ($('rp-reference').value.trim()) parts.push($('rp-reference').value.trim());
    return parts.join('\n');
  }

  function validOrder(order, id) {
    return order && order.id === id && UUID.test(order.id) && typeof order.status === 'string' &&
      Array.isArray(order.items) && order.items.length > 0 && Number.isSafeInteger(order.amountCents) && order.amountCents > 0 &&
      order.items.every(item => typeof item.title === 'string' && Number.isSafeInteger(item.amountCents) && item.amountCents > 0) &&
      order.amountCents === order.items.reduce((total, item) => total + item.amountCents, 0);
  }

  function renderOrder(order, record, focus = false) {
    if (!validOrder(order, record.id)) throw requestError('NETWORK_ERROR');
    if (currentRecord?.id !== record.id) {
      supportAttempt = null;
      $('rp-support-message').value = '';
      $('rp-support-kind').value = 'support';
      $('rp-support-message').required = true;
      $('rp-support-message-hint').textContent = '(obrigatória para atendimento)';
    }
    $('rp-support-status').textContent = '';
    currentRecord = { id: record.id, receiptToken: record.receiptToken,
      lastStatus: order.status, createdAt: order.createdAt };
    currentOrder = order;
    saveRecord(currentRecord);
    $('pedido').hidden = false;
    const statuses = {
      creating: 'Pedido em conferência. Aguarde antes de tentar outra compra.',
      pending: 'Pedido registrado. Pagamento ainda não confirmado.',
      paid: 'Pagamento confirmado pelo Mercado Pago.',
      failed: 'Esta tentativa não foi concluída. Você pode tentar contratar novamente.',
      cancelled: 'Pedido cancelado pelo provedor.',
      refunded: 'Devolução integral confirmada pelo Mercado Pago.',
      review: 'O pedido precisa de conferência. O atendimento vai orientar os próximos passos.',
    };
    $('rp-order-state').textContent = statuses[order.status] || 'O pedido está em conferência.';
    const facts = $('rp-order-facts');
    facts.replaceChildren();
    fact(facts, 'Número do pedido', order.id);
    if (Number.isFinite(order.areaM2)) fact(facts, 'Área construída', `${number(order.areaM2)} m²`);
    fact(facts, 'Prazo contratado', `${order.deadlineDays} dias corridos após início confirmado`);
    fact(facts, 'Valor do pedido', money(order.amountCents));
    if (order.createdAt && !Number.isNaN(new Date(order.createdAt).valueOf())) {
      fact(facts, 'Pedido registrado em', new Intl.DateTimeFormat('pt-BR', { dateStyle: 'short', timeStyle: 'short', timeZone: 'America/Sao_Paulo' }).format(new Date(order.createdAt)));
    }
    if (order.firstContract) fact(facts, 'Garantia da prévia', 'Aprovação ou devolução integral dos projetos complementares em até 3 dias úteis após receber a prévia');
    fact(facts, 'Condições aceitas', order.termsVersion || 'Conforme pedido');
    listItems($('rp-order-items'), order.items);
    $('rp-order-next').textContent = order.status === 'paid' ?
      'Em até 2 dias úteis após o pagamento, a equipe envia a lista específica de insumos. Em até 3 dias úteis de cada envio, confirma o início ou aponta as pendências específicas. Com pagamento confirmado e documentos completos, o prazo começa até o terceiro dia útil após o recebimento completo; o aviso por escrito registra o início e a data final. Nos prazos de 5 a 14 dias, cada etapa leva até 1 dia útil. Um único prazo cobre todas as disciplinas do pedido.' :
      order.status === 'pending' ? 'Salve seu acesso ao pedido e siga ao Mercado Pago. Ao voltar, atualize a situação. O retorno à página, sozinho, não confirma pagamento.' :
        order.status === 'failed' ? 'Clique em “Tentar contratar novamente” para conferir seus dados e iniciar uma nova tentativa. O registro desta tentativa continua disponível no seu arquivo de acesso.' :
        order.status === 'refunded' ? 'O provedor confirmou a devolução integral. O prazo para o crédito aparecer depende do meio de pagamento utilizado.' :
          'Guarde o número do pedido e use o atendimento abaixo. Não repita a compra enquanto a situação estiver em conferência.';
    const target = order.status === 'pending' ? paymentDestination(order.checkoutUrl) : '';
    $('rp-order-pay').hidden = !target;
    if (target) $('rp-order-pay').href = target; else $('rp-order-pay').removeAttribute('href');
    $('rp-order-download').disabled = false;
    $('rp-order-refresh').disabled = false;
    $('rp-order-support').hidden = false;
    $('rp-new-order').hidden = !['paid', 'failed', 'cancelled', 'refunded'].includes(order.status);
    $('rp-new-order').textContent = order.status === 'failed' ? 'Tentar contratar novamente' : 'Contratar outra disciplina';
    $('rp-order-terms-text').textContent = order.terms?.text || 'As condições deste pedido podem ser solicitadas pelo atendimento, com o número do pedido.';
    $('rp-order-contact').href = `mailto:tiago.sasaki@confenge.com.br?subject=${encodeURIComponent(`Atendimento do pedido residencial ${order.id}`)}`;
    if (order.requests?.length) {
      const latest = order.requests[order.requests.length - 1];
      if (typeof latest.id === 'string') $('rp-support-status').textContent = `Solicitação registrada. Protocolo: ${latest.id}. O registro não confirma estorno.`;
    }
    if (focus) { $('rp-order-title').focus({ preventScroll: true }); $('pedido').scrollIntoView({ behavior: 'auto', block: 'start' }); }
  }

  async function refreshOrder(record = currentRecord, focus = false) {
    if (!validReceipt(record) || polling || busy || importBusy) return;
    const sequence = ++orderSequence;
    polling = true;
    updateActions();
    $('pedido').hidden = false;
    $('rp-order-refresh').disabled = true;
    $('rp-order-state').textContent = 'Conferindo a situação do pedido...';
    try {
      const result = await api('service-status', { id: record.id, token: record.receiptToken });
      if (sequence !== orderSequence) return;
      renderOrder(result, record, focus);
    } catch (error) {
      if (sequence !== orderSequence) return;
      $('rp-order-state').textContent = explain(error);
      $('rp-order-pay').hidden = true;
      $('rp-order-pay').removeAttribute('href');
      if (!currentOrder) $('rp-order-support').hidden = true;
    } finally { polling = false; $('rp-order-refresh').disabled = importBusy; updateActions(); }
  }

  async function checkout(event) {
    event.preventDefault();
    if (busy || importBusy) return;
    if (!sameSelection()) { await review(); return; }
    if (!form.reportValidity()) return;
    if (!config?.purchasesEnabled) { observeStep('failed', 'unavailable'); message($('rp-checkout-message'), explain(requestError('PAYMENT_UNAVAILABLE'))); return; }
    if (currentRecord && currentOrder && !['paid', 'failed', 'cancelled', 'refunded'].includes(currentOrder.status)) {
      message($('rp-checkout-message'), 'Você já iniciou um pedido nesta aba. Confira a situação abaixo antes de tentar outra compra.');
      await refreshOrder(currentRecord, true);
      return;
    }
    busy = true;
    orderSequence++;
    updateActions();
    $('rp-pay-button').textContent = 'Registrando seu pedido...';
    try {
      const base = { ...select(), name: $('rp-customer-name').value.trim(), email: $('rp-customer-email').value.trim(),
        phone: $('rp-customer-phone').value.trim(), city: $('rp-customer-city').value.trim(), state: $('rp-customer-state').value,
        reference: selectedReference(), acceptedTerms: $('rp-accept-terms').checked, consent: $('rp-accept-privacy').checked,
        pricingVersion: confirmed.pricingVersion, termsVersion: confirmed.termsVersion, termsHash: confirmed.termsHash,
        quoteHash: confirmed.quoteHash,
        ...(confirmed.firstContract ? { document: $('rp-customer-document').value.trim(), firstContractDeclaration: $('rp-first-contract-declaration').checked } : {}) };
      if (!checkoutAttempt || checkoutAttempt.fingerprint !== JSON.stringify(base)) {
        if (checkoutAttempt && currentOrder) throw requestError('REQUEST_CONFLICT');
        // After an interrupted response, retry the same opaque request id.
        // A pre-creation failure may require corrected buyer data. Preserve
        // the same credential and let the server decide whether an earlier
        // request was persisted; a local fingerprint cannot establish that.
        const recovered = Boolean(currentRecord && !currentOrder);
        const receipt = checkoutAttempt?.receipt || (recovered ? currentRecord : generateReceipt());
        checkoutAttempt = { fingerprint: JSON.stringify(base), receipt, uncertain: Boolean(checkoutAttempt?.uncertain || recovered),
          body: { ...base, requestId: receipt.id, receiptToken: receipt.receiptToken } };
      }
      saveRecord(checkoutAttempt.receipt);
      const result = await api('service-checkout', { method: 'POST', body: checkoutAttempt.body });
      renderOrder(result, checkoutAttempt.receipt, true);
      observeStep('order_created');
      message($('rp-checkout-message'), result.status === 'paid' ? 'Pagamento confirmado. Consulte abaixo os próximos passos e salve seu acesso ao pedido.' : result.status === 'pending' ?
        'Pedido registrado. Você pode salvar seu acesso e seguir para o Mercado Pago no botão abaixo.' :
        result.status === 'failed' ? 'Esta tentativa não foi concluída. Use “Tentar contratar novamente” abaixo para continuar.' :
        'O pedido foi registrado e está em conferência. Consulte sua situação antes de iniciar outra compra.');
      $('rp-accept-terms').checked = false;
    } catch (error) {
      observeFailure(error);
      const rejectedBeforeCreation = ['INVALID_REQUEST', 'INVALID_CONTENT_TYPE', 'TERMS_REQUIRED', 'OUTSIDE_SERVICE_SCOPE', 'QUOTE_CHANGED',
        'DOCUMENT_INVALID', 'DECLARATION_REQUIRED', 'FIRST_CONTRACT_USED'].includes(error.code);
      if (checkoutAttempt && rejectedBeforeCreation && !checkoutAttempt.uncertain) {
        // An initial definitive validation refusal did not create an order.
        // Keep the credential after any earlier uncertain response, however.
        const records = readRecords();
        delete records[checkoutAttempt.receipt.id];
        if (records.active === checkoutAttempt.receipt.id) delete records.active;
        try { sessionStorage.setItem(STORAGE_KEY, JSON.stringify(records)); } catch { /* Preserve the on-screen correction path. */ }
        checkoutAttempt = null;
      } else if (checkoutAttempt && !rejectedBeforeCreation) checkoutAttempt.uncertain = true;
      if (checkoutAttempt && ['NETWORK_ERROR', 'REQUEST_CONFLICT'].includes(error.code)) {
        currentRecord = checkoutAttempt.receipt;
        $('pedido').hidden = false;
        $('rp-order-state').textContent = 'Não foi possível confirmar a resposta. Use “Atualizar situação” antes de tentar outra compra.';
        $('rp-order-support').hidden = true;
        $('rp-order-download').disabled = false;
      }
      if (error.code === 'QUOTE_CHANGED') { invalidate(); await loadConfig(); }
      if (error.code === 'FIRST_CONTRACT_USED') { $('rp-first-contract').checked = false; invalidate(); }
      if (error.code === 'DOCUMENT_INVALID') $('rp-customer-document').focus();
      message($('rp-checkout-message'), explain(error));
    } finally { busy = false; $('rp-pay-button').textContent = 'Criar pedido para pagar'; updateActions(); }
  }

  function downloadAccess() {
    if (!validReceipt(currentRecord) || polling || importBusy) return;
    const receipt = { schema: 'confenge.project-service-receipt/1', id: currentRecord.id, receiptToken: currentRecord.receiptToken };
    const blob = new Blob([JSON.stringify(receipt, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const anchor = element('a');
    anchor.href = url;
    anchor.download = `confenge-acesso-pedido-${currentRecord.id}.json`;
    anchor.hidden = true;
    document.body.append(anchor);
    anchor.click();
    anchor.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  async function restoreAccess() {
    const file = $('rp-restore-file').files?.[0];
    if (!file || importBusy) return;
    if (busy) { $('rp-restore-message').textContent = 'Aguarde a conclusão da etapa atual antes de recuperar outro pedido.'; return; }
    const sequence = ++orderSequence;
    importBusy = true;
    updateActions();
    $('rp-restore-message').textContent = 'Conferindo o acesso ao pedido...';
    try {
      if (file.size > 16384) throw requestError('INVALID_REQUEST');
      const value = JSON.parse(await file.text());
      if (value.schema !== 'confenge.project-service-receipt/1' || !validReceipt(value) ||
          Object.keys(value).some(key => !['schema', 'id', 'receiptToken'].includes(key))) throw requestError('INVALID_REQUEST');
      const receipt = { id: value.id.toLowerCase(), receiptToken: value.receiptToken };
      const result = await api('service-status', { id: receipt.id, token: receipt.receiptToken });
      if (sequence !== orderSequence) return;
      if (!validOrder(result, receipt.id)) throw requestError('NETWORK_ERROR');
      saveRecord(receipt);
      renderOrder(result, receipt, true);
      $('rp-restore-message').textContent = 'Acesso recuperado. A situação do pedido está abaixo.';
    } catch (error) { $('rp-restore-message').textContent = error.code ? explain(error) : 'Este arquivo não é um acesso de pedido válido. Selecione o arquivo recebido ao contratar.'; }
    finally { importBusy = false; $('rp-restore-file').value = ''; $('rp-order-refresh').disabled = polling; updateActions(); }
  }

  async function requestSupport(event) {
    event.preventDefault();
    const supportForm = $('rp-support-form');
    if (!validReceipt(currentRecord) || !currentOrder || importBusy || polling || supportBusy || !supportForm.reportValidity()) return;
    const requestOrderId = currentRecord.id;
    supportBusy = true;
    const base = { orderId: currentRecord.id, kind: $('rp-support-kind').value, message: $('rp-support-message').value.trim() };
    const fingerprint = JSON.stringify(base);
    if (!supportAttempt || supportAttempt.fingerprint !== fingerprint) supportAttempt = { fingerprint, body: { ...base, requestId: crypto.randomUUID() } };
    $('rp-support-submit').disabled = true;
    $('rp-support-status').textContent = 'Registrando sua solicitação...';
    try {
      const receipt = await api('service-support', { method: 'POST', body: supportAttempt.body, token: currentRecord.receiptToken });
      if (currentRecord?.id !== requestOrderId) return;
      if (receipt.status !== 'received' || typeof receipt.id !== 'string') throw requestError('NETWORK_ERROR');
      $('rp-support-status').textContent = `Solicitação registrada. Protocolo: ${receipt.id}. A equipe dará continuidade ao atendimento.${base.kind === 'cancellation' ? ' O registro não confirma o estorno; ele depende do processamento pelo provedor.' : ''}`;
    } catch (error) { if (currentRecord?.id === requestOrderId) $('rp-support-status').textContent = explain(error); }
    finally { supportBusy = false; $('rp-support-submit').disabled = false; }
  }

  function printSummary(kind) {
    const className = kind === 'order' ? 'rp-print-order' : 'rp-print-review';
    const terms = kind === 'order' ? $('rp-order-terms') : document.querySelector('.rp-purchase-details .rp-accepted-terms');
    const wasOpen = terms?.open;
    if (terms) terms.open = true;
    document.body.classList.add(className);
    const restore = () => { document.body.classList.remove(className); if (terms) terms.open = wasOpen; };
    window.addEventListener('afterprint', restore, { once: true });
    window.print();
    restore();
  }

  for (const node of form.querySelectorAll('#rp-config-fields input, #rp-config-fields select, input[name="disciplines"]')) node.addEventListener('input', () => { chosen.add(CHOICE_FIELD[node.id] || 'quote_disciplines'); observeStep('started'); invalidate(); });
  for (const button of form.querySelectorAll('[data-deadline]')) button.addEventListener('click', () => { $('rp-deadline').value = button.dataset.deadline; chosen.add('quote_deadline_days'); observeStep('started'); invalidate(); });
  for (const link of document.querySelectorAll('[data-select-discipline]')) link.addEventListener('click', () => {
    const requested = link.dataset.selectDiscipline;
    for (const input of form.querySelectorAll('input[name="disciplines"]')) input.checked = input.value === requested;
    chosen.add('quote_disciplines');
    invalidate();
  });
  // A plan model only pre-fills area and floors; the visitor still reviews
  // disciplines, deadline and terrain before any order is created.
  for (const link of document.querySelectorAll('[data-select-model]')) link.addEventListener('click', () => {
    chosenModel = link.dataset.selectModel;
    chosenModelLabel = link.dataset.modelLabel || 'Modelo de planta';
    const area = Number(link.dataset.area);
    if (Number.isFinite(area) && area > 0) $('rp-area').value = String(area);
    if (['1', '2'].includes(link.dataset.floors)) $('rp-floors').value = link.dataset.floors;
    $('rp-building-type').value = 'new-residential';
    for (const name of ['quote_area_m2', 'quote_floors', 'quote_building_type']) chosen.add(name);
    observeStep('started');
    invalidate();
  });
  $('rp-first-contract').addEventListener('change', () => { observeStep('started'); invalidate(); });
  $('rp-review-button').addEventListener('click', review);
  $('rp-order-pay').addEventListener('click', () => observeStep('payment_opened'));
  $('rp-print-summary').addEventListener('click', () => printSummary('review'));
  $('rp-order-print').addEventListener('click', () => printSummary('order'));
  $('rp-order-download').addEventListener('click', downloadAccess);
  $('rp-new-order').addEventListener('click', () => {
    if (busy || polling || importBusy) return;
    if (!currentOrder || !['paid', 'failed', 'cancelled', 'refunded'].includes(currentOrder.status)) return;
    // A new purchase or retry is deliberate and only follows a settled state.
    // Previous receipts remain in this tab's private store.
    const records = readRecords();
    delete records.active;
    try { sessionStorage.setItem(STORAGE_KEY, JSON.stringify(records)); } catch { return; }
    orderSequence++;
    currentRecord = null;
    currentOrder = null;
    checkoutAttempt = null;
    supportAttempt = null;
    $('pedido').hidden = true;
    $('rp-purchase-details').hidden = true;
    invalidate();
    message($('rp-review-message'), 'Escolha as disciplinas do novo pedido e revise o total antes de contratar. O acesso ao pedido anterior continua no arquivo que você salvou.');
    $('monte-seu-projeto').scrollIntoView({ block: 'start', behavior: 'auto' });
    $('rp-area').focus({ preventScroll: true });
  });
  $('rp-order-refresh').addEventListener('click', () => refreshOrder());
  $('rp-restore-file').addEventListener('change', restoreAccess);
  $('rp-support-form').addEventListener('submit', requestSupport);
  $('rp-support-kind').addEventListener('change', () => {
    const cancellation = $('rp-support-kind').value === 'cancellation';
    $('rp-support-message').required = !cancellation;
    $('rp-support-message-hint').textContent = cancellation ? '(opcional para cancelamento)' : '(obrigatória para atendimento)';
  });
  form.addEventListener('submit', checkout);
  if (pricing) {
    const given = selectionFromUrl(location.search, pricing);
    // Service pages link to an anchor of the calculator, never to a parameterized URL.
    const anchored = { 'rp-complementares': COMPLEMENTARY, 'rp-instalacoes': ['eletrica', 'hidrossanitario'],
      ...Object.fromEntries(pricing.disciplines.map(d => [`rp-${d.id}`, [d.id]])) }[location.hash.slice(1)];
    if (anchored) {
      given.disciplines = anchored;
      // The browser repeats its own jump to the anchor after the page loads, which
      // would hide the area field: make the top of the calculator its destination.
      location.replace('#monte-seu-projeto');
    }
    if (given.area) $('rp-area').value = given.area;
    if (given.days) $('rp-deadline').value = given.days;
    if (given.floors) $('rp-floors').value = given.floors;
    if (given.terrain) $('rp-terrain').value = given.terrain;
    if (given.disciplines.length) for (const input of form.querySelectorAll('input[name="disciplines"]')) input.checked = given.disciplines.includes(input.value);
    if (given.model) {
      chosenModel = given.model;
      chosenModelLabel = document.querySelector(`[data-select-model="${given.model}"]`)?.dataset.modelLabel || 'Modelo de planta';
    }
    for (const [name, value] of [['quote_area_m2', given.area], ['quote_deadline_days', given.days], ['quote_floors', given.floors],
      ['quote_terrain', given.terrain], ['quote_disciplines', given.disciplines.length]]) if (value) chosen.add(name);
    shareSelection();
  }
  $('rp-config-fields').disabled = false;
  $('rp-discipline-fields').disabled = false;
  renderEstimate();
  loadConfig();

  // The only value accepted from the return URL is an opaque order id.
  // Browser/provider success flags cannot change payment state.
  const requestedId = new URL(location.href).searchParams.get('pedido');
  const records = readRecords();
  const restored = receiptFromStore(records, requestedId);
  if (restored) {
    currentRecord = restored;
    refreshOrder(currentRecord, Boolean(requestedId));
  } else if (UUID.test(requestedId || '')) {
    $('rp-restore-details').open = true;
    $('rp-restore-message').textContent = 'Para consultar este pedido, abra o arquivo de acesso que você salvou ao contratar ou retorne à aba original. O retorno do Mercado Pago não comprova pagamento.';
    $('rp-restore-details').scrollIntoView({ block: 'center', behavior: 'auto' });
  }
}
