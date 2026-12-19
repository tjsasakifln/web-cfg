import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { cameFromVideo, composeBrief, matchTopic, whatsappMessage } from '../../assets/js/structural-residential.mjs';

const data = JSON.parse(fs.readFileSync('data/projects/structural-residential.v1.json', 'utf8'));
const topics = data.topics.map(t => ({ ...t, message: t.whatsapp }));
const find = (content, hash = '') => matchTopic(topics, `?utm_source=youtube&utm_campaign=longos&utm_content=${content}`, hash)?.id ?? null;

test('each video link reaches its own topic', () => {
  for (const [content, id] of [
    ['steel-frame-casa-por-dentro-longo', 'steel-frame'],
    ['laje-de-isopor-longo', 'laje-trelicada'],
    ['laje-isopor-short', 'laje-trelicada'],
    ['planta-de-casa-3-quartos-longo', 'casa-terrea'],
    ['casa-terrea-longo', 'casa-terrea'],
    ['sapata-ou-estaca-longo', 'fundacao'],
    ['predios-tortos-santos-longo', 'fundacao'],
    ['tirar-parede-apartamento-longo', 'parede'],
    ['muro-de-arrimo-em-declive-longo', 'muro-de-arrimo'],
    ['casa-container-reforco-isolamento-longo', 'casa-container'],
  ]) assert.equal(find(content), id, content);
});

test('unknown content keeps the general page and an anchor wins over the campaign', () => {
  assert.equal(find('medicao-de-obra-publica'), null);
  assert.equal(matchTopic(topics, '', ''), null);
  assert.equal(find('steel-frame', '#muro-de-arrimo'), 'muro-de-arrimo');
});

test('a hostile parameter never reaches the visible text or the message', () => {
  const search = '?utm_source=youtube&utm_content=' + encodeURIComponent('laje"><script>alert(1)</script>');
  assert.equal(matchTopic(topics, search).id, 'laje-trelicada');
  assert.doesNotMatch(composeBrief({ need: 'Projeto' }, search), /[<>"]/);
});

test('only YouTube traffic is told it came from a video', () => {
  const topic = topics[0];
  assert.equal(cameFromVideo('?utm_source=youtube'), true);
  assert.equal(cameFromVideo('?utm_source=google'), false);
  assert.match(whatsappMessage(topic, true), /Vi o vídeo de vocês sobre steel frame\./);
  assert.doesNotMatch(whatsappMessage(topic, false), /vídeo/);
});

test('the brief skips empty answers and stays within the server limit', () => {
  assert.equal(composeBrief({ need: 'Projeto estrutural novo', city: 'Joinville', uf: 'SC', area: '' }),
    'Necessidade: Projeto estrutural novo\nLocal da obra: Joinville/SC');
  assert.ok(composeBrief({ notes: 'x'.repeat(5000) }).length <= 2000);
});
