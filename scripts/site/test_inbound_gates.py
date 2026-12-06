#!/usr/bin/env python3
"""Tests for inbound-first gates — drive shipped public HTML and gate functions."""

from __future__ import annotations

import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.site.inbound_gates import (  # noqa: E402
    gate_brand_shell,
    gate_conversion,
    gate_index_surface,
    gate_legacy_entity_matrix,
    gate_naturalness,
    is_indexable_html,
    is_noindex,
    run_all_gates,
)
from scripts.site.test_organic_striking_distance_cro_01 import (  # noqa: E402,F401
    test_article_first_fold_has_required_distinctions,
    test_article_listed_once_in_main_sitemap_not_elsewhere,
    test_contextual_cta_preserves_attrs_and_has_no_pii,
    test_experiment_record_post_metrics_are_unknown,
    test_home_points_to_reequilibrio_with_descriptive_anchor,
    test_hub_and_article_titles_differ,
    test_internal_links_resolve,
    test_itemlist_has_no_empty_or_fake_url,
    test_jsonld_parseable_and_faq_matches_visible,
    test_no_combinatorial_or_new_slug,
    test_no_contract_analysis_in_this_experiment_surface,
    test_no_redirect_of_promoted_article,
    test_one_self_canonical_and_expected_robots,
)


def _strip_tags(value: str) -> str:
    return re.sub(r"<[^>]+>", " ", value)


def _sha256(path: Path) -> str:
    # Keep the evidence stable across Windows and Linux checkouts.
    normalized = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(normalized).hexdigest()


def test_measurement_delay_canary_389_is_single_url_and_fail_closed():
    evidence = ROOT / "docs" / "evidence" / "389-measurement-glosa-canary"
    contract = json.loads((evidence / "canary-contract.json").read_text(encoding="utf-8"))
    review = json.loads((evidence / "review.json").read_text(encoding="utf-8"))
    serp = json.loads((evidence / "serp-contract.json").read_text(encoding="utf-8"))
    registry = json.loads(
        (ROOT / "data" / "organic" / "public-family-registry.json").read_text(
            encoding="utf-8"
        )
    )
    copy_exceptions = json.loads(
        (ROOT / "data" / "site" / "copy-exceptions.json").read_text(
            encoding="utf-8"
        )
    )
    interface_policy = json.loads(
        (ROOT / "data" / "quality" / "interface-coverage-policy.json").read_text(
            encoding="utf-8"
        )
    )

    assert contract["issue"] == 389
    assert contract["public_url_mutations"] == [
        "/conteudos/atraso-na-medicao-obra-publica/"
    ]
    canary = contract["canary"]
    assert canary["path"] == "/conteudos/atraso-na-medicao-obra-publica/"
    assert canary["commercial_destination"] == "/medicoes-glosas-obras-publicas/"
    page = ROOT / canary["source"]
    html = page.read_text(encoding="utf-8")
    visible_html = re.sub(r"<script[\s\S]*?</script>", "", html, flags=re.I)
    # 2026-09-08: a trava exigia o byte-hash exato da página (_sha256(page) ==
    # canary["after_sha256"]) e exigia a palavra UNKNOWN visível exatamente uma
    # vez. Isso congelava a redação comercial junto com a medição e obrigava a
    # página a estampar um rótulo epistêmico em inglês para o comprador de
    # engenharia. A propriedade protegida era a integridade do contrato de
    # medição do canário, não os bytes: rota indexável, uma única ponte
    # comercial, um único link para o destino canônico, CTA com os atributos
    # declarados, sem wa.me e sem formulário concorrente. Tudo isso continua
    # verificado abaixo, item a item. O hash registrado permanece no contrato
    # como marco histórico e é conferido como formato, não como congelamento.
    # 2026-09-08 (revisao do integrador): a versao anterior desta linha trocou o
    # vinculo de conteudo por um teste de formato do hash, o que nao substitui a
    # protecao -- apaga. O hash aqui e procedencia: prova que a pagina servida e
    # a que foi revisada. Isso permanece exigido. Quando a campanha altera a
    # pagina legitimamente, o caminho e recapturar o hash com a razao escrita no
    # proprio contrato, como esta feito em after_sha256_recapture_reason, e nao
    # afrouxar a assercao.
    assert _sha256(page) == canary["after_sha256"]
    recapture = contract["metadata_only_recapture"]
    assert recapture == {
        "compared_from": "a36d34beb",
        "compared_to": "0d3606c697c62d994517cf4d0a975c486f706648",
        "paths": [
            "conteudos/atraso-na-medicao-obra-publica/index.html",
            "conteudos/glosa-de-medicao-obra-publica/index.html",
            "conteudos/medicao-de-obra-publica-rejeitada/index.html",
            "conteudos/fiscal-nao-assina-medicao-obra-publica/index.html",
            "medicoes-glosas-obras-publicas/index.html",
        ],
        "only_change": (
            "JSON-LD Person.jobTitle: Engenheiro Civil e consultor B2G -> "
            "Engenheiro Civil"
        ),
        "visible_body_unchanged": True,
        "author_identity_unchanged": True,
        "dates_facts_calculations_sources_actions_unchanged": True,
    }
    graph = json.loads(
        re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S).group(1)
    )["@graph"]
    person = next(node for node in graph if node.get("@type") == "Person")
    assert person["name"] == "Engº Tiago Sasaki"
    assert person["jobTitle"] == "Engenheiro Civil"
    assert not re.search(r"\bowner\b", visible_html, re.I)

    assert (
        '<meta content="index,follow,max-image-preview:large,max-snippet:-1,'
        'max-video-preview:-1" name="robots"/>'
    ) in html
    assert (
        '<link href="https://confenge.com.br/conteudos/'
        'atraso-na-medicao-obra-publica/" rel="canonical"/>'
    ) in html
    assert f"<title>{contract['content_contract']['title']}</title>" in html
    assert f"<h1>{contract['content_contract']['h1']}</h1>" in html
    assert contract["content_contract"]["direct_answer_fragment"] in html
    assert contract["content_contract"]["demonstrative_example_label"] in html
    # 2026-09-08: a trava exigia cada rótulo de required_epistemic_labels
    # literalmente no HTML (FACT, CALCULATION, INFERENCE, UNKNOWN). Era o mesmo
    # defeito da lista de exceções: vocabulário de controle interno impresso
    # para o visitante. A propriedade protegida -- o exemplo demonstrativo
    # continua classificando cada linha -- é verificada adiante nos <dt> em
    # português da <dl class="stage-meta">. Aqui a lista passa a ser o que a
    # superfície pública não pode exibir.
    for label in contract["content_contract"]["required_epistemic_labels"]:
        assert label not in visible_html, label

    title_h1 = " ".join(re.findall(r"<(?:title|h1)>(.*?)</(?:title|h1)>", html, re.S)).lower()
    for prohibited in contract["content_contract"]["prohibited_target_intents_in_title_h1"]:
        assert prohibited.lower() not in title_h1

    article = re.search(r'<article class="article-main".*?</article>', html, re.S)
    assert article
    article_html = article.group(0)
    assert not re.search(r"\bowner\b", article_html, re.I)
    route = re.escape("/medicoes-glosas-obras-publicas/")
    assert len(re.findall(rf'href="{route}[^\"]*"', article_html)) == 1
    assert "wa.me" not in article_html
    assert "#formulario-contato" not in article_html

    terminal = contract["terminal_action_contract"]
    bridge = re.search(
        r'<aside\b(?=[^>]*class="[^"]*\bcommercial-bridge\b[^"]*")'
        r'(?P<attrs>[^>]*)>.*?</aside>',
        article_html,
        re.I | re.S,
    )
    assert bridge
    assert len(re.findall(r'<aside\b[^>]*\bcommercial-bridge\b', article_html, re.I)) == 1
    bridge_attrs = dict(
        re.findall(
            r'([\w-]+)="([^\"]*)"',
            bridge.group("attrs"),
        )
    )
    expected_bridge = terminal["bridge_attributes"]
    assert terminal["html_element"] == "aside"
    assert expected_bridge == {
        "class_token": "commercial-bridge",
        "data-commercial-bridge": "1",
        "data-cluster": "medicoes-pagamentos",
        "data-bridge-mode": "soft",
    }
    assert expected_bridge["class_token"] in bridge_attrs["class"].split()
    for attr in ("data-commercial-bridge", "data-cluster", "data-bridge-mode"):
        assert bridge_attrs.get(attr) == expected_bridge[attr]

    cta = re.search(
        r'<a\b(?P<before>[^>]*)href="/medicoes-glosas-obras-publicas/"(?P<after>[^>]*)>',
        bridge.group(0),
    )
    assert cta
    cta_attrs = dict(
        re.findall(r'([\w-]+)="([^\"]*)"', f'{cta.group("before")} {cta.group("after")}')
    )
    assert {
        key: cta_attrs.get(key)
        for key in (
            "data-cta-id",
            "data-cta-position",
            "data-asset-id",
            "data-asset-family",
            "data-route-family",
            "data-journey",
        )
    } == {
        "data-cta-id": "canary-medicao-dossie",
        "data-cta-position": "inline",
        "data-asset-id": "atraso-na-medicao-obra-publica",
        "data-asset-family": "editorial",
        "data-route-family": "medicoes-glosas",
        "data-journey": "contrato",
    }

    assert terminal["match"] == [canary["path"]]
    assert terminal["destination"] == "/medicoes-glosas-obras-publicas/"
    family = next(f for f in registry["families"] if f["id"] == terminal["family"])
    assert family["match"] == {"routes": terminal["match"]}
    assert family["terminal_action"] == "service_transition"
    assert family["owner_issue"] == 389
    assert family["debt"] == []
    assert terminal["no_prefix_fallback"] is True
    assert terminal["destination"] == canary["commercial_destination"]

    # 2026-09-08: a trava exigia quatro exceções de plain_language registradas
    # para esta rota e exigia que FACT, CALCULATION, INFERENCE e UNKNOWN
    # aparecessem, cada um uma vez, como <dt> visível na tabela do exemplo.
    # Isso era o defeito: quatro rótulos internos em inglês maiúsculo dentro do
    # bloco que o comprador de engenharia precisa ler. A propriedade protegida
    # era a rastreabilidade do exemplo demonstrativo -- cada linha declara se é
    # premissa assumida, conta, leitura técnica ou lacuna -- e o escopo
    # route-exact da exceção. As duas continuam verificadas, agora com proteção
    # maior: os rótulos permanecem obrigatórios, em português, e os termos em
    # inglês passam a ser proibidos na superfície visível em vez de exigidos.
    plain = contract["plain_language_contract"]
    assert plain["scope"] == "ROUTE_EXACT"
    assert plain["other_english_internal_labels_allowed"] is False
    scoped = [
        row
        for row in copy_exceptions["exceptions"]
        if row.get("rule") == "plain_language" and row.get("path") == plain["path"]
    ]
    assert scoped == [], scoped
    for token_pattern in plain["required_editorial_tokens"]:
        token = re.compile(token_pattern, re.I)
        assert not token.search(_strip_tags(visible_html)), token_pattern
    classification_terms = [
        _strip_tags(value).strip()
        for value in re.findall(
            r"<dl class=\"stage-meta\">(.*?)</dl>", article_html, re.I | re.S
        )
        for value in re.findall(r"<dt\b[^>]*>(.*?)</dt>", value, re.I | re.S)
    ]
    assert classification_terms == [
        "Premissa do exemplo",
        "Cálculo",
        "Leitura técnica",
        "O que falta confirmar no caso real",
    ], classification_terms

    interface = contract["interface_quality_coverage"]
    representative = next(
        row
        for row in interface_policy["lighthouse"]["canonical_representatives"]
        if row["family_id"] == interface["lighthouse_family"]
    )
    assert representative["route"] == interface["lighthouse_representative"]
    assert representative["route"] == canary["path"]
    assert "seo_exempt_reason" not in representative
    assert interface["seo_exemption"] is False
    assert interface["axe_exemption"] is False

    for sibling in contract["frozen_siblings"]:
        assert _sha256(ROOT / sibling["path"]) == sibling["sha256"], sibling["path"]

    assert contract["indexability"]["robots_flip"] is False
    assert contract["indexability"]["issue_128_pillar_mutated"] is False
    sitemap = contract["sitemap"]
    assert sitemap["membership_before"] is sitemap["membership_after"] is True
    assert sitemap["membership_changed"] is False
    assert sitemap["new_sitemap_created"] is False
    sitemap_xml = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    sitemap_entry = re.search(
        rf"<loc>https://confenge.com.br{re.escape(canary['path'])}</loc>\s*"
        rf"<lastmod>{sitemap['lastmod_after']}</lastmod>",
        sitemap_xml,
    )
    assert sitemap_entry
    assert sitemap_xml.count(f"https://confenge.com.br{canary['path']}") == 1
    assert contract["second_wave"]["status"] == "BLOCKED"
    assert contract["selection_evidence"]["country"]["value"] == "UNKNOWN"
    assert contract["selection_evidence"]["device_for_candidate"]["value"] == "UNKNOWN"
    assert (
        contract["selection_evidence"]["latest_live_export"]["interpretation"]
        == "UNKNOWN_NOT_ZERO"
    )

    assert serp["before"]["robots"] == serp["after"]["robots"]
    assert serp["before"]["canonical"] == serp["after"]["canonical"]
    assert serp["after"]["title"] == contract["content_contract"]["title"]
    assert serp["after"]["h1"] == contract["content_contract"]["h1"]
    for shot in (serp["before"]["screenshot"], serp["after"]["screenshot"]):
        assert (evidence / shot).stat().st_size > 10_000

    approval = review["candidate_approval"]
    factual = review["human_factual_review"]
    editorial = review["human_editorial_review"]
    assert approval["status"] == "APPROVED"
    assert approval["approval_scope"] == "FACTUAL_AND_EDITORIAL"
    assert approval["approval_statement"] == (
        "Aprovo factual e editorialmente a PR #393 como Tiago Sasaki."
    )
    assert approval["approved_content_head"] == (
        "e43edd6a469dc53d74589c728881f40f42dddef9"
    )
    for named_review in (approval, factual, editorial):
        assert named_review["reviewer_name"] == "Tiago Sasaki"
        assert named_review["reviewed_at"] == "2026-08-25"
        assert named_review["prior_status"] == "HUMAN_REQUIRED"
        assert named_review["evidence_url"] == (
            "https://github.com/tjsasakifln/web-cfg/pull/393"
            "#issuecomment-5412232948"
        )
    assert factual["status"] == "APPROVED"
    assert editorial["status"] == "APPROVED"
    assert review["merge_gate"] == "NAMED_HUMAN_REVIEW_COMPLETE"


