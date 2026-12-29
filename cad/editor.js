import { currentDocument, describeDrawing, documentName, drawingError, NEXT_TOOLS, drawingWarnings, exportRequest } from './host-protocol.mjs';
import { createToolMetrics } from '/assets/js/aec-tool-metrics.mjs';

const editor = document.getElementById('cad-editor');

if (editor) {
  const find = selector => editor.querySelector(selector);
  const brand = document.querySelector('.site-header .brand img').cloneNode();
  brand.className = 'cad-brand';
  find('.cad-doc').prepend(brand);
  const fileInput = find('[data-file]');
  const openButton = find('[data-open]');
  const newButton = find('[data-new]');
  const exampleButton = find('[data-example]');
  const saveButton = find('[data-save]');
  const fitButton = find('[data-fit]');
  const expandButton = find('[data-expand]');
  const pageButton = find('[data-page]');
  const menusButton = find('[data-menus]');
  const stage = find('.cad-stage');
  const loadingScreen = find('.cad-loading');
  const loadingText = find('[data-loading-text]');
  const loadingBar = find('[data-loading-bar]');
  const status = find('.cad-status');
  const issue = find('.cad-issue');
  const resultActions = document.querySelector('[data-cad-result-actions]');
  const metrics = createToolMetrics('cad-editor');
  let openedDrawing;
  let frame, ready, readyResolve, readyReject, cancelWait, pollTimer, blankSheet = false;
  let loading = false, saving = false, saveCommand = false, statePending = false;
  let state, destroyed = false, booted = false, shown = false, graphicsNoted = false, extendWait, pendingAttempt;
  const seenExports = new Set();
  const inertSiblings = new Set();
  const compactViewport = window.matchMedia('(max-width: 660px), (max-height: 500px)');
  let compactEntry = 0, compactHandled = -1, compactApplying = false, menusHidden = false;
  // Below this width the engine wraps its own toolbars over the whole drawing.
  const ENGINE_MIN_WIDTH = 760;
  // Phones grey out files whose type they do not know; the content decides instead.
  if (window.matchMedia('(pointer: coarse)').matches) fileInput.removeAttribute('accept');

  function say(message, error = false) {
    status.textContent = message;
    status.dataset.error = String(error);
  }
  function progress(message, ratio) {
    loadingText.textContent = message;
    loadingBar.hidden = !Number.isFinite(ratio);
    if (Number.isFinite(ratio)) loadingBar.value = ratio;
  }
  // After a failed opening, a direct route to someone who can open the file.
  function offerHelp(key) {
    const next = Object.hasOwn(NEXT_TOOLS, key || '') ? NEXT_TOOLS[key] : undefined;
    if (next) {
      const tool = document.createElement('a');
      tool.href = next.href; tool.textContent = next.text;
      tool.dataset.eventName = 'cta_click'; tool.dataset.ctaId = 'cad-open-failed-tool'; tool.dataset.ctaPosition = 'tool_error';
      status.append(' ', tool, ' ·');
    }
    const link = document.createElement('a');
    link.href = 'https://wa.me/5548988344559?text=' + encodeURIComponent('Olá! Não consegui abrir meu desenho no editor DWG do site da CONFENGE. Podem me ajudar?');
    link.target = '_blank'; link.rel = 'noopener';
    link.dataset.eventName = 'cta_click'; link.dataset.ctaId = 'cad-open-failed-help'; link.dataset.ctaPosition = 'tool_error';
    link.textContent = 'Pedir ajuda pelo WhatsApp';
    status.append(' ', link);
  }
  function setBusy(value = loading) {
    loading = value;
    openButton.disabled = newButton.disabled = exampleButton.disabled = loading || saving;
    saveButton.disabled = loading || saving || saveCommand;
    fitButton.disabled = loading;
    editor.setAttribute('aria-busy', String(loading || saving));
    stage.dataset.busy = String(loading);
    if (!loading) void applyCompactWorkspace();
  }
  function canvas() { return frame?.contentDocument?.querySelector('canvas'); }
  function focusDrawing() { canvas()?.focus({ preventScroll: true }); }
  async function control(payload, timeoutMs = 120000) {
    const api = frame?.contentWindow?.ocsControl;
    if (!api) throw new Error('Aguarde o carregamento do editor.');
    if (['new', 'open', 'run', 'action'].includes(payload.op)) {
      const current = await api.request({ op: 'state' }, { timeoutMs: 15000 });
      if (!current.ok) throw new Error('Não foi possível consultar o desenho atual.');
      payload = { ...payload, request_id: crypto.randomUUID(), document_id: current.document_id, revision: current.revision };
    }
    const reply = await api.request(payload, { timeoutMs });
    if (!reply?.ok) {
      const detail = reply?.error;
      const error = new Error(reply?.message || detail?.message || (typeof detail === 'string' ? detail : 'O editor não concluiu o comando.'));
      error.code = typeof detail === 'object' ? detail?.code : detail;
      throw error;
    }
    return reply;
  }
  // The engine marks a drawing dirty while opening and fitting it. Only a
  // revision after the one confirmed at opening is a change by the visitor.
  function edited(document, snapshot = state) {
    if (!document?.dirty) return false;
    if (document.id !== openedDrawing?.id) return true;
    return Number.isFinite(snapshot?.revision) && snapshot.revision > openedDrawing.baseline;
  }
  function reflectState(next) {
    state = next;
    if (!shown) return;
    const document = currentDocument(next);
    const available = !!document;
    if (resultActions) resultActions.hidden = !available;
    if (edited(document, next) && document.id === openedDrawing?.id && !openedDrawing.editObserved) {
      openedDrawing.editObserved = true;
      openedDrawing.attempt.finish('edited');
    }
    find('.cad-name').textContent = documentName(document);
    find('.cad-caption').textContent = edited(document, next) ? 'Alterações em edição' : 'Edição local no navegador';
    saveButton.hidden = fitButton.hidden = !available;
    menusButton.hidden = !available || !compactViewport.matches;
    expandButton.hidden = pageButton.hidden = false;
    const warnings = drawingWarnings(next);
    const list = issue.querySelector('ul');
    list.replaceChildren(...warnings.map(text => {
      const item = window.document.createElement('li'); item.textContent = text; return item;
    }));
    issue.querySelector('p').textContent = 'Confira estes elementos do desenho.';
    issue.hidden = !warnings.length;
    void applyCompactWorkspace();
  }
  // The engine's own driver warning would cover the drawing the visitor just opened.
  async function settleGraphicsWarning(next) {
    if (graphicsNoted || !shown || !(next.modal === 'GpuWarning' || next.tool_windows?.includes('GpuWarning'))) return;
    graphicsNoted = true;
    await control({ op: 'action', name: 'close_modal' });
    if (!loading && !saving) say(status.textContent + ' Neste aparelho, desenhos grandes podem responder devagar.');
  }
  async function refreshState() {
    if (statePending || !frame?.contentWindow?.ocsControl || destroyed) return;
    statePending = true;
    try {
      const next = await control({ op: 'state' }, 15000);
      reflectState(next);
      if (!loading) await settleGraphicsWarning(next);
    }
    catch { /* Opening a large drawing can temporarily occupy the engine. */ }
    finally { statePending = false; }
  }
  async function confirmOpenedDrawing(attempt) {
    const next = await control({ op: 'state' }, 15000);
    const opened = currentDocument(next);
    if (!opened) throw new Error('O editor não confirmou a abertura do desenho.');
    openedDrawing = { id: opened.id, attempt, editObserved: false,
      baseline: Number.isFinite(next.revision) ? next.revision : Infinity };
    reflectState(next);
    attempt.finish('ready');
  }
  async function applyCompactWorkspace() {
    if (!compactViewport.matches || compactHandled === compactEntry || compactApplying ||
        loading || saving || saveCommand || !currentDocument(state)) return;
    const entry = compactEntry;
    compactApplying = true;
    try {
      const current = await control({ op: 'state' }, 15000);
      if (entry !== compactEntry || !compactViewport.matches || loading || saving || saveCommand ||
          !currentDocument(current) || current.operation || current.command || current.modal || current.tool_windows?.length) return;
      // On a small screen the drawing comes first; the menus wait behind a button.
      await showMenus(false);
      await hideProperties();
      await control({ op: 'action', name: 'zoom_extents' });
      // Consume this entry even when the panel was already closed. Native menu
      // choices made afterwards remain in the user's control until the next entry.
      compactHandled = entry;
      reflectState(await control({ op: 'state' }, 15000));
    } catch { /* Retry this entry after a temporary busy state, without hiding an error. */ }
    finally { compactApplying = false; }
  }
  async function hideProperties() {
    if ((await control({ op: 'state' }, 15000)).properties_visible === true) {
      await control({ op: 'action', name: 'toggle_properties' });
    }
  }
  async function showMenus(visible) {
    if (menusHidden === !visible) return;
    await control({ op: 'run', cmd: visible ? 'CLEANSCREENOFF' : 'CLEANSCREENON' });
    await control({ op: 'run', cmd: visible ? 'COMMANDLINE' : 'COMMANDLINEHIDE' });
    menusHidden = !visible;
    if (compactViewport.matches) await hideProperties();
    menusButton.setAttribute('aria-pressed', String(visible));
    menusButton.setAttribute('aria-label', visible ? 'Ocultar menus' : 'Mostrar menus');
  }
  menusButton.addEventListener('click', async () => {
    if (loading || saving || saveCommand) return;
    try { await showMenus(menusHidden); focusDrawing(); }
    catch (error) { say(error.message, true); }
  });
  compactViewport.addEventListener('change', () => {
    compactEntry += 1;
    menusButton.hidden = !compactViewport.matches || !currentDocument(state);
    if (compactViewport.matches) void applyCompactWorkspace();
    else if (menusHidden) showMenus(true).catch(() => {});
  });
  // The engine keeps a workable layout width and the browser scales it to fit.
  function fitFrame() {
    if (!frame) return;
    const width = stage.clientWidth, height = stage.clientHeight;
    const scale = width > 0 && width < ENGINE_MIN_WIDTH ? width / ENGINE_MIN_WIDTH : 1;
    stage.dataset.scaled = String(scale < 1);
    frame.style.width = scale < 1 ? ENGINE_MIN_WIDTH + 'px' : '';
    frame.style.height = scale < 1 ? height / scale + 'px' : '';
    frame.style.transform = scale < 1 ? `scale(${scale})` : '';
  }
  if (typeof ResizeObserver === 'function') new ResizeObserver(fitFrame).observe(stage);

  // The download starts when the visitor shows intent, not after the file is chosen.
  function bootFrame() {
    if (ready) return ready;
    const booting = {};
    frame = document.createElement('iframe');
    frame.title = 'Área de edição CAD da CONFENGE';
    frame.allow = "fullscreen 'none'";
    frame.className = 'cad-warming';
    frame.inert = true;
    frame.src = '/cad/editor/frame.htm';
    ready = new Promise((resolve, reject) => {
      let timer;
      // A hidden tab may suspend the engine: stop waiting, and restart on return.
      const arm = () => {
        clearTimeout(timer);
        if (document.hidden) return;
        timer = setTimeout(() => booting.reject(drawingError('engine_timeout', 'O editor demorou a responder. Confira a conexão e tente novamente.')), 180000);
      };
      const settle = () => { clearTimeout(timer); document.removeEventListener('visibilitychange', arm); };
      document.addEventListener('visibilitychange', arm);
      extendWait = arm;
      readyResolve = () => { settle(); resolve(); };
      readyReject = booting.reject = error => { settle(); reject(error); };
      cancelWait = settle;
      arm();
    });
    // A failure before anyone waits for the engine only means trying again later.
    const started = ready;
    started.catch(() => { if (!shown && ready === started) discardFrame(); });
    progress('Baixando o editor…');
    stage.append(frame);
    fitFrame();
    return ready;
  }
  function warmUp() {
    if (ready || navigator.connection?.saveData) return;
    bootFrame();
  }
  function startFrame() {
    const boot = bootFrame();
    if (shown) return boot;
    shown = true;
    frame.className = '';
    frame.inert = false;
    find('.cad-welcome').hidden = true;
    loadingScreen.hidden = false;
    find('.cad-help').hidden = false;
    // The workspace aligns here once ready; do it now so the whole screen is seen.
    alignInline();
    loadingScreen.scrollIntoView({ block: 'nearest', behavior: 'instant' });
    fitFrame();
    return boot;
  }
  function hideLoadingScreen() {
    const focused = loadingScreen.contains(document.activeElement);
    loadingScreen.hidden = true;
    return focused;
  }
  function discardFrame() {
    clearInterval(pollTimer); cancelWait?.(); cancelWait = undefined;
    frame?.remove(); frame = ready = state = undefined; booted = shown = blankSheet = menusHidden = graphicsNoted = false;
    compactEntry += 1;
  }
  function removeFailedFrame(error) {
    if (hideLoadingScreen()) openButton.focus({ preventScroll: true });
    // When only the file failed, the engine keeps loading for the next choice.
    if (!booted && ['read_error', 'example_unavailable'].includes(error?.reason)) {
      shown = false; frame.className = 'cad-warming'; frame.inert = true;
    } else discardFrame();
    find('.cad-welcome').hidden = false;
    find('.cad-help').hidden = true;
    saveButton.hidden = fitButton.hidden = expandButton.hidden = pageButton.hidden = menusButton.hidden = true;
    setWorkspace('page');
  }
  // Another tab may hold a drawing even while the engine shows its start page.
  async function holdsDrawings() {
    if (!booted) return false;
    const current = await control({ op: 'state' }, 15000).catch(() => state);
    return Boolean(current?.documents?.some(document => !document.start));
  }
  function leaveGuard(event) {
    if (!saving && !state?.documents?.some(document => edited(document))) return;
    event.preventDefault(); event.returnValue = '';
  }
  window.addEventListener('beforeunload', leaveGuard);
  // In the capture phase, so this step joins the delivery that closes the page.
  window.addEventListener('pagehide', () => {
    if (loading) pendingAttempt?.finish('left');
    destroyed = true; clearInterval(pollTimer);
  }, true);
  window.addEventListener('pageshow', () => {
    destroyed = false;
    if (frame?.contentWindow?.ocsControl) { clearInterval(pollTimer); pollTimer = setInterval(refreshState, 700); }
  });

  function downloadLocal(name, bytes) {
    const link = document.createElement('a');
    const url = URL.createObjectURL(new Blob([bytes], { type: 'application/octet-stream' }));
    link.href = url; link.download = name;
    document.body.append(link); link.click(); link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
  }
  async function deliverExport(data, source) {
    let request;
    const respond = result => source.postMessage({ type: 'confenge-cad:export-result', id: data.id, ...result }, location.origin);
    try { request = exportRequest(data); }
    catch (error) { respond({ ok: false, error: error.message }); return; }
    if (seenExports.has(request.id)) return;
    if (saving) { respond({ ok: false, error: 'Conclua a exportação em andamento antes de salvar outro arquivo.' }); return; }
    seenExports.add(request.id);
    if (seenExports.size > 256) seenExports.delete(seenExports.values().next().value);
    saving = true; setBusy();
    const opened = currentDocument(state)?.id === openedDrawing?.id ? openedDrawing : undefined;
    say('Preparando ' + request.name + ' para baixar…');
    // Keep the wallet and its recovery notice usable in the enlarged workspace.
    setBackgroundInert(false);
    try {
      const { exportToolResult } = await import('/assets/js/tool-credits.mjs');
      const delivered = await exportToolResult({
        toolId: 'cad-editor', format: request.format,
        content: new Blob([request.bytes], { type: 'application/octet-stream' }),
        deliver: () => {
          downloadLocal(request.name, request.bytes);
          // After sign-in or payment the visitor resumes outside this call.
          if (!saving) { opened?.attempt.finish('exported'); say('Download iniciado: ' + request.name); }
        },
      });
      respond({ ok: delivered === true });
      if (delivered) opened?.attempt.finish('exported');
      say(delivered ? 'Download iniciado: ' + request.name
        : 'Para baixar, conclua na janela da conta. O desenho continua aberto; se a janela fechar, use Salvar de novo.');
    } catch (error) {
      const message = error.message || 'Não foi possível concluir a exportação. Seu desenho continua aberto.';
      respond({ ok: false, error: message }); say(message, true);
    } finally {
      saving = false; setBusy();
      if (editor.classList.contains('cad-expanded')) setBackgroundInert(true);
      void refreshState();
    }
  }
  window.addEventListener('message', event => {
    if (!frame || event.source !== frame.contentWindow || event.origin !== location.origin) return;
    const data = event.data;
    if (data?.type === 'confenge-cad:ready') {
      booted = true;
      progress('Preparando a área de desenho…');
      bindCanvasResume(); readyResolve();
      clearInterval(pollTimer); pollTimer = setInterval(refreshState, 700);
      void refreshState();
    } else if (data?.type === 'confenge-cad:progress') {
      extendWait?.();
      const ratio = Math.min(1, Math.max(0, Number(data.ratio)));
      if (Number.isFinite(ratio)) progress(ratio < 1 ? `Baixando o editor: ${Math.round(ratio * 100)}%` : 'Preparando o editor…', ratio);
    } else if (data?.type === 'confenge-cad:failed') {
      if (shown) say(data.error || 'O editor não conseguiu iniciar.', true);
      readyReject(drawingError('engine_start', data.error || 'O editor não conseguiu iniciar.'));
    } else if (data?.type === 'confenge-cad:export') {
      void deliverExport(data, event.source);
    }
  });

  function openedMessage() {
    return compactViewport.matches
      ? 'Desenho aberto. Use dois dedos para aproximar e percorrer a planta. Toque em ☰ para ver as ferramentas.'
      : 'Desenho aberto. Gire a roda do mouse para aproximar. Para levar uma cópia em DWG ou DXF, use Salvar como.';
  }
  async function openFile(file, example = false) {
    if (loading || saving) return;
    setBusy(true);
    const declared = example || /\.dwg$/i.test(file?.name) ? 'dwg' : /\.dxf$/i.test(file?.name) ? 'dxf' : 'unknown';
    let drawing, failure;
    try {
      if (!example) {
        const head = new Uint8Array(await file.slice(0, 512).arrayBuffer()
          .catch(() => { throw drawingError('read_error', 'Não foi possível ler o arquivo. Se ele está na nuvem, baixe-o para o dispositivo e escolha de novo.'); }));
        drawing = describeDrawing(file.name, file.size, head);
      }
    } catch (error) { failure = error; }
    const attempt = pendingAttempt = metrics.start(drawing?.format || declared, example ? 'example' : 'file', file?.size);
    let step = 'read_error';
    try {
      if (failure) throw failure;
      const booting = startFrame();
      booting.catch(() => {});
      if (example) {
        say('Abrindo o desenho de exemplo…');
        const response = await fetch('/cad/exemplo.dwg').catch(() => null);
        if (!response?.ok) throw drawingError('example_unavailable', 'O exemplo está indisponível. Abra um arquivo do seu dispositivo.');
        file = new File([await response.blob()], 'exemplo.dwg');
        drawing = { name: 'exemplo.dwg', version: 'DWG 2000' };
      }
      const reading = new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(String(reader.result).split(',', 2)[1]);
        reader.onerror = () => reject(drawingError('read_error', 'Não foi possível ler o arquivo. Se ele está na nuvem, baixe-o para o dispositivo e escolha de novo.'));
        reader.readAsDataURL(file);
      });
      if (!booted) say('Carregando o editor para abrir ' + drawing.name + '. São cerca de 36 MB na primeira visita; nas próximas, abre mais rápido.');
      const [encoded] = await Promise.all([reading, booting.catch(error => { error.reason ||= 'engine_start'; throw error; })]);
      const opening = 'Abrindo ' + drawing.name + '…' + (file.size > 3 * 1024 * 1024 ? ' Um desenho deste tamanho pode levar até um minuto.' : '');
      say(opening); progress(opening);
      step = 'engine_open';
      await control({ op: 'open', name: drawing.name, data_base64: encoded });
      step = 'engine_state';
      await control({ op: 'action', name: 'zoom_extents' });
      await confirmOpenedDrawing(attempt);
      // A plan opened after an empty sheet gets the whole screen again.
      if (blankSheet) { blankSheet = false; compactEntry += 1; }
      if (hideLoadingScreen()) frame.focus({ preventScroll: true });
      say(openedMessage());
      setWorkspace(editor.classList.contains('cad-expanded') ? 'expanded' : 'inline');
    } catch (error) {
      attempt.finish('failed', error.reason || step);
      // An invalid second file never destroys a drawing already being edited.
      if (!failure && shown && !await holdsDrawings()) removeFailedFrame(error);
      say(step === 'engine_open' && !error.reason
        ? `Não foi possível abrir este desenho${drawing?.version ? ` (${drawing.version})` : ''}. No seu programa de CAD, salve uma cópia como DWG 2000 a 2018 ou DXF e tente de novo. Se o arquivo continuar sem abrir, envie-o pelo WhatsApp da CONFENGE.`
        : error.message || 'Não foi possível abrir o arquivo.', true);
      if (!example) offerHelp(error.link);
    } finally { pendingAttempt = undefined; setBusy(false); }
  }
  openButton.addEventListener('click', () => { fileInput.click(); warmUp(); });
  // A pointer that rests on the button means intent; one that crosses it does not.
  let hoverTimer;
  for (const button of [openButton, exampleButton]) {
    button.addEventListener('pointerenter', event => {
      if (event.pointerType === 'mouse') { clearTimeout(hoverTimer); hoverTimer = setTimeout(warmUp, 250); }
    });
    button.addEventListener('pointerleave', () => clearTimeout(hoverTimer));
  }
  fileInput.addEventListener('change', () => {
    const file = fileInput.files[0]; fileInput.value = '';
    if (file) void openFile(file);
  });
  exampleButton.addEventListener('click', () => { void openFile(null, true); });
  newButton.addEventListener('click', async () => {
    if (loading || saving) return;
    setBusy(true); say('Carregando um novo desenho…');
    const attempt = pendingAttempt = metrics.start('unknown', 'new');
    try {
      await startFrame(); await control({ op: 'new' }); await confirmOpenedDrawing(attempt);
      if (hideLoadingScreen()) frame.focus({ preventScroll: true });
      setWorkspace('inline');
      // An empty sheet is only useful with the tools in view.
      blankSheet = true;
      if (compactViewport.matches) {
        compactHandled = compactEntry; await showMenus(true); await hideProperties();
      }
      say('Novo desenho aberto. Escolha uma ferramenta para começar.');
    } catch (error) {
      attempt.finish('failed', error.reason || 'engine_state');
      if (!await holdsDrawings()) removeFailedFrame(error);
      say(error.message, true);
    } finally { pendingAttempt = undefined; setBusy(false); }
  });
  fitButton.addEventListener('click', async () => {
    try { await control({ op: 'action', name: 'zoom_extents' }); focusDrawing(); }
    catch (error) { say(error.message, true); }
  });
  saveButton.addEventListener('click', async () => {
    if (loading || saving || saveCommand) return;
    saveCommand = true; setBusy();
    const price = document.documentElement.dataset.toolCreditPrice;
    say('Confira o nome e o formato e escolha Salvar como. Sua conta grátis baixa 2 arquivos por mês sem custo' + (price ? `; depois, ${price} por arquivo ou menos em pacotes.` : ', depois 1 crédito por arquivo.'));
    focusDrawing();
    try { await control({ op: 'run', cmd: 'SAVEAS' }, 10 * 60 * 1000); }
    catch (error) { if (!/cancel/i.test(error.code || error.message)) say(error.message, true); }
    finally { saveCommand = false; setBusy(); void refreshState(); }
  });

  function setBackgroundInert(inert) {
    if (!inert) {
      for (const node of inertSiblings) node.inert = false;
      inertSiblings.clear(); return;
    }
    for (let node = editor; node !== document.body; node = node.parentElement) {
      for (const sibling of node.parentElement.children) {
        if (sibling === node || sibling.inert || !(sibling instanceof HTMLElement) ||
            sibling.matches('.tool-credits__export-notice, .tool-credits')) continue;
        sibling.inert = true; inertSiblings.add(sibling);
      }
    }
  }
  function alignInline() {
    const header = document.querySelector('.site-header').getBoundingClientRect().height;
    editor.style.setProperty('--cad-header-height', header + 'px');
    window.scrollBy({ top: editor.getBoundingClientRect().top - header, behavior: 'instant' });
  }
  function setWorkspace(mode) {
    const working = mode !== 'page', expanded = mode === 'expanded';
    editor.classList.toggle('cad-working', working);
    editor.classList.toggle('cad-expanded', expanded);
    document.documentElement.classList.toggle('cad-page-locked', working);
    setBackgroundInert(expanded && !saving);
    editor.setAttribute('role', expanded ? 'dialog' : 'region');
    if (expanded) editor.setAttribute('aria-modal', 'true');
    else editor.removeAttribute('aria-modal');
    expandButton.setAttribute('aria-pressed', String(expanded));
    expandButton.querySelector('span').textContent = expanded ? 'Reduzir editor' : 'Ampliar editor';
    pageButton.textContent = working ? 'Voltar à página' : 'Retomar edição';
    if (mode === 'inline') alignInline();
    if (working) {
      focusDrawing();
      if (!loading && !saving && !saveCommand && currentDocument(state)) {
        say('Continue a edição do desenho.');
      }
    }
  }
  function bindCanvasResume() {
    const drawing = canvas();
    if (!drawing) return;
    const reading = () => !pageButton.hidden && !editor.classList.contains('cad-working');
    drawing.addEventListener('pointerdown', event => {
      if (!event.isTrusted || !reading()) return;
      document.documentElement.classList.add('cad-page-locked');
      drawing.setPointerCapture(event.pointerId);
    }, true);
    drawing.addEventListener('lostpointercapture', () => {
      requestAnimationFrame(() => {
        if (frame?.contentDocument === drawing.ownerDocument && reading() &&
            document.documentElement.classList.contains('cad-page-locked')) setWorkspace('inline');
      });
    });
    drawing.addEventListener('keydown', event => {
      if (event.isTrusted && reading() && !['Tab', 'Shift', 'Control', 'Alt', 'Meta'].includes(event.key)) setWorkspace('inline');
    }, true);
  }
  // Escape belongs to the CAD command, including in the enlarged workspace.
  expandButton.addEventListener('click', () => setWorkspace(editor.classList.contains('cad-expanded') ? 'inline' : 'expanded'));
  pageButton.addEventListener('click', () => {
    const leaving = editor.classList.contains('cad-working');
    setWorkspace(leaving ? 'page' : 'inline');
    if (leaving) pageButton.focus();
  });
  document.addEventListener('focusin', event => {
    if (!saving && editor.classList.contains('cad-working') && !editor.classList.contains('cad-expanded') && !editor.contains(event.target) && !event.target.closest?.('dialog, .tool-credits__export-notice')) setWorkspace('page');
  });
  window.addEventListener('resize', () => {
    if (editor.classList.contains('cad-working') && !editor.classList.contains('cad-expanded')) alignInline();
  });
  const hasFiles = event => Array.from(event.dataTransfer?.types || []).includes('Files');
  for (const name of ['dragenter', 'dragover']) editor.addEventListener(name, event => {
    if (!hasFiles(event)) return;
    event.preventDefault(); stage.dataset.over = 'true'; warmUp();
  });
  editor.addEventListener('dragleave', event => { if (!editor.contains(event.relatedTarget)) delete stage.dataset.over; });
  editor.addEventListener('drop', event => {
    if (!hasFiles(event)) return;
    event.preventDefault(); delete stage.dataset.over;
    const file = event.dataTransfer.files[0]; if (file) void openFile(file);
  });
}
