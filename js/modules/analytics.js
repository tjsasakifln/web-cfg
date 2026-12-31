/* MODULE analytics — BR-PRIV-01 no-PII analytics bus (SYS-03)
 * Runtime: assembled into /script.js. Do not load alone.
 */
(() => {
  const normalize = (value) => (value || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

  /** Analytics bus — no PII, first-party collector only. */
  // EVENT_CONTRACT_CLIENT_START — keep in lockstep with netlify/functions/lib/event-registry.json
  const EVENT_CONTRACT_SCHEMA_VERSION = '1.4.0';
  const EVENT_SOURCE = 'CONFENGE_WEB';
  const EVENT_PII_POLICY = 'aggregate_allowlist_empty';
  const AGGREGATE_PII_ALLOWLIST = [];
  const PII_PARAM_PATTERN = /address|arquivo|attach|cnpj|company|cpf|document|edital|email|empresa|endereco|comment|description|field|file|text|name|nome|message|mensagem|note|phone|query|search|tel|whatsapp/;
  const UNKNOWN_SERVICE = 'UNKNOWN_SERVICE';
  const CANONICAL_DESTINATIONS = {
    '/inteligencia/': 'market-research',
    '/inteligencia/orgaos/': 'market-research-orgaos',
    '/inteligencia/mercados/': 'market-research-mercados',
    '/inteligencia/concorrencia/': 'market-research-concorrencia',
    '/inteligencia/acompanhamento/': 'market-research-acompanhamento',
    '/inteligencia/precos/': 'market-research-precos',
    '/inteligencia/pesquisa-sob-encomenda/': 'market-research-pesquisa-sob-encomenda',
    '/auditoria-orcamento-licitacao/': 'auditoria-orcamento-licitacao',
    '/medicoes-glosas-obras-publicas/': 'medicoes-glosas-obras-publicas',
    '/aditivos-obras-publicas/': 'aditivos-obras-publicas',
    '/reequilibrio-obras-publicas/': 'reequilibrio-obras-publicas',
    '/atrasos-prorrogacao-obras-publicas/': 'atrasos-prorrogacao-obras-publicas',
    '/defesa-tecnica-contratos-publicos/': 'defesa-tecnica-contratos-publicos',
    '/diagnostico-pre-licitacao/': 'diagnostico-pre-licitacao',
    '/acompanhamento-contratos-obras/': 'acompanhamento-contratos-obras',
    '/diretoria-b2g/': 'diretoria-b2g',
    '/diagnostico-b2g-360/': 'diagnostico-b2g-360',
    '/bid-room-licitacoes-obras/': 'bid-room-licitacoes-obras',
    '/defesa-margem-contratos-publicos/': 'defesa-margem-contratos-publicos',
    '/diagnostico-b2g-expansao/': 'diagnostico-b2g-expansao',
    '/ferramentas/diagnostico-defesa-margem/': 'diagnostico-defesa-margem',
    // Rotas de servico privado (G04-03): sem elas, hub -> servico saia UNKNOWN_SERVICE.
    '/quantitativos-orcamento-obras/': 'quantitativos-orcamento-obras',
    '/servicos/software-sob-medida-engenharia/': 'engineering-software-custom',
    '/compatibilizacao-projetos-engenharia/': 'compatibilizacao-projetos-engenharia',
    '/projetos-complementares-engenharia/': 'projetos-complementares-engenharia',
    '/revisao-tecnica-projetos-engenharia/': 'revisao-tecnica-projetos-engenharia',
    '/parcerias-engenharia/': 'parcerias-engenharia',
    '/inspecao-diagnostico-edificacoes/': 'inspecao-diagnostico-edificacoes',
    '/assistencia-tecnica-pericial-engenharia/': 'assistencia-tecnica-pericial-engenharia',
    '/avaliacao-imoveis-urbanos/': 'avaliacao-imoveis-urbanos',
    '/assistencia-tecnica-pericia-trabalhista/': 'assistencia-tecnica-pericia-trabalhista',
    '/engenharia-condominios/': 'engenharia-condominios',
    '/seguranca-trabalho-apoio-tecnico/': 'seguranca-trabalho-apoio-tecnico',
    '/projetos/': 'engineering-projects',
    '/projetos-prontos/': 'ready-projects',
    '/projetos/estruturas/': 'engineering-projects-structures',
    '/projetos/instalacoes/': 'engineering-projects-installations',
    '/projetos/infraestrutura/': 'engineering-projects-infrastructure',
    '/projetos/coordenacao-multidisciplinar/': 'engineering-projects-coordination',
    '/edificacoes/': 'engineering-projects-buildings',
    '/terceirizacao-projetos-engenharia/': 'engineering-projects-outsourcing',
    '/projeto-estrutural-concreto-armado/': 'structural-project-concrete',
    '/projeto-estrutural-residencial/': 'structural-project-residential',
    '/projeto-estrutura-metalica/': 'structural-project-steel',
    '/projeto-eletrico/': 'installation-project-electrical',
    '/projeto-hidrossanitario/': 'installation-project-hydrosanitary',
    '/projeto-de-fundacoes/': 'structural-project-foundations',
    '/reforco-estrutural/': 'structural-project-strengthening',
    '/laudo-estrutural/': 'structural-report-existing',
    '/projeto-prevencao-incendio/': 'installation-project-fire-protection',
    '/projeto-spda/': 'installation-project-lightning-protection',
  };
  const ORIGIN_PREFIXES = {
    '/conteudos/': 'editorial',
    '/lei-14133-obras/': 'editorial',
    '/jurisprudencia-contratos-obras/': 'editorial',
    '/guias-contratos-obras/': 'editorial',
    '/analises-contratos-publicos/': 'editorial',
    '/panorama-mercado-obras-publicas/': 'editorial',
    '/casos/': 'case',
    '/servicos-obras-publicas/': 'hub',
    '/servicos/': 'hub',
    '/engenharia-condominios/': 'hub',
    '/projetos/': 'hub',
    '/edificacoes/': 'hub',
    '/como-trabalhamos/': 'institutional',
    '/empresa/': 'institutional',
    '/problemas-que-resolvemos/': 'hub',
    '/inteligencia/': 'data',
    '/radar/': 'data',
    '/ferramentas/': 'tool',
    '/cad/': 'tool',
    '/bim/': 'tool',
  };
  const CHROME_PREFIXES = [
    '/especialista/', '/politica-editorial/', '/privacidade/', '/termos-de-uso/',
    '/conflitos/', '/imprensa/',
    '/nurture/', '/sequencias-tecnicas/', '/ops/', '/comercial/', '/obrigado',
  ];
  const EVENT_ALIASES = {
    qualified_scroll: 'scroll_depth',
    content_to_service_click: 'content_to_service',
    service_view: 'service_page_view',
    service_cta: 'cta_click',
    service_cta_click: 'cta_click',
    project_cta_click: 'cta_click',
    offer_cta_click: 'cta_click',
    diagnostic_cta_click: 'cta_click',
    critical_decision_cta_click: 'cta_click',
    pseo_cta_click: 'cta_click',
    pseo_whatsapp_click: 'whatsapp_click',
    editorial_whatsapp_click: 'whatsapp_click',
    pseo_email_click: 'email_click',
    editorial_email_click: 'email_click',
    pseo_form_start: 'lead_form_start',
    form_start: 'lead_form_start',
    pseo_form_submit: 'lead_form_submit',
    pseo_to_service: 'content_to_service',
    tool_use: 'tool_start',
    tool_result: 'tool_complete',
    lead_created: 'lead_persisted',
  };
  const EVENT_CTA_KIND = {
    service_cta_click: 'service',
    project_cta_click: 'project',
    offer_cta_click: 'offer',
    diagnostic_cta_click: 'diagnostic',
    critical_decision_cta_click: 'critical_decision',
    pseo_cta_click: 'pseo',
  };
  const ADMITTED_EVENTS = {
    analysis_click: 1, answer_view: 1, asset_view: 1, case_law_page_view: 1,
    checklist_view: 1, comparison_view: 1, company_analysis_complete: 1,
    company_analysis_start: 1, confirmation_view: 1, content_to_service: 1,
    contract_analyzed: 1, contract_selected: 1, correction_open: 1, cta_click: 1,
    cta_view: 1, data_insight_view: 1, deep_dive_request_persisted: 1,
    editorial_page_view: 1, email_click: 1,
    evidence_drilldown: 1, field_abandonment: 1, fit_result_shown: 1,
    handraise_complete: 1, intel_view: 1, internal_search: 1,
    lead_form_backend_error: 1, lead_form_error: 1, lead_form_start: 1, lead_form_step: 1,
    lead_form_submit: 1, lead_form_success: 1, lead_persisted: 1, lead_receipt_correlated: 1,
    legal_article_view: 1, method_open: 1, monitor_cta_click: 1,
    monitor_request_persisted: 1, offer_view: 1,
    organic_landing: 1, outbound_click: 1, page_view: 1, project_order_step: 1, proof_expand: 1,
    pseo_related_page_click: 1, pseo_source_open: 1, pseo_table_interaction: 1,
    qualification_stage_select: 1, qualification_urgency_select: 1,
    scroll_depth: 1, service_page_view: 1, session_start: 1,
    sst_page_view: 1, sst_cta_click: 1, sst_whatsapp_click: 1,
    sst_form_start: 1, sst_form_submit: 1,
    pgr_cta: 1, pgr_review_cta: 1, sst_obra_cta: 1, sst_outsourcing_cta: 1,
    tool_commerce_step: 1, tool_complete: 1, tool_copy: 1, tool_download: 1, tool_referral_action: 1,
    tool_referral_panel_view: 1, tool_referral_visit: 1, tool_reset: 1, tool_start: 1,
    tool_to_content: 1, tool_to_form: 1, tool_to_offer: 1, tool_to_whatsapp: 1,
    tool_view: 1, tool_workflow_step: 1, web_vital: 1, whatsapp_click: 1, xray_complete: 1, xray_error: 1,
    xray_start: 1, xray_timeout: 1,
  };
  const TOOL_WORKFLOW_PROPERTIES = {
    tool_id: ['cad-editor', 'visualizador-step-iges', 'converter-shp-geojson', 'relatorio-fotografico-vistoria', 'criador-tour-360', 'croqui-de-obra', 'editor-svg', 'organizar-pranchas-pdf', 'visualizador-nuvem-pontos'],
    step: ['view', 'started', 'ready', 'failed', 'left', 'edited', 'exported'],
    entry: ['share', 'other'],
    device: ['compact', 'wide'],
    format: ['dwg', 'dxf', 'step', 'iges', '3dm', 'shp', 'pdf', 'panorama', 'croqui', 'svg', 'octree', 'unknown'],
    input: ['file', 'example', 'new', 'import'],
    size_band: ['none', 'up-to-1-mib', 'up-to-10-mib', 'over-10-mib'],
    duration_band: ['under-2s', 'under-8s', 'under-30s', 'under-90s', '90s-or-more', '8s-or-more'],
    failure_reason: ['empty', 'too_large', 'old_version', 'new_version', 'damaged', 'compressed', 'other_format', 'unrecognized', 'read_error', 'example_unavailable', 'engine_start', 'engine_timeout', 'engine_open', 'engine_state'],
  };
  const PROJECT_ORDER_PROPERTIES = {
    step: ['started', 'proposal_requested', 'summary_opened', 'order_created', 'payment_opened', 'failed'],
    area_band: ['none', 'up-to-100', '101-250', '251-500', '501-1000', 'over-1000'],
    failure_reason: ['unavailable', 'rejected', 'quote_changed', 'conflict', 'rate_limited', 'storage', 'network'],
  };
  // Finite commerce dimensions mirror event-registry.json. No visitor input or identifiers.
  const TOOL_COMMERCE_PROPERTIES = {
    "step": [
      "pricing_view",
      "wallet_view",
      "auth_required",
      "credits_required",
      "order_started",
      "payment_confirmed",
      "export_delivered",
      "export_failed"
    ],
    "tool_id": [
      "analise-cnpj",
      "analise-de-viga-continua",
      "analises-de-obra",
      "bim-cad",
      "bim-chapas",
      "bim-comparador-geometrico",
      "bim-comparar",
      "bim-cortes",
      "bim-digitalizar",
      "bim-editor-ifc",
      "bim-federacao",
      "bim-fotogrametria",
      "bim-georreferenciador",
      "bim-ifc-excel",
      "bim-inventario",
      "bim-modelagem",
      "bim-oficina",
      "bim-regua",
      "bim-visualizador",
      "cad-editor",
      "cad-suite-bimcraft",
      "cad-suite-cadcraft",
      "cad-suite-calculos",
      "cad-suite-civilcraft",
      "cad-suite-detailcraft",
      "cad-suite-markupcraft",
      "cad-suite-modelcraft",
      "cad-suite-partcraft",
      "cad-suite-takeoffcraft",
      "calculadora-bdi",
      "calculadora-de-beiral",
      "calculadora-psicrometrica",
      "caminho-critico-obra",
      "checklist-reequilibrio",
      "comparador-cronogramas",
      "conforto-termico",
      "conversor-utm-sirgas-2000",
      "converter-shp-geojson",
      "diagnostico-defesa-margem",
      "diagrama-unifilar",
      "energia-solar-fotovoltaica",
      "epanet-inp",
      "geotecnia-cpt-estacas",
      "gerador-etp",
      "limite-acrescimos-supressoes",
      "matriz-atraso-obra",
      "memorial-de-calculo",
      "modela-memoria",
      "modelador-parametrico-3d",
      "orcamento-de-obras",
      "planilhas-engenharia",
      "prontidao-tecnica-obra-privada",
      "propriedades-de-secoes",
      "quantitativos-dxf",
      "radar-mercado-publico",
      "radier-solo-elastico",
      "rede-de-agua",
      "secao-de-concreto-armado",
      "shared-wallet",
      "trelicas-e-porticos"
    ],
    "payment_flow": [
      "pix",
      "checkout"
    ],
    "credit_bucket": [
      "free",
      "promo",
      "paid"
    ],
    "package_id": [
      "creditos-1",
      "creditos-3",
      "creditos-5",
      "creditos-10",
      "creditos-25",
      "creditos-50"
    ],
    "failure_reason": [
      "account_changed",
      "account_blocked",
      "account_link_required",
      "exports_paused",
      "service_unavailable",
      "rate_limited",
      "request_conflict",
      "request_rejected",
      "network",
      "server_error",
      "generation_failed",
      "invalid_receipt",
      "delivery_error",
      "client_error"
    ]
  };
  const OBSERVED_ONLY_EVENTS = { qualified_lead: 1, pipeline: 1, handoff_accepted: 1 };
  const RETIRED_EVENTS = { conversion: 1, journey_nav_click: 1 };
  const ENVELOPE_ID_KEYS = {
    correlation_id: 1,
    idempotency_key: 1,
    event_id: 1,
    session_id: 1,
    sid: 1,
    lead_id: 1,
    opportunity_id: 1,
    proposal_id: 1,
    sale_id: 1,
  };
  const ENTITY_ID_PATTERNS = {
    session_id: /^sess-[0-9a-f]{27}$/i,
    sid: /^sess-[0-9a-f]{27}$/i,
    lead_id: /^(?:lead-[0-9a-f]{27}|[0-9a-f]{24})$/i,
    opportunity_id: /^opp-[0-9a-f]{28}$/i,
    proposal_id: /^prop-[0-9a-f]{27}$/i,
    sale_id: /^sale-[0-9a-f]{27}$/i,
  };
  // EVENT_CONTRACT_CLIENT_END
  // Only fields read by tests (source, aggregate_pii_allowlist, classifyTransition,
  // appendWhatsappProtocol) are exported; internal-only maps stay module-scoped.
  window.__CONFENGE_EVENT_CONTRACT = {
    source: EVENT_SOURCE,
    aggregate_pii_allowlist: AGGREGATE_PII_ALLOWLIST,
  };
  const analyticsQueue = [];
  const ANALYTICS_FLUSH_DELAY_MS = 30000;
  const MAX_ANALYTICS_QUEUE = 100;
  const MAX_ANALYTICS_RETRIES = 3;
  let analyticsFlushTimer = null;
  let analyticsFlushInFlight = false;
  let volatileSessionId = '';
  let analyticsEventSequence = 0;
  const trackedEventIds = new Set();
  const sessionHexFromSeed = (seed) => {
    const text = String(seed || 'confenge-session');
    let out = '';
    for (let round = 0; out.length < 27; round += 1) {
      let hash = (0x811c9dc5 ^ round) >>> 0;
      for (let i = 0; i < text.length; i += 1) {
        hash ^= text.charCodeAt(i);
        hash = Math.imul(hash, 0x01000193) >>> 0;
      }
      out += hash.toString(16).padStart(8, '0');
    }
    return out.slice(0, 27);
  };
  const newSessionSeed = () => {
    try {
      if (window.crypto && typeof window.crypto.randomUUID === 'function') {
        return window.crypto.randomUUID();
      }
      if (window.crypto && typeof window.crypto.getRandomValues === 'function') {
        const bytes = new Uint8Array(16);
        window.crypto.getRandomValues(bytes);
        return Array.from(bytes, (value) => value.toString(16).padStart(2, '0')).join('');
      }
    } catch (_) { /* fallback below */ }
    return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 14)}`;
  };
  const getSessionId = () => {
    try {
      let sid = sessionStorage.getItem('confenge_sid');
      if (!/^sess-[0-9a-f]{27}$/.test(String(sid || ''))) {
        sid = `sess-${sessionHexFromSeed(sid || newSessionSeed())}`;
        sessionStorage.setItem('confenge_sid', sid);
      }
      return sid;
    } catch (_) {
      if (!volatileSessionId) {
        volatileSessionId = `sess-${sessionHexFromSeed(newSessionSeed())}`;
      }
      return volatileSessionId;
    }
  };
  window.confengeSessionId = getSessionId;
  const newAnalyticsEventId = () => `evt-${newSessionSeed()}-${++analyticsEventSequence}`.slice(0, 80);
  const scheduleAnalyticsFlush = () => {
    if (!analyticsQueue.length || analyticsFlushTimer || analyticsFlushInFlight) return;
    const delay = analyticsQueue.length >= 10 ? 0 : ANALYTICS_FLUSH_DELAY_MS;
    analyticsFlushTimer = setTimeout(flushAnalytics, delay);
  };
  const requeueAnalytics = (batch) => {
    const retryable = batch.filter((item) => item.retries < MAX_ANALYTICS_RETRIES);
    if (!retryable.length) return;
    retryable.forEach((item) => { item.retries += 1; });
    analyticsQueue.unshift(...retryable);
    if (analyticsQueue.length > MAX_ANALYTICS_QUEUE) analyticsQueue.length = MAX_ANALYTICS_QUEUE;
    scheduleAnalyticsFlush();
  };
  const flushAnalytics = ({ pagehide = false } = {}) => {
    if (analyticsFlushTimer) clearTimeout(analyticsFlushTimer);
    analyticsFlushTimer = null;
    if (analyticsDenied()) {
      analyticsQueue.length = 0;
      return;
    }
    if (!analyticsQueue.length || analyticsFlushInFlight || typeof window.fetch !== 'function') return;
    const batch = analyticsQueue.splice(0, 25);
    const body = JSON.stringify({
      events: batch.map((e) => ({
        event: e.eventName,
        props: e.safe,
        path: e.safe.page_path || window.location.pathname || '/',
        sid: getSessionId(),
      })),
    });
    const url = '/api/web/collect';
    if (pagehide) {
      try {
        if (navigator.sendBeacon) {
          const blob = new Blob([body], { type: 'application/json' });
          if (navigator.sendBeacon(url, blob)) return;
        }
      } catch (_) { /* fall through to fetch */ }
    }
    analyticsFlushInFlight = true;
    fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body,
      keepalive: true,
    }).then((response) => {
      // Client errors are final for this batch; retry only a missing response
      // or a server-side/transient failure with the same event_id values.
      if (!response || !Number.isFinite(response.status) || response.status >= 500) {
        requeueAnalytics(batch);
      }
    }).catch(() => {
      requeueAnalytics(batch);
    }).finally(() => {
      analyticsFlushInFlight = false;
      scheduleAnalyticsFlush();
    });
  };
  const resolveTrackedName = (raw) => {
    const name = String(raw || '').slice(0, 64);
    if (!name) return { ok: false, reason: 'empty_name' };
    if (name.startsWith('custom_') || RETIRED_EVENTS[name]) {
      return { ok: false, reason: name.startsWith('custom_') ? 'custom_prefix_forbidden' : 'retired', name };
    }
    const canonical = EVENT_ALIASES[name] || name;
    if (OBSERVED_ONLY_EVENTS[canonical] || OBSERVED_ONLY_EVENTS[name]) {
      return { ok: false, reason: 'observed_owner_only', name };
    }
    if (!ADMITTED_EVENTS[canonical]) return { ok: false, reason: 'unknown_event', name };
    return { ok: true, original: name, canonical };
  };
  const decodeForInspection = (value, maxRounds = 4) => {
    let decoded = String(value || '');
    for (let round = 0; round < maxRounds; round += 1) {
      if (!decoded.includes('%')) return { decoded, malformed: false, exhausted: false };
      let next = '';
      try { next = decodeURIComponent(decoded); } catch (_) { return { decoded, malformed: true, exhausted: false }; }
      if (next === decoded) return { decoded, malformed: false, exhausted: false };
      decoded = next;
    }
    return { decoded, malformed: false, exhausted: /%[0-9a-f]{2}/i.test(decoded) };
  };
  const looksLikePiiValue = (raw, key) => {
    if (typeof raw !== 'string' || !raw) return false;
    const inspected = decodeForInspection(raw);
    if (inspected.malformed || inspected.exhausted) return true;
    const val = inspected.decoded;
    if (typeof val !== 'string' || !val) return false;
    if (/@/.test(val)) return true;
    const k = String(key || '').toLowerCase();
    if (ENVELOPE_ID_KEYS[k]) {
      if (/^sess-[0-9a-f]{27}$/i.test(val)) return false;
      if (/^(?:lead-[0-9a-f]{27}|[0-9a-f]{24})$/i.test(val)) return false;
      if (/^opp-[0-9a-f]{28}$/i.test(val)) return false;
      if (/^(?:prop|sale)-[0-9a-f]{27}$/i.test(val)) return false;
      const direct = val.replace(/^(?:sess|lead|opp|prop|sale|evt)-/i, '');
      const compact = direct.replace(/[\s().-]/g, '');
      if (!/^\+?\d+$/.test(compact)) return false;
      const digits = compact.replace(/^\+/, '');
      if (digits.length === 10 || digits.length === 11 || digits.length === 14) return true;
      if ((compact.startsWith('+') || digits.startsWith('55')) && (digits.length === 12 || digits.length === 13)) {
        return true;
      }
      return false;
    }
    if (/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(val)) return false;
    if (val.startsWith('c-')) return false;
    if (/^(sess|lead|opp|prop|sale|evt)-/.test(val)) return false;
    // Public PII filter needle kept for validate_seo; envelope ids already returned.
    if (/@|\+?\d{8,}/.test(val)) return true;
    const compact = val.replace(/[\s()-]/g, '');
    if (/^\+?\d{10,15}$/.test(compact)) return true;
    if (/^\d{14}$/.test(val.trim())) return true;
    return false;
  };
  const safePagePath = (value) => {
    if (typeof value !== 'string') return '';
    // A page path is an aggregate route, never a URL/query/hash carrier. In
    // particular, a supplied page_path must not turn a contact query into an
    // analytics property.
    const pathname = value.split(/[?#]/, 1)[0].trim();
    if (!pathname || !pathname.startsWith('/') || pathname.startsWith('//') || pathname.length > 180) return '';
    const inspected = decodeForInspection(pathname);
    const decoded = inspected.decoded;
    if (inspected.malformed || inspected.exhausted || !decoded || decoded.startsWith('//') || /[\\\u0000-\u001f\u007f]/.test(decoded)) return '';
    return looksLikePiiValue(pathname, 'page_path') ? '' : pathname;
  };
  const analyticsDenied = () => {
    try {
      if (window.CONFENGE_ANALYTICS_OPT_OUT === true) return true;
      if (window.localStorage && window.localStorage.getItem('confenge_analytics') === 'denied') {
        return true;
      }
    } catch (_) {
      /* blocked storage is not analytics denial and must not affect the form */
    }
    return false;
  };
  // GA4 is explicitly opted in and never consumes the first-party dataLayer,
  // which carries internal correlation identifiers.
  const GA_MEASUREMENT_ID = 'G-MT2G5L4KBR';
  const GA_QUEUE_NAME = 'confengeGaQueue';
  const GA_CONSENT_KEY = 'confenge_google_analytics_consent';
  const GA_ALLOWED_EVENTS = new Set(['page_view', 'service_page_view', 'editorial_page_view', 'cta_click', 'content_to_service', 'whatsapp_click', 'email_click', 'lead_form_start', 'lead_form_submit', 'lead_form_success', 'lead_form_error', 'scroll_depth', 'offer_view']);
  let gaLoaded = false;
  let gaGranted = false;
  let gaManualPagePath = '';
  const gaConsent = () => {
    if (analyticsDenied()) return 'denied';
    try { return localStorage.getItem(GA_CONSENT_KEY) === 'granted' ? 'granted' : 'denied'; } catch (_) { return 'denied'; }
  };
  const gaCanonicalPath = () => {
    try {
      const canonical = document.querySelector('link[rel="canonical"][href]');
      if (!canonical) return '/404.html';
      const url = new URL(canonical.href, 'https://confenge.com.br');
      if (url.origin !== 'https://confenge.com.br' || url.search || url.hash) return '/404.html';
      return safePagePath(url.pathname) || '/404.html';
    } catch (_) { return '/404.html'; }
  };
  // GA4 gets only campaign keys and the external referrer origin; values use a
  // strict character allowlist (no control, markup or @) and the PII screen.
  const GA_CAMPAIGN = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'utm_id', 'gclid'];
  const gaCampaignQuery = () => {
    try {
      const p = new URLSearchParams(window.location.search), kept = new URLSearchParams();
      for (const k of GA_CAMPAIGN) {
        const v = (p.get(k) || '').trim();
        if (k === 'gclid' ? /^[\w-]{10,100}$/.test(v) : /^[\w .~+-]{1,100}$/.test(v) && !looksLikePiiValue(v, k)) kept.set(k, v);
      }
      const q = kept.toString();
      return q ? `?${q}` : '';
    } catch (_) { return ''; }
  };
  const gaLocation = (path) => `https://confenge.com.br${safePagePath(path) || '/404.html'}${gaCampaignQuery()}`;
  const gaReferrer = () => {
    try {
      const u = new URL(document.referrer), h = u.hostname;
      return /^https?:$/.test(u.protocol) && /\.[a-z]{2,}$/.test(h) && !/(^|\.)confenge\.com\.br$/.test(h) ? `${u.protocol}//${h}/` : '';
    } catch (_) { return ''; }
  };
  const gaProjection = (path) => ({ page_location: gaLocation(path), page_referrer: gaReferrer(), page_title: 'CONFENGE' });
  function gaPush() {
    window[GA_QUEUE_NAME] = window[GA_QUEUE_NAME] || [];
    // gtag.js consumes the same Arguments-shaped queue entries as its
    // documented `function gtag(){ dataLayer.push(arguments); }` bootstrap.
    window[GA_QUEUE_NAME].push(arguments);
  }
  const sendGaPageView = () => {
    gaManualPagePath = gaCanonicalPath();
    gaPush('event', 'page_view', gaProjection(gaManualPagePath));
  };
  const revokeGoogleAnalytics = () => {
    gaGranted = false;
    window[`ga-disable-${GA_MEASUREMENT_ID}`] = true;
    if (gaLoaded) gaPush('consent', 'update', { analytics_storage: 'denied', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });
  };
  const loadGoogleAnalytics = () => {
    if (gaConsent() !== 'granted') return;
    if (gaLoaded) {
      gaGranted = true;
      window[`ga-disable-${GA_MEASUREMENT_ID}`] = false;
      gaPush('consent', 'update', { analytics_storage: 'granted', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });
      sendGaPageView();
      return;
    }
    gaLoaded = true; gaGranted = true;
    window[`ga-disable-${GA_MEASUREMENT_ID}`] = false;
    gaPush('js', new Date());
    gaPush('consent', 'default', { analytics_storage: 'denied', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });
    gaPush('consent', 'update', { analytics_storage: 'granted', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });
    gaPush('set', { allow_google_signals: false });
    gaPush('config', GA_MEASUREMENT_ID, { send_page_view: false, allow_google_signals: false, ...gaProjection(gaCanonicalPath()) });
    sendGaPageView();
    try {
      const script = document.createElement('script');
      script.async = true;
      script.referrerPolicy = 'no-referrer';
      script.src = `https://www.googletagmanager.com/gtag/js?id=${GA_MEASUREMENT_ID}&l=${GA_QUEUE_NAME}`;
      script.setAttribute('data-confenge-ga4', '1');
      document.head.appendChild(script);
    } catch (_) { /* no DOM: consent remains denied outside this page */ }
  };
  const projectGoogleAnalytics = (eventName, safe) => {
    if (analyticsDenied() && gaGranted) revokeGoogleAnalytics();
    if (!gaGranted || gaConsent() !== 'granted' || !GA_ALLOWED_EVENTS.has(eventName)) return;
    const path = gaCanonicalPath();
    if (eventName === 'page_view' && path === gaManualPagePath) return;
    gaPush('event', eventName, gaProjection(path));
  };
  const setGoogleAnalyticsConsent = (choice) => {
    const granted = choice === 'granted' && !analyticsDenied();
    try { localStorage.setItem(GA_CONSENT_KEY, granted ? 'granted' : 'denied'); } catch (_) { /* default denied after reload */ }
    if (!granted) {
      revokeGoogleAnalytics();
      return;
    }
    loadGoogleAnalytics();
  };
  window.confengeSetGoogleAnalyticsConsent = setGoogleAnalyticsConsent;
  // Microsoft Clarity: separate consent, never inferred from an earlier GA4 choice.
  // Page text is masked, and account, client-file and tool routes never load it.
  const CLARITY_PROJECT_ID = '101htbw88t5';
  const CLARITY_CONSENT_KEY = 'confenge_clarity_consent';
  const CLARITY_EXCLUDED = /^\/(?:cad|bim|analise-cnpj|area-do-cliente|portal-interno|intranet|ops|nurture|profissionais|avaliacao-imoveis-urbanos\/inferencia|projetos-prontos\/pedidos|ferramentas\/[^/]+)(?:\/|$)/;
  const CLARITY_QUERY = new Set([...GA_CAMPAIGN, 'fbclid', 'igsh', 'gbraid', 'wbraid', 'gad_source', 'gad_campaignid', 'srsltid', 'msclkid']);
  let clarityLoaded = false;
  const storedChoice = (key) => { try { return localStorage.getItem(key); } catch (_) { return 'denied'; } };
  const clarityUrlSafe = (value) => {
    const url = new URL(value, window.location.href);
    if (!safePagePath(url.pathname) || !/^(?:#[\w-]*)?$/.test(url.hash) || looksLikePiiValue(url.hash, 'hash')) return false;
    for (const [k, v] of url.searchParams) {
      if (!CLARITY_QUERY.has(k) || !/^[\w .~+-]{0,300}$/.test(v)) return false;
      if (/^utm_/.test(k) && looksLikePiiValue(v, k)) return false;
    }
    return true;
  };
  const clarityRouteAllowed = () => {
    try {
      if (window.top !== window || CLARITY_EXCLUDED.test(window.location.pathname)) return false;
      if (document.querySelector('input[type="password"]')) return false;
      const internal = document.referrer && new URL(document.referrer).origin === window.location.origin;
      return clarityUrlSafe(window.location.href) && (!internal || clarityUrlSafe(document.referrer));
    } catch (_) { return false; }
  };
  const loadClarity = () => {
    if (clarityLoaded || analyticsDenied() || storedChoice(CLARITY_CONSENT_KEY) !== 'granted' || !clarityRouteAllowed()) return;
    clarityLoaded = true;
    document.documentElement.setAttribute('data-clarity-mask', 'true');
    window.clarity = window.clarity || function () { (window.clarity.q = window.clarity.q || []).push(arguments); };
    window.clarity('consentv2', { ad_Storage: 'denied', analytics_Storage: 'granted' });
    const script = document.createElement('script');
    script.async = true;
    script.referrerPolicy = 'no-referrer';
    script.src = `https://www.clarity.ms/tag/${CLARITY_PROJECT_ID}`;
    script.setAttribute('data-confenge-clarity', '1');
    document.head.appendChild(script);
  };
  // Clarity leaves its visitor cookie behind when recording stops.
  const clearClarityCookies = () => {
    const host = window.location.hostname;
    for (const name of ['_clck', '_clsk']) {
      for (const domain of ['', `;domain=${host}`, `;domain=.${host.replace(/^www\./, '')}`]) {
        document.cookie = `${name}=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/${domain}`;
      }
    }
  };
  const setClarityConsent = (choice) => {
    const granted = choice === 'granted' && !analyticsDenied();
    try { localStorage.setItem(CLARITY_CONSENT_KEY, granted ? 'granted' : 'denied'); } catch (_) { /* default denied after reload */ }
    if (granted) return loadClarity();
    if (clarityLoaded && window.clarity) {
      window.clarity('consentv2', { ad_Storage: 'denied', analytics_Storage: 'denied' });
      window.clarity('stop');
    }
    clearClarityCookies();
    setTimeout(clearClarityCookies, 1000);
  };
  window.confengeSetClarityConsent = setClarityConsent;
  const setMeasurementConsent = (choice) => { setGoogleAnalyticsConsent(choice); setClarityConsent(choice); };
  const measurementButton = (label) => {
    const button = document.createElement('button');
    button.type = 'button'; button.textContent = label;
    return button;
  };
  const privacyLink = (label) => {
    const link = document.createElement('a');
    link.href = '/privacidade/'; link.textContent = label;
    return link;
  };
  const installMeasurementPreference = () => {
    if (typeof document === 'undefined') return;
    if (gaConsent() === 'granted') loadGoogleAnalytics();
    loadClarity();
    let notice = null;
    let render = () => {};
    const choose = (choice) => {
      setMeasurementConsent(choice);
      if (notice) { notice.remove(); notice = null; }
      render();
    };
    const footer = document.querySelector('footer');
    if (footer && !document.getElementById('confenge-analytics-preference')) {
      const preference = document.createElement('p');
      preference.id = 'confenge-analytics-preference';
      preference.className = 'container footer-analytics-preference';
      preference.textContent = 'Medição opcional com Google Analytics e Microsoft Clarity. ';
      const accept = measurementButton('Permitir medição');
      const deny = measurementButton('Não permitir');
      accept.className = deny.className = 'button button-light';
      render = () => {
        const both = gaConsent() === 'granted' && storedChoice(CLARITY_CONSENT_KEY) === 'granted';
        const any = gaConsent() === 'granted' || storedChoice(CLARITY_CONSENT_KEY) === 'granted';
        accept.hidden = both; deny.textContent = any ? 'Desativar medição' : 'Não permitir';
      };
      accept.addEventListener('click', () => choose('granted'));
      deny.addEventListener('click', () => choose('denied'));
      for (const node of [accept, deny, privacyLink('Saiba mais na privacidade')]) {
        preference.appendChild(node); preference.appendChild(document.createTextNode(' '));
      }
      footer.appendChild(preference); render();
    }
    // Refusal is never asked again, and tools keep their working area free.
    const undecided = () => !analyticsDenied() && storedChoice(CLARITY_CONSENT_KEY) === null && storedChoice(GA_CONSENT_KEY) !== 'denied';
    if (!undecided() || !clarityRouteAllowed()) return;
    let asked = false, busy = false;
    // Whoever is filling a form is never interrupted or covered by the notice.
    document.addEventListener('focusin', (event) => {
      if (!event.target || !event.target.closest || !event.target.closest('form')) return;
      busy = true;
      if (notice) { notice.remove(); notice = null; }
    });
    const ask = () => {
      if (asked || busy || !undecided()) return;
      asked = true;
      notice = document.createElement('section');
      notice.id = 'confenge-measurement-notice';
      notice.setAttribute('aria-label', 'Medição opcional');
      // CSSOM only: the site CSP forbids style attributes.
      notice.style.cssText = 'position:fixed;z-index:80;left:12px;bottom:12px;box-sizing:border-box;width:min(380px,100vw - 100px);padding:14px;border:1px solid #c4d0d9;border-radius:10px;background:#fff;color:#061a33;font-size:14px;line-height:1.4;box-shadow:0 8px 28px rgba(6,26,51,.22)';
      const text = document.createElement('p');
      text.style.cssText = 'margin:0 0 10px';
      text.append('Podemos medir sua visita para melhorar o site? O Microsoft Clarity grava cliques e rolagem, com os textos ocultos, e o Google Analytics conta os acessos. ');
      const more = privacyLink('Privacidade');
      more.style.cssText = 'color:#061a33;text-decoration:underline';
      text.append(more);
      const actions = document.createElement('div');
      actions.style.cssText = 'display:flex;flex-wrap:wrap;gap:8px';
      for (const [label, choice] of [['Permitir', 'granted'], ['Não permitir', 'denied']]) {
        const button = measurementButton(label);
        button.style.cssText = 'flex:1 1 112px;min-height:44px;padding:8px 10px;border:1px solid #061a33;border-radius:8px;background:#fff;color:#061a33;font:inherit;font-weight:700;cursor:pointer';
        button.addEventListener('click', () => choose(choice));
        actions.append(button);
      }
      notice.append(text, actions);
      document.body.append(notice);
      window.addEventListener('beforeprint', () => { if (notice) notice.hidden = true; });
      window.addEventListener('afterprint', () => { if (notice) notice.hidden = false; });
    };
    window.addEventListener('scroll', ask, { once: true, passive: true });
    setTimeout(ask, 4000);
  };
  const track = (eventName, params = {}) => {
    try {
      if (analyticsDenied()) {
        if (gaGranted) revokeGoogleAnalytics();
        return;
      }
      const resolved = resolveTrackedName(eventName);
      if (!resolved.ok) {
        if (window.CONFENGE_DEBUG_ANALYTICS) {
          // eslint-disable-next-line no-console
          console.info('[confenge:analytics:reject]', resolved.reason);
        }
        return;
      }
      if (AGGREGATE_PII_ALLOWLIST.length) return;
      if (resolved.canonical === 'tool_workflow_step') {
        if (!params || typeof params !== 'object' || Array.isArray(params)) return;
        if (['tool_id', 'step', 'entry', 'device'].some(key => !TOOL_WORKFLOW_PROPERTIES[key].includes(params[key]))) return;
        params = Object.fromEntries(Object.entries(TOOL_WORKFLOW_PROPERTIES)
          .filter(([key, values]) => values.includes(params[key]))
          .map(([key]) => [key, params[key]]));
      }
      if (resolved.canonical === 'project_order_step') {
        if (!params || ['step', 'area_band'].some(key => !PROJECT_ORDER_PROPERTIES[key].includes(params[key]))) return;
        params = Object.fromEntries(Object.entries(PROJECT_ORDER_PROPERTIES)
          .filter(([key, values]) => values.includes(params[key]))
          .map(([key]) => [key, params[key]]));
      }
      if (resolved.canonical === 'tool_commerce_step') {
        if (!params || typeof params !== 'object' || Array.isArray(params)) return;
        if (!TOOL_COMMERCE_PROPERTIES.step.includes(params.step)
            || !TOOL_COMMERCE_PROPERTIES.tool_id.includes(params.tool_id)) return;
        const finite = {};
        for (const [key, allowed] of Object.entries(TOOL_COMMERCE_PROPERTIES)) {
          if (!Object.prototype.hasOwnProperty.call(params, key)) continue;
          if (!allowed.includes(params[key])) return;
          finite[key] = params[key];
        }
        // Rebuild the transport envelope below. Caller-supplied IDs and paths
        // must never turn a finite commerce step into a private-data carrier.
        params = finite;
      }
      if (resolved.canonical === 'lead_form_error' && params.validation_category && !/^(required|contact_format|rate_limited|antibot_pending)$/.test(params.validation_category)) return;
      const safe = {};
      let invalidEntityId = false;
      Object.keys(params || {}).forEach((key) => {
        const val = params[key];
        if (val == null || val === '') return;
        const piiKey = String(key).toLowerCase();
        if (PII_PARAM_PATTERN.test(piiKey)) return;
        if (piiKey === 'page_path') {
          const pagePath = safePagePath(val);
          if (pagePath) safe.page_path = pagePath;
          return;
        }
        const entityPattern = ENTITY_ID_PATTERNS[piiKey];
        if (entityPattern && (typeof val !== 'string' || !entityPattern.test(val))) {
          invalidEntityId = true;
          return;
        }
        if (!['string', 'number', 'boolean'].includes(typeof val)) return;
        if (typeof val === 'number' && !Number.isFinite(val)) return;
        if (typeof val === 'string' && val.length > 180) return;
        if (looksLikePiiValue(val, key)) return;
        safe[key] = val;
      });
      if (invalidEntityId) return;
      safe.page_path = safe.page_path || safePagePath(window.location.pathname) || '/';
      safe.session_id = getSessionId();
      safe.source = EVENT_SOURCE;
      safe.schema_version = EVENT_CONTRACT_SCHEMA_VERSION;
      safe.pii_policy = EVENT_PII_POLICY;
      if (!safe.consent) safe.consent = 'not_required';
      if (EVENT_CTA_KIND[resolved.original] && !safe.cta_kind) {
        safe.cta_kind = EVENT_CTA_KIND[resolved.original];
      }
      if (resolved.original !== resolved.canonical) safe.alias_from = resolved.original;
      if (safe.event_id) {
        const eid = String(safe.event_id).slice(0, 80);
        if (trackedEventIds.has(eid)) return;
        trackedEventIds.add(eid);
        if (trackedEventIds.size > 400) {
          const first = trackedEventIds.values().next().value;
          trackedEventIds.delete(first);
        }
        safe.event_id = eid;
      } else {
        safe.event_id = newAnalyticsEventId();
        trackedEventIds.add(safe.event_id);
      }
      window.dataLayer = window.dataLayer || [];
      window.dataLayer.push({ event: resolved.canonical, ...safe });
      projectGoogleAnalytics(resolved.canonical, safe);
      analyticsQueue.push({ eventName: resolved.canonical, safe, retries: 0 });
      if (analyticsQueue.length > MAX_ANALYTICS_QUEUE) analyticsQueue.shift();
      if (analyticsQueue.length >= 10) flushAnalytics();
      else scheduleAnalyticsFlush();
      if (window.CONFENGE_DEBUG_ANALYTICS) {
        // eslint-disable-next-line no-console
        console.info('[confenge:analytics]', resolved.canonical, safe);
      }
    } catch (_) {
      /* analytics must never break UX */
    }
  };
  // Flush on page hide
  try {
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'hidden') flushAnalytics();
    });
    window.addEventListener('pagehide', () => flushAnalytics({ pagehide: true }));
  } catch (_) { /* ignore */ }

  installMeasurementPreference();

  /** Field Core Web Vitals (LCP, INP, CLS, TTFB) — anonymous aggregates only */
  const reportVital = (metric, value, rating) => {
    if (!Number.isFinite(value)) return;
    track('web_vital', {
      metric: String(metric).toLowerCase(),
      value: Math.round(value * 1000) / 1000,
      rating: rating || undefined,
      nav: (performance.getEntriesByType && performance.getEntriesByType('navigation')[0] || {}).type || 'nav',
    });
  };
  try {
    if (typeof PerformanceObserver !== 'undefined') {
      // LCP
      try {
        const po = new PerformanceObserver((list) => {
          const entries = list.getEntries();
          const last = entries[entries.length - 1];
          if (last) reportVital('lcp', last.startTime);
        });
        po.observe({ type: 'largest-contentful-paint', buffered: true });
      } catch (_) { /* unsupported */ }
      // CLS
      try {
        let cls = 0;
        const po = new PerformanceObserver((list) => {
          for (const e of list.getEntries()) {
            if (!e.hadRecentInput) cls += e.value;
          }
          reportVital('cls', cls);
        });
        po.observe({ type: 'layout-shift', buffered: true });
      } catch (_) { /* unsupported */ }
      // INP (event timing)
      try {
        let worst = 0;
        const po = new PerformanceObserver((list) => {
          for (const e of list.getEntries()) {
            const d = e.duration || 0;
            if (d > worst) {
              worst = d;
              reportVital('inp', worst);
            }
          }
        });
        po.observe({ type: 'event', buffered: true, durationThreshold: 16 });
      } catch (_) { /* unsupported */ }
    }
    // TTFB
    try {
      const nav = performance.getEntriesByType('navigation')[0];
      if (nav && nav.responseStart) reportVital('ttfb', nav.responseStart);
    } catch (_) { /* ignore */ }
  } catch (_) { /* never break */ }

  const clusterFromPath = (path) => {
    const p = path || '';
    if (p.includes('/projetos') || p.includes('/projeto-')
      || p.includes('/edificacoes') || p.includes('/terceirizacao-projetos-engenharia')
      || p.includes('/como-trabalhamos') || p.includes('/empresa')) {
      return 'engineering-projects';
    }
    if (p.includes('/diretoria-b2g')) return 'offer-diretoria-b2g';
    if (p.includes('/diagnostico-b2g-360')) return 'offer-diagnostico-b2g';
    if (p.includes('/bid-room-licitacoes-obras')) return 'offer-bid-room';
    if (p.includes('/defesa-margem-contratos-publicos')) return 'offer-contract-defense';
    if (p.includes('/medicoes-glosas') || /medicao|glosa|pagamento|parcela-incontroversa|fiscal-nao-assina/.test(p)) return 'medicoes-pagamentos';
    if (p.includes('/aditivos') || /aditivo|demolicao|servico-nao-previsto|item-novo|jogo-de-planilha/.test(p)) return 'aditivos';
    if (p.includes('/reequilibrio') || /reequilibrio|reajuste|repactuacao|curva-abc-reequilibrio/.test(p)) return 'reequilibrio';
    if (p.includes('/defesa-tecnica') || /sancao|multa|impedimento|extincao|rescisao|defesa/.test(p)) return 'defesa-sancoes';
    if (p.includes('/acompanhamento') || /pleito|diario-de-obra|gestao-contrato|comunicacao-fiscal/.test(p)) return 'gestao-pleitos';
    if (p.includes('/atrasos-prorrogacao') || /atraso|prorrogacao|paralisacao|cronograma|chuva/.test(p)) return 'atrasos-prorrogacao';
    if (p.includes('/diagnostico-pre') || /edital|matriz-de-riscos|habilitacao|proposta|visita-tecnica|consorcio/.test(p)) return 'edital-proposta';
    if (p.includes('/auditoria-orcamento') || /sinapi|sicro|bdi|orcamento|composicao|exequibilidade|mobilizacao|administracao-local|desagio|curva-abc-orcamento/.test(p)) return 'orcamento-bdi';
    if (p === '/' || p === '') return 'home';
    if (p.includes('/conteudos')) return 'conteudos';
    if (p.includes('/inteligencia') || p.includes('/radar')) return 'pseo';
    return 'other';
  };

  const canonicalizePath = (value) => {
    let s = String(value || '').trim();
    if (!s) return '';
    s = s.replace(/^https?:\/\/[^/?#]+/i, '');
    s = s.replace(/^\/\/[^/?#]+/, '');
    const cut = s.search(/[?#]/);
    if (cut !== -1) s = s.slice(0, cut);
    if (!s.startsWith('/')) s = `/${s}`;
    s = s.replace(/\/{2,}/g, '/');
    if (s.length > 1 && !s.endsWith('/')) s += '/';
    return s.slice(0, 180);
  };
  const hostFromHref = (href) => {
    const raw = String(href || '').trim();
    const m = raw.match(/^https?:\/\/([^/?#]+)/i) || raw.match(/^\/\/([^/?#]+)/);
    return m ? String(m[1]).toLowerCase().replace(/:\d+$/, '') : '';
  };
  const isConfengeHost = (host) => {
    if (!host) return true;
    const h = String(host).toLowerCase();
    return h === 'confenge.com.br' || h === 'www.confenge.com.br' || h === 'localhost' || h === '127.0.0.1';
  };
  const originFamilyFromPath = (path) => {
    const p = canonicalizePath(path);
    const entries = Object.keys(ORIGIN_PREFIXES).sort((a, b) => b.length - a.length);
    for (let i = 0; i < entries.length; i += 1) {
      const prefix = entries[i];
      if (p === prefix || p.startsWith(prefix)) return ORIGIN_PREFIXES[prefix];
    }
    return null;
  };
  const isChromePath = (path) => {
    const p = canonicalizePath(path);
    if (!p || p === '/') return true;
    for (let i = 0; i < CHROME_PREFIXES.length; i += 1) {
      const prefix = CHROME_PREFIXES[i];
      if (p === prefix || p.startsWith(prefix)) return true;
    }
    return false;
  };
  const assetIdFromPath = (path) => {
    const segs = canonicalizePath(path).split('/').filter(Boolean);
    return segs.length ? segs[segs.length - 1].slice(0, 80) : '';
  };
  // Arquivo do proprio site (canonicalizePath fecha o caminho com barra).
  const DOWNLOAD_PATH = /\.(?:xlsx|docx|pdf|csv|zip|dwg|dxf|ifc)\/$/i;
  const canonicalizeDestination = (href) => {
    const raw = String(href || '').trim();
    if (!raw) return { kind: 'empty', path: '' };
    const lower = raw.toLowerCase();
    if (lower.startsWith('mailto:')) return { kind: 'email', path: '' };
    if (lower.startsWith('tel:') || lower.startsWith('sms:')) return { kind: 'tel', path: '' };
    if (/wa\.me|whatsapp\.com/i.test(raw)) return { kind: 'whatsapp', path: '' };
    if (lower.startsWith('blob:')) return { kind: 'download', path: '' };
    const host = hostFromHref(raw);
    if (host && !isConfengeHost(host)) return { kind: 'external', path: '' };
    const path = canonicalizePath(raw.startsWith('/') || /^https?:/i.test(raw) || raw.startsWith('//') ? raw : `/${raw}`);
    if (!path) return { kind: 'empty', path: '' };
    if (looksLikePiiValue(path, 'destination_path')) return { kind: 'pii', path: '' };
    if (DOWNLOAD_PATH.test(path)) return { kind: 'download', path };
    return { kind: 'internal', path };
  };
  const classifyTransition = (input) => {
    const href = input && input.href != null ? String(input.href) : '';
    const originPath = canonicalizePath((input && (input.origin_path || input.originPath)) || '');
    const attrs = (input && (input.attributes || input.attrs)) || {};
    const family = originFamilyFromPath(originPath);
    const dest = canonicalizeDestination(href);
    if (dest.kind === 'whatsapp') return { kind: 'whatsapp', event: 'whatsapp_click' };
    if (dest.kind === 'email') return { kind: 'email', event: 'email_click' };
    if (dest.kind === 'tel' || dest.kind === 'external') {
      return { kind: dest.kind, event: 'outbound_click' };
    }
    if (dest.kind === 'pii' || dest.kind === 'empty') return { kind: dest.kind, event: null };
    if (dest.kind === 'download') return { kind: 'download', event: 'cta_click', destination_path: dest.path };
    if (/#contato/.test(href) || /^\/\?tema=/.test(href)) return { kind: 'contact', event: 'cta_click' };
    if (!family) return { kind: 'not_transition', event: null, origin_family: null, origin_path: originPath };
    const knownId = Object.prototype.hasOwnProperty.call(CANONICAL_DESTINATIONS, dest.path)
      ? CANONICAL_DESTINATIONS[dest.path]
      : null;
    const destFamily = originFamilyFromPath(dest.path);
    if (!knownId && (destFamily || isChromePath(dest.path))) {
      return { kind: 'not_transition', event: null, origin_family: family, origin_path: originPath };
    }
    return {
      kind: 'transition',
      event: 'content_to_service',
      origin_family: family,
      origin_path: originPath,
      source_path: originPath,
      source_asset_id: String(attrs.source_asset_id || attrs.asset_id || '').slice(0, 80) || assetIdFromPath(originPath),
      source_asset_family: String(attrs.source_asset_family || attrs.asset_family || '').slice(0, 80) || family,
      destination_path: dest.path,
      destination_service_id: knownId || UNKNOWN_SERVICE,
      cta_id: String(attrs.cta_id || '').slice(0, 80) || 'unspecified',
      route_family: String(attrs.route_family || '').slice(0, 80) || 'unspecified',
    };
  };
  const makeEventId = () => {
    const sid = getSessionId().replace(/[^a-z0-9]/gi, '').slice(0, 8) || 'anon';
    return `e-${sid}-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`;
  };
  const whatsappProtocolFromEventId = (eventId) => {
    const compact = String(eventId || '').replace(/[^a-z0-9]/gi, '').toUpperCase();
    return `CFG-WA-${compact.slice(-8).padStart(8, '0')}`;
  };
  const appendWhatsappProtocol = (el, eventId) => {
    if (!el || typeof el.getAttribute !== 'function' || typeof el.setAttribute !== 'function') return '';
    const href = String(el.getAttribute('href') || '');
    if (!/^https:\/\/(?:wa\.me|api\.whatsapp\.com)\//i.test(href)) return '';
    const split = href.indexOf('?');
    const base = split === -1 ? href : href.slice(0, split);
    const params = new URLSearchParams(split === -1 ? '' : href.slice(split + 1));
    const protocol = whatsappProtocolFromEventId(eventId);
    const cleanMessage = String(params.get('text') || '')
      .replace(/\s*Protocolo CONFENGE:\s*CFG-WA-[A-Z0-9]{8}\s*$/i, '')
      .trim();
    params.set('text', `${cleanMessage}${cleanMessage ? '\n' : ''}Protocolo CONFENGE: ${protocol}`);
    el.setAttribute('href', `${base}?${params.toString()}`);
    el.setAttribute('data-whatsapp-protocol', protocol);
    return protocol;
  };

  window.__CONFENGE_EVENT_CONTRACT.classifyTransition = classifyTransition;
  window.__CONFENGE_EVENT_CONTRACT.appendWhatsappProtocol = appendWhatsappProtocol;

  // Decorative reveal only. Never throw: missing window.setTimeout must not abort form/analytics.
  const scheduleIdle = (fn) => {
    const run = () => { try { fn(); } catch (_) { /* non-critical */ } };
    try {
      if (typeof window.requestIdleCallback === 'function') {
        window.requestIdleCallback(run, { timeout: 2500 });
        return;
      }
    } catch (_) { /* ignore */ }
    const later = (typeof window.setTimeout === 'function' && window.setTimeout)
      || (typeof setTimeout === 'function' && setTimeout);
    if (typeof later === 'function') {
      later(run, 1);
      return;
    }
    run();
  };

  const init = () => {