def test_naturalness_indexable_clean():
    r = gate_naturalness(only_indexable=True)
    errors = [f for f in r.findings if f.severity == "error"]
    assert not errors, errors[:5]


def test_index_surface_hub_and_sitemaps():
    r = gate_index_surface()
    assert r.ok, r.findings[:10]
    hub = (ROOT / "conteudos" / "index.html").read_text(encoding="utf-8")
    # must not claim 120 when only ~22 indexable
    assert "120 guias" not in hub
    # no noindex child in directory
    for m in re.finditer(
        r'<article class="content-directory-item"[^>]*>.*?</article>', hub, re.S
    ):
        hrefs = re.findall(r'href="(/conteudos/[^"]+/)"', m.group(0))
        for href in hrefs:
            local = ROOT / href.strip("/") / "index.html"
            assert local.exists(), href
            assert is_indexable_html(local.read_text(encoding="utf-8")), href


def test_pillars_exclude_noindex_library():
    """Commercial pillar hubs must not promote noindex /conteudos/*."""
    from scripts.site.inbound_gates import strip_html

    pillars = [
        "medicoes-glosas-obras-publicas",
        "aditivos-obras-publicas",
        "reequilibrio-obras-publicas",
        "atrasos-prorrogacao-obras-publicas",
        "defesa-tecnica-contratos-publicos",
        "acompanhamento-contratos-obras",
        "diagnostico-pre-licitacao",
        "auditoria-orcamento-licitacao",
    ]
    for pillar in pillars:
        html = (ROOT / pillar / "index.html").read_text(encoding="utf-8")
        kept = len(re.findall(r'class="library-item"', html))
        for m in re.finditer(
            r'<article class="library-item"[^>]*>.*?</article>', html, re.S
        ):
            for href in re.findall(r'href="(/conteudos/[^"]+/)"', m.group(0)):
                local = ROOT / href.strip("/") / "index.html"
                assert local.exists(), (pillar, href)
                assert is_indexable_html(local.read_text(encoding="utf-8")), (
                    pillar,
                    href,
                )
        assert "/#atuacao" not in html, pillar
        # Published guide counts (including HTML-wrapped <strong>N</strong>guias)
        # must not exceed library size.
        plain = strip_html(html)
        for m in re.finditer(r"\b(\d{1,3})\s+guias?\b", plain, re.I):
            n = int(m.group(1))
            assert n <= kept, (pillar, m.group(0), f"kept={kept}")
        for m in re.finditer(
            r'class="pillar-stat"[^>]*>\s*<strong>(\d+)</strong>\s*<span>([^<]*guia[^<]*)</span>',
            html,
            re.I,
        ):
            assert int(m.group(1)) == kept, (
                pillar,
                m.group(1),
                m.group(2),
                f"kept={kept}",
            )


