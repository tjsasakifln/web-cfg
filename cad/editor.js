import { currentDocument, documentName, drawingWarnings, exportRequest } from './host-protocol.mjs';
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
  const stage = find('.cad-stage');
  const loadingScreen = find('.cad-loading');
  const status = find('.cad-status');
  const issue = find('.cad-issue');
  const resultActions = document.querySelector('[data-cad-result-actions]');
  const metrics = createToolMetrics('cad-editor');
  let openedDrawing;
  let frame, ready, readyResolve, readyReject, pollTimer;
  let loading = false, saving = false, saveCommand = false, statePending = false;
  let state, destroyed = false, booted = false;
  const seenExports = new Set();
  const inertSiblings = new Set();
  const compactViewport = window.matchMedia('(max-width: 660px)');
  let compactEntry = 0, compactHandled = -1, compactApplying = false;

  const DWG_VERSIONS = Object.freeze({ AC1012: 'DWG R13', AC1014: 'DWG R14', AC1015: 'DWG 2000', AC1018: 'DWG 2004',
    AC1021: 'DWG 2007', AC1024: 'DWG 2010', AC1027: 'DWG 2013', AC1032: 'DWG 2018' });
  function say(message, error = false) {
    status.textContent = message;
    status.dataset.error = String(error);
  }
  // After a failed opening, a direct route to someone who can open the file.
  function offerHelp() {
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
  async function refreshState() {
    if (statePending || !frame?.contentWindow?.ocsControl || destroyed) return;
    statePending = true;
    try { reflectState(await control({ op: 'state' }, 15000)); }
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
      if (current.properties_visible === true) {
        await control({ op: 'action', name: 'toggle_properties' });
      }
      // Consume this entry even when the panel was already closed. Native menu
      // choices made afterwards remain in the user's control until the next entry.
      compactHandled = entry;
      reflectState(await control({ op: 'state' }, 15000));
    } catch { /* Retry this entry after a temporary busy state, without hiding an error. */ }
    finally { compactApplying = false; }
  }
  compactViewport.addEventListener('change', () => {
    compactEntry += 1;
    void applyCompactWorkspace();
  });

  function startFrame() {
    if (ready) return ready;
    frame = document.createElement('iframe');
    frame.title = 'Área de edição CAD da CONFENGE';
    frame.allow = "fullscreen 'none'";
    frame.src = '/cad/editor/frame.htm';
    ready = new Promise((resolve, reject) => {
      let timer;
      // A hidden tab may suspend the engine: stop waiting, and restart on return.
      const arm = () => {
        clearTimeout(timer);
        if (document.hidden) return;
        timer = setTimeout(() => readyReject(new Error('O editor demorou a responder. Confira a conexão e tente novamente.')), 180000);
      };
      const settle = () => { clearTimeout(timer); document.removeEventListener('visibilitychange', arm); };
      document.addEventListener('visibilitychange', arm);
      readyResolve = () => { settle(); resolve(); };
      readyReject = error => { settle(); reject(error); };
      arm();
    });
    find('.cad-welcome').hidden = true;
    loadingScreen.hidden = false;
    stage.append(frame);
    find('.cad-help').hidden = false;
    // The workspace aligns here once ready; do it now so the whole screen is seen.
    alignInline();
    loadingScreen.scrollIntoView({ block: 'nearest', behavior: 'instant' });
    return ready;
  }
  function hideLoadingScreen() {
    const focused = loadingScreen.contains(document.activeElement);
    loadingScreen.hidden = true;
    return focused;
  }
  function removeFailedFrame() {
    if (hideLoadingScreen()) openButton.focus({ preventScroll: true });
    clearInterval(pollTimer);
    frame?.remove(); frame = ready = state = undefined; booted = false;
    compactEntry += 1;
    find('.cad-welcome').hidden = false;
    find('.cad-help').hidden = true;
    saveButton.hidden = fitButton.hidden = expandButton.hidden = pageButton.hidden = true;
    setWorkspace('page');
  }
  function leaveGuard(event) {
    if (!saving && !state?.documents?.some(document => edited(document))) return;
    event.preventDefault(); event.returnValue = '';
  }
  window.addEventListener('beforeunload', leaveGuard);
  window.addEventListener('pagehide', () => { destroyed = true; clearInterval(pollTimer); });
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
        deliver: () => downloadLocal(request.name, request.bytes),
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
      if (hideLoadingScreen()) frame.focus({ preventScroll: true });
      bindCanvasResume(); readyResolve();
      clearInterval(pollTimer); pollTimer = setInterval(refreshState, 700);
      void refreshState();
    } else if (data?.type === 'confenge-cad:failed') {
      readyReject(new Error(data.error || 'O editor não conseguiu iniciar.'));
      say(data.error || 'O editor não conseguiu iniciar.', true);
    } else if (data?.type === 'confenge-cad:export') {
      void deliverExport(data, event.source);
    }
  });

  async function openFile(file, example = false) {
    if (loading || saving) return;
    setBusy(true);
    const format = example || /\.dwg$/i.test(file?.name) ? 'dwg' : /\.dxf$/i.test(file?.name) ? 'dxf' : 'unknown';
    const attempt = metrics.start(format, example ? 'example' : 'file', file?.size);
    let nativeOpenFailed = false, version;
    try {
      if (example) {
        say('Abrindo o desenho de exemplo…');
        const response = await fetch('/cad/exemplo.dwg');
        if (!response.ok) throw new Error('O exemplo está indisponível. Abra um arquivo do seu dispositivo.');
        file = new File([await response.blob()], 'exemplo.dwg');
      }
      if (!file || !/\.(dwg|dxf)$/i.test(file.name)) throw new Error('Escolha um arquivo DWG ou DXF.');
      if (!file.size || file.size > 64 * 1024 * 1024) throw new Error('Escolha um desenho com dados e até 64 MiB.');
      if (/\.dwg$/i.test(file.name)) {
        const signature = new TextDecoder().decode(await file.slice(0, 6).arrayBuffer());
        if (!/^AC\d{4}$/.test(signature)) throw new Error('Este arquivo não parece ser um DWG. Confira a extensão ou abra uma cópia salva pelo seu programa de CAD.');
        version = DWG_VERSIONS[signature];
        if (signature < 'AC1012') throw new Error(`Este DWG foi salvo em uma versão anterior ao AutoCAD R13 (${signature}). No seu programa de CAD, salve uma cópia como DWG 2000 a 2018 ou como DXF e abra de novo.`);
        if (signature > 'AC1032') throw new Error(`Este DWG usa uma versão mais nova que a 2018 (${signature}). No seu programa de CAD, salve uma cópia como DWG 2018 ou anterior, ou como DXF, e abra de novo.`);
      }
      const reading = new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(String(reader.result).split(',', 2)[1]);
        reader.onerror = () => reject(new Error('Não foi possível ler o arquivo escolhido.'));
        reader.readAsDataURL(file);
      });
      say('Carregando o editor. Na primeira visita são cerca de 36 MB; depois ele fica guardado no navegador.');
      const [encoded] = await Promise.all([reading, startFrame()]);
      say('Abrindo ' + file.name + '…');
      try { await control({ op: 'open', name: file.name, data_base64: encoded }); }
      catch (error) { nativeOpenFailed = true; throw error; }
      await control({ op: 'action', name: 'zoom_extents' });
      await confirmOpenedDrawing(attempt);
      say('Desenho aberto. Selecione um objeto ou escolha uma ferramenta.');
      setWorkspace(editor.classList.contains('cad-expanded') ? 'expanded' : 'inline');
    } catch (error) {
      attempt.finish('failed');
      // An invalid second file never destroys a drawing already being edited.
      if (!booted) removeFailedFrame();
      say(nativeOpenFailed
        ? `Não foi possível abrir este desenho${version ? ` (${version})` : ''}. No seu programa de CAD, salve uma cópia como DWG 2000 a 2018 ou DXF e tente de novo. Se o arquivo continuar sem abrir, envie-o pelo WhatsApp da CONFENGE.`
        : error.message || 'Não foi possível abrir o arquivo.', true);
      if (!example) offerHelp();
    } finally { setBusy(false); }
  }
  openButton.addEventListener('click', () => fileInput.click());
  fileInput.addEventListener('change', () => {
    const file = fileInput.files[0]; fileInput.value = '';
    if (file) void openFile(file);
  });
  exampleButton.addEventListener('click', () => { void openFile(null, true); });
  newButton.addEventListener('click', async () => {
    if (loading || saving) return;
    setBusy(true); say('Carregando um novo desenho…');
    const attempt = metrics.start('unknown', 'new');
    try {
      await startFrame(); await control({ op: 'new' }); await confirmOpenedDrawing(attempt);
      setWorkspace('inline'); say('Novo desenho aberto. Escolha uma ferramenta para começar.');
    } catch (error) { attempt.finish('failed'); if (!booted) removeFailedFrame(); say(error.message, true); }
    finally { setBusy(false); }
  });
  fitButton.addEventListener('click', async () => {
    try { await control({ op: 'action', name: 'zoom_extents' }); focusDrawing(); }
    catch (error) { say(error.message, true); }
  });
  saveButton.addEventListener('click', async () => {
    if (loading || saving || saveCommand) return;
    saveCommand = true; setBusy();
    say('Escolha o nome, o formato e a versão em Salvar como. Para baixar, entre com uma conta grátis: 2 arquivos por mês sem custo, depois 1 crédito por arquivo.');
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
    if (!saving && editor.classList.contains('cad-working') && !editor.classList.contains('cad-expanded') && !editor.contains(event.target)) setWorkspace('page');
  });
  window.addEventListener('resize', () => {
    if (editor.classList.contains('cad-working') && !editor.classList.contains('cad-expanded')) alignInline();
  });
  const hasFiles = event => Array.from(event.dataTransfer?.types || []).includes('Files');
  for (const name of ['dragenter', 'dragover']) editor.addEventListener(name, event => {
    if (!hasFiles(event)) return;
    event.preventDefault(); stage.dataset.over = 'true';
  });
  editor.addEventListener('dragleave', event => { if (!editor.contains(event.relatedTarget)) delete stage.dataset.over; });
  editor.addEventListener('drop', event => {
    if (!hasFiles(event)) return;
    event.preventDefault(); delete stage.dataset.over;
    const file = event.dataTransfer.files[0]; if (file) void openFile(file);
  });
}
