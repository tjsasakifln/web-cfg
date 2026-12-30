const test = require('node:test');
const assert = require('node:assert/strict');
const { randomBytes, randomUUID } = require('node:crypto');
const { mkdirSync, mkdtempSync, rmSync, writeFileSync } = require('node:fs');
const { tmpdir } = require('node:os');
const path = require('node:path');
const { createCommerceHttp } = require('../../runtime/tools-commerce/http.cjs');
const { ETP_TOOL, ETP_FORMAT, ETP_STATES, etpSettings } = require('../../runtime/tools-commerce/etp-policy.cjs');
const { accountId, sha } = require('../../runtime/tools-commerce/policy.cjs');
const { SECTIONS, normalizeInput, gaps } = require('../../runtime/tools-commerce/etp-input.cjs');
const { agentRequest, callAgent, verifyInterview, verifyDocument } = require('../../runtime/tools-commerce/etp-agent.cjs');
const { localArtifact } = require('../../runtime/tools-commerce/exports.cjs');
const { operations, verifyEvidence, VERSION } = require('../../runtime/tools-commerce/economics.cjs');

// Reads must precede writes, as in the Firebase transaction implementation.
const memDb = () => {
  const rows = new Map();
  let tail = Promise.resolve();
  // Enough of a collection query for the retention purge: one range filter on a Date field and a limit.
  const collection = base => ({
    doc: id => ref(base + '/' + id),
    where: (field, op, value) => ({ limit: n => ({ async get() {
      assert.equal(op, '<=');
      const docs = [...rows.entries()].filter(([k, v]) => k.startsWith(base + '/') && !k.slice(base.length + 1).includes('/') &&
        v?.[field] instanceof Date && v[field] <= value).slice(0, n).map(([k]) => ({ ref: ref(k) }));
      return { docs, size: docs.length };
    } }) }),
  });
  const ref = path => ({
    path, collection: name => collection(path + '/' + name),
    async get() { return { data: () => structuredClone(rows.get(path)) }; },
    async delete() { rows.delete(path); },
  });
  const db = {
    collection: name => collection(name),
    runTransaction(fn) {
      const run = tail.then(async () => {
        const writes = [];
        const tx = {
          async get(r) { assert.equal(writes.length, 0, 'read after a write in Firestore transaction'); return r.get(); },
          set(r, v) { writes.push(() => rows.set(r.path, structuredClone(v))); },
          create(r, v) { writes.push(() => { assert.equal(rows.has(r.path), false); rows.set(r.path, structuredClone(v)); }); },
          update(r, v) { writes.push(() => { assert.ok(rows.has(r.path)); rows.set(r.path, { ...rows.get(r.path), ...structuredClone(v) }); }); },
          delete(r) { writes.push(() => rows.delete(r.path)); },
        };
        const result = await fn(tx);
        for (const w of writes) w();
        return result;
      });
      tail = run.catch(() => {});
      return run;
    },
  };
  return { db, rows };
};
const draft = () => ({
  identification: { organization: 'Prefeitura Exemplo', title: 'Recomposição dos computadores da biblioteca' },
  profile: { sphere: 'municipal', objectType: 'bens' },
  answers: {
    I: { text: 'O público precisa de postos de consulta para acessar o catálogo da biblioteca.' },
    II: { status: 'omitted', text: 'O ente não elaborou plano de contratação neste exercício.' },
    III: { text: 'Os equipamentos devem admitir uso do catálogo pelo navegador e oferecer garantia local.' },
    IV: { text: 'Estimam-se 20 computadores para as mesas abertas ao público.', support: { calculation: '20 postos multiplicados por um computador por posto.', source: 'F1' } },
    V: { text: 'A pesquisa comparou compra, locação e recuperação dos equipamentos atuais.' },
    VI: { text: 'O valor estimado informado é de R$ 30.000.', support: { calculation: '20 unidades ao custo de R$ 1.500 cada.', source: 'F1', unitPrices: 'Computador a R$ 1.500 por unidade.' } },
    VII: { text: 'A solução proposta é aquisição com entrega, instalação e garantia no local.' },
    VIII: { text: 'Lote único para manter a instalação e a garantia sob a mesma gestão.' },
    IX: { text: 'O resultado pretendido é retomar o acesso ao catálogo sem aumentar as filas.' },
    X: { text: 'Antes da contratação, providenciar instalação elétrica e pontos de rede.' },
    XI: { status: 'omitted', text: 'A equipe verificou que não há outro contrato necessário para disponibilizar os computadores.' },
    XII: { text: 'A equipe separará os equipamentos antigos para o programa de descarte de eletrônicos.' },
    XIII: { text: 'A contratação é adequada à necessidade, condicionada à adequação prévia da infraestrutura elétrica.' },
  },
  sources: [{ id: 'F1', name: 'Inventário e pesquisa simplificada', locator: 'Páginas 2 e 4', text: 'Planilha de inventário e pesquisa com preços por item, preparada pela equipe.' }],
});
const sampleOutput = input => ({
  sections: SECTIONS.filter(s => input.answers[s.id] && input.answers[s.id].status !== 'omitted').map(({ id }) => ({
    id, paragraphs: [id === 'IV' ? 'A estimativa é proporcional às mesas disponíveis para o público.' :
      id === 'VI' ? 'A estimativa tem por base a pesquisa de preços por equipamento.' : input.answers[id].text], sourceIds: id === 'IV' || id === 'VI' ? ['F1'] : [],
  })),
});
const defaultProvider = async ({ request }) => {
  const data = JSON.parse(request.body.messages[0].content);
  return {
    output: request.op === 'generate' ? sampleOutput(data) : { questions: [
      { id: 'I', question: 'Onde o público consulta o catálogo atualmente?', why: 'A resposta explicita o impacto atual da demanda.' },
    ] }, actualMicros: 1200,
  };
};
const setup = async ({ provider = defaultProvider, renderer, budget = '500', enabled = '1' } = {}) => {
  const { db, rows } = memDb();
  const cfg = { mode: 'emulator', identityKey: randomBytes(32), firebase: { apiKey: 'public' }, sharedExportsEnabled: true };
  const env = { CONFENGE_ETP_ENABLED: enabled, ANTHROPIC_API_KEY: 'sk-ant-' + 'x'.repeat(40), CONFENGE_ETP_MONTHLY_BUDGET_USD_CENTS: budget };
  let now = Date.parse('2026-11-26T12:00:00-03:00');
  const http = createCommerceHttp({ config: cfg, env, clock: () => now, onIncident: () => {}, etpProvider: provider, etpRenderer: renderer,
    firebaseFactory: () => ({ db, async authenticate(uid) { return { uid, email: uid + '@example.test' }; } }) });
  const api = async (op, body, { owner = 'a', method = 'POST', origin = 'http://localhost:8790' } = {}) => {
    const result = await http.api({ path: '/api/web/tool-credits', httpMethod: method, queryStringParameters: { op },
      ...(body ? { body: JSON.stringify(body) } : {}), headers: { authorization: owner && 'Bearer ' + owner, origin, 'content-type': 'application/json' } });
    return { code: result.statusCode, body: JSON.parse(result.body), headers: result.headers };
  };
  const getAccount = owner => api('account', null, { owner, method: 'GET' });
  const changeClock = delta => { now += delta; };
  const dep = http.getDependencies(http.config());
  await api('account', {}, { owner: 'a' });
  await api('account', {}, { owner: 'b' });
  return { api, getAccount, dep, rows, cfg, env, changeClock };
};
const preparedSubjects = new WeakMap();
const prepare = async (api, input = draft(), requestId = randomUUID(), owner = 'a') => {
  if (!preparedSubjects.has(api)) preparedSubjects.set(api, new Set());
  const seen = preparedSubjects.get(api);
  const witness = JSON.stringify([owner, input.identification, input.profile, input.answers.VI.support.classified]);
  if (!seen.has(witness)) {
    const i = await api('etp-interview', { input, consent: true }, { owner });
    assert.equal(i.code, 200, JSON.stringify(i.body));
    seen.add(witness);
  }
  const data = { requestId, input, consent: true };
  const p = await api('etp-prepare', data, { owner });
  assert.equal(p.code, 200, JSON.stringify(p.body));
  assert.equal(p.body.quote.credits, 1);
  return { data, generate: { ...data, authorization: p.body.quote.token }, requestId };
};

