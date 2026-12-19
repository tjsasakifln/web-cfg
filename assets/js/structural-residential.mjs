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
    label: node.querySelector('h3')?.textContent || '',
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

export function whatsappMessage(topic, fromVideo) {
  const origin = fromVideo ? `Vi o vídeo de vocês sobre ${topic.subject}. ` : '';
  return `Olá, CONFENGE. ${origin}${topic.message}`;
}

export function composeBrief(values, search = '') {
  const content = plain(new URLSearchParams(search).get('utm_content')).slice(0, 80);
  const place = [values.city, values.uf].filter(Boolean).join('/');
  return [
    ['Necessidade', values.need],
    ['Tema', values.topic],
    ['Local da obra', place],
    ['Área', values.area ? `${values.area} m²` : ''],
    ['Fase', values.phase],
    ['Origem', cameFromVideo(search) ? `YouTube${content ? ` (${content})` : ''}` : ''],
    ['Detalhes', values.notes],
  ].filter(([, value]) => value).map(([label, value]) => `${label}: ${String(value).trim()}`).join('\n').slice(0, 2000);
}

export function initStructuralResidential(doc, win) {
  const { search, hash } = win.location;
  const topics = readTopics(doc);
  const form = doc.getElementById('formulario-contato');
  const track = (name, props) => {
    if (typeof win.confengeTrack === 'function') win.confengeTrack(name, { page_path: win.location.pathname, ...props });
  };

  const topicSelect = form.querySelector('[data-brief="topic"]');
  const setNeed = id => {
    const radio = form.querySelector(`[data-brief="need"][value="${id}"]`);
    if (radio) form.querySelectorAll('[data-brief="need"]').forEach(input => { input.checked = input === radio; });
  };

  // First fold and direct channel.
  const topic = matchTopic(topics, search, hash);
  if (topic) {
    const fromVideo = cameFromVideo(search);
    doc.querySelector('[data-topic-match-label]').textContent = fromVideo ? `Você veio do vídeo sobre ${topic.subject}.` : `Seu tema: ${topic.subject}.`;
    const matchLink = doc.querySelector('[data-topic-match-link]');
    matchLink.textContent = 'Veja o que o projeto define.';
    matchLink.href = `#${topic.id}`;
    doc.querySelector(`[data-topic-link="${topic.id}"]`)?.setAttribute('aria-current', 'true');
    for (const position of ['hero', 'form-alternative']) {
      const link = doc.querySelector(`a[data-event-name="whatsapp_click"][data-cta-position="${position}"]`);
      link.href = `${WHATSAPP}?text=${encodeURIComponent(whatsappMessage(topic, fromVideo))}`;
      link.dataset.tema = topic.subject;
    }
    if (fromVideo) {
      const own = doc.querySelector(`[data-topic="${topic.id}"] a[data-event-name="whatsapp_click"]`);
      own.href = `${WHATSAPP}?text=${encodeURIComponent(whatsappMessage(topic, true))}`;
    }
    topicSelect.value = topic.id;
    setNeed(topic.need);
  }

  doc.querySelectorAll('[data-brief-need]').forEach(link => link.addEventListener('click', () => {
    setNeed(link.dataset.briefNeed);
    if (link.dataset.briefTopic) topicSelect.value = link.dataset.briefTopic;
    show(1, false);
  }));

  // Three steps.
  const steps = [...form.querySelectorAll('[data-brief-step]')];
  let current = 1;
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
    track('lead_form_step', { form_step: number, destination_type: 'form' });
  };
  form.querySelectorAll('[data-brief-next]').forEach(button => button.addEventListener('click', () => move(Math.min(3, current + 1))));
  form.querySelectorAll('[data-brief-back]').forEach(button => button.addEventListener('click', () => move(Math.max(1, current - 1))));
  form.querySelectorAll('[data-brief="need"]').forEach(input => input.addEventListener('change', () => setNeed(input.value)));

  const values = () => {
    const read = key => (form.querySelector(`[data-brief="${key}"]`)?.value || '').trim();
    return {
      need: form.querySelector('[data-brief="need"]:checked')?.dataset.briefLabel || '',
      topic: topicSelect.value ? topicSelect.selectedOptions[0].textContent : '',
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
    const chosen = topics.find(item => item.id === topicSelect.value);
    if (chosen) form.querySelector('[name="tema"]').value = chosen.subject;
  }, true);

  form.dataset.briefReady = 'true';
  show(1, false);
}

if (typeof document !== 'undefined' && document.querySelector('[data-brief-step]')) {
  initStructuralResidential(document, window);
}
