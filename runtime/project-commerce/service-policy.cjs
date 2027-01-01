'use strict';

const fs = require('node:fs');
const path = require('node:path');
const { createHash, timingSafeEqual } = require('node:crypto');
const { CommerceError, check, UUID } = require('./policy.cjs');
const { canonicalJson } = require('../../netlify/functions/lib/host-file-store.cjs');

const OFFER_PATH = path.resolve(__dirname, '../../data/projects-ready/service-offer.v1.json');
const STATES = /^(AC|AL|AP|AM|BA|CE|DF|ES|GO|MA|MT|MS|MG|PA|PB|PR|PE|PI|RJ|RN|RS|RO|RR|SC|SP|SE|TO)$/;
const TOKEN = /^[A-Za-z0-9_-]{43}$/;
const REQUEST_ID = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
const sha = value => createHash('sha256').update(value).digest('hex');
const plain = v => v && typeof v === 'object' && !Array.isArray(v);
const safeText = (value, min, max) => typeof value === 'string' && value.trim().length >= min && value.length <= max &&
  !/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/.test(value);
const sameSecret = (a, b) => typeof a === 'string' && typeof b === 'string' && a.length === b.length &&
  timingSafeEqual(Buffer.from(a), Buffer.from(b));
const roundRatio = (numerator, denominator) => Number((BigInt(numerator) * 2n + BigInt(denominator)) / (2n * BigInt(denominator)));

function readOffer(filename = OFFER_PATH) {
  const o = JSON.parse(fs.readFileSync(filename, 'utf8'));
  check(o?.schema === 'confenge.project-service-offer/1' && /^\d{4}-\d{2}-\d{2}-v\d+$/.test(o.version || '') &&
    o.currency === 'BRL' && o.authorization?.publicPrices === true && o.authorization?.checkout === true,
  'INVALID_SERVICE_OFFER', 503);
  const p = o.pricing;
  check(p?.areaMin === 50 && p.areaMax === 1000 && p.deadlineMin === 5 && p.deadlineMax === 90 &&
    Array.isArray(p.disciplines) && p.disciplines.length === 4 &&
    p.disciplines.every(d => ['arquitetura', 'estrutura', 'eletrica', 'hidrossanitario'].includes(d.id) &&
      safeText(d.title, 1, 140) && Number.isSafeInteger(d.rateCents) && d.rateCents > 0 &&
      Number.isSafeInteger(d.minCents) && d.minCents > 0) && new Set(p.disciplines.map(d => d.id)).size === 4,
  'INVALID_SERVICE_OFFER', 503);
  // Complementary disciplines cost the same from the reference deadline on and
  // may have a ceiling for an area band. Architecture has neither.
  const caps = d => d.caps === undefined || Array.isArray(d.caps) && d.caps.every((c, i) => Number.isSafeInteger(c.aboveM2) &&
    Number.isSafeInteger(c.upToM2) && c.aboveM2 < c.upToM2 && (!i || d.caps[i - 1].upToM2 <= c.aboveM2) &&
    Number.isSafeInteger(c.maxCents) && c.maxCents >= d.minCents);
  check(p.disciplines.every(d => caps(d) && (d.id === 'arquitetura' ? d.deadlineReferenceDays === undefined :
    Number.isInteger(d.deadlineReferenceDays) && d.deadlineReferenceDays >= p.deadlineMin && d.deadlineReferenceDays <= p.deadlineMax)),
  'INVALID_SERVICE_OFFER', 503);
  const first = p.firstContract;
  check(first === undefined || plain(first) && Array.isArray(first.percentByCount) && first.percentByCount.length === 3 &&
    first.percentByCount.every((n, i, all) => Number.isInteger(n) && n > 0 && n < 100 && (!i || n >= all[i - 1])) &&
    /^\d{4}-\d{2}-\d{2}$/.test(first.lastDay || '') && Number.isFinite(Date.parse(first.endsAt)) &&
    Date.parse(first.endsAt) === Date.parse(`${first.lastDay}T00:00:00-03:00`) + 86_400_000 &&
    Number.isInteger(first.previewBusinessDays) && first.previewBusinessDays > 0,
  'INVALID_SERVICE_OFFER', 503);
  const pm = p.planModels;
  check(pm === undefined || (plain(pm) && Number.isInteger(pm.discountPercent) && pm.discountPercent > 0 &&
    pm.discountPercent < 100 && plain(pm.models) && Object.entries(pm.models).every(([id, m]) =>
      /^\d{1,2}x\d{1,2}-[a-z]+-[a-z]+-\d{2,4}$/.test(id) && plain(m) && Number.isSafeInteger(m.areaM2) &&
      m.areaM2 >= p.areaMin && m.areaM2 <= p.areaMax && [1, 2].includes(m.floors))),
  'INVALID_SERVICE_OFFER', 503);
  check(safeText(o.terms?.text, 100, 50_000) && safeText(o.terms?.version, 1, 80) &&
    o.terms.url === '/projetos-prontos/condicoes/' && safeText(o.supplier?.legalName, 1, 250) &&
    o.supplier.registration === '52.407.089/0001-09' && safeText(o.supplier.email, 5, 254) &&
    safeText(o.supplier.phone, 8, 30), 'INVALID_SERVICE_OFFER', 503);
  return o;
}