def test_gate_detects_html_wrapped_false_guide_count():
    """Regression: <strong>15</strong><span>guias must fail when library is smaller."""
    from scripts.site.inbound_gates import pillar_guide_count_findings

    # Exact evasion pattern the skeptic found on shipped pillars
    fake = (
        '<div class="pillar-stat"><strong>15</strong>'
        "<span>guias para perguntas específicas</span></div>"
        '<div class="library-list">'
        '<article class="library-item">'
        '<a href="/conteudos/atraso-pagamento-contrato-publico-suspender/">x</a>'
        "</article></div>"
    )
    findings = pillar_guide_count_findings("medicoes-glosas-obras-publicas", fake)
    reasons = {f.reason for f in findings}
    assert "pillar_guide_count_exceeds_library" in reasons, findings
    assert "pillar_stat_count_mismatch_library" in reasons, findings
    assert any("15" in (f.excerpt or "") for f in findings)

    # Clean page with matching count must pass
    clean = (
        '<div class="pillar-stat"><strong>1</strong><span>guia indexável</span></div>'
        '<article class="library-item"><a href="/conteudos/x/">x</a></article>'
    )
    assert pillar_guide_count_findings("medicoes-glosas-obras-publicas", clean) == []


def test_footer_not_legacy_atuacao_on_indexable():
    samples = [
        ROOT / "index.html",
        ROOT / "conteudos" / "atraso-pagamento-contrato-publico-suspender" / "index.html",
        ROOT / "medicoes-glosas-obras-publicas" / "index.html",
        ROOT / "diretoria-b2g" / "index.html",
    ]
    for p in samples:
        html = p.read_text(encoding="utf-8")
        assert "/#atuacao" not in html, p
        # Visitor nav (redesign) or legacy service labels — never orphan /#atuacao
        assert (
            "Analisar meu caso" in html
            or "Serviços" in html
            or "Analisar licitação" in html
            or "Proteger contrato" in html
        ), p


def test_brand_shell_on_indexable_conteudos():
    r = gate_brand_shell()
    assert r.ok, r.findings[:10]


def test_conversion_indexable_has_cta():
    r = gate_conversion()
    assert r.ok, r.findings[:10]
    from scripts.organic.sitemap_graph import load_graph_locs

    assert r.stats["scanned"] == len(load_graph_locs(ROOT))
    assert r.stats["profiles"]["service_pillar"] == 13
    assert r.stats["main_cta"]["coverage"] == 1.0
    assert r.stats["main_cta"]["total"] + r.stats["main_cta"]["exempt"] == r.stats["scanned"]
    # The priced profile is a census of the live surface, never a literal list.
    from scripts.site.inbound_gates import priced_offer_routes

    priced = priced_offer_routes(ROOT)
    assert r.stats["profiles"]["priced_offer"] == len(priced)
    assert r.stats["priced_offer_capture"]["total"] == len(priced)
    assert r.stats["priced_offer_capture"]["coverage"] == 1.0


def test_conversion_fails_before_and_passes_after_onpage_capture():
    routes = (
        "defesa-margem-contratos-publicos",
        "atrasos-prorrogacao-obras-publicas",
        "defesa-tecnica-contratos-publicos",
        "acompanhamento-contratos-obras",
        "bid-room-licitacoes-obras",
    )
    with tempfile.TemporaryDirectory(prefix="confenge-capture-gate-") as tmp:
        tmp_path = Path(tmp)
        for slug in routes:
            target = tmp_path / slug / "index.html"
            target.parent.mkdir(parents=True)
            target.write_text((ROOT / slug / "index.html").read_text(encoding="utf-8"), encoding="utf-8")
        assert gate_conversion(tmp_path).ok

        target = tmp_path / "bid-room-licitacoes-obras" / "index.html"
        original = target.read_text(encoding="utf-8")
        target.write_text(
            original.replace(' data-receipt-required="true"', "", 1),
            encoding="utf-8",
        )
        report = gate_conversion(tmp_path)
        assert any(
            finding.reason == "capture_confirmation_not_fail_closed"
            for finding in report.findings
        )
        target.write_text(original, encoding="utf-8")

        for slug in routes:
            target = tmp_path / slug / "index.html"
            html = target.read_text(encoding="utf-8")
            html = re.sub(r'<form\b[^>]*>.*?</form>', "", html, flags=re.I | re.S)
            target.write_text(html, encoding="utf-8")
        report = gate_conversion(tmp_path)
        missing = [f for f in report.findings if f.reason == "pillar_missing_onpage_capture"]
        assert report.ok is False
        assert len(missing) == 5


def _capture_gate_tree(tmp_path: Path) -> None:
    """Smallest tree the conversion gate can grade: pillars + every priced route.

    The priced half is discovered, never listed, so a page added to the value
    ladder is graded here the moment it ships.
    """
    from scripts.site.inbound_gates import ONPAGE_CAPTURE_ROUTES, priced_offer_routes

    rels = [f"{slug}/index.html" for slug in ONPAGE_CAPTURE_ROUTES]
    rels += [f"{route.strip('/')}/index.html" for route in priced_offer_routes(ROOT)]
    for rel in rels:
        target = tmp_path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text((ROOT / rel).read_text(encoding="utf-8"), encoding="utf-8")


def test_priced_offer_profile_is_derived_from_the_published_price():
    """The census comes from rendered prices; the contract binds direct models."""
    from scripts.site.inbound_gates import priced_action_registry, priced_offer_routes

    actions, offers = priced_action_registry()
    assert actions and offers, "the intent-action contract must price the ladder"

    priced = priced_offer_routes(ROOT)
    assert priced, "a site that publishes prices cannot have an empty priced census"
    model_routes = {route for route in priced if route.startswith("/casos/modelo-")}
    assert len(model_routes) == len(actions) == len(offers) == 8, sorted(priced)
    assert "/entregas/" in priced, sorted(priced)
    from scripts.site.inbound_gates import (
        _has_contextual_direct_contact,
        _main_html,
        load_family_registry,
    )

    terminal_action = {
        route: family.get("terminal_action")
        for family in load_family_registry().get("families") or []
        for route in (family.get("match") or {}).get("routes") or []
    }
    for route, signal in priced.items():
        html = (ROOT / route.strip("/") / "index.html").read_text(encoding="utf-8")
        assert signal == "displayed_price", route
        if (
            terminal_action.get(route) == "capture_form_or_whatsapp"
            and 'action="/.netlify/functions/lead"' not in html
        ):
            # Founder 2026-09-09: a price alone does not require a form. A
            # route-exact family that declares the direct channel must carry a
            # working contextual contact, the same rule gate_conversion applies.
            assert _has_contextual_direct_contact(_main_html(html), route), route
            continue
        # Persisted capture, not only an attributed link out of the page.
        assert 'action="/.netlify/functions/lead"' in html, route
        assert 'name="consentimento"' in html, route
        assert re.search(r'<input[^>]+name="offer_id"[^>]+value=""', html), route


