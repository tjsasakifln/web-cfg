/* Palco das áreas de atuação da home.
   A régua de links é a fonte: cada <a data-area> traz destino, texto e imagem.
   Sem JavaScript, a régua e a primeira imagem continuam úteis. */
(() => {
  const root = document.querySelector('[data-areas]');
  const stage = root?.querySelector('[data-areas-stage]');
  const links = [...(root?.querySelectorAll('a[data-area]') || [])];
  if (!stage || links.length < 2) return;

  const PASSO = 7; // primo com 18: a sequência automática alterna campos distantes
  const INTERVALO_MS = 5000;
  const legenda = stage.querySelector('[data-areas-legenda]');
  const [titulo, texto] = legenda.children;
  const alternar = stage.querySelector('[data-areas-alternar]');
  const celular = matchMedia('(max-width:640px)');
  const semMovimento = matchMedia('(prefers-reduced-motion:reduce)');
  const poucosDados = matchMedia('(prefers-reduced-data:reduce)').matches || navigator.connection?.saveData;

  // A primeira foto vive em <picture>; as demais entram fora dele, senão herdariam o seu <source>.
  let quadro = stage.querySelector('picture');
  const primeira = quadro.querySelector('img');
  let atual = 0;
  let destino = 0;
  let pedido = 0;
  let relogio = 0;
  let tocando = !semMovimento.matches && !poucosDados;
  let retido = false;
  let visivel = false;

  // O navegador já escolheu o formato da primeira foto: as demais seguem a mesma escolha.
  let formato = '';
  const endereco = (i) => {
    formato ||= /\.avif$/.test(primeira.currentSrc) ? 'avif' : 'webp';
    return `/assets/areas/${links[i].dataset.area}-${celular.matches ? 720 : 1120}.${formato}`;
  };

  function carregar(i) {
    const nova = new Image();
    nova.decoding = 'async';
    nova.alt = links[i].dataset.alt;
    nova.width = 1120;
    nova.height = 840;
    nova.src = endereco(i);
    return nova.decode().then(() => nova);
  }

  function mostrar(i, anunciar) {
    const alvo = (i + links.length) % links.length;
    destino = alvo;
    const meu = ++pedido;
    clearTimeout(relogio);
    legenda.setAttribute('aria-live', anunciar ? 'polite' : 'off');
    return carregar(alvo).then((nova) => {
      if (meu !== pedido) return;
      links[atual].removeAttribute('data-atual');
      atual = alvo;
      const link = links[atual];
      link.dataset.atual = '';
      titulo.textContent = link.textContent;
      texto.textContent = link.dataset.texto;
      legenda.href = link.href;
      nova.className = 'areas__entra';
      const anterior = quadro;
      quadro = nova;
      anterior.after(nova);
      if (semMovimento.matches) anterior.remove();
      else nova.addEventListener('animationend', () => anterior.remove(), { once: true });
    }).catch(() => {}).finally(() => { if (meu === pedido) agendar(); });
  }

  function agendar() {
    clearTimeout(relogio);
    if (tocando && visivel && !retido && !document.hidden) {
      relogio = setTimeout(() => mostrar(destino + PASSO, false), INTERVALO_MS);
    }
  }

  function tocar(valor) {
    tocando = valor;
    alternar.dataset.tocando = String(valor);
    alternar.setAttribute('aria-label', valor ? 'Pausar a troca de imagens' : 'Retomar a troca de imagens');
    agendar();
  }

  function escolher(i) {
    tocar(false);
    mostrar(i, true);
  }

  stage.querySelector('[data-areas-anterior]').addEventListener('click', () => escolher(destino - 1));
  stage.querySelector('[data-areas-proxima]').addEventListener('click', () => escolher(destino + 1));
  alternar.addEventListener('click', () => tocar(!tocando));

  // Ponteiro ou foco na régua mostra a área antes do clique e segura a troca.
  let espera = 0;
  links.forEach((link, i) => {
    const previa = () => {
      clearTimeout(espera);
      if (i !== destino) espera = setTimeout(() => mostrar(i, false), 90);
    };
    link.addEventListener('pointerenter', (evento) => { if (evento.pointerType === 'mouse') previa(); });
    link.addEventListener('focus', previa);
  });
  const reter = (valor) => () => { retido = valor; if (!valor) clearTimeout(espera); agendar(); };
  root.addEventListener('pointerenter', (evento) => { if (evento.pointerType === 'mouse') reter(true)(); });
  root.addEventListener('pointerleave', reter(false));
  root.addEventListener('focusin', reter(true));
  root.addEventListener('focusout', (evento) => { if (!root.contains(evento.relatedTarget)) reter(false)(); });
  document.addEventListener('visibilitychange', agendar);

  // Gesto horizontal no celular, sem capturar a rolagem vertical.
  let inicio = null;
  stage.addEventListener('touchstart', (e) => { inicio = e.touches[0]; }, { passive: true });
  stage.addEventListener('touchend', (e) => {
    const fim = e.changedTouches[0];
    const dx = inicio ? fim.clientX - inicio.clientX : 0;
    if (Math.abs(dx) > 48 && Math.abs(dx) > 1.5 * Math.abs(fim.clientY - inicio.clientY)) escolher(destino + (dx < 0 ? 1 : -1));
    inicio = null;
  }, { passive: true });

  // No celular o palco fica no fim da primeira dobra: a foto grande e as
  // miniaturas só descem quando o visitante chega perto delas.
  const pronto = () => { root.dataset.pronto = ''; };
  if (celular.matches) {
    const liberar = () => { pronto(); mostrar(0, false); };
    if (scrollY > 0) liberar();
    else addEventListener('scroll', liberar, { once: true, passive: true });
  } else {
    pronto();
  }

  new IntersectionObserver(([entrada]) => {
    visivel = entrada.isIntersecting;
    agendar();
  }, { threshold: 0.4 }).observe(stage);

  stage.querySelector('[data-areas-controles]').hidden = false;
  tocar(tocando);
})();
