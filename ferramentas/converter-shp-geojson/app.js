import { parseShapefileZip } from './read-zip.mjs';
import { createDemoZip } from './demo.mjs';
import { normalizeLayers } from './projecao.mjs';
import { createToolMetrics } from '/assets/js/aec-tool-metrics.mjs';
import { exportToolResult } from '/assets/js/tool-credits.mjs';

const MAX_BYTES = 25 * 1024 * 1024;
const $ = (selector) => document.querySelector(selector);
const input = $('#arquivo'), openButton = $('#abrir-zip'), status = $('#status'), result = $('#resultado');
const simplifyInput = $('#simplificar'), simplifyValue = $('#simplificar-valor'), simplifyButton = $('#aplicar-simplificacao');
const metrics = createToolMetrics('converter-shp-geojson');
let currentResult = null, converting = false;
let simplifySequence = 0;

function setStatus(message, mode = '') { status.textContent = message; status.dataset.mode = mode; }

function saveLayer(layer, content) {
  const url = URL.createObjectURL(content), link = document.createElement('a');
  link.href = url; link.download = `${layer.name}.geojson`; link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

async function download(layer, prepared) {
  const content = new Blob([JSON.stringify(layer, null, 2)], { type: 'application/geo+json;charset=utf-8' });
  if (prepared.demo) { saveLayer(layer, content); prepared.attempt.finish('exported'); return; }
  await exportToolResult({ toolId: 'converter-shp-geojson', format: 'geojson', content, requireEntitlement: true,
    deliver() { saveLayer(layer, content); prepared.attempt.finish('exported'); },
  });
}

function formatFeatureCount(count) {
  return `${count} ${count === 1 ? 'feição' : 'feições'}`;
}

function simplifyWithMapshaper(layer, keep) {
  return new Promise((resolve, reject) => {
    const worker = new Worker('./mapshaper-worker.js');
    const id = ++simplifySequence;
    const done = () => worker.terminate();
    worker.onmessage = ({ data }) => {
      if (data?.id !== id) return;
      done();
      if (!data.ok) reject(new Error(data.error));
      else resolve(data.geojson);
    };
    worker.onerror = (event) => { done(); reject(new Error(event.message || 'Não foi possível iniciar a simplificação local.')); };
    worker.postMessage({ id, keep, geojson: layer });
  });
}

async function applySimplification() {
  const prepared = currentResult;
  if (!prepared || converting) return;
  simplifyButton.disabled = true;
  try {
    const keep = Number(simplifyInput.value);
    setStatus('Simplificando localmente e verificando a geometria…');
    const layers = await Promise.all(prepared.layers.map(async (layer) => {
      const simplified = await simplifyWithMapshaper(layer, keep);
      const [normalized] = normalizeLayers({ ...simplified, fileName: layer.name });
      return normalized;
    }));
    if (currentResult !== prepared) return;
    prepared.layers = layers;
    showResult(layers, prepared.projection, prepared.demo, prepared.attempt);
    prepared.attempt.finish('edited');
    setStatus(`Simplificação concluída: mantidos ${keep}% dos vértices removíveis.`, 'ok');
  } catch (error) {
    if (currentResult === prepared) setStatus(error.message || 'Não foi possível simplificar a camada.', 'error');
  } finally { simplifyButton.disabled = false; }
}

function showResult(layers, projection, demo, attempt) {
  const prepared = currentResult && currentResult.attempt === attempt ? currentResult : { layers, demo, attempt, projection };
  prepared.layers = layers; prepared.projection = projection; currentResult = prepared;
  const features = layers.reduce((count, layer) => count + layer.features.length, 0);
  $('#resumo').textContent = `${formatFeatureCount(features)} em ${layers.length} camada${layers.length === 1 ? '' : 's'}. Origem reconhecida: ${projection.label}, coordenadas ${projection.kind}.${demo ? ' Este é o exemplo da ferramenta.' : ''}`;
  const list = $('#camadas');
  list.replaceChildren(...layers.map((layer) => {
    const item = document.createElement('li'), button = document.createElement('button');
    button.type = 'button'; button.className = 'button button-secondary'; button.textContent = demo ? 'Baixar GeoJSON de exemplo' : `Baixar ${layer.name}.geojson`;
    button.addEventListener('click', () => download(layer, prepared).catch((error) => {
      if (currentResult === prepared) setStatus(error.message || 'Não foi possível preparar a exportação.', 'error');
    }));
    item.append(`${layer.name} · ${formatFeatureCount(layer.features.length)} `, button); return item;
  }));
  result.hidden = false;
}

async function convert(file, source) {
  if (converting) return;
  converting = true; openButton.disabled = true; $('#exemplo').disabled = true; result.hidden = true; currentResult = null;
  let attempt;
  try {
    if (!file || !/\.zip$/i.test(file.name)) throw new Error('Escolha um arquivo ZIP com .shp, .shx, .dbf e .prj.');
    if (file.size <= 0 || file.size > MAX_BYTES) throw new Error('Este piloto aceita ZIPs de até 25 MiB.');
    attempt = metrics.start('shp', source, file.size);
    const dataset = await parseShapefileZip(await file.arrayBuffer());
    setStatus('Convertendo localmente…');
    const layers = normalizeLayers(dataset.layer);
    const projection = dataset.projection;
    showResult(layers, projection, source === 'example', attempt); setStatus('Conversão concluída. O arquivo foi processado somente neste navegador.', 'ok'); attempt.finish('ready');
  } catch (error) {
    setStatus(error.message || 'Não foi possível converter o arquivo.', 'error'); attempt?.finish('failed');
  } finally { converting = false; openButton.disabled = false; $('#exemplo').disabled = false; }
}

openButton.addEventListener('click', () => input.click());
input.addEventListener('change', () => {
  const file = input.files[0];
  input.value = '';
  if (file) void convert(file, 'file');
});
$('#exemplo').addEventListener('click', () => {
  const zip = createDemoZip(), file = new File([zip], 'exemplo-shp.zip', { type: 'application/zip' });
  convert(file, 'example');
});
simplifyInput.addEventListener('input', () => { simplifyValue.value = `${simplifyInput.value}%`; simplifyValue.textContent = `${simplifyInput.value}%`; });
simplifyButton.addEventListener('click', () => { void applySimplification(); });