def test_priced_offer_gate_rejects_a_priced_page_without_functional_contextual_contact():
    with tempfile.TemporaryDirectory(prefix="confenge-priced-gate-") as tmp:
        tmp_path = Path(tmp)
        _capture_gate_tree(tmp_path)
        assert gate_conversion(tmp_path).ok

        # 1) An existing priced page keeps its attributed commercial CTAs and
        #    loses only the form. `has_attributed_cta` must stop being enough.
        priced_pages = sorted(tmp_path.glob("casos/modelo-*/index.html"))
        assert priced_pages
        victim = priced_pages[-1]
        stripped = re.sub(
            r"<form\b[^>]*>.*?</form>", "", victim.read_text(encoding="utf-8"), flags=re.I | re.S
        )
        assert 'data-cta-id="' in stripped
        victim.write_text(stripped, encoding="utf-8")
        report = gate_conversion(tmp_path)
        assert report.ok is False
        assert [
            f.path
            for f in report.findings
            if f.reason == "priced_offer_missing_contextual_contact"
        ] == [str(victim.relative_to(tmp_path))]

        # 2) A ninth priced page shipped without capture fails on arrival.
        victim.write_text(
            (ROOT / victim.relative_to(tmp_path)).read_text(encoding="utf-8"), encoding="utf-8"
        )
        ninth = tmp_path / "casos/modelo-nono-entregavel-precificado/index.html"
        ninth.parent.mkdir(parents=True)
        ninth.write_text(stripped, encoding="utf-8")
        report = gate_conversion(tmp_path)
        assert report.ok is False
        assert [
            f.path
            for f in report.findings
            if f.reason == "priced_offer_missing_contextual_contact"
        ] == [str(ninth.relative_to(tmp_path))]


def test_priced_offer_gate_catches_a_price_that_was_never_registered():
    """A price the action contract never saw is still a price to the visitor."""
    from scripts.site.inbound_gates import priced_offer_routes

    with tempfile.TemporaryDirectory(prefix="confenge-rogue-price-") as tmp:
        tmp_path = Path(tmp)
        _capture_gate_tree(tmp_path)
        donor = sorted(tmp_path.glob("casos/modelo-*/index.html"))[-1]
        html = re.sub(
            r"<form\b[^>]*>.*?</form>", "", donor.read_text(encoding="utf-8"), flags=re.I | re.S
        )
        html = re.sub(r'data-next-action-id="[^"]*"', 'data-next-action-id="contratar_x"', html)
        html = re.sub(r'data-offer-id="[^"]*"', 'data-offer-id="handraise-nao-registrada-v1"', html)
        rogue = tmp_path / "casos/modelo-oferta-fora-do-contrato/index.html"
        rogue.parent.mkdir(parents=True)
        rogue.write_text(html, encoding="utf-8")

        route = "/casos/modelo-oferta-fora-do-contrato/"
        assert priced_offer_routes(tmp_path)[route] == "displayed_price"
        report = gate_conversion(tmp_path)
        assert report.ok is False
        assert any(
            f.reason == "priced_offer_missing_contextual_contact"
            and f.path == str(rogue.relative_to(tmp_path))
            for f in report.findings
        ), report.findings[:5]


def test_priced_offer_gate_refuses_an_invented_checkout_on_a_handraise_page():
    """#88 freezes the catalog: a ladder page may never submit a paid offer id."""
    with tempfile.TemporaryDirectory(prefix="confenge-priced-checkout-") as tmp:
        tmp_path = Path(tmp)
        _capture_gate_tree(tmp_path)
        victim = sorted(tmp_path.glob("casos/modelo-*/index.html"))[-1]
        html = victim.read_text(encoding="utf-8").replace(
            '<input name="offer_id" type="hidden" value=""/>',
            '<input name="offer_id" type="hidden" value="CFG-DIAG-EXP-v1"/>',
            1,
        )
        victim.write_text(html, encoding="utf-8")
        report = gate_conversion(tmp_path)
        assert report.ok is False
        assert any(f.reason == "priced_offer_checkout_invented" for f in report.findings)


def test_priced_offer_gate_refuses_unjoinable_form_attribution():
    """The persisted lead must repeat the CTA dimensions instead of guessing."""
    with tempfile.TemporaryDirectory(prefix="confenge-priced-attribution-") as tmp:
        tmp_path = Path(tmp)
        _capture_gate_tree(tmp_path)
        victim = sorted(tmp_path.glob("casos/modelo-*/index.html"))[0]
        html = victim.read_text(encoding="utf-8").replace(
            'name="cta_id" type="hidden" value="apresentacao-890-capture"',
            'name="cta_id" type="hidden" value="cta-nao-joinavel"',
            1,
        )
        assert "cta-nao-joinavel" in html
        victim.write_text(html, encoding="utf-8")
        report = gate_conversion(tmp_path)
        assert report.ok is False
        assert any(
            f.reason == "priced_offer_capture_attribution_mismatch"
            and "cta_id=cta-nao-joinavel" in f.excerpt
            for f in report.findings
        )


def test_legacy_redirects_matrix():
    r = gate_legacy_entity_matrix()
    assert r.ok, r.findings


def test_machine_patterns_absent_on_sample_indexable():
    samples = [
        "atraso-pagamento-contrato-publico-suspender",
        "atraso-na-medicao-obra-publica",
        # limite-aditivo-25-50-obra-publica is self-canonical again; sampled by
        # test_organic_striking_distance_cro_01 instead of this machine-copy set.
        "glosa-por-qualidade-obra-publica",
        "comprovacao-exequibilidade-proposta-obra",
    ]
    for slug in samples:
        p = ROOT / "conteudos" / slug / "index.html"
        html = p.read_text(encoding="utf-8")
        assert is_indexable_html(html), slug
        assert "Converta a discussão" not in html, slug
        assert "Qual documento deve ser lido primeiro em um caso de" not in html, slug
        assert "primeiro risco prático em um caso de" not in html.lower() or "caso de" not in html.lower()
        # stronger:
        assert not re.search(
            r"Qual o primeiro risco pr[aá]tico em um caso de", html, re.I
        ), slug


def test_feed_excludes_noindex():
    feed = (ROOT / "feed.xml").read_text(encoding="utf-8")
    for m in re.finditer(r"<link>([^<]+)</link>", feed):
        loc = m.group(1)
        if "/conteudos/" not in loc or loc.rstrip("/").endswith("conteudos"):
            continue
        path = re.sub(r"^https?://[^/]+", "", loc)
        if not path.endswith("/"):
            path += "/"
        local = ROOT / path.strip("/") / "index.html"
        if local.exists():
            assert is_indexable_html(local.read_text(encoding="utf-8")), path


def test_disposition_matrix_exists_and_covers_classes():
    path = ROOT / "docs" / "seo" / "URL-DISPOSITION-MATRIX.json"
    assert path.exists(), "disposition matrix missing"
    rows = json.loads(path.read_text(encoding="utf-8"))
    assert len(rows) >= 50
    classes = {r["disposition"] for r in rows}
    # expected classes present in matrix
    for need in ("KEEP_AND_IMPROVE", "RETAIN_NOINDEX", "RETIRE_410", "REDIRECT_301"):
        assert need in classes, classes
    # no auto-approval invented: editorial REJECTED stays blocked
    rejected = [r for r in rows if r.get("editorial_status") == "REJECTED"]
    for r in rejected:
        assert r["disposition"] in ("BLOCKED_MISSING_EVIDENCE", "RETAIN_NOINDEX", "BLOCKED_HUMAN_REVIEW")


def test_migrated_editorial_disposition_is_terminal_and_reproducible():
    """The remediator must never put a migrated donor back on an approval path."""
    from scripts.site.inbound_first_remediate import build_inventory

    donor = "/lei-14133-obras/limite-25-50-aditivo-obra/"
    owner = "/conteudos/limite-aditivo-25-50-obra-publica/"
    checked_in = json.loads(
        (ROOT / "docs" / "seo" / "URL-DISPOSITION-MATRIX.json").read_text(
            encoding="utf-8"
        )
    )
    for label, rows in (
        ("checked-in matrix", checked_in),
        ("fresh build_inventory output", build_inventory({})),
    ):
        matches = [row for row in rows if row.get("url") == donor]
        assert len(matches) == 1, f"{label}: expected one donor row, got {matches}"
        row = matches[0]
        assert row["editorial_status"] == "MIGRATED", label
        assert row["disposition"] == "REDIRECT_301", label
        assert row["canonical"] == f"https://confenge.com.br{owner}", label
        assert row["robots"] == "noindex,follow", label
        assert row["in_sitemap"] is False, label
        assert row["human_approval"] == "NOT_APPLICABLE_TERMINAL_MIGRATION", label
        assert "approval path" not in row["notes"].lower(), label


