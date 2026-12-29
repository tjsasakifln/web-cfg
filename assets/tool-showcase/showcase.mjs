import { monthlyProOffer } from '/assets/js/tool-offers.mjs';

const walletButton = document.getElementById('meus-creditos');
// The ordinary share URL is public. A personal reward link is generated only
// by a verified account, and is advertised while exports are available.
const referralEntries = [...document.querySelectorAll('[data-referral-entry]')];
const contextualReferral = referralEntries.find(entry => entry.dataset.referralKind);
const isModela = document.getElementById('tool-credits') !== null;
const referralFragment = '#programa-indicacao';
const landingHash = location.hash;
const referralHandoff = walletButton && landingHash.startsWith(referralFragment);
const incomingReferral = new URLSearchParams(location.search).has('ref');

// Generic guides can show the standard invitation without downloading reward
// code. The wallet loads it on demand. Incoming codes still get first touch.
const referralRuntime = incomingReferral || contextualReferral || referralHandoff || isModela
  ? import('/assets/js/tool-referral.mjs?v=indicacao20261213').then(referral => {
    if (incomingReferral) referral.referralFirstTouch();
    return referral;
  }).catch(() => {
    if (incomingReferral) {
      const url = new URL(location.href);
      url.searchParams.delete('ref');
      try { history.replaceState(history.state, '', url); } catch {}
    }
    return null;
  }) : null;