test('private route requires verified account origin and explicit processing consent; incomplete data does not call provider', async () => {
  let call = 0;
  const { api } = await setup({ provider: input => { call++; return defaultProvider(input); } });
  assert.ok((await api('config', null, { method: 'GET' })).body.tools.includes(ETP_TOOL));
  assert.equal((await api('etp-interview', { input: {}, consent: true }, { owner: '' })).code, 401);
  assert.equal((await api('etp-interview', { input: {}, consent: true }, { origin: 'https://other.test' })).code, 403);
  assert.equal((await api('etp-interview', { input: {}, consent: false })).body.error, 'ETP_DATA_CONSENT_REQUIRED');
  const privacy = await api('etp-interview', { input: { identification: { title: 'CPF 529.982.247-25' } }, consent: true });
  assert.equal(privacy.body.error, 'ETP_PRIVATE_INPUT');
  assert.equal((await api('etp-prepare', { input: {}, consent: true, requestId: randomUUID() })).body.error, 'ETP_INCOMPLETE');
  assert.equal((await api('etp-prepare', { input: draft(), consent: true, requestId: randomUUID() })).body.error, 'ETP_INTERVIEW_REQUIRED');
  assert.equal(call, 0);
  const questions = await api('etp-interview', { input: {}, consent: true });
  assert.equal(questions.code, 200);
  assert.ok(questions.body.questions.length && questions.body.gaps.length);
  assert.equal((await api('etp-prepare', { input: draft(), consent: true, requestId: randomUUID() })).body.error, 'ETP_INTERVIEW_REQUIRED');
});

