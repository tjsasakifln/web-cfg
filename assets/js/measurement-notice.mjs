/**
 * Aviso de medição opcional. Só o desenho: quem decide se ele aparece, guarda a
 * escolha e carrega a medição é js/modules/analytics.js. Baixado sob demanda.
 */
const TEXT = {
  pt: ['Medição opcional', 'Podemos medir sua visita para melhorar o site? O Microsoft Clarity grava cliques e rolagem, com os textos ocultos, e o Google Analytics conta os acessos. ', 'Privacidade', 'Permitir', 'Não permitir'],
  en: ['Optional measurement', 'May we measure your visit to improve the site? Microsoft Clarity records clicks and scrolling, with text hidden, and Google Analytics counts visits. ', 'Privacy (in Portuguese)', 'Allow', 'Do not allow'],
  es: ['Medición opcional', '¿Podemos medir su visita para mejorar el sitio? Microsoft Clarity registra clics y desplazamiento, con los textos ocultos, y Google Analytics cuenta las visitas. ', 'Privacidad (en portugués)', 'Permitir', 'No permitir'],
};

export function showMeasurementNotice(choose) {
  const words = TEXT[document.documentElement.lang.slice(0, 2)] || TEXT.pt;
  // CSSOM only: the site CSP forbids style attributes.
  const element = (tag, css, text) => {
    const node = document.createElement(tag);
    node.style.cssText = css;
    if (text) node.textContent = text;
    return node;
  };
  const notice = element('section', 'position:fixed;z-index:80;left:12px;bottom:12px;box-sizing:border-box;width:min(380px,100vw - 100px);padding:14px;border:1px solid #c4d0d9;border-radius:10px;background:#fff;color:#061a33;font-size:14px;line-height:1.4;box-shadow:0 8px 28px rgba(6,26,51,.22)');
  notice.id = 'confenge-measurement-notice';
  notice.setAttribute('aria-label', words[0]);
  const text = element('p', 'margin:0 0 10px', words[1]);
  const more = element('a', 'color:#061a33;text-decoration:underline', words[2]);
  more.href = '/privacidade/';
  text.append(more);
  const actions = element('div', 'display:flex;flex-wrap:wrap;gap:8px');
  for (const [label, choice] of [[words[3], 'granted'], [words[4], 'denied']]) {
    const button = element('button', 'flex:1 1 112px;min-height:44px;padding:8px 10px;border:1px solid #061a33;border-radius:8px;background:#fff;color:#061a33;font:inherit;font-weight:700;cursor:pointer', label);
    button.type = 'button';
    button.addEventListener('click', () => choose(choice));
    actions.append(button);
  }
  notice.append(text, actions);
  document.body.append(notice);
  window.addEventListener('beforeprint', () => { notice.hidden = true; });
  window.addEventListener('afterprint', () => { notice.hidden = false; });
  return notice;
}