function termsFor(offer) {
  const s = offer.supplier;
  const text = `Fornecedor: ${s.legalName}\nCNPJ: ${s.registration}\n${s.address ? `Endereço cadastral e fiscal: ${s.address}\n` : ''}${s.serviceLocation ? `${s.serviceLocation}\n` : ''}E-mail: ${s.email}\nTelefone: ${s.phone}\n\n${offer.terms.text}`;
  return { version: offer.terms.version, sha256: sha(text), url: offer.terms.url, text };
}

function publicPricing(offer) {
  return { version: offer.version, currency: offer.currency, ...offer.pricing };
}

// The server clock decides. The offer covers the whole last day in São Paulo.
const firstContractActive = (offer, now = Date.now()) => Boolean(offer.pricing.firstContract) &&
  now < Date.parse(offer.pricing.firstContract.endsAt);
const isComplementary = id => ['estrutura', 'eletrica', 'hidrossanitario'].includes(id);

function validateSelection(input, offer) {
  const p = offer.pricing;
  check(plain(input), 'INVALID_REQUEST', 422);
  check(typeof input.areaM2 === 'number' && Number.isFinite(input.areaM2) &&
    Math.abs(input.areaM2 * 100 - Math.round(input.areaM2 * 100)) < 0.000001 &&
    Number.isInteger(input.deadlineDays) && Array.isArray(input.disciplines) && input.disciplines.length > 0 &&
    input.disciplines.length <= p.disciplines.length && new Set(input.disciplines).size === input.disciplines.length &&
    input.disciplines.every(id => p.disciplines.some(d => d.id === id)), 'INVALID_REQUEST', 422);
  check(input.areaM2 >= p.areaMin && input.areaM2 <= p.areaMax &&
    input.deadlineDays >= p.deadlineMin && input.deadlineDays <= p.deadlineMax &&
    [1, 2].includes(input.floors) && [undefined, true, false].includes(input.firstContract) && input.buildingType === 'new-residential' && input.terrain === 'flat-or-gentle',
  'OUTSIDE_SERVICE_SCOPE', 422);
  const selection = { areaM2: input.areaM2, deadlineDays: input.deadlineDays, floors: input.floors,
    buildingType: input.buildingType, terrain: input.terrain,
    disciplines: p.disciplines.filter(d => input.disciplines.includes(d.id)).map(d => d.id),
    ...(input.firstContract === true ? { firstContract: true } : {}) };
  if (input.modelId === undefined) return selection;
  // A published plan model is discounted only with the model's own area and
  // floors; any other combination is an ordinary custom project.
  const model = typeof input.modelId === 'string' && p.planModels && Object.hasOwn(p.planModels.models, input.modelId) ?
    p.planModels.models[input.modelId] : null;
  check(model && model.areaM2 === input.areaM2 && model.floors === input.floors, 'INVALID_REQUEST', 422);
  return { ...selection, modelId: input.modelId };
}

/** Price of one discipline for an area and a deadline, before any discount. */
function disciplinePrice(d, areaHundredths, days) {
  const band = (d.caps || []).find(c => areaHundredths > c.aboveM2 * 100 && areaHundredths <= c.upToM2 * 100);
  const metered = Math.max(d.minCents, roundRatio(areaHundredths * d.rateCents, 100));
  const baseAmountCents = band ? Math.min(metered, band.maxCents) : metered;
  const ref = d.deadlineReferenceDays;
  const listAmountCents = ref === undefined ? roundRatio(baseAmountCents * (85 * days + 1350), 100 * days) :
    days >= ref ? baseAmountCents : roundRatio(baseAmountCents * (85 * days + 1350) * ref, days * (85 * ref + 1350));
  return { baseAmountCents, listAmountCents };
}