const walletStatus = document.getElementById('meus-creditos-status');
const exportTerms = [...document.querySelectorAll('[data-tool-export-terms]')];
let wallet;
const sharedWallet = async () => {
  const { createToolCredits } = await import('/assets/js/tool-credits.mjs');
  wallet ??= createToolCredits({ toolId: 'modela-memoria', shared: true });
  return wallet;
};
const openWallet = async (packageId) => {
  try {
    const options = typeof packageId === 'string' ? { packageId } : undefined;
    if (!await (await sharedWallet()).open(options)) throw new Error('wallet unavailable');
    if (walletStatus) walletStatus.textContent = '';
    return true;
  } catch {
    if (walletStatus) walletStatus.textContent = 'A conta de créditos está indisponível. Tente novamente.';
    return false;
  }
};
const pricing = document.querySelector('[data-credit-packages]');
const pricingStatus = document.querySelector('[data-credit-pricing-status]');
const pricingNote = document.querySelector('[data-credit-pricing-note]');
const publicIntro = document.querySelector('[data-public-export-intro]');
const pricingLink = publicIntro?.querySelector('[data-tool-export-wallet]');
const oneTimePackages = config => {
  const candidates = (config?.purchasesEnabled === true && Array.isArray(config.packages) ? config.packages : []).filter(pack =>
    pack && /^creditos-(1|3|5|10|25|50)$/.test(pack.id) &&
    Number.isSafeInteger(pack.credits) && pack.credits > 0 &&
    pack.id === `creditos-${pack.credits}` && Number.isSafeInteger(pack.amountCents) && pack.amountCents > 0
  ).sort((a, b) => a.credits - b.credits);
  return new Set(candidates.map(pack => pack.id)).size === candidates.length ? candidates : [];
};
const updatePricingLink = hasPrices => {
  if (!pricingLink) return;
  pricingLink.href = hasPrices ? '#precos-exportacao' : '#como-funciona';
  pricingLink.textContent = hasPrices ? 'Ver créditos e preços' : 'Como funcionam os créditos';
};
const pricingUnavailable = (message) => {
  if (pricing) { pricing.replaceChildren(); pricing.hidden = true; }
  if (pricingStatus) pricingStatus.textContent = message;
  if (pricingNote) pricingNote.hidden = true;
  updatePricingLink(false);
};
const renderPricing = config => {
  if (!pricing) return;
  const available = config?.enabled === true && config.sharedExportsEnabled === true
    && Array.isArray(config.tools) && config.tools.includes('modela-memoria');
  if (!available) {
    pricingUnavailable('A conta de créditos está temporariamente indisponível. Continue experimentando as ferramentas e tente novamente mais tarde.');
    return;
  }
  const pro = monthlyProOffer(config);
  if ((config.purchasesEnabled !== true && !pro) || config.exportsPaused === true) {
    pricingUnavailable(config.exportsPaused === true
      ? 'As exportações estão temporariamente pausadas. Você pode continuar experimentando as ferramentas.'
      : 'Novas compras estão temporariamente indisponíveis. Consulte sua conta para ver o saldo e as exportações disponíveis.');
    return;
  }
  const packs = oneTimePackages(config);
  if (!packs.length && !pro) {
    pricingUnavailable('Não foi possível consultar os preços agora. Tente novamente ou verifique as opções na sua conta.');
    return;
  }
  const brl = value => new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(value / 100);
  const nodes = packs.map(pack => {
    const card = document.createElement('li');
    const heading = document.createElement('h4');
    heading.textContent = `${pack.credits} ${pack.credits === 1 ? 'crédito' : 'créditos'}`;
    const total = document.createElement('p');
    total.className = 'ts-credit-total'; total.textContent = brl(pack.amountCents);
    const unit = document.createElement('p');
    unit.className = 'ts-credit-unit';
    unit.textContent = pack.credits === 1 ? 'Uma exportação de resultado.'
      : `${brl(pack.amountCents / pack.credits)} por exportação, em média.`;
    const action = document.createElement('button');
    action.type = 'button'; action.className = 'ts-credit-choose';
    action.textContent = `Escolher ${pack.credits} ${pack.credits === 1 ? 'crédito' : 'créditos'}`;
    action.dataset.packageId = pack.id;
    action.dataset.eventName = 'cta_click';
    action.dataset.ctaId = `tool-pack-${pack.id}`;
    action.dataset.ctaPosition = 'tool_pricing';
    action.addEventListener('click', async () => {
      action.disabled = true;
      try {
        if (!await openWallet(pack.id) && pricingStatus) {
          pricingStatus.textContent = 'Não foi possível abrir a conta. Seu pagamento não foi iniciado. Tente novamente.';
        }
      } finally { action.disabled = false; }
    });
    card.append(heading, total, unit, action);
    return card;
  });
  if (pro) {
    const card=document.createElement('li'), title=document.createElement('h4'), price=document.createElement('strong'),
      description=document.createElement('p'), action=document.createElement('button');
    title.textContent='Confenge Pro';price.className='ts-credit-total';price.textContent=brl(pro.amountCents)+' / mês';
    const saving = (packs.some(pack => pack.credits === 1)
      && Number.isInteger(pro.savingPercent) && pro.savingPercent > 0 && pro.savingPercent <= 100)
      ? 'Economize '+pro.savingPercent+'% frente ao crédito unitário. ' : '';
    description.textContent=pro.credits+' exportações por ciclo pago. '+saving+'Renovação automática, sem fidelidade. Cancelamento pela conta.';
    action.type='button';action.className='ts-credit-choose';action.textContent='Conhecer Confenge Pro';
    action.addEventListener('click',()=>openWallet());
    card.append(title,price,description,action);nodes.unshift(card);
  }
  pricing.replaceChildren(...nodes); pricing.hidden = false;
  if (pricingStatus) pricingStatus.textContent = pro
    ? (packs.length ? 'Escolha créditos avulsos ou uma assinatura mensal. A conta gratuita não exige cartão.' : 'A assinatura mensal está disponível. As opções avulsas não puderam ser exibidas agora.')
    : 'Pacotes de créditos avulsos. O preço abaixo é o total da compra.';
  if (pricingNote) pricingNote.hidden = false;
  updatePricingLink(true);
  // A view is observed only when the prices enter the viewport. No search text,
  // account identity, input file or payment identifier enters public analytics.
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      if (!entries.some(entry => entry.isIntersecting)) return;
      observer.disconnect();
      try { window.confengeTrack?.('tool_commerce_step', { step: 'pricing_view', tool_id: 'shared-wallet' }); } catch {}
    });
    observer.observe(pricing);
  }
};
const openSharedReferral = async (entry = referralEntries[0], kind = 'catalog') => {
  try { if (await (await sharedWallet()).openReferral(kind)) return; } catch {}
  const holder = entry?.matches('a') ? entry.parentElement : entry;
  let status = holder?.querySelector('[role="status"]') ??
    entry?.closest('.tool-share')?.querySelector('.tool-share-status') ?? walletStatus;
  if (!status && holder) {
    status = document.createElement('span');
    status.setAttribute('role', 'status');
    holder.append(status);
  }
  if (status) status.textContent = 'A conta de créditos está indisponível. Tente novamente.';
};
const returning = landingHash === '#meus-creditos';
if (returning) {
  // Confirm through the account. Preserve an incoming referral before clearing
  // checkout query values, which do not confirm payment.
  const clearReturnQuery = () => {
    try { history.replaceState(history.state, '', location.pathname + location.hash); } catch {}
  };
  if (incomingReferral) referralRuntime.then(clearReturnQuery);
  else clearReturnQuery();
}

