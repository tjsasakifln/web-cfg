const test = require('node:test');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const path = require('node:path');
const { operations, verifyEvidence, VERSION } = require('../../runtime/tools-commerce/economics.cjs');
const { PRO } = require('../../runtime/tools-commerce/subscription-policy.cjs');
const manifest = require('../../runtime/tools-commerce/economic-coverage.json');

const load = () => import('../../scripts/tools-commerce/check-economic-coverage.mjs');
const declaredKeys = m => Object.entries(m.declared).flatMap(([tool, formats]) => formats.map(f => `${tool}:${f}`));

test('every paid operation in the repository is declared or recorded as pending', async () => {
  const { checkEconomicCoverage } = await load();
  assert.deepEqual(checkEconomicCoverage(manifest, operations, VERSION).errors, []);
});

test('a new paid format without a declared cost fails the check', async () => {
  const { checkEconomicCoverage } = await load();
  const extended = { ...operations, 'calculadora-bdi:pdf': { tool: 'calculadora-bdi', format: 'pdf' } };
  assert.deepEqual(checkEconomicCoverage(manifest, extended, VERSION).errors,
    ['calculadora-bdi:pdf é um formato pago sem custo declarado.']);
});

test('stale, duplicated, undated and outdated declarations fail; optional operations do not', async () => {
  const { checkEconomicCoverage } = await load();
  const errorsFor = change => {
    const copy = structuredClone(manifest);
    change(copy);
    return checkEconomicCoverage(copy, operations, VERSION).errors.join(' ');
  };
  assert.match(errorsFor(m => { m.declared['calculadora-bdi'].push('docx'); }), /calculadora-bdi:docx está em declared, mas não é uma operação paga/);
  assert.match(errorsFor(m => { m.pending.push({ operation: 'calculadora-bdi:csv', since: '2026-11-30', reason: 'duplicada de propósito' }); }), /mais de uma vez/);
  assert.match(errorsFor(m => { m.pending = [{ operation: 'trelicas-e-porticos:svg' }]; }), /exige since/);
  assert.match(errorsFor(m => { m.economicsVersion = 'tools-economics-v0'; }), /mudou de versão/);
  const optional = Object.keys(operations).filter(key => operations[key].optionalEvidence);
  assert.ok(optional.length);
  assert.ok(optional.every(key => !declaredKeys(manifest).includes(key)));
});

test('the check mirrors the runtime: evidence limited to the declared operations closes Pro while one is pending', () => {
  const now = Date.UTC(2026, 10, 30);
  const evidence = keys => ({
    schema: VERSION, offerId: PRO.id, amountCents: PRO.amountCents, credits: PRO.credits, observedAt: now,
    approvedBy: 'fixture operator', sourceRef: 'fixture evidence only',
    cycleCosts: Object.fromEntries(['recurringPaymentFees', 'taxes', 'refundProvision', 'support', 'fixedVariableInfrastructure']
      .map(key => [key, { upperCents: 1, sourceRef: 'fixture cost record', basis: 'observed' }])),
    operations: Object.fromEntries(keys.map(key => [key, { upperVariableCents: 1, sourceRef: 'fixture cost record', basis: 'observed',
      cpuMs: 1, peakMemoryBytes: 1, storageBytes: 0, transferBytes: 1, externalApiCents: 0, maxPayloadBytes: 1, maxDailyExports: 1 }])),
  });
  const pending = manifest.pending.map(entry => entry.operation);
  const partial = verifyEvidence(evidence(declaredKeys(manifest)), PRO, now);
  assert.deepEqual(partial.unknown.sort(), pending.sort());
  assert.equal(partial.approved, pending.length === 0);
  assert.equal(verifyEvidence(evidence([...declaredKeys(manifest), ...pending]), PRO, now).approved, true);
});

test('the command warns about pending operations without failing the publication', () => {
  const output = execFileSync(process.execPath, [path.join(__dirname, '../../scripts/tools-commerce/check-economic-coverage.mjs')],
    { encoding: 'utf8', env: { ...process.env, GITHUB_ACTIONS: 'true' } });
  assert.match(output, /check-economic-coverage: OK/);
  for (const entry of manifest.pending) assert.ok(output.includes(`::warning file=runtime/tools-commerce/economic-coverage.json,title=Cobertura de custo::${entry.operation} sem custo`));
});

test('the public declaration carries operation names and no private evidence', () => {
  const text = JSON.stringify(manifest);
  assert.doesNotMatch(text, /Cents|approvedBy|sourceRef|upperVariable|observedAt|sha256/i);
  assert.deepEqual(Object.keys(manifest).sort(), ['declared', 'economicsVersion', 'note', 'pending', 'schema']);
  for (const entry of manifest.pending) assert.deepEqual(Object.keys(entry).sort(), ['operation', 'reason', 'since']);
});
