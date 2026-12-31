import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

import {
  evaluateProofGate,
  labelIntegrityProblems,
  loadAuditConfig,
  loadCanonicalRegistry,
  readPublicPages,
  unregisteredClientClaimProblems,
} from "../../scripts/commercial/real_proof_registry.mjs";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const config = loadAuditConfig(root);
const registry = loadCanonicalRegistry(root);
const pages = readPublicPages(root, config);
const explicitLabelPattern = config.synthetic_surfaces.explicit_label_pattern;

const canonical = spawnSync("python3", ["scripts/site/permissioned_proof.py"], {
  cwd: root,
  encoding: "utf8",
});
assert.equal(canonical.status, 0, `${canonical.stdout}\n${canonical.stderr}`);
assert.equal(config.canonical_proof.registry, "data/site/permissioned-proof-registry.json");
assert.equal(config.canonical_proof.records_pointer, "/records");
assert.equal(config.canonical_proof.other_editable_proof_record_registries, "FORBIDDEN");
assert.equal(Object.hasOwn(config, "entries"), false, "audit manifest must not duplicate proof records");
assert.ok(pages.size >= config.public_scan_scope.minimum_pages_expected, `public page floor: ${pages.size}`);

const liveProblems = evaluateProofGate({ config, registry, pages });
assert.deepEqual(liveProblems, [], liveProblems.join("\n"));

