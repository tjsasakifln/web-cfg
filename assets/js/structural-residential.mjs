// Landing page for the residential structural project.
// 1. Matches the visitor's video (utm_content / utm_campaign / hash) to a topic.
// 2. Adapts the first fold, the WhatsApp message and the form to that topic.
// 3. Runs the three-step request. The shared lead runtime still validates the
//    contact, sends the request and shows the receipt.
// Without this file the page keeps every topic, link and field visible.

const WHATSAPP = 'https://wa.me/5548988344559';
const plain = value => String(value || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-');

export function readTopics(root) {
  return [...root.querySelectorAll('[data-topic]')].map(node => ({
    id: node.dataset.topic,
    subject: node.dataset.topicSubject,
    need: node.dataset.topicNeed,
    keywords: (node.dataset.topicKeywords || '').split(' ').filter(Boolean),
    message: node.dataset.topicMessage,
    ownProposal: 'topicOwnProposal' in node.dataset,
    terms: node.querySelector('.sl-topic__terms')?.textContent || '',
  }));
}

export function matchTopic(topics, search, hash = '') {
  const params = new URLSearchParams(search);
  const anchor = plain(String(hash).replace(/^#/, ''));
  const byAnchor = topics.find(topic => topic.id === anchor);
  if (byAnchor) return byAnchor;
  for (const key of ['utm_content', 'utm_campaign']) {
    const value = plain(params.get(key));
    // The longest keyword wins, so a compound name beats a shared word.
    const hit = topics
      .flatMap(topic => topic.keywords.map(keyword => ({ topic, keyword })))
      .filter(({ keyword }) => value && `-${value}`.includes(`-${keyword}`))
      .sort((a, b) => b.keyword.length - a.keyword.length)[0];
    if (hit) return hit.topic;
  }
  return null;
}

export const cameFromVideo = search => plain(new URLSearchParams(search).get('utm_source')) === 'youtube';

const REVIEW = 'Quero uma segunda opinião sobre um projeto estrutural que recebi.';
const CLOSING = 'Quero falar sobre o projeto estrutural da minha casa.';

/** One sentence about where the person came from, plus what they want. */
export function whatsappMessage(topic, fromVideo, request = topic?.message || CLOSING) {
  const origin = fromVideo ? (topic ? `Vi o vídeo de vocês sobre ${topic.subject}. ` : 'Vi um vídeo de vocês no YouTube. ') : '';
  return `Olá, CONFENGE. ${origin}${request}`;
}

export function composeBrief(values, search = '') {
  const content = plain(new URLSearchParams(search).get('utm_content')).slice(0, 80);
  const place = [values.city, values.uf].filter(Boolean).join('/');
  return [
    ['Necessidade', values.need],
    ['Tema', values.topic],
    ['Local da obra', place],
    ['Área', values.area ? `${String(values.area).replace(/\s*m(?:²|2)?\s*$/i, '')} m²` : ''],
    ['Fase', values.phase],
    ['Origem', cameFromVideo(search) ? `YouTube${content ? ` (${content})` : ''}` : ''],
    ['Detalhes', values.notes],
  ].filter(([, value]) => value).map(([label, value]) => `${label}: ${String(value).trim()}`).join('\n').slice(0, 2000);
}

const PLAIN_AREA = value => {
  let text = String(value || '').trim().replace(/\s*m(?:²|2)?\s*$/i, '');
  if (/^[1-9]\.\d{3}(,\d{1,2})?$/.test(text)) text = text.replace('.', '');
  return text.replace(',', '.');
};
// Topics priced as a complete house project. The others are partial works.
// Steel frame, container and existing buildings are quoted by proposal here.
const HOUSE = ['', 'laje-trelicada', 'casa-terrea'];

/** Choices the server needs to price the request. It never receives a price. */
export function structuralQuoteFields({ need, topicId = '', other = false, area, days }) {
  if (need !== 'projeto' || other || !HOUSE.includes(topicId)) return { quote_other_service: '1' };
  return {
    quote_other_service: '', quote_area_m2: PLAIN_AREA(area), quote_deadline_days: days || '', quote_disciplines: 'estrutura',
    quote_building_type: 'new-residential', quote_system: 'conventional',
  };
}

/** Same integer rounding as the checkout, which always quotes again on the server. */
export function structuralPriceCents(pricing, areaText, days) {
  let text = String(areaText).trim();
  // "1.000" is a thousand in Brazil, the way this page writes it.
  if (/^[1-9]\.\d{3}(,\d{1,2})?$/.test(text)) text = text.replace('.', '');
  text = text.replace(',', '.');
  if (!/^\d{1,4}(\.\d{1,2})?$/.test(text)) return null;
  const area = Math.round(Number(text) * 100);
  if (area < pricing.areaMin * 100 || area > pricing.areaMax * 100) return null;
  const metered = Math.max(pricing.minCents, Math.floor((area * pricing.rateCents + 50) / 100));
  const band = (pricing.caps || []).find(c => area > c.aboveM2 * 100 && area <= c.upToM2 * 100);
  const base = band ? Math.min(metered, band.maxCents) : metered;
  const ref = pricing.referenceDays;
  if (days >= ref) return base;
  const down = days * (85 * ref + 1350);
  return Math.floor((2 * base * (85 * days + 1350) * ref + down) / (2 * down));
}

function initCalculator(doc) {
  const box = doc.querySelector('[data-price-calc]');
  if (!box) return;
  const pricing = Object.fromEntries(['rateCents', 'minCents', 'areaMin', 'areaMax', 'referenceDays'].map(key => [key, Number(box.dataset[key])]));
  pricing.caps = JSON.parse(box.dataset.caps);
  const area = box.querySelector('#calc-area');
  const days = box.querySelector('#calc-days');
  const total = box.querySelector('[data-calc-total]');
  const context = box.querySelector('[data-calc-context]');
  const buy = box.querySelector('a[href*="#monte-seu-projeto"]');
  const money = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' });
  const update = () => {
    const cents = structuralPriceCents(pricing, area.value, Number(days.value));
    area.setAttribute('aria-invalid', String(cents === null));
    box.classList.toggle('is-invalid', cents === null);
    if (buy) buy.href = cents === null ? '/projetos-prontos/#monte-seu-projeto' :
      `/projetos-prontos/?area=${Number(PLAIN_AREA(area.value))}&prazo=${Number(days.value)}&disciplinas=estrutura#monte-seu-projeto`;
    context.textContent = cents === null ? '' : `${area.value.trim()} m² em ${days.value} dias`;
    total.textContent = cents === null ? `Informe uma área de ${pricing.areaMin} a ${pricing.areaMax.toLocaleString('pt-BR')} m².` : money.format(cents / 100);
  };
  area.addEventListener('input', update);
  days.addEventListener('change', update);
  update();
}

export function initStructuralResidential(doc, win) {
  const { search, hash } = win.location;
  const topics = readTopics(doc);
  const form = doc.getElementById('formulario-contato');
  const track = (name, props) => {
    if (typeof win.confengeTrack === 'function') win.confengeTrack(name, { page_path: win.location.pathname, ...props });
  };

  const topicSelect = form.querySelector('[data-brief="topic"]');
  const needSelect = form.querySelector('[data-brief="need"]');
  const fromVideo = cameFromVideo(search);
  const videoTopic = matchTopic(topics, search);
  const setHref = (link, topic, video, request) => {
    link.href = `${WHATSAPP}?text=${encodeURIComponent(whatsappMessage(topic, video, request))}`;
  };

  // The rate per m² covers conventional new houses. For any other topic the
  // first card shows that topic's own terms instead of a price it cannot use.
  const rate = ['price', 'scope', 'cta'].map(part => doc.querySelector(`[data-rate-${part}]`));
  const [ratePrice, rateScope, rateCta] = rate;
  const original = { nodes: rate.map(node => node.innerHTML), href: rateCta.getAttribute('href'), ctaId: rateCta.dataset.ctaId, tema: rateCta.dataset.tema };
  let current = 1;
  let rateTopic = null;
  rateCta.addEventListener('click', () => {
    if (!rateTopic) return;
    topicSelect.value = rateTopic.subject;
    needSelect.value = rateTopic.need;
    show(1, false);
  });
  function applyRate(topic) {
    rate.forEach((node, index) => { node.innerHTML = original.nodes[index]; });
    rateCta.setAttribute('href', original.href);
    rateCta.dataset.ctaId = original.ctaId;
    rateCta.dataset.tema = original.tema;
    rateTopic = topic?.ownProposal ? topic : null;
    doc.querySelector('[data-hero-simulator]').hidden = Boolean(rateTopic);
    doc.querySelector('[data-hero-form]').hidden = !rateTopic;
    if (!topic?.ownProposal) return;
    ratePrice.querySelector('strong').textContent = 'Preço por proposta';
    ratePrice.querySelector('span').textContent = `para ${topic.subject}`;
    rateScope.textContent = topic.terms;
    rateCta.textContent = 'Pedir proposta';
    rateCta.setAttribute('href', '#formulario-contato');
    rateCta.dataset.ctaId = `${form.dataset.assetId}-offer-project-form`;
    rateCta.dataset.tema = topic.subject;
  }

  // First fold and direct channels. Only the video's own topic is announced as
  // "your video"; a topic opened by its anchor is just the topic being read.
  function applyTopic(topic) {
    const seen = fromVideo && (!topic || topic === videoTopic);
    if (topic) {
      const intro = seen ? `Você veio do vídeo sobre ${topic.subject}.` : `Seu tema: ${topic.subject}.`;
      doc.querySelector('[data-topic-match-label]').textContent = intro;
      const matchLink = doc.querySelector('[data-topic-match-link]');
      matchLink.textContent = 'Veja o que o projeto define.';
      matchLink.href = `#${topic.id}`;
      topicSelect.value = topic.subject;
      needSelect.value = topic.need;
      applyRate(topic);
      doc.querySelector('a[data-event-name="project_cta_click"][data-cta-position="hero"]').dataset.tema = topic.subject;
    }
    doc.querySelectorAll('[data-topic-link]').forEach(chip => {
      if (chip.dataset.topicLink === topic?.id) chip.setAttribute('aria-current', 'true');
      else chip.removeAttribute('aria-current');
    });
    if (!topic && !fromVideo) return;
    for (const position of ['hero', 'form-alternative']) {
      const link = doc.querySelector(`a[data-event-name="whatsapp_click"][data-cta-position="${position}"]`);
      setHref(link, topic, seen);
      if (topic) link.dataset.tema = topic.subject;
    }
    setHref(doc.querySelector('a[data-event-name="whatsapp_click"][data-cta-position="hero-offer"]'), topic, seen, REVIEW);
  }
  applyTopic(matchTopic(topics, search, hash));
  if (fromVideo && videoTopic) setHref(doc.querySelector(`[data-topic="${videoTopic.id}"] a[data-event-name="whatsapp_click"]`), videoTopic, true);
  win.addEventListener('hashchange', () => {
    const opened = matchTopic(topics, '', win.location.hash);
    if (opened) applyTopic(opened);
  });

  doc.querySelectorAll('[data-brief-need]').forEach(link => link.addEventListener('click', () => {
    // A general button keeps the service already chosen for the topic.
    if (link.dataset.briefNeed) needSelect.value = link.dataset.briefNeed;
    const chosen = topics.find(item => item.id === link.dataset.briefTopic);
    if (chosen) topicSelect.value = chosen.subject;
    show(1, false);
  }));

  // Three steps.
  const steps = [...form.querySelectorAll('[data-brief-step]')];
  function show(number, focus = true) {
    current = number;
    steps.forEach((step, index) => step.classList.toggle('is-active', index + 1 === number));
    form.querySelectorAll('[data-brief-progress]').forEach(item => {
      const own = Number(item.dataset.briefProgress);
      item.classList.toggle('is-active', own === number);
      item.classList.toggle('is-done', own < number);
    });
    if (focus) {
      const legend = steps[number - 1].querySelector('legend');
      legend.focus({ preventScroll: true });
      form.querySelector('.sl-progress').scrollIntoView({ block: 'start', behavior: 'auto' });
    }
  }
  const move = number => {
    show(number);
    track('lead_form_step', { form_step: number, destination_type: 'form', route_family: form.dataset.routeFamily });
  };
  form.querySelectorAll('[data-brief-next]').forEach(button => button.addEventListener('click', () => move(Math.min(3, current + 1))));
  form.querySelectorAll('[data-brief-back]').forEach(button => button.addEventListener('click', () => move(Math.max(1, current - 1))));

  const values = () => {
    const read = key => (form.querySelector(`[data-brief="${key}"]`)?.value || '').trim();
    return {
      need: needSelect.selectedOptions[0]?.textContent || '',
      topic: topicSelect.selectedIndex > 0 ? topicSelect.selectedOptions[0].textContent : '',
      city: read('city'), uf: read('uf'), area: read('area'), phase: read('phase'), notes: read('notes'),
    };
  };

  // Enter in an earlier step advances instead of sending. The document
  // listener runs before the shared submit handler bound to the form.
  doc.addEventListener('submit', event => {
    if (event.target !== form) return;
    if (current < 3) {
      event.preventDefault();
      event.stopPropagation();
      move(current + 1);
      return;
    }
    form.querySelector('[data-brief-output]').value = composeBrief(values(), search);
    const topic = topics.find(item => item.subject === topicSelect.value);
    const days = doc.getElementById('calc-days');
    const fields = structuralQuoteFields({ need: needSelect.value, topicId: topic?.id || '',
      other: !topic && topicSelect.selectedIndex > 0, area: values().area,
      days: days && !days.selectedOptions[0].defaultSelected ? days.value : '' });
    for (const [name, value] of Object.entries(fields)) {
      let input = form.querySelector(`[name="${name}"]`);
      if (!input) {
        input = Object.assign(doc.createElement('input'), { type: 'hidden', name });
        form.append(input);
      }
      input.value = value;
    }
  }, true);

  // Later steps hold required fields that are hidden here; native validation
  // would block Enter in silence. The shared runtime validates on submit.
  form.noValidate = true;
  form.dataset.briefReady = 'true';
  show(1, false);
}

if (typeof document !== 'undefined' && document.querySelector('[data-brief-step]')) {
  initCalculator(document);
  initStructuralResidential(document, window);
}
