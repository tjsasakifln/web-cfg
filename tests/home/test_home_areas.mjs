/** Régua de áreas da home: arquivos, destinos e comportamento do palco (campanha 2026-12-29). */
import assert from "node:assert/strict";
import { existsSync, readFileSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
const read = (path) => readFileSync(join(ROOT, path), "utf8");
const html = read("index.html");
const script = read("assets/home-areas.js");
const manifest = JSON.parse(read("assets/areas/manifest.json"));
const attribute = (tag, name) => tag.match(new RegExp(`\\s${name}="([^"]*)"`))?.[1] ?? "";

// O palco entra depois do load: carregado antes, disputava a rede com o texto
// principal e levava o LCP simulado da home a 2.056 ms (31/12/2026).
assert.ok(!/<script\b[^>]*home-areas\.js/.test(html), "home-areas.js fora do carregamento inicial");
assert.match(html, /\sdata-late-script="\/assets\/home-areas\.js\?v=\d{8}"/, "home-areas.js declarado para depois do load");
const nav = read("assets/portal/public-nav.js");
assert.match(nav, /addEventListener\('load', loadExtras/, "complementos entram no load");
assert.equal(nav.match(/import\(/g).length, 2, "nenhum outro import antes do load");

const strip = html.match(/<ul class="areas__regua"[\s\S]*?<\/ul>/)?.[0] ?? "";
const links = [...strip.matchAll(/<a\b[^>]*>[\s\S]*?<\/a>/g)].map((match) => match[0]);
assert.equal(links.length, 18, "a régua mostra 18 áreas");
assert.deepEqual(manifest.imagens.map((item) => item.area), links.map((link) => attribute(link, "data-area")), "manifesto e régua na mesma ordem");
assert.equal(new Set(links.map((link) => attribute(link, "data-cta-id"))).size, 18, "um evento por área");

for (const link of links) {
  const area = attribute(link, "data-area");
  assert.equal(attribute(link, "data-cta-id"), `home-area-${area}`);
  assert.equal(attribute(link, "data-event-name"), "cta_click");
  assert.equal(attribute(link, "data-cta-position"), "hero_areas");
  assert.ok(attribute(link, "data-texto").length > 40 && attribute(link, "data-texto").length <= 110, `${area}: texto curto`);
  assert.ok(attribute(link, "data-alt").length > 20, `${area}: descrição da imagem`);
  const [path, hash] = attribute(link, "href").split("#");
  const page = join(ROOT, path, "index.html");
  assert.ok(existsSync(page), `${area}: destino ${path} existe`);
  if (hash) assert.ok(readFileSync(page, "utf8").includes(`id="${hash}"`), `${area}: âncora #${hash} existe`);
  for (const [size, limit] of [[1120, 170000], [720, 110000]]) {
    assert.ok(statSync(join(ROOT, `assets/areas/${area}-${size}.avif`)).size < limit, `${area}-${size}.avif dentro do limite`);
    assert.ok(existsSync(join(ROOT, `assets/areas/${area}-${size}.webp`)), `${area}-${size}.webp`);
  }
}

// A página de destino precisa falar da área que a miniatura promete.
for (const [path, terms] of [
  ["projetos/infraestrutura/index.html", ["pontes", "pavimenta", "bueiros", "sinalização", "aeroport"]],
  ["projetos/estruturas/index.html", ["madeira"]],
  ["inteligencia/index.html", ["medicamentos", "veículos", "uniformes", "qualquer setor"]],
]) {
  const text = read(path).toLocaleLowerCase("pt-BR");
  for (const term of terms) assert.ok(text.includes(term), `${path} trata de "${term}"`);
}

// Condições da exceção ao carrossel (design-system.json, performance_budget.carousel_exceptions).
const exception = JSON.parse(read("data/site/design-system.json")).performance_budget.carousel_exceptions;
assert.deepEqual(exception.map((item) => [item.route, item.component]), [["/", "data-areas"]], "só a home tem a exceção");
assert.match(html, /data-areas-alternar aria-label="Pausar/);
assert.match(html, /Imagens ilustrativas/);
for (const guard of [/prefers-reduced-motion:reduce/, /saveData/, /document\.hidden/, /IntersectionObserver/]) assert.match(script, guard);
assert.equal(/<video|webgl|lottie/i.test(html + script), false);
console.log("OK áreas da home: 18 áreas com destino, imagem e evento próprios");
