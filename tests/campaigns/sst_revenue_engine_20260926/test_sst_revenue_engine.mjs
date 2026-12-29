import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { parse } from "parse5";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../..");
const pagePath = path.join(root, "seguranca-trabalho-apoio-tecnico/index.html");
const page = fs.readFileSync(pagePath, "utf8");

function stripRawTextElements(html, tagName) {
  const lower = html.toLowerCase();
  const opening = `<${tagName}`;
  const closing = `</${tagName}`;
  let cursor = 0;
  let clean = "";
  while (cursor < html.length) {
    const openAt = lower.indexOf(opening, cursor);
    if (openAt < 0) return clean + html.slice(cursor);
    const openEnd = lower.indexOf(">", openAt + opening.length);
    if (openEnd < 0) return clean + html.slice(cursor, openAt);
    const closeAt = lower.indexOf(closing, openEnd + 1);
    if (closeAt < 0) return clean + html.slice(cursor, openAt);
    const closeEnd = lower.indexOf(">", closeAt + closing.length);
    if (closeEnd < 0) return clean + html.slice(cursor, openAt);
    clean += `${html.slice(cursor, openAt)} `;
    cursor = closeEnd + 1;
  }
  return clean;
}

function visibleText(html) {
  return stripRawTextElements(stripRawTextElements(html, "script"), "style")
    .replace(/<[^>]+>/g, " ")
    .replace(/&amp;/g, "&")
    .replace(/\s+/g, " ")
    .trim();
}

function anchorAttributes(html) {
  return [...html.matchAll(/<a\b([^>]*)>/gi)].map((match) => match[1]);
}

function attributeValue(attributes, name) {
  const match = attributes.match(new RegExp(`(?:^|\\s)${name}\\s*=\\s*(["'])(.*?)\\1`, "i"));
  return match?.[2];
}