test('both valid formats and wallet debit are atomic, same request and repeat downloads do not debit twice', async () => {
  let starts = 0;
  let release;
  const pending = new Promise(resolve => { release = resolve; });
  const { api, dep, rows, getAccount, changeClock } = await setup({ provider: async request => {
    if (request.request.op === 'generate') { starts++; await pending; }
    return defaultProvider(request);
  } });
  const { generate, requestId } = await prepare(api);
  const opts = { requestId };
  assert.deepEqual((await Promise.all([api('etp-generate', generate), api('etp-generate', generate)])).map(r => r.code), [202, 202]);
  assert.equal(starts, 1);
  const other = await prepare(api);
  assert.equal((await api('etp-generate', other.generate)).body.error, 'ETP_ACTIVE_REQUEST');
  assert.equal((await api('etp-result', opts)).body.status, 'working');
  assert.equal((await getAccount()).body.freeRemaining, 2);
  assert.equal((await api('etp-result', opts, { owner: 'b' })).body.status, 'missing');
  release();
  await dep.etp.drain();
  const first = await api('etp-result', opts), again = await api('etp-result', opts);
  assert.equal(first.body.status, 'ready', JSON.stringify(first.body));
  assert.equal(first.headers['Cache-Control'], 'private, no-store');
  assert.equal(first.headers['X-Robots-Tag'], 'noindex, nofollow');
  assert.equal(Buffer.from(first.body.files.docx, 'base64').subarray(0,2).toString(), 'PK');
  assert.equal(Buffer.from(first.body.files.pdf, 'base64').subarray(0,5).toString(), '%PDF-');
  assert.deepEqual(first.body.files, again.body.files);
  assert.equal((await getAccount()).body.freeRemaining, 1);
  assert.equal((await api('etp-generate', generate)).body.status, 'ready');
  const changed = draft();
  changed.identification.title += ' novo';
  assert.equal((await api('etp-generate', { ...generate, input: changed })).body.error, 'REQUEST_CONFLICT');
  const key = [...rows.keys()].find(k => k.includes('/' + ETP_STATES + '/'));
  assert.ok(key && !JSON.stringify(rows.get(key)).includes('Prefeitura Exemplo'));
  changeClock(25 * 3600 * 1000);
  assert.equal((await api('etp-result', opts)).code, 410);
  assert.equal((await getAccount()).body.freeRemaining, 1);
});

test('generation or render failure never debits; wrong consent cannot start model and local export cannot bypass it', async () => {
  let calls = 0;
  const { api, getAccount, dep, cfg } = await setup({
    provider: request => { if (request.request.op === 'generate') calls++; return defaultProvider(request); },
    renderer: () => ({ docx: Buffer.from('invalid'), pdf: Buffer.from('invalid') }),
  });
  const { generate, requestId } = await prepare(api);
  const broken = await api('etp-generate', { ...generate, authorization: 'fake' });
  assert.equal(broken.body.error, 'EXPORT_CONFIRMATION_REQUIRED');
  assert.equal(calls, 0);
  assert.throws(() => localArtifact(ETP_TOOL, { bytes: 42, sha256: '0'.repeat(64), format: ETP_FORMAT }, cfg.identityKey), /INVALID_EXPORT/);
  await api('etp-generate', generate);
  await dep.etp.drain();
  assert.equal((await api('etp-result', { requestId })).body.error, 'ETP_ARTIFACT_FAILED');
  assert.equal((await getAccount()).body.freeRemaining, 2);
  assert.equal(calls, 1);
});

test('bucket change after creation saves completed files for explicit reconfirmation without rerunning the model', async () => {
  let calls = 0;
  let release;
  const wait = new Promise(resolve => { release = resolve; });
  const { dep, api, getAccount, rows } = await setup({ provider: async request => {
    if (request.request.op === 'generate') { calls++; await wait; }
    return defaultProvider(request);
  } });
  const { generate, data } = await prepare(api);
  await api('etp-generate', generate);
  for (let i = 0; i < 2; i++) await dep.ledger.completeExport({ uid:'a', requestId:randomUUID(), toolId:'calculadora-bdi', digest:sha('other '+i) });
  release();
  await dep.etp.drain();
  assert.equal((await api('etp-result', { requestId: data.requestId })).body.status, 'confirm');
  const wallet = 'toolsCommerce/v1-emulator/accounts/' + accountId('a');
  rows.get(wallet).promo = 1;
  const { generate: retry } = await prepare(api, data.input, data.requestId);
  assert.equal((await api('etp-generate', retry)).body.status, 'ready');
  assert.equal((await api('etp-result', { requestId: data.requestId })).body.status, 'ready');
  assert.equal((await getAccount()).body.promo, 0);
  assert.equal(calls, 1);
});

test('a page asking between the staging and the debit keeps waiting instead of confirming twice', async () => {
  const { dep, api, getAccount, changeClock } = await setup();
  const { generate, requestId } = await prepare(api);
  const { completeExport } = dep.ledger;
  let arrived, open;
  const reached = new Promise(resolve => { arrived = resolve; }), gate = new Promise(resolve => { open = resolve; });
  dep.ledger.completeExport = async args => { arrived(); await gate; return completeExport(args); };
  await api('etp-generate', generate);
  await reached;
  assert.equal((await api('etp-result', { requestId })).body.status, 'working');
  assert.deepEqual((await api('etp-recent', {})).body.items.map(i => i.status), ['working']);
  // If the process stopped exactly here, the prepared files are offered for confirmation shortly after.
  changeClock(16_000);
  assert.equal((await api('etp-result', { requestId })).body.status, 'confirm');
  open();
  await dep.etp.drain();
  assert.equal((await api('etp-result', { requestId })).body.status, 'ready');
  assert.equal((await getAccount()).body.freeRemaining, 1);
});

test('an uncertain debit offers the confirmation at once', async () => {
  const { dep, api, getAccount } = await setup();
  const { generate, requestId } = await prepare(api);
  const { completeExport } = dep.ledger;
  dep.ledger.completeExport = async () => { throw new Error('UNAVAILABLE'); };
  await api('etp-generate', generate);
  await dep.etp.drain();
  dep.ledger.completeExport = completeExport;
  assert.equal((await api('etp-result', { requestId })).body.status, 'confirm');
  assert.equal((await getAccount()).body.freeRemaining, 2);
  const { body } = await api('etp-requote', { requestId });
  assert.equal((await api('etp-confirm', { requestId, authorization: body.quote.token })).body.status, 'ready');
  assert.equal((await getAccount()).body.freeRemaining, 1);
});

