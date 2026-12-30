import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../..");
const routes = [
  ["/seguranca-trabalho-apoio-tecnico/", "seguranca-trabalho-apoio-tecnico/index.html"],
  ["/elaboracao-pgr/", "elaboracao-pgr/index.html"],
  ["/revisao-atualizacao-pgr/", "revisao-atualizacao-pgr/index.html"],
  ["/pgr-documentacao-sst-obras/", "pgr-documentacao-sst-obras/index.html"],
  ["/terceirizacao-documentacao-sst/", "terceirizacao-documentacao-sst/index.html"],
];
const read = (relative) => fs.readFileSync(path.join(root, relative), "utf8");
const pages = new Map(routes.map(([route, file]) => [route, read(file)]));
const visible = (html) => html.replace(/<script\b[^>]*>[\s\S]*?<\/script\b[^>]*>/gi, " ").replace(/<style\b[^>]*>[\s\S]*?<\/style\b[^>]*>/gi, " ").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
const revision = (route) => route === "/terceirizacao-documentacao-sst/"
  ? ["2026-12-06", "6 de dezembro de 2026"]
  : route === "/revisao-atualizacao-pgr/"
    ? ["2026-09-26", "26 de setembro de 2026"]
    : ["2026-12-28", "28 de dezembro de 2026"];

test("visible-copy checks ignore browser-tolerated script and style closing tags", () => {
  const html = '<p>Oferta publicada</p><script>visita talvez necessária</script\t\n bar><style>.fake{content:"diagnóstico"}</style trailing>';
  assert.equal(visible(html), "Oferta publicada");
});

function commercialViolations(html) {
  const text = visible(html);
  const bad = [];
  for (const [id, expression] of [
    ["visit_maybe", /talvez (?:seja )?necess[aá]ria? (?:uma )?(?:visita|vistoria)/i],
    ["visit_in_scope", /(?:visita|vistoria|medi[cç][aã]o) (?:poder[aá]|pode|vai) (?:entrar|fazer parte) (?:da|do|no) (?:oferta|escopo|proposta)/i],
    ["diagnosis_product", /(?:entrega|produto) (?:principal|inicial)[^.!]{0,80}(?:diagn[oó]stico|encaminhamento)/i],
    ["paid_diagnosis", /(?:contrat(?:ar|e)|compre|pague|pre[cç]o|R\$)[^.!]{0,80}\bdiagn[oó]stico\b|\bdiagn[oó]stico\b[^.!]{0,80}(?:por R\$|com pre[cç]o|como produto|como entrega)/i],
    ["generic_agency", /solu[cç][oõ]es (?:personalizadas|sob medida)|excel[eê]ncia|parceiro estrat[eé]gico|potencialize/i],
    ["absolute_remote", /100% remoto|qualquer (?:laudo|documento) a dist[aâ]ncia/i],
    ["internal_journey", /\bjornada\b/i],
  ]) if (expression.test(text)) bad.push(id);
  if (/[—–]/.test(text)) bad.push("dash");
  return bad;
}

test("five distinct routes are indexable, canonical and registered", () => {
  const registry = JSON.parse(read("data/organic/public-family-registry.json"));
  const registered = registry.families.flatMap((row) => row.match?.routes || []);
  for (const [route] of routes) assert.equal(registered.filter((item) => item === route).length, 1, route);
  const sitemap = read("sitemap.xml");
  for (const [route, html] of pages) {
    assert.match(html, new RegExp(`<link href="https:\\/\\/confenge\\.com\\.br${route.replaceAll("/", "\\/")}" rel="canonical"\\/>`));
    assert.doesNotMatch(html, /noindex/i);
    const escapedRoute = `https://confenge.com.br${route}`.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    const [reviewed] = revision(route);
    assert.match(sitemap, new RegExp(`<loc>${escapedRoute}<\\/loc>\\s*<lastmod>${reviewed}<\\/lastmod>`), route);
    const graph = JSON.parse(html.match(/<script type="application\/ld\+json">(.*?)<\/script>/s)[1]);
    assert.equal(graph["@graph"].find((node) => node["@type"] === "WebPage").dateModified, reviewed, route);
  }
  assert.equal(new Set([...pages.values()].map((html) => html.match(/<h1[^>]*>(.*?)<\/h1>/s)?.[1])).size, 5);
});

