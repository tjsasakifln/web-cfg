const KEY = 'confenge-tool-referral-v1';
const DURATION_MS = 30 * 864e5;
const DEFERRED_QUEUE = 'confengeDeferredEvents';
const MAX_DEFERRED_EVENTS = 8;
const REFERRAL_HASH = '#programa-indicacao';
let inMemory;
export const validReferral = value => typeof value === 'string' && /^[A-Za-z0-9_-]{16}$/.test(value);

// The first export can be a courtesy export, even while new purchases are paused.
export const referralAvailable = config => config?.enabled === true && config.exportsPaused !== true;

// Only these public destinations can receive a personal link. A visitor's
// current URL, file, search terms and work never become part of the invitation.
export const referralDestinations = Object.freeze({
  catalog: Object.freeze({
    url: '/ferramentas/',
    title: 'Ferramentas de engenharia da CONFENGE',
    pitch: 'Precisa montar um orçamento com o SINAPI ou dimensionar uma rede de água? Dá para fazer isso direto no navegador com as ferramentas da CONFENGE.',
  }),
  dwg: Object.freeze({
    url: '/cad/#cad-editor',
    title: 'Editor DWG da CONFENGE',
    pitch: 'Abra e edite DWG e DXF no navegador. Use seu arquivo ou teste os comandos com a planta de exemplo.',
  }),
  bim: Object.freeze({
    url: '/bim/#exemplo-ifc',
    title: 'Visualizador IFC da CONFENGE',
    pitch: 'Abra modelos IFC no navegador e experimente o fluxo do Pavilhão Ipê do modelo 3D aos quantitativos em Excel.',
  }),
  planilhas: Object.freeze({
    url: '/ferramentas/planilhas/',
    title: 'Planilhas de engenharia da CONFENGE',
    pitch: 'Escolha uma planilha de engenharia, teste com os valores de exemplo e confira a memória de cálculo antes de exportar para Excel.',
  }),
  modela: Object.freeze({
    url: '/avaliacao-imoveis-urbanos/inferencia/',
    title: 'Modela Pro da CONFENGE',
    pitch: 'Vai avaliar um imóvel urbano? Use o Modela Pro para organizar os dados de mercado e estimar o valor do imóvel por inferência estatística.',
  }),
});

export function referralKindFromHash(hash) {
  if (hash === REFERRAL_HASH) return 'catalog';
  if (!hash.startsWith(REFERRAL_HASH + '-')) return null;
  const kind = hash.slice(REFERRAL_HASH.length + 1);
  return Object.hasOwn(referralDestinations, kind) ? kind : null;
}

export function referralHash(kind) {
  return kind !== 'catalog' && Object.hasOwn(referralDestinations, kind) ? REFERRAL_HASH + '-' + kind : REFERRAL_HASH;
}

const deferredReferral = item => item?.event === 'tool_referral_visit'
  && item.props?.touch_outcome === 'accepted'
  && ['persistent', 'memory'].includes(item.props?.storage_mode);
const measure = props => {
  try {
    if (typeof window.confengeTrack === 'function') return window.confengeTrack('tool_referral_visit', props);
    const pending = Array.isArray(window[DEFERRED_QUEUE]) ? window[DEFERRED_QUEUE].filter(deferredReferral) : [];
    pending.push({ event: 'tool_referral_visit', props: { touch_outcome: 'accepted', storage_mode: props.storage_mode } });
    window[DEFERRED_QUEUE] = pending.slice(-MAX_DEFERRED_EVENTS);
  } catch {}
};

// One first-touch policy for the catalogue and the tools' shared account.
// The credit service is the only consumer of the stored code.
export function referralFirstTouch() {
  const now = Date.now();
  const url = new URL(location.href);
  const refs = url.searchParams.getAll('ref');
  if (refs.length) {
    url.searchParams.delete('ref');
    try { history.replaceState(history.state, '', url); } catch {}
  }
  try {
    const saved = JSON.parse(localStorage.getItem(KEY) || 'null');
    if (Number.isFinite(saved?.expires) && saved.expires > now && validReferral(saved.ref)) {
      inMemory = saved;
      return saved.ref;
    }
  } catch {}
  if (inMemory?.expires > now) return inMemory.ref;
  inMemory = undefined;
  if (refs.length === 1 && validReferral(refs[0])) {
    let storageMode = 'memory';
    const saved = { ref: refs[0], expires: now + DURATION_MS };
    try {
      localStorage.setItem(KEY, JSON.stringify(saved));
      if (JSON.parse(localStorage.getItem(KEY) || 'null')?.ref === refs[0]) storageMode = 'persistent';
    } catch {}
    inMemory = saved;
    measure({ touch_outcome: 'accepted', storage_mode: storageMode });
    return saved.ref;
  }
  try { localStorage.removeItem(KEY); } catch {}
  return '';
}
