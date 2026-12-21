import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { calcularMateriais, classeNaLata, fckNaLata, textos, EntradaInvalida, TRACOS, LATA, SACO } from '../assets/modelos/traco-concreto.mjs';

const padrao = { comprimento: '10', largura: '1', espessura: '8', perda: '5', cimento: 'f', media: '30' };
const calcular = (mudanca = {}) => calcularMateriais({ ...padrao, ...mudanca });
const perto = (obtido, esperado, folga = 1e-9) => assert.ok(Math.abs(obtido - esperado) <= folga, `${obtido} != ${esperado}`);

test('calçada de 10 m × 1 m × 8 cm com 5% de perda', () => {
  const r = calcular();
  perto(r.volume, 0.84);
  perto(r.cimento, 303.24);
  assert.equal(r.sacos, 7);
  perto(r.areia, 493.92);
  perto(r.brita, 483.84);
  perto(r.agua, 160.44);
  assert.equal(r.classe, 'C15');
});

test('o traço por saco confere com as quantidades por m³ da mesma linha da tabela', () => {
  for (const { linhas } of Object.values(TRACOS)) {
    for (const t of Object.values(linhas)) {
      const [areia, brita, agua] = t.saco;
      perto((t.areia / t.cimento) * SACO / LATA, areia, 0.06);
      perto((t.brita / t.cimento) * SACO / LATA, brita, 0.06);
      perto((t.agua / t.cimento) * SACO / LATA, agua, 0.06);
      perto(t.agua / t.cimento, t.ac, 0.006);
    }
  }
});

test('traço de 25 MPa em lata não é C25, e nenhum preparo em lata passa de C15', () => {
  perto(fckNaLata(25), 13.45);
  assert.equal(classeNaLata(25, 329), 'C10');
  assert.equal(classeNaLata(25, 292), null); // abaixo de 300 kg de cimento por m³
  assert.equal(classeNaLata(20, 305), null);
  assert.equal(classeNaLata(35, 386), 'C15');
  assert.match(textos(calcular({ media: '20' })).uso, /não alcança nem C10/);
});

test('entrada inválida aponta o campo e explica o limite', () => {
  const casos = [['comprimento', ''], ['comprimento', '0'], ['largura', 'x'], ['largura', '101'], ['espessura', '2'], ['espessura', '31'], ['perda', '-1'], ['perda', '31'], ['cimento', 'z'], ['media', '50']];
  for (const [campo, valor] of casos) {
    assert.throws(() => calcular({ [campo]: valor }), (erro) => erro instanceof EntradaInvalida && erro.campo === campo, `${campo}=${valor}`);
  }
});

test('a página publica a calculadora e a tabela com os números do módulo', () => {
  const html = readFileSync(new URL('../conteudos/traco-de-concreto/index.html', import.meta.url), 'utf8');
  const artigo = html.slice(html.indexOf('<article class="article-main">'));
  assert.equal(artigo.match(/<section id="([^"]+)"/)[1], 'calculadora');
  const esperado = textos(calcular());
  const saidas = [...html.matchAll(/data-saida="([^"]+)">([^<]*)</g)];
  assert.equal(saidas.length, 11);
  for (const [, chave, texto] of saidas) assert.equal(texto, esperado[chave], chave);
  const br = (v) => v.toFixed(1).replace('.', ',');
  for (const { nome, linhas } of Object.values(TRACOS)) {
    for (const [media, t] of Object.entries(linhas)) {
      const linha = `<th scope="row">${media} MPa</th><td>${nome}</td>${t.saco.map((v) => `<td>${br(v)}</td>`).join('')}<td>${t.cimento} kg</td><td>${Math.round(fckNaLata(Number(media)))} MPa</td>`;
      assert.ok(html.includes(linha), linha);
    }
  }
});