function editorialUpdatedDate(html, type, label) {
  const walk = (node) => [node, ...(node.childNodes || []).flatMap(walk)];
  const hasAttribute = (node, name) => node.attrs?.some((attribute) => attribute.name === name);
  const attribute = (node, name) => node.attrs?.find((item) => item.name === name)?.value;
  const text = (node) => (node.childNodes || []).map((child) => child.nodeName === "#text" ? child.value : child.nodeName === "#comment" ? "" : text(child)).join("").trim();
  const isHidden = (node) => {
    const style = (attribute(node, "style") || "").toLowerCase().replace(/\/\*[\s\S]*?\*\//g, "");
    const declarations = new Map(style.split(";").map((declaration) => declaration.split(":").map((part) => part.trim())));
    return hasAttribute(node, "hidden")
      || attribute(node, "aria-hidden")?.trim().toLowerCase() === "true"
      || declarations.get("display")?.match(/^none(?:\s*!important)?$/)
      || declarations.get("visibility")?.match(/^hidden(?:\s*!important)?$/);
  };
  const visible = (node) => {
    for (let current = node; current; current = current.parentNode) {
      if (isHidden(current)) return false;
    }
    return true;
  };
  const revisions = walk(parse(html)).filter((node) => hasAttribute(node, "data-editorial-revision"));
  assert.equal(revisions.length, 1, `${label} needs exactly one visible editorial revision marker`);
  assert.ok(visible(revisions[0]), `${label} editorial revision marker must not be statically hidden`);
  const dates = walk(revisions[0]).filter((node) => node.tagName === "time" && hasAttribute(node, "datetime"));
  assert.equal(dates.length, 1, `${label} needs exactly one editorial revision date`);
  assert.ok(visible(dates[0]), `${label} editorial revision date must not be statically hidden`);
  const date = attribute(dates[0], "datetime");
  assert.ok(text(dates[0]), `${label} editorial revision date needs visible text`);
  assert.match(date, /^\d{4}-\d{2}-\d{2}$/, `${label} needs an ISO editorial source date`);
  const parsed = new Date(`${date}T00:00:00.000Z`);
  const roundTrip = Number.isNaN(parsed.getTime()) ? "" : parsed.toISOString().slice(0, 10);
  assert.equal(roundTrip, date, `${label} needs a calendar editorial source date`);
  assert.equal(jsonLdEntity(html, type, label).dateModified, date, `${label} schema must match its visible editorial revision`);
  return date;
}

function jsonLdEntity(html, expectedType, label) {
  const entities = [];
  const walk = (node) => [node, ...(node.childNodes || []).flatMap(walk)];
  for (const script of walk(parse(html)).filter((node) => node.tagName === "script")) {
    if (script.attrs.find((item) => item.name === "type")?.value.toLowerCase() !== "application/ld+json") continue;
    const document = JSON.parse(script.childNodes.map((node) => node.value || "").join(""));
    entities.push(document);
    if (Array.isArray(document?.["@graph"])) entities.push(...document["@graph"]);
  }
  const matches = entities.filter((entity) => {
    const types = Array.isArray(entity?.["@type"]) ? entity["@type"] : [entity?.["@type"]];
    return types.includes(expectedType);
  });
  assert.equal(matches.length, 1, `${label} needs exactly one ${expectedType} JSON-LD entity`);
  return matches[0];
}

test("JSON-LD extraction follows browser tag boundaries", () => {
  const entity = { "@type": "WebPage", dateModified: "2026-10-03" };
  const html = '<script type="application/ld+json">' + JSON.stringify(entity) + '</script >';
  assert.deepEqual(jsonLdEntity(html, "WebPage", "tolerated closing tag"), entity);
  const lookalike = '<scriptfoo type="application/ld+json">' + JSON.stringify(entity) + '</scriptfoo>';
  assert.deepEqual(jsonLdEntity(html + lookalike, "WebPage", "lookalike"), entity);
  assert.throws(() => jsonLdEntity(lookalike, "WebPage", "missing"), /exactly one/);
  assert.throws(() => jsonLdEntity(html + html, "WebPage", "duplicate"), /exactly one/);
});

function escapeRegex(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function assertSitemapLastmod(sitemap, url, date) {
  assert.match(
    sitemap,
    new RegExp(`<loc>${escapeRegex(url)}<\\/loc>\\s*<lastmod>${escapeRegex(date)}<\\/lastmod>`),
  );
}

test("the SST hub keeps its canonical authority inside the expanded route family", () => {
  const registry = JSON.parse(fs.readFileSync(path.join(root, "data/organic/public-family-registry.json"), "utf8"));
  const pageRows = (registry.families || registry.routes || registry.pages || []).filter((row) =>
    JSON.stringify(row).includes("/seguranca-trabalho-apoio-tecnico/"),
  );
  assert.equal(pageRows.length, 1);
  assert.match(page, /<link href="https:\/\/confenge\.com\.br\/seguranca-trabalho-apoio-tecnico\/" rel="canonical"\/>/);
  assert.doesNotMatch(page, /noindex/i);
});

test("problem first sections and remote boundary are visible", () => {
  const text = visibleText(page);
  for (const expected of [
    "Assessoria em segurança do trabalho: documentos prontos para a empresa",
    "execução documental remota",
    "O programa da obra precisa acompanhar as etapas executivas",
    "PGR, LTCAT e AET não são sinônimos",
    "fatores ergonômicos e psicossociais relacionados ao trabalho",
    "O eSocial recebe eventos, não o PGR em si",
    "ART quando aplicável ao serviço contratado",
  ]) {
    assert.ok(text.includes(expected), expected);
  }
  for (const id of ["escolher-servico", "pgr-obras", "escopo-remoto", "documentos-sst", "amostra-disponivel", "contato-sst"]) {
    assert.match(page, new RegExp(`id="${id}"`));
  }
});

test("contextual CTAs preserve route, journey and distinct topics", () => {
  const contextual = anchorAttributes(page).filter((attrs) => /data-journey="sst"/.test(attrs));
  assert.ok(contextual.length >= 10, contextual.length);
  const topics = new Set();
  const ids = new Set();
  for (const attrs of contextual) {
    const topic = attrs.match(/data-tema="([^"]+)"/)?.[1];
    const id = attrs.match(/data-cta-id="([^"]+)"/)?.[1];
    if (topic) topics.add(topic);
    if (id) {
      assert.ok(!ids.has(id), `duplicate CTA id: ${id}`);
      ids.add(id);
    }
  }
  assert.ok(topics.has("Revisão ou atualização do PGR ocupacional"));
  assert.ok(topics.has("PGR de canteiro NR 18"));
  assert.ok(topics.has("Organização remota da rotina documental de SST"));
  assert.ok(topics.has("Elaboração remota de PGR"));
  assert.match(page, /data-origem="\/seguranca-trabalho-apoio-tecnico\/"/);
});