function quote(input, offer, now = Date.now()) {
  const { firstContract: claimed, ...s } = validateSelection(input, offer);
  const count = s.disciplines.filter(isComplementary).length;
  const firstContract = Boolean(claimed) && count > 0 && firstContractActive(offer, now);
  const firstPercent = firstContract ? offer.pricing.firstContract.percentByCount[count - 1] : 0;
  const modelPercent = s.modelId ? offer.pricing.planModels.discountPercent : 0;
  const terms = termsFor(offer);
  const areaHundredths = Math.round(s.areaM2 * 100);
  const items = offer.pricing.disciplines.filter(d => s.disciplines.includes(d.id)).map(d => {
    const { baseAmountCents, listAmountCents } = disciplinePrice(d, areaHundredths, s.deadlineDays);
    // Discounts never add up: each discipline gets only the larger one.
    const offered = isComplementary(d.id) ? firstPercent : 0;
    const discountPercent = Math.max(offered, modelPercent);
    if (!discountPercent) return { id: d.id, title: d.title, baseAmountCents, amountCents: listAmountCents };
    return { id: d.id, title: d.title, baseAmountCents, listAmountCents, discountPercent,
      discountReason: offered >= modelPercent ? 'first-contract' : 'plan-model',
      amountCents: listAmountCents - roundRatio(listAmountCents * discountPercent, 100) };
  });
  const result = { ...s, ...(firstContract ? { firstContract } : {}), items, amountCents: items.reduce((total, item) => total + item.amountCents, 0), currency: 'BRL',
    pricingVersion: offer.version, termsVersion: terms.version, termsHash: terms.sha256 };
  // Bind the exact reviewed amount and scope, even if an operator accidentally
  // edits a price without incrementing its human-readable catalogue version.
  return { ...result, quoteHash: sha(canonicalJson(result)) };
}

const SELECTION_KEYS = ['areaM2', 'deadlineDays', 'disciplines', 'floors', 'buildingType', 'terrain', 'modelId', 'firstContract'];
const BUYER_KEYS = ['requestId', 'receiptToken', 'name', 'email', 'phone', 'city', 'state',
  'reference', 'acceptedTerms', 'consent', 'pricingVersion', 'termsVersion', 'termsHash', 'quoteHash'];
const CHECKOUT_KEYS = [...SELECTION_KEYS, ...BUYER_KEYS, 'document', 'firstContractDeclaration'];

/** CPF or CNPJ with valid check digits, without punctuation, or null. The CNPJ may have letters. */
function taxDocument(value) {
  const text = typeof value === 'string' && value.length <= 24 ? value.toUpperCase().replace(/[\s./-]/g, '') : '';
  const digit = (body, top) => {
    let weight = 2, sum = 0;
    for (const char of [...body].reverse()) { sum += (char.charCodeAt(0) - 48) * weight; weight = weight === top ? 2 : weight + 1; }
    return sum % 11 < 2 ? 0 : 11 - sum % 11;
  };
  const size = /^\d{11}$/.test(text) ? 11 : /^[A-Z0-9]{12}\d{2}$/.test(text) ? 14 : 0;
  if (!size || /^(.)\1+$/.test(text)) return null;
  const top = size === 11 ? 11 : 9, body = text.slice(0, -2);
  const first = digit(body, top);
  return text === `${body}${first}${digit(`${body}${first}`, top)}` ? text : null;
}

