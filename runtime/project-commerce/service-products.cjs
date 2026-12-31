'use strict';

// One checkout, ledger, webhook and alert for every service sold on the site.
// A product only states what it sells and where its buyer returns to.
const projects = require('./service-policy.cjs');
const valuation = require('./valuation-policy.cjs');
const offers = require('./offers-policy.cjs');

const PRODUCTS = {
  projects: {
    policy: projects,
    route: '/projetos-prontos/',
    contactUrl: '/projetos-prontos/#contato-projetos',
    label: q => `Projetos residenciais CONFENGE: ${q.areaM2} m², ${q.deadlineDays} dias`,
    kind: 'residential_project_service',
    attribution: { page_path: '/projetos-prontos/', route_family: 'ready_projects',
      intent_family: 'projetar_revisar_compatibilizar', canonical_service_family: 'engineering_projects_coordination',
      nucleus_id: 'building_engineering_documentation' },
    nextAction: 'Confirmar pagamento, conferir escopo e solicitar documentação no atendimento comercial.'
  },
  valuation: {
    policy: valuation,
    route: '/avaliacao-imoveis-urbanos/',
    contactUrl: '/avaliacao-imoveis-urbanos/#contato-avaliacao-imoveis-urbanos',
    label: q => `CONFENGE: ${q.items[0].title}`,
    kind: 'urban_property_valuation',
    attribution: { page_path: '/avaliacao-imoveis-urbanos/', route_family: 'avaliacao-imoveis-urbanos',
      intent_family: 'avaliar_imovel', canonical_service_family: 'property_valuation', nucleus_id: 'property_valuation' },
    nextAction: 'Confirmar pagamento, receber documentos, definir a vistoria e confirmar por escrito o início do prazo.'
  },
  // Route, attribution and next action of each service come from its snapshot.
  offers: {
    policy: offers,
    route: '/contratar/',
    contactUrl: '/contratar/',
    label: q => `CONFENGE: ${q.offerName}`,
    kind: 'fixed_price_technical_service'
  }
};
const productId = value => value === undefined ? 'projects' : Object.hasOwn(PRODUCTS, value) ? value : null;
module.exports = { PRODUCTS, productId };