if (walletButton || referralEntries.length || exportTerms.length) {
  fetch('/api/web/tool-credits?op=config', { headers: { Accept: 'application/json' } })
    .then(response => response.ok ? response.json() : null)
    .then(async config => {
      renderPricing(config);
      const sharedEnabled = config?.enabled === true && config.sharedExportsEnabled === true
        && Array.isArray(config.tools) && config.tools.includes('modela-memoria');
      const modelaEnabled = isModela && config?.enabled === true
        && Array.isArray(config.tools) && config.tools.includes('modela-memoria');
      const referralsEnabled = (sharedEnabled || modelaEnabled) && config.exportsPaused !== true;
      const referral = await referralRuntime;
      const referralKindFor = entry => {
        const kind = entry?.dataset.referralKind;
        return referral && Object.hasOwn(referral.referralDestinations, kind) ? kind : 'catalog';
      };
      const toolReferralKind = referralKindFor(contextualReferral);
      if (sharedEnabled || modelaEnabled) {
        const single = oneTimePackages(config).find(pack => pack.credits === 1);
        const price = single && new Intl.NumberFormat('pt-BR', {
          style: 'currency', currency: 'BRL',
        }).format(single.amountCents / 100);
        if (price && config.purchasesEnabled === true) document.documentElement.dataset.toolCreditPrice = price;
        const copy = config.exportsPaused === true
          ? 'Use a ferramenta gratuitamente. As exportações por créditos estão temporariamente pausadas.'
          : 'Use a ferramenta gratuitamente. Cada conta verificada tem 2 exportações de cortesia por mês; as seguintes usam 1 crédito.'
            + (publicIntro ? ' As cortesias renovam todo mês, não acumulam e são compartilhadas entre as ferramentas.' : '')
            + (config.purchasesEnabled === true
              ? (price ? ` Crédito avulso: ${price}. Há pacotes na carteira.` : '')
              : (monthlyProOffer(config) ? ' Compras avulsas estão temporariamente indisponíveis.'
                : ' Novas compras estão temporariamente indisponíveis.'));
        for (const notice of exportTerms) {
          notice.querySelector('[data-tool-export-copy]').textContent = copy;
          notice.hidden = false;
          if (notice !== publicIntro) {
            const access = notice.querySelector('[data-tool-export-wallet]');
            access.href = '/ferramentas/#meus-creditos';
            access.textContent = 'Minha conta e créditos';
            access.target = '_blank';
            access.rel = 'noopener';
            access.addEventListener('click', async event => {
              // Isolated BIM pages use the existing central account handoff.
              if (globalThis.crossOriginIsolated === true) return;
              event.preventDefault();
              if (isModela) { document.getElementById('tool-credits').click(); return; }
              if (!await openWallet()) {
                let status = notice.querySelector('[role="status"]');
                if (!status) { status = document.createElement('span'); status.setAttribute('role', 'status'); notice.append(status); }
                status.textContent = ' A conta de créditos está indisponível. Tente novamente.';
              }
            });
          }
          if (referralsEnabled) {
            const offer = document.createElement('span');
            offer.className = 'tool-referral-summary';
            const heading = document.createElement('strong');
            heading.textContent = 'Ganhe créditos por indicação.';
            const link = document.createElement('a');
            const isolated = globalThis.crossOriginIsolated === true;
            const kind = isModela ? 'modela' : toolReferralKind;
            link.href = isModela && !isolated ? referralFragment : '/ferramentas/' + (referral?.referralHash(kind) ?? referralFragment);
            if (isolated) {
              link.target = '_blank';
              link.rel = 'noopener';
            }
            link.textContent = 'Pegar meu link de indicação';
            const status = document.createElement('span');
            status.setAttribute('role', 'status');
            offer.append(heading, ' Quando a nova conta indicada fizer a primeira exportação, mesmo de cortesia, você recebe 1 crédito. ', link, status);
            link.addEventListener('click', event => {
              if (isolated) return;
              event.preventDefault();
              if (isModela) referralEntries[0]?.querySelector('a')?.click();
              else openSharedReferral(offer, kind);
            });
            notice.append(offer);
          }
        }
      }
      if (publicIntro && !sharedEnabled) {
        publicIntro.querySelector('[data-tool-export-copy]').textContent =
          'Experimente as ferramentas gratuitamente. A emissão por créditos está temporariamente indisponível.';
      }
      if (walletButton && sharedEnabled) {
        walletButton.hidden = false;
        walletButton.addEventListener('click', openWallet);
        if (returning) openWallet();
      }
      if (referralsEnabled) {
        const sharedReferralEnabled = config.sharedExportsEnabled === true && !isModela;
        referralEntries.forEach(entry => {
          if (!isModela && !sharedReferralEnabled) return;
          entry.hidden = false;
          if (!sharedReferralEnabled) return;
          const trigger = entry.matches('a') ? entry : entry.querySelector('a[href*="#programa-indicacao"]');
          if (globalThis.crossOriginIsolated === true && trigger) {
            trigger.target = '_blank';
            trigger.rel = 'noopener';
            return;
          }
          trigger?.addEventListener('click', (event) => {
            event.preventDefault();
            openSharedReferral(entry, referralKindFor(entry));
          });
        });
        const returningReferralKind = referralHandoff && referral?.referralKindFromHash(landingHash);
        if (sharedReferralEnabled && returningReferralKind) openSharedReferral(referralEntries[0], returningReferralKind);
      }
    }).catch(() => {
      pricingUnavailable('Não foi possível consultar os preços agora. Atualize a página ou tente novamente mais tarde.');
      if (publicIntro) {
        publicIntro.querySelector('[data-tool-export-copy]').textContent =
          'Experimente as ferramentas gratuitamente. Não foi possível consultar a disponibilidade de exportação agora.';
      }
    });
}

