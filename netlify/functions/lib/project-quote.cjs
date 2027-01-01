'use strict';

// Price of a house project asked for through a form instead of the checkout.
// The visitor sends only the selection (area, floors, disciplines, deadline).
// Every amount is computed here from data/projects-ready/service-offer.v1.json;
// a price, total or label sent by a browser is never read.
const { readOffer, quote, firstContractActive } = require('../../../runtime/project-commerce/service-policy.cjs');

const FAMILIES = new Set(['ready_projects', 'structural-residential']);
const DISCIPLINES = ['arquitetura', 'estrutura', 'eletrica', 'hidrossanitario'];
const CHOICES = {
  floors: ['1', '2', 'other'],
  building_type: ['new-residential', 'other'],
  terrain: ['flat-or-gentle', 'other'],
  system: ['conventional', 'other'],
};
// Twice the table. Above it, the rate per m² says little about the real work.
const REFERENCE_AREA_MAX = 2000;
const REASONS = {
  area_missing: 'área construída não informada',
  area_below: 'área menor que a da tabela',
  area_above: 'área maior que a da tabela',
  floors_missing: 'número de pavimentos a confirmar',
  floors_other: 'mais de dois pavimentos',
  building_other: 'reforma ou outro tipo de obra',
  terrain_missing: 'condições do terreno a confirmar',
  terrain_other: 'terreno inclinado, com contenções ou ainda não definido',
  system_other: 'sistema construtivo diferente do convencional',
  disciplines_missing: 'disciplinas a definir',
  prefers_contact: 'dentro da tabela; preferiu falar com a equipe antes de contratar',
};
// The same reasons as a request to the customer.
const ASK = {
  area_missing: 'a área construída total, somando os pavimentos',
  area_below: 'o porte da casa, porque a tabela começa em 50 m²',
  area_above: 'o porte da casa, porque a tabela vai até 1.000 m²',
  floors_missing: 'quantos pavimentos a casa terá',
  floors_other: 'a solução para mais de dois pavimentos',
  building_other: 'o tipo de obra, porque a tabela é de casa nova',
  terrain_missing: 'se o terreno é plano ou inclinado',
  terrain_other: 'as condições do terreno, como inclinação e contenções',
  system_other: 'o sistema construtivo, porque a tabela é do sistema convencional',
  disciplines_missing: 'quais projetos você precisa',
};
const money = cents => `R$ ${(cents / 100).toFixed(2).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, '.')}`;
const number = value => String(value).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/, value >= 1000 ? '.' : '');

function readNumber(value, integer) {
  let text = typeof value === 'number' || typeof value === 'string' ? String(value).trim() : '';
  // "1.200" is a thousand in Brazil; "120.5" comes from a number field.
  if (/^[1-9]\d{0,2}\.\d{3}(,\d{1,2})?$/.test(text)) text = text.replace('.', '');
  text = text.replace(/\s*m(²|2)?$/i, '').replace(',', '.');
  if (!(integer ? /^\d{1,3}$/ : /^\d{1,5}(\.\d{1,2})?$/).test(text)) return null;
  return Number(text) > 0 ? Number(text) : null;
}

/** Selection sent with the form, or null. Bad values become "not informed". */
function normalizeProjectSelection(data) {
  if (!data || !FAMILIES.has(data.route_family)) return null;
  // That page also takes requests for reviews and repairs: without a selection
  // there is no house project to price.
  if (data.route_family === 'structural-residential' && !Object.keys(data).some(key => key.startsWith('quote_'))) return null;
  const choice = key => CHOICES[key].includes(data[`quote_${key}`]) ? data[`quote_${key}`] : null;
  const wanted = String(data.quote_disciplines ?? '').split(',').map(id => id.trim());
  const deadline = readNumber(data.quote_deadline_days, true);
  const model = String(data.quote_model_id ?? '');
  return {
    area_m2: readNumber(data.quote_area_m2, false),
    deadline_days: deadline >= 5 && deadline <= 90 ? deadline : null,
    disciplines: DISCIPLINES.filter(id => wanted.includes(id)),
    floors: choice('floors'), building_type: choice('building_type'), terrain: choice('terrain'), system: choice('system'),
    model_id: /^\d{1,2}x\d{1,2}-[a-z]+-[a-z]+-\d{2,4}$/.test(model) ? model : null,
    // The page says when the request is another service, such as a review.
    not_a_house_project: data.quote_other_service === '1',
  };
}