const modelPages = config.synthetic_surfaces.model_pages;
for (const rel of modelPages) {
  const html = pages.get(rel);
  assert.deepEqual(labelIntegrityProblems(html, "model", explicitLabelPattern), [], rel);
  assert.ok(
    labelIntegrityProblems(html.replace(/<title>[\s\S]*?<\/title>/i, "<title>Modelo</title>"), "model", explicitLabelPattern).includes(
      "title_label_absent",
    ),
    rel,
  );
  assert.ok(
    labelIntegrityProblems(html.replace(/<h1\b[^>]*>[\s\S]*?<\/h1>/i, "<h1>Modelo</h1>"), "model", explicitLabelPattern).includes(
      "h1_label_absent",
    ),
    rel,
  );
  assert.ok(
    labelIntegrityProblems(
      html.replace(/\sdata-permission-class=["']demonstrativo["']/i, ""),
      "model",
      explicitLabelPattern,
    ).includes("card_label_absent"),
    rel,
  );
}

const libraryRel = config.synthetic_surfaces.library_index;
const library = pages.get(libraryRel);
assert.deepEqual(labelIntegrityProblems(library, "library", explicitLabelPattern), []);
assert.ok(
  labelIntegrityProblems(library.replace(/<a\b[^>]*href=["'](\/casos\/modelo-[^"']+)["'][^>]*>[\s\S]*?<\/a>/i, '<a href="$1">Entrega de cliente</a>'), "library", explicitLabelPattern).some((code) =>
    code.startsWith("library_card_label_absent"),
  ),
);
assert.ok(labelIntegrityProblems(library.replace('class="vitrine-item__price">', 'class="vitrine-item__price">DADOS SINTÉTICOS '), "library", explicitLabelPattern).some((code) => code.startsWith("library_real_terms_labelled_synthetic")), "true price must not inherit an example disclaimer");
assert.deepEqual(labelIntegrityProblems(library.replace(/<title>[\s\S]*?<\/title>/i, "<title>Entregas de engenharia</title>").replace(/<h1\b[^>]*>[\s\S]*?<\/h1>/i, "<h1>Trabalho e conteúdo entregue</h1>"), "library", explicitLabelPattern), [], "commercial hub need not claim to be hypothetical");
const unlabelledCta = library.replace(
  /<a\b[^>]*href=["'](\/casos\/modelo-[^"']+)["'][^>]*>[\s\S]*?<\/a>/i,
  '<a href="$1">Abrir entrega</a>',
);
assert.ok(
  labelIntegrityProblems(unlabelledCta, "library", explicitLabelPattern).some((code) =>
    code.startsWith("library_relevant_cta_unlabelled"),
  ),
);

const injectedClaim = new Map(pages);
injectedClaim.set(
  "index.html",
  `${pages.get("index.html")}<p>A construtora Horizonte economizou 20% após contratar a CONFENGE.</p>`,
);
const claimProblems = evaluateProofGate({ config, registry, pages: injectedClaim });
assert.ok(
  claimProblems.some((code) => code.startsWith("unregistered_client_result_claim:index.html")),
  claimProblems.join("\n"),
);
assert.ok(unregisteredClientClaimProblems("<p>A cliente recuperou R$ 50 mil.</p>", "fixture.html").length > 0);
assert.ok(unregisteredClientClaimProblems("<p>A cliente teve economia de 20%.</p>", "fixture.html").length > 0);
assert.ok(unregisteredClientClaimProblems("<p>A empresa ficou com margem 15% maior.</p>", "fixture.html").length > 0);
assert.ok(unregisteredClientClaimProblems("<p>A construtora venceu a licitação com a CONFENGE.</p>", "fixture.html").length > 0);
assert.deepEqual(unregisteredClientClaimProblems("<p>A empresa parou porque a vigência venceu.</p>", "fixture.html"), [], "expired term is not a client victory");
assert.deepEqual(unregisteredClientClaimProblems("<p>Não há resultado de cliente publicado.</p>", "fixture.html"), []);
assert.deepEqual(
  unregisteredClientClaimProblems(
    "<script>A empresa ficou com margem 15% maior.</script\t\n ignored>",
    "fixture.html",
  ),
  [],
  "script content with parser-tolerated trailing end-tag text is not visitor-visible copy",
);
assert.deepEqual(
  unregisteredClientClaimProblems(
    "<style>A empresa ficou com margem 15% maior.</style\t ignored>",
    "fixture.html",
  ),
  [],
  "style content with parser-tolerated trailing end-tag text is not visitor-visible copy",
);

const injectedDemoClaim = new Map(pages);
const demoRel = modelPages[1];
injectedDemoClaim.set(
  demoRel,
  `${pages.get(demoRel)}<p>A construtora Horizonte economizou 20% após contratar a CONFENGE.</p>`,
);
assert.ok(
  evaluateProofGate({ config, registry, pages: injectedDemoClaim }).some((code) =>
    code.startsWith(`unregistered_client_result_claim:${demoRel}`),
  ),
  "demonstrative surfaces must not bypass unregistered client-result scanning",
);

const authorizedBlock = '<body data-proof-id="proof-ok"><p data-proof-field="outcome">A cliente economizou 20%.</p></body>';
const authorization = { proofId: "proof-ok", publicFields: ["outcome"] };
assert.deepEqual(unregisteredClientClaimProblems(authorizedBlock, "casos/proof-ok/index.html", authorization), []);
// 2026-09-18 (LAPIDACAO-COMERCIAL): the honest markers are inflected in Portuguese
// ("carteira hipotética", "dados sintéticos", "exemplo demonstrativo"); a sentence
// that declares itself hypothetical is not a client-result claim, while the same
// numbers without the marker still are.
assert.deepEqual(
  unregisteredClientClaimProblems(
    "<p>Das 16 células da carteira hipotética, 4 são eventos sem posição da empresa e 2 lacunas, no Contrato C, 46% do valor da carteira.</p>",
    "x/index.html",
  ),
  [],
);
assert.ok(
  unregisteredClientClaimProblems(
    "<p>Das 16 células da carteira, 4 são eventos sem posição da empresa e 2 lacunas, no Contrato C, 46% do valor da carteira.</p>",
    "x/index.html",
  ).length > 0,
  "unmarked quantified claim about an empresa must still be flagged",
);
assert.ok(
  unregisteredClientClaimProblems(
    `${authorizedBlock}<p>A cliente recuperou R$ 50 mil.</p>`,
    "casos/proof-ok/index.html",
    authorization,
  ).length > 0,
  "a valid proof marker must not authorize an adjacent unscoped claim",
);

const orphan = new Map(pages);
orphan.set("index.html", `${pages.get("index.html")}<div data-proof-id="inventado"></div>`);
assert.ok(
  evaluateProofGate({ config, registry, pages: orphan }).includes("orphan_real_proof_marker:index.html:inventado"),
);

const missingState = new Map(pages);
missingState.set(
  "casos/index.html",
  pages.get("casos/index.html").replace(/\sdata-proof-state="none"/, ""),
);
assert.ok(
  evaluateProofGate({ config, registry, pages: missingState }).includes(
    "proof_state_block_missing:casos/index.html",
  ),
);

// #638. The empty proof block is no longer required to ANNOUNCE its emptiness.
// It is required to state the condition under which a real client result gets
// published, and to carry no client proof while it has none. Three counter-cases.
const statePath = config.public_state_surface.path;
const stateBlock = /<section\b[^>]*\bdata-proof-state=["'][^"']+["'][^>]*>[\s\S]*?<\/section>/i;
const replaceStateBlock = (body) => {
  const source = pages.get(statePath);
  const next = new Map(pages);
  next.set(statePath, source.replace(stateBlock, body));
  return next;
};
assert.ok(
  evaluateProofGate({
    config,
    registry,
    pages: replaceStateBlock(
      '<section data-proof-state="none"><h2>Resultados de clientes</h2>' +
        "<p>Ainda estamos organizando esta seção.</p></section>",
    ),
  }).includes(`proof_publication_condition_absent:${statePath}`),
  "an empty proof block that never says how a real result gets published must fail",
);
assert.ok(
  evaluateProofGate({
    config,
    registry,
    pages: replaceStateBlock(
      '<section data-proof-state="none"><h2>Resultados de clientes</h2>' +
        "<p>Publicamos com autorização do contratante. Veja o depoimento do nosso cliente.</p></section>",
    ),
  }).includes(`empty_proof_state_claims_proof:${statePath}`),
  "an empty proof block that presents a testimonial must fail",
);
assert.ok(
  evaluateProofGate({
    config,
    registry,
    pages: replaceStateBlock(
      '<section data-proof-state="none"><h2>Resultados de clientes</h2>' +
        '<p data-proof-id="inventado">Publicamos com autorização do contratante.</p></section>',
    ),
  }).includes(`empty_proof_state_carries_marker:${statePath}`),
  "an empty proof block carrying a proof marker must fail",
);
// And the shipped block, which no longer headlines the absence, still passes.
assert.ok(
  !evaluateProofGate({ config, registry, pages }).some((code) =>
    code.startsWith("proof_publication_condition_absent") ||
    code.startsWith("empty_proof_state_claims_proof") ||
    code.startsWith("empty_proof_state_carries_marker"),
  ),
);
assert.ok(
  !/\bnenhum publicado at[ée] agora\b|\bZero resultados de clientes publicados\b/i.test(
    pages.get(statePath),
  ),
  "the proof block must not go back to headlining what we do not have",
);

const forbiddenSchema = new Map(pages);
forbiddenSchema.set(
  "index.html",
  `${pages.get("index.html")}<script type="application/ld+json">{"@context":"https://schema.org","@type":"Review"}</script>`,
);
assert.ok(
  evaluateProofGate({ config, registry, pages: forbiddenSchema }).includes(
    "forbidden_schema_type:index.html:Review",
  ),
);

for (const rel of [...modelPages, ...config.synthetic_surfaces.demonstrative_pages, libraryRel]) {
  const html = pages.get(rel);
  assert.ok(html && !/data-proof-id=/i.test(html), `synthetic surface mixed with real proof: ${rel}`);
}

assert.deepEqual(config.synthetic_surfaces.inline_cards, []);
assert.equal(
  /data-synthetic-example-card/i.test(pages.get("index.html")),
  false,
  "corporate home must not carry the retired synthetic example card",
);

const publicBlob = [...pages.values()].join("\n");
assert.equal(/itemprop=["'](?:ratingValue|aggregateRating|reviewBody)["']/i.test(publicBlob), false);
assert.equal(/(?:logo-carousel|client-logo-wall|testimonial-carousel)/i.test(publicBlob), false);

// Prova autorizada em página comercial: entra com registro e marcação, sai com a retirada.
const proofPage = "avaliacao-imoveis-urbanos/index.html";
const testRecord = {
  proof_id: "prova-de-teste", public_url: "https://confenge.com.br/avaliacao-imoveis-urbanos/",
  permission_class: "redacted", public_fields: ["comment"],
  authorization: { written: true, obtained_at: "2026-12-01", private_ref: "private://provas/prova-de-teste" },
  withdrawal: { how: "Pedido por escrito." }, withdrawn_at: null,
};
const withProof = new Map(pages);
withProof.set(proofPage, `${pages.get(proofPage)}<div data-proof-id="prova-de-teste" data-permission-class="redacted"><p data-proof-field="comment">A cliente economizou 20%.</p></div>`);
withProof.set(statePath, pages.get(statePath).replace('data-proof-state="none"', 'data-proof-state="published"'));
const withRecord = { ...registry, records: [...registry.records.filter((row) => row.withdrawn_at), testRecord] };
assert.deepEqual(evaluateProofGate({ config, registry: withRecord, pages: withProof }), []);
const afterWithdrawal = { ...withRecord, records: [{ ...testRecord, withdrawn_at: "2026-12-31" }] };
assert.ok(
  evaluateProofGate({ config, registry: afterWithdrawal, pages: withProof }).includes(`orphan_real_proof_marker:${proofPage}:prova-de-teste`),
  "prova retirada não pode continuar na página",
);
assert.ok(fs.existsSync(path.join(root, "docs/ops/proof-collection-kit/README.md")));

console.log(`real-proof-registry: canonical_records=${registry.records.length} public_pages=${pages.size} problems=0`);