const simplify = (value) => value.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();
const search = document.querySelector('[data-tool-search]');
if (search) {
  const input = search.querySelector('input');
  const format = search.querySelector('#ts-format');
  const clear = search.querySelector('[data-search-clear]');
  const status = document.querySelector('[data-search-status]');
  const groups = [...document.querySelectorAll('[data-group]')].map((group) => ({
    group,
    expanded: false,
    more: group.querySelector('[data-show-more]'),
    jump: document.querySelector('.ts-jumps a[href="#' + group.id + '"]'),
    cards: [...group.querySelectorAll('[data-tool-card]')].map((card) => ({
      card, text: simplify(card.textContent + ' ' + card.dataset.toolKeywords + ' ' + (card.dataset.toolFormat || '') +
        (/\bXLSX\b/.test(card.dataset.toolFormat || '') ? ' excel' : '')),
      formats: ((card.dataset.toolFormat || '').toUpperCase().match(/[A-Z]+[0-9]*/g) || [])
        .map(value => value.replace(/\d+$/, '')),
    })),
  }));
  const filter = () => {
    const tokens = simplify(input.value).trim().split(/\s+/).filter(Boolean);
    const chosenFormat = format?.value || '';
    const filtered = tokens.length > 0 || Boolean(chosenFormat);
    let total = 0;
    for (const item of groups) {
      const { group, jump, cards, more, expanded } = item;
      let count = 0;
      for (const { card, text, formats } of cards) {
        const match = tokens.every(token => text.includes(token)) && (!chosenFormat || formats.includes(chosenFormat));
        card.hidden = !match || Boolean(more && !filtered && !expanded && count >= 6);
        count += Number(match);
      }
      if (more) {
        more.hidden = filtered || expanded || count <= 6;
        more.textContent = `Ver mais ${Math.max(0, count - 6)} opções deste grupo`;
      }
      group.hidden = count === 0;
      if (jump) jump.hidden = count === 0;
      total += count;
    }
    clear.hidden = !input.value && !chosenFormat;
    status.textContent = !filtered ? '' : total === 0
      ? 'Nenhuma ferramenta encontrada. Tente outro termo, como IFC, foto ou aditivo.'
      : total === 1 ? '1 ferramenta encontrada.' : total + ' ferramentas encontradas.';
  };
  input.addEventListener('input', filter);
  input.addEventListener('search', filter);
  format?.addEventListener('change', filter);
  clear.addEventListener('click', () => {
    input.value = '';
    if (format) format.value = '';
    filter();
    input.focus();
  });
  search.hidden = false;
  for (const item of groups) item.more?.addEventListener('click', () => {
    const next = item.cards.find(({ card }) => card.hidden);
    item.expanded = true;
    filter();
    next?.card.querySelector('.ts-card-action')?.focus();
  });
  const exposeTarget = () => {
    const target = document.getElementById(location.hash.slice(1));
    const group = groups.find(item => item.cards.some(({ card }) => card === target));
    if (!group) return;
    group.expanded = true;
    input.value = '';
    if (format) format.value = '';
    filter();
    requestAnimationFrame(() => target.scrollIntoView({ block: 'start' }));
  };
  filter();
  exposeTarget();
  window.addEventListener('hashchange', exposeTarget);

  document.addEventListener('keydown', (event) => {
    const editing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName) || document.activeElement?.isContentEditable;
    if (event.key !== '/' || editing || event.metaKey || event.ctrlKey || event.altKey) return;
    event.preventDefault();
    input.focus();
  });
}

