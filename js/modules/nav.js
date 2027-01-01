/* MODULE nav — header / mobile navigation (SYS-03)
 * Runtime: assembled into /script.js. Do not load alone.
 */
    // #611 (A02) — a situacao escolhida na home decide o proximo passo.
    // Obra publica do lado da empresa contratada continua na escada publicada
    // (offer-fit). Nenhuma outra situacao entra nessa escada por omissao: sem
    // esta tabela, stageToJourney devolvia 'operacao' e uma pericia, uma
    // demanda de SST ou um projeto viravam, em silencio, jornada B2G.
    const HOME_SITUATIONS = {
      'projetos-prontos': {
        journey: 'projeto', ladder: false,
        next_step: 'A equipe confere a disponibilidade e conversa com você sobre a casa e o terreno.',
        detail: 'A consulta não gera cobrança. Preço, prazo e escopo são definidos antes da contratação.',
        route: '/projetos-prontos/', route_label: 'Consultar projetos residenciais',
        whatsapp: 'Olá, CONFENGE. Quero consultar um projeto residencial e sua adequação ao meu terreno.',
        placeholder: 'Se quiser, conte como imagina a casa. Não inclua documentos ou dados sensíveis.',
      },
      'pesquisa de mercado': {
        journey: 'outro',
        ladder: false,
        next_step: 'Conte a decisão que precisa tomar. Definimos o recorte, os insumos e a entrega do estudo antes da proposta.',
        detail: 'Produto, território e utilização institucional entram quando ajudarem a delimitar o trabalho. Carteiras e documentos confidenciais seguem por canal reservado.',
        route: '/inteligencia/',
        route_label: 'Ver inteligência de mercado',
        whatsapp: 'Olá, CONFENGE. Quero solicitar uma pesquisa de mercado para a minha decisão.',
        placeholder: 'Que decisão você precisa tomar? Se souber, informe produto, território e uso do estudo.',
      },
      'projeto, revisão ou compatibilização': {
        journey: 'projeto',
        ladder: false,
        next_step: 'Conte a finalidade, o que já existe de projeto e o que precisa ficar definido. A CONFENGE prepara a proposta de elaboração, revisão ou compatibilização das disciplinas necessárias.',
        detail: 'Compartilhe referências técnicas não sigilosas por e-mail ou WhatsApp; documentos confidenciais seguem por envio reservado.',
        route: '/projetos/',
        route_label: 'Ver projeto, revisão e compatibilização',
        whatsapp: 'Olá, CONFENGE. Preciso de projeto, revisão ou compatibilização e quero explicar a situação.',
        placeholder: 'Finalidade, o que já existe de projeto e o que precisa ficar definido.',
      },
      'quantitativos ou orçamento': {
        journey: 'orcamento',
        ladder: false,
        next_step: 'Conte o que precisa ser quantificado ou orçado e em que fase o projeto está. A resposta diz de que base o quantitativo pode sair e o que falta para ele fechar.',
        detail: 'Compartilhe referências técnicas não sigilosas por e-mail ou WhatsApp; documentos confidenciais seguem por envio reservado.',
        route: '/quantitativos-orcamento-obras/',
        route_label: 'Ver quantitativos e orçamento de obra',
        whatsapp: 'Olá, CONFENGE. Preciso de quantitativos ou orçamento e quero explicar em que fase o projeto está.',
        placeholder: 'O que precisa ser quantificado ou orçado e em que fase o projeto está.',
      },
      'obra ou imóvel para inspecionar ou documentar': {
        journey: 'obra',
        ladder: false,
        next_step: 'Conte o que aparece na obra ou no imóvel e para que o registro vai servir. A resposta diz se cabe inspeção, diagnóstico ou documentação técnica e o que precisa ser visto no local.',
        detail: 'Compartilhe referências técnicas não sigilosas por e-mail ou WhatsApp; documentos confidenciais seguem por envio reservado.',
        route: '/servicos/#servico-diagnostico',
        route_label: 'Ver inspeção, diagnóstico e documentação',
        whatsapp: 'Olá, CONFENGE. Tenho uma obra ou imóvel para inspecionar, diagnosticar ou documentar e quero explicar a situação.',
        placeholder: 'O que aparece na obra ou no imóvel e para que o registro vai servir.',
      },
      // BOFU-FECHAMENTO-20260919 (B-05): pericia/assistencia e avaliacao de
      // imovel sao familias distintas (REQUEST_CONFLICT_CHECK vs
      // REQUEST_FORMAL_VALUATION_SCOPE). Quem quer avaliar um imovel nao
      // recebe orientacao de disputa (processo, dados medicos, partes) nem o
      // link da secao de pericia. A chave abaixo e o value da <option> da
      // home; a opcao 'avaliação de imóvel' e adicionada ao HTML pelo
      // workstream da home (o resolvedor ja a reconhece).
      'perícia, assistência técnica ou avaliação': {
        journey: 'pericia',
        ladder: false,
        next_step: 'Conte o que precisa ser provado e em que papel técnico você precisa de apoio. A CONFENGE conversa com você sobre a atuação técnica e prepara a proposta.',
        detail: 'Compartilhe referências técnicas não sigilosas por e-mail ou WhatsApp; documentos confidenciais seguem por envio reservado.',
        route: '/servicos/#servico-pericia',
        route_label: 'Ver perícia e assistência técnica',
        whatsapp: 'Olá, CONFENGE. Preciso de perícia ou assistência técnica e quero explicar a situação.',
        placeholder: 'O que precisa ser provado e em que papel técnico você precisa de apoio.',
      },
      'avaliação de imóvel': {
        journey: 'avaliacao',
        ladder: false,
        next_step: 'Conte a finalidade da avaliação, o tipo de imóvel e a data-base. A resposta diz qual trabalho de avaliação atende, o que você recebe e o que precisa ser levantado.',
        detail: 'Compartilhe referências técnicas não sigilosas por e-mail ou WhatsApp; documentos confidenciais seguem por envio reservado.',
        route: '/servicos/#servico-avaliacao',
        route_label: 'Ver avaliação de imóvel',
        whatsapp: 'Olá, CONFENGE. Preciso de avaliação de imóvel e quero explicar a finalidade.',
        placeholder: 'A finalidade da avaliação, o tipo de imóvel e a data-base.',
      },
      'segurança do trabalho': {
        journey: 'sst',
        ladder: false,
        next_step: 'Conte a situação de risco e o que já existe de documentação interna. A CONFENGE organiza a proposta de documentação e apoio técnico.',
        detail: 'Compartilhe referências técnicas não sigilosas por e-mail ou WhatsApp; documentos confidenciais seguem por envio reservado.',
        route: '/servicos/#servico-sst',
        route_label: 'Ver segurança do trabalho',
        whatsapp: 'Olá, CONFENGE. Tenho uma situação de segurança do trabalho e quero explicar o que está acontecendo.',
        placeholder: 'A situação de risco e o que já existe de documentação interna.',
      },
      'planejamento de órgão público': {
        journey: 'orgao',
        ladder: false,
        next_step: 'Conte o que o órgão precisa preparar e em que etapa está. A resposta diz o apoio técnico que cabe nessa etapa e o que você recebe.',
        detail: 'Compartilhe referências técnicas não sigilosas por e-mail ou WhatsApp; documentos confidenciais seguem por envio reservado.',
        route: '/servicos/#servico-obras-publicas',
        route_label: 'Ver a frente de obras públicas',
        whatsapp: 'Olá, CONFENGE. Sou de um órgão público e quero explicar em que etapa está o planejamento da obra.',
        placeholder: 'O que o órgão precisa preparar e em que etapa está.',
      },
      'ainda não sei qual serviço': {
        journey: 'outro',
        ladder: false,
        next_step: 'Conte o que precisa avançar e o que já existe. A resposta diz qual trabalho atende, o que você recebe e o que falta para delimitar a proposta.',
        detail: 'Compartilhe referências técnicas não sigilosas por e-mail ou WhatsApp; documentos confidenciais seguem por envio reservado.',
        route: '/servicos/',
        route_label: 'Ver os serviços de engenharia',
        whatsapp: 'Olá, CONFENGE. Ainda não sei qual serviço preciso e quero explicar a situação para ser orientado.',
        placeholder: 'O que precisa avançar e o que já existe hoje.',
      },
      'outro': {
        journey: 'outro',
        ladder: false,
        next_step: 'Conte a situação em poucas linhas. A resposta diz qual trabalho de engenharia a resolve, o que você recebe e qual é o próximo passo.',
        detail: 'Compartilhe referências técnicas não sigilosas por e-mail ou WhatsApp; documentos confidenciais seguem por envio reservado.',
        route: '/servicos/',
        route_label: 'Ver as situações que a CONFENGE atende',
        whatsapp: 'Olá, CONFENGE. Quero explicar uma situação técnica e entender qual trabalho de engenharia a resolve.',
        placeholder: 'A situação em poucas linhas.',
      },
      'problema urgente em contrato': { journey: 'contrato', ladder: true },
      'edital ou proposta em análise': { journey: 'edital', ladder: true },
      'estruturando a operação no mercado público': { journey: 'operacao', ladder: true },
      'escolhendo oportunidades': { journey: 'operacao', ladder: true },
      'contrato em execução': { journey: 'contrato', ladder: true },
    };
    const homeSituation = (stageValue) => {
      const key = String(stageValue == null ? '' : stageValue).trim().toLowerCase();
      if (!key) return null;
      const found = HOME_SITUATIONS[key];
      if (!found) return null;
      return Object.assign({ stage: key }, found);
    };
    if (typeof window !== 'undefined') {
      window.confengeHomeSituation = homeSituation;
      window.CONFENGE_HOME_SITUATIONS = HOME_SITUATIONS;
    }

    // BEGIN SHARED SITE MENU (also used in the offline BIM workspace)
    const toggle = document.querySelector('.menu-toggle');
    const menu = document.querySelector('.mobile-nav');
    const projectMenu = document.querySelector('.pp-mobile');
    const projectToggle = projectMenu?.querySelector(':scope > summary');
    const projectPanel = projectMenu?.querySelector(':scope > nav');
    const discoveryHeader = document.querySelector('.site-header:has(.nav-group), .pp-header:has(.nav-group)');
    const headerNavigationOffset = () => {
      if (!discoveryHeader) return 0;
      const position = window.getComputedStyle(discoveryHeader).position;
      if (position !== 'sticky' && position !== 'fixed') return 0;
      const height = discoveryHeader.getBoundingClientRect().height;
      return height > 0 ? Math.ceil(height) + 16 : 0;
    };
    const updateHeaderHeight = () => {
      if (!discoveryHeader) return;
      document.documentElement.style.setProperty('--site-header-height', `${Math.max(0, headerNavigationOffset() - 16)}px`);
    };
    updateHeaderHeight();
    if (discoveryHeader && typeof ResizeObserver === 'function') {
      new ResizeObserver(updateHeaderHeight).observe(discoveryHeader);
    }
    const navGroups = [...document.querySelectorAll('details[data-nav-group]')];
    const groupToggle = (group) => group.querySelector(':scope > summary');
    const syncGroupState = (group) => groupToggle(group)?.setAttribute('aria-expanded', String(group.open));
    const closeGroup = (group, returnFocus = false) => {
      group.open = false;
      syncGroupState(group);
      if (returnFocus) groupToggle(group)?.focus();
    };
    const visibleNavigationControl = (element) => {
      if (!element) return false;
      if (element.closest('[hidden], [inert]') || !element.getClientRects().length) return false;
      if (window.getComputedStyle(element).visibility === 'hidden') return false;
      // Some engines give descendants of closed details a non-null offsetParent.
      // Only that details element's own summary belongs in the tab sequence.
      for (let details = element.closest('details'); details; details = details.parentElement?.closest('details')) {
        if (!details.open && !details.querySelector(':scope > summary')?.contains(element)) return false;
      }
      return true;
    };
    const navigationFocusable = (root) => [...root.querySelectorAll(
      'a[href], button:not([disabled]), summary, input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
    )].filter((element) => element.tabIndex >= 0 && visibleNavigationControl(element));

    navGroups.forEach((group) => {
      syncGroupState(group);
      group.addEventListener('toggle', () => {
        syncGroupState(group);
        if (!group.open) return;
        const navigation = group.closest('nav');
        navGroups.forEach((other) => {
          if (other !== group && other.open && other.closest('nav') === navigation) closeGroup(other);
        });
      });
      group.addEventListener('focusout', () => {
        window.setTimeout(() => {
          if (group.open && !group.contains(document.activeElement)) closeGroup(group);
        }, 0);
      });
    });

    const mobileContexts = [];
    if (toggle && menu) mobileContexts.push({ trigger: toggle, panel: menu, details: null });
    if (projectToggle && projectPanel) mobileContexts.push({ trigger: projectToggle, panel: projectPanel, details: projectMenu });
    let activeMobile = null;
    let inertApplied = [];
    let closeButton = null;
    let bodyWasLocked = false;
    const backdropCandidates = (context) => [...document.querySelectorAll(
      'main, footer, .whatsapp-float, .skip-link, .nav-discovery-region, .nav-discovery, .desktop-nav, .idiomas, .pp-nav, .site-head .brand, .site-head .button, header .brand, header .button, .pp-header .pp-brand, .pp-header .pp-button--compact'
    )].filter((element) => element !== context.trigger && !element.contains(context.panel) && !context.panel.contains(element));
    const closeMobile = (returnFocus = false) => {
      const context = activeMobile;
      if (!context) return;
      activeMobile = null;
      context.trigger.setAttribute('aria-expanded', 'false');
      context.trigger.setAttribute('aria-label', 'Abrir menu');
      context.panel.classList.remove('is-open');
      context.panel.removeAttribute('role');
      context.panel.removeAttribute('aria-modal');
      if (context.details) context.details.open = false;
      context.panel.querySelectorAll('details[data-nav-group][open]').forEach((group) => closeGroup(group));
      if (closeButton?.parentNode === context.panel) closeButton.remove();
      inertApplied.forEach((element) => element.removeAttribute('inert'));
      inertApplied = [];
      if (!bodyWasLocked) document.body.classList.remove('menu-open');
      if (returnFocus) context.trigger.focus();
    };
    const ensureCloseButton = () => {
      if (closeButton) return closeButton;
      closeButton = document.createElement('button');
      closeButton.type = 'button';
      closeButton.className = 'mobile-nav__close';
      closeButton.setAttribute('aria-label', 'Fechar menu');
      closeButton.textContent = 'Fechar';
      closeButton.addEventListener('click', () => closeMobile(true));
      return closeButton;
    };
    const openMobile = (context) => {
      if (activeMobile === context) return;
      if (activeMobile) closeMobile();
      activeMobile = context;
      bodyWasLocked = document.body.classList.contains('menu-open');
      context.trigger.setAttribute('aria-expanded', 'true');
      context.trigger.setAttribute('aria-label', 'Fechar menu');
      context.panel.classList.add('is-open');
      context.panel.setAttribute('role', 'dialog');
      context.panel.setAttribute('aria-modal', 'true');
      context.panel.insertBefore(ensureCloseButton(), context.panel.firstChild);
      if (context.details) context.details.open = true;
      document.body.classList.add('menu-open');
      // Restore only the inert state owned by this menu; other dialogs keep theirs.
      inertApplied = backdropCandidates(context).filter((element) => !element.hasAttribute('inert'));
      inertApplied.forEach((element) => element.setAttribute('inert', ''));
      closeButton.focus();
    };
    mobileContexts.forEach((context) => {
      context.trigger.setAttribute('aria-expanded', String(Boolean(context.details?.open)));
      if (context.details) {
        // Native toggle is queued; activation must be ready for immediate Escape.
        context.trigger.addEventListener('click', (event) => {
          event.preventDefault();
          if (window.innerWidth > 1120) return;
          if (context.details.open) {
            if (activeMobile !== context) openMobile(context);
            closeMobile(true);
          } else {
            if (activeMobile === context) closeMobile();
            openMobile(context);
          }
        });
        context.details.addEventListener('toggle', () => {
          if (context.details.open && window.innerWidth <= 1120) openMobile(context);
          else if (activeMobile === context) closeMobile();
        });
      } else {
        context.trigger.addEventListener('click', () => activeMobile === context ? closeMobile(true) : openMobile(context));
      }
      context.panel.addEventListener('click', (event) => {
        if (event.target.closest('a[href]')) closeMobile();
      });
    });
    document.addEventListener('keydown', (event) => {
      if (event.defaultPrevented) return;
      if (event.key === 'Escape') {
        const openGroups = navGroups.filter((group) => group.open && visibleNavigationControl(groupToggle(group)));
        const currentGroup = openGroups.find((group) => group.contains(document.activeElement)) || openGroups[0];
        if (currentGroup) {
          event.preventDefault();
          event.stopPropagation();
          closeGroup(currentGroup, true);
          return;
        }
        if (activeMobile) {
          event.preventDefault();
          event.stopPropagation();
          closeMobile(true);
        }
        return;
      }
      if (event.key !== 'Tab' || !activeMobile) return;
      const focusable = navigationFocusable(activeMobile.panel);
      if (!focusable.length) return;
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (!activeMobile.panel.contains(document.activeElement)) {
        event.preventDefault();
        (event.shiftKey ? last : first).focus();
      } else if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    });
    document.addEventListener('click', (event) => {
      navGroups.forEach((group) => {
        if (group.open && !group.contains(event.target)) closeGroup(group);
      });
      if (activeMobile && !activeMobile.panel.contains(event.target) && !activeMobile.trigger.contains(event.target)) closeMobile(true);
    });
    window.addEventListener('resize', () => {
      updateHeaderHeight();
      if (window.innerWidth > 1120) closeMobile();
      else navGroups.forEach((group) => {
        if (group.open && group.closest('.desktop-nav, .pp-nav')) closeGroup(group);
      });
    }, { passive: true });
    const currentYear = String(new Date().getFullYear());
    document.querySelectorAll('#year').forEach((element) => {
      if (element.textContent !== currentYear) element.textContent = currentYear;
    });
    // END SHARED SITE MENU

    // Some editorial pages ship without the optional portal navigation bundle.
    if (document.querySelector('.site-header, .pp-header') &&
        !document.querySelector('script[src="/assets/portal/public-nav.js"]')) {
      void import('/assets/marketplace/discovery.js').catch(() => {});
    }

    // Journey rail progressive enhancement — all stages remain in the DOM for no-JS
    document.querySelectorAll('[data-journey-enhance]').forEach((rail) => {
      const tabs = [...rail.querySelectorAll('[data-journey-tab]')];
      const panels = [...rail.querySelectorAll('[data-journey-panel]')];
      if (!tabs.length || !panels.length) return;
      rail.setAttribute('data-enhanced', 'true');
      const activate = (id) => {
        tabs.forEach((t) => t.classList.toggle('is-active', t.getAttribute('data-journey-tab') === id));
        panels.forEach((p) => p.classList.toggle('is-active', p.getAttribute('data-journey-panel') === id));
      };
      tabs.forEach((tab) => {
        tab.addEventListener('click', (event) => {
          const id = tab.getAttribute('data-journey-tab');
          if (!id) return;
          event.preventDefault();
          activate(id);
          const panel = rail.querySelector(`[data-journey-panel="${id}"]`);
          if (panel && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
            panel.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
          }
        });
      });
    });

    // Contract-size proof selector — deliberate user control, never autorotates.
    document.querySelectorAll('[data-evidence-selector]').forEach((selector) => {
      const tabs = [...selector.querySelectorAll('[data-evidence-tab]')];
      const panels = [...selector.querySelectorAll('[data-evidence-panel]')];
      if (!tabs.length || tabs.length !== panels.length) return;

      const activateEvidence = (id, moveFocus = false) => {
        tabs.forEach((tab) => {
          const active = tab.getAttribute('data-evidence-tab') === id;
          tab.classList.toggle('is-active', active);
          tab.setAttribute('aria-selected', active ? 'true' : 'false');
          tab.setAttribute('tabindex', active ? '0' : '-1');
          if (active && moveFocus) tab.focus();
        });
        panels.forEach((panel) => {
          const active = panel.getAttribute('data-evidence-panel') === id;
          panel.classList.toggle('is-active', active);
          panel.hidden = !active;
        });
      };

      selector.setAttribute('data-enhanced', 'true');
      const initialTab = tabs.find((tab) => tab.getAttribute('aria-selected') === 'true') || tabs[0];
      activateEvidence(initialTab.getAttribute('data-evidence-tab'));
      tabs.forEach((tab, index) => {
        tab.addEventListener('click', () => {
          activateEvidence(tab.getAttribute('data-evidence-tab'));
        });
        tab.addEventListener('keydown', (event) => {
          let nextIndex = index;
          if (event.key === 'ArrowRight') nextIndex = (index + 1) % tabs.length;
          else if (event.key === 'ArrowLeft') nextIndex = (index - 1 + tabs.length) % tabs.length;
          else if (event.key === 'Home') nextIndex = 0;
          else if (event.key === 'End') nextIndex = tabs.length - 1;
          else return;
          event.preventDefault();
          activateEvidence(tabs[nextIndex].getAttribute('data-evidence-tab'), true);
        });
      });
    });

    const reveals = document.querySelectorAll('.reveal');
    if (reveals.length) scheduleIdle(() => {
      const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      if ('IntersectionObserver' in window && !reducedMotion) {
        const observer = new IntersectionObserver((entries) => entries.forEach((entry) => { if (entry.isIntersecting) { entry.target.classList.add('is-visible'); observer.unobserve(entry.target); } }), { threshold: .08, rootMargin: '0px 0px -35px' });
        reveals.forEach((el) => observer.observe(el));
      } else reveals.forEach((el) => el.classList.add('is-visible'));
    });

    const search = document.getElementById('content-search');
    const items = [...document.querySelectorAll('[data-content-item]')];
    const count = document.getElementById('content-results');
    const filters = [...document.querySelectorAll('[data-filter]')];
    let activeFilter = 'all';
    let lastSearchTerm = '';
    const apply = () => {
      const q = normalize(search?.value || ''); let visible = 0;
      items.forEach((item) => {
        const matchesText = !q || normalize(item.dataset.search || item.textContent).includes(q);
        const matchesFilter = activeFilter === 'all' || item.dataset.priority === activeFilter;
        item.hidden = !(matchesText && matchesFilter); if (!item.hidden) visible += 1;
      });
      if (count) count.textContent = `${visible} conteúdo${visible === 1 ? '' : 's'} encontrado${visible === 1 ? '' : 's'}`;
      if (search && q && q !== lastSearchTerm && q.length >= 3) {
        lastSearchTerm = q;
        track('internal_search', {
          content_cluster: 'conteudos',
          // hash length only — do not send raw query (may be sensitive)
          query_len: q.length,
          results_count: visible,
        });
      }
    };
    search?.addEventListener('input', apply);
    filters.forEach((button) => button.addEventListener('click', () => { filters.forEach((b) => b.classList.remove('is-active')); button.classList.add('is-active'); activeFilter = button.dataset.filter || 'all'; apply(); }));

    // Lead attribution: ?tema= & ?origem= + pSEO context (URL → sessionStorage)
    const searchParams = new URLSearchParams((window.location && window.location.search) || '');
    const hashParams = window.location.hash.includes('?')
      ? new URLSearchParams(window.location.hash.split('?')[1] || '')
      : new URLSearchParams();
    const PSEO_ATTR_KEYS = [
      'pseo_page_id', 'page_type', 'archetype', 'segment', 'region',
      'agency_id', 'intent', 'source_run_id', 'dataset_hash', 'cta_position',
      'origem', 'origin_url', 'landing_url',
      'route_family', 'cta_id', 'asset_id', 'correlation_id', 'referrer',
      'utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term',
      'analysis_id', 'evidence_pack_version', 'asset_family', 'query_class',
      'jornada', 'tema', 'snap', 'intent_kind',
      // BOFU-FECHAMENTO-20260919 (A-05): a ferramenta de prontidao entrega o
      // recorte (intent_family) na URL do formulario; sem esta chave o contexto
      // era descartado no pouso. Toda chave desta lista vira campo oculto em
      // TODO formulario da sessao e vai no POST sem filtro (form.js/FormData),
      // por isso NUNCA incluir aqui um gatilho da triagem adaptativa do
      // servidor (need_code, intake_version, intake_contract_version,
      // intake_mode): adaptive-intake.isAdaptivePayload desviaria o lead da
      // home/pilares para a triagem e o rejeitaria inteiro (422/503).
      'intent_family',
    ];
    // BOFU-FECHAMENTO-20260919 (MEDICAO-01): `referrer` e first-touch. Antes
    // ficava fora desta lista e era reescrito a cada salto interno: Google ->
    // artigo -> formulario do pilar chegava ao servidor com o referrer do
    // proprio confenge.com.br e origin_class=direct_or_unknown.
    const FIRST_TOUCH_KEYS = [
      'origem', 'origin_url', 'landing_url', 'landing_page', 'referrer',
      'utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term',
    ];
    const UTM_KEYS = FIRST_TOUCH_KEYS.filter((k) => k.startsWith('utm_'));
    const ORIGIN_KEYS = ['origem', 'origin_url', 'landing_url', 'landing_page'];
    const isConfengeHostName = (host) => {
      const h = String(host || '').toLowerCase().replace(/^www\./, '').replace(/:\d+$/, '');
      return h === 'confenge.com.br' || h === 'localhost' || h === '127.0.0.1';
    };
    const referrerHostName = (raw) => {
      try {
        if (typeof URL === 'function') return new URL(raw).hostname;
      } catch (_) { /* fall through */ }
      const m = /^https?:\/\/([^/?#:]+)/i.exec(raw);
      return m ? m[1] : '';
    };
    const isInternalReferrer = (ref) => {
      const raw = String(ref || '');
      if (!raw) return false;
      return isConfengeHostName(referrerHostName(raw));
    };
    const mergeFirstTouch = (prior, incoming, opts) => {
      const stored = prior && typeof prior === 'object' ? prior : {};
      const next = incoming && typeof incoming === 'object' ? incoming : {};
      const internal = Boolean(opts && opts.internalReferrer);
      const hasOrigin = ORIGIN_KEYS.some((k) => stored[k]);
      const out = { ...stored };
      Object.keys(next).forEach((k) => {
        const v = next[k];
        if (v == null || v === '') return;
        if (ORIGIN_KEYS.includes(k) && hasOrigin) return;
        if (FIRST_TOUCH_KEYS.includes(k) && stored[k]) return;
        if (UTM_KEYS.includes(k) && internal) return;
        out[k] = v;
      });
      if (!out.origem) {
        const fallback = out.origin_url || out.landing_url || out.landing_page || '';
        if (fallback) out.origem = fallback;
      }
      return out;
    };
    const ROUTE_FAMILY_BY_PREFIX = [
      ['/engenharia-condominios/', 'engenharia-condominios'],
      ['/inspecao-diagnostico-edificacoes/', 'inspecao-diagnostico-edificacoes'],
      ['/assistencia-tecnica-pericial-engenharia/', 'assistencia-tecnica-pericial-engenharia'],
      ['/avaliacao-imoveis-urbanos/', 'avaliacao-imoveis-urbanos'],
      ['/assistencia-tecnica-pericia-trabalhista/', 'assistencia-tecnica-pericia-trabalhista'],
      ['/defesa-margem-contratos-publicos/', 'margin-defense'],
      ['/reequilibrio-obras-publicas/', 'reequilibrio'],
      ['/aditivos-obras-publicas/', 'aditivos'],
      ['/medicoes-glosas-obras-publicas/', 'medicoes-glosas'],
      ['/atrasos-prorrogacao-obras-publicas/', 'atrasos'],
      ['/conteudos/matriz-de-riscos-reequilibrio-economico-financeiro/', 'matriz-riscos'],
      ['/conteudos/atraso-pagamento-contrato-publico-suspender/', 'atraso-pagamento'],
      ['/conteudos/bdi-diferenciado-obra-publica/', 'bdi'],
      ['/analises-contratos-publicos/', 'analise-tecnica-contrato'],
    ];
    const routeFamilyFromPath = (pathname) => {
      const p = String(pathname || '/');
      const hit = ROUTE_FAMILY_BY_PREFIX.find(([prefix]) => p === prefix || p.startsWith(prefix));
      return hit ? hit[1] : '';
    };
    const newCorrelationId = () => {
      try {
        if (window.crypto && typeof window.crypto.randomUUID === 'function') {
          return window.crypto.randomUUID();
        }
      } catch (_) { /* ignore */ }
      return `c-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`;
    };
    const PSEO_STORAGE_KEY = 'confenge_pseo_attribution';
    const isUuidLike = (s) => /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(s);
    const isPhoneLike = (s) => {
      const compact = String(s || '').replace(/[\s()-]/g, '');
      return /^\+?\d{10,15}$/.test(compact);
    };
    const sanitizeAttr = (val, key) => {
      if (val == null) return '';
      const s = String(val).slice(0, 180);
      if (!s) return '';
      if (/@/.test(s)) return '';
      // correlation ids / UUIDs are not PII — UUID last group is 12 hex digits
      if (key === 'correlation_id' || isUuidLike(s) || s.startsWith('c-')) return s;
      if (isPhoneLike(s)) return '';
      return s;
    };
    // A browser may deny sessionStorage even during a same-origin navigation.
    // This one-hop fallback carries only public CTA metadata and is consumed
    // immediately on the destination; visitor-entered fields never enter it.
    const PUBLIC_CONTEXT_NAME = 'confenge:public-context:';
    const PUBLIC_CONTEXT_KEYS = ['jornada', 'tema', 'route_family', 'asset_id', 'origem', 'origin_url', 'landing_url'];
    const publicContextPath = (p) => String(p || '/').replace(/\/?$/, '/');
    const takePublicContext = () => {
      try {
        const raw = String(window.name || '');
        if (!raw.startsWith(PUBLIC_CONTEXT_NAME)) return {};
        window.name = '';
        const saved = JSON.parse(raw.slice(PUBLIC_CONTEXT_NAME.length));
        const savedAt = Number(saved && saved.saved_at);
        const age = Date.now() - savedAt;
        const sourcePath = String(saved && saved.source_path || '');
        const sourceHost = String(saved && saved.source_host || '').toLowerCase().replace(/^www\./, '');
        const sourceOrigin = String(saved && saved.source_origin || '');
        let referrer = null;
        try { referrer = new URL(document.referrer || ''); } catch (_) { /* rejected below */ }
        if (!saved || typeof saved !== 'object'
          || !Number.isFinite(savedAt) || age < 0 || age > 10 * 60 * 1000
          || !sourcePath.startsWith('/') || /[?#]/.test(sourcePath)
          || sourcePath !== publicContextPath(sourcePath)
          || !isConfengeHostName(sourceHost)
          || !referrer || !isConfengeHostName(referrer.hostname)
          || !sourceOrigin || referrer.origin !== sourceOrigin || sourceOrigin !== window.location.origin
          || String(referrer.hostname).toLowerCase().replace(/^www\./, '') !== sourceHost
          || publicContextPath(referrer.pathname) !== sourcePath
          || publicContextPath(saved.path) !== publicContextPath(window.location.pathname)) return {};
        const context = {};
        PUBLIC_CONTEXT_KEYS.forEach((key) => {
          const value = sanitizeAttr(saved.context && saved.context[key], key);
          if (value) context[key] = value;
        });
        return context;
      } catch (_) { return {}; }
    };
    const rememberPublicContextForRoute = (a, incoming) => {
      try {
        const target = new URL(a.getAttribute('href') || '', window.location.href);
        if (!isConfengeHostName(target.hostname)
          || publicContextPath(target.pathname) === publicContextPath(window.location.pathname)
          || window.name) return;
        const context = {};
        PUBLIC_CONTEXT_KEYS.forEach((key) => {
          const value = sanitizeAttr(incoming && incoming[key], key);
          if (value) context[key] = value;
        });
        if (!Object.keys(context).length) return;
        const sourceHost = String(window.location.hostname || '').toLowerCase().replace(/^www\./, '');
        const sourceOrigin = String(window.location.origin || '');
        if (!isConfengeHostName(sourceHost) || !sourceOrigin || target.origin !== sourceOrigin) return;
        window.name = `${PUBLIC_CONTEXT_NAME}${JSON.stringify({
          path: publicContextPath(target.pathname), source_path: publicContextPath(window.location.pathname),
          source_host: sourceHost, source_origin: sourceOrigin, context, saved_at: Date.now(),
        })}`;
      } catch (_) { /* unavailable */ }
    };
    const firstNonEmpty = (key, ...vals) => {
      for (const val of vals) {
        const s = sanitizeAttr(val, key);
        if (s) return s;
      }
      return '';
    };
    const readStoredPseo = () => {
      try {
        const raw = sessionStorage.getItem(PSEO_STORAGE_KEY);
        if (!raw) return {};
        const parsed = JSON.parse(raw);
        return parsed && typeof parsed === 'object' ? parsed : {};
      } catch (_) { return {}; }
    };
    const sessionValue = (key) => {
      try { return sessionStorage.getItem(key) || ''; } catch (_) { return ''; }
    };
    const writeStoredPseo = (obj) => {
      try {
        const prior = readStoredPseo();
        const sessionStarted = Boolean(
          prior.landing_url || prior.origem || prior.origin_url || prior.landing_page,
        );
        const merged = mergeFirstTouch(prior, obj, { internalReferrer: sessionStarted });
        const clean = {};
        Object.keys(merged || {}).forEach((k) => {
          if (!PSEO_ATTR_KEYS.includes(k) && k !== 'saved_at') return;
          const v = sanitizeAttr(merged[k], k);
          if (v) clean[k] = v;
        });
        if (Object.keys(clean).length) {
          clean.saved_at = String(Date.now());
          sessionStorage.setItem(PSEO_STORAGE_KEY, JSON.stringify(clean));
        }
        return true;
      } catch (_) { return false; }
    };
    // Capture attribution from URL into sessionStorage (survives home form landing).
    // Only allowlisted keys persist — arbitrary query params are dropped.
    // First-touch: empty values on the current page must not wipe a stored landing/family.
    const storedPrior = readStoredPseo();
    const publicContext = takePublicContext();
    const internalNav = isInternalReferrer(typeof document !== 'undefined' ? document.referrer : '');
    const fromUrl = {};
    PSEO_ATTR_KEYS.forEach((name) => {
      if (UTM_KEYS.includes(name) && (internalNav || storedPrior[name])) return;
      const v = searchParams.get(name) || hashParams.get(name);
      if (v) {
        const s = sanitizeAttr(v, name);
        if (s) fromUrl[name] = s;
      }
    });
    Object.keys(publicContext).forEach((name) => {
      if (!fromUrl[name]) fromUrl[name] = publicContext[name];
    });
    const tema = searchParams.get('tema') || hashParams.get('tema') || publicContext.tema;
    if (tema) {
      const t = sanitizeAttr(tema, 'tema');
      if (t) fromUrl.tema = t;
    }
    const jornada = searchParams.get('jornada') || hashParams.get('jornada') || publicContext.jornada;
    if (jornada) {
      const j = sanitizeAttr(jornada, 'jornada');
      if (j) fromUrl.jornada = j;
    }
    const bodyDs = (document.body && document.body.dataset) || {};
    const pathFamily = routeFamilyFromPath(window.location.pathname || '/');
    const currentFamily = firstNonEmpty('route_family', fromUrl.route_family, bodyDs.routeFamily, pathFamily);
    if (currentFamily) fromUrl.route_family = currentFamily;
    else if (storedPrior.route_family) fromUrl.route_family = storedPrior.route_family;
    const currentAsset = firstNonEmpty('asset_id', fromUrl.asset_id, bodyDs.assetId);
    if (currentAsset) fromUrl.asset_id = currentAsset;
    else if (storedPrior.asset_id) fromUrl.asset_id = storedPrior.asset_id;
    const currentAnalysis = firstNonEmpty('analysis_id', fromUrl.analysis_id, bodyDs.analysisId);
    if (currentAnalysis) fromUrl.analysis_id = currentAnalysis;
    else if (storedPrior.analysis_id) fromUrl.analysis_id = storedPrior.analysis_id;
    const currentPack = firstNonEmpty(
      'evidence_pack_version',
      fromUrl.evidence_pack_version,
      bodyDs.evidencePackVersion,
    );
    if (currentPack) fromUrl.evidence_pack_version = currentPack;
    else if (storedPrior.evidence_pack_version) fromUrl.evidence_pack_version = storedPrior.evidence_pack_version;
    const currentAssetFamily = firstNonEmpty('asset_family', fromUrl.asset_family, bodyDs.assetFamily);
    if (currentAssetFamily) fromUrl.asset_family = currentAssetFamily;
    else if (storedPrior.asset_family) fromUrl.asset_family = storedPrior.asset_family;
    const currentCta = firstNonEmpty('cta_id', fromUrl.cta_id, bodyDs.ctaId);
    if (currentCta) fromUrl.cta_id = currentCta;
    else if (storedPrior.cta_id) fromUrl.cta_id = storedPrior.cta_id;
    fromUrl.landing_url = firstNonEmpty(
      'landing_url',
      fromUrl.landing_url,
      storedPrior.landing_url,
      window.location.pathname || '/',
    );
    if (!fromUrl.origin_url && fromUrl.origem) fromUrl.origin_url = fromUrl.origem;
    fromUrl.correlation_id = firstNonEmpty(
      'correlation_id',
      fromUrl.correlation_id,
      storedPrior.correlation_id,
      newCorrelationId(),
    );
    // Um referrer do proprio site nao e origem: nao entra na sessao nem no
    // campo oculto (fromUrl vence storedPseo ao preencher o formulario), para
    // que o referrer externo guardado no primeiro salto chegue ao servidor.
    if (!fromUrl.referrer && !internalNav) {
      try { fromUrl.referrer = sanitizeAttr(document.referrer || '', 'referrer'); } catch (_) { /* ignore */ }
    }
    writeStoredPseo(mergeFirstTouch(storedPrior, fromUrl, { internalReferrer: internalNav }));
    const DATASET_TO_ATTR = {
      tema: 'tema',
      origem: 'origem',
      journey: 'jornada',
      pseoPageId: 'pseo_page_id',
      pageType: 'page_type',
      // Public CTAs expose the internal archetype as data-segment-key. Keep the
      // accepted lead contract key (`archetype`) instead of inventing a second
      // field that lead-core would drop.
      segmentKey: 'archetype',
      segment: 'segment',
      region: 'region',
      agencyId: 'agency_id',
      intent: 'intent',
      originUrl: 'origin_url',
      landingUrl: 'landing_url',
      routeFamily: 'route_family',
      ctaId: 'cta_id',
      assetId: 'asset_id',
      correlationId: 'correlation_id',
      utmSource: 'utm_source',
      utmMedium: 'utm_medium',
      utmCampaign: 'utm_campaign',
      utmContent: 'utm_content',
      utmTerm: 'utm_term',
      analysisId: 'analysis_id',
      evidencePackVersion: 'evidence_pack_version',
      assetFamily: 'asset_family',
      queryClass: 'query_class',
      ctaPosition: 'cta_position',
      snap: 'snap',
    };
    // BOFU-FECHAMENTO-20260919 (PUBLICAS-01): um CTA da propria pagina pode
    // pre-selecionar um campo do formulario de captura (mesmo padrao de
    // DATASET_TO_ATTR, mas para campos de formulario, nao para atribuicao).
    // <select>: so um valor que exista como <option>, com 'change' para a UI
    // dependente reagir; <input type=hidden>: valor gravado sem 'change' (o
    // ouvinte de #estagio do formulario reclassificaria a jornada declarada
    // no HTML, p. ex. contrato -> outro no hub). Outros controles nao sao
    // tocados. Nada persiste entre rotas: o alvo e o formulario desta pagina.
    // Seletores por campo: `estagio` so no hidden dos hubs/pilares. Na home
    // #estagio e um <select> ligado ao resolvedor de situacao: um 'change'
    // vindo de um CTA com data-estagio reclassificaria a jornada escolhida.
    const DATASET_TO_FIELD = {
      contractEvent: 'select[name="contract_event"], input[type="hidden"][name="contract_event"]',
      estagio: 'input[type="hidden"][name="estagio"]',
    };
    const applyDatasetToForm = (a) => {
      if (!form || !a || !a.dataset) return;
      Object.keys(DATASET_TO_FIELD).forEach((camel) => {
        const raw = a.dataset[camel];
        if (!raw) return;
        const value = String(raw).slice(0, 120);
        const field = form.querySelector(DATASET_TO_FIELD[camel]);
        if (!field) return;
        const tag = String(field.tagName || '').toUpperCase();
        if (tag === 'SELECT') {
          const opt = [...(field.options || [])].find((o) => o.value === value);
          if (!opt) return;
          field.value = value;
          try { field.dispatchEvent(new Event('change', { bubbles: true })); } catch (_) { /* no Event ctor */ }
          return;
        }
        field.value = value;
      });
    };
    document.addEventListener('click', (event) => {
      const a = event.target && event.target.closest && event.target.closest('a[href]');
      if (!a || !a.dataset) return;
      if (a.getAttribute('data-navigation-link') === 'true') return;
      applyDatasetToForm(a);
      rememberPreselectForRoute(a);
      const prior = readStoredPseo();
      const incoming = {};
      let wrote = false;
      Object.keys(DATASET_TO_ATTR).forEach((camel) => {
        const raw = a.dataset[camel];
        if (!raw) return;
        const key = DATASET_TO_ATTR[camel];
        if (UTM_KEYS.includes(key)) return;
        const s = sanitizeAttr(raw, key);
        if (!s) return;
        incoming[key] = s;
        wrote = true;
      });
      if (wrote && !writeStoredPseo(mergeFirstTouch(prior, incoming, { internalReferrer: true }))) {
        const publicIncoming = mergeFirstTouch(
          mergeFirstTouch(prior, fromUrl, { internalReferrer: true }),
          incoming,
          { internalReferrer: true },
        );
        if (!publicIncoming.landing_url) {
          publicIncoming.landing_url = fromUrl.landing_url || prior.landing_url || window.location.pathname || '/';
        }
        rememberPublicContextForRoute(a, publicIncoming);
      }
    }, true);
    window.confengeAttribution = {
      ALLOWLIST: PSEO_ATTR_KEYS.slice(),
      FIRST_TOUCH_KEYS: FIRST_TOUCH_KEYS.slice(),
      ORIGIN_KEYS: ORIGIN_KEYS.slice(),
      mergeFirstTouch,
      isInternalReferrer,
      sanitize: sanitizeAttr,
      pickFromSearch: (search) => {
        const params = new URLSearchParams(search || '');
        const out = {};
        PSEO_ATTR_KEYS.forEach((name) => {
          const v = params.get(name);
          if (v) {
            const s = sanitizeAttr(v);
            if (s) out[name] = s;
          }
        });
        return out;
      },
      routeFamilyFromPath,
    };
    const storedPseo = readStoredPseo();
    // A origem guardada e first-touch. A query do CTA pode identificar o
    // servico atual, mas nao substitui o artigo que iniciou a sessao. Sem
    // storage, a query continua sendo o contexto disponivel do novo contato.
    // A queda para a query crua passa pelo mesmo sanitizador.
    const origem = storedPseo.origem || fromUrl.origem
      || sanitizeAttr(searchParams.get('origem') || hashParams.get('origem'), 'origem');
    const mensagem = document.getElementById('mensagem');
    const form = document.querySelector('form[name="diagnostico-b2g"], form[name="diagnostico-confenge"]');
    // A pesquisa sob encomenda declara o recorte e, quando há amostra, a
    // evidência da própria página. A atribuição de primeiro toque ainda viaja,
    // mas o assunto de um contato anterior não é uma necessidade deste pedido.
    const ownsResearchContext = form?.getAttribute('data-intent') === 'market_research_scope'
      && form.getAttribute('data-route-family') === 'inteligencia-mercado';
    // BOFU-FECHAMENTO-20260919 (PUBLICAS-02): um CTA de OUTRA rota com
    // data-contract-event guarda {rota-alvo, evento} em sessionStorage no
    // clique (o href interno fica canonico, sem query string, como manda
    // scripts/organic/canonical_hrefs.py); na chegada, se a rota confere, o
    // evento e aplicado pelo mesmo caminho do CTA local (so valor que exista
    // como <option>) e o registro e apagado. Registro fora da rota alvo ou
    // com mais de 30 min e descartado.
    const PRESELECT_STORAGE_KEY = 'confenge_form_preselect';
    const normalizePath = (p) => String(p || '/').replace(/\/?$/, '/');
    const readPreselect = () => {
      try {
        const raw = sessionStorage.getItem(PRESELECT_STORAGE_KEY);
        sessionStorage.removeItem(PRESELECT_STORAGE_KEY);
        if (!raw) return null;
        const parsed = JSON.parse(raw);
        if (!parsed || typeof parsed !== 'object') return null;
        if (normalizePath(parsed.path) !== normalizePath(window.location.pathname)) return null;
        if (!/^[a-z_]{1,64}$/.test(String(parsed.contract_event || ''))) return null;
        if (Date.now() - Number(parsed.saved_at || 0) > 30 * 60 * 1000) return null;
        return parsed;
      } catch (_) { return null; }
    };
    const rememberPreselectForRoute = (a) => {
      const value = a && a.dataset ? a.dataset.contractEvent : '';
      if (!value || !/^[a-z_]{1,64}$/.test(String(value))) return;
      let target = '';
      try { target = new URL(a.getAttribute('href') || '', window.location.href).pathname; } catch (_) { return; }
      if (!target || normalizePath(target) === normalizePath(window.location.pathname)) return;
      try {
        sessionStorage.setItem(PRESELECT_STORAGE_KEY, JSON.stringify({ path: normalizePath(target), contract_event: String(value), saved_at: Date.now() }));
      } catch (_) { /* private mode */ }
    };
    const preselect = readPreselect();
    if (preselect) applyDatasetToForm({ dataset: { contractEvent: preselect.contract_event } });
    const ensureHidden = (fname, fval, force = false) => {
      if (!form || fval == null || fval === '') return;
      // Os dois preenchimentos pSEO (nav e form) passam por esta fronteira.
      if (ownsResearchContext && PSEO_ATTR_KEYS.includes(fname)
        && !FIRST_TOUCH_KEYS.includes(fname) && fname !== 'correlation_id') return;
      let input = form.querySelector(`input[name="${fname}"]`);
      if (!input) {
        input = document.createElement('input');
        input.type = 'hidden';
        input.name = fname;
        form.appendChild(input);
      }
      if (force || !input.value) input.value = String(fval).slice(0, 180);
    };
    const JOURNEY_ACTIONS = {
      contrato: '/obrigado-contrato',
      edital: '/obrigado-edital',
      operacao: '/obrigado-operacao',
      // Situacoes fora da escada B2G confirmam na pagina generica: ela existe,
      // carrega o protocolo e nao promete um prazo de obra publica.
      projeto: '/obrigado',
      orcamento: '/obrigado',
      obra: '/obrigado',
      pericia: '/obrigado',
      avaliacao: '/obrigado',
      sst: '/obrigado',
      orgao: '/obrigado',
      outro: '/obrigado',
    };
    const stageToJourney = (stageVal) => {
      // A tabela de situacoes vem primeiro: as regras por substring abaixo sao
      // do vocabulario de obra publica e classificariam uma pericia ou um
      // orcamento privado como jornada B2G.
      const declared = homeSituation(stageVal);
      if (declared) return declared.journey;
      const s = (stageVal || '').toLowerCase();
      if (s.includes('edital') || s.includes('proposta')) return 'edital';
      if (s.includes('contrato') || s.includes('urgente') || s.includes('glosa') || s.includes('execução') || s.includes('execucao')) return 'contrato';
      if (s.includes('operação') || s.includes('operacao') || s.includes('oportunidade') || s.includes('estrutur')) return 'operacao';
      // An undeclared visitor need must remain unclassified.  Sending it to
      // the B2G operation ladder would silently narrow the demand.
      return 'outro';
    };
    // Exportadas para que o gate execute exatamente a funcao que o formulario
    // usa, e nao uma copia. Sem isto, apagar a consulta a HOME_SITUATIONS
    // dentro de stageToJourney passaria despercebido: as regras por substring
    // voltariam a devolver 'operacao' para pericia, SST, projeto e orgao.
    if (typeof window !== 'undefined') {
      window.confengeStageToJourney = stageToJourney;
      window.CONFENGE_JOURNEY_ACTIONS = JOURNEY_ACTIONS;
    }
    const applyJourneyToForm = (journeyId, forceStage = false) => {
      if (!form || !journeyId) return;
      // Keep an unknown query/CTA journey in the generic route too.  This is
      // the same fail-safe classification used by stageToJourney above.
      const j = JOURNEY_ACTIONS[journeyId] ? journeyId : 'outro';
      ensureHidden('jornada', j, true);
      if (form.getAttribute('data-receipt-required') === 'true') {
        form.setAttribute('data-success-destination', JOURNEY_ACTIONS[j] || '/obrigado');
      } else {
        form.setAttribute('action', JOURNEY_ACTIONS[j] || '/obrigado');
      }
      const stage = form.querySelector('#estagio');
      if (stage && (forceStage || !stage.value)) {
        // Varias opcoes partilham a mesma jornada (p. ex. "contrato em
        // execucao" e "problema urgente em contrato"); vale a PRIMEIRA, e o
        // HTML lista a neutra antes da urgente -- a jornada sozinha nao
        // autoriza escolher a mais grave. Gate: test_home_conversion_contract.
        const opt = [...stage.options].find((o) => o.dataset.journey === j);
        if (opt) stage.value = opt.value;
      }
      try { form.dispatchEvent(new Event('confenge:journeychange')); } catch (_) { /* no Event ctor */ }
    };
    const automaticMessageForTheme = (theme) => `Demanda relacionada a: ${theme}.\n\nContexto:\n`;
    // CONVERSAO-20261128 (P1-3). O assunto que trouxe a pessoa ate o formulario
    // da home ja viaja no campo oculto `tema`; esta linha so o torna visivel.
    // Texto via textContent, a partir do valor saneado; nada novo e coletado.
    const NEED_CONTEXT_SELECTOR = '[data-form-need-context]';
    const removeNeedContext = () => {
      try {
        const existing = form && form.querySelector(NEED_CONTEXT_SELECTOR);
        if (existing && existing.parentNode) existing.parentNode.removeChild(existing);
      } catch (_) { /* optional */ }
    };
    const renderNeedContext = () => {
      try { paintNeedContext(); } catch (_) { /* optional: the hidden field still travels */ }
    };
    const paintNeedContext = () => {
      if (!form || ownsResearchContext) return;
      if (window.location.pathname !== '/') return;
      const theme = String(form.querySelector('input[name="tema"]')?.value || '').trim();
      // Identificadores de rota (ex.: "inspecao-diagnostico-edificacoes") nao
      // sao texto para o visitante; so um assunto legivel aparece.
      if (!theme || /^[a-z0-9]+(?:-[a-z0-9]+)+$/.test(theme)) { removeNeedContext(); return; }
      let line = form.querySelector(NEED_CONTEXT_SELECTOR);
      if (!line) {
        line = document.createElement('p');
        line.className = 'form-need-context';
        line.setAttribute('data-form-need-context', '');
        const anchor = form.querySelector('#contact-title');
        if (anchor && anchor.parentNode === form) anchor.insertAdjacentElement('afterend', line);
        else form.insertBefore(line, form.firstChild);
      }
      line.textContent = '';
      line.appendChild(document.createTextNode('Pedido sobre: '));
      const strong = document.createElement('strong');
      strong.textContent = theme.slice(0, 120);
      line.appendChild(strong);
    };
    const clearSupersededNeedContext = () => {
      // `tema` e `jornada` descrevem a necessidade que trouxe a pessoa ate a
      // home. Uma escolha manual diferente em #estagio passa a ser a
      // necessidade atual; origem, landing e UTM continuam first-touch.
      const stored = readStoredPseo();
      if (stored.tema || stored.jornada || stored.journey) {
        delete stored.tema;
        delete stored.jornada;
        delete stored.journey;
        try {
          if (Object.keys(stored).length) sessionStorage.setItem(PSEO_STORAGE_KEY, JSON.stringify(stored));
          else sessionStorage.removeItem(PSEO_STORAGE_KEY);
        } catch (_) { /* private mode */ }
      }
      const themeInput = form && form.querySelector('input[name="tema"]');
      const previousTheme = themeInput && themeInput.value;
      if (themeInput) themeInput.value = '';
      removeNeedContext();
      if (mensagem && previousTheme) {
        const automatic = automaticMessageForTheme(previousTheme);
        if (mensagem.value === automatic) mensagem.value = '';
        else if (mensagem.value.startsWith(automatic)) mensagem.value = mensagem.value.slice(automatic.length);
      }
    };
    if (form) {
      // The submitted form keeps its own capture identity. The service that
      // led to the home form travels separately, through the optional provenance
      // fields already consumed by the commercial handoff.
      const captureFamily = form.querySelector('input[name="route_family"]');
      if (window.location.pathname === '/' && captureFamily?.value === 'home') {
        const serviceFamily = fromUrl.route_family || storedPseo.route_family || '';
        const serviceAsset = fromUrl.asset_id || storedPseo.asset_id || '';
        if (serviceFamily && serviceFamily !== 'home') {
          ensureHidden('source_origin_route_family', serviceFamily);
          if (serviceAsset) ensureHidden('source_origin_asset_id', serviceAsset);
        }
      }
      const sessionId = typeof window.confengeSessionId === 'function'
        ? window.confengeSessionId()
        : '';
      ensureHidden('session_id', sessionId, true);
      // TAREFAS-01: `landing_url` e o campo canonico que cruza para o Warmbly
      // (inbound-handoff.cjs, WARMBLY-INBOUND.md); `origem` fica no store e
      // alimenta by_origem do closed-loop e as coortes de atribuicao. A home
      // pre-renderiza <input name="origem" value="/">; sem force, a origem
      // atribuida (?origem=, atributo do artigo guardado na sessao) era
      // descartada e todo lead saia '/'. Precedencia mantida: URL atual,
      // sessao, query/hash. So o marcador generico '/' (ou vazio) cede: rotas
      // que pre-renderizam a propria identidade (entregas, casos, ferramentas,
      // diagnostico-b2g-expansao) continuam valendo, pois lead-core le esse
      // valor como regra de rota.
      const origemInput = form.querySelector('input[name="origem"]');
      const origemPlaceholder = !origemInput || !origemInput.value || origemInput.value === '/';
      ensureHidden(
        'origem',
        origem || storedPseo.origem || storedPseo.origin_url || storedPseo.landing_url
          || sessionValue('confenge_landing') || window.location.pathname || '/',
        Boolean(origem) && origemPlaceholder,
      );
      ensureHidden(
        'landing_page',
        fromUrl.landing_url || storedPseo.landing_url || sessionValue('confenge_landing') || window.location.pathname || '/',
        true,
      );
      const storedUtm = storedPseo;
      const utmFromUrl = (k) => (internalNav || storedUtm[k] ? '' : searchParams.get(k));
      ensureHidden('utm_source', storedUtm.utm_source || utmFromUrl('utm_source') || sessionValue('utm_source') || '');
      ensureHidden('utm_medium', storedUtm.utm_medium || utmFromUrl('utm_medium') || sessionValue('utm_medium') || '');
      ensureHidden('utm_campaign', storedUtm.utm_campaign || utmFromUrl('utm_campaign') || sessionValue('utm_campaign') || '');
      ['utm_source', 'utm_medium', 'utm_campaign'].forEach((k) => {
        if (internalNav || storedUtm[k]) return;
        const v = searchParams.get(k);
        if (v) {
          try { sessionStorage.setItem(k, sanitizeAttr(v, k)); } catch (_) { /* private */ }
        }
      });
      try {
        if (!sessionValue('confenge_landing')) {
          sessionStorage.setItem('confenge_landing', window.location.pathname || '/');
        }
      } catch (_) { /* private */ }
      PSEO_ATTR_KEYS.forEach((name) => {
        const val = fromUrl[name] || storedPseo[name];
        if (val) ensureHidden(name, val);
      });
      // fromUrl includes the validated one-hop public-context fallback. Using
      // only query/storage here left the visible select blank when storage
      // was denied even though the hidden journey already held the service.
      const journeyParam = fromUrl.jornada || storedPseo.jornada || storedPseo.journey;
      if (!ownsResearchContext && journeyParam) applyJourneyToForm(journeyParam);
      renderNeedContext();
      const stage = form.querySelector('#estagio');
      if (stage) {
        let previousStage = stage.value || '';
        stage.addEventListener('change', () => {
          const stageChanged = Boolean(stage.value) && stage.value !== previousStage;
          previousStage = stage.value || '';
          const currentJourney = form.querySelector('#jornada-hidden, input[name="jornada"]')?.value || '';
          const hasCurrentNeed = currentJourney || form.querySelector('input[name="tema"]')?.value;
          if (stageChanged && hasCurrentNeed) {
            clearSupersededNeedContext();
          }
        });
      }
    }
    if (!ownsResearchContext && mensagem && (tema || storedPseo.tema) && !mensagem.value) {
      const t = tema || storedPseo.tema;
      mensagem.value = automaticMessageForTheme(t);
      mensagem.focus();
    }
    // #182 — fragment landings must reveal the target under the sticky header.
    // Home sections defer their layout with content-visibility (#185), so the
    // document keeps growing while the jump runs and the browser settles on a
    // stale offset (the contact form ended up ~2 viewports below the fold on a
    // 390px screen). Re-align until the layout stops moving; manual input wins.
    const scrollRoot = document.documentElement;
    const reducedMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    // Progressive enhancement: without these the plain fragment jump stands.
    const canRealign = !!scrollRoot
      && typeof window.requestAnimationFrame === 'function'
      && typeof window.getComputedStyle === 'function'
      && typeof window.scrollTo === 'function';
    const measurable = (el) => canRealign && el && typeof el.getBoundingClientRect === 'function';
    const anchorOffsetFor = (el) => {
      const margin = parseFloat(window.getComputedStyle(el).scrollMarginTop) || 0;
      const padding = parseFloat(window.getComputedStyle(scrollRoot).scrollPaddingTop) || 0;
      return Math.max(margin, padding, headerNavigationOffset());
    };
    const anchorTargetY = (el) => {
      const wanted = el.getBoundingClientRect().top + window.scrollY - anchorOffsetFor(el);
      const limit = Math.max(0, scrollRoot.scrollHeight - window.innerHeight);
      return Math.round(Math.min(Math.max(wanted, 0), limit));
    };
    const jumpTo = (y) => {
      const style = scrollRoot.style;
      const previous = style ? style.scrollBehavior : '';
      if (style) style.scrollBehavior = 'auto';
      window.scrollTo(0, y);
      if (style) style.scrollBehavior = previous;
    };
    let anchorRun = 0;
    let cancelActiveAnchor = null;
    const beginAnchorLifecycle = () => {
      // A new fragment navigation supersedes every phase of the previous one,
      // including the native smooth-scroll phase before correction begins.
      if (typeof cancelActiveAnchor === 'function') cancelActiveAnchor();
      const run = (anchorRun += 1);
      const inputs = ['wheel', 'touchstart', 'keydown'];
      let cleaned = false;
      let cancel = null;
      const cleanup = () => {
        if (cleaned) return;
        cleaned = true;
        inputs.forEach((type) => window.removeEventListener(type, cancel));
        if (cancelActiveAnchor === cancel) cancelActiveAnchor = null;
      };
      cancel = () => {
        if (run !== anchorRun) { cleanup(); return; }
        anchorRun += 1;
        // Stop a native smooth scroll at its current position. The default
        // wheel/key/touch action then continues from there and wins.
        jumpTo(window.scrollY);
        cleanup();
      };
      inputs.forEach((type) => window.addEventListener(type, cancel, { passive: true }));
      cancelActiveAnchor = cancel;
      return {
        active: () => run === anchorRun,
        cleanup,
        complete: (onComplete) => {
          if (run !== anchorRun) { cleanup(); return false; }
          anchorRun += 1;
          cleanup();
          if (typeof onComplete === 'function') onComplete();
          return true;
        },
      };
    };
    const settleAnchor = (target, onArrive, lifecycle) => {
      const cycle = lifecycle || beginAnchorLifecycle();
      if (!measurable(target)) {
        cycle.complete(onArrive);
        return;
      }
      const startedAt = Date.now();
      let stable = 0;
      const finish = (arrived) => {
        cycle.complete(arrived ? onArrive : null);
      };
      const step = () => {
        if (!cycle.active()) { cycle.cleanup(); return; }
        const y = anchorTargetY(target);
        if (Math.abs(window.scrollY - y) > 2) { jumpTo(y); stable = 0; } else stable += 1;
        if (stable >= 4) { finish(true); return; }
        if (Date.now() - startedAt > 2500) { finish(false); return; }
        window.requestAnimationFrame(step);
      };
      window.requestAnimationFrame(step);
    };
    const afterScrollSettles = (lifecycle, fn) => {
      const startedAt = Date.now();
      let last = window.scrollY;
      let still = 0;
      const watch = () => {
        if (!lifecycle.active()) { lifecycle.cleanup(); return; }
        if (window.scrollY === last) still += 1;
        else { still = 0; last = window.scrollY; }
        if (still >= 3 || Date.now() - startedAt > 1500) { fn(lifecycle); return; }
        window.requestAnimationFrame(watch);
      };
      window.requestAnimationFrame(watch);
    };
    // Focus the landing zone so the keyboard continues from the form, not from
    // the WhatsApp/e-mail alternatives that precede it in the DOM.
    // Um indice "Nesta pagina" pode apontar para um bloco dentro de <details>
    // fechado (condicoes de contratacao nas ofertas B2G): o fragmento existe,
    // mas o que ele renderiza fica escondido. Abrir o details antes de focar e
    // rolar e o que faz a ancora cumprir o que promete (aceite 2026-09-17).
    const revealDetails = (target) => {
      let node = target;
      while (node && node !== document.body) {
        if (node.tagName === 'DETAILS' && !node.open) node.open = true;
        node = node.parentElement;
      }
    };
    const focusAnchor = (target) => {
      // CONVERSAO-20261128 (P1-1). Na secao de captura dos pilares, o foco da
      // chegada vai ao formulario: o Tab seguinte e o primeiro campo, na mesma
      // ordem em que o celular mostra a secao.
      const captureForm = target && target.id === 'captura-pilar'
        && typeof target.querySelector === 'function'
        ? target.querySelector('form')
        : null;
      const el = captureForm || target;
      if (!el || typeof el.focus !== 'function' || typeof el.setAttribute !== 'function') return;
      revealDetails(el);
      if (el.contains && el.contains(document.activeElement)) return;
      const hadTabindex = el.hasAttribute('tabindex');
      if (!hadTabindex) el.setAttribute('tabindex', '-1');
      try { el.focus({ preventScroll: true }); } catch (_) { el.focus(); }
      if (!hadTabindex) {
        el.addEventListener('blur', () => el.removeAttribute('tabindex'), { once: true });
      }
    };
    let formArrivalTracked = false;
    const trackAnchorArrival = (target) => {
      const form = target && (target.id === 'formulario-contato'
        ? target
        : target.querySelector && target.querySelector('#formulario-contato'));
      if (!form || formArrivalTracked) return;
      formArrivalTracked = true;
      // No PII: position and device only. Distinct from the CTA click
      // (cta_click) and from the first keystroke (lead_form_start).
      track('cta_view', {
        page_path: window.location.pathname || '/',
        cta_position: 'contact_form',
        cta_id: 'formulario-contato',
        device_context: window.matchMedia('(max-width: 760px)').matches ? 'mobile' : 'desktop',
      });
    };
    const goToAnchor = (target, smooth) => {
      if (!target) return;
      revealDetails(target);
      const arrive = () => trackAnchorArrival(target);
      if (!measurable(target)) {
        if (typeof target.scrollIntoView === 'function') {
          target.scrollIntoView({
            behavior: smooth && !reducedMotion() ? 'smooth' : 'auto',
            block: 'start',
          });
        }
        arrive();
        return;
      }
      const lifecycle = beginAnchorLifecycle();
      if (smooth && !reducedMotion()) {
        window.scrollTo({ top: anchorTargetY(target), left: 0, behavior: 'smooth' });
        afterScrollSettles(lifecycle, (cycle) => settleAnchor(target, arrive, cycle));
        return;
      }
      settleAnchor(target, arrive, lifecycle);
    };
    const anchorFromHash = (hash) => {
      const raw = String(hash || '').replace(/^#/, '');
      if (!raw) return null;
      let id = raw;
      try { id = decodeURIComponent(raw); } catch (_) { id = raw; }
      return document.getElementById(id) || document.getElementById(raw);
    };
    const samePage = (pathname) => {
      const normalize = (p) => String(p || '/').replace(/index\.html$/, '');
      return normalize(pathname) === normalize(window.location.pathname);
    };
    document.addEventListener('click', (event) => {
      if (event.defaultPrevented || event.button !== 0
        || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      const link = event.target && event.target.closest && event.target.closest('a[href]');
      if (!link || link.hasAttribute('download') || link.getAttribute('target') === '_blank') return;
      const href = link.getAttribute('href') || '';
      if (href.indexOf('#') === -1) return;
      let url;
      try { url = new URL(href, window.location.href); } catch (_) { return; }
      if (url.origin !== window.location.origin || !samePage(url.pathname)
        || url.search !== window.location.search) return;
      const target = anchorFromHash(url.hash);
      if (!target) return;
      event.preventDefault();
      if (window.location.hash !== url.hash) {
        try {
          if ('scrollRestoration' in window.history) window.history.scrollRestoration = 'manual';
          const here = Object.assign({}, window.history.state || {});
          here.confengeScrollY = window.scrollY;
          window.history.replaceState(here, '');
          window.history.pushState({ confengeScrollY: window.scrollY }, '', url.hash);
        } catch (_) { window.location.hash = url.hash; }
      }
      focusAnchor(target);
      goToAnchor(target, true);
    });
    window.addEventListener('popstate', (event) => {
      if (typeof cancelActiveAnchor === 'function') cancelActiveAnchor();
      const target = anchorFromHash(window.location.hash);
      if (target) {
        goToAnchor(target, false);
        return;
      }
      const restored = event && event.state && Number.isFinite(event.state.confengeScrollY)
        ? event.state.confengeScrollY
        : 0;
      jumpTo(restored);
    });

    let anchoredOnLoad = false;
    // Jump to the form only when THIS navigation asked for it (query or
    // #contato). First-touch attribution copies landing_url into stored
    // origem — on a plain "/" visit that value is "/", which is truthy and
    // used to steal the first fold on every home load.
    const urlAsksForContact = Boolean(
      tema
      || searchParams.get('origem')
      || hashParams.get('origem')
      || fromUrl.pseo_page_id
      || searchParams.get('jornada')
      || hashParams.get('jornada')
      || window.location.hash.startsWith('#contato')
      || window.location.hash.startsWith('#formulario-contato')
    );
    if (urlAsksForContact) {
      const contact = document.getElementById('formulario-contato')
        || document.getElementById('contato');
      if (contact) {
        anchoredOnLoad = true;
        // CONVERSAO-20261128 (P1-3). Quem chega de outra pagina ja pediu o
        // formulario: o salto e direto. A rolagem animada atravessava a home
        // inteira (~10.000 px no celular) antes de mostrar o formulario.
        goToAnchor(contact, false);
      }
    }
    if (!anchoredOnLoad) {
      // The browser already jumped to the fragment; realign once the deferred
      // sections above it have rendered and stopped changing the document.
      const landed = anchorFromHash(window.location.hash);
      if (landed) {
        revealDetails(landed);
        settleAnchor(landed, () => trackAnchorArrival(landed));
      }
    }

    // Journey preselect from CTA links
    document.querySelectorAll('[data-set-journey]').forEach((el) => {
      el.addEventListener('click', () => {
        applyJourneyToForm(el.getAttribute('data-set-journey'), true);
      });
    });

    const pagePath = window.location.pathname || '/';
    const defaultCluster = clusterFromPath(pagePath);
    const deviceContext = window.matchMedia('(max-width: 760px)').matches ? 'mobile' : 'desktop';
    const A_CLUSTER = 'data-content-cluster';
    const A_OFFER = 'data-offer-id';
    const A_NEXT_ACTION = 'data-next-action-id';
    const A_CTA_KIND = 'data-cta-kind';
    const A_EVENT_NAME = 'data-event-name';
    const A_CTA_ID = 'data-cta-id';
    const A_ASSET_ID = 'data-asset-id';
    const A_ASSET_FAMILY = 'data-asset-family';
    const A_ROUTE_FAMILY = 'data-route-family';
    const A_JOURNEY = 'data-journey';
    const A_TEMA = 'data-tema';
    // SST corrective campaign: use only declared, finite route families.  This
    // makes the instrumentation safe for pages added by the campaign without
    // reading labels, href query strings, or form values.
    const SST_ROUTE_FAMILIES = {
      'elaboracao-pgr': 'pgr_cta',
      'revisao-atualizacao-pgr': 'pgr_review_cta',
      'pgr-documentacao-sst-obras': 'sst_obra_cta',
      'terceirizacao-documentacao-sst': 'sst_outsourcing_cta',
      hub: '',
    };
    // The published SST hub retains its existing route-family identifier.
    // Convert that known identifier to the campaign's finite `hub` family;
    // no arbitrary route family is treated as SST.
    const SST_ROUTE_ALIASES = {
      'seguranca-trabalho-apoio-tecnico': 'hub',
    };
    const sstRouteFamilyFromPath = (path) => {
      const normalized = String(path || '').replace(/^\/+|\/+$/g, '');
      const family = SST_ROUTE_ALIASES[normalized] || normalized;
      return Object.prototype.hasOwnProperty.call(SST_ROUTE_FAMILIES, family) ? family : '';
    };
    const sstRouteFamily = (node) => {
      // BOFU routes retain the hub's legacy body family during the migration.
      // The exact pathname is authoritative for those four finite routes, so
      // their family CTA series cannot be collapsed into the hub.
      const pathFamily = sstRouteFamilyFromPath(pagePath);
      if (pathFamily && pathFamily !== 'hub') return pathFamily;
      const declared = node?.getAttribute?.(A_ROUTE_FAMILY)
        || document.body?.getAttribute(A_ROUTE_FAMILY) || '';
      const family = SST_ROUTE_ALIASES[declared] || declared;
      if (Object.prototype.hasOwnProperty.call(SST_ROUTE_FAMILIES, family)) return family;
      return pathFamily;
    };
    const sstContext = (node) => {
      const journey = node?.getAttribute?.(A_JOURNEY)
        || document.body?.getAttribute(A_JOURNEY) || '';
      return journey === 'sst' || !!sstRouteFamily(node);
    };
    const sstProps = (node, extra = {}) => {
      if (!sstContext(node)) return null;
      const routeFamily = sstRouteFamily(node);
      const tema = node?.getAttribute?.(A_TEMA) || document.body?.getAttribute(A_TEMA) || '';
      return {
        page_path: pagePath,
        journey: 'sst',
        route_family: routeFamily,
        ...(tema ? { tema: String(tema).slice(0, 80) } : {}),
        ...extra,
      };
    };
    const trackSstCta = (node, classified, withCta) => {
      const props = sstProps(node, {
        cta_id: withCta.cta_id,
      });
      if (!props) return;
      track('sst_cta_click', props);
      if (classified.kind === 'whatsapp') track('sst_whatsapp_click', props);
      const familyEvent = SST_ROUTE_FAMILIES[props.route_family];
      if (familyEvent) track(familyEvent, props);
    };

    // Service / offer page view
    if (document.body?.getAttribute(A_CLUSTER) === 'offer'
      || /\/(diretoria-b2g|diagnostico-b2g-360|bid-room|defesa-margem|medicoes-glosas|aditivos|reequilibrio|auditoria-orcamento|diagnostico-pre|defesa-tecnica|acompanhamento|atrasos)/.test(pagePath)) {
      track('service_page_view', {
        page_path: pagePath,
        content_cluster: defaultCluster,
        device_context: deviceContext,
        offer_id: document.body?.getAttribute(A_OFFER) || '',
        journey: document.body?.getAttribute('data-journey') || '',
      });
    }

    // Editorial / legal / guide / case-law page views (Wave 1 inbound)
    const editorialType = document.body?.getAttribute('data-content-type') || '';
    const editorialTopic = document.body?.getAttribute('data-editorial-topic')
      || document.body?.getAttribute('data-topic') || '';
    const editorialJourney = document.body?.getAttribute('data-journey') || '';
    if (editorialType && editorialType !== 'hub') {
      const viewByType = {
        lei_14133: 'legal_article_view',
        jurisprudencia: 'case_law_page_view',
        guia: 'checklist_view',
        inteligencia: 'data_insight_view',
      };
      const viewName = viewByType[editorialType] || 'editorial_page_view';
      track(viewName, {
        page_path: pagePath,
        content_type: editorialType,
        topic: editorialTopic.slice(0, 120),
        journey: editorialJourney,
        device_context: deviceContext,
      });
      track('editorial_page_view', {
        page_path: pagePath,
        content_type: editorialType,
        topic: editorialTopic.slice(0, 120),
        journey: editorialJourney,
        device_context: deviceContext,
      });
    } else if (/\/(lei-14133-obras|jurisprudencia-contratos-obras|guias-contratos-obras)\//.test(pagePath)) {
      track('editorial_page_view', {
        page_path: pagePath,
        content_type: editorialType || 'editorial',
        topic: editorialTopic.slice(0, 120),
        journey: editorialJourney,
        device_context: deviceContext,
      });
    }

    const namedAllowed = {
      diagnostic_cta_click: 1,
      critical_decision_cta_click: 1,
      offer_cta_click: 1,
      offer_view: 1,
      proof_expand: 1,
      comparison_view: 1,
      cta_click: 1,
      project_cta_click: 1,
    };
    const attrOrBody = (el, attr) => el.getAttribute(attr) || document.body?.getAttribute(attr) || '';
    const attrsFromEl = (el) => ({
      source_asset_id: attrOrBody(el, A_ASSET_ID),
      source_asset_family: attrOrBody(el, A_ASSET_FAMILY),
      route_family: attrOrBody(el, A_ROUTE_FAMILY),
      cta_id: el.getAttribute(A_CTA_ID)
        || el.closest?.('[data-cta-id]')?.getAttribute(A_CTA_ID)
        || '',
      asset_id: attrOrBody(el, A_ASSET_ID),
      asset_family: attrOrBody(el, A_ASSET_FAMILY),
    });
    // G04-01: destino de um cta_click sem renomear o evento. Ancora de captura
    // = form; outra ancora = anchor; rota interna = route. O consumidor
    // closed-loop conta no estagio 'cta' apenas form/whatsapp/email/tel;
    // 'route' e 'anchor' sao navegacao. Uma ancora e de captura quando o hash
    // segue o padrao historico (#contato, #captura*, #pedido*, #triagem*) ou
    // quando o alvo real na pagina e um formulario, contem um formulario ou e
    // uma secao data-section-archetype=cta_formal (#escopo-projeto,
    // #diagnostico da ferramenta, #contato-*) ou um bloco de contato direto
    // (.capture-grid/.contact-primary, p. ex. #encaminhar em /parcerias-engenharia/).
    // So o alvo e seus filhos imediatos (ou o .container deles) contam: um
    // invólucro como <main id=conteudo> (skip link) ou um sumario para uma
    // secao de prosa com o mesmo id (#diagnostico em /conteudos/) nao e captura.
    const CAPTURE_HASH = /^#(contato|captura|pedido|triagem)/i;
    const captureTargetCache = new Map();
    const isCaptureHash = (hash) => {
      const value = String(hash || '').trim();
      if (!value.startsWith('#') || value.length < 2) return false;
      if (CAPTURE_HASH.test(value)) return true;
      if (captureTargetCache.has(value)) return captureTargetCache.get(value);
      let result = false;
      try {
        const target = document.getElementById(decodeURIComponent(value.slice(1)));
        const tag = target ? String(target.tagName || '').toUpperCase() : '';
        const wrapper = !target || tag === 'MAIN' || tag === 'BODY' || tag === 'HTML'
          || target.getAttribute('role') === 'main';
        if (target && !wrapper) {
          result = tag === 'FORM'
            || target.getAttribute('data-section-archetype') === 'cta_formal'
            || !!target.querySelector?.(':scope > :is(form,.capture-grid,.contact-primary), '
              + ':scope > .container > :is(form,.capture-grid,.contact-primary)');
        }
      } catch (_) { result = false; }
      captureTargetCache.set(value, result);
      return result;
    };
    const destinationTypeFromHref = (rawHref) => {
      const value = String(rawHref || '').trim();
      if (!value) return '';
      const hashAt = value.indexOf('#');
      const hash = hashAt === -1 ? '' : value.slice(hashAt);
      const beforeHash = hashAt === -1 ? value : value.slice(0, hashAt);
      const samePage = !beforeHash || beforeHash === pagePath || beforeHash === pagePath.replace(/\/$/, '');
      if (hash && samePage) return isCaptureHash(hash) ? 'form' : 'anchor';
      // classifyTransition() already returned above for whatsapp/email/tel/
      // external hrefs (same pure canonicalizeDestination on the same href),
      // so only internal/pii/empty can reach this call. 'pii' is still an
      // internal-route navigation whose path is masked for privacy (e.g. a
      // long digit run in the URL): the destination stays a route, only the
      // path is withheld, so it is honest to label it 'route' rather than
      // silently drop destination_type (issue #706 W3: that omission used to
      // fall into cta_click's legacy_unclassified bucket even for a plain
      // internal link).
      const kind = canonicalizeDestination(value).kind;
      if (kind === 'pii') return 'route';
      if (kind !== 'internal') return '';
      if (hash && CAPTURE_HASH.test(hash)) return 'form';
      return 'route';
    };
    // JOR-02 (2026-09-19): um link interno para OUTRA rota cuja ancora e de
    // captura (#captura-pilar, #contato*, #pedido*, #triagem*) e um clique de
    // contato, nao uma transicao de conteudo para servico: o visitante pediu o
    // formulario do pilar, e o closed-loop conta no estagio 'cta' (cta_click
    // destination_type=form), como o '/?tema=...#contato' contava antes da
    // migracao dos artigos. So o padrao do hash decide: o alvo esta em outra
    // pagina, entao nao ha DOM para inspecionar. Ancoras da propria pagina
    // (href iniciado por '#') seguem o caminho de isCaptureHash.
    const isCrossRouteCaptureHref = (rawHref) => {
      const value = String(rawHref || '').trim();
      const hashAt = value.indexOf('#');
      if (hashAt <= 0) return false;
      if (!CAPTURE_HASH.test(value.slice(hashAt))) return false;
      const beforeHash = value.slice(0, hashAt);
      if (beforeHash === pagePath || beforeHash === pagePath.replace(/\/$/, '')) return false;
      return canonicalizeDestination(value).kind === 'internal';
    };
    // G04-01/G04-03: CTAs de navegacao reconhecidos por classe (sem editar o
    // HTML): o 'Solicitar proposta' do cabecalho e os links de situacao da home
    // levam a outra rota e sao cta_click destination_type=route. O destino de
    // triagem tecnica e a rota do formulario, nao um servico: nunca vira
    // content_to_service com UNKNOWN_SERVICE.
    const elMatches = (node, selector) => {
      try { return typeof node.matches === 'function' && node.matches(selector); } catch (_) { return false; }
    };
    const isHeaderCta = (node) => elMatches(node, 'a.header-cta');
    const isSituationAction = (node) => elMatches(node, 'a.situation-action');
    const isTriageRoute = (rawHref) => canonicalizeDestination(rawHref).path === '/triagem-tecnica/';
    // Um botao de envio (ou [data-tool-to-form]) declarado como cta_click leva
    // ao formulario que o contem: destination_type=form sem href.
    const isFormSubmitCta = (node) => elMatches(node, 'button[type="submit"], input[type="submit"], [data-tool-to-form]')
      || (!node.getAttribute('href') && !!node.closest?.('form'));
    const ctaKindFromEl = (node) => node.getAttribute(A_CTA_KIND)
      || EVENT_CTA_KIND[node.getAttribute(A_EVENT_NAME) || ''] || '';
    const attrsWithCta = (node, ctaKind) => {
      const a = attrsFromEl(node);
      return {
        asset_id: a.asset_id,
        route_family: a.route_family,
        cta_id: a.cta_id,
        cta_kind: ctaKind,
        offer_id: node.getAttribute(A_OFFER) || '',
        next_action_id: node.getAttribute(A_NEXT_ACTION) || '',
      };
    };
    const handleTrackedClick = (el, domEvent) => {
      if (domEvent && domEvent.__confengeTracked) return;
      if (domEvent) domEvent.__confengeTracked = true;
      const href = el.getAttribute('href') || '';
      const eventId = (domEvent && domEvent.__confengeEventId) || makeEventId();
      if (domEvent) domEvent.__confengeEventId = eventId;
      const isEditorial = !!(editorialType || /\/(lei-14133-obras|jurisprudencia-contratos-obras|guias-contratos-obras|inteligencia)\//.test(pagePath));
      const position = el.getAttribute('data-cta-position')
        || (el.classList && el.classList.contains('whatsapp-float') ? 'float' : 'inline');
      const label = (el.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 80);
      // Local tool actions are usage, not an unclassified commercial CTA.
      // Preserve explicit contact, offer and form semantics.
      if (position === 'tool_result' && elMatches(el, 'button[type="button"]')
        && el.getAttribute(A_EVENT_NAME) === 'cta_click' && !href
        && !isFormSubmitCta(el) && !ctaKindFromEl(el)
        && !el.hasAttribute('data-cta-channel') && !el.hasAttribute('data-tool-to-offer')
        && !el.hasAttribute('data-tool-to-whatsapp')) {
        track('cta_click', {
          page_path: pagePath, cta_position: position, cta_label: label,
          destination_type: 'tool_action', cta_id: el.getAttribute(A_CTA_ID) || '', event_id: eventId,
        });
        return;
      }
      // Sharing and launching a tool are usage signals. A WhatsApp share
      // must not enter the commercial funnel or acquire a contact protocol.
      // The guide share link has no number (wa.me/?text=): same rule.
      const isWhatsappShare = /^https:\/\/wa\.me\/\?/i.test(href);
      if (isWhatsappShare || ['tool_share', 'tool_catalog', 'tool_intro'].includes(position)) {
        track('cta_click', {
          page_path: pagePath, cta_position: position, cta_label: label,
          destination_type: isWhatsappShare || position === 'tool_share' ? 'external' : position === 'tool_intro' ? 'anchor' : 'route',
          cta_id: el.getAttribute(A_CTA_ID) || '', event_id: eventId,
        });
        return;
      }
      // Shared navigation expresses discovery, even on a service page.
      // Do not inherit that page's commercial journey or record a lead intent.
      if (el.getAttribute('data-navigation-link') === 'true') {
        track('cta_click', {
          page_path: pagePath, cta_position: position, cta_label: label,
          destination_type: 'route', destination_path: canonicalizeDestination(href).path,
          cta_id: el.getAttribute(A_CTA_ID) || '', event_id: eventId,
        });
        return;
      }
      const classified = classifyTransition({
        href,
        origin_path: pagePath,
        attributes: attrsFromEl(el),
      });
      const base = {
        page_path: pagePath,
        content_cluster: el.getAttribute(A_CLUSTER) || defaultCluster,
        cta_position: position,
        device_context: deviceContext,
        event_id: eventId,
        correlation_id: fromUrl.correlation_id || '',
      };
      const editorialBase = {
        content_type: isEditorial ? (editorialType || 'editorial') : undefined,
        topic: isEditorial ? editorialTopic.slice(0, 120) : undefined,
      };
      const sourcePageType = document.body?.getAttribute(A_CLUSTER) || defaultCluster;
      const offerId = el.getAttribute(A_OFFER) || '';
      const ctaKind = ctaKindFromEl(el);
      const withCta = attrsWithCta(el, ctaKind);
      const commercialJourney = el.getAttribute('data-journey')
        || form?.querySelector('#jornada-hidden')?.value
        || editorialJourney
        || '';
      const commercialTopic = el.getAttribute('data-tema')
        || (isEditorial ? editorialTopic.slice(0, 120) : '');
      // This emits only a parallel SST series; the generic click event below
      // remains authoritative for all existing funnels.
      const isDeclaredCta = !!(withCta.cta_id || el.getAttribute(A_EVENT_NAME)
        || isHeaderCta(el) || isSituationAction(el) || isFormSubmitCta(el));
      if (sstContext(el) && (isDeclaredCta || classified.kind === 'whatsapp')) {
        trackSstCta(el, classified, withCta);
      }
      if (classified.kind === 'whatsapp') {
        const whatsappProtocol = appendWhatsappProtocol(el, eventId);
        track('whatsapp_click', {
          ...base,
          ...editorialBase,
          correlation_id: whatsappProtocol,
          cta_label: label || 'whatsapp',
          destination_type: 'whatsapp',
          journey: commercialJourney,
          topic: commercialTopic,
          ...withCta,
        });
        return;
      }
      if (classified.kind === 'email') {
        track('email_click', {
          ...base,
          ...editorialBase,
          cta_label: label || 'email',
          destination_type: 'email',
          journey: commercialJourney,
          topic: commercialTopic,
          ...withCta,
        });
        return;
      }
      if (classified.kind === 'tel' || classified.kind === 'external') {
        track('outbound_click', {
          ...base,
          destination_type: classified.kind,
          ...(classified.kind === 'tel' ? {
            journey: commercialJourney,
            topic: commercialTopic,
          } : {}),
          ...attrsWithCta(el, classified.kind === 'tel' ? ctaKind : ''),
        });
        return;
      }
      // Baixar um arquivo e uso do material: nem servico nem contato.
      if (classified.kind === 'download') {
        track('cta_click', {
          ...base,
          cta_label: label,
          destination_type: 'download',
          destination_path: classified.destination_path,
          source_page_type: sourcePageType,
          ...withCta,
        });
        return;
      }
      const crossRouteCapture = classified.kind !== 'contact' && isCrossRouteCaptureHref(href);
      if (classified.kind === 'contact' || crossRouteCapture) {
        const declaredEvent = el.getAttribute(A_EVENT_NAME) || '';
        const contactEvent = declaredEvent !== 'cta_click'
          && namedAllowed[declaredEvent]
          && /cta_click$/.test(declaredEvent)
          ? declaredEvent
          : 'service_cta_click';
        const destinationType = declaredEvent === 'project_cta_click' && href.startsWith('#')
          ? 'anchor'
          : 'form';
        track(contactEvent, {
          ...base,
          cta_label: label,
          destination_type: destinationType,
          offer_id: offerId,
          source_page_type: sourcePageType,
          ...withCta,
          // Rota do formulario pedido (sem query nem hash) e, quando a origem e
          // editorial/caso/hub, a mesma atribuicao de ativo que o
          // content_to_service carregava: o operador sabe qual artigo levou ao
          // formulario de qual pilar.
          ...(crossRouteCapture ? {
            destination_path: canonicalizeDestination(href).path,
            ...(classified.kind === 'transition' ? {
              source_path: classified.source_path,
              source_asset_id: classified.source_asset_id,
              source_asset_family: classified.source_asset_family,
              asset_id: classified.source_asset_id,
              asset_family: classified.source_asset_family,
              destination_service_id: classified.destination_service_id,
            } : { asset_id: withCta.asset_id }),
          } : {}),
        });
        return;
      }
      // O 'Solicitar proposta' do cabecalho e cta_click em toda rota: destino
      // route (/triagem-tecnica/), form (ancora de captura da propria pagina,
      // p. ex. #triagem-quantitativos, #escopo-projeto) ou anchor.
      const navDestination = destinationTypeFromHref(href);
      // navDestination is one of '', 'form', 'anchor', 'route' here, so
      // non-empty already means route/form/anchor.
      const routeCta = (isHeaderCta(el) && navDestination !== '')
        || (isTriageRoute(href) && navDestination === 'route');
      if (routeCta) {
        track('cta_click', {
          ...base,
          cta_label: label,
          destination_type: navDestination,
          source_page_type: sourcePageType,
          ...withCta,
        });
        return;
      }
      if (classified.kind === 'transition') {
        track('content_to_service', {
          ...base,
          cta_label: label,
          destination_type: classified.destination_service_id === UNKNOWN_SERVICE ? 'unknown' : 'service',
          source_page_type: sourcePageType,
          offer_id: offerId,
          source_path: classified.source_path,
          source_asset_id: classified.source_asset_id,
          source_asset_family: classified.source_asset_family,
          destination_path: classified.destination_path,
          destination_service_id: classified.destination_service_id,
          cta_id: classified.cta_id,
          route_family: classified.route_family,
          asset_id: classified.source_asset_id,
          asset_family: classified.source_asset_family,
        });
        return;
      }
      // Sem data-event-name, so viram cta_click: link de situacao da home para
      // outra rota e ancora de captura da propria pagina (com ou sem
      // data-cta-id), p. ex. o herói de /quantitativos-orcamento-obras/ ->
      // #triagem-quantitativos ou o de /parcerias-engenharia/ -> #encaminhar.
      const isCaptureAnchorCta = href.startsWith('#') && navDestination === 'form';
      const eventName = el.getAttribute(A_EVENT_NAME)
        || ((isSituationAction(el) && navDestination === 'route') || isCaptureAnchorCta ? 'cta_click' : '');
      if (!eventName || !namedAllowed[eventName]) return;
      const destinationType = /cta_click$/.test(eventName)
        ? (navDestination || (isFormSubmitCta(el) ? 'form' : ''))
        : '';
      track(eventName, {
        ...base,
        cta_label: label,
        ...(destinationType ? { destination_type: destinationType } : {}),
        offer_id: attrOrBody(el, A_OFFER),
        source_page_type: sourcePageType,
        asset_id: withCta.asset_id,
        route_family: withCta.route_family,
        cta_id: withCta.cta_id,
        cta_kind: el.getAttribute(A_CTA_KIND) || '',
        next_action_id: el.getAttribute(A_NEXT_ACTION) || '',
      });
    };

    document.querySelectorAll('a[href*="wa.me"]').forEach((link) => {
      link.addEventListener('click', (evt) => handleTrackedClick(link, evt));
    });
    document.querySelectorAll('a[href^="mailto:"]').forEach((link) => {
      link.addEventListener('click', (evt) => handleTrackedClick(link, evt));
    });
    document.querySelectorAll('a[href^="tel:"], a[href^="sms:"]').forEach((link) => {
      link.addEventListener('click', (evt) => handleTrackedClick(link, evt));
    });
    document.querySelectorAll('a[href]').forEach((link) => {
      const href = link.getAttribute('href') || '';
      if (!href || href.startsWith('#')) return;
      link.addEventListener('click', (evt) => handleTrackedClick(link, evt));
    });
    document.querySelectorAll('[data-event-name]').forEach((el) => {
      el.addEventListener('click', (evt) => handleTrackedClick(el, evt));
    });
    // G04-10 (3) / G04-02: o header-cta com ancora (toda rota privada) e toda
    // ancora de captura da propria pagina, com ou sem data-cta-id e sem
    // data-event-name, emitem cta_click. Ancoras de sumario para prosa ficam
    // mudas.
    document.querySelectorAll('a[href^="#"]').forEach((el) => {
      if (el.hasAttribute(A_EVENT_NAME)) return;
      const anchorHref = el.getAttribute('href') || '';
      if (!isHeaderCta(el) && !isCaptureHash(anchorHref)) return;
      el.addEventListener('click', (evt) => handleTrackedClick(el, evt));
    });

    // SST campaign views and form lifecycle are intentionally parallel to the
    // generic page/form events. No form field, label, message or attachment is
    // observed: only the finite route family, CTA id and declared topic pass.
    const sstPageProps = sstProps(document.body);
    if (sstPageProps) track('sst_page_view', sstPageProps);
    if (form) {
      let sstFormStarted = false;
      // The corporate home starts generic, then sets its finite journey through
      // #jornada-hidden or the selected #estagio option. Read only that finite
      // classification; never read any contact, free-text or document field.
      const sstFormJourney = () => {
        const journey = form.querySelector('#jornada-hidden, input[name="jornada"]');
        if (journey && journey.value === 'sst') return true;
        const stage = form.querySelector('#estagio');
        const selected = stage && stage.options && stage.options[stage.selectedIndex];
        return !!(selected && selected.dataset && selected.dataset.journey === 'sst');
      };
      const sstFormProps = () => {
        if (!sstFormJourney()) return null;
        const tema = form.getAttribute(A_TEMA) || document.body?.getAttribute(A_TEMA) || '';
        const projectedRoute = form.querySelector('input[name="route_family"]')?.value || '';
        return {
          page_path: pagePath,
          journey: 'sst',
          route_family: Object.prototype.hasOwnProperty.call(SST_ROUTE_FAMILIES, projectedRoute)
            ? projectedRoute : sstRouteFamily(form),
          ...(tema ? { tema: String(tema).slice(0, 80) } : {}),
          cta_id: form.getAttribute(A_CTA_ID) || '',
        };
      };
      const SST_NEED_PROJECTION = {
        elaborar_pgr: { tema: 'elaboracao-pgr', route_family: 'elaboracao-pgr' },
        revisar_pgr: { tema: 'revisao-atualizacao-pgr', route_family: 'revisao-atualizacao-pgr' },
        obra: { tema: 'pgr-documentacao-sst-obras', route_family: 'pgr-documentacao-sst-obras' },
        terceirizar_documentacao: { tema: 'terceirizacao-documentacao-sst', route_family: 'terceirizacao-documentacao-sst' },
      };
      const clearSstNeedProjection = () => {
        ['tema', 'route_family'].forEach((name) => {
          const input = form.querySelector(`input[name="${name}"]`);
          if (!input || !input.dataset.sstNeedProjection) return;
          if (input.value === input.dataset.sstNeedProjection) {
            input.value = input.dataset.sstNeedPrior || '';
          }
          delete input.dataset.sstNeedProjection;
          delete input.dataset.sstNeedPrior;
        });
      };
      const projectSstNeed = () => {
        const choice = form.querySelector('#sst-necessidade');
        const projection = choice && SST_NEED_PROJECTION[choice.value];
        if (!projection) {
          clearSstNeedProjection();
          return;
        }
        Object.entries(projection).forEach(([name, value]) => {
          ensureHidden(name, value);
          const input = form.querySelector(`input[name="${name}"]`);
          if (!input) return;
          if (!input.dataset.sstNeedProjection) input.dataset.sstNeedPrior = input.value || '';
          input.value = value;
          input.dataset.sstNeedProjection = value;
        });
      };
      const syncSstNeed = () => {
        const active = sstFormJourney();
        form.querySelectorAll('[data-sst-need]').forEach((need) => {
          need.hidden = !active;
          if (active) {
            need.removeAttribute('inert');
            need.removeAttribute('aria-hidden');
          } else {
            need.setAttribute('inert', '');
            need.setAttribute('aria-hidden', 'true');
          }
        });
        if (active) projectSstNeed();
        else clearSstNeedProjection();
      };
      const trackSstFormStart = () => {
        if (sstFormStarted) return;
        const props = sstFormProps();
        if (!props) return;
        sstFormStarted = true;
        track('sst_form_start', props);
      };
      form.addEventListener('focusin', trackSstFormStart);
      // Selecting SST after focusing a generic home form is also the start of
      // the SST journey. The once guard preserves exactly one start event.
      const stage = form.querySelector('#estagio');
      if (stage) stage.addEventListener('change', () => {
        syncSstNeed();
        trackSstFormStart();
      });
      form.addEventListener('confenge:journeychange', syncSstNeed);
      const sstNeed = form.querySelector('#sst-necessidade');
      if (sstNeed) sstNeed.addEventListener('change', () => {
        if (sstFormJourney()) projectSstNeed();
      });
      // applyJourneyToForm() has already handled URL/session preselection by
      // this point, so the initial state also covers direct SST landings.
      syncSstNeed();
      form.addEventListener('submit', () => {
        if (typeof form.checkValidity === 'function' && !form.checkValidity()) return;
        const props = sstFormProps();
        if (props) track('sst_form_submit', props);
      });
    }

    // Offer page view + comparison section view (once)
    if (document.body?.getAttribute(A_OFFER)) {
      track('offer_view', {
        page_path: pagePath,
        content_cluster: defaultCluster,
        device_context: deviceContext,
        offer_id: document.body.getAttribute(A_OFFER),
        source_page_type: 'offer',
      });
    }
    const comparison = document.querySelector('[data-comparison-view]');
    if (comparison && 'IntersectionObserver' in window) {
      const compObs = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          track('comparison_view', {
            page_path: pagePath,
            content_cluster: defaultCluster,
            device_context: deviceContext,
            cta_position: 'comparison',
          });
          compObs.disconnect();
        });
      }, { threshold: 0.35 });
      compObs.observe(comparison);
    }

    // Form funnel (multi-step progressive enhancement)
    if (form) {
      let formStarted = false;
