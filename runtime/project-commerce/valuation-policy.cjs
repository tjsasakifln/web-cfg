'use strict';

// The valuation report is a fixed-price product: two delivery options, no
// calculation in the browser and no area or discipline to configure.
const fs = require('node:fs');
const path = require('node:path');
const { canonicalJson } = require('../../netlify/functions/lib/host-file-store.cjs');
const { check, sha, safeText, termsFor, normalizeBuyer, BUYER_KEYS } = require('./service-policy.cjs');

const OFFER_PATH = path.resolve(__dirname, '../../data/commercial/urban-property-valuation-checkout.v1.json');
const PRICE_PATH = path.resolve(__dirname, '../../data/commercial/urban-property-valuation-public-price.v1.json');
const SELECTION_KEYS = ['product', 'delivery', 'propertyType', 'purpose'];
const CHECKOUT_KEYS = [...SELECTION_KEYS, ...BUYER_KEYS];
const labels = value => value && typeof value === 'object' && Object.keys(value).length > 0 &&
  Object.entries(value).every(([id, title]) => /^[a-z]{3,20}$/.test(id) && safeText(title, 3, 80));

function readOffer(filename = OFFER_PATH, priceFilename = PRICE_PATH) {
  const o = JSON.parse(fs.readFileSync(filename, 'utf8'));
  const price = JSON.parse(fs.readFileSync(priceFilename, 'utf8'));
  // The page displays the price record and the checkout charges this offer.
  // A disagreement between them stops the sale instead of charging a surprise.
  check(o?.schema === 'confenge.valuation-service-offer/1' && /^\d{4}-\d{2}-\d{2}-v\d+$/.test(o.version || '') &&
    o.currency === 'BRL' && o.authorization?.publicPrices === true && o.authorization?.checkout === true &&
    price.checkout_authorized === true && price.buyable === true &&
    Array.isArray(o.options) && o.options.length === 2 && o.options[0].id === 'standard' && o.options[1].id === 'express' &&
    o.options.every(d => safeText(d.title, 5, 140) && safeText(d.label, 3, 40) && Number.isSafeInteger(d.amountCents)) &&
    o.options[0].amountCents === price.published_price.amount_cents &&
    o.options[1].amountCents === price.express_delivery.amount_cents && labels(o.propertyTypes) && labels(o.purposes) &&
    Array.isArray(o.documents) && o.documents.length > 0 && o.documents.every(d => safeText(d, 5, 200)) &&
    safeText(o.terms?.text, 100, 50_000) && safeText(o.terms.version, 1, 80) &&
    o.terms.url === '/avaliacao-imoveis-urbanos/' && safeText(o.supplier?.legalName, 1, 250) &&
    o.supplier.registration === '52.407.089/0001-09' && safeText(o.supplier.email, 5, 254) &&
    safeText(o.supplier.phone, 8, 30), 'INVALID_SERVICE_OFFER', 503);
  return o;
}

function quote(input, offer) {
  const option = offer.options.find(d => d.id === input?.delivery);
  check(input?.product === 'valuation' && option && Object.hasOwn(offer.propertyTypes, input.propertyType) &&
    Object.hasOwn(offer.purposes, input.purpose), 'INVALID_REQUEST', 422);
  const terms = termsFor(offer);
  const result = { product: 'valuation', delivery: option.id, deliveryLabel: option.label,
    propertyType: input.propertyType, propertyLabel: offer.propertyTypes[input.propertyType],
    purpose: input.purpose, purposeLabel: offer.purposes[input.purpose],
    items: [{ id: option.id, title: option.title, amountCents: option.amountCents }],
    amountCents: option.amountCents, currency: 'BRL', pricingVersion: offer.version,
    termsVersion: terms.version, termsHash: terms.sha256 };
  return { ...result, quoteHash: sha(canonicalJson(result)) };
}

const publicPricing = offer => ({ version: offer.version, currency: offer.currency, options: offer.options,
  propertyTypes: offer.propertyTypes, purposes: offer.purposes });
const normalizeCheckout = input => normalizeBuyer(input, CHECKOUT_KEYS);

module.exports = { readOffer, quote, publicPricing, normalizeCheckout, SELECTION_KEYS, CHECKOUT_KEYS };
