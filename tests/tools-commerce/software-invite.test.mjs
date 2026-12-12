import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readFileSync } from 'node:fs';
import { softwareInviteFamily } from '../../assets/js/tool-credits.mjs';

test('software invite chooses a family for private-practice tools', () => {
  assert.equal(softwareInviteFamily('cad-editor'), 'cad-bim');
  assert.equal(softwareInviteFamily('bim-ifc-excel'), 'cad-bim');
  assert.equal(softwareInviteFamily('converter-shp-geojson'), 'cad-bim');
  assert.equal(softwareInviteFamily('planilhas-engenharia'), 'planilhas');
  assert.equal(softwareInviteFamily('orcamento-de-obras'), 'orcamento');
  assert.equal(softwareInviteFamily('calculadora-bdi'), 'orcamento');
  assert.equal(softwareInviteFamily('analise-de-viga-continua'), 'calculo');
  assert.equal(softwareInviteFamily('modela-memoria'), 'calculo');
});

test('public-works tools and the shared wallet never show the software invite', () => {
  for (const id of ['gerador-etp', 'radar-mercado-publico', 'aditivos', 'limite-acrescimos-supressoes', 'reequilibrio',
    'checklist-reequilibrio', 'atrasos', 'matriz-atraso-obra', 'margem', 'diagnostico-defesa-margem', 'analise-cnpj',
    'cnpj', 'analises-de-obra', 'shared-wallet', '', undefined]) assert.equal(softwareInviteFamily(id), null, String(id));
});

test('invite links are measured and open without losing the tool state', () => {
  const source = readFileSync(new URL('../../assets/js/tool-credits.mjs', import.meta.url), 'utf8');
  assert.match(source, /link\.dataset\.ctaId = `tool-\$\{moment\}-software-\$\{family\}-\$\{kind\}`/);
  assert.match(source, /page\.target = '_blank'/);
  assert.match(source, /software: softwareInvite\(toolId, 'export'\)/);
  assert.match(source, /softwareInvite\(toolId, 'receipt'\)/);
  assert.doesNotMatch(source, /isso é outra compra/i);
});