/** Pure: same selection and offer, same result. */
function buildProjectQuote(selection, offer = readOffer(), now = Date.now()) {
  if (!selection || selection.not_a_house_project) return null;
  const p = offer.pricing;
  const reasons = [];
  if (selection.area_m2 === null) reasons.push('area_missing');
  else if (selection.area_m2 < p.areaMin) reasons.push('area_below');
  else if (selection.area_m2 > p.areaMax) reasons.push('area_above');
  if (selection.floors === null) reasons.push('floors_missing');
  else if (selection.floors === 'other') reasons.push('floors_other');
  if (selection.building_type === 'other') reasons.push('building_other');
  if (selection.terrain === null) reasons.push('terrain_missing');
  else if (selection.terrain === 'other') reasons.push('terrain_other');
  if (selection.system === 'other') reasons.push('system_other');
  if (!selection.disciplines.length) reasons.push('disciplines_missing');

  const deadlineDays = selection.deadline_days ?? p.defaultDeadlineDays;
  const base = { area_m2: selection.area_m2, deadline_days: deadlineDays, deadline_assumed: selection.deadline_days === null,
    disciplines: selection.disciplines, floors: selection.floors, pricing_version: offer.version };
  const wide = { ...offer, pricing: { ...p, areaMin: 0, areaMax: REFERENCE_AREA_MAX } };
  const priced = value => ({ items: value.items.map(i => ({ id: i.id, title: i.title, amount_cents: i.amountCents })), amount_cents: value.amountCents });
  if (selection.area_m2 === null || selection.area_m2 > REFERENCE_AREA_MAX) {
    return { ...base, kind: 'rates', reasons, items: [], amount_cents: null };
  }
  if (!selection.disciplines.length) {
    // Each discipline priced for the informed area: the customer picks, so there is no total.
    const each = priced(quote({ areaM2: selection.area_m2, deadlineDays, disciplines: DISCIPLINES, floors: 1,
      buildingType: 'new-residential', terrain: 'flat-or-gentle' }, wide));
    return { ...base, kind: 'rates', reasons, items: each.items, amount_cents: null };
  }
  const input = { areaM2: selection.area_m2, deadlineDays, disciplines: selection.disciplines,
    floors: selection.floors === '2' ? 2 : 1, buildingType: 'new-residential', terrain: 'flat-or-gentle' };
  if (!reasons.length) {
    let result = null;
    if (selection.model_id) { try { result = quote({ ...input, modelId: selection.model_id }, offer, now); } catch { /* ordinary custom project */ } }
    result ||= quote(input, offer, now);
    const first = quote({ ...input, ...(result.modelId ? { modelId: result.modelId } : {}), firstContract: true }, offer, now);
    return { ...base, kind: 'table', reasons: ['prefers_contact'], model_id: result.modelId || null, ...priced(result),
      first_contract_cents: first.firstContract && first.amountCents < result.amountCents ? first.amountCents : null };
  }
  // Reference: the same formula for a new conventional house on easy terrain
  // with the informed area. The minimum of each discipline already covers
  // areas below the table; only the upper limit is lifted.
  return { ...base, kind: 'reference', reasons, ...priced(quote(input, wide)) };
}

const lastDay = pricing => pricing.firstContract.lastDay.split('-').reverse().join('/');
const titles = (q, offer) => offer.pricing.disciplines.filter(d => q.disciplines.includes(d.id)).map(d => d.title);

function checkoutUrl(q) {
  const params = new URLSearchParams({ area: String(q.area_m2), prazo: String(q.deadline_days), disciplinas: q.disciplines.join(','),
    ...(q.floors ? { pavimentos: q.floors } : {}), ...(q.kind === 'table' ? { terreno: 'flat-or-gentle' } : {}), ...(q.model_id ? { modelo: q.model_id } : {}) });
  return `https://confenge.com.br/projetos-prontos/?${params}#monte-seu-projeto`;
}