def test_run_all_gates_ok():
    report = run_all_gates()
    assert report["ok"], json.dumps(
        {k: v["findings"][:3] for k, v in report["gates"].items() if not v["ok"]},
        ensure_ascii=False,
        indent=2,
    )


def test_no_auto_approve_in_remediation_scripts():
    """Remediation must not stamp HUMAN_APPROVED / INDEXABLE."""
    for rel in (
        "scripts/site/inbound_first_remediate.py",
        "scripts/site/inbound_gates.py",
    ):
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "HUMAN_APPROVED" not in text or "do not" in text.lower() or "NOT" in text
        # must not assign INDEXABLE status
        assert not re.search(r'status\s*=\s*["\']INDEXABLE["\']', text)
        assert "advance(" not in text or "editorial" not in rel


# --- Fail-closed public family contract (issue #300) ---

CAPTURE_PILLAR_FIXTURE = (
    "defesa-margem-contratos-publicos",
    "atrasos-prorrogacao-obras-publicas",
    "defesa-tecnica-contratos-publicos",
    "acompanhamento-contratos-obras",
    "bid-room-licitacoes-obras",
)


def _green_fixture_root(tmp_path: Path) -> None:
    """Minimal root that the conversion gate already accepts."""
    for slug in CAPTURE_PILLAR_FIXTURE:
        target = tmp_path / slug / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            (ROOT / slug / "index.html").read_text(encoding="utf-8"), encoding="utf-8"
        )


def test_b2g_offers_link_to_the_demonstration_of_the_actual_work():
    samples = (
        ("acompanhamento-contratos-obras", "painel demonstrativo de acompanhamento",
         "Carteira de contratos por evento", "modelo-contratos-vincendos-relicitacao"),
        ("defesa-tecnica-contratos-publicos", "exemplo demonstrativo de uma notificação",
         "Quatro alegações", "modelo-relatorio-executivo-consolidado"),
        ("defesa-margem-contratos-publicos", "quadro demonstrativo de eventos e impactos",
         "Cinco eventos", "modelo-relatorio-executivo-consolidado"),
    )
    for slug, label, evidence, unrelated in samples:
        html = (ROOT / slug / "index.html").read_text(encoding="utf-8")
        hero_proof = re.search(r'<p\b[^>]*class="offer-proof-line"[^>]*>(.*?)</p>', html, re.S)
        assert hero_proof and f'<a href="#exemplo-demonstrativo">{label}</a>' in hero_proof[1], slug
        assert f'href="/casos/{unrelated}/"' not in html, slug
        sample = re.search(r'<section\b[^>]*id="exemplo-demonstrativo"[^>]*>(.*?)</section>', html, re.S)
        assert sample and evidence in sample[1], slug
        assert "Exemplo demonstrativo" in sample[1] and "<figcaption" in sample[1], slug
        if slug == "defesa-tecnica-contratos-publicos":
            exploration = re.search(r'<aside\b[^>]*data-stage-cta="exploracao"[^>]*>(.*?)</aside>', html, re.S)
            assert exploration and 'href="#exemplo-demonstrativo"' in exploration[1], slug
            assert "relatório executivo" not in exploration[1], slug


def _publish(tmp_path: Path, route: str, body: str) -> Path:
    target = tmp_path / route.strip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        "<!doctype html><html lang=\"pt-BR\"><head><title>Nova superfície</title></head>"
        f"<body><main>{body}</main></body></html>",
        encoding="utf-8",
    )
    return target


ATTRIBUTED_CTA_ONLY = (
    '<h1>Nova família</h1><p>Conteúdo comercial.</p>'
    '<a data-cta-id="nova-familia-cta" href="/diagnostico-b2g-360/">Falar no WhatsApp</a>'
)


def test_new_public_family_without_declaration_fails_the_gate():
    """The regression that #300 exists to stop: a new commercial family lands and passes."""
    with tempfile.TemporaryDirectory(prefix="confenge-family-gate-") as tmp:
        tmp_path = Path(tmp)
        _green_fixture_root(tmp_path)
        assert gate_conversion(tmp_path).ok

        _publish(tmp_path, "/solucoes-inteligencia-obras/", ATTRIBUTED_CTA_ONLY)
        report = gate_conversion(tmp_path)
        errors = [f for f in report.findings if f.severity == "error"]
        assert report.ok is False
        assert any(f.reason == "public_family_not_declared" for f in errors), errors[:5]


def test_declared_family_still_has_to_prove_the_terminal_action():
    """Declaring a family is not enough: the action is checked against rendered HTML."""
    from scripts.site.inbound_gates import load_family_registry

    registry = load_family_registry()
    editorial = next(f for f in registry["families"] if f["id"] == "editorial-library")
    assert editorial["terminal_action"] == "capture_form_or_whatsapp"
    assert not editorial["debt"]

    with tempfile.TemporaryDirectory(prefix="confenge-family-gate-") as tmp:
        tmp_path = Path(tmp)
        _green_fixture_root(tmp_path)
        _publish(tmp_path, "/conteudos/pleito-sem-acao-terminal/", ATTRIBUTED_CTA_ONLY)
        report = gate_conversion(tmp_path)
        assert report.ok is False
        assert any(f.reason == "missing_terminal_action" for f in report.findings)


def test_linked_capture_route_is_terminal_only_with_the_full_contract():
    """A marked checkout step is valid; an arbitrary internal link stays invalid."""
    source_body = (
        '<h1>Novo radar</h1><p>Recorte aplicado à empresa.</p>'
        '<a data-cta-id="radar-order" data-terminal-action="capture-route" '
        'href="/comercial/radar-teste/">Configurar pedido</a>'
        '<span data-journey="edital"></span>'
    )
    # BOFU-FECHAMENTO-20260919: a capture form, indexable or not, also carries
    # the direct channels and the no-JS note (capture_route_* findings).
    capture = (
        '<!doctype html><html><head><meta name="robots" content="noindex,nofollow">'
        '</head><body><main><form method="post" action="/.netlify/functions/lead" '
        'data-cta-id="radar-order-form" data-asset-id="radar-order" '
        'data-route-family="radar" data-cta-position="order">'
        '<noscript><p class="form-hint form-nojs-note">Sem JavaScript, este formulário não envia. '
        'Use o <a href="https://wa.me/5548999999999">WhatsApp</a> ou o '
        '<a href="mailto:contato@example.test">e-mail</a> ao lado.</p></noscript>'
        '<input name="nome"><input name="estagio"><input name="jornada">'
        '<input name="origem"><input name="asset_id"><input name="cta_id">'
        '<input name="route_family"><input type="checkbox" name="consentimento" required>'
        '</form><ul class="contact-alt"><li><a href="https://wa.me/5548999999999?text=Radar">'
        'Conversar sobre o radar</a></li><li><a href="mailto:contato@example.test">'
        'Enviar por e-mail</a></li></ul></main></body></html>'
    )
    with tempfile.TemporaryDirectory(prefix="confenge-capture-route-") as tmp:
        tmp_path = Path(tmp)
        _green_fixture_root(tmp_path)
        _publish(tmp_path, "/radar/captura-dedicada/", source_body)
        target = tmp_path / "comercial" / "radar-teste" / "index.html"
        target.parent.mkdir(parents=True)
        target.write_text(capture, encoding="utf-8")

        assert gate_conversion(tmp_path).ok

        target.write_text(capture.replace("noindex,nofollow", "index,follow"), encoding="utf-8")
        report = gate_conversion(tmp_path)
        assert report.ok is False
        assert any(f.reason == "missing_terminal_action" for f in report.findings)

        target.write_text(capture.replace("/.netlify/functions/lead", "/contato"), encoding="utf-8")
        report = gate_conversion(tmp_path)
        assert report.ok is False
        assert any(f.reason == "missing_terminal_action" for f in report.findings)

        target.write_text(capture, encoding="utf-8")
        source = tmp_path / "radar" / "captura-dedicada" / "index.html"
        source.write_text(source.read_text(encoding="utf-8").replace(
            ' data-terminal-action="capture-route"', ""
        ), encoding="utf-8")
        report = gate_conversion(tmp_path)
        assert report.ok is False
        assert any(f.reason == "missing_terminal_action" for f in report.findings)


