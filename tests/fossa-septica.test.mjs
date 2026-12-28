import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  calcularSistema, diametroCilindro, textos, EntradaInvalida, CONTRIBUICAO, DETENCAO, LODO, PROFUNDIDADE,
} from '../assets/modelos/fossa-septica.mjs';

const html = readFileSync(new URL('../conteudos/fossa-septica-sumidouro-dimensionamento/index.html', import.meta.url), 'utf8');
const padrao = { pessoas: '5', padrao: 'medio', temperatura: 'ate20', limpeza: '1', taxa: '', contribuicao: '', diametro: '1,20' };
const calcular = (mudanca = {}) => calcularSistema({ ...padrao, ...mudanca });
const perto = (obtido, esperado, folga = 1e-9) => assert.ok(Math.abs(obtido - esperado) <= folga, `${obtido} != ${esperado}`);

test('casa de 5 pessoas do guia: fossa de 1.975 L e filtro de 1.040 L', () => {
  const r = calcular();
  perto(r.vazao, 650);
  perto(r.detencao, 1);
  assert.equal(r.lodo, 65);
  perto(r.tanque, 1975);
  perto(r.filtro, 1040);
  perto(calcular({ limpeza: '2' }).tanque, 2175);
  // As formas do guia: fossa de 1,40 × 1,30 m e filtro de 1,10 × 1,20 m.
  perto(diametroCilindro(r.tanque, 1.3), 1.4);
  perto(diametroCilindro(r.filtro, 1.2), 1.1);
});

test('sumidouro do guia: 13 m² com taxa de 0,05 e 3,15 m de altura útil', () => {
  const r = calcular({ taxa: '0,05' });
  perto(r.sumidouro.area, 13);
  perto(r.sumidouro.fundo, 1.13, 0.005);
  perto(r.sumidouro.parede, 11.87, 0.005);
  const t = textos(r);
  assert.equal(t['sumidouro-total'], '13 m²');
  assert.match(t['conta-sumidouro'], /^A = 0,65 ÷ 0,05 = 13 m² em cada um de dois sumidouros, ou 6,5 m² em cada um de três\./);
  assert.match(t['conta-sumidouro'], /3,15 m de altura útil/);
  assert.match(textos(calcular({ taxa: '0,04' }))['conta-sumidouro'], /Passa da profundidade máxima/);
  assert.match(textos(calcular({ taxa: '1' }))['conta-sumidouro'], /o fundo sozinho já tem/);
});

test('sem a taxa do teste de percolação não aparece área', () => {
  const r = calcular();
  assert.equal(r.sumidouro, null);
  const t = textos(r);
  assert.equal(t['sumidouro-total'], 'Falta o teste');
  for (const chave of ['sumidouro-total', 'sumidouro-partes', 'conta-sumidouro', 'resumo']) assert.doesNotMatch(t[chave], /m²/);
});

test('as casas resolvidas no estudo do IFSC citado no guia dão os mesmos volumes', () => {
  const seis = calcular({ pessoas: '6', padrao: 'alto', taxa: '0,065' });
  perto(seis.tanque, 2350);
  perto(seis.filtro, 1536);
  perto(seis.sumidouro.area, 14.769, 0.001);
  const quatro = calcular({ pessoas: '4', padrao: 'alto', taxa: '0,065' });
  perto(quatro.tanque, 1900);
  perto(quatro.filtro, 1024);
  perto(quatro.sumidouro.area, 9.846, 0.001);
});

test('acima de 1.500 L por dia o filtro não recebe número', () => {
  perto(calcular({ pessoas: '15', padrao: 'baixo' }).filtro, 2400);
  const r = calcular({ pessoas: '16', padrao: 'baixo' });
  assert.equal(r.detencao, 0.92);
  assert.equal(r.filtro, null);
  const t = textos(r);
  assert.equal(t['filtro-total'], 'No projeto');
  assert.doesNotMatch(t['conta-filtro'], /Vu|=/);
});

test('a temperatura troca a coluna do lodo em 10 e 20 °C e o tempo do filtro em 15 e 25 °C', () => {
  const linhas = [['ate10', 94, 1.17], ['ate15', 65, 1.17], ['ate20', 65, 1], ['ate25', 57, 1], ['mais25', 57, 0.92]];
  for (const [temperatura, k, tempo] of linhas) {
    const r = calcular({ temperatura });
    assert.equal(r.lodo, k);
    assert.equal(r.detencaoFiltro, tempo);
  }
});