/** Lines of the team's alert. */
function teamQuoteLines(record, offer = readOffer()) {
  const q = record.project_quote;
  if (!q) return [];
  const head = { table: 'Preço de tabela', reference: 'Referência de preço (não é preço fechado)', rates: 'Preço' }[q.kind];
  const phone = String(record.telefone || '').replace(/\D/g, '').replace(/^55(?=\d{10,11}$)/, '');
  const price = q.amount_cents === null ? '' : ` ${q.kind === 'table' ? 'O preço' : 'A referência de preço'} para ${number(q.area_m2)} m² em ${q.deadline_days} dias é ${money(q.amount_cents)}.`;
  const reply = `Olá! Aqui é da CONFENGE, sobre o seu pedido ${record.lead_id}.${price} Posso tirar suas dúvidas por aqui?`;
  return [
    `${head}: ${q.amount_cents === null ? 'sem total, faltam dados' : money(q.amount_cents)}`,
    ...(q.first_contract_cents ? [`Com a oferta de primeira contratação: ${money(q.first_contract_cents)}`] : []),
    `Área construída: ${q.area_m2 === null ? 'não informada' : `${number(q.area_m2)} m²`}`,
    `Disciplinas: ${q.amount_cents === null && q.items.length ? 'a definir. Valores para a área: ' : ''}${q.items.length ? q.items.map(i => `${i.title} ${money(i.amount_cents)}`).join('; ') : titles(q, offer).join('; ') || 'a definir'}`,
    `Prazo: ${q.deadline_days} dias${q.deadline_assumed ? ' (não informado; usado o prazo padrão)' : ''}`,
    `Por que não foi pela compra online: ${q.reasons.map(r => REASONS[r]).join('; ')}`,
    !record.customer_quote_email ? 'O cliente não recebe o preço por e-mail: envie na resposta.' :
      q.amount_cents === null ? 'Os valores da tabela seguem para o e-mail do cliente, com o que falta informar. Se o envio falhar, o sistema tenta de novo.' :
        'Este valor segue para o e-mail do cliente. Se o envio falhar, o sistema tenta de novo.',
    ...(/^\d{10,11}$/.test(phone) ? [`Responder no WhatsApp: https://wa.me/55${phone}?text=${encodeURIComponent(reply)}`] : []),
  ];
}

/**
 * E-mail to the customer. Numbers and fixed sentences only: nothing typed by
 * the visitor is repeated, so the form cannot carry a message to a third party.
 */