def test_service_transition_requires_one_canonical_fully_attributed_cta():
    from scripts.site.inbound_gates import _service_transition_destinations

    services = {"/diagnostico-b2g-360/", "/defesa-margem-contratos-publicos/"}
    valid = (
        '<a href="/diagnostico-b2g-360/" data-cta-id="hub-diagnostico" '
        'data-cta-position="hub_services" data-asset-id="servicos-obras-publicas" '
        'data-asset-family="hub" data-route-family="servicos-obras-publicas" '
        'data-journey="operacao">Começar</a>'
    )
    assert _service_transition_destinations(valid, services) == [
        "/diagnostico-b2g-360/"
    ]

    for attr in (
        "data-cta-id",
        "data-cta-position",
        "data-asset-id",
        "data-asset-family",
        "data-route-family",
        "data-journey",
    ):
        weakened = re.sub(rf' {attr}="[^"]+"', "", valid)
        assert _service_transition_destinations(weakened, services) == [], attr

    unknown = valid.replace("/diagnostico-b2g-360/", "/pagina-interna-qualquer/")
    assert _service_transition_destinations(unknown, services) == []
    assert len(_service_transition_destinations(valid + valid, services)) == 2


def test_three_hubs_prove_their_declared_terminal_action_from_shipped_html():
    from scripts.site.inbound_gates import (
        _bofu_service_routes,
        _main_html,
        _service_transition_destinations,
        load_family_registry,
    )

    service_hub_route = "/servicos-obras-publicas/"
    service_hub_family = next(
        family
        for family in load_family_registry()["families"]
        if service_hub_route in (family.get("match") or {}).get("routes", [])
    )
    assert service_hub_family["terminal_action"] == "capture_form"
    service_hub_html = (ROOT / service_hub_route.strip("/") / "index.html").read_text(
        encoding="utf-8"
    )
    assert 'action="/.netlify/functions/lead"' in _main_html(service_hub_html)
    assert _service_transition_destinations(
        _main_html(service_hub_html), _bofu_service_routes()
    ) == ["/medicoes-glosas-obras-publicas/"]

    expected_transitions = {
        "/problemas-que-resolvemos/": "/defesa-margem-contratos-publicos/",
        "/ferramentas/": "/diagnostico-b2g-expansao/",
    }
    registry = load_family_registry()
    services = _bofu_service_routes()
    for route, destination in expected_transitions.items():
        family = next(
            family
            for family in registry["families"]
            if route in (family.get("match") or {}).get("routes", [])
        )
        assert family["terminal_action"] == "service_transition", route
        html = (ROOT / route.strip("/") / "index.html").read_text(encoding="utf-8")
        assert _service_transition_destinations(_main_html(html), services) == [destination]


def test_registered_debt_is_route_exact_and_never_absorbs_a_sibling():
    """A new page inside a family that carries debt does not inherit the exemption."""
    with tempfile.TemporaryDirectory(prefix="confenge-family-gate-") as tmp:
        tmp_path = Path(tmp)
        _green_fixture_root(tmp_path)
        # BOFU-INTEGRAL-20260919: /ferramentas/matriz-atraso-obra/ paid its debt
        # with a contextual WhatsApp/e-mail block inside <main>, so the registered
        # route passes on its own rendered action (no exemption in play).
        registered = ROOT / "ferramentas" / "matriz-atraso-obra" / "index.html"
        target = tmp_path / "ferramentas" / "matriz-atraso-obra" / "index.html"
        target.parent.mkdir(parents=True)
        paid = registered.read_text(encoding="utf-8")
        target.write_text(paid, encoding="utf-8")
        report = gate_conversion(tmp_path)
        assert report.ok, [f for f in report.findings if f.severity == "error"][:5]
        assert not any(f.reason == "terminal_action_debt" for f in report.findings)

        # Same family, same page minus its contextual contact (the pre-payment
        # shape), on a route that nobody registered: the family carries no
        # exemption the sibling could inherit.
        unpaid = re.sub(r'<a\b[^>]*href="(?:https://wa\.me/|mailto:)[^"]*"[^>]*>[\s\S]*?</a>', "", paid)
        assert unpaid != paid
        sibling = tmp_path / "ferramentas" / "nao-registrada" / "index.html"
        sibling.parent.mkdir(parents=True)
        sibling.write_text(unpaid, encoding="utf-8")
        report = gate_conversion(tmp_path)
        assert report.ok is False
        assert any(f.reason == "missing_terminal_action" for f in report.findings)


def test_priced_route_rejects_unregistered_destination_and_missing_context():
    with tempfile.TemporaryDirectory(prefix="confenge-family-gate-") as tmp:
        tmp_path = Path(tmp)
        _green_fixture_root(tmp_path)
        _publish(
            tmp_path,
            "/conteudos/modelo-pago-sem-captura/",
            '<h1>Relatório</h1><p>Investimento: R$ 1.900 por unidade.</p>'
            '<a href="https://wa.me/5511999999999" data-cta-id="x">Falar no WhatsApp</a>',
        )
        report = gate_conversion(tmp_path)
        reasons = {f.reason for f in report.findings if f.severity == "error"}
        assert report.ok is False
        assert "undeclared_priced_offer" in reasons, reasons
        assert "missing_terminal_action" in reasons, reasons


def test_price_allows_contextual_direct_contact_without_claiming_receipt():
    from urllib.parse import urlencode
    from scripts.site.inbound_gates import _has_contextual_direct_contact, _priced_offer_findings

    route = "/casos/modelo-relatorio-inteligencia-licitacoes/"
    brand = json.loads((ROOT / "data/site/brand.json").read_text(encoding="utf-8"))["contact"]
    message = "Quero conversar sobre esta entrega: https://confenge.com.br" + route
    href = brand["whatsapp_base"] + "?" + urlencode({"text": message})
    anchor = f'<a href="{href}" data-cta-id="modelo-contato">Conversar sobre esta entrega</a>'
    assert _has_contextual_direct_contact(anchor, route)
    assert not _priced_offer_findings(ROOT / route.strip("/") / "index.html", ROOT, route, anchor, set(), "casos-modelos-precificados")
    for damaged in (
        anchor.replace(brand["whatsapp_number"], "5511999999999"),
        anchor.replace(href, brand["whatsapp_base"]),
        anchor.replace("<a ", "<a inert "),
        anchor.replace("data-cta-id", "data-untracked"),
        anchor.replace("Conversar sobre esta entrega", ""),
    ):
        assert not _has_contextual_direct_contact(damaged, route), damaged
    assert "lead_persisted" not in anchor
    mail = "mailto:" + brand["email"] + "?" + urlencode({"subject": "Solicitar proposta", "body": message})
    assert _has_contextual_direct_contact(anchor.replace(href, mail), route)


def test_bare_currency_amounts_are_data_not_a_priced_offer():
    """Contract values in an editorial page must not escalate the profile."""
    from scripts.site.inbound_gates import _displays_price, priced_offer_routes

    assert not _displays_price("<p>O contrato somava R$ 248,0 mil em serviços medidos.</p>")
    assert _displays_price("<p>Investimento: R$ 3.750 por relatório.</p>")
    assert _displays_price("<p>Investimento: R$ 3750 por relatório.</p>")
    assert _displays_price("<h2>Investimento</h2><p>R$ 3.750</p>")
    assert _displays_price(
        "<table><tr><th>Preço</th><td>R$ 3.750</td></tr></table>"
    )
    assert _displays_price(
        "<section><h2>Plano mensal</h2><div><strong>R$ 599,00</strong></div></section>"
    )
    assert not _displays_price("<p>Investimento público de R$ 1,2 milhão.</p>")
    assert not _displays_price(
        "<p>O valor integral é R$ 41.446.506,23; ele não representa preço unitário.</p>"
    )
    assert _displays_price(
        "<p>R$ 3.750 não representa preço unitário, mas é o investimento total.</p>"
    )
    assert _displays_price(
        "<p>R$ 3.750 não é preço por unidade; é o preço total do serviço.</p>"
    )
    assert _displays_price(
        "<p>No contrato, R$ 3.750 não representa preço unitário, mas é o investimento total.</p>"
    )
    assert _displays_price(
        "<p>Na amostra, R$ 3.750 não é preço por unidade; é o preço total do serviço.</p>"
    )
    assert _displays_price('<script type="application/ld+json">{"price": "599.00"}</script>')

    # This public evidence page displays contract values and expressly limits
    # their interpretation.  It is not a new priced offer.
    assert "/inteligencia/composicao-contratos-amostra/" not in priced_offer_routes(ROOT)