test('sentences about the tool or the form never reach the official document', () => {
  const input = normalizeInput(draft());
  const write = (id, paragraphs) => {
    const output = sampleOutput(input);
    output.sections.find(s => s.id === id).paragraphs = paragraphs;
    return verifyDocument(output, input).sections.find(s => s.id === id).paragraphs;
  };
  const kept = 'A estimativa é proporcional às mesas disponíveis para o público.';
  assert.equal(write('IV', [kept + ' O cálculo considera a memória, que será acrescida pela aplicação.'])[0], kept);
  assert.equal(write('X', ['Antes da contratação, providenciar instalação elétrica e pontos de rede. As respostas não indicam responsável nem prazo.'])[0],
    'Antes da contratação, providenciar instalação elétrica e pontos de rede.');
  const ordinary = 'A aplicação de garantia no local inclui respostas aos chamados e integração da aplicação de catálogo.';
  assert.equal(write('III', [ordinary])[0], ordinary);
  assert.throws(() => write('V', ['As respostas não trazem comparação de custos entre as alternativas.']), /ETP_PROVIDER_RESPONSE/);
});

test('the same quantity is accepted in words or digits, and a different one is still refused', () => {
  const raw = draft();
  raw.answers.I.text = 'Dez das vinte e cinco mesas estão sem computador e a biblioteca recebe entre trinta e quarenta pessoas por dia.';
  raw.answers.V.text = 'A garantia pesquisada é de 12 meses. A reforma completa do espaço custaria cerca de R$ 2,4 milhões.';
  const input = normalizeInput(raw);
  const check = text => {
    const output = sampleOutput(input);
    output.sections.find(s => s.id === 'I').paragraphs = [text];
    return () => verifyDocument(output, input);
  };
  for (const text of ['A biblioteca tem 25 mesas, das quais 10 estão sem computador para o público.',
    'A garantia pesquisada para os equipamentos é de doze meses, contados da entrega.',
    'A reforma completa custaria cerca de R$ 2,4 milhões e não resolveria a falta de computadores.']) assert.doesNotThrow(check(text), text);
  for (const text of ['A biblioteca tem 35 mesas, das quais 10 estão sem computador para o público.',
    'A biblioteca recebe 70 pessoas por dia, conforme o registro de entrada do público.',
    'A garantia pesquisada para os equipamentos é de dezoito meses, contados da entrega.',
    'A garantia pesquisada para os equipamentos é de doze anos, contados da entrega.',
    'A biblioteca atende mil estudantes por mês, segundo o registro de entrada do público.',
    'A reforma completa custaria cerca de R$ 3,4 milhões e não resolveria a falta de computadores.']) assert.throws(check(text), /ETP_UNSUPPORTED_FACT/, text);
});

test('a staged draft is recovered from the account list and confirmed without the form or another model call', async () => {
  let calls = 0;
  let release;
  const wait = new Promise(resolve => { release = resolve; });
  const { dep, api, getAccount, rows, changeClock } = await setup({ provider: async request => {
    if (request.request.op === 'generate') { calls++; await wait; }
    return defaultProvider(request);
  } });
  const { generate, data } = await prepare(api);
  await api('etp-generate', generate);
  for (let i = 0; i < 2; i++) await dep.ledger.completeExport({ uid:'a', requestId:randomUUID(), toolId:'calculadora-bdi', digest:sha('other '+i) });
  release();
  await dep.etp.drain();
  // The tab that started the job is gone: only the account list knows the request.
  const listed = await api('etp-recent', {});
  assert.deepEqual(listed.body.items.map(i => [i.requestId, i.status]), [[data.requestId, 'confirm']]);
  assert.equal((await api('etp-recent', {}, { owner: 'b' })).body.items.length, 0);
  assert.equal((await api('etp-requote', { requestId: data.requestId })).body.error, 'NO_CREDITS');
  rows.get('toolsCommerce/v1-emulator/accounts/' + accountId('a')).promo = 1;
  // Late reconfirmation, just before the unpaid draft would expire.
  changeClock(24 * 3600 * 1000 - 60_000);
  const again = await api('etp-requote', { requestId: data.requestId });
  assert.equal(again.code, 200, JSON.stringify(again.body));
  assert.equal((await api('etp-confirm', { requestId: data.requestId, authorization: 'fake' })).body.error, 'EXPORT_CONFIRMATION_REQUIRED');
  assert.equal((await api('etp-confirm', { requestId: data.requestId, authorization: again.body.quote.token }, { owner: 'b' })).body.status, 'missing');
  const confirmed = await api('etp-confirm', { requestId: data.requestId, authorization: again.body.quote.token });
  assert.equal(confirmed.body.status, 'ready', JSON.stringify(confirmed.body));
  assert.equal((await getAccount()).body.promo, 0);
  assert.equal(calls, 1);
  // The paid window starts at the debit: hours later the files are still there, without another debit.
  changeClock(20 * 3600 * 1000);
  const later = await api('etp-result', { requestId: data.requestId });
  assert.equal(later.body.status, 'ready');
  assert.ok(later.body.files.pdf);
  assert.equal((await api('etp-confirm', { requestId: data.requestId, authorization: again.body.quote.token })).body.status, 'ready');
  assert.equal((await getAccount()).body.promo, 0);
  changeClock(5 * 3600 * 1000);
  assert.equal((await api('etp-result', { requestId: data.requestId })).code, 410);
});

