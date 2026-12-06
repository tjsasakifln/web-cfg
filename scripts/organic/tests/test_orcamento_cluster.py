"""Drive shipped HTML of the orçamento/BDI/SINAPI cluster (CFG10X-08)."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.organic.orcamento_cluster import (  # noqa: E402
    CLUSTER_SLUGS,
    CONCEPT_MARKERS,
    dump_json,
    extract_example,
    jsonld_types,
    load_inventory,
    page_path,
    parse_canonical,
    parse_h1,
    parse_meta,
    parse_title,
    read_shipped_html,
    recompute_formula,
    similarity_matrix,
    strip_shell,
)
from scripts.organic.service_map import (  # noqa: E402
    extract_bridge_service,
    html_has_commercial_bridge,
    map_content_to_service,
)
from scripts.organic.apply_orcamento_cluster_rewrite import (  # noqa: E402
    page_empreitada,
    patch_sinapi,
)
from scripts.organic.sinapi_snippet import evaluate_sinapi_snippet  # noqa: E402
from scripts.site.public_copy_scope import visible_text  # noqa: E402

PRIMARY_HOSTS = (
    "planalto.gov.br",
    "caixa.gov.br",
    "gov.br",
    "tcu.gov.br",
    "licitacoesecontratos.tcu.gov.br",
)
STUFFING = (
    "guia prático:",
    "documentos, erros e próximo passo",
    "cluster orçamento",
)
BOILERPLATE_NEEDLES = (
    "boilerplate residual",
    "slug-stuffed answer mold",
    "WA slug-stuffed label",
)
REVALIDATED_SOURCE_IDS = {
    "lei-14133-art23",
    "lei-14133-art25-s7",
    "lei-14133-art59",
    "lei-14133-art103",
    "lei-14133-orcamento-cluster-20260829",
    "sinapi-caixa-metodologia-20260829",
    "sinapi-caixa-calculos-parametros-20260829",
    "sicro-dnit-metodologia-20260829",
    "tcu-sumula-253-20260829",
    "tcu-exequibilidade-ac987-2026",
    "tcu-garantia-adicional-quadro253",
}


def _inventory_rows() -> dict[str, dict]:
    payload = load_inventory()
    rows = {row["slug"]: row for row in payload["urls"]}
    assert set(rows) == set(CLUSTER_SLUGS)
    return rows


def _proposal_cta_failures(html: str, service_path: str) -> list[str]:
    """Verify actual proposal channels without promising attachment receipt."""
    match = re.search(r'<section class="lead-inline" id="diagnostico-confenge".*?</section>', html, re.S)
    if not match:
        return ["missing_proposal_block"]
    block = match.group(0)
    decoded = unquote(block)
    fails = []
    primary = re.search(r'<a\b(?=[^>]*class="button button-primary")(?=[^>]*href="([^"]+)")[^>]*>(.*?)</a>', block, re.S)
    if not primary or not re.search(r"(?:solicitar|pedir).*proposta", visible_text(primary.group(2)), re.I):
        fails.append("missing_proposal_action")
    if not primary or not primary.group(1).startswith("https://wa.me/5548988344559?text="):
        fails.append("missing_institutional_whatsapp")
    message = unquote(primary.group(1)).lower() if primary else ""
    if "olá, confenge." not in message:
        fails.append("missing_institutional_whatsapp")
    if "proposta" not in message or "material confidencial" not in message or "envio reservado" not in message:
        fails.append("missing_proposal_message_context")
    secondary = re.search(r'<a\b(?=[^>]*class="button button-secondary")(?=[^>]*href="([^"]+)")[^>]*>(.*?)</a>', block, re.S)
    if not secondary or secondary.group(1) != service_path + "#captura-pilar" or visible_text(secondary.group(2)) != "Continuar pelo formulário":
        fails.append("missing_contextual_form")
    if "material confidencial" not in decoded or "envio reservado" not in decoded:
        fails.append("missing_confidential_guidance")
    if re.search(r'<input\b[^>]*type=["\']file["\']|arquivo (?:foi |já )?enviado|upload (?:concluído|automático)|>Enviar (?:planilha|minuta|matriz|cláusula|diligência)[^<]*<', decoded, re.I):
        fails.append("false_attachment_channel")
    return fails


def test_inventory_covers_nine_keep_urls():
    rows = _inventory_rows()
    source_manifest = json.loads(
        (ROOT / "data" / "editorial" / "SOURCE-MANIFEST.json").read_text(encoding="utf-8")
    )
    sources = {row["source_id"]: row for row in source_manifest["sources"]}
    report = []
    for slug, row in rows.items():
        assert row["disposition"] == "KEEP"
        assert row["distinct_problem"] is True
        assert row["path"] == f"/conteudos/{slug}/"
        assert row["intent"].strip()
        assert row["query"].strip()
        assert row["funnel_stage"] in {"TOFU", "MOFU", "BOFU"}
        assert row["owns_concept"] in CONCEPT_MARKERS
        assert row["source_ids"]
        assert set(row["source_ids"]) <= REVALIDATED_SOURCE_IDS
        html = read_shipped_html(slug)
        robots = parse_meta(html, "robots").lower()
        assert "noindex" not in robots
        linked_hosts = {
            urlparse(url).netloc.lower()
            for url in re.findall(r'href=["\'](https?://[^"\']+)', html)
        }
        for source_id in row["source_ids"]:
            assert source_id in sources
            assert urlparse(sources[source_id]["url"]).netloc.lower() in linked_hosts, (
                slug,
                source_id,
            )
        report.append(row)
    dump_json("cluster-inventory.json", {"urls": report, "disposition": "KEEP_ALL"})


def test_pairwise_similarity_under_15_percent():
    matrix = similarity_matrix()
    dump_json("cluster-similarity.json", matrix)
    offenders = [pair for pair in matrix["pairs"] if pair["similarity"] >= 0.15]
    assert not offenders, offenders
    assert matrix["worst"] < 0.15


def test_exclusive_examples_recompute_from_shipped_html():
    seen_ids: set[str] = set()
    seen_payloads: set[tuple] = set()
    report = []
    for slug in CLUSTER_SLUGS:
        html = read_shipped_html(slug)
        example = extract_example(html)
        assert example["id"], slug
        assert example["id"] not in seen_ids, example["id"]
        seen_ids.add(example["id"])
        assert example["formula"]
        assert example["inputs"], slug
        assert example["fonte_url"]
        host = urlparse(example["fonte_url"]).netloc.lower()
        assert any(host == allowed or host.endswith("." + allowed) for allowed in PRIMARY_HOSTS), host
        assert example["source_reference"], slug
        expected_access = (
            "2026-12-06" if slug == "comprovacao-exequibilidade-proposta-obra"
            else "2026-08-29"
        )
        assert example["accessed_at"] == expected_access, (slug, example["accessed_at"])
        assert example["premise_kind"] == "synthetic", slug
        assert example["official_competence"] == "not-applicable", slug
        assert example["locality"] == "not-applicable", slug
        assert example["charges_basis"] == "not-applicable", slug
        assert "Premissa" in example["html"]
        assert "premissas sintéticas" in example["html"]
        assert "competência oficial, localidade e base oficial de encargos não se aplicam" in example["html"]
        assert '<p class="example-limit"><strong>Limite.</strong>' in example["html"]
        recomputed = recompute_formula(example["formula"], example["inputs"])
        assert recomputed == example["result"], (
            slug,
            example["formula"],
            example["inputs"],
            recomputed,
            example["result"],
        )
        visible = strip_shell(html)
        assert example["formula"].split("(")[0][:8] in html
        key = (
            example["formula"],
            tuple(sorted(example["inputs"].items())),
            example["result"],
        )
        assert key not in seen_payloads, key
        seen_payloads.add(key)
        report.append(
            {
                "page": f"/conteudos/{slug}/",
                "id": example["id"],
                "formula": example["formula"],
                "inputs": {
                    name: format(value, "f")
                    for name, value in example["inputs"].items()
                },
                "recomputed": format(recomputed, "f"),
                "stated_result": format(example["result"], "f"),
                "unit": example["unit"],
                "fonte_url": example["fonte_url"],
                "source_reference": example["source_reference"],
                "accessed_at": example["accessed_at"],
            }
        )
    dump_json("cluster-calculations.json", {"examples": report})


def test_metadata_canonical_schema_and_cta():
    rows = _inventory_rows()
    for slug, row in rows.items():
        html = read_shipped_html(slug)
        title = parse_title(html)
        desc = parse_meta(html, "description")
        h1 = parse_h1(html)
        canonical = parse_canonical(html)
        assert title.endswith("| CONFENGE") or slug == "matriz-de-riscos-reequilibrio-economico-financeiro"
        core = re.sub(r"\s*\|\s*CONFENGE\s*$", "", title).strip()
        assert 20 <= len(core) <= 72, (slug, len(core), core)
        assert desc
        assert 50 <= len(desc) <= 170, (slug, len(desc), desc)
        folded = desc.lower()
        for needle in STUFFING:
            assert needle not in folded, (slug, needle)
        hyphen_slug = slug.replace("-", " ")
        assert folded.count(hyphen_slug) <= 1
        assert h1
        expected = f"https://confenge.com.br/conteudos/{slug}/"
        assert canonical.rstrip("/") == expected.rstrip("/")
        types = jsonld_types(html)
        assert "Article" in types, slug
        assert "FAQPage" in types, slug
        assert "BreadcrumbList" in types, slug
        assert "wa.me/5548988344559" in html
        # Attribution moved from tracking query strings to data-* attributes,
        # read by the capture-phase click handler in js/modules/nav.js. The
        # guarantee is unchanged: the CTA still carries this page as origem.
        assert re.search(r'data-origem="/conteudos/' + re.escape(slug) + r'/?"', html), slug
        assert html_has_commercial_bridge(html)
        mapped = map_content_to_service(f"/conteudos/{slug}/")
        assert mapped["cluster_id"] == row["cluster_id"]
        assert extract_bridge_service(html) == row["service_path"]
        body = strip_shell(html).lower()
        for concept, markers in CONCEPT_MARKERS.items():
            assert any(marker in body for marker in markers), (slug, concept)
        assert 'property="article:modified_time"' in html
        modified_meta = re.search(
            r'<meta\b(?=[^>]*property=["\']article:modified_time["\'])(?=[^>]*content=["\']([^"\']+)["\'])[^>]*>',
            html,
            flags=re.I,
        )
        # Keep technical source reviews separate from later presentation/link
        # changes. The SINAPI correction adds a dated review of TCU/AGU
        # guidance without claiming that every historical source was reviewed.
        expected_reviewed, expected_label = {
            "empreitada-preco-global-preco-unitario": ("2026-10-29", "29 de outubro de 2026"),
            "comprovacao-exequibilidade-proposta-obra": ("2026-12-06", "6 de dezembro de 2026"),
        }.get(slug, ("2026-08-29", "29 de agosto de 2026"))
        expected_modified = (
            "2026-11-18" if slug == "sinapi-desonerado-nao-desonerado"
            else expected_reviewed
        )
        assert modified_meta and modified_meta.group(1) == expected_modified, slug
        assert f'datetime="{expected_reviewed}">{expected_label}</time>' in html
        assert re.search(
            rf'<p class="sources-reviewed">.*?datetime="{expected_reviewed}".*?</p>',
            html,
            flags=re.S,
        ), slug
        article_html = re.search(r"<article\b.*?</article>", html, flags=re.I | re.S)
        primary_jsonld = re.search(
            r'<script type="application/ld\+json">(.*?)</script>', html, flags=re.S
        )
        assert article_html and primary_jsonld
        graph = json.loads(primary_jsonld.group(1))["@graph"]
        article_schema = next(node for node in graph if node.get("@type") == "Article")
        assert article_schema["dateModified"] == expected_modified, slug
        assert article_schema["wordCount"] == len(visible_text(article_html.group(0)).split()), slug
        if slug == "sinapi-desonerado-nao-desonerado":
            assert 'Atualizado em <time datetime="2026-11-18">18 de novembro de 2026</time>' in html
            assert 'Revisão técnica em <time datetime="2026-08-29">' in html
            schemas = [json.loads(raw) for raw in re.findall(
                r'<script type="application/ld\+json">(.*?)</script>', html, re.S
            )]
            howto = next(node for node in schemas if node.get("@type") == "HowTo")
            assert howto["dateModified"] == "2026-11-18"
            assert 'class="reference-review"' in html

        assert not _proposal_cta_failures(html, row["service_path"]), slug


def test_proposal_cta_rejects_lost_action_privacy_form_or_false_upload():
    row = _inventory_rows()["administracao-local-orcamento-obra-publica"]
    html = read_shipped_html(row["slug"])
    assert not _proposal_cta_failures(html, row["service_path"])
    decoded_html = unquote(html)
    mutations = (
        ("Solicitar proposta no WhatsApp", "Abrir conversa", "missing_proposal_action"),
        ("Olá, CONFENGE.", "Olá, Tiago.", "missing_institutional_whatsapp"),
        ("material confidencial", "material comum", "missing_confidential_guidance"),
        ("envio reservado", "envio comum", "missing_confidential_guidance"),
        ("Continuar pelo formulário", "Outro destino", "missing_contextual_form"),
        (row["service_path"] + "#captura-pilar", "/#contato", "missing_contextual_form"),
        ("</section>", '<input type="file"></section>', "false_attachment_channel"),
    )
    for old, new, expected in mutations:
        assert old in decoded_html
        # Limit injected file input to the audited contact block.
        if old == "</section>":
            block = re.search(r'<section class="lead-inline" id="diagnostico-confenge".*?</section>', decoded_html, re.S)
            assert block
            changed = decoded_html.replace(block.group(0), block.group(0).replace(old, new), 1)
        else:
            changed = decoded_html.replace(old, new)
        assert changed != decoded_html
        assert expected in _proposal_cta_failures(changed, row["service_path"]), expected


def test_priority_conversion_ctas_match_their_canonical_generator():
    """Keep the two Search Console-prioritized CTAs stable on regeneration."""
    routes = (
        (
            "empreitada-preco-global-preco-unitario",
            page_empreitada,
            "/diagnostico-pre-licitacao/#captura-pilar",
        ),
        (
            "sinapi-desonerado-nao-desonerado",
            patch_sinapi,
            "/auditoria-orcamento-licitacao/#captura-pilar",
        ),
    )
    for slug, handler, service_form in routes:
        html = read_shipped_html(slug)
        assert handler(html) == html, slug
        block = re.search(
            r'<section class="lead-inline" id="diagnostico-confenge".*?</section>', html, re.S
        )
        assert block, slug
        decoded = unquote(block.group(0))
        assert service_form in block.group(0), slug
        assert 'data-journey="edital"' in block.group(0), slug
        assert "Contexto opcional:" in decoded, slug
        assert "Prazo ou data da sessão" in decoded, slug
        assert "Etapa ou decisão que preciso tomar" in decoded, slug
        assert "Documentos disponíveis" in decoded, slug
        assert "material confidencial, combinamos o envio reservado" in decoded, slug
        assert "Solicitar proposta fica para a etapa seguinte" not in decoded, slug

    sinapi = read_shipped_html("sinapi-desonerado-nao-desonerado")
    for cta_id in ("cta-pos-resposta", "cta-pos-documentos"):
        cta = re.search(rf'<aside class="[^"]+" id="{cta_id}".*?</aside>', sinapi, re.S)
        assert cta, cta_id
        decoded = unquote(cta.group(0))
        assert "Contexto opcional:" in decoded, cta_id
        assert "protocolo" not in decoded.lower(), cta_id


def test_revalidated_source_manifest_has_freshness_and_limitations():
    manifest = json.loads(
        (ROOT / "data" / "editorial" / "SOURCE-MANIFEST.json").read_text(encoding="utf-8")
    )
    by_id = {row["source_id"]: row for row in manifest["sources"]}
    assert REVALIDATED_SOURCE_IDS <= set(by_id)
    for source_id in REVALIDATED_SOURCE_IDS:
        source = by_id[source_id]
        expected_access = (
            "2026-12-06" if source_id in {"tcu-exequibilidade-ac987-2026", "tcu-garantia-adicional-quadro253"}
            else "2026-08-29"
        )
        assert source["accessed_at"] == expected_access, source_id
        assert source.get("limitations"), source_id


def test_sinapi_snippet_contract_stays_green():
    html = read_shipped_html("sinapi-desonerado-nao-desonerado")
    report = evaluate_sinapi_snippet(html)
    assert report["ok"], report["fails"]


def test_revalidated_primary_urls_and_methodology_limits_are_shipped():
    sicro = read_shipped_html("sinapi-ou-sicro-obra-publica")
    assert "/custos-referenciais/sistemas-de-custos/sicro" in sicro
    assert "/custos-e-pagamentos/custos-e-pagamentos-dnit/" not in sicro
    assert "Sistema de Custos Referenciais de Obras" in sicro

    admin = read_shipped_html("administracao-local-orcamento-obra-publica")
    mobilizacao = read_shipped_html("mobilizacao-desmobilizacao-orcamento-obra")
    bdi = read_shipped_html("bdi-diferenciado-obra-publica")
    assert "valorado em item próprio, separado do BDI" in admin
    assert "valorados em itens próprios, separados do BDI" in mobilizacao
    assert "requisitos cumulativos da Súmula TCU 253" in bdi
    assert "Administração local e mobilização são casas de custo direto" not in bdi
    assert "NUMERO%253A253" in bdi

    sinapi = read_shipped_html("sinapi-desonerado-nao-desonerado")
    assert "transição parcial de 2025 a 2027" in sinapi
    assert "Livro_SINAPI_Calculos_Parametros.pdf" in sinapi
    assert "R$&nbsp;34,80/h" in sinapi


def test_validate_seo_log_has_no_cluster_boilerplate(tmp_path):
    """Drive the real validator against the repo; cluster warnings fail."""
    import subprocess

    proc = subprocess.run(
        [sys.executable, str(ROOT / "seo" / "scripts" / "validate_seo.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    log = (proc.stdout or "") + (proc.stderr or "")
    dump_path = dump_json("validate-seo-meta.json", {"returncode": proc.returncode})
    report_dir = dump_path.parent if dump_path else tmp_path
    (report_dir / "validate-seo.log").write_text(log, encoding="utf-8")
    assert proc.returncode == 0, log[-4000:]
    assert "VALIDATION_OK" in log
    for slug in CLUSTER_SLUGS:
        assert f"boilerplate residual {slug}" not in log
        assert f"slug-stuffed answer mold {slug}" not in log
        assert f"WA slug-stuffed label {slug}" not in log