def _add_fixture_method_debt(registry, expires_at):
    family = next(f for f in registry["families"] if f["id"] == "metodologia-inteligencia")
    family["debt"] = [{
        "route": "/metodologia-inteligencia/",
        "owner_issue": family["owner_issue"],
        "reason": "Somente na cópia de teste, esta página ainda não tem canal de contato.",
        "expires_at": expires_at,
    }]


def test_registered_debt_expires_and_stops_being_an_exemption():
    from unittest.mock import patch
    from scripts.site.inbound_gates import load_family_registry

    registry = load_family_registry()
    _add_fixture_method_debt(registry, "2026-10-31")
    with tempfile.TemporaryDirectory(prefix="confenge-family-gate-") as tmp:
        root = Path(tmp)
        _green_fixture_root(root)
        _publish(root, "/metodologia-inteligencia/", ATTRIBUTED_CTA_ONLY)
        with patch("scripts.site.inbound_gates.load_family_registry", return_value=registry):
            before = gate_conversion(root, now="2026-10-31")
            after = gate_conversion(root, now="2026-11-01")
    assert before.ok and any(f.reason == "terminal_action_debt" for f in before.findings)
    assert not after.ok and any(f.reason == "terminal_action_debt_expired" for f in after.findings)


def test_every_exemption_carries_a_written_reason_and_an_owner():
    from scripts.site.inbound_gates import MIN_WRITTEN_REASON, load_family_registry

    registry = load_family_registry()
    assert registry["fail_closed"] is True
    for family in registry["families"]:
        if family["terminal_action"] == "none":
            assert family["profile"] == "trust_or_legal", family["id"]
            assert len(family["exemption_reason"]) >= MIN_WRITTEN_REASON, family["id"]
        for entry in family.get("debt") or []:
            assert isinstance(entry["owner_issue"], int), entry
            assert len(entry["reason"].strip()) >= MIN_WRITTEN_REASON, entry
            assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", entry["expires_at"]), entry
        for entry in family.get("priced_reference_routes") or []:
            assert len(entry["reason"].strip()) >= MIN_WRITTEN_REASON, entry


def test_report_lists_every_exempt_route_with_its_reason():
    report = gate_conversion()
    assert not any(
        finding.path in {
            "ferramentas/limite-acrescimos-supressoes/index.html",
            "ferramentas/checklist-reequilibrio/index.html",
        }
        and finding.reason == "missing_journey_signal"
        for finding in report.findings
    ), "#556 and #561 captures must declare their contrato journey explicitly"
    exemptions = report.stats["exemptions"]
    assert exemptions, "the report must name the exempt routes, never truncate them"
    for entry in exemptions:
        assert entry["kind"] in {"trust_or_legal", "debt", "priced_reference"}
        assert entry["reason"] and entry["reason"].strip()
        assert entry["route"].startswith("/")
    debt_routes = {e["route"] for e in exemptions if e["kind"] == "debt"}
    # #290/#305 pays only the five hub routes. Child tools and demonstratives
    # remain exact, visible debt until their own rendered action changes.
    for route in (
        "/casos/",
        "/entregas/",
        "/servicos-obras-publicas/",
        "/problemas-que-resolvemos/",
        "/ferramentas/",
        "/ferramentas/limite-acrescimos-supressoes/",
        "/ferramentas/checklist-reequilibrio/",
        # BOFU-INTEGRAL-20260919: paid with a contextual action inside <main>.
        "/ferramentas/matriz-atraso-obra/",
        "/casos/aditivo-art125-demonstrativo/",
        "/casos/medicao-glosa-demonstrativo/",
        "/metodologia-inteligencia/",
    ):
        assert route not in debt_routes, route
    for route in (
        "/casos/modelo-apresentacao-executiva-resultados/",
        "/casos/modelo-base-quantitativa-canonica/",
        "/casos/modelo-contratos-vincendos-relicitacao/",
        "/casos/modelo-mapa-compradores-publicos/",
        "/casos/modelo-mapeamento-concorrentes-publicos/",
        "/casos/modelo-painel-precos-obras-publicas/",
        "/casos/modelo-relatorio-executivo-consolidado/",
        "/casos/modelo-relatorio-inteligencia-licitacoes/",
    ):
        assert route not in debt_routes, route
    assert report.stats["family_registry"]["undeclared_routes"] == 0
    assert report.stats["family_registry"]["fail_closed"] is True


def test_registry_declaration_cannot_be_an_empty_line():
    from scripts.site.inbound_gates import (
        _bofu_service_routes,
        _validate_family_registry,
        load_family_registry,
    )

    registry = load_family_registry()
    service_routes = _bofu_service_routes()
    assert not _validate_family_registry(registry, service_routes, set(), verify_coverage=False)

    hollow = json.loads(json.dumps(registry))
    hollow["as_of"] = "nao-e-data"
    hollow["owner_issue"] = False
    hollow["families"].append(
        {
            "id": "familia-vazia",
            "visitor_job": "",
            "profile": "commercial_content",
            "terminal_action": "none",
            "match": {"prefix": "/familia-vazia/"},
            "gate_coverage": {"conversion": "none", "copy": "none", "accessibility": "none"},
            "declared_at": "nao-e-data",
            "debt": [{"route": "/outra/", "reason": "", "expires_at": "x"}],
        }
    )
    reasons = {
        f.reason
        for f in _validate_family_registry(
            hollow, service_routes, set(), verify_coverage=False
        )
    }
    for reason in (
        "registry_as_of_invalid",
        "registry_owner_issue_invalid",
        "family_visitor_job_missing",
        "family_owner_issue_missing",
        "family_declared_at_invalid",
        "family_conversion_coverage_understated",
        "family_no_action_outside_trust",
        "debt_reason_missing",
        "debt_owner_issue_missing",
        "debt_expires_at_invalid",
        "debt_route_outside_family",
    ):
        assert reason in reasons, (reason, reasons)


def test_registry_matching_is_unambiguous_and_cannot_absorb_the_site():
    """Fail-closed means ownership cannot depend on JSON order or a root wildcard."""
    from scripts.site.inbound_gates import (
        _bofu_service_routes,
        _validate_family_registry,
        load_family_registry,
    )

    registry = load_family_registry()
    service_routes = _bofu_service_routes()

    invalid_source = json.loads(json.dumps(registry))
    service = next(f for f in invalid_source["families"] if f["id"] == "service-pillars")
    service["match"]["source"] = "qualquer-arquivo.json"

    root_prefix = json.loads(json.dumps(registry))
    home = next(f for f in root_prefix["families"] if f["id"] == "home")
    home["match"] = {"prefix": "/"}

    overlap = json.loads(json.dumps(registry))
    duplicate = json.loads(json.dumps(next(f for f in overlap["families"] if f["id"] == "home")))
    duplicate["id"] = "home-duplicated"
    overlap["families"].append(duplicate)

    blank_legal_reason = json.loads(json.dumps(registry))
    legal = next(f for f in blank_legal_reason["families"] if f["id"] == "legal-and-trust")
    legal["exemption_reason"] = " " * 30
    legal["owner_issue"] = True

    invented_service_profile = json.loads(json.dumps(registry))
    home = next(f for f in invented_service_profile["families"] if f["id"] == "home")
    home["profile"] = "service_pillar"
    home["terminal_action"] = "capture_form"

    weakened_service_source = json.loads(json.dumps(registry))
    service = next(
        f for f in weakened_service_source["families"] if f["id"] == "service-pillars"
    )
    service["profile"] = "commercial_content"
    service["terminal_action"] = "capture_form_or_whatsapp"

    unbounded_service_transition = json.loads(json.dumps(registry))
    editorial = next(
        f for f in unbounded_service_transition["families"] if f["id"] == "editorial-library"
    )
    editorial["terminal_action"] = "service_transition"

    unbounded_debt = json.loads(json.dumps(registry))
    _add_fixture_method_debt(unbounded_debt, "2099-12-31")

    cases = (
        (invalid_source, "family_match_source_invalid"),
        (root_prefix, "family_match_prefix_invalid"),
        (overlap, "family_match_overlap"),
        (blank_legal_reason, "family_exemption_reason_missing"),
        (blank_legal_reason, "family_owner_issue_missing"),
        (invented_service_profile, "family_service_profile_match_invalid"),
        (weakened_service_source, "family_service_source_profile_invalid"),
        (unbounded_service_transition, "family_service_transition_match_invalid"),
        (unbounded_debt, "debt_expiry_window_invalid"),
    )
    for payload, expected in cases:
        reasons = {
            finding.reason
            for finding in _validate_family_registry(
                payload, service_routes, set(), verify_coverage=False
            )
        }
        assert expected in reasons, (expected, reasons)