test('a process restart during drafting does not consume an attempt; a short-lived confirmation never starts the model', async () => {
  let calls = 0;
  const hung = new Promise(() => {});
  const { dep, api, rows, changeClock } = await setup({ provider: async request => {
    if (request.request.op === 'generate' && ++calls === 1) await hung; // the process stops here
    return defaultProvider(request);
  } });
  const { requestId, generate } = await prepare(api);
  assert.equal((await api('etp-generate', generate)).code, 202);
  const job = () => [...rows.entries()].find(([k]) => k.includes('/' + ETP_STATES + '/'))[1];
  assert.equal(job().attempts, 1);
  changeClock(151_000); // the lease of the stopped process expires
  assert.equal((await api('etp-result', { requestId })).body.error, 'ETP_INTERRUPTED');
  const resumed = await prepare(api, draft(), requestId);
  const started = await api('etp-generate', resumed.generate);
  assert.equal(started.code, 202, JSON.stringify(started.body));
  await new Promise(r => setImmediate(r));
  await Promise.race([dep.etp.drain(), new Promise(r => setTimeout(r, 200))]);
  assert.equal(job().attempts, 1, 'the interrupted run did not count');
  assert.equal((await api('etp-result', { requestId })).body.status, 'ready');
  assert.equal(calls, 2);
  // A quote with less time left than the drafting lease is refused before any provider call.
  const fresh = await prepare(api);
  changeClock(4 * 60 * 1000);
  const late = await api('etp-generate', fresh.generate);
  assert.equal(late.body.status, 'confirm');
  assert.equal(calls, 2);
});

test('an issuance whose files expired is reported as expired, not re-quoted', async () => {
  const { dep, api, rows, changeClock } = await setup();
  const { generate, data } = await prepare(api);
  await api('etp-generate', generate);
  await dep.etp.drain();
  assert.equal((await api('etp-result', { requestId: data.requestId })).body.status, 'ready');
  changeClock(25 * 3600 * 1000);
  // Firestore TTL removes the job; the ledger keeps the issuance.
  rows.delete([...rows.keys()].find(k => k.includes('/' + ETP_STATES + '/')));
  const p = await api('etp-prepare', data);
  assert.equal(p.code, 410);
  assert.equal(p.body.error, 'ETP_EXPIRED');
});

test('retention purge removes only expired drafts and files, and an expired read deletes its row', async () => {
  const { dep, api, rows, changeClock } = await setup();
  const jobs = () => [...rows.keys()].filter(k => k.includes('/' + ETP_STATES + '/'));
  const a = await prepare(api);
  await api('etp-generate', a.generate);
  await dep.etp.drain();
  assert.equal(jobs().length, 1);
  assert.deepEqual(await dep.etp.purge(), { deleted: 0, more: false });
  changeClock(23 * 3600 * 1000);
  const later = draft();
  later.identification.title += ' segunda etapa';
  const b = await prepare(api, later);
  await api('etp-generate', b.generate);
  await dep.etp.drain();
  changeClock(2 * 3600 * 1000);
  // a is past its window, b is not.
  assert.deepEqual(await dep.etp.purge(), { deleted: 1, more: false });
  assert.equal(jobs().length, 1);
  assert.equal((await api('etp-result', { requestId: b.requestId })).body.status, 'ready');
  changeClock(23 * 3600 * 1000);
  assert.equal((await api('etp-result', { requestId: b.requestId })).code, 410);
  assert.equal(jobs().length, 0, 'an expired read removes the row');
});

test('persistent provider spend budget fails closed across accounts; new paid usage remains independently bounded', async () => {
  let calls = 0;
  // Spend is settled against reported usage, so the ceiling is exercised with usage close to the reservation.
  const { api, dep } = await setup({ budget:'35', provider: async request => {
    const reply = await defaultProvider(request);
    if (request.request.op === 'generate') { calls++; return { ...reply, actualMicros: request.request.reservedMicros - 1 }; }
    return reply;
  } });
  const a = await prepare(api);
  await api('etp-generate', a.generate);
  await dep.etp.drain();
  const b = await prepare(api);
  await api('etp-generate', b.generate);
  await dep.etp.drain();
  const c = await prepare(api, draft(), randomUUID(), 'b');
  const rejected = await api('etp-generate', c.generate, { owner:'b' });
  assert.equal(rejected.body.error, 'ETP_BUDGET_PAUSED');
  assert.equal(calls, 2);
});

test('reported usage releases the unused reservation; unreported calls keep the conservative hold', async () => {
  const { api, dep, rows } = await setup({ budget:'35' });
  const a = await prepare(api);
  await api('etp-generate', a.generate);
  await dep.etp.drain();
  const month = [...rows.keys()].find(k => k.includes('/etpBudgets/'));
  const spend = rows.get(month);
  assert.ok(spend.reservedMicros < 20000, `reservation settled: ${spend.reservedMicros}`);
  assert.ok(spend.observedMicros >= 1200);
  const failing = await setup({ budget:'35', provider: async r => { if (r.request.op === 'generate') throw new Error('ETP_PROVIDER_UNAVAILABLE'); return defaultProvider(r); } });
  const f = await prepare(failing.api);
  await failing.api('etp-generate', f.generate);
  await failing.dep.etp.drain();
  const held = [...failing.rows.entries()].find(([k]) => k.includes('/etpBudgets/'))[1];
  assert.ok(held.reservedMicros > 120000, 'no usage report keeps the hold');
});

