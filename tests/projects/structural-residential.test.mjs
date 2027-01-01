import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { estimateProject } from '../../assets/js/ready-project-services.mjs';
import { cameFromVideo, composeBrief, matchTopic, structuralPriceCents, whatsappMessage } from '../../assets/js/structural-residential.mjs';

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

test('every link published in the campaign document reaches its topic', () => {
  const doc = fs.readFileSync('docs/campaigns/2026-12-19-projeto-estrutural-residencial-youtube.md', 'utf8');
  const links = [...doc.matchAll(/`(https:\/\/confenge\.com\.br\/projeto-estrutural-residencial\/\?[^`]+)`/g)].map(m => new URL(m[1]));
  assert.equal(links.length, 18);
  for (let i = 0; i < links.length; i += 2) {
    const [description, pinned] = [links[i], links[i + 1]];
    assert.equal(description.hash, '');
    assert.equal(description.searchParams.get('utm_content'), pinned.searchParams.get('utm_content'));
    assert.equal(`#${matchTopic(topics, description.search)?.id}`, pinned.hash, description.href);
    assert.deepEqual([description, pinned].map(u => u.searchParams.get('utm_term')), ['descricao', 'comentario-fixado']);
  }
});

test('a compound name beats a shared word', () => {
  assert.equal(find('casa-terrea-steel-frame'), 'steel-frame');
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
  assert.match(whatsappMessage(null, true), /Vi um vídeo de vocês no YouTube\./);
  assert.match(whatsappMessage(topic, true, 'Quero uma segunda opinião.'), /steel frame\. Quero uma segunda opinião\.$/);
});

test('the brief skips empty answers and stays within the server limit', () => {
  assert.equal(composeBrief({ need: 'Projeto estrutural novo', city: 'Joinville', uf: 'SC', area: '', phase: '' }),
    'Necessidade: Projeto estrutural novo\nLocal da obra: Joinville/SC');
  assert.equal(composeBrief({ area: '150 m²' }), 'Área: 150 m²');
  assert.ok(composeBrief({ notes: 'x'.repeat(5000) }).length <= 2000);
});

test('the calculator repeats the checkout price for every area and deadline', () => {
  const { pricing } = JSON.parse(fs.readFileSync('data/projects-ready/service-offer.v1.json', 'utf8'));
  const { rateCents, minCents, caps, deadlineReferenceDays: referenceDays } = pricing.disciplines.find(d => d.id === 'estrutura');
  const own = { rateCents, minCents, caps, referenceDays, areaMin: pricing.areaMin, areaMax: pricing.areaMax };
  for (const areaM2 of [50, 99.99, 100, 100.01, 137.35, 150, 180, 200, 200.01, 333.33, 1000]) {
    for (let days = pricing.deadlineMin; days <= pricing.deadlineMax; days += 1) {
      const checkout = estimateProject(pricing, { areaM2, deadlineDays: days, disciplines: ['estrutura'] }).amountCents;
      assert.equal(structuralPriceCents(own, String(areaM2).replace('.', ','), days), checkout, `${areaM2} m² ${days}`);
    }
  }
  assert.equal(structuralPriceCents(own, '1.000', 90), structuralPriceCents(own, '1000,00', 90));
  assert.equal(structuralPriceCents(own, '1.000,00', 90), 836000);
  for (const area of ['', '49,99', '1000,01', '1.500', '1.00', '0.500', 'abc', '150 m²', '-80']) assert.equal(structuralPriceCents(own, area, 90), null, area);
});