function normalizeCheckout(input) {
  check(plain(input), 'INVALID_REQUEST', 422);
  const { document, ...rest } = input;
  check([undefined, true, false].includes(rest.firstContractDeclaration), 'INVALID_REQUEST', 422);
  const given = document !== undefined && document !== '';
  const normalized = given ? taxDocument(document) : undefined;
  check(!given || normalized, 'DOCUMENT_INVALID', 422);
  return normalizeBuyer(given ? { ...rest, document: normalized } : rest, CHECKOUT_KEYS);
}
function normalizeBuyer(input, keys) {
  check(plain(input) && Object.keys(input).every(k => keys.includes(k)) && REQUEST_ID.test(input.requestId || '') &&
    TOKEN.test(input.receiptToken || '') && safeText(input.name, 2, 150) && safeText(input.email, 5, 254) &&
    /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(input.email.trim()) && safeText(input.phone, 8, 30) &&
    /^\+?[\d\s().-]{8,30}$/.test(input.phone.trim()) && /^\d{10,13}$/.test(input.phone.replace(/\D/g, '')) &&
    safeText(input.city, 2, 100) && STATES.test(input.state || '') &&
    (input.reference === undefined || input.reference === '' || safeText(input.reference, 1, 2000)) &&
    safeText(input.pricingVersion, 1, 80) && safeText(input.termsVersion, 1, 80) && /^[a-f0-9]{64}$/.test(input.termsHash || '') &&
    /^[a-f0-9]{64}$/.test(input.quoteHash || ''),
  'INVALID_REQUEST', 422);
  check(input.acceptedTerms === true && input.consent === true, 'TERMS_REQUIRED', 422);
  const normalized = { ...input, requestId: input.requestId.toLowerCase(), name: input.name.trim(),
    email: input.email.trim().toLowerCase(), phone: input.phone.trim(), city: input.city.trim(), reference: input.reference?.trim() || '' };
  // The secret is used only to authorize the receipt. Its original bytes never
  // enter durable storage, provider metadata, URLs or application logs.
  delete normalized.receiptToken;
  return { input: normalized, receiptHash: sha(input.receiptToken), requestHash: sha(canonicalJson(normalized)) };
}

function loadServiceConfig(env = process.env) {
  const mode = env.PROJECT_SERVICE_MODE || (env.RUNTIME_PROFILE === 'netcup-production' ? 'live' : 'off');
  check(['off', 'sandbox', 'live'].includes(mode), 'PAYMENT_UNAVAILABLE', 503);
  if (mode === 'off') return { mode, purchasesEnabled: false, configured: false };
  check(mode === 'live' ? env.RUNTIME_PROFILE === 'netcup-production' : env.RUNTIME_PROFILE !== 'netcup-production',
    'PAYMENT_UNAVAILABLE', 503);
  // Reuse only a provider already explicitly configured as live. An hml token
  // must never silently become a production seller credential.
  const shared = mode === 'live' && env.PROJECT_COMMERCE_MODE === 'live' ? 'PROJECT_COMMERCE_' :
    mode === 'live' && env.TOOLS_COMMERCE_MODE === 'live' ? 'TOOLS_COMMERCE_' : '';
  const accessToken = env.PROJECT_SERVICE_MP_ACCESS_TOKEN || (shared ? env[`${shared}MP_ACCESS_TOKEN`] : '') || '';
  const sellerId = (mode === 'live' ? env.PROJECT_SERVICE_MP_LIVE_SELLER_ID : env.PROJECT_SERVICE_MP_TEST_SELLER_ID) ||
    (shared ? env[`${shared}MP_LIVE_SELLER_ID`] : '') || '';
  const webhookSecret = env.PROJECT_SERVICE_MP_WEBHOOK_SECRET || (shared ? env[`${shared}MP_WEBHOOK_SECRET`] : '') || '';
  const origin = mode === 'live' ? 'https://confenge.com.br' : env.PROJECT_SERVICE_SANDBOX_ORIGIN || '';
  const storageRoot = env.CONFENGE_STORAGE_DIR || '';
  const configured = accessToken.length >= 25 && (mode !== 'live' || accessToken.startsWith('APP_USR-')) &&
    /^[1-9]\d{0,14}$/.test(sellerId) && webhookSecret.length >= 24 && path.isAbsolute(storageRoot) &&
    (mode === 'live' || /^(?:https:\/\/[a-z0-9.-]+|http:\/\/(?:localhost|127\.0\.0\.1):\d{2,5})$/i.test(origin));
  check(!(mode === 'live' && (env.PROJECT_SERVICE_MP_TEST_SELLER_ID || env.PROJECT_SERVICE_MP_TEST_BUYER)),
    'PAYMENT_UNAVAILABLE', 503);
  return { mode, accessToken, sellerId, webhookSecret, origin, storageRoot, configured,
    purchasesEnabled: configured && env.PROJECT_SERVICE_PURCHASES !== '0',
    sandboxPayerEmail: mode === 'sandbox' ? env.PROJECT_SERVICE_MP_TEST_BUYER || 'test_payer@example.com' : '' };
}

module.exports = { CommerceError, check, UUID, TOKEN, OFFER_PATH, SELECTION_KEYS, CHECKOUT_KEYS, BUYER_KEYS, normalizeBuyer,
  sha, sameSecret, safeText, readOffer, termsFor, publicPricing, validateSelection, quote, disciplinePrice,
  firstContractActive, isComplementary, taxDocument, normalizeCheckout, loadServiceConfig };