test('provider request is bounded, private, tool-free and rejects incomplete or false output', async () => {
  const input = normalizeInput(draft());
  assert.equal(gaps(input).length, 0);
  const request = agentRequest('generate', input);
  const fetchImpl = async (url, init) => {
    assert.equal(url, 'https://api.anthropic.com/v1/messages');
    assert.equal(init.headers['x-api-key'], 'sk-test-key');
    assert.equal(init.headers['anthropic-version'], '2026-10-21');
    const body = JSON.parse(init.body);
    assert.equal(body.tools, undefined);
    assert.equal(body.output_config.format.type, 'json_schema');
    assert.ok(!body.messages[0].content.includes('Prefeitura Exemplo'));
    assert.ok(!init.body.includes('sk-test-key'));
    return new Response(JSON.stringify({ stop_reason:'max_tokens', usage:{ input_tokens: 200, output_tokens: 500 }, content:[{ type:'text', text:'{}' }] }));
  };
  await assert.rejects(callAgent({ key:'sk-test-key', fetchImpl, request }), /ETP_PROVIDER_RESPONSE/);
  const out = sampleOutput(input);
  out.sections[0].paragraphs.push('O contrato tem prazo de 999 dias e foi publicado.');
  assert.throws(() => verifyDocument(out, input), /ETP_UNSUPPORTED_FACT/);
  const absent = sampleOutput(input);
  absent.sections.pop();
  assert.throws(() => verifyDocument(absent, input), /ETP_PROVIDER_RESPONSE/);
  const badSource = sampleOutput(input);
  badSource.sections[0].sourceIds = ['F3'];
  assert.throws(() => verifyDocument(badSource, input), /ETP_PROVIDER_RESPONSE/);
});

test('the interview schema states the text and count limits that the runtime enforces', () => {
  const { body } = agentRequest('interview', normalizeInput(draft()), []);
  const { questions } = body.output_config.format.schema.properties;
  assert.match(questions.description, /\b5\b/);
  const { question, why } = questions.items.properties;
  assert.deepEqual(question, { type: 'string', description: 'De 12 a 330 caracteres.' });
  assert.deepEqual(why, { type: 'string', description: 'De 8 a 350 caracteres.' });
  const entry = { id: 'I', question: 'Qual evidência sustenta essa necessidade?', why: 'A origem orienta a conferência.' };
  assert.deepEqual(verifyInterview({ questions: [entry] }), [entry]);
  assert.throws(() => verifyInterview({ questions: [{ ...entry, question: 'A'.repeat(331) }] }), /ETP_PROVIDER_RESPONSE/);
  assert.throws(() => verifyInterview({ questions: [{ ...entry, question: 'Qual o CPF do responsável?' }] }), /ETP_PROVIDER_RESPONSE/);
});

test('the interview accepts "órgão" and still refuses to ask for personal data', () => {
  const ask = question => verifyInterview({ questions: [{ id: 'II', question, why: 'A origem orienta a conferência.' }] });
  for (const question of ['Qual providência o órgão adotará sem o plano?', 'Quais ÓRGÃOS participam da contratação?',
    'Há ata de outro órgão disponível?', 'A retenção de e-mail por 5 anos está incluída na licença?',
    'Quantas matrículas a escola prevê para 2027?', 'A matrícula do imóvel consta dos autos?', 'Qual é a matrícula do imóvel a locar?', 'Qual a retenção de e-mail exigida?',
    'O sistema fará tratamento de dados pessoais dos alunos?', 'O login único será integrado ao diretório?']) assert.equal(ask(question)[0].question, question);
  for (const term of ['RG', 'rg', 'CPF', 'senha', 'credenciais', 'matrícula', 'telefone', 'e-mail', 'dados pessoais'])
    assert.throws(() => ask(`Informe ${term} do responsável pela demanda.`), /ETP_PROVIDER_RESPONSE/, term);
  for (const question of ['Qual é o seu e-mail para retorno?', 'Quais são o telefone e o e-mail dos fiscais?', 'Informe o e-mail funcional.',
    'Informe as credenciais de acesso ao sistema.', 'Informe o token de acesso à API.', 'Qual o telefone para contato?',
    'Qual a matrícula SIAPE do servidor?', 'O telefone institucional do gestor está correto?', 'Informe nome, matrícula e telefone de quem assinará.',
    'Os e-mails dos responsáveis estão atualizados?'])
    assert.throws(() => ask(question), /ETP_PROVIDER_RESPONSE/, question);
});