def test_declared_gate_coverage_is_verified_against_the_real_censuses():
    from scripts.site.inbound_gates import (
        _bofu_service_routes,
        _validate_family_registry,
        load_family_registry,
    )
    from scripts.site.inbound_gates import _conversion_files, is_indexable_html

    routes = set()
    for page in _conversion_files(ROOT):
        html = page.read_text(encoding="utf-8", errors="replace")
        if not is_indexable_html(html):
            continue
        rel = page.relative_to(ROOT).as_posix()
        routes.add("/" if rel == "index.html" else "/" + rel.removesuffix("index.html"))

    registry = load_family_registry()
    service_routes = _bofu_service_routes()
    assert not _validate_family_registry(registry, service_routes, routes)

    overclaimed = json.loads(json.dumps(registry))
    family = next(f for f in overclaimed["families"] if f["id"] == "editorial-library")
    family["gate_coverage"]["copy"] = "none"
    reasons = {
        f.reason for f in _validate_family_registry(overclaimed, service_routes, routes)
    }
    assert "family_gate_coverage_mismatch" in reasons, reasons


def test_semantic_query_ownership_is_complete_and_non_mutating():
    from scripts.site.inbound_gates import gate_semantic_query_ownership

    report = gate_semantic_query_ownership()
    assert report.ok is True
    assert report.stats["coverage"] == 1.0
    assert report.stats["discovered_routes"] == 19
    assert report.stats["classified_routes"] == 19
    assert report.stats["declared_conflicts"] == 3
    assert report.stats["automatic_public_mutation"] is False
    assert all(f.severity == "warn" for f in report.findings)
    assert {f.reason for f in report.findings} == {
        "declared_query_conflict_controlled"
    }


def test_bofu_buyer_decision_map_is_complete_and_non_mutating():
    from scripts.site.inbound_gates import gate_bofu_buyer_decision_map

    report = gate_bofu_buyer_decision_map()
    assert report.ok is True
    assert report.stats["coverage_percent"] == 100.0
    assert report.stats["canonical_owners"] == 13
    assert report.stats["gaps"] == 2
    assert report.stats["controllable_queue"] <= 5


def test_public_scan_survives_a_checkout_under_an_excluded_directory_name():
    """The skip list names directories inside the repo, never ancestors of it.

    Agent worktrees live at `.claude/worktrees/<agent>` and sibling checkouts at
    `../.worktrees/<name>`. Matching those names against the absolute path made
    the walk return almost nothing while every gate still reported ok, so the
    local loop could not reproduce the CI it is supposed to mirror.
    """
    import scripts.site.inbound_gates as ig

    real_root = ig.ROOT
    baseline = len(ig.public_html_files())
    assert baseline >= ig.MIN_PUBLIC_HTML_FILES

    with tempfile.TemporaryDirectory() as tmp:
        for ancestor in (".claude", ".worktrees", "node_modules", "_site"):
            nest = Path(tmp) / ancestor / "checkout"
            nest.mkdir(parents=True)
            for name in ("index.html", "conteudos/guia/index.html"):
                target = nest / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("<html><body>ok</body></html>", encoding="utf-8")
            try:
                ig.ROOT = nest
                found = {p.relative_to(nest).as_posix() for p in ig._public_scan_files()}
            finally:
                ig.ROOT = real_root
            assert "conteudos/guia/index.html" in found, (
                f"a checkout under {ancestor}/ lost its public HTML: {sorted(found)}"
            )


def test_public_scan_fails_closed_when_the_walk_collapses():
    """A collapsed scope must stop the run, never pass with an empty census."""
    import scripts.site.inbound_gates as ig

    real_root = ig.ROOT
    with tempfile.TemporaryDirectory() as tmp:
        try:
            ig.ROOT = Path(tmp)
            try:
                ig.public_html_files()
            except SystemExit as exc:
                assert "INBOUND_GATE_SCOPE_COLLAPSED" in str(exc)
            else:
                raise AssertionError("empty checkout did not fail closed")
        finally:
            ig.ROOT = real_root


def test_featured_link_to_noindex_is_empty_on_shipped_indexable_pages():
    from scripts.site.inbound_gates import _featured_noindex_from_indexable

    findings = _featured_noindex_from_indexable()
    assert findings == [], [f"{f.path}:{f.excerpt}" for f in findings]


def test_parameterized_internal_hrefs_only_documented_exceptions():
    from pathlib import Path

    from scripts.organic.canonical_hrefs import scan_public_parameterized_hrefs

    hits = scan_public_parameterized_hrefs(Path(__file__).resolve().parents[2])
    open_hits = [h for h in hits if not h.get("exception")]
    assert open_hits == [], open_hits
    allowed = {h["exception"] for h in hits}
    assert allowed <= {
        "frozen_html",
        "functional_query",
        "hash_bound_render",
        "hash_pinned_html",
    }


def test_declared_family_parent_route_answers_with_a_page_not_a_server_error():
    """/oportunidades/ is a declared family prefix and must not 403.

    The directory holds four published opportunity pages. With no `index.html`
    and nginx `autoindex off`, the parent route answered a raw
    `403 Forbidden` — an unbranded server error where the family's front door
    should be. The page is generated by
    `scripts.live_intelligence.render.render_opportunities_index_html`; this
    gate only checks the published result, so a regeneration that dropped it
    would be caught here too.

    It stays out of the index surface while its children are noindex: the
    parent must never become an indexable pointer at noindex routes.
    """
    registry = json.loads(
        (ROOT / "data/organic/public-family-registry.json").read_text(encoding="utf-8")
    )
    prefixes = {
        str((f.get("match") or {}).get("prefix") or "")
        for f in registry.get("families") or []
    }
    assert "/oportunidades/" in prefixes, "family declaration disappeared"

    index_page = ROOT / "oportunidades" / "index.html"
    assert index_page.is_file(), "/oportunidades/ has no index.html and would 403"
    html = index_page.read_text(encoding="utf-8")
    assert is_noindex(html)
    assert "<h1>" in html and "site-header" in html, "the page must be branded"

    children = sorted(
        child
        for child in (ROOT / "oportunidades").iterdir()
        if child.is_dir() and (child / "index.html").is_file()
    )
    assert children, "the family directory must still hold opportunity pages"
    for child in children:
        assert f'href="/oportunidades/{child.name}/"' in html, child.name


def test_freecad_noindex_families_cover_only_the_two_technical_routes():
    from scripts.site.inbound_gates import build_indexation_context

    context = build_indexation_context()
    expected = {
        "cad-freecad-aplicativo": {"/cad/freecad/"},
        "cad-freecad-fontes-licencas": {"/cad/freecad/creditos.html"},
    }
    for family_id, routes in expected.items():
        matched = {route for route, family in context.route_family.items()
                   if family.get("id") == family_id}
        # The literal .html prefix used by the registry must remain unitary;
        # it must not silently give a future sibling the same noindex reason.
        assert matched == routes, (family_id, matched)
        assert all(is_noindex(context.html_by_route[route]) for route in routes)
    landing = "/ferramentas/modelador-parametrico-3d/"
    assert context.route_family[landing]["id"] not in expected
    assert not is_noindex(context.html_by_route[landing])


if __name__ == "__main__":
    # simple runner
    failed = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("OK", name)
            except Exception as exc:  # noqa: BLE001
                failed += 1
                print("FAIL", name, exc)
    raise SystemExit(1 if failed else 0)
