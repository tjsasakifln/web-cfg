// CONFENGE hosts its compiled OpenCAD Studio edition in this frame.
// Drawing bytes stay local. All user exports await the parent wallet.
if (window.parent === window) {
  location.replace('/cad/');
} else {
  const origin = location.origin;
  const pending = new Map();
  const send = data => window.parent.postMessage(data, origin);
  const fail = error => {
    // A dropped connection surfaces as a TypeError with an English message.
    const message = (error?.name !== 'TypeError' && error?.message) || 'O editor não terminou de carregar. Confira a internet e tente novamente; se continuar, atualize o navegador.';
    const loading = document.getElementById('loading');
    if (loading) { loading.hidden = false; loading.querySelector('[role=status]').textContent = message; }
    send({ type: 'confenge-cad:failed', error: message });
  };

  // Rust awaits this Promise before cleaning or closing a drawing.
  window.openCadStudioSaveFile = (name, bytes) => new Promise((resolve, reject) => {
    const id = crypto.randomUUID();
    const timer = setTimeout(() => {
      pending.delete(id);
      reject(new Error('A exportação não foi concluída. Seu desenho continua aberto.'));
    }, 10 * 60 * 1000);
    pending.set(id, { resolve, reject, timer });
    try {
      const copy = new Uint8Array(bytes);
      window.parent.postMessage({ type: 'confenge-cad:export', id, name, bytes: copy }, origin, [copy.buffer]);
    } catch (error) {
      clearTimeout(timer); pending.delete(id); reject(error);
    }
  });
  window.addEventListener('message', event => {
    if (event.source !== window.parent || event.origin !== origin) return;
    const data = event.data;
    if (data?.type !== 'confenge-cad:export-result' || typeof data.ok !== 'boolean') return;
    const request = pending.get(data.id);
    if (!request) return;
    pending.delete(data.id); clearTimeout(request.timer);
    if (data.ok) request.resolve(true);
    else if (data.error) request.reject(new Error(String(data.error)));
    else request.resolve(false);
  });

  function bindCanvas(canvas) {
    canvas.id = 'confenge-cad-canvas';
    canvas.setAttribute('aria-label', 'Área de desenho CAD da CONFENGE');
    for (const type of ['pointerdown', 'mousedown', 'auxclick']) {
      canvas.addEventListener(type, event => {
        if (event.button !== 1) return;
        if (type === 'pointerdown' && event.isTrusted) canvas.setPointerCapture(event.pointerId);
        if (type !== 'pointerdown') event.preventDefault();
      }, true);
    }
    canvas.addEventListener('contextmenu', event => event.preventDefault());
    document.getElementById('loading')?.remove();
  }

  // Browsers suspend drawing in a hidden tab, so the engine may not answer there.
  async function firstState() {
    for (;;) {
      while (document.hidden) {
        await new Promise(resolve => document.addEventListener('visibilitychange', resolve, { once: true }));
      }
      let left = false;
      const note = () => { if (document.hidden) left = true; };
      document.addEventListener('visibilitychange', note);
      try { return await window.ocsControl.request({ op: 'state' }, { timeoutMs: 120000 }); }
      catch (error) { if (!left) throw error; }
      finally { document.removeEventListener('visibilitychange', note); }
    }
  }

  // Reports how much of the engine has arrived. The size is that of the
  // uncompressed module, checked against the package in tests/cad/package.mjs.
  const ENGINE_BYTES = 131860714;
  async function engineModule() {
    const url = './confenge-cad_bg.wasm';
    try {
      const response = await fetch(url);
      if (!response.ok || !response.body) return url;
      let received = 0, reported = -1;
      const counted = response.body.pipeThrough(new TransformStream({ transform(chunk, controller) {
        received += chunk.byteLength;
        const ratio = Math.min(1, received / ENGINE_BYTES), percent = Math.floor(ratio * 100);
        if (percent !== reported) { reported = percent; send({ type: 'confenge-cad:progress', ratio }); }
        controller.enqueue(chunk);
      } }));
      return new Response(counted, { headers: { 'Content-Type': 'application/wasm' } });
    } catch { return url; }
  }

  try {
    const [bindings, module] = await Promise.all([import('./confenge-cad.js'), engineModule()]);
    await bindings.default({ module_or_path: module });
    window.wasmBindings = bindings;
    await import('./ocs-control.js');
    await window.ocsControl.ready;
    const state = await firstState();
    if (!state.ok) throw new Error('O editor não conseguiu iniciar o documento.');
    let canvas = document.querySelector('canvas');
    if (!canvas) {
      canvas = await new Promise((resolve, reject) => {
        const observer = new MutationObserver(() => {
          const element = document.querySelector('canvas');
          if (element) { observer.disconnect(); clearTimeout(timer); resolve(element); }
        });
        const timer = setTimeout(() => { observer.disconnect(); reject(new Error('A área gráfica não ficou disponível.')); }, 30000);
        observer.observe(document.body, { childList: true, subtree: true });
      });
    }
    bindCanvas(canvas);
    send({ type: 'confenge-cad:ready' });
  } catch (error) { fail(error); }
}