test('one unusable question is dropped; an unusable review is asked once more and a failure returns the allowance', async () => {
  const good = { id: 'I', question: 'Onde o público consulta o catálogo hoje?', why: 'Mostra o impacto atual.' };
  const bad = { id: 'III', question: 'Qual é o CPF do responsável pela demanda?', why: 'Identifica a pessoa.' };
  let replies = [], calls = 0;
  const { api, changeClock } = await setup({ budget: '5000', provider: async ({ request }) => {
    calls++;
    const questions = replies.shift();
    if (questions === 'down') return callAgent({ key: 'k', request, fetchImpl: async () => { throw new DOMException('slow', 'TimeoutError'); } });
    return { output: { questions }, actualMicros: 900 };
  } });
  const ask = () => api('etp-interview', { input: draft(), consent: true });
  replies = [[bad, good]];
  assert.deepEqual((await ask()).body.questions.map(q => q.id), ['I']);
  replies = [[bad], [good]];
  const second = await ask();
  assert.equal(second.code, 200);
  assert.equal(calls, 3);
  assert.equal((await api('etp-prepare', { input: draft(), consent: true, requestId: randomUUID() })).code, 200);
  // Six failures return the allowance; later ones count, so failures cannot be repeated without limit.
  const codes = [];
  for (let i = 0; i < 12; i++) { replies = ['down', 'down']; codes.push((await ask()).body.error); }
  assert.deepEqual(codes.slice(0, 10), Array(10).fill('ETP_PROVIDER_UNAVAILABLE'));
  assert.deepEqual(codes.slice(10), ['ETP_DAILY_LIMIT', 'ETP_DAILY_LIMIT']);
  assert.equal(calls, 23);
  changeClock(24 * 3600 * 1000);
  replies = [[good]];
  assert.equal((await ask()).code, 200);
});

test('a slow review is not repeated past the time the request allows', async () => {
  let calls = 0, advance;
  const service = await setup({ provider: async () => { calls++; advance(12_000); return { output: {}, actualMicros: 900 }; } });
  advance = service.changeClock;
  assert.equal((await service.api('etp-interview', { input: draft(), consent: true })).body.error, 'ETP_PROVIDER_RESPONSE');
  assert.equal(calls, 1);
});

test('a refused draft is written once more under the same issuance, with one debit and never a third call', async () => {
  let drafts = 0, refuse = 1;
  const { api, dep, getAccount } = await setup({ provider: async input => {
    const reply = await defaultProvider(input);
    if (input.request.op === 'generate' && ++drafts && refuse-- > 0) reply.output.sections[0].paragraphs = ['A demanda atinge 98765 pessoas atendidas pela biblioteca.'];
    return reply;
  } });
  const first = await prepare(api);
  await api('etp-generate', first.generate);
  await dep.etp.drain();
  assert.equal((await api('etp-result', { requestId: first.requestId })).body.status, 'ready');
  assert.equal(drafts, 2);
  assert.equal((await getAccount()).body.freeRemaining, 1);
  refuse = 9; drafts = 0;
  const other = await prepare(api);
  await api('etp-generate', other.generate);
  await dep.etp.drain();
  const failed = (await api('etp-result', { requestId: other.requestId })).body;
  assert.deepEqual([failed.status, failed.error, failed.retryable], ['failed', 'ETP_UNSUPPORTED_FACT', false]);
  assert.equal(drafts, 2);
  assert.equal((await getAccount()).body.freeRemaining, 1);
  assert.equal((await api('etp-prepare', { input: draft(), consent: true, requestId: other.requestId })).body.error, 'ETP_RETRY_LIMIT');
  // The account is free to start again at once: no lock is left behind.
  refuse = 0;
  const next = await prepare(api);
  await api('etp-generate', next.generate);
  await dep.etp.drain();
  assert.equal((await api('etp-result', { requestId: next.requestId })).body.status, 'ready');
});

test('a call the provider refuses is settled at zero', async () => {
  const request = agentRequest('interview', draft(), []);
  await assert.rejects(callAgent({ key: 'k', request, fetchImpl: async () => new Response('{}', { status: 529 }) }),
    error => error.message === 'ETP_PROVIDER_UNAVAILABLE' && error.actualMicros === 0);
  await assert.rejects(callAgent({ key: 'k', request, fetchImpl: async () => { throw new TypeError('network'); } }),
    error => error.message === 'ETP_PROVIDER_UNAVAILABLE' && error.actualMicros === undefined);
});

test('structured generation permits exactly the filled sections and only confirmed source IDs', async () => {
  const input = normalizeInput(draft());
  const request = agentRequest('generate', input);
  const schema = request.body.output_config.format.schema;
  const body = JSON.parse(request.body.messages[0].content);
  const expected = SECTIONS.filter(s => !['II', 'XI'].includes(s.id)).map(s => s.id);
  assert.deepEqual(body.writeOnly, expected);
  assert.equal(body.answers.II, undefined);
  assert.deepEqual(schema.properties.sections.required, expected);
  assert.equal(schema.properties.sections.additionalProperties, false);
  assert.equal(schema.$defs.section.properties.paragraphs.minItems, 1);
  assert.match(schema.$defs.section.properties.paragraphs.description, /\b4\b/);
  assert.deepEqual(schema.$defs.section.properties.sourceIds.items.enum, ['F1']);
  const modelDraft = sampleOutput(input);
  const sections = Object.fromEntries(modelDraft.sections.toReversed().map(({ id, ...section }) => [id, section]));
  const response = value => async () => new Response(JSON.stringify({ stop_reason: 'end_turn',
    usage: { input_tokens: 200, output_tokens: 500 },
    content: [{ type: 'thinking', thinking: '', signature: 'x' }, { type: 'text', text: JSON.stringify({ sections: value }) }],
  }));
  const options = { key: 'sk-test-key', request };
  const { output } = await callAgent({ ...options, fetchImpl: response(sections) });
  assert.deepEqual(output, modelDraft);
  assert.equal(verifyDocument(output, input).sections.length, 13);
  await assert.rejects(callAgent({ ...options, fetchImpl: response({ ...sections, II: sections.I }) }), /ETP_PROVIDER_RESPONSE/);
  const { I, ...incomplete } = sections;
  await assert.rejects(callAgent({ ...options, fetchImpl: response(incomplete) }), /ETP_PROVIDER_RESPONSE/);
});