test("the three direct fallback channels carry journey and topic into analytics", () => {
  const direct = anchorAttributes(page).filter((attrs) => /data-fallback-channel=/.test(attrs));
  assert.equal(direct.length, 3, direct.length);
  assert.deepEqual(new Set(direct.map((attrs) => attrs.match(/data-fallback-channel="([^"]+)"/)?.[1])), new Set(["whatsapp", "email", "phone"]));
  for (const attrs of direct) {
    assert.match(attrs, /data-journey="sst"/);
    assert.match(attrs, /data-tema="[^"]+"/);
    assert.match(attrs, /data-route-family="seguranca-trabalho-apoio-tecnico"/);
  }
  const nav = fs.readFileSync(path.join(root, "js/modules/nav.js"), "utf8");
  assert.match(nav, /const commercialTopic = el\.getAttribute\('data-tema'\)/);
  assert.match(nav, /track\('whatsapp_click',[\s\S]*?topic: commercialTopic/);
  assert.match(nav, /track\('email_click',[\s\S]*?topic: commercialTopic/);
  assert.match(nav, /classified\.kind === 'tel'[\s\S]*?topic: commercialTopic/);
});

function assertFirstContactPrivacy(html) {
  assert.doesNotMatch(html, /<form\b/i);
  assert.doesNotMatch(html, /type=["']file["']/i);
  const contact = html.match(/<section\b[^>]*id="contato-sst"[^>]*>[\s\S]*?<\/section>/i)?.[0] || "";
  const guidance = visibleText(contact).toLocaleLowerCase("pt-BR");
  assert.ok(guidance.includes("referências técnicas não sigilosas"));
  assert.match(guidance, /dados de trabalhadores, exames e materiais confidenciais[^.]*canal reservado/);
  const text = visibleText(html);
  assert.ok(text.includes("PCMSO, ASO, exames, diagnóstico, aptidão e nexo clínico"));
}

test("page separates ordinary references from reserved worker and health data", () => {
  assertFirstContactPrivacy(page);
});

test("first-contact privacy rejects lost guidance or an attachment channel", () => {
  for (const [old, replacement] of [
    ["Dados de trabalhadores, exames e materiais confidenciais", "Materiais comuns"],
    ["canal reservado adequado", "WhatsApp aberto"],
    ["Referências técnicas não sigilosas", "Todos os documentos"],
    ["</main>", '<form><input type="file"></form></main>'],
  ]) {
    assert.ok(page.includes(old), old);
    assert.throws(() => assertFirstContactPrivacy(page.replaceAll(old, replacement)), assert.AssertionError);
  }
});

test("regulatory overclaims remain rejected", () => {
  const text = visibleText(page);
  for (const forbidden of [
    /100% remoto/i,
    /sem visita em qualquer caso/i,
    /PGR (é )?enviado ao eSocial[.!]/i,
    /profissional habilitado ou método/i,
    /Insalubridade: depende de medição/i,
    /documentos existentes, vencidos/i,
    /garante conformidade/i,
    /elimina autuação/i,
  ]) {
    assert.doesNotMatch(text, forbidden);
  }
});

test("official credentials are verified while identifiers stay out of rendered surfaces", () => {
  const registry = JSON.parse(fs.readFileSync(path.join(root, "data/site/credential-registry.json"), "utf8"));
  const byId = new Map(registry.claims.map((claim) => [claim.id, claim]));
  const expectedPersonalCredentials = new Set([
    "person-civil-eesc-usp",
    "person-crea-active",
    "person-crea-sc",
    "person-rnp",
    "person-titles-civil-sst",
    "person-sst-engineer",
    "person-technical-link",
    "person-cptec-registration",
    "person-postgrad-valuations",
  ]);
  const classifiedPersonalCredentials = registry.claims
    .filter((claim) => claim.entity === "person" && claim.claim_category === "credential")
    .map((claim) => claim.id);
  assert.deepEqual(new Set(classifiedPersonalCredentials), expectedPersonalCredentials);
  for (const id of expectedPersonalCredentials) assert.equal(byId.get(id)?.status, "VERIFIED", id);
  assert.equal(byId.get("person-analyzed-volume")?.claim_category, "operational_history");
  assert.equal(byId.get("person-analyzed-volume")?.status, "SELF_ATTESTED");
  assert.equal(byId.get("service-art-nf")?.claim_category, "operational_rule");
  assert.equal(byId.get("service-art-nf")?.status, "SELF_ATTESTED");
  for (const id of ["person-crea-sc", "person-rnp"]) {
    assert.equal(byId.get(id)?.status, "VERIFIED", id);
    assert.deepEqual(byId.get(id)?.projection_surfaces, [], id);
  }
  assert.ok(visibleText(page).includes("Engenheiro Civil e Engenheiro de Segurança do Trabalho"));
  const specialist = fs.readFileSync(
    path.join(root, "especialista/tiago-jun-sasaki/index.html"),
    "utf8",
  );
  const specialistTitles = [...specialist.matchAll(/<title>([^<]+)<\/title>/gi)];
  assert.equal(specialistTitles.length, 1, "specialist needs exactly one search title");
  const specialistTitle = specialistTitles[0][1].trim();
  assert.ok(specialistTitle.length <= 65, "specialist search title must fit within 65 characters");
  assert.match(specialistTitle, /Tiago Jun Sasaki/i);
  assert.match(specialistTitle, /Engenheiro Civil e de Segurança do Trabalho/i);
  assert.match(specialist, /"jobTitle":"Engenheiro Civil e Engenheiro de Segurança do Trabalho"/);
  assert.match(specialist, /"knowsAbout":\[[^\]]*"Engenharia de Segurança do Trabalho"/);
  const specialistModified = editorialUpdatedDate(specialist, "ProfilePage", "specialist");
  assert.equal(jsonLdEntity(specialist, "ProfilePage", "specialist").dateModified, specialistModified);
  const confidence = fs.readFileSync(path.join(root, "confianca/index.html"), "utf8");
  const confidenceModified = editorialUpdatedDate(confidence, "WebPage", "confidence page");
  assert.equal(jsonLdEntity(confidence, "WebPage", "confidence page").dateModified, confidenceModified);
  const sitemap = fs.readFileSync(path.join(root, "sitemap.xml"), "utf8");
  assertSitemapLastmod(sitemap, "https://confenge.com.br/especialista/tiago-jun-sasaki/", specialistModified);
  assertSitemapLastmod(sitemap, "https://confenge.com.br/confianca/", confidenceModified);
});

test("institutional dates use the visible page revision, not the brand update", () => {
  const specialist = fs.readFileSync(path.join(root, "especialista/tiago-jun-sasaki/index.html"), "utf8");
  const date = "2026-10-03";
  const surface = `"dateModified":"${date}"`;
  const revision = '<p class="t-caption" data-editorial-revision>';
  assert.ok(specialist.includes(surface));
  assert.ok(specialist.includes(revision));
  assert.equal(editorialUpdatedDate(specialist, "ProfilePage", "specialist"), date);
  assert.throws(() => editorialUpdatedDate(specialist.replace(revision, '<p class="t-caption">'), "ProfilePage", "specialist"), assert.AssertionError);
  assert.throws(() => editorialUpdatedDate(specialist.replace('</main>', `${revision}<time datetime="${date}">3 de outubro de 2026</time>.</p></main>`), "ProfilePage", "specialist"), assert.AssertionError);
  assert.throws(() => editorialUpdatedDate(specialist.replace(`datetime="${date}"`, 'datetime="03-10-2026"'), "ProfilePage", "specialist"), assert.AssertionError);
  for (const hidden of ["hidden", 'aria-hidden="true"', 'style="display: none"', 'style="visibility:hidden"']) {
    assert.throws(() => editorialUpdatedDate(specialist.replace(revision, `<p class="t-caption" data-editorial-revision ${hidden}>`), "ProfilePage", "specialist"), assert.AssertionError);
  }
  assert.throws(() => editorialUpdatedDate(specialist.replace(`<time datetime="${date}">`, `<time hidden datetime="${date}">`), "ProfilePage", "specialist"), assert.AssertionError);
  assert.throws(() => editorialUpdatedDate(specialist.replace(revision, `<div aria-hidden="true">${revision}`).replace("</main>", "</div></main>"), "ProfilePage", "specialist"), assert.AssertionError);
  assert.throws(() => editorialUpdatedDate(specialist.replace(">3 de outubro de 2026<", "><"), "ProfilePage", "specialist"), assert.AssertionError);
  assert.throws(() => editorialUpdatedDate(specialist.replace(">3 de outubro de 2026<", "><!--3 de outubro de 2026--><"), "ProfilePage", "specialist"), assert.AssertionError);
  for (const invalidDate of ["2026-02-30", "2026-13-01"]) {
    assert.throws(() => editorialUpdatedDate(specialist.replaceAll(date, invalidDate), "ProfilePage", "specialist"), assert.AssertionError);
  }
  assert.throws(() => editorialUpdatedDate(specialist.replace(surface, '"historicalDate":"1900-01-01"'), "ProfilePage", "specialist"), assert.AssertionError);
  assert.throws(() => editorialUpdatedDate(specialist.replace(surface, '"dateModified":"1900-01-01"'), "ProfilePage", "specialist"), assert.AssertionError);
  const sitemap = fs.readFileSync(path.join(root, "sitemap.xml"), "utf8");
  const specialistLastmod = new RegExp(`(<loc>https://confenge\\.com\\.br/especialista/tiago-jun-sasaki/<\\/loc>\\s*<lastmod>)${date}`);
  assert.throws(() => assertSitemapLastmod(sitemap.replace(specialistLastmod, "$11900-01-01"), "https://confenge.com.br/especialista/tiago-jun-sasaki/", date), assert.AssertionError);
});

test("campaign closes complete family coverage without claiming commercial result", () => {
  const matrix = JSON.parse(
    fs.readFileSync(
      path.join(root, "docs/campaigns/sst-revenue-engine-20260926/evidence/coverage-matrix.json"),
      "utf8",
    ),
  );
  const gaps = JSON.parse(
    fs.readFileSync(
      path.join(root, "docs/campaigns/sst-revenue-engine-20260926/evidence/prior-gap-closure.json"),
      "utf8",
    ),
  );
  const intentContract = JSON.parse(
    fs.readFileSync(path.join(root, "data/corporate/intent-family-matrix.v1.json"), "utf8"),
  );
  assert.equal(matrix.family_count, 13);
  assert.equal(matrix.rows.length, 13);
  assert.equal(new Set(matrix.rows.map((row) => row.intent_family)).size, 13);
  // This evidence is a dated SST campaign snapshot (2026-09-26), not a
  // promise that every family added to the living corporate contract is SST
  // coverage. Later campaigns declare their own service families.
  const laterCampaigns = new Map([
    ["market_intelligence_research", 6],
    ["engineering_software_custom_development", 1],
  ]);
  const sstCampaignFamilies = intentContract.intent_families.filter(
    (row) => !laterCampaigns.has(row.canonical_service_family),
  );
  assert.equal(sstCampaignFamilies.length, 13);
  for (const [serviceFamily, count] of laterCampaigns) {
    const intents = intentContract.intent_families.filter((row) => row.canonical_service_family === serviceFamily);
    assert.equal(intents.length, count, serviceFamily);
    assert.ok(intents.every((row) => !matrix.rows.some((covered) => covered.intent_family === row.intent_family)));
  }
  const expected = new Map(
    sstCampaignFamilies.map((row) => [row.intent_family, row]),
  );
  assert.deepEqual(
    [...matrix.rows.map((row) => row.intent_family)].sort(),
    [...expected.keys()].sort(),
  );
  for (const row of matrix.rows) {
    assert.equal(row.owner, expected.get(row.intent_family).canonical_service_family, row.intent_family);
    assert.equal(row.terminal_action, expected.get(row.intent_family).terminal_action, row.intent_family);
  }
  const sst = matrix.rows.find((row) => row.intent_family === "organizar_sst");
  assert.equal(sst.canonical_route, "/seguranca-trabalho-apoio-tecnico/");
  assert.equal(sst.indexability, "index,follow");
  assert.equal(matrix.explicit_checks.quantitativos, "covered in orcar_planejar_decidir");
  assert.equal(matrix.explicit_checks.sinapi, "reference content remains under cost planning, not SST");
  assert.equal(gaps.gaps.find((gap) => gap.id === "G03")?.state, "PENDING_HUMAN");
  assert.equal(gaps.gaps.find((gap) => gap.id === "COMMERCIAL_RESULT")?.state, "NOT_YET_MEASURED");
});