test("each route sells a concrete remote result and a specific next step", () => {
  const requirements = new Map([
    ["/seguranca-trabalho-apoio-tecnico/", ["execução documental remota", "Resolver minha documentação de SST"]],
    ["/elaboracao-pgr/", ["Inventário de Riscos", "Plano de Ação", "Solicitar elaboração do PGR"]],
    ["/revisao-atualizacao-pgr/", ["versão revisada", "Solicitar revisão do PGR"]],
    ["/pgr-documentacao-sst-obras/", ["etapas da obra", "Organizar a documentação de SST da obra"]],
    ["/terceirizacao-documentacao-sst/", ["braço técnico externo", "Passar a documentação de SST para a CONFENGE"]],
  ]);
  for (const [route, expected] of requirements) {
    const text = visible(pages.get(route));
    for (const phrase of expected) assert.ok(text.includes(phrase), `${route}: ${phrase}`);
    assert.ok(text.includes("Engenheiro Civil e Engenheiro de Segurança do Trabalho"), route);
    assert.ok(text.includes("ART quando aplicável"), route);
    assert.ok(text.includes("nota fiscal"), route);
  }
});

test("PGR review asks for context before asking for the document", () => {
  const review = pages.get("/revisao-atualizacao-pgr/");
  assert.match(review, /<h1\b[^>]*>Revisão e atualização do PGR<\/h1>/);
  assert.match(review, /<a\b[^>]*data-cta-id="pgr-review-cta"[^>]*href="#contato-revisao"[^>]*>Solicitar revisão do PGR/);
  const contact = review.match(/<section\b[^>]*id="contato-revisao"[\s\S]*?<\/section>/)?.[0] || "";
  assert.match(contact, /Explique o que mudou desde a última versão/);
  assert.match(contact, /data-cta-id="pgr-review-contact-whatsapp"[^>]*href="https:\/\/wa\.me\/[^>]*>Falar sobre a revisão pelo WhatsApp<\/a>/);
  // 2026-12-30: the hiring page receives the file. The contact form still asks
  // only for context, without worker data.
  assert.match(visible(review), /Para contratar agora, envie o PGR pela página de contratação\. Para pedir proposta, conte só o contexto\./);
  assert.match(visible(review), /Por este formulário, conte só o contexto, sem dado de trabalhador\./);
  assert.match(review, /href="\/contratar\/revisao-do-pgr-da-obra\/"/);
  assert.doesNotMatch(visible(review), /Enviar meu PGR para revisão/);
  assert.doesNotMatch(review, /Envie seu PGR existente para revisão/);
});

test("the document queue helps visitors sort work and connects to the APR example", () => {
  const offer = pages.get("/terceirizacao-documentacao-sst/");
  const queue = offer.match(/<section\b[^>]*id="fila-documental"[^>]*>[\s\S]*?<\/section>/)?.[0] || "";
  assert.ok(queue && offer.indexOf(queue) < offer.indexOf('aria-labelledby="escopo-title"'));
  for (const choice of ["Conferir a versão existente", "Separar para revisão", "Levantar o que falta"]) {
    assert.ok(visible(queue).includes(choice), choice);
  }
  assert.match(queue, /<a href="\/conteudos\/apr-analise-preliminar-de-risco\/#modelo">/);
  assert.doesNotMatch(queue, /data-cta-id|<form\b|<button\b/);
  assert.match(offer, /O que enviar no primeiro contato\?/);

  const guide = read("conteudos/apr-analise-preliminar-de-risco/index.html");
  assert.match(guide, /<section id="modelo">/);
  assert.match(guide, /<a href="\/terceirizacao-documentacao-sst\/#fila-documental">/);
  assert.match(guide, /data-commercial-bridge="pgr-documentacao-sst-obras"/);
  const graph = JSON.parse(guide.match(/<script type="application\/ld\+json">(.*?)<\/script>/s)[1]);
  const article = graph["@graph"].find((node) => node["@type"] === "Article");
  assert.equal(article.datePublished, "2026-12-05");
  assert.equal(article.dateModified, "2026-12-06");
  assert.equal(article.citation.length, 4);
  const edge = guide.match(/<tr><th[^>]*>Trabalho junto à borda<\/th>[\s\S]*?<\/tr>/)?.[0] || "";
  assert.match(visible(edge), /proteção coletiva de borda prevista em projeto.*proteção individual complementar/);
  for (const href of article.citation) {
    assert.equal(new URL(href).origin, "https://www.gov.br");
    assert.ok(guide.includes(`href="${href}"`), href);
  }
});

test("published copy excludes field work from the remote offer without overpromising", () => {
  const outsourcing = pages.get("/terceirizacao-documentacao-sst/");
  assert.match(outsourcing, /class="svc-open__lead">A CONFENGE é o braço técnico externo que organiza, elabora e revisa remotamente/);
  for (const [route, html] of pages) {
    assert.deepEqual(commercialViolations(html), [], route);
    const text = visible(html);
    assert.match(text, /atividade presencial[^.]{0,160}fora|fora (?:deste|do) escopo remoto/i, route);
    assert.match(text, /evid[eê]ncias|informa[cç][oõ]es|registros|documentos/i, route);
  }
  assert.deepEqual(commercialViolations(pages.get("/elaboracao-pgr/").replace("fica fora deste escopo remoto", "talvez seja necessária uma visita")), ["visit_maybe"]);
  assert.ok(commercialViolations(pages.get("/elaboracao-pgr/").replace("PGR elaborado", "produto principal: diagnóstico")).includes("diagnosis_product"));
  assert.ok(commercialViolations(pages.get("/elaboracao-pgr/").replace("PGR elaborado", "contrate o diagnóstico por R$ 599")).includes("paid_diagnosis"));
});

test("CTAs carry contextual analytics and safe first-contact copy", () => {
  const expectedIds = ["sst-hub-cta", "pgr-cta", "pgr-review-cta", "sst-obra-cta", "sst-outsourcing-cta"];
  for (const [index, [route]] of routes.entries()) {
    const html = pages.get(route);
    assert.ok(html.includes(`data-cta-id="${expectedIds[index]}"`), route);
    assert.match(html, /href="https:\/\/wa\.me\/5548988344559\?text=[^"]+"/i, route);
    assert.match(html, /data-journey="sst"/, route);
    assert.match(html, /data-tema="[^"]+"/, route);
    assert.match(html, /Comece descrevendo o caso|primeiro contato[^.]{0,120}(?:sem arquivo|não envie arquivo)/i, route);
    assert.doesNotMatch(html, /type=["']file["']/i, route);
  }
});

test("shell and hero CTAs are declared SST clicks with unique identities", () => {
  const shellIds = new Map([
    ["/seguranca-trabalho-apoio-tecnico/", ["sst-hub-header", "sst-hub-mobile"]],
    ["/elaboracao-pgr/", ["pgr-header", "pgr-mobile"]],
    ["/revisao-atualizacao-pgr/", ["pgr-review-header", "pgr-review-mobile"]],
    ["/pgr-documentacao-sst-obras/", ["sst-obra-header", "sst-obra-mobile"]],
    ["/terceirizacao-documentacao-sst/", ["sst-outsourcing-header", "sst-outsourcing-mobile"]],
  ]);
  const allIds = [];
  for (const [route, expectedIds] of shellIds) {
    const html = pages.get(route);
    for (const id of expectedIds) {
      const anchor = html.match(new RegExp(`<a\\b[^>]*data-cta-id="${id}"[^>]*>`))?.[0] || "";
      assert.match(anchor, /data-event-name="cta_click"/, `${route}: ${id}`);
      assert.match(anchor, /data-journey="sst"/, `${route}: ${id}`);
      assert.match(anchor, /data-tema="[^"]+"/, `${route}: ${id}`);
      allIds.push(id);
    }
  }
  assert.equal(new Set(allIds).size, allIds.length, "header and mobile IDs stay unique");

  const hubHero = pages.get("/seguranca-trabalho-apoio-tecnico/")
    .match(/<a\b[^>]*data-cta-id="sst-hub-cta"[^>]*>/)?.[0] || "";
  assert.match(hubHero, /data-event-name="cta_click"/);
  assert.match(hubHero, /data-journey="sst"/);
  assert.match(hubHero, /data-tema="Execução documental remota de SST"/);

  const browserTracker = read("js/modules/nav.js");
  assert.match(browserTracker, /if \(sstContext\(el\).*isDeclaredCta[\s\S]{0,160}trackSstCta\(el, classified, withCta\)/);
  assert.match(browserTracker, /track\('sst_cta_click', props\)/);
});

test("metadata, JSON-LD and breadcrumbs are valid on every page", () => {
  for (const [route, html] of pages) {
    assert.match(html, /<meta content="[^"]{80,}" name="description"\/>/, route);
    assert.match(html, /property="og:title"/, route);
    assert.match(html, /property="og:description"/, route);
    const [reviewed, label] = revision(route);
    assert.ok(html.includes(`<time datetime="${reviewed}">${label}</time>`), route);
    assert.match(html, /aria-label="Navegação estrutural"/, route);
    const blocks = [...html.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)];
    assert.ok(blocks.length >= 1, route);
    for (const block of blocks) assert.doesNotThrow(() => JSON.parse(block[1]), route);
    assert.ok(blocks.some((block) => block[1].includes("BreadcrumbList") && block[1].includes("Service")), route);
  }
});

test("the demonstrative table remains keyboard accessible on narrow screens", () => {
  const hub = pages.get("/seguranca-trabalho-apoio-tecnico/");
  const wrapper = hub.match(/<div\b[^>]*class="table-wrap"[^>]*>/)?.[0] || "";
  assert.match(wrapper, /tabindex="0"/);
  assert.match(wrapper, /role="region"/);
  assert.match(wrapper, /aria-label="[^"]+"/);
});

function assertDirectorySstProjection(services) {
  assert.doesNotMatch(services, /Apoio técnico de segurança do trabalho/);
  const blocks = [...services.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)]
    .map((match) => JSON.parse(match[1]));
  const entries = blocks.flatMap((block) => block["@graph"] || [block])
    .flatMap((node) => node["@type"] === "ItemList" ? node.itemListElement || [] : node.mainEntity?.itemListElement || []);
  const sst = entries.filter((entry) => entry.url === "https://confenge.com.br/seguranca-trabalho-apoio-tecnico/");
  assert.equal(sst.length, 1);
  const serviceRow = services.match(/<article\b[^>]*id="servico-diagnostico"[\s\S]*?<\/article>/)?.[0] || "";
  const primaryLinks = [...serviceRow.matchAll(/<a\b(?=[^>]*data-hub-link="servicos-sst-landing")(?=[^>]*href="\/seguranca-trabalho-apoio-tecnico\/")[^>]*>([\s\S]*?)<\/a>/g)];
  assert.equal(primaryLinks.length, 1, "the SST directory card owns one scoped primary link");
  const primaryLabel = visible(primaryLinks[0][1]);
  assert.match(primaryLabel, /documentação/i);
  assert.match(primaryLabel, /SST|segurança do trabalho/i);
  assert.match(sst[0].name, /SST|segurança do trabalho/i);
}

test("the service directory projects its actual SST entry consistently into JSON-LD", () => {
  assertDirectorySstProjection(read("servicos/index.html"));
});

test("SST directory projection rejects missing or invented structured entries", () => {
  const services = read("servicos/index.html");
  for (const [old, replacement] of [
    ['"name":"Segurança do trabalho"', '"name":"Medicina ocupacional"'],
    ['"url":"https://confenge.com.br/seguranca-trabalho-apoio-tecnico/"', '"url":"https://confenge.com.br/x/"'],
  ]) {
    assert.ok(services.includes(old));
    assert.throws(() => assertDirectorySstProjection(services.replaceAll(old, replacement)), assert.AssertionError);
  }
  const primary = services.match(/<a\b(?=[^>]*data-hub-link="servicos-sst-landing")(?=[^>]*href="\/seguranca-trabalho-apoio-tecnico\/")[^>]*>[\s\S]*?<\/a>/)?.[0] || "";
  assert.ok(primary, "fixture has the scoped SST directory link");
  const decoy = '<a class="text-link" href="/seguranca-trabalho-apoio-tecnico/">Segurança do trabalho</a>';
  assert.throws(
    () => assertDirectorySstProjection(services.replace(primary, decoy)),
    assert.AssertionError,
    "an unrelated same-href link cannot replace the SST directory card",
  );
});

test("portfolio is exhaustive about remote, conditional and excluded work", () => {
  const portfolio = JSON.parse(read("data/commercial/sst-remote-portfolio.v1.json"));
  assert.equal(portfolio.contract, "CONFENGE_SST_REMOTE_PORTFOLIO/1.0.0");
  for (const key of ["REMOTO_COMERCIALIZAVEL", "REMOTO_CONDICIONAL", "NAO_OFERTAR_NESTA_VERTICAL"]) assert.ok(portfolio.classes[key]);
  assert.equal(portfolio.commercial_routes.length, 5);
  const excluded = JSON.stringify(portfolio.classes.NAO_OFERTAR_NESTA_VERTICAL);
  for (const item of ["ASO", "PCMSO", "dosimetria", "medição de calor", "inspeção física de canteiro"]) assert.ok(excluded.includes(item), item);
});

test("the release artifact allowlist packages every SST purchase route", () => {
  const publicArtifact = read("scripts/pseo/public_artifact.py");
  for (const [, file] of routes) {
    const topLevel = file.split("/")[0];
    assert.match(publicArtifact, new RegExp(`"${topLevel}"`), topLevel);
  }
});
