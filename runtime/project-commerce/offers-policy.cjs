'use strict';

// Fixed-price technical services. The catalogue is the single source of scope,
// price and deadline: the pages are generated from it and the server charges it.
const fs = require('node:fs');
const path = require('node:path');
const { canonicalJson } = require('../../netlify/functions/lib/host-file-store.cjs');
const { check, sha, safeText, normalizeBuyer, BUYER_KEYS, termsFor } = require('./service-policy.cjs');

const CATALOG_PATH = path.resolve(__dirname, '../../data/commercial/button-offers.v1.json');
const SELECTION_KEYS = ['product', 'offer', 'option', 'answer'];
const CHECKOUT_KEYS = [...SELECTION_KEYS, ...BUYER_KEYS];
const ID = /^[a-z0-9][a-z0-9-]{1,59}$/;
const texts = (list, min = 1) => Array.isArray(list) && list.length >= min && list.length <= 12 && list.every(t => safeText(t, 3, 400));
const mode = value => ['pay', 'request'].includes(value);
const own = (list, id) => typeof id === 'string' ? list.find(item => item.id === id) : undefined;

function readOffer(filename = CATALOG_PATH) {
  const c = JSON.parse(fs.readFileSync(filename, 'utf8'));
  check(c?.schema === 'confenge.button-offers/1' && /^\d{4}-\d{2}-\d{2}-v\d+$/.test(c.version || '') && c.currency === 'BRL' &&
    c.authorization?.publicPrices === true && c.authorization?.checkout === true &&
    Number.isSafeInteger(c.responseBusinessDays) && c.responseBusinessDays > 0 &&
    Number.isSafeInteger(c.commitments?.lateRefundPercent) && c.commitments.lateRefundPercent > 0 && c.commitments.lateRefundPercent <= 100 &&
    safeText(c.supplier?.legalName, 1, 250) && c.supplier.registration === '52.407.089/0001-09' &&
    safeText(c.supplier.email, 5, 254) && safeText(c.supplier.phone, 8, 30) &&
    Array.isArray(c.offers) && c.offers.length > 0 && new Set(c.offers.map(o => o.id)).size === c.offers.length &&
    c.offers.every(o => ID.test(o.id || '') && safeText(o.name, 5, 120) && mode(o.mode) &&
      ['optional', 'required'].includes(o.file) && ['inside', 'outside', 'inputs'].every(k => texts(o[k])) &&
      ['deliverable', 'next', 'limit', 'startsAfter', 'details'].every(k => safeText(o[k], 3, 400)) &&
      Array.isArray(o.options) && o.options.length > 0 && new Set(o.options.map(p => p.id)).size === o.options.length &&
      o.options.every(p => ID.test(p.id || '') && safeText(p.label, 3, 120) && Number.isSafeInteger(p.amountCents) &&
        p.amountCents >= 10_000 && p.amountCents % 100 === 0 && Number.isSafeInteger(p.days) && p.days > 0 && mode(p.mode) &&
        ['full', 'half'].includes(p.payment)) &&
      (o.question === null || safeText(o.question?.label, 5, 160) && Array.isArray(o.question.options) &&
        o.question.options.every(a => ID.test(a.id || '') && safeText(a.label, 2, 120) && mode(a.mode)))),
  'INVALID_SERVICE_OFFER', 503);
  return c;
}

const deadline = option => option.daysMin ? `${option.daysMin} a ${option.days} dias úteis` : `${option.days} dias úteis`;
const reais = cents => `R$ ${String(cents / 100).replace(/\B(?=(\d{3})+(?!\d))/g, '.')}`;

