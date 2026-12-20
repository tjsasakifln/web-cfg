import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { calcularEmpuxo, emToneladas, textos, EntradaInvalida } from '../assets/modelos/muro-arrimo.mjs';

const padrao = { altura: '3', comprimento: '10', gama: '18', gamaSaturado: '20', atrito: '30', sobrecarga: '10', agua: '' };
const calcular = (mudanca = {}) => calcularEmpuxo({ ...padrao, ...mudanca });
const perto = (obtido, esperado) => assert.ok(Math.abs(obtido - esperado) < 1e-9, `${obtido} != ${esperado}`);

test('muro de 3 m por 10 m: 27, 37 e 60 toneladas, como no vídeo', () => {
  const r = calcular();
  perto(r.ka, 1 / 3);
  perto(r.seco, 27);
  perto(r.comCarro, 37);
  perto(r.comAgua, 60);
  perto(r.parcelaAgua, 45);
  perto(r.soloComAgua, 15);
  perto(emToneladas(r.seco, r.comprimento), 27);
  perto(emToneladas(r.comCarro, r.comprimento), 37);
  perto(emToneladas(r.comAgua, r.comprimento), 60);
});

test('metade da altura dá um quarto do empurrão seco', () => {
  perto(calcular({ altura: '1,5' }).seco, 6.75);
  assert.equal(textos(calcular({ altura: '1,5' }))['seco-metro'], '6,75 kN por metro');
});

test('água pela metade: trecho seco acima e submerso abaixo', () => {
  const r = calcular({ agua: '1.5' });
  perto(r.parcelaAgua, 11.25);
  // Seco em cima 6,75 + peso dele sobre o trecho submerso 13,5 + submerso 3,75.
  perto(r.soloComAgua, 24);
  perto(r.comAgua, 35.25);
});

test('nível da água: zero iguala o caso seco; topo iguala o campo em branco; o total cresce com o nível', () => {
  perto(calcular({ agua: '0' }).comAgua, 27);
  perto(calcular({ agua: '3' }).comAgua, calcular().comAgua);
  perto(calcular({ altura: '2' }).agua, 2);
  let anterior = -1;
  for (let agua = 0; agua <= 3; agua += 0.25) {
    const total = calcular({ agua: String(agua) }).comAgua;
    assert.ok(total > anterior);
    anterior = total;
  }
});

test('a integral das tensões em profundidade confirma as fórmulas', () => {
  const r = calcular({ altura: '4.2', agua: '2.6', gama: '17', gamaSaturado: '19.5', atrito: '34', sobrecarga: '12' });
  const n = 20000; const dz = 4.2 / n; let seco = 0; let carro = 0; let molhado = 0;
  for (let i = 0; i < n; i += 1) {
    const z = (i + 0.5) * dz;
    const submerso = Math.max(0, z - 1.6);
    seco += r.ka * 17 * z * dz;
    carro += r.ka * (17 * z + 12) * dz;
    molhado += (r.ka * (17 * Math.min(z, 1.6) + (19.5 - 10) * submerso) + 10 * submerso) * dz;
  }
  assert.ok(Math.abs(seco - r.seco) < 1e-2);
  assert.ok(Math.abs(carro - r.comCarro) < 1e-2);
  assert.ok(Math.abs(molhado - r.comAgua) < 1e-2);
});

test('entrada inválida aponta o campo e explica o limite', () => {
  const casos = [
    ['altura', ''], ['altura', '-3'], ['altura', 'abc'], ['altura', '1e2'], ['altura', '0'], ['altura', '13'], ['altura', '1.000,5'],
    ['comprimento', '0'], ['comprimento', '501'], ['gama', '9'], ['gamaSaturado', '17'], ['gamaSaturado', '27'],
    ['atrito', '0'], ['atrito', '46'], ['sobrecarga', '101'], ['sobrecarga', ''], ['agua', '3,1'], ['agua', '-1'], ['agua', 'topo'],
  ];
  for (const [campo, valor] of casos) {
    assert.throws(() => calcular({ [campo]: valor }), (erro) => erro instanceof EntradaInvalida && erro.campo === campo && erro.message.length > 20, `${campo}=${valor}`);
  }
});

test('a página publica a calculadora antes do restante do guia, com os mesmos números do módulo', () => {
  const html = readFileSync(new URL('../conteudos/muro-de-arrimo-calculo/index.html', import.meta.url), 'utf8');
  const artigo = html.slice(html.indexOf('<article class="article-main">'));
  assert.equal(artigo.match(/<section id="([^"]+)"/)[1], 'calculadora');
  assert.match(html, /<script type="module" src="\/assets\/modelos\/muro-arrimo\.mjs"><\/script>/);
  const esperado = textos(calcular());
  const saidas = [...html.matchAll(/data-saida="([^"]+)">([^<]*)</g)];
  assert.equal(saidas.length, 9);
  for (const [, chave, texto] of saidas) assert.equal(texto, esperado[chave], chave);
  for (const [campo, valor] of Object.entries(padrao)) {
    assert.match(html, new RegExp(`<label for="muro-${campo}">`));
    assert.match(html, new RegExp(`<input id="muro-${campo}" name="${campo}"[^>]* value="${valor}"`));
  }
  // A conta resolvida continua no guia.
  assert.match(html, /Ea = 0,5 × 0,333 × 18 × 3² = 27,0 kN por metro de muro/);
  assert.match(html, /Empuxo total de 37,0 kN\/m/);
});

test('o cartão da Biblioteca é encontrado por "Muro de arrimo"', () => {
  const hub = readFileSync(new URL('../conteudos/index.html', import.meta.url), 'utf8');
  const cartao = hub.match(/<h3><a href="\/conteudos\/muro-de-arrimo-calculo\/">([^<]+)<\/a>/);
  assert.match(cartao[1], /^Muro de arrimo.*calculadora/);
});