test('classified estimate never reaches either agent; public document has only the explanation and custody reference', () => {
  const raw = draft();
  raw.sources = [];
  raw.answers.IV.support.source = 'Inventário da biblioteca pág. 3.';
  raw.answers.VI = { text:'A Administração mantém o orçamento reservado para preservar a competitividade.',
    support:{ classified:true, source:'Peça reservada de referência interna NR-TESTE.' } };
  const input = normalizeInput(raw);
  assert.equal(gaps(input).length, 0);
  for (const op of ['interview','generate']) {
    const request = agentRequest(op, input, []);
    assert.ok(!request.body.messages[0].content.includes('NR-TESTE'));
    assert.ok(!JSON.parse(request.body.messages[0].content).answers.VI);
    if (op === 'generate') {
      assert.ok(!request.body.output_config.format.schema.properties.sections.required.includes('VI'));
      assert.match(request.body.output_config.format.schema.$defs.section.properties.sourceIds.description, /\b0\b/);
    }
  }
  const view = sampleOutput(input);
  view.sections = view.sections.filter(s => s.id !== 'VI').map(s => ({ ...s, sourceIds:[] }));
  const rendered = verifyDocument(view, input);
  assert.match(rendered.sections.find(s => s.id === 'VI').paragraphs.at(-1), /NR-TESTE/);
  view.sections[0].paragraphs.push('A medida custará dez mil reais por período.');
  assert.throws(() => verifyDocument(view, input), /ETP_UNSUPPORTED_FACT/);
});

test('new ETP economics is additive and not approved by old evidence or for experiments', () => {
  const id = ETP_TOOL + ':' + ETP_FORMAT, now = Date.now();
  const offer = { id:'confenge-pro', amountCents:4990, credits:6 };
  const basis = 'conservative_estimate', sourceRef = 'Referência verificável';
  const op = { basis, sourceRef, cpuMs:1000, peakMemoryBytes:1, storageBytes:20, transferBytes:20, externalApiCents:50,
    upperVariableCents:70, maxPayloadBytes:10240, maxDailyExports:4, experimentalApproved:true };
  const data = { schema:VERSION, offerId:offer.id, amountCents:offer.amountCents, credits:offer.credits, observedAt:now, approvedBy:'Equipe aprovadora',
    sourceRef, cycleCosts:Object.fromEntries(['recurringPaymentFees','taxes','refundProvision','support','fixedVariableInfrastructure']
      .map(k => [k, { basis, sourceRef, upperCents:10 }])), operations:Object.fromEntries(Object.keys(operations).filter(x => x !== id).map(k => [k, op])) };
  assert.equal(verifyEvidence(data, offer, now).approved, true);
  assert.equal(verifyEvidence(data, offer, now).operationLimits[id], undefined);
  data.operations[id] = op;
  assert.equal(verifyEvidence(data, offer, now).operationLimits[id].experimentalApproved, false);
  data.operations[id] = { ...op, upperVariableCents:86 };
  assert.equal(verifyEvidence(data, offer, now).approved, false);
  assert.equal(etpSettings({ CONFENGE_ETP_ENABLED:'1', ANTHROPIC_API_KEY:'sk-ant-' + 'x'.repeat(40), CONFENGE_ETP_MONTHLY_BUDGET_USD_CENTS:'500' },
    { mode:'live' }).enabled, false);
});

test('request schemas use only keywords that structured outputs accept', () => {
  const input = normalizeInput(draft());
  const walk = node => {
    if (!node || typeof node !== 'object') return;
    for (const key of ['maxItems', 'minimum', 'maximum', 'oneOf', 'not']) assert.ok(!Object.hasOwn(node, key), key);
    if (Object.hasOwn(node, 'minItems')) assert.ok(node.minItems <= 1);
    if (node.type === 'object') assert.equal(node.additionalProperties, false);
    Object.values(node).forEach(walk);
  };
  for (const op of ['interview', 'generate']) walk(agentRequest(op, input, []).body.output_config.format.schema);
});

test('the provider key comes from the environment or from the file delivered by the release promotion', t => {
  const dir = mkdtempSync(path.join(tmpdir(), 'etp-key-'));
  t.after(() => rmSync(dir, { recursive: true }));
  const cfg = { mode: 'emulator', sharedExportsEnabled: true };
  const env = { CONFENGE_ETP_ENABLED: '1', CONFENGE_ETP_MONTHLY_BUDGET_USD_CENTS: '500', CONFENGE_STORAGE_DIR: dir };
  assert.equal(etpSettings(env, cfg).enabled, false);
  // The OpenAI key left in the runtime environment never reaches the new provider.
  assert.equal(etpSettings({ ...env, OPENAI_API_KEY: 'sk-proj-' + 'x'.repeat(40) }, cfg).key, '');
  mkdirSync(path.join(dir, 'etp'));
  const key = 'sk-ant-' + 'f'.repeat(40);
  writeFileSync(path.join(dir, 'etp', 'anthropic-key'), key + '\n');
  assert.deepEqual([etpSettings(env, cfg).enabled, etpSettings(env, cfg).key], [true, key]);
  const override = 'sk-ant-' + 'e'.repeat(40);
  assert.equal(etpSettings({ ...env, ANTHROPIC_API_KEY: override }, cfg).key, override);
});