// The same clauses are rendered on the page by scripts/site/button_offers.py;
// a test compares both texts for every offer.
function termsText(o, c) {
  const list = items => items.map(i => `- ${i}`).join('\n');
  const prices = o.options.map(p => `- ${p.label}: ${reais(p.amountCents)}, em ${deadline(p)}`).join('\n');
  const half = o.options.some(p => p.payment === 'half');
  const request = o.mode === 'request' || o.options.some(p => p.mode === 'request') || o.question?.options.some(a => a.mode === 'request');
  return [`CONDIÇÕES DA CONTRATAÇÃO: ${o.name.toUpperCase()}`,
    `1. Serviço. A CONFENGE entrega: ${o.deliverable}. Está incluído:\n${list(o.inside)}`,
    `2. Fora do preço:\n${list(o.outside)}`,
    `3. Preço e prazo:\n${prices}${o.priceNote ? `\n${o.priceNote}` : ''}`,
    `4. Início do prazo. O prazo conta ${o.startsAfter}. A CONFENGE confere cada envio em até um dia útil e confirma o início por escrito, ou diz o que falta. A contagem para enquanto se espera documento, acesso ou resposta do cliente. Se a entrega passar do prazo por causa da CONFENGE, o cliente recebe de volta ${c.commitments.lateRefundPercent}% do preço do serviço, uma vez por pedido, pelo mesmo meio de pagamento. Permanecem os demais direitos legais.`,
    `5. O que enviar:\n${list(o.inputs)}`,
    `6. Pagamento. O pagamento é feito no Mercado Pago, pelos meios que ele oferecer.${half ? ' Nas opções a partir de R$ 4.900, metade é paga na contratação e metade na entrega.' : ' O valor é pago na contratação.'}${request ? ` Quando houver conferência prévia, nada é cobrado no envio. A CONFENGE responde em até ${c.responseBusinessDays} dia útil e, se aceitar o pedido, manda o link de pagamento.` : ''}`,
    '7. Se não couber. Se o caso não se enquadrar no escopo publicado, a CONFENGE avisa antes de começar e devolve o valor integral, salvo se o cliente aceitar uma nova proposta.',
    `8. Resultado. ${o.limit} Erro da CONFENGE é corrigido sem custo, sem limite de rodadas. Mudança de escopo ou de informação enviada pelo cliente é combinada à parte.`,
    '9. Cancelamento. O consumidor pode desistir em até sete dias da contratação, nos termos do Código de Defesa do Consumidor, sem motivo obrigatório, pelo próprio pedido ou pelos canais de atendimento. A devolução é integral e pedida ao Mercado Pago. Permanecem os demais direitos legais.',
    '10. Dados. Os dados e arquivos são usados para executar o serviço, atender o cliente e cumprir obrigações legais, conforme a Política de Privacidade.'].join('\n\n');
}

const route = id => `/contratar/${id}/`;
const termsOffer = (o, c) => ({ supplier: c.supplier, terms: { version: c.version, url: route(o.id), text: termsText(o, c) } });

function quote(input, catalog) {
  const o = own(catalog.offers, input?.offer);
  const option = o && own(o.options, input.option);
  const answer = o?.question ? own(o.question.options, input.answer) : null;
  check(input?.product === 'offers' && option && (o.question ? answer : input.answer === undefined || input.answer === ''), 'INVALID_REQUEST', 422);
  const terms = termsFor(termsOffer(o, catalog));
  const requested = option.mode === 'request' || answer?.mode === 'request';
  const half = option.payment === 'half';
  const amountCents = half ? option.amountCents / 2 : option.amountCents;
  const title = o.options.length > 1 ? `${o.name}: ${option.label}` : o.name;
  const result = { product: 'offers', offer: o.id, offerName: o.name, option: option.id, optionLabel: o.options.length > 1 ? option.label : '',
    ...(answer ? { answer: answer.id, answerLabel: answer.label, questionLabel: o.question.label } : {}),
    mode: requested ? 'request' : 'pay', payment: option.payment, days: option.days, deadlineLabel: deadline(option), startsAfter: o.startsAfter,
    items: [{ id: option.id, title: `${title}${half ? ' (metade na contratação)' : ''}`, amountCents }],
    amountCents, totalCents: option.amountCents, balanceCents: option.amountCents - amountCents,
    currency: 'BRL', pricingVersion: catalog.version, termsVersion: terms.version, termsHash: terms.sha256 };
  return { ...result, quoteHash: sha(canonicalJson(result)) };
}

// What the order must carry so that later messages never depend on a newer catalogue.
function snapshot(q, catalog) {
  const o = own(catalog.offers, q.offer);
  return { ...termsOffer(o, catalog), documents: o.inputs, route: route(o.id),
    service: { deliverable: o.deliverable, next: o.next, limit: o.limit, detailsLabel: o.details,
      priceNote: o.priceNote || '', acceptsExtra: Boolean(own(o.question?.options || [], q.answer)?.extra) },
    attribution: { page_path: route(o.id), route_family: 'button_offers', intent_family: o.intentFamily,
      canonical_service_family: o.serviceFamily, nucleus_id: o.nucleus },
    nextAction: q.mode === 'request' ? 'Conferir o pedido e responder com aceite ou recusa em até um dia útil.' :
      'Confirmar pagamento, conferir os documentos e confirmar por escrito o início do prazo.' };
}

const publicPricing = c => ({ version: c.version, currency: c.currency, offers: c.offers.map(o => ({ id: o.id, name: o.name,
  options: o.options.map(({ id, label, amountCents, days, payment, mode: m }) => ({ id, label, amountCents, days, payment, mode: m })) })) });
const normalizeCheckout = input => normalizeBuyer(input, CHECKOUT_KEYS);

module.exports = { readOffer, quote, snapshot, publicPricing, normalizeCheckout, termsText, deadline, CATALOG_PATH, SELECTION_KEYS, CHECKOUT_KEYS };