function composeCustomerQuote(record, offer = readOffer()) {
  const q = record.project_quote;
  const p = offer.pricing, s = offer.supplier;
  const whatsapp = `https://wa.me/${s.phone.replace(/\D/g, '')}?text=${encodeURIComponent(`Olá, CONFENGE. Quero continuar o meu pedido de projeto, protocolo ${record.lead_id}.`)}`;
  const selection = [
    ...(q.area_m2 === null ? [] : [`Área construída: ${number(q.area_m2)} m²`]),
    ...(q.disciplines.length ? [`Projetos: ${titles(q, offer).join(', ')}`] : []),
    ...(q.kind === 'rates' ? [] : [`Prazo de elaboração: ${q.deadline_days} dias corridos${q.deadline_assumed ? ', o prazo inicial do simulador' : ''}`]),
  ];
  const left = offer.pricing.disciplines.filter(d => !q.disciplines.includes(d.id)).map(d => d.title);
  if (q.kind !== 'rates' && left.length) selection.push(`Este valor não inclui: ${left.join(', ')}`);
  const parts = q.items.length > 1 ? q.items.map(i => `• ${i.title}: ${money(i.amount_cents)}`) : [];
  const missing = q.reasons.filter(r => r !== 'prefers_contact').map(r => `• ${ASK[r]}`);
  const scope = [
    q.kind === 'table' ? 'O que está incluído:' : 'O que o preço de tabela inclui:', ...offer.scope.included.map(v => `• ${v}`), '',
    'O que não está incluído:', ...offer.scope.excluded.map(v => `• ${v}`),
  ];
  const premises = ['Premissas do preço:', `• ${offer.scope.description}`,
    '• O prazo começa depois do pagamento e dos documentos completos. O início e a data final são confirmados por escrito.',
    `• Condições completas: https://confenge.com.br${offer.terms.url}`];
  const simulator = 'https://confenge.com.br/projetos-prontos/#monte-seu-projeto';
  const byKind = {
    table: {
      subject: `Preço do seu projeto: ${money(q.amount_cents ?? 0)}`,
      open: [`O seu projeto custa ${money(q.amount_cents ?? 0)}.`, '', ...selection, ...parts,
        ...(q.first_contract_cents ? ['', `Na sua primeira contratação de projetos complementares, o total fica em ${money(q.first_contract_cents)}. A oferta vale até ${lastDay(p)}, uma vez por CPF ou CNPJ.`] : [])],
      next: ['Para contratar com esses dados já preenchidos:', checkoutUrl(q), '', `Prefere conversar antes? Chame no WhatsApp: ${whatsapp}`],
    },
    reference: {
      subject: 'Referência de preço do seu projeto',
      open: [`A referência para o seu projeto é ${money(q.amount_cents ?? 0)}. Ela ainda não é o preço fechado.`, '', ...selection, ...parts, '',
        'O cálculo usa a tabela de casa nova, em sistema convencional e terreno plano, com a área que você informou.', '',
        'Falta confirmar para fechar o preço:', ...missing],
      next: q.reasons.every(r => r.endsWith('_missing')) ?
        ['Complete esses dados no simulador para ver o preço fechado e contratar:', checkoutUrl(q), '', `Ou envie pelo WhatsApp: ${whatsapp}`] :
        [`Envie esses dados pelo WhatsApp para receber a proposta: ${whatsapp}`],
    },
    rates: {
      subject: 'Quanto custa o projeto da sua casa',
      open: ['Recebemos o seu pedido. Para calcular o total, falta confirmar:', ...missing,
        ...(q.area_m2 > REFERENCE_AREA_MAX ? ['• o porte da obra, que pede proposta própria'] : []), '',
        ...(q.items.length ? [`Referência da tabela para ${number(q.area_m2)} m², no prazo de ${q.deadline_days} dias:`,
          ...q.items.map(i => `• ${i.title}: ${money(i.amount_cents)}`)] : ['Valores da tabela:',
        ...p.disciplines.map(d => `• ${d.title}: ${money(d.rateCents)} por m², mínimo de ${money(d.minCents)}, ${d.deadlineReferenceDays ? `de ${d.deadlineReferenceDays} a` : 'em'} ${p.deadlineMax} dias`),
        ...(firstContractActive(offer) ? ['', `Na primeira contratação de projetos complementares, o desconto é de 10% com uma disciplina, 30% com duas e 50% com três, até ${lastDay(p)}.`] : [])])],
      next: [`Calcule o total na hora: ${simulator}`, '', `Ou envie os dados pelo WhatsApp: ${whatsapp}`],
    },
  };
  const m = byKind[q.kind];
  return {
    to: [record.email], reply_to: s.email, subject: `${m.subject} · CONFENGE`,
    text: ['Olá.', '', ...m.open, '', 'Próximo passo', '', ...m.next, '', ...premises, '', ...scope, '',
      `Protocolo: ${record.lead_id}`, `Dúvidas? Responda a este e-mail ou chame no WhatsApp ${whatsapp.split('?')[0]}`, '',
      s.legalName, `CNPJ ${s.registration}`, '',
      'Você recebeu esta mensagem porque este e-mail foi informado em um pedido de projeto no site confenge.com.br. Se não foi você, ignore: nada foi contratado nem cobrado.'].join('\n'),
  };
}

module.exports = { FAMILIES, REASONS, REFERENCE_AREA_MAX, normalizeProjectSelection, buildProjectQuote, teamQuoteLines, composeCustomerQuote, money };