const groupLinks = [...document.querySelectorAll('[data-group-link]')];
if (groupLinks.length && 'IntersectionObserver' in window) {
  const linksByGroup = new Map(groupLinks.map((link) => [link.dataset.groupLink, link]));
  const markCurrent = (id) => {
    for (const [group, link] of linksByGroup) {
      if (group === id) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    }
  };
  const observer = new IntersectionObserver((entries) => {
    const visible = entries
      .filter((entry) => entry.isIntersecting && !entry.target.hidden)
      .sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0];
    if (visible) markCurrent(visible.target.id);
  }, { rootMargin: '-18% 0px -64% 0px', threshold: [0, .08, .2] });
  document.querySelectorAll('[data-group]').forEach((group) => observer.observe(group));
}

for (const panel of document.querySelectorAll('[data-tool-share]')) {
  const copy = panel.querySelector('[data-share-copy]');
  const native = panel.querySelector('[data-share-native]');
  const field = panel.querySelector('[data-share-url]');
  const status = panel.querySelector('[role="status"]');
  const url = field.value;
  const manual = () => {
    field.parentElement.hidden = false;
    field.focus();
    field.select();
    status.textContent = 'Selecione e copie o endereço da ferramenta.';
  };
  copy.hidden = false;
  copy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(url);
      status.textContent = 'Link copiado.';
    } catch {
      manual();
    }
  });
  if (typeof navigator.share === 'function') {
    native.hidden = false;
    native.addEventListener('click', async () => {
      try {
        await navigator.share({ title: panel.dataset.shareTitle, url });
      } catch (error) {
        if (error?.name !== 'AbortError') manual();
      }
    });
  }
}


for (const button of document.querySelectorAll('[data-card-share]')) {
  const card = button.closest('[data-tool-card]');
  const status = card.querySelector('[role="status"]');
  const { shareUrl: url, shareTitle: title } = button.dataset;
  button.hidden = false;
  button.addEventListener('click', async () => {
    try {
      if (typeof navigator.share === 'function') {
        await navigator.share({ title, url });
        return;
      }
      await navigator.clipboard.writeText(url);
      status.textContent = 'Link copiado.';
    } catch (error) {
      if (error?.name === 'AbortError') return;
      let field = card.querySelector('.ts-card-share-url');
      if (!field) {
        field = document.createElement('input');
        field.type = 'text';
        field.className = 'ts-card-share-url';
        field.setAttribute('aria-label', 'Link de ' + title);
        field.readOnly = true;
        field.value = url;
        status.after(field);
      }
      status.textContent = 'Selecione e copie o link.';
      field.focus();
      field.select();
    }
  });
}

if (document.querySelector('[data-offer-exposure]')) {
  import('/assets/js/offer-exposure.mjs').catch(() => {});
}

// Calculators without a lifecycle of their own record the view and the first
// action, once per page. The other tools already measure these steps.
const LIFECYCLE_BY_PAGE = new Set(['analise-de-viga-continua', 'calculadora-bdi', 'calculadora-de-beiral',
  'calculadora-psicrometrica', 'comparador-cronogramas', 'comparador-geometrico-ifc', 'conforto-termico',
  'conversor-utm-sirgas-2000', 'diagrama-fluxo-de-obra', 'diagrama-unifilar', 'energia-solar-fotovoltaica',
  'epanet-inp', 'federacao-bcf', 'geoportal', 'georreferenciador-ifc', 'geotecnia-cpt-estacas', 'inventario-ifc',
  'medir-planta-pdf', 'memorial-de-calculo', 'modelador-parametrico-3d', 'plantas-cortes-ifc',
  'propriedades-de-secoes', 'quantitativos-dxf', 'radier-solo-elastico', 'rede-de-agua',
  'secao-de-concreto-armado', 'trelicas-e-porticos']);
const measuredTool = /^\/ferramentas\/([a-z0-9-]+)\/(?:index\.html)?$/.exec(location.pathname)?.[1];
if (LIFECYCLE_BY_PAGE.has(measuredTool)) {
  const emit = name => { try { window.confengeTrack?.(name, { tool: measuredTool }); } catch { /* measurement never blocks a tool */ } };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => emit('tool_view'), { once: true });
  else emit('tool_view');
  const start = event => {
    if (!event.isTrusted || !event.target?.closest?.('main')) return;
    // Links, help sections and the credits notice are not use of the tool.
    if (!event.target.closest('button, input, select, textarea, canvas') || event.target.closest('[data-tool-export-terms], [data-referral-entry]')) return;
    for (const type of ['change', 'click']) document.removeEventListener(type, start, true);
    emit('tool_start');
  };
  for (const type of ['change', 'click']) document.addEventListener(type, start, true);
}