test('faixas de vazão e de profundidade mudam no limite da tabela', () => {
  for (const [ate, t] of DETENCAO) assert.equal(calcular({ pessoas: '1', contribuicao: String(ate) }).detencao, t);
  assert.equal(calcular({ pessoas: '1', contribuicao: '1500,5' }).detencao, 0.92);
  assert.deepEqual(PROFUNDIDADE.map(([, min, max]) => [min, max]), [[1.2, 2.2], [1.5, 2.5], [1.8, 2.8]]);
  for (const [pessoas, tanque, minima] of [['20', 4956, 1.2], ['30', 6550, 1.5], ['75', 11875, 1.8]]) {
    const r = calcular({ pessoas, padrao: 'alto' });
    perto(r.tanque, tanque);
    assert.equal(r.minima, minima);
  }
});

test('contribuição medida substitui a tabela, e o tanque nunca fica com menos de 1,10 m de diâmetro', () => {
  perto(calcular({ contribuicao: '120' }).vazao, 600);
  assert.ok(calcular({ pessoas: '1', padrao: 'baixo', temperatura: 'mais25' }).diametroTanque >= 1.1);
});

test('entrada inválida aponta o campo', () => {
  const casos = [
    ['pessoas', ''], ['pessoas', '0'], ['pessoas', '2,5'], ['pessoas', '-1'], ['pessoas', '1e2'], ['pessoas', '93'],
    ['contribuicao', '0'], ['contribuicao', '2401'], ['contribuicao', 'x'], ['padrao', 'z'], ['temperatura', ''], ['limpeza', '6'],
    ['taxa', '0'], ['taxa', '50'], ['taxa', 'abc'],
  ];
  for (const [campo, valor] of casos) {
    assert.throws(() => calcular({ [campo]: valor }), (erro) => erro instanceof EntradaInvalida && erro.campo === campo, `${campo}=${valor}`);
  }
  for (const diametro of ['0,9', '11', '']) {
    assert.throws(() => calcular({ taxa: '0,05', diametro }), (erro) => erro.campo === 'diametro');
  }
});

test('o módulo usa as mesmas tabelas publicadas no guia', () => {
  const br = (v, casas) => v.toLocaleString('pt-BR', { minimumFractionDigits: casas });
  const linha = (titulo, ...celulas) => {
    const esperado = `<th scope="row">${titulo}</th>${celulas.map((c) => `<td>${c}</td>`).join('')}`;
    assert.ok(html.includes(esperado), esperado);
  };
  linha('Residência padrão alto', CONTRIBUICAO.alto, 1);
  linha('Residência padrão médio', CONTRIBUICAO.medio, 1);
  linha('Residência padrão baixo', CONTRIBUICAO.baixo, 1);
  linha('Área rural', CONTRIBUICAO.rural, 1);
  DETENCAO.forEach(([ate, t], i) => {
    linha(i === 0 ? `Até ${br(ate)}` : `${br(DETENCAO[i - 1][0] + 1)} a ${br(ate)}`, br(t, 2));
  });
  for (const [anos, k] of Object.entries(LODO)) linha(anos === '1' ? '1 ano' : `${anos} anos`, ...k);
  assert.match(html, /T é de 1,17 dia com o mês mais frio abaixo de 15 °C, 1,00 dia entre 15 e 25 °C e 0,92 dia acima de 25 °C/);
});

test('a página publica a calculadora primeiro, com os números do módulo e a saída para o projeto', () => {
  const artigo = html.slice(html.indexOf('<article class="article-main">'));
  assert.equal(artigo.match(/<section id="([^"]+)"/)[1], 'calculadora');
  assert.match(html, /<script type="module" src="\/assets\/modelos\/fossa-septica\.mjs"><\/script>/);
  const esperado = textos(calcular());
  const saidas = [...html.matchAll(/data-saida="([^"]+)">([^<]*)</g)];
  assert.equal(saidas.length, 11);
  for (const [, chave, texto] of saidas) assert.equal(texto, esperado[chave], chave);
  for (const campo of Object.keys(padrao)) {
    assert.match(html, new RegExp(`<label for="fossa-${campo}">`));
    assert.match(html, new RegExp(`id="fossa-${campo}-erro"`));
  }
  const secao = artigo.slice(0, artigo.indexOf('</section>'));
  assert.match(secao, /href="\/projeto-hidrossanitario\/"/);
  // A conta resolvida continua no guia.
  assert.match(html, /1\.000 \+ 5 × \(130 × 1,00 \+ 65 × 1\) = 1\.975 L, cerca de 2,0 m³/);
});
