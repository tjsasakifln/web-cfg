/* MODULE form — multi-step lead form + focus (SYS-03 / UX-15)
 * Runtime: assembled into /script.js. Do not load alone.
 */
      let formStep = 1;
      const multi = form.getAttribute('data-form-multistep') === 'true';
      const step1 = form.querySelector('[data-form-step="1"]');
      const step2 = form.querySelector('[data-form-step="2"]');
      const statusEl = form.querySelector('.form-status');
      const emailEl = form.querySelector('#email');
      const phoneEl = form.querySelector('#telefone');
      const estagioEl = form.querySelector('#estagio');
      const urgenciaEl = form.querySelector('#urgencia');
      const nomeEl = form.querySelector('#nome');
      const faixaContratoEl = form.querySelector('#faixa_contrato');
      const riscoEmJogoEl = form.querySelector('#risco_em_jogo');
      const frequenciaEl = form.querySelector('#frequencia');
      const maturidadeEl = form.querySelector('#maturidade_documental');
      const capacidadeEl = form.querySelector('#capacidade_interna');
      const offerFitHintEl = form.querySelector('[data-offer-fit-hint]');
      // #611 (A02) — superficies que mudam com a situacao escolhida.
      const situationNextEl = form.querySelector('[data-situation-next]');
      const situationDetailEl = form.querySelector('[data-situation-detail]');
      const situationChannelsEl = form.querySelector('[data-situation-channels]');
      const situationRouteEl = form.querySelector('[data-situation-route]');
      const situationWhatsappEl = form.querySelector('[data-situation-whatsapp]');
      const b2gQualificationEl = form.querySelector('[data-b2g-qualification]');
      const mensagemEl = form.querySelector('#mensagem');
      const defaultMensagemPlaceholder = mensagemEl ? (mensagemEl.getAttribute('placeholder') || '') : '';
      const B2G_MENSAGEM_PLACEHOLDER = 'Edital, contrato, glosa, notificação ou o que precisa ser decidido. Não cole dados sensíveis desnecessários.';
      const WHATSAPP_BASE = 'https://wa.me/5548988344559';
      const currentSituation = () => (typeof window.confengeHomeSituation === 'function'
        ? window.confengeHomeSituation(estagioEl && estagioEl.value)
        : null);
      const usesPublicWorksLadder = () => {
        const fit = currentSituation();
        return !fit || fit.ladder !== false;
      };
      const urgencyToBand = (raw) => {
        const v = (raw || '').trim();
        if (v === 'até 48 horas') return 'ate_48h';
        if (v === 'até 7 dias') return 'ate_7d';
        if (v === 'até 30 dias') return 'ate_30d';
        if (v === 'planejamento sem prazo imediato') return 'planejamento';
        return 'unknown';
      };
      const readOfferFitInput = () => ({
        ticket_band: (faixaContratoEl?.value || '').trim() || 'unknown',
        risk_band: (riscoEmJogoEl?.value || '').trim() || 'unknown',
        frequency: (frequenciaEl?.value || '').trim() || 'unknown',
        urgency: urgencyToBand(urgenciaEl?.value),
        document_maturity: (maturidadeEl?.value || '').trim() || 'unknown',
        internal_capacity: (capacidadeEl?.value || '').trim() || 'unknown',
      });
      const updateOfferFitHint = () => {
        // A escada de obra publica so fala com quem escolheu obra publica.
        // Sem esta guarda, mexer em "Urgencia" reescrevia a dica com uma faixa
        // de preco B2G para quem pediu pericia, SST ou projeto.
        if (!usesPublicWorksLadder()) return;
        if (!offerFitHintEl || typeof window.confengeRouteOfferFit !== 'function') return;
        const routed = window.confengeRouteOfferFit(readOfferFitInput());
        if (!routed || !routed.public_next) return;
        offerFitHintEl.textContent = routed.public_next;
      };
      const showEl = (el, visible) => { if (el) el.hidden = !visible; };
      const applySituation = () => {
        const fit = currentSituation();
        const ladder = !fit || fit.ladder !== false;
        if (b2gQualificationEl) {
          b2gQualificationEl.hidden = !ladder;
          if (ladder) b2gQualificationEl.removeAttribute('inert');
          else b2gQualificationEl.setAttribute('inert', '');
        }
        if (!ladder) {
          // Sem limpar, uma faixa de contrato marcada antes de trocar de
          // situacao seguiria no POST e no evento como se fosse do caso novo.
          [faixaContratoEl, riscoEmJogoEl, frequenciaEl, maturidadeEl, capacidadeEl]
            .forEach((el) => { if (el) el.value = ''; });
        }
        showEl(situationNextEl, Boolean(fit && fit.next_step));
        if (situationNextEl) situationNextEl.textContent = (fit && fit.next_step) || '';
        showEl(situationDetailEl, Boolean(fit && fit.detail));
        if (situationDetailEl) situationDetailEl.textContent = (fit && fit.detail) || '';
        showEl(situationChannelsEl, Boolean(fit && fit.route));
        if (situationRouteEl && fit && fit.route) {
          situationRouteEl.setAttribute('href', fit.route);
          if (fit.route_label) situationRouteEl.textContent = fit.route_label;
        }
        if (situationWhatsappEl && fit && fit.whatsapp) {
          situationWhatsappEl.setAttribute(
            'href',
            `${WHATSAPP_BASE}?text=${encodeURIComponent(fit.whatsapp)}`,
          );
        }
        if (mensagemEl) {
          const placeholder = (fit && fit.placeholder)
            || (ladder ? B2G_MENSAGEM_PLACEHOLDER : defaultMensagemPlaceholder);
          mensagemEl.setAttribute('placeholder', placeholder || defaultMensagemPlaceholder);
        }
        // A dica da escada continua sendo escrita apenas quando o visitante
        // mexe nas faixas ou na urgencia, como antes. Reescreve-la aqui faria
        // a home abrir ja pedindo um diagnostico com preco, sem ninguem ter
        // escolhido nada.
      };
      const receiptRequired = form.getAttribute('data-receipt-required') === 'true';
      let submissionInFlight = false;
      let submissionCompleted = false;

      const receiptStorageKey = () => {
        const asset = (form.querySelector('[name="asset_id"]')?.value || 'form').slice(0, 80);
        const cta = (form.querySelector('[name="cta_id"]')?.value || 'submit').slice(0, 80);
        return `confenge_idem:${pagePath}:${asset}:${cta}`;
      };
      const newIdempotencyKey = () => {
        try {
          if (window.crypto && typeof window.crypto.randomUUID === 'function') {
            return `fe-${window.crypto.randomUUID()}`;
          }
          if (window.crypto && typeof window.crypto.getRandomValues === 'function') {
            const bytes = new Uint32Array(4);
            window.crypto.getRandomValues(bytes);
            return `fe-${Array.from(bytes, (n) => n.toString(36)).join('-')}`;
          }
        } catch (_) { /* fallback below */ }
        return `fe-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 12)}`;
      };
      const ensureReceiptIdempotency = () => {
        if (!receiptRequired) return '';
        const input = form.querySelector('[name="idempotency_key"]');
        let key = (input?.value || '').trim();
        try {
          key = key || sessionStorage.getItem(receiptStorageKey()) || '';
        } catch (_) { /* private mode */ }
        key = key || newIdempotencyKey();
        ensureHidden('idempotency_key', key, true);
        try { sessionStorage.setItem(receiptStorageKey(), key); } catch (_) { /* private mode */ }
        return key;
      };
      ensureReceiptIdempotency();
      // BOFU-FECHAMENTO-20260919 (A06-01, lado do cliente). A chave sobrevive
      // ao timeout de proposito (reenviar o MESMO pedido nao duplica), mas o
      // servidor responde 200 idempotente com o recibo antigo mesmo quando o
      // visitante editou a mensagem depois de "Não recebemos a confirmação".
      // O conteudo editado era descartado em silencio. Aqui a chave e ligada
      // ao hash dos campos materiais no momento do envio: se eles mudaram
      // desde o ultimo POST, uma chave nova e cunhada. Campos iguais ->
      // mesma chave (A06-06). O hash fica so nesta sessao; nunca e enviado.
      const MATERIAL_FIELDS = [
        'nome', 'telefone', 'email', 'empresa', 'mensagem', 'estagio',
        'deliverable_id', 'consentimento',
        'quote_area_m2', 'quote_deadline_days', 'quote_disciplines', 'quote_floors',
        'quote_building_type', 'quote_terrain', 'quote_system', 'quote_model_id', 'quote_other_service',
        ...(form.getAttribute('data-intent') === 'ready_project_interest'
          ? ['project_kind', 'product_id', 'city', 'uf', 'lot_width_m', 'lot_depth_m', 'lot_status', 'bedrooms', 'build_when'] : []),
      ];
      // Storage can be unavailable in private/restricted contexts. Keep the
      // material fingerprint only for this live form/session in that case so
      // an edited retry cannot silently reuse the prior request's receipt.
      const volatileMaterialHashes = new Map();
      const materialStorageKey = () => `${receiptStorageKey()}:material`;
      const materialHash = (payload) => {
        const text = MATERIAL_FIELDS
          .map((k) => String(payload && payload[k] != null ? payload[k] : '').trim())
          .join('\u001f');
        let h = 2166136261;
        for (let i = 0; i < text.length; i += 1) {
          h ^= text.charCodeAt(i);
          h = Math.imul(h, 16777619);
        }
        return `m-${(h >>> 0).toString(16)}`;
      };
      const idempotencyKeyFor = (payload) => {
        let key = ensureReceiptIdempotency();
        if (!receiptRequired) return key;
        const current = materialHash(payload);
        let previous = '';
        const storageKey = materialStorageKey();
        try { previous = sessionStorage.getItem(storageKey) || ''; } catch (_) {
          previous = volatileMaterialHashes.get(storageKey) || '';
        }
        if (previous && previous !== current) {
          key = newIdempotencyKey();
          ensureHidden('idempotency_key', key, true);
          try { sessionStorage.setItem(receiptStorageKey(), key); } catch (_) { /* private mode */ }
        }
        try { sessionStorage.setItem(storageKey, current); } catch (_) {
          volatileMaterialHashes.set(storageKey, current);
        }
        return key;
      };

      const showFormStatus = (msg, kind) => {
        if (!statusEl) return;
        if (!statusEl.id) statusEl.id = 'form-status';
        statusEl.hidden = !msg;
        statusEl.textContent = msg || '';
        if (statusEl.classList && typeof statusEl.classList.toggle === 'function') {
          statusEl.classList.toggle('is-error', kind === 'error');
          statusEl.classList.toggle('is-ok', kind === 'ok');
        }
        if (typeof statusEl.setAttribute === 'function') {
          statusEl.setAttribute('role', kind === 'error' && msg ? 'alert' : 'status');
        }
      };
      const safeSuccessDestination = (candidate) => {
        switch (candidate) {
          case '/obrigado-contrato': return '/obrigado-contrato';
          case '/obrigado-edital': return '/obrigado-edital';
          case '/obrigado-operacao': return '/obrigado-operacao';
          default: return '/obrigado';
        }
      };
      const markStart = () => {
        if (formStarted) return;
        formStarted = true;
        track('lead_form_start', {
          page_path: pagePath,
          content_cluster: defaultCluster,
          device_context: deviceContext,
          destination_type: 'form',
          journey: form.querySelector('#jornada-hidden')?.value || stageToJourney(estagioEl?.value) || '',
        });
      };
      form.querySelectorAll('input, select, textarea').forEach((el) => {
        el.addEventListener('focus', markStart, { once: true });
      });

      const setControlInvalid = (el, invalid, message) => {
        if (!el) return;
        if (el.classList && typeof el.classList.toggle === 'function') {
          el.classList.toggle('is-invalid', !!invalid);
        } else if (invalid) {
          el.classList?.add?.('is-invalid');
        } else {
          el.classList?.remove?.('is-invalid');
        }
        if (invalid) {
          if (typeof el.setAttribute === 'function') el.setAttribute('aria-invalid', 'true');
        } else if (typeof el.removeAttribute === 'function') {
          el.removeAttribute('aria-invalid');
        }
        if (typeof el.setCustomValidity === 'function') {
          el.setCustomValidity(invalid && message ? message : '');
        }
      };
      const contactHintEl = form.querySelector('#contato-hint');
      if (statusEl && !statusEl.id) statusEl.id = 'form-status';
      const applyContactDescribedBy = (invalid) => {
        const ids = [];
        if (contactHintEl?.id) ids.push(contactHintEl.id);
        if (invalid && statusEl?.id) ids.push(statusEl.id);
        const value = ids.join(' ');
        [emailEl, phoneEl].forEach((el) => {
          if (!el) return;
          if (value && typeof el.setAttribute === 'function') el.setAttribute('aria-describedby', value);
          else if (!value && typeof el.removeAttribute === 'function') el.removeAttribute('aria-describedby');
        });
      };
      const isVisibleBox = (el) => {
        if (!el || typeof el.getBoundingClientRect !== 'function') return false;
        const r = el.getBoundingClientRect();
        const cs = typeof getComputedStyle === 'function' ? getComputedStyle(el) : null;
        if (cs && (cs.display === 'none' || cs.visibility === 'hidden' || Number(cs.opacity) === 0)) return false;
        return r.width > 0 && r.height > 0;
      };
      const boxFullyInViewport = (el) => {
        const r = el.getBoundingClientRect();
        const vh = window.innerHeight || 0;
        const vw = window.innerWidth || 0;
        return r.top >= -1 && r.left >= -1 && r.bottom <= vh + 1 && r.right <= vw + 1;
      };
      const withInstantScroll = (fn) => {
        const root = document.documentElement;
        const style = root && root.style;
        const prev = style ? style.scrollBehavior : '';
        if (style) style.scrollBehavior = 'auto';
        try { fn(); } finally { if (style) style.scrollBehavior = prev; }
      };
      const revealStep = (n) => {
        const panel = form.querySelector(`[data-form-step="${n}"]`);
        if (!panel || !panel.classList.contains('is-active')) return;
        const heading = panel.querySelector('legend, h2, h3, [data-step-heading]');
        const scrollTarget = heading || panel;
        withInstantScroll(() => {
          if (scrollTarget && typeof scrollTarget.scrollIntoView === 'function') {
            try { scrollTarget.scrollIntoView({ block: 'start', inline: 'nearest', behavior: 'instant' }); }
            catch (_) { scrollTarget.scrollIntoView(true); }
          }
        });
        if (heading && !heading.hasAttribute('tabindex')) heading.setAttribute('tabindex', '-1');
        const visibleControl = [...panel.querySelectorAll('input:not([type="hidden"]):not([tabindex="-1"]), select, textarea, button')]
          .find((el) => isVisibleBox(el) && !el.disabled && el.getAttribute('aria-hidden') !== 'true');
        const focusTarget = (heading && isVisibleBox(heading)) ? heading : (visibleControl || heading);
        if (focusTarget && typeof focusTarget.focus === 'function') {
          try { focusTarget.focus({ preventScroll: true }); } catch (_) { focusTarget.focus(); }
          if (!boxFullyInViewport(focusTarget)) {
            withInstantScroll(() => {
              try { focusTarget.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' }); }
              catch (_) { focusTarget.scrollIntoView(true); }
            });
          }
        }
      };
      const afterLayout = (fn) => {
        void form.offsetHeight;
        const run = () => {
          void form.offsetHeight;
          fn();
        };
        if (typeof requestAnimationFrame === 'function') {
          requestAnimationFrame(() => requestAnimationFrame(run));
        } else {
          setTimeout(run, 0);
        }
      };
      // Troca sincrona de painel, sem foco nem rolagem: e o que o envio usa
      // quando precisa devolver o visitante ao essencial antes de apontar o
      // campo invalido (um controle em display:none nao recebe foco).
      const showPanel = (n) => {
        formStep = n;
        if (step1) step1.classList.toggle('is-active', n === 1);
        if (step2) step2.classList.toggle('is-active', n === 2);
        form.querySelectorAll('[data-step-indicator]').forEach((ind) => {
          const sn = Number(ind.getAttribute('data-step-indicator'));
          ind.classList.toggle('is-active', sn === n);
          ind.classList.toggle('is-done', sn < n);
        });
      };
      const setStep = (n) => {
        showPanel(n);
        afterLayout(() => revealStep(n));
      };

      const clearContactValidity = () => {
        // Empty optional channel must not stay aria-invalid after the group is satisfied.
        setControlInvalid(emailEl, false);
        setControlInvalid(phoneEl, false);
        applyContactDescribedBy(false);
      };
      const requireEmailOrPhone = () => {
        const email = (emailEl?.value || '').trim();
        const phone = (phoneEl?.value || '').trim();
        if (email || phone) {
          clearContactValidity();
          return true;
        }
        const msg = 'Informe um WhatsApp ou um e-mail para receber a resposta.';
        // One validity group, one summary — not two native field errors.
        setControlInvalid(emailEl, true);
        setControlInvalid(phoneEl, true);
        showFormStatus(msg, 'error');
        applyContactDescribedBy(true);
        return false;
      };
      // Finite aggregate only: never disclose a field, value, native message, or token.
      const validationCategory = () => {
        const contactHasFormatError = [emailEl, phoneEl].some((el) => {
          const value = String(el?.value || '').trim();
          if (!value) return false;
          if (el?.validity && typeof el.validity.valid === 'boolean') return !el.validity.valid;
          return typeof el?.checkValidity === 'function' && !el.checkValidity();
        });
        return contactHasFormatError ? 'contact_format' : 'required';
      };
      const validateStep1 = () => {
        markStart();
        let ok = true;
        if (nomeEl && !(nomeEl.value || '').trim()) {
          setControlInvalid(nomeEl, true, 'Informe o seu nome.');
          ok = false;
        } else {
          setControlInvalid(nomeEl, false);
        }
        if (!requireEmailOrPhone()) ok = false;
        if (estagioEl && !estagioEl.value) {
          setControlInvalid(estagioEl, true, 'Escolha o tipo de necessidade; se não souber, marque a primeira opção.');
          ok = false;
        } else {
          setControlInvalid(estagioEl, false);
        }
        if (!ok) {
          form.reportValidity();
          const firstInvalid = form.querySelector('.is-invalid, :invalid');
          const errSummary = form.querySelector('[data-form-error-summary], #form-status, [role="alert"]');
          withInstantScroll(() => {
            if (firstInvalid && typeof firstInvalid.focus === 'function') {
              try { firstInvalid.focus({ preventScroll: true }); } catch (_) { firstInvalid.focus(); }
              if (typeof firstInvalid.scrollIntoView === 'function') {
                try { firstInvalid.scrollIntoView({ block: 'nearest', behavior: 'instant' }); }
                catch (_) { firstInvalid.scrollIntoView(true); }
              }
            } else if (errSummary && typeof errSummary.focus === 'function') {
              if (!errSummary.hasAttribute('tabindex')) errSummary.setAttribute('tabindex', '-1');
              try { errSummary.focus({ preventScroll: true }); } catch (_) { errSummary.focus(); }
            }
          });
          track('lead_form_error', {
            page_path: pagePath,
            content_cluster: defaultCluster,
            device_context: deviceContext,
            destination_type: 'form',
            form_step: 1,
            validation_category: validationCategory(),
          });
          return false;
        }
        showFormStatus('', '');
        const j = stageToJourney(estagioEl?.value);
        applyJourneyToForm(j);
        applySituation();
        return true;
      };
      applySituation();

      estagioEl?.addEventListener('change', () => {
        const v = (estagioEl.value || '').slice(0, 80);
        if (!v) return;
        const j = stageToJourney(v);
        applyJourneyToForm(j);
        applySituation();
        track('qualification_stage_select', {
          page_path: pagePath,
          content_cluster: defaultCluster,
          device_context: deviceContext,
          stage_category: v,
          journey: j,
        });
      });
      urgenciaEl?.addEventListener('change', () => {
        const v = (urgenciaEl.value || '').slice(0, 80);
        if (!v) return;
        track('qualification_urgency_select', {
          page_path: pagePath,
          content_cluster: defaultCluster,
          device_context: deviceContext,
          urgency_category: v,
          journey: form.querySelector('#jornada-hidden')?.value || '',
        });
        updateOfferFitHint();
      });
      [faixaContratoEl, riscoEmJogoEl, frequenciaEl, maturidadeEl, capacidadeEl].forEach((el) => {
        el?.addEventListener('change', updateOfferFitHint);
      });
      emailEl?.addEventListener('input', () => { clearContactValidity(); showFormStatus('', ''); });
      phoneEl?.addEventListener('input', () => { clearContactValidity(); showFormStatus('', ''); });

      form.querySelectorAll('[data-form-next]').forEach((btn) => {
        btn.addEventListener('click', () => {
          if (!validateStep1()) return;
          if (multi) {
            setStep(2);
            track('lead_form_step', {
              page_path: pagePath,
              content_cluster: defaultCluster,
              device_context: deviceContext,
              form_step: 2,
              journey: form.querySelector('#jornada-hidden')?.value || stageToJourney(estagioEl?.value),
              stage_category: (estagioEl?.value || '').slice(0, 80),
            });
          }
        });
      });
      form.querySelectorAll('[data-form-back]').forEach((btn) => {
        btn.addEventListener('click', () => {
          setStep(1);
          track('lead_form_step', {
            page_path: pagePath,
            content_cluster: defaultCluster,
            device_context: deviceContext,
            form_step: 1,
            journey: form.querySelector('#jornada-hidden')?.value || '',
          });
        });
      });

      // CONVERSAO-20261128 (P2-1). Formularios de um passo (pilares) validam
      // tudo de uma vez: o navegador mostrava um balao por campo e a regra
      // "WhatsApp ou e-mail" so aparecia no envio seguinte. Sem JS, a
      // validacao nativa continua valendo.
      if (!multi && typeof form.noValidate === 'boolean') form.noValidate = true;
      const consentEl = form.querySelector('input[name="consentimento"]');
      const joinMissing = (items) => (items.length < 2
        ? items.join('')
        : `${items.slice(0, -1).join(', ')} e ${items[items.length - 1]}`);
      const validateSingleStep = () => {
        markStart();
        const missing = [];
        const flagged = new Set();
        let firstInvalid = null;
        const flag = (el, invalid, message) => {
          if (!el) return;
          setControlInvalid(el, invalid, message);
          if (!invalid) return;
          flagged.add(el);
          if (!firstInvalid) firstInvalid = el;
        };
        if (nomeEl) {
          const empty = nomeEl.required && !(nomeEl.value || '').trim();
          flag(nomeEl, empty, 'Informe o seu nome.');
          if (empty) missing.push('o nome');
        }
        if (emailEl || phoneEl) {
          const email = (emailEl?.value || '').trim();
          const phone = (phoneEl?.value || '').trim();
          if (!email && !phone) {
            flag(phoneEl || emailEl, true);
            setControlInvalid(emailEl, true);
            setControlInvalid(phoneEl, true);
            if (emailEl) flagged.add(emailEl);
            if (phoneEl) flagged.add(phoneEl);
            applyContactDescribedBy(true);
            missing.push('um WhatsApp ou e-mail para a resposta');
          } else {
            clearContactValidity();
            if (phone && phoneEl?.validity && !phoneEl.validity.valid) {
              flag(phoneEl, true);
              missing.push('o WhatsApp com DDD e 10 ou 11 dígitos');
            }
            if (email && emailEl?.validity && !emailEl.validity.valid) {
              flag(emailEl, true);
              missing.push('o e-mail completo');
            }
          }
        }
        if (consentEl) {
          const unchecked = consentEl.required && !consentEl.checked;
          flag(consentEl, unchecked, 'Marque a autorização para receber o retorno.');
          if (unchecked) missing.push('a autorização de uso dos dados');
        }
        const others = [...(form.elements || [])].filter((el) => el && el.willValidate
          && !flagged.has(el) && el.validity && !el.validity.valid);
        others.forEach((el) => flag(el, true));
        if (others.length) missing.push('os campos destacados');
        if (!missing.length) return true;
        // O foco vai ao primeiro campo pendente na ordem da pagina (campos de
        // qualificacao podem vir antes do nome).
        flagged.forEach((el) => {
          if (el === firstInvalid || typeof el.compareDocumentPosition !== 'function') return;
          // 4 = DOCUMENT_POSITION_FOLLOWING: firstInvalid vem depois de el.
          if (firstInvalid && (el.compareDocumentPosition(firstInvalid) & 4)) firstInvalid = el;
        });
        showFormStatus(`Para enviar, falta ${joinMissing(missing)}.`, 'error');
        if (firstInvalid && typeof firstInvalid.focus === 'function') {
          withInstantScroll(() => {
            try { firstInvalid.focus({ preventScroll: true }); } catch (_) { firstInvalid.focus(); }
            if (!boxFullyInViewport(firstInvalid) && typeof firstInvalid.scrollIntoView === 'function') {
              try { firstInvalid.scrollIntoView({ block: 'center', behavior: 'instant' }); }
              catch (_) { firstInvalid.scrollIntoView(true); }
            }
          });
        }
        track('lead_form_error', {
          page_path: pagePath,
          content_cluster: defaultCluster,
          device_context: deviceContext,
          destination_type: 'form',
          form_step: formStep,
          validation_category: validationCategory(),
        });
        return false;
      };

      // CONVERSAO-20261128 (P0-1). O desafio antiabuso fica acima do botao.
      // Enquanto ele estiver visivel e sem token, o POST seria recusado com
      // 403 anti_abuse; em vez de enviar, o visitante e levado ao desafio.
      const turnstileSlotEl = form.querySelector('#turnstile-slot');
      const TURNSTILE_PENDING_MESSAGE = 'Conclua a verificação acima do botão e envie de novo.';
      const turnstileReady = () => Boolean(turnstileSlotEl && !turnstileSlotEl.hidden
        && window.turnstile && typeof window.turnstile.render === 'function');
      const turnstileToken = () => String(form.querySelector('[name="cf-turnstile-response"]')?.value || '').trim();
      let turnstileBlocks = 0;
      // Quem fica preso na verificação duas vezes recebe um caminho direto,
      // com os mesmos canais já publicados na página.
      const offerDirectContact = () => {
        if (!statusEl || typeof document.createTextNode !== 'function') return;
        const chat = document.querySelector('a[href^="https://wa.me/"]');
        const options = [
          chat && [chat.getAttribute('href'), 'WhatsApp'],
          ['mailto:tiago.sasaki@confenge.com.br', 'e-mail'],
        ].filter(Boolean);
        statusEl.appendChild(document.createTextNode(' Se ela não abrir ou não concluir, fale direto por '));
        options.forEach(([href, label], index) => {
          if (index) statusEl.appendChild(document.createTextNode(' ou '));
          const link = document.createElement('a');
          link.setAttribute('href', href);
          link.textContent = label;
          statusEl.appendChild(link);
        });
        statusEl.appendChild(document.createTextNode('.'));
      };
      const pointToTurnstile = () => {
        showFormStatus(TURNSTILE_PENDING_MESSAGE, 'error');
        turnstileBlocks += 1;
        if (turnstileBlocks > 1) offerDirectContact();
        if (!turnstileSlotEl) return;
        if (!turnstileSlotEl.hasAttribute('tabindex')) turnstileSlotEl.setAttribute('tabindex', '-1');
        withInstantScroll(() => {
          try { turnstileSlotEl.focus({ preventScroll: true }); } catch (_) { turnstileSlotEl.focus(); }
          if (!boxFullyInViewport(turnstileSlotEl) && typeof turnstileSlotEl.scrollIntoView === 'function') {
            try { turnstileSlotEl.scrollIntoView({ block: 'center', behavior: 'instant' }); }
            catch (_) { turnstileSlotEl.scrollIntoView(true); }
          }
        });
      };

      form.addEventListener('submit', (event) => {
        // A disabled button does not cover Enter or duplicate programmatic
        // submit events. Keep exactly one receipt-bearing request active.
        if (submissionInFlight) {
          event.preventDefault();
          return;
        }
        if (submissionCompleted) {
          event.preventDefault();
          return;
        }
        if (multi) {
          // LAPIDACAO-COMERCIAL-20260918 (§8.1). O painel de detalhes e
          // opcional de verdade: consentimento e envio ficam fora dos dois
          // paineis, e o essencial (nome, um canal, necessidade) e validado
          // aqui, no envio, com a mesma associacao de erro do botao de
          // detalhes. Se o visitante estiver no painel de detalhes com o
          // essencial invalido, o painel volta antes do foco no campo.
          const essentialsOk = Boolean((nomeEl?.value || '').trim())
            && Boolean((emailEl?.value || '').trim() || (phoneEl?.value || '').trim())
            && Boolean(estagioEl?.value);
          if (!essentialsOk && formStep !== 1) showPanel(1);
          if (!validateStep1()) {
            event.preventDefault();
            return;
          }
        }
        if (!multi && !validateSingleStep()) {
          event.preventDefault();
          return;
        }
        if (!requireEmailOrPhone() || !form.checkValidity()) {
          event.preventDefault();
          form.reportValidity();
          track('lead_form_error', {
            page_path: pagePath,
            content_cluster: defaultCluster,
            device_context: deviceContext,
            destination_type: 'form',
            form_step: formStep,
            validation_category: validationCategory(),
          });
          return;
        }
        const usesFetch = typeof window.fetch === 'function' && form.getAttribute('data-ajax') !== 'false';
        if (usesFetch && turnstileReady() && !turnstileToken()) {
          event.preventDefault();
          pointToTurnstile();
          // Categoria propria: misturada a 'required', escondia quem preencheu
          // tudo e ficou preso na verificacao. Sem token nem texto do visitante.
          track('lead_form_error', {
            page_path: pagePath,
            content_cluster: defaultCluster,
            device_context: deviceContext,
            destination_type: 'form',
            form_step: formStep,
            validation_category: 'antibot_pending',
          });
          return;
        }
        const journey = form.querySelector('#jornada-hidden')?.value
          || stageToJourney(estagioEl?.value);
        applyJourneyToForm(journey);
        showFormStatus('', '');
        const assetId = (form.querySelector('[name="asset_id"]')?.value || '').slice(0, 80);
        const routeFamily = (form.querySelector('[name="route_family"]')?.value || '').slice(0, 80);
        const publicSlug = (form.querySelector('[name="public_id_slug"]')?.value || '').slice(0, 80);
        const ctaId = (form.querySelector('[name="cta_id"]')?.value || '').slice(0, 80);
        const routed = typeof window.confengeRouteOfferFit === 'function'
          ? window.confengeRouteOfferFit(readOfferFitInput())
          : null;
        track('lead_form_submit', {
          page_path: pagePath,
          content_cluster: defaultCluster,
          device_context: deviceContext,
          destination_type: 'form',
          stage_category: (estagioEl?.value || '').slice(0, 80),
          urgency_category: (urgenciaEl?.value || '').slice(0, 80),
          journey: journey || '',
          cta_label: (estagioEl?.value || '').slice(0, 80),
          route_family: routeFamily,
          asset_id: assetId,
          cta_id: ctaId,
          ticket_band_category: (faixaContratoEl?.value || '').slice(0, 40),
          risk_band_category: (riscoEmJogoEl?.value || '').slice(0, 40),
          frequency_category: (frequenciaEl?.value || '').slice(0, 40),
          docs_category: (maturidadeEl?.value || '').slice(0, 40),
          capacity_category: (capacidadeEl?.value || '').slice(0, 40),
          next_step_category: usesPublicWorksLadder() ? (routed?.next_step || '').slice(0, 40) : '',
        });
        if (assetId) {
          // O envio do formulario e um cta_click de intencao (destination_type=form):
          // sem o campo o consumidor closed-loop o trataria como legado.
          track('cta_click', {
            page_path: pagePath,
            route_family: routeFamily,
            asset_id: assetId,
            cta_id: ctaId,
            destination_type: 'form',
          });
        }

        // Progressive enhancement: POST to production lead function (receipt-bearing),
        // then FormSubmit/Netlify Forms, then WhatsApp operational fallback.
        if (typeof window.fetch === 'function' && form.getAttribute('data-ajax') !== 'false') {
          event.preventDefault();
          submissionInFlight = true;
          const dest = safeSuccessDestination(
            form.getAttribute('data-success-destination') || JOURNEY_ACTIONS[journey],
          );
          const fd = new FormData(form);
          if (!fd.get('form-name')) fd.set('form-name', form.getAttribute('name') || 'diagnostico-b2g');
          if (!fd.get('jornada')) fd.set('jornada', journey || '');
          const payload = {};
          fd.forEach((val, key) => { payload[key] = String(val); });
          const submitBtn = form.querySelector('[type="submit"]');
          const submitHadFocus = document.activeElement === submitBtn;
          let restoreSubmitFocus = false;
          if (submitBtn) submitBtn.disabled = true;
          showFormStatus('Enviando. Não feche a página.', 'ok');
          const finishOk = (receipt) => {
            const protocol = (receipt && (receipt.lead_id || receipt.receipt_id))
              ? String(receipt.lead_id || receipt.receipt_id).slice(0, 32)
              : '';
            track('lead_form_success', {
              page_path: pagePath,
              content_cluster: defaultCluster,
              device_context: deviceContext,
              destination_type: 'form',
              journey: journey || '',
              receipt_id: protocol,
              route_family: routeFamily,
              asset_id: assetId,
              cta_id: ctaId,
            });
            track('lead_persisted', {
              page_path: pagePath,
              lead_id: protocol,
              content_cluster: defaultCluster,
              journey: journey || '',
              route_family: routeFamily,
              asset_id: assetId,
              cta_id: ctaId,
              public_id_slug: publicSlug,
              source: 'CONFENGE_WEB',
            });
            try {
              if (protocol) {
                sessionStorage.setItem('confenge_last_receipt', protocol);
                sessionStorage.setItem('confenge_last_receipt_destination', dest);
              }
              if (receiptRequired) {
                sessionStorage.removeItem(receiptStorageKey());
                sessionStorage.removeItem(materialStorageKey());
              }
            } catch (_) { /* private mode */ }
            if (receiptRequired) volatileMaterialHashes.delete(materialStorageKey());
            if (form.getAttribute('data-success-inline') === 'true') {
              submissionCompleted = true;
              form.querySelectorAll('fieldset').forEach(fieldset => { fieldset.disabled = true; });
              showFormStatus(`Sua consulta foi registrada. Protocolo: ${protocol}. A equipe da CONFENGE retornará pelo contato informado para conferir a disponibilidade e definir os próximos passos. Nenhuma cobrança foi realizada.`, 'ok');
              if (statusEl) { statusEl.tabIndex = -1; statusEl.focus(); }
              flushAnalytics();
              return;
            }
            const q = protocol
              ? `${dest}${dest.includes('?') ? '&' : '?'}receipt=${encodeURIComponent(protocol)}`
              : dest;
            flushAnalytics();
            window.location.assign(q);
          };
          // A Turnstile token is single use. After a timeout or a refusal the
          // token in the hidden input is already spent, so a retry with it
          // would be refused at the anti-abuse gate. Ask the widget for a
          // fresh token; the widget loads lazily, so it may not exist yet.
          const resetTurnstile = () => {
            try {
              if (window.turnstile && typeof window.turnstile.reset === 'function') {
                const widget = form.querySelector('.cf-turnstile');
                if (widget) window.turnstile.reset(widget);
                else window.turnstile.reset();
              }
            } catch (_) { /* optional anti-abuse */ }
          };
          const finishFallback = (reason, indeterminate = false) => {
            resetTurnstile();
            const stage = (estagioEl?.value || '').slice(0, 80);
            const msg = encodeURIComponent(
              `Olá, CONFENGE. Tentei enviar pelo formulário do site (${stage || journey || 'contato'}) e não recebi confirmação. Preciso de retorno.`,
            );
            // The POST already left this browser. A deadline, an unreadable body or a
            // proxy error do NOT prove nothing was written, so the wording must not
            // assert it. Only a refusal that never reached the server may say that.
            const leftTheBrowser = indeterminate || reason === 'timeout' || reason === 'receipt_unconfirmed';
            showFormStatus(
              leftTheBrowser
                ? 'Não recebemos a confirmação a tempo. O seu pedido pode ter sido registrado; não reescreva os dados. Tente enviar de novo (o mesmo pedido, sem duplicar) ou use o WhatsApp abaixo. O protocolo só aparece depois que o registro é confirmado.'
                : 'Não foi possível registrar o envio. Use o WhatsApp abaixo para não perder o contato: o protocolo só aparece depois que o registro é confirmado.',
              'error',
            );
            track('lead_form_backend_error', {
              page_path: pagePath,
              content_cluster: defaultCluster,
              device_context: deviceContext,
              destination_type: 'form_fallback_whatsapp',
              journey: journey || '',
              error_code: String(reason || 'unknown').slice(0, 40),
            });
            const wa = document.createElement('a');
            wa.href = `https://wa.me/5548988344559?text=${msg}`;
            wa.target = '_blank';
            wa.rel = 'noopener';
            wa.className = 'button button-primary';
            wa.textContent = 'Continuar pelo WhatsApp';
            if (statusEl && !statusEl.querySelector('[data-wa-fallback]')) {
              wa.setAttribute('data-wa-fallback', '1');
              statusEl.appendChild(document.createElement('br'));
              statusEl.appendChild(wa);
            }
          };
          // Idempotency key for double-submit protection (server-side). The
          // decided key overrides the hidden input copied by FormData: after a
          // timeout, edited material fields get a fresh key (A06-01).
          payload.idempotency_key = idempotencyKeyFor(payload)
            || payload.idempotency_key
            || `fe-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`;
          // Request-processing consent is `consentimento`. Analytics/marketing
          // denial, blocked storage, or missing cookies must not stop this POST.
          // Attribution already injected into hidden fields; ensure landing
          if (!payload.landing_page) payload.landing_page = pagePath;
          // Turnstile token if widget present
          const turnstileInput = form.querySelector('[name="cf-turnstile-response"]');
          if (turnstileInput && turnstileInput.value) {
            payload.turnstile_token = turnstileInput.value;
            payload['cf-turnstile-response'] = turnstileInput.value;
          }
          const controller = typeof AbortController !== 'undefined' ? new AbortController() : null;
          const configuredTimeout = Number(form.getAttribute('data-submit-timeout-ms') || 15000);
          const submitTimeout = Number.isFinite(configuredTimeout)
            ? Math.min(30000, Math.max(1000, configuredTimeout))
            : 15000;
          const timeoutId = controller ? setTimeout(() => controller.abort(), submitTimeout) : null;
          fetch('/api/web/lead', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              Accept: 'application/json',
              'Idempotency-Key': payload.idempotency_key || '',
            },
            body: JSON.stringify(payload),
            signal: controller ? controller.signal : undefined,
          }).then(async (res) => {
            const data = await res.json().catch(() => ({}));
            if ((res.status === 201 || res.status === 200) && data && data.ok && (data.lead_id || data.receipt_id)) {
              finishOk(data);
              return;
            }
            if ((res.status === 400 || res.status === 422) && data.error === 'project_interest_invalid') {
              restoreSubmitFocus = true;
              resetTurnstile();
              showFormStatus('Confira o município, a UF e o interesse. As dimensões do terreno podem ficar em branco.', 'error');
              return;
            }
            if (res.status === 403 && data && data.error === 'anti_abuse' && turnstileReady()) {
              // Nada foi gravado: o servidor recusou antes do registro. O token
              // usado ja foi consumido; um novo desafio fica acima do botao.
              resetTurnstile();
              pointToTurnstile();
              track('lead_form_backend_error', {
                page_path: pagePath,
                content_cluster: defaultCluster,
                device_context: deviceContext,
                destination_type: 'form',
                journey: journey || '',
                error_code: 'anti_abuse',
              });
              return;
            }
            if (res.status === 429) {
              restoreSubmitFocus = true;
              resetTurnstile();
              showFormStatus('Muitas tentativas. Aguarde um minuto e tente de novo.', 'error');
              track('lead_form_error', {
                page_path: pagePath,
                journey: journey || '',
                validation_category: 'rate_limited',
              });
              return;
            }
            if ((res.status === 200 || res.status === 201) && data && data.ok) {
              // A nominal success without the durable receipt is not a
              // confirmed lead. Treat it like an unknown delivery outcome.
              finishFallback('receipt_unconfirmed', true);
              return;
            }
            const error = new Error(data.error || `lead_http_${res.status}`);
            // A 5xx means the request reached an intermediary/server but not
            // whether durable persistence completed.  Do not tell the visitor
            // it was not registered until the server proves that refusal.
            error.deliveryIndeterminate = res.status >= 500;
            throw error;
          }).catch((err) => {
            restoreSubmitFocus = true;
            const timeout = err && err.name === 'AbortError';
            const indeterminate = timeout || !err || err.deliveryIndeterminate !== false;
            finishFallback(timeout ? 'timeout' : (err && err.message) || 'network', indeterminate);
          }).finally(() => {
            if (timeoutId) clearTimeout(timeoutId);
            submissionInFlight = false;
            if (submitBtn) {
              submitBtn.disabled = submissionCompleted;
              // Disabling a focused button moves focus to body in browsers.
              // Restore its place only after failure and only if the visitor
              // did not move focus elsewhere while the request was pending.
              if (restoreSubmitFocus && submitHadFocus && document.activeElement === document.body) {
                submitBtn.focus({ preventScroll: true });
              }
            }
          });
        }
      });
      form.addEventListener('invalid', () => {
        track('lead_form_error', {
          page_path: pagePath,
          content_cluster: defaultCluster,
          device_context: deviceContext,
          destination_type: 'form',
          form_step: formStep,
          validation_category: validationCategory(),
        });
      }, true);
      if (form.getAttribute('data-intent') === 'ready_project_interest') {
        document.querySelectorAll('[data-project-interest]').forEach(link => {
          link.addEventListener('click', () => {
            const select = form.querySelector('[name="project_kind"]');
            const kind = link.getAttribute('data-project-interest');
            if (select && [...select.options].some(option => option.value === kind)) select.value = kind;
          });
        });
      }
      // Exposes readiness for deterministic UI verification after all handlers bind.
      form.dataset.formReady = 'true';
    }

    // Qualified scroll (once at 50% and 75%)
    const scrollMarks = { 50: false, 75: false };
    const onScroll = () => {
      const doc = document.documentElement;
      const scrollable = doc.scrollHeight - window.innerHeight;
      if (scrollable <= 0) return;
      const pct = Math.round((window.scrollY / scrollable) * 100);
      [50, 75].forEach((mark) => {
        if (pct >= mark && !scrollMarks[mark]) {
          scrollMarks[mark] = true;
          track('qualified_scroll', {
            page_path: pagePath,
            content_cluster: defaultCluster,
            cta_position: `scroll_${mark}`,
            device_context: deviceContext,
          });
        }
      });
    };
    window.addEventListener('scroll', onScroll, { passive: true });

    // pSEO intelligence pages + home form with stored attribution
    const pseoRoot = document.body;
    const isPseoPage = !!(pseoRoot && (pseoRoot.getAttribute('data-pseo-page-id')
      || pseoRoot.getAttribute('data-pseo-page-type')
      || pagePath.includes('/inteligencia/')
      || pagePath.includes('/radar/')));
    const storedAttr = readStoredPseo();
    const hasPseoContext = isPseoPage
      || !!(storedAttr.pseo_page_id || storedAttr.page_type || fromUrl.pseo_page_id);

    const pseoBase = {
      page_path: pagePath,
      content_cluster: 'pseo',
      page_type: (pseoRoot && pseoRoot.getAttribute('data-pseo-page-type'))
        || storedAttr.page_type || fromUrl.page_type || 'unknown',
      pseo_page_id: (pseoRoot && pseoRoot.getAttribute('data-pseo-page-id'))
        || storedAttr.pseo_page_id || fromUrl.pseo_page_id || '',
      device_context: deviceContext,
      archetype: storedAttr.archetype || fromUrl.archetype || '',
      segment: storedAttr.segment || fromUrl.segment || '',
      region: storedAttr.region || fromUrl.region || '',
      intent: storedAttr.intent || fromUrl.intent || '',
      source_run_id: storedAttr.source_run_id || fromUrl.source_run_id || '',
      dataset_hash: storedAttr.dataset_hash || fromUrl.dataset_hash || '',
    };

    // Persist body-level pSEO markers when on a leaf page
    if (isPseoPage && pseoRoot) {
      writeStoredPseo(mergeFirstTouch(storedAttr, {
        pseo_page_id: pseoRoot.getAttribute('data-pseo-page-id') || '',
        page_type: pseoRoot.getAttribute('data-pseo-page-type') || '',
      }, { internalReferrer: true }));
    }

    if (hasPseoContext) {
      // Prefill hidden fields (home form after CTA or native pSEO form)
      if (form) {
        PSEO_ATTR_KEYS.forEach((name) => {
          const fromBody = name === 'pseo_page_id'
            ? (pseoRoot && pseoRoot.getAttribute('data-pseo-page-id'))
            : (name === 'page_type' ? (pseoRoot && pseoRoot.getAttribute('data-pseo-page-type')) : null);
          const val = fromUrl[name] || storedAttr[name] || fromBody;
          if (val) ensureHidden(name, val);
        });
      }
      document.querySelectorAll('[data-pseo-event]').forEach((el) => {
        el.addEventListener('click', () => {
          const eventName = el.getAttribute('data-pseo-event') || 'pseo_cta_click';
          const allowed = {
            pseo_table_interaction: 1,
            pseo_source_open: 1,
            pseo_related_page_click: 1,
          };
          if (!allowed[eventName]) return;
          // Persist CTA click context before navigation
          const ctaPos = el.getAttribute('data-cta-position') || 'inline';
          writeStoredPseo(mergeFirstTouch(readStoredPseo(), {
            page_type: pseoBase.page_type,
            pseo_page_id: pseoBase.pseo_page_id,
            archetype: pseoBase.archetype,
            segment: pseoBase.segment,
            region: pseoBase.region,
            intent: pseoBase.intent,
            source_run_id: pseoBase.source_run_id,
            dataset_hash: pseoBase.dataset_hash,
            cta_position: ctaPos,
          }, { internalReferrer: true }));
          track(eventName, {
            page_path: pseoBase.page_path,
            content_cluster: 'pseo',
            page_type: pseoBase.page_type,
            pseo_page_id: pseoBase.pseo_page_id,
            device_context: deviceContext,
            cta_position: ctaPos,
            destination_type: (el.getAttribute('href') || '').includes('wa.me') ? 'whatsapp' : 'link',
          });
        });
      });
      document.querySelectorAll('[data-pseo-table]').forEach((table) => {
        table.addEventListener('click', () => {
          track('pseo_table_interaction', {
            page_path: pseoBase.page_path,
            content_cluster: 'pseo',
            page_type: pseoBase.page_type,
            pseo_page_id: pseoBase.pseo_page_id,
            device_context: deviceContext,
            cta_position: 'table',
          });
        }, { once: true });
      });
      // pSEO WhatsApp / form start / form submit are aliases of whatsapp_click /
      // lead_form_start / lead_form_submit. Do not dual-emit; attribution stays
      // on the canonical events and hidden fields.
    }
  };

  window.confengeTrack = track;

  // Tool modules can be evaluated before this public tracker is published.
  // Replay only the one bounded, enum-only deferred event after publication;
  // `track` still applies the normal opt-out and PII gates to every item.
  const drainDeferredReferralEvents = () => {
    const pending = Array.isArray(window.confengeDeferredEvents)
      ? window.confengeDeferredEvents.slice(-8)
      : [];
    window.confengeDeferredEvents = [];
    for (const item of pending) {
      const props = item && typeof item === 'object' && !Array.isArray(item) ? item.props : null;
      if (
        item?.event !== 'tool_referral_visit'
        || !props || typeof props !== 'object' || Array.isArray(props)
        || Object.keys(item).some(key => key !== 'event' && key !== 'props')
        || Object.keys(props).length !== 2
        || props.touch_outcome !== 'accepted'
        || !['persistent', 'memory'].includes(props.storage_mode)
      ) continue;
      track('tool_referral_visit', { touch_outcome: 'accepted', storage_mode: props.storage_mode });
    }
  };
  drainDeferredReferralEvents();

  /** Optional Cloudflare Turnstile — only loads when a public sitekey is present. */
  const initTurnstile = () => {
    try {
      if (document.querySelector('script[data-confenge-turnstile]')) return;
      const slot = document.getElementById('turnstile-slot');
      if (!slot) return;
      const key = (
        slot.getAttribute('data-turnstile-sitekey')
        || window.CONFENGE_TURNSTILE_SITEKEY
        || document.querySelector('meta[name="turnstile-sitekey"]')?.getAttribute('content')
        || ''
      ).trim();
      if (!key || key === 'SITEKEY' || key.length < 10) return;
      slot.hidden = false;
      const widget = slot.querySelector('.cf-turnstile');
      if (widget) widget.setAttribute('data-sitekey', key);
      const s = document.createElement('script');
      s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js';
      s.async = true;
      s.defer = true;
      s.setAttribute('data-confenge-turnstile', '1');
      document.head.appendChild(s);
    } catch (_) { /* optional anti-abuse */ }
  };

  /** Load the challenge when the visitor can submit, not on first paint. */
  const scheduleTurnstile = () => {
    const slot = document.getElementById('turnstile-slot');
    if (!slot) return;
    const form = slot.closest('form');
    const start = () => initTurnstile();
    if (form) {
      form.addEventListener('focusin', start, { once: true });
      form.addEventListener('pointerdown', start, { once: true });
    }
    if (typeof IntersectionObserver === 'function') {
      const io = new IntersectionObserver((entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
          io.disconnect();
          start();
        }
      }, { rootMargin: '320px 0px' });
      io.observe(form || slot);
    }
  };

  /**
   * Origem marcada no link (UTM), equipe e automação declarada. Só valores
   * curtos em formato de código entram; o resto da URL nunca é copiado.
   */
  const entryMeasurement = () => {
    const out = {};
    try {
      const params = new URLSearchParams(window.location.search);
      for (const [prop, name] of [['entry_source', 'utm_source'], ['entry_medium', 'utm_medium'],
        ['entry_campaign', 'utm_campaign'], ['entry_content', 'utm_content']]) {
        const value = String(params.get(name) || '').trim().toLowerCase();
        if (/^[a-z][a-z0-9._-]{1,59}$/.test(value) && !/\d{8}/.test(value)) out[prop] = value;
      }
      if (navigator.webdriver === true) out.automation = 'webdriver';
      const hash = window.location.hash;
      if (hash === '#medicao-equipe') localStorage.setItem('confenge_team', '1');
      if (hash === '#medicao-visitante') localStorage.removeItem('confenge_team');
      if (localStorage.getItem('confenge_team') === '1') out.audience = 'team';
    } catch (_) { /* a medição nunca afeta a página */ }
    return out;
  };

  const safeInit = () => {
    try {
      init();
      scheduleTurnstile();
      // Session + page view (no PII)
      try {
        const path = window.location.pathname || '/';
        if (!sessionStorage.getItem('confenge_session_logged')) {
          sessionStorage.setItem('confenge_session_logged', '1');
          track('session_start', {
            page_path: path,
            content_cluster: clusterFromPath(path),
            landing_page: path,
          });
        }
        // Attribute arrivals from the three authored public share links.
        // Keep the projection finite; never copy a query value, code or URL.
        const shareSource = (() => {
          if (!document.querySelector('[data-tool-share]')) return '';
          const params = new URLSearchParams(window.location.search);
          if (params.getAll('utm_campaign').join(',') !== 'ferramentas'
            || params.getAll('utm_medium').join(',') !== 'referral') return '';
          switch (params.getAll('utm_source').join(',')) {
            case 'confenge_share': return 'tool-share-copy';
            case 'linkedin': return 'tool-share-linkedin';
            case 'whatsapp': return 'tool-share-wa';
            default: return '';
          }
        })();
        track('page_view', {
          page_path: path,
          content_cluster: clusterFromPath(path),
          ...(shareSource ? { source_asset_id: shareSource } : {}),
          referrer_host: (() => {
            try { return document.referrer ? new URL(document.referrer).hostname.slice(0, 80) : ''; } catch (_) { return ''; }
          })(),
          ...entryMeasurement(),
        });
        if (document.body && document.body.getAttribute('data-lead-success') === '1') {
          track('confirmation_view', {
            page_path: path,
            journey: document.body.getAttribute('data-journey') || '',
            conversion: 'confirmation',
          });
        }
        document.querySelectorAll('[data-copy-email]').forEach((btn) => {
          btn.addEventListener('click', async () => {
            const email = btn.getAttribute('data-copy-email') || 'tiago.sasaki@confenge.com.br';
            try {
              if (navigator.clipboard && navigator.clipboard.writeText) {
                await navigator.clipboard.writeText(email);
              } else {
                const ta = document.createElement('textarea');
                ta.value = email;
                document.body.appendChild(ta);
                ta.select();
                document.execCommand('copy');
                ta.remove();
              }
              const prev = btn.textContent;
              btn.textContent = 'Copiado';
              setTimeout(() => { btn.textContent = prev; }, 1500);
              track('email_click', { page_path: path, destination_type: 'copy_email' });
            } catch (_) { /* ignore */ }
          });
        });
      } catch (_) { /* ignore */ }
    } catch (err) {
      if (window.CONFENGE_DEBUG_ANALYTICS) console.error('[confenge:init]', err);
    }
  };
  if (typeof document !== 'undefined' && document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', safeInit, { once: true });
  } else if (typeof document !== 'undefined') {
    safeInit();
  }
})();
