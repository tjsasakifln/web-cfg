#!/usr/bin/env node
// Publication check: every paid operation needs a declared cost.
// The Pro offer closes when the private economic evidence misses one paid
// operation (runtime/tools-commerce/economics.cjs). The repository never sees
// that evidence; it only records, by name, which operations have a cost in it.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

const require = createRequire(import.meta.url);
const MANIFEST = new URL('../../runtime/tools-commerce/economic-coverage.json', import.meta.url);
export const SCHEMA = 'tools-economic-coverage-v1';

export function checkEconomicCoverage(manifest, operations, version) {
  const errors = [], pending = [];
  if (manifest?.schema !== SCHEMA) errors.push(`schema esperado: ${SCHEMA}.`);
  if (manifest?.economicsVersion !== version) {
    errors.push(`A evidência mudou de versão (${version}). Revise os custos e atualize economicsVersion.`);
  }
  const seen = new Map();
  const record = (operation, list) => {
    if (seen.has(operation)) errors.push(`${operation} aparece mais de uma vez (${seen.get(operation)} e ${list}).`);
    seen.set(operation, list);
    if (!Object.hasOwn(operations, operation)) errors.push(`${operation} está em ${list}, mas não é uma operação paga. Remova a linha.`);
  };
  for (const [tool, formats] of Object.entries(manifest?.declared || {})) {
    if (!Array.isArray(formats) || !formats.length) { errors.push(`declared.${tool} precisa listar ao menos um formato.`); continue; }
    for (const format of formats) record(`${tool}:${format}`, 'declared');
  }
  if (!Array.isArray(manifest?.pending)) errors.push('pending precisa ser uma lista.');
  else for (const entry of manifest.pending) {
    record(String(entry?.operation), 'pending');
    if (!/^\d{4}-\d{2}-\d{2}$/.test(entry?.since || '') || typeof entry?.reason !== 'string' || entry.reason.trim().length < 8) {
      errors.push(`${entry?.operation}: uma pendência exige since (AAAA-MM-DD) e reason.`);
    }
    pending.push(entry);
  }
  // Optional operations (economics.cjs) do not close the offer when absent.
  for (const [operation, spec] of Object.entries(operations)) {
    if (!spec.optionalEvidence && !seen.has(operation)) {
      errors.push(`${operation} é um formato pago sem custo declarado.`);
    }
  }
  return { errors, pending };
}

function main() {
  const { operations, VERSION } = require('../../runtime/tools-commerce/economics.cjs');
  const { errors, pending } = checkEconomicCoverage(JSON.parse(readFileSync(MANIFEST, 'utf8')), operations, VERSION);
  const annotate = (level, text) => console.log(process.env.GITHUB_ACTIONS
    ? `::${level} file=runtime/tools-commerce/economic-coverage.json,title=Cobertura de custo::${text}`
    : `${level === 'error' ? 'ERRO' : 'ALERTA'} cobertura de custo: ${text}`);
  for (const entry of pending) {
    annotate('warning', `${entry.operation} sem custo declarado desde ${entry.since}. ` +
      'A assinatura Pro não é ofertada enquanto a evidência privada não cobrir esta operação.');
  }
  for (const error of errors) annotate('error', error);
  if (errors.length) {
    console.log('Registre o custo na evidência econômica privada e liste a operação em "declared". ' +
      'Sem o custo, liste-a em "pending": a oferta Pro fica fechada. Ver docs/tools-commerce/HYBRID-SUBSCRIPTIONS.md, seção 5.');
    process.exit(1);
  }
  console.log(`check-economic-coverage: OK (${Object.keys(operations).length} operações pagas, ${pending.length} pendente(s))`);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) main();
