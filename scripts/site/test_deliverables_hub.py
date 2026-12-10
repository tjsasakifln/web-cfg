"""Public contract for the indexable CONFENGE deliverables library."""

from __future__ import annotations

import hashlib
import json
import re
from urllib.parse import unquote
from html.parser import HTMLParser
from pathlib import Path

import pytest

from scripts.bofu_dominance.frozen_specs.constants import PILLARS
from scripts.bofu_dominance.frozen_specs.hashing import canonical_text_bytes
from scripts.site.public_ia import active_header_href, header_items
from scripts.site.public_navigation import (
    CANONICAL_CTA,
    FROZEN_NAV_HTML_PATHS,
    CANONICAL_NAV_ITEMS,
    audit_public_navigation_tree,
    promote_public_navigation,
)
from scripts.site.shell_nav import HASH_BOUND_EDITORIAL_FILES, value_first_cta_contract
from scripts.site.test_brand_contract import _unique_head_meta_content
from scripts.site.test_report_model_599 import (
    _assert_no_scope_contradictions,
    _visible_text,
)


ROOT = Path(__file__).resolve().parents[2]
ROUTE = "/entregas/"
CANONICAL = f"https://confenge.com.br{ROUTE}"
PAGE = ROOT / "entregas" / "index.html"
CATALOG_DATA = PAGE.with_name("catalog-data.js")
REPORT_ROUTE = "/casos/modelo-relatorio-inteligencia-licitacoes/"
REPORT = ROOT / REPORT_ROUTE.strip("/") / "index.html"
# Ascending value ladder, anchored on the published R$ 599 report.
LADDER_ROUTES = [
    REPORT_ROUTE,
    "/casos/modelo-base-quantitativa-canonica/",
    "/casos/modelo-apresentacao-executiva-resultados/",
    "/casos/modelo-mapa-compradores-publicos/",
    "/casos/modelo-contratos-vincendos-relicitacao/",
    "/casos/modelo-mapeamento-concorrentes-publicos/",
    "/casos/modelo-painel-precos-obras-publicas/",
    "/casos/modelo-relatorio-executivo-consolidado/",
]
EXPECTED_NAV = [item["label"] for item in header_items()]
LEGACY_NAV = [
    "Serviços",
    "Problemas que resolvemos",
    "Conteúdos",
    "Ferramentas",
    "Especialista",
]
APPROVED_PRECAMPAIGN_NAV = [
    "Projetos",
    "Serviços",
    "Obras públicas",
    "Como trabalhamos",
    "Empresa",
]


class _NavParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_desktop = False
        self.capture = False
        self.buf: list[str] = []
        self.labels: list[str] = []
        self.grouped = False
        self.nav_label = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        ad = {key: (value or "") for key, value in attrs}
        if tag == "nav" and "desktop-nav" in ad.get("class", "").split():
            self.in_desktop = True
        elif self.in_desktop and tag == "details" and "nav-group" in ad.get("class", "").split():
            self.grouped = True
        elif self.in_desktop and tag == "a":
            self.capture = not self.grouped or ad.get("data-nav-primary") == "true"
            self.nav_label = ad.get("data-nav-label", "")
            self.buf = []

    def handle_endtag(self, tag: str) -> None:
        if self.capture and tag == "a":
            self.labels.append(self.nav_label or re.sub(r"\s+", " ", "".join(self.buf)).strip())
            self.capture = False
        elif self.in_desktop and tag == "nav":
            self.in_desktop = False

    def handle_data(self, data: str) -> None:
        if self.capture:
            self.buf.append(data)


def _html(path: Path = PAGE) -> str:
    return path.read_text(encoding="utf-8")


def _desktop_labels(path: Path) -> list[str]:
    parser = _NavParser()
    parser.feed(_html(path))
    return parser.labels


def _jsonld_graph() -> list[dict]:
    html = _html()
    scripts = re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', html, flags=re.DOTALL
    )
    assert scripts, "deliverables hub JSON-LD missing"
    data = json.loads(scripts[0])
    return data.get("@graph", [])


def test_hub_is_direct_indexable_html_without_friction() -> None:
    html = _html()
    lowered = html.casefold()
    assert PAGE.is_file()
    assert '<main id="conteudo">' in html
    assert f'<link href="{CANONICAL}" rel="canonical"/>' in html
    assert (
        '<meta content="index,follow,max-image-preview:large,max-snippet:-1,'
        'max-video-preview:-1" name="robots"/>' in html
    )
    for forbidden in ("<dialog", ".pdf", "download=", "cadastre"):
        assert forbidden not in lowered
    # Details are progressive disclosure for dense scope and the alphabetical
    # index; their summaries are present in the direct HTML and never gate the
    # published example routes or the terminal capture.
    assert lowered.count("<details") == lowered.count("<summary")
    # Issue #290 gives the hub a terminal capture. The library still must not be
    # gated: exactly one form, and it opens only after the last published example.
    assert lowered.count("<form") == 1, "the hub takes one terminal capture, not a gate"
    form_at = lowered.index("<form")
    last_offer_at = lowered.rindex('id="entrega-08"')
    assert form_at > last_offer_at, "capture must not sit above the published examples"
    assert 'action="/.netlify/functions/lead"' in lowered
    assert html.count("<h1") == 1
    assert html.count('class="vitrine-item') >= 8
    assert "54 entregas" not in html
    assert "R$ 39.800" not in html


def test_progressive_catalog_never_serializes_false_integrity_conclusions() -> None:
    html = _html().casefold()
    client_data = CATALOG_DATA.read_text(encoding="utf-8").casefold()
    for forbidden in (
        "no_match_confirmed",
        "empresa limpa",
        "empresa idônea",
        "empresa idonea",
        "nada consta",
    ):
        assert forbidden not in f"{html}\n{client_data}"
    assert "data-exclusion=" not in html
    assert "confenge.public-deliverable-catalog/1.1" in client_data
    # The browser payload contains only the eight visitor-facing offers. The
    # internal 54-item state inventory remains in its governed source, but is
    # not shipped as a public maturity dashboard.
    assert all(f'"cfg-d{number:02d}"' in client_data for number in range(1, 9))
    assert '"cfg-d09"' not in client_data
    assert "validate" not in client_data
    assert "blocked" not in client_data


def test_progressive_catalog_controls_keep_a_mobile_touch_target() -> None:
    css = (PAGE.with_name("styles.css")).read_text(encoding="utf-8")
    # Onda 2 da campanha 02 (2026-09-17): o indice pela decisao e um page-index
    # regrado e o esquema ilustrativo de cada servico abre por um summary
    # aninhado em details; os alvos de toque continuam declarados na folha da
    # rota, nos seletores que a composicao realmente usa.
    for selector, minimum in (
        (r"\.offer-decision-nav a", 52),
        (r"\.capability-group__schema-details>summary", 44),
    ):
        rule = re.search(rf"{selector}\{{([^}}]+)\}}", css)
        assert rule, selector
        assert f"min-height:{minimum}px" in rule.group(1)


@pytest.mark.parametrize(
    "attribute,key",
    [("name", "description"), ("property", "og:title"), ("property", "og:description")],
)
def test_metadata_reader_accepts_attribute_order_and_decodes_entities(attribute: str, key: str) -> None:
    for meta in (
        f'<meta content="Entregas &amp; ofertas" {attribute}="{key}"/>',
        f"<meta {attribute}='{key}' content='Entregas &amp; ofertas'>",
        f'<META {attribute.upper()}="{key}" data-extra="allowed" CONTENT="Entregas &amp; ofertas">',
    ):
        assert _unique_head_meta_content(f"<head>{meta}</head>", key, attribute=attribute) == "Entregas & ofertas"


@pytest.mark.parametrize(
    "attribute,key",
    [("name", "description"), ("property", "og:title"), ("property", "og:description")],
)
def test_metadata_reader_rejects_missing_duplicate_or_ambiguous_metadata(attribute: str, key: str) -> None:
    correct = f'<meta {attribute}="{key}" content="Entregas e ofertas">'
    other_attribute = "property" if attribute == "name" else "name"
    for html in (
        "<head></head>",
        correct,
        f"<head>{correct}",
        f"<head>{correct}{correct}</head>",
        f"<head>{correct}</head><head></head>",
        f"<head></head><body>{correct}</body>",
        f'<head><meta {attribute}="{key}" content="Primeiro" content="Segundo"></head>',
        f'<head><meta {attribute}="{key}" {attribute}="outro" content="Entregas"></head>',
        f'<head><meta {attribute}="{key}" {other_attribute}="outro" content="Entregas"></head>',
        f'<head><meta {attribute}="{key}"></head>',
        f'<head><meta {attribute}="{key}" content=""></head>',
    ):
        with pytest.raises(AssertionError):
            _unique_head_meta_content(html, key, attribute=attribute)


def test_public_ia_separates_engineering_services_examples_and_priced_offers() -> None:
    """Internal portfolio state remains governed without becoming buyer copy."""
    html = _html()
    registry = json.loads(
        (ROOT / "data/commercial/deliverables-registry.v1.json").read_text(
            encoding="utf-8"
        )
    )
    deliverables = registry["deliverables"]
    expected_states = {"PUBLISHED": 8, "VALIDATE": 44, "BLOCKED": 2}

    assert registry["catalog_count"] == len(deliverables) == 54
    assert {
        state: sum(row["public_state"] == state for row in deliverables)
        for state in expected_states
    } == expected_states

    visible = _visible_text(html)
    h1 = _visible_text(re.search(r"<h1[^>]*>.*?</h1>", html, re.DOTALL).group(0))
    assert all(term in h1 for term in ("entregas", "engenharia"))
    assert all(term in visible for term in ("serviço", "exemplo", "oferta"))
    assert all(term in visible for term in ("projetos", "compatibilização", "orçamentos"))
    assert "54 frentes de trabalho" not in visible
    assert "rol taxativo" not in visible
    assert "em validação" not in visible
    assert "bloqueada" not in visible

    title = re.search(r"<title>([^<]+)</title>", html).group(1)
    description = _unique_head_meta_content(html, "description", attribute="name")
    og_title = _unique_head_meta_content(html, "og:title")
    og_description = _unique_head_meta_content(html, "og:description")
    # Metadata describes the page's three public concepts without exporting
    # the internal inventory or implying that examples are client cases.
    assert all(term in title.casefold() for term in ("entregas", "ofertas", "confenge"))
    assert title.endswith("| CONFENGE")
    for surface in (description, og_title, og_description):
        assert "54" not in surface
        assert "rol taxativo" not in surface.casefold()

    graph = _jsonld_graph()
    collection = next(node for node in graph if node.get("@type") == "CollectionPage")
    item_list = next(node for node in graph if node.get("@type") == "ItemList")
    assert all(term in collection["name"].casefold() for term in ("entregas", "ofertas"))
    assert all(term in item_list["name"].casefold() for term in ("ofertas", "confenge"))
    assert item_list["numberOfItems"] == len(item_list["itemListElement"]) == 8

    primary_ids = re.findall(
        r'<article class="vitrine-item[^>]*data-deliverable-id="([^"]+)"', html
    )
    assert primary_ids == [f"CFG-D{number:02d}" for number in range(1, 9)]

    assert 'class="capability-item' not in html


def test_each_published_offer_has_one_primary_representation_with_essential_terms() -> None:
    html = _html()
    primary = re.findall(
        r'<article class="vitrine-item[^>]*data-primary-offer="true"[^>]*>'
        r"[\s\S]*?</article>",
        html,
    )

    assert len(primary) == 8
    assert "compare-table" not in html
    assert "eight-hub__item" not in html
    for card in primary:
        visible = _visible_text(card)
        for label in (
            "situação",
            "decisão",
            "informações necessárias",
            "trabalho incluído",
            "saída",
            "prazo",
            "preço",
            "pacote e crédito",
        ):
            assert label in visible, label
        # Campanha POS-REDESIGN-FECHAMENTO-20260918 (G02-09): ate 29504afa8 este
        # teste cobrava `assert "oferta publicada" in visible` por cartao; o
        # kicker saiu e a publicacao passou a ser dita uma vez, no cabecalho da
        # secao ("Ofertas com preço publicado", cobrado em
        # test_hub_is_honest_about_every_published_example). O que agora
        # garante a honestidade por cartao e o bloco de preco no cabecalho do
        # cartao (<p class="vitrine-item__price">, rotulo "Preço" + valor), que
        # so existe porque a oferta esta publicada; um cartao sem ele reprova
        # (contraprova em test_card_without_price_block_fails).
        assert re.search(
            r'<p class="vitrine-item__price"><span>Preço</span><strong>[^<]*R\$[^<]+</strong></p>', card
        ), "cartao de oferta publicada sem bloco de preco"
        # O que continua proibido por cartao e o token interno da maquina de
        # estados ("oferta publicada · PUBLISHED"): o visitante nao consome o
        # nosso estado interno.
        assert "published" not in visible.lower(), (
            "internal state token PUBLISHED is visible on a public offer card"
        )
        assert "oferta publicada" not in visible.lower(), (
            "G02-09: o kicker por cartao voltou; a publicacao e dita uma vez no cabecalho da secao"
        )
        assert 'aria-label="Ver o demonstrativo sintético de ' in card
        assert 'aria-label="Pedir análise de ' in card



def test_hero_eyebrow_is_not_internal_catalog_jargon() -> None:
    """Front D: a primeira linha do hub nomeia o que o visitante encontra.

    "Vitrine comercial" e vocabulario de catalogo interno: descreve como a
    empresa organiza a pagina, nao a utilidade de quem chega. O sobrenome tem
    de citar entregas ou exemplos, que sao as duas coisas que a rota publica.
    """
    html = _html()
    eyebrow = re.search(r'<p class="eyebrow">([^<]+)</p>', html)
    assert eyebrow is not None, "hero eyebrow missing"
    text = eyebrow.group(1)
    # Regra substituida (campanha 2026-09-10): exigir a palavra "entrega" ou
    # "exemplo" no rotulo forcava vocabulario de catalogo na primeira linha --
    # foi assim que "Entregas inspecionaveis" passou, sendo exatamente uma das
    # frases que a campanha manda tirar. O que se exige agora e mais proximo da
    # intencao original: nada de vocabulario de administracao do catalogo, e o
    # rotulo tem de nomear o que o visitante encontra ou recebe.
    lowered = text.casefold()
    for jargon in ("vitrine", "catálogo", "portfólio", "inspecionáveis", "acervo"):
        assert jargon not in lowered, text
    assert re.search(r"entrega|exemplo|recebe|serviço|precisa", text, re.IGNORECASE), text

def test_progressive_catalog_css_does_not_block_first_paint() -> None:
    html = _html()
    # The retired progressive stylesheet is deleted, not merely unlinked.
    assert not PAGE.with_name("catalog.css").exists()
    assert '<link data-catalog-css' not in html
    assert "/entregas/catalog.css" not in html
    assert "/entregas/catalog-bootstrap.js" not in html
    assert "/entregas/catalog-data.js" not in html
    assert "/entregas/catalog.js" not in html
    base_css = (PAGE.with_name("styles.css")).read_text(encoding="utf-8")
    assert ".offer-decision-nav a" in base_css
    assert ".capability-group__schema-details>summary" in base_css
    assert "min-height:44px" in base_css


def test_card_without_price_block_fails() -> None:
    """G02-09 contraprova: retirar o bloco de preco de um cartao reprova o hub."""
    html = _html()
    card = re.search(
        r'<article class="vitrine-item[^>]*data-primary-offer="true"[^>]*>[\s\S]*?</article>', html
    )
    assert card
    price = re.search(r'<p class="vitrine-item__price">.*?</p>', card.group(0))
    assert price
    mutated = card.group(0).replace(price.group(0), "", 1)
    assert mutated != card.group(0)
    # O rotulo generico "preço" ainda aparece no corpo do cartao ("O que este
    # preço remunera"); e o bloco do cabecalho, com rotulo e valor em R$, que a
    # asserção por cartao cobra, e ele some com a mutacao.
    assert not re.search(
        r'<p class="vitrine-item__price"><span>Preço</span><strong>[^<]*R\$[^<]+</strong></p>', mutated
    )


def test_hub_is_honest_about_every_published_example() -> None:
    html = _html()
    for phrase in (
        # Regra substituida (campanha 2026-09-10): a frase anterior liderava pelo
        # DOCUMENTO ("terminam em documentos utilizaveis") em vez da aplicacao do
        # trabalho. O que o hub tem de dizer, antes das ofertas com preco, e para
        # que serve a engenharia que a CONFENGE realiza.
        "Projetos para orientar a execução, orçamentos para contratar com critério",
        "Ofertas com preço publicado",
        "Os preços e condições pertencem somente às ofertas que os exibem",
        "Radar de Licitações Prioritárias",
        "R$ 599 por unidade",
        "R$ 599 a R$ 3.750",
    ):
        assert phrase in html
    for route in LADDER_ROUTES:
        assert f'href="{route}"' in html, route
    library = re.sub(r"(?is)<form\b.*?</form>", "", html).casefold()
    assert "em breve" not in library
    assert "as 54 entregáveis" not in library
    assert "rol taxativo" not in library
    assert "r$ 39.800" not in library
    cards = re.findall(r'<article class="vitrine-item', html)
    assert len(cards) == 8
    primary_block = re.search(
        r'<div class="vitrine-items">(.*?)</div>\s*'
        r'<section class="offer-value-ladder"[^>]*data-offer-ladder=',
        html,
        re.DOTALL,
    ).group(1)
    assert "em validação" not in primary_block.casefold()
    assert "bloqueada" not in primary_block.casefold()
    for number in range(1, 9):
        assert f'id="entrega-0{number}"' in html
    assert 'id="entrega-09"' not in html


def test_every_example_uses_the_same_action_label() -> None:
    """Each offer CTA names the unit; identical uncontextual copy is forbidden."""
    html = _html()
    assert html.count("Consultar o exemplo completo") == 0
    assert "Consultar o relatório completo" not in html
    for name in (
        "Radar de Licitações Prioritárias",
        "Base de Mercado para Expansão",
        "Síntese Executiva de Expansão",
        "Mapa de Órgãos com Maior Potencial",
        "Radar de Contratos Próximos da Renovação",
        "Mapa de Concorrentes Relevantes",
        "Referências de Preços de Obras Públicas",
        "Plano Executivo de Expansão",
    ):
        # #475 requires every synthetic example to be explicitly labelled as such.
        # #484's per-card layout does not have room for "Abrir sintético: {name}"
        # on the CTA itself without wrapping the button row; the label survives
        # as an explicit, per-item honesty marker in the page's structured data.
        assert f"{name} — exemplo sintético" in html, name
        assert f"Ver o demonstrativo sintético de {name}" in html, name
        assert f"Pedir análise de {name}" in html, name


def test_synthetic_disclosure_does_not_relabel_real_price_or_credit_terms() -> None:
    """Synthetic labels qualify the demonstrative link, never the actual offer terms."""

    html = _html()
    for number in range(1, 9):
        card = re.search(
            rf'id="entrega-0{number}"[\s\S]*?(?=<article class="vitrine-item"|<!-- GENERATED:PUBLIC-CATALOG:END -->)',
            html,
        )
        assert card, number
        credit = re.search(r'class="vitrine-item__credit">([\s\S]*?)</p>', card.group(0))
        assert credit and not re.search(r"sint[eé]tic", _visible_text(credit.group(1)), re.I), number
        assert re.search(r'aria-label="[^"]*(?:sint[eé]tico|sint[eé]tica)[^"]*"', card.group(0), re.I), number


def test_the_library_has_one_name_across_its_own_surfaces() -> None:
    html = _html()
    title = re.search(r"<title>([^<]*)</title>", html).group(1)
    h1 = re.sub(r"<[^>]+>", " ", re.search(r"<h1[^>]*>(.*?)</h1>", html, re.DOTALL).group(1))
    breadcrumb = re.search(r'class="breadcrumbs container">(.*?)</nav>', html, re.DOTALL).group(1)
    assert all(term in title.casefold() for term in ("entregas", "ofertas", "confenge"))
    assert all(term in h1.casefold() for term in ("entregas", "engenharia"))
    assert "Entregas" in breadcrumb
    assert "Exemplos de entregas da CONFENGE" not in html
    # The entry example carries the canonical #343 name here, on its own page and in JSON-LD.
    report = _html(REPORT)
    for surface in (html, report):
        assert "Radar de Licitações Prioritárias" in surface
    assert "Modelo de relatório de inteligência" not in report


def test_services_precede_the_eight_decidable_offers_without_internal_roll() -> None:
    """Service explanation and complete offer cards replace the maturity roll."""
    html = _html()
    showcase = re.search(
        r'<div class="vitrine-items">(.*?)<dl class="compare-ladder-figures">',
        html,
        flags=re.DOTALL,
    )
    assert showcase, "no published-offer showcase"
    surface = showcase.group(0)
    assert html.index('id="servicos-e-entregas"') < html.index('id="enquadrar"')
    # O indice pela decisao carrega tambem a classe page-index (onda 2).
    assert html.index('class="offer-decision-nav') < html.index('id="entrega-01"')
    decision_nav = re.search(r'<nav class="offer-decision-nav[^"]*".*?</nav>', html, re.DOTALL)
    assert decision_nav, "early offer decision navigation missing"
    # These anchors land on authorized public offer cards, not on the separate
    # /casos/ demonstrative examples. Their framing must not imply synthetic data.
    nav_text = _visible_text(decision_nav.group(0)).casefold()
    assert 'href="#entrega-' in decision_nav.group(0)
    assert "sintét" not in nav_text
    assert 'id="rol-taxativo"' not in html
    assert "compare-table" not in html
    for price in ("R$ 599", "R$ 690", "R$ 890", "R$ 1.200", "R$ 1.450", "R$ 1.900", "R$ 2.400", "R$ 3.750"):
        assert price in surface, price
    for route in LADDER_ROUTES:
        assert surface.count(f'href="{route}"') == 1, route
    assert surface.count('data-primary-offer="true"') == len(LADDER_ROUTES)
    for label in ("Situação", "Decisão", "Informações necessárias", "Trabalho incluído", "Saída", "Prazo"):
        assert surface.count(f"<dt>{label}</dt>") == len(LADDER_ROUTES), label


def test_bundle_arithmetic_is_derived_from_the_primary_offer_cards() -> None:
    """The package total excludes the declared R$ 599 standalone offer."""
    html = _html()
    cards = re.findall(
        r'<article class="vitrine-item[^>]*data-primary-offer="true"[^>]*>'
        r"([\s\S]*?)</article>",
        html,
    )
    assert len(cards) == len(LADDER_ROUTES)

    def card_price(card: str) -> int:
        price_node = re.search(r'class="vitrine-item__price".*?</p>', card, re.DOTALL)
        assert price_node, card
        prices = re.findall(r"R\$\s*([\d.]+)", price_node.group(0))
        assert len(prices) == 1, card
        return int(prices[0].replace(".", ""))

    standalone = [card for card in cards if "único sem o crédito" in card]
    credited = [card for card in cards if "se ele for contratado em até 60 dias" in card]
    assert len(standalone) == 1
    assert card_price(standalone[0]) == 599
    assert len(credited) == 7

    units_total = sum(card_price(card) for card in credited)
    bundle_total = 8_000
    assert units_total == 12_280
    assert units_total - bundle_total == 4_280
    assert f"R$ {units_total:,.0f}".replace(",", ".") in html
    assert f"R$ {bundle_total:,.0f}".replace(",", ".") in html
    assert f"R$ {units_total - bundle_total:,.0f}".replace(",", ".") in html


def test_the_credit_rule_is_coherent_across_the_eight() -> None:
    html = _html()
    credit = "se ele for contratado em até 60 dias"
    assert html.count(credit) >= len(LADDER_ROUTES) - 1
    entry = re.search(
        r'<article[^>]+id="entrega-01".*?</article>', html, flags=re.DOTALL
    ).group(0)
    assert "Relatório avulso, à parte e fora do Diagnóstico" in entry
    assert "Primeiro exemplo publicado" not in html
    assert "R$ 599 por unidade" in entry


def test_hub_states_the_bundle_without_replacing_the_unit_prices() -> None:
    html = _html()
    assert 'href="/diagnostico-b2g-expansao/"' in html
    # Ladder arithmetic authorised in docs/stories/story-deliverable-models-value-ladder.md
    assert html.count("R$ 8.000") >= 3
    assert "R$ 12.280" in html
    assert "R$ 4.280" in html
    assert "R$ 599 a R$ 3.750" in html
    for price in (
        "R$ 599",
        "R$ 690",
        "R$ 890",
        "R$ 1.200",
        "R$ 1.450",
        "R$ 1.900",
        "R$ 2.400",
        "R$ 3.750",
    ):
        assert price in html, price


def test_hub_and_report_share_the_versioned_delivery_scope() -> None:
    # The scope linter below owns the wording of the published eight examples.
    # Catalogue numbers 01..54 and the matching form select are identifiers, not
    # promises about how many opportunities a report will contain.
    full_html = _html()
    hub_scope_html = re.sub(
        r"(?s)<!-- GENERATED:PUBLIC-CATALOG:START -->.*?<!-- GENERATED:PUBLIC-CATALOG:END -->",
        "",
        full_html,
    )
    hub_scope_html = re.sub(r"(?is)<form\b.*?</form>", "", hub_scope_html)
    d01_credit = re.search(
        r'id="entrega-01"[\s\S]*?class="vitrine-item__credit">(.*?)</p>',
        full_html,
    )
    assert d01_credit, "D01 scope disclosure missing"
    hub_main = re.search(r"(?is)<main\b[^>]*>.*?</main>", hub_scope_html)
    report_main = re.search(r"(?is)<main\b[^>]*>.*?</main>", _html(REPORT))
    assert hub_main and report_main, "scope linter requires the visitor main content"
    hub_text = _visible_text(hub_main.group(0) + d01_credit.group(1))
    report_text = _visible_text(report_main.group(0))

    required_hub_scope = (
        "editais abertos localizados pela confenge",
        "a confenge busca os editais abertos no raio informado",
        "a quantidade depende das licitações publicadas",
        "a profundidade é a máxima permitida pelas informações da empresa",
    )

    for phrase in required_hub_scope:
        assert phrase in hub_text

    # A origem dos editais é uma limitação material do próprio D01, não
    # uma menção incidental em outra parte do hub.
    d01_scope_text = _visible_text(d01_credit.group(1))
    assert required_hub_scope[0] in d01_scope_text

    for text in (hub_text, report_text):
        _assert_no_scope_contradictions(text)
        assert "quantidade de oportunidades e documentos, escopo e prazo" not in text


def test_schema_describes_the_full_collection_and_breadcrumb() -> None:
    graph = _jsonld_graph()
    types = {node.get("@type") for node in graph}
    assert {"CollectionPage", "ItemList", "BreadcrumbList"}.issubset(types)
    collection = next(node for node in graph if node.get("@type") == "CollectionPage")
    item_list = next(node for node in graph if node.get("@type") == "ItemList")
    breadcrumb = next(node for node in graph if node.get("@type") == "BreadcrumbList")
    assert collection["url"] == CANONICAL
    assert item_list["numberOfItems"] == len(LADDER_ROUTES)
    assert len(item_list["itemListElement"]) == len(LADDER_ROUTES)
    assert item_list["itemListElement"][0]["url"].endswith(REPORT_ROUTE)
    listed = [entry["url"] for entry in item_list["itemListElement"]]
    for route in LADDER_ROUTES:
        assert any(url.endswith(route) for url in listed), route
    assert breadcrumb["itemListElement"][-1]["item"] == CANONICAL
    schema_day = str(collection["dateModified"])[:10]
    rewrite_day = "2026-08-28"
    assert schema_day >= rewrite_day, (
        f"CollectionPage.dateModified {schema_day} is older than the eight-offer rewrite {rewrite_day}"
    )
    sitemap_xml = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    sitemap_match = re.search(
        r"<loc>https://confenge.com.br/entregas/</loc>\s*<lastmod>([^<]+)</lastmod>",
        sitemap_xml,
    )
    assert sitemap_match, "/entregas/ missing lastmod in sitemap.xml"
    sitemap_day = sitemap_match.group(1)[:10]
    assert schema_day == sitemap_day, (
        f"CollectionPage.dateModified {schema_day} != sitemap /entregas/ lastmod {sitemap_day}"
    )


def _assert_home_delivery_contract(home: str, home_css: str) -> None:
    assert '<link href="/entregas/styles.css" rel="stylesheet"/>' not in home
    assert 'data-home-deliverables-critical=""' in home
    # The first fold must retain its own critical responsive layout; concrete
    # deliverables are verified in the current corporate engineering journey.
    crit = re.search(r'<style data-home-deliverables-critical=""[^>]*>([\s\S]*?)</style>', home)
    assert crit, "bloco critico inline ausente"
    critical_css = crit.group(1)
    for selector in (".home-opening{", ".home-opening__grid{", ".home-opening h1{", ".home-opening__sheet{"):
        assert selector in critical_css, selector
    responsive = re.search(r'@media \(max-width:900px\)\{([^\n]+)', critical_css)
    assert responsive and ".home-opening__grid{grid-template-columns:1fr}" in responsive.group(1)
    for selector in (".home-conduction__flow{", ".home-evidence__grid{", "@media (max-width:900px)", "@media (max-width:620px)"):
        assert selector in home_css, selector
    deliverable = re.search(r'<section\b[^>]*id="entregas"[^>]*>.*?</section>', home, re.S)
    assert deliverable, "home must explain concrete deliverables and their use"
    block = deliverable.group(0)
    text = _visible_text(block).lower()
    assert 'data-section-archetype="content_editorial"' in block
    articles = re.findall(r"<article>.*?</article>", block, re.S)
    assert len(articles) == 3
    for term in ("projetos", "planilhas", "relatórios", "laudos", "pareceres", "dossiês", "dimensionamento", "critérios de medição"):
        assert term in text, term
    assert not re.search(r"banheiro|10 cm|6,84|exemplo demonstrativo", text)
    assert "/casos/" not in block, "educational examples are not institutional proof"
    for destination in ("/projetos/coordenacao-multidisciplinar/", "/entregas/", "/quantitativos-orcamento-obras/"):
        assert f'href="{destination}"' in block
    conduction = re.search(r'<section\b[^>]*id="como-conduzimos"[^>]*>.*?</section>', home, re.S)
    assert conduction
    flow = re.search(r'<ol class="home-conduction__flow">.*?</ol>', conduction.group(0), re.S)
    assert flow and len(re.findall(r"<li>", flow.group(0))) == 4
    conduction_text = _visible_text(conduction.group(0)).lower()
    for term in ("necessidade", "definir o trabalho", "conduzir e integrar", "entregar para a decisão"):
        assert term in conduction_text, term
    assert 'href="/servicos/"' in home and 'href="/projetos/"' in home
    archetypes = re.findall(r'data-section-archetype="([^"]+)"', home)
    assert 6 <= len(archetypes) <= 8, archetypes
    assert len(set(archetypes)) >= 5, archetypes
    assert {"hero_split", "delivery_flow", "content_editorial", "sector_editorial", "service_index", "authority_editorial", "cta_formal"} <= set(archetypes)
    assert archetypes.index("service_index") < archetypes.index("delivery_flow") < archetypes.index("content_editorial")
    services = re.search(r'<section\b[^>]*data-section-archetype="service_index"[^>]*>.*?</section>', home, re.S)
    assert services and 'data-cta-id="home-service-public-works"' in services.group(0)
    assert 'href="/servicos-obras-publicas/"' in services.group(0)
    assert services.start() < conduction.start() < deliverable.start()
    fronts = set(re.findall(r'data-cta-id="([^"]+)"', services.group(0)))
    assert fronts - {"home-market-intelligence"} == {
        "home-valuation-offer",
        "home-tools-cad",
        "home-tools-ifc",
        "home-tools-budget",
        "home-tools-beam",
        "home-open-planilhas",
        "home-resource-guides",
        "home-resource-radar",
        "home-service-projects",
        "home-private-quantities-budget",
        "home-service-inspection",
        "home-service-expert-evidence",
        "home-service-valuation",
        "home-service-sst",
        "home-service-public-works",
        "home-project-concreto",
        "home-project-metalica",
        "home-project-eletrico",
        "home-project-hidrossanitario",
        "home-project-terceirizacao",
    }
    assert re.search(
        r'<a\b(?=[^>]*data-cta-id="home-valuation-offer")(?=[^>]*href="/avaliacao-imoveis-urbanos/")[^>]*>',
        services.group(0),
    ), "o destaque da avaliação deve ir diretamente à oferta canônica"
    extra = re.search(r'<p class="home-services__all">.*?</p>', home, re.S)
    assert extra, "home deve manter o atalho discreto de inteligência de mercado"
    extra_ctas = re.findall(r'data-cta-id="([^"]+)"', extra.group(0))
    assert extra_ctas == ["home-market-intelligence"]
    assert 'href="/inteligencia/"' in extra.group(0)


def test_home_keeps_deliverables_concrete_inside_the_corporate_journey() -> None:
    _assert_home_delivery_contract(_html(ROOT / "index.html"), _html(ROOT / "assets/home-10x.css"))


def test_home_delivery_contract_rejects_lost_substance_or_responsive_layout() -> None:
    home, css = _html(ROOT / "index.html"), _html(ROOT / "assets/home-10x.css")
    for old, new in (("Relatórios", "Objetos"), ('href="/projetos/coordenacao-multidisciplinar/"', 'href="/x/"'), (".home-opening__grid{grid-template-columns:1fr}", ".home-opening__grid{grid-template-columns:2fr}")):
        assert old in home
        with pytest.raises(AssertionError):
            _assert_home_delivery_contract(home.replace(old, new), css)


def test_new_surfaces_do_not_mutate_the_frozen_runtime() -> None:
    brand = json.loads((ROOT / "data/site/brand.json").read_text(encoding="utf-8"))
    labels = [item["label"] for item in brand["navigation"]["desktop"]]
    assert labels == EXPECTED_NAV
    for path in (ROOT / "index.html", ROOT / "servicos" / "index.html"):
        assert _desktop_labels(path) == EXPECTED_NAV, path
    nav_source = (ROOT / "js/modules/nav.js").read_text(encoding="utf-8")
    assert "Promote the public deliverables library" not in nav_source
    assert "toolsLink.textContent = 'Entregas'" not in nav_source
    script_hash = hashlib.sha256((ROOT / "script.js").read_bytes()).hexdigest()
    frozen_hashes = json.loads(
        (ROOT / "data/bofu-dominance/frozen-specs/hashes.json").read_text(
            encoding="utf-8"
        )
    )
    # Founder decision 2026-10-29 authorizes the conversion revision in PR #758:
    # nav.js preserves the article's first-touch origin and preselects the
    # validated journey even when session storage is denied. The regression
    # cases live in tests/attribution/test_stale_need_context.mjs. The reviewed
    # assembly is recaptured in the single hashes.json authority; historical
    # BOFU page hashes and form/CDN/price protections remain unchanged.
    assert script_hash == frozen_hashes["forbidden"]["script.js"]
    # 2026-09-16: pillars released by the founder's capture decision carry the
    # promoted nav like every mutable route and are no longer frozen for the
    # navigation promotion; the ones still frozen keep the legacy contract.
    for pillar in PILLARS:
        frozen = ROOT / pillar["html_rel"]
        if pillar["html_rel"] in FROZEN_NAV_HTML_PATHS:
            assert _desktop_labels(frozen) == LEGACY_NAV, frozen
            assert promote_public_navigation(
                _html(frozen), relative_path=pillar["html_rel"]
            ) == _html(frozen)
        elif pillar["html_rel"] in HASH_BOUND_EDITORIAL_FILES:
            assert _desktop_labels(frozen) == APPROVED_PRECAMPAIGN_NAV, frozen
            assert hashlib.sha256(canonical_text_bytes(frozen.read_bytes())).hexdigest() == (
                frozen_hashes["forbidden"][pillar["html_rel"]]
            ), frozen
            projected = _NavParser()
            projected.feed(
                promote_public_navigation(
                    _html(frozen), relative_path=pillar["html_rel"]
                )
            )
            assert projected.labels == EXPECTED_NAV, frozen
        else:
            assert _desktop_labels(frozen) == EXPECTED_NAV, frozen
    for path in (ROOT / "index.html", PAGE):
        footer = _html(path).split('<footer class="site-footer">', 1)[1]
        assert 'href="/ferramentas/"' in footer


def test_public_artifact_navigation_promotion_is_ordered_and_fail_closed(
    tmp_path: Path,
) -> None:
    legacy = """<header>
    <nav class="desktop-nav"><a href="/#atuacao">Atuação</a><a href="/conteudos/">Conteúdos</a><a aria-current="page" href="/ferramentas/">Qualquer texto</a><a href="/#faq">Dúvidas</a></nav><a class="button button-primary header-cta" href="/#formulario-contato">Analisar meu caso</a>
    <nav class="mobile-nav"><a href="/bid-room-licitacoes-obras/">Analisar licitação</a><a href="/conteudos/">Conteúdos</a><a href="/ferramentas/">Ferramentas</a><a class="button button-primary" href="/#contato">Analisar meu caso</a></nav>
    </header>"""
    promoted = promote_public_navigation(legacy, relative_path="ferramentas/index.html")
    blocks = re.findall(
        r'<nav\b[^>]*(?:desktop-nav|mobile-nav)[^>]*>(.*?)</nav>',
        promoted,
        flags=re.DOTALL,
    )
    expected_hrefs = [href for _, href in CANONICAL_NAV_ITEMS]
    expected_labels = [label for label, _ in CANONICAL_NAV_ITEMS]
    for index, block in enumerate(blocks):
        anchors = re.findall(r'<a\b[^>]*>.*?</a>', block, flags=re.DOTALL)
        navigation = [anchor for anchor in anchors if 'data-nav-primary="true"' in anchor]
        hrefs = [
            re.search(r'href="([^"]+)"', anchor).group(1)
            for anchor in navigation
        ]
        labels = [
            re.search(r'data-nav-label="([^"]+)"', anchor).group(1) for anchor in navigation
        ]
        assert hrefs == expected_hrefs
        assert labels == expected_labels
        expected_position = "header_nav" if index == 0 else "mobile_nav"
        assert all(
            f'data-cta-position="{expected_position}"' in anchor
            for anchor in navigation
        )
        assert '/#ofertas' not in block and '/#jornadas' not in block
        # Ferramentas is a main navigation destination with its own active
        # state. Promotion still preserves the exact order and context.
        current = [anchor for anchor in navigation if 'aria-current="page"' in anchor]
        active_href = active_header_href("/ferramentas/")
        assert active_href == "/ferramentas/"
        assert len(current) == 1
        assert f'href="{active_href}"' in current[0]
        if index == 1:
            assert CANONICAL_CTA[0] in block
            assert f'href="{CANONICAL_CTA[1]}"' in block

    assert promoted.count(CANONICAL_CTA[0]) == 2
    assert (
        f'class="button button-primary header-cta" '
        f'data-cta-position="header_cta" data-event-name="cta_click" '
        f'href="{CANONICAL_CTA[1]}"'
    ) in promoted

    artifact = tmp_path / "artifact"
    artifact.mkdir()
    (artifact / "index.html").write_text(promoted, encoding="utf-8")
    assert audit_public_navigation_tree(artifact) == {
        "audited_files": 1,
        "audited_blocks": 2,
        "frozen_files": 0,
    }
    (artifact / "index.html").write_text(legacy, encoding="utf-8")
    with pytest.raises(ValueError, match="navigation is not canonical"):
        audit_public_navigation_tree(artifact)

    unsupported = legacy.replace(
        '<a href="/#faq">Dúvidas</a>',
        '<span data-nav-extra>Texto solto</span>',
    )
    with pytest.raises(ValueError, match="unsupported content"):
        promote_public_navigation(unsupported, relative_path="mutable/index.html")

    value_first = promote_public_navigation(
        legacy, relative_path="quantitativos-orcamento-obras/index.html"
    )
    assert re.search(r'aria-current="page" href="/servicos/"', value_first)
    assert not re.search(r'aria-current="page" href="/ferramentas/"', value_first)
    quantitativos_cta = value_first_cta_contract("/quantitativos-orcamento-obras/")
    assert quantitativos_cta is not None
    assert quantitativos_cta["href"] == "#triagem-quantitativos"
    assert value_first.count(quantitativos_cta["label"]) == 2
    assert "Enquadrar quantitativos" not in value_first
    assert "Conversar sobre minha obra" not in value_first
    assert value_first.count('href="#triagem-quantitativos"') == 2
    assert value_first.count('data-value-first-cta="true"') == 2
    assert f'href="{CANONICAL_CTA[1]}"' not in value_first
    assert (
        f'data-cta-position="header_cta" data-event-name="cta_click" '
        f'href="{CANONICAL_CTA[1]}"'
    ) not in value_first


def test_report_returns_to_deliverables_without_changing_offer_contract() -> None:
    html = _html(REPORT)
    assert '<a href="/entregas/">Entregas</a>' in html
    assert '"name":"Entregas","item":"https://confenge.com.br/entregas/"' in html
    assert "R$ 599 = 1 relatório adaptado" in html
    assert html.count('data-next-action-id="contratar_relatorio_inteligencia_599"') == 5
    # Five canonical order-entry CTAs plus the inline capture form share the id.
    assert html.count('data-offer-id="handraise-report-intelligence-599-v1"') == 6
    assert (
        html.count(
            'data-cta-position="offer_capture" action="/.netlify/functions/lead"'
        )
        + html.count(
            'action="/.netlify/functions/lead" data-offer-id='
            '"handraise-report-intelligence-599-v1"'
        )
        == 1
    )


def test_sitemap_allowlist_and_public_artifact_contract() -> None:
    for name in ("sitemap.xml", "sitemap.txt"):
        assert CANONICAL in _html(ROOT / name)
    public_source = _html(ROOT / "scripts/pseo/public_artifact.py")
    assert '"entregas"' in public_source
    built = ROOT / "_site" / "entregas" / "index.html"
    if (ROOT / "_site").is_dir():
        assert built.is_file()
        assert CANONICAL in _html(built)


def test_asset_identifiers_are_stable_and_do_not_contain_pii() -> None:
    html = _html()
    assert 'data-asset-id="entregas-exemplos-hub"' in html
    assert 'data-asset-family="biblioteca-entregas"' in html
    assert 'data-source="CONFENGE_WEB"' in html
    for cta_id in (
        "deliverables-hero-compare",
        "deliverables-open-report",
        "deliverables-understand-scope",
        "deliverables-final-bundle",
    ):
        assert f'data-cta-id="{cta_id}"' in html
    tags = re.findall(r'<a\b[^>]*data-cta-id="[^"]+"[^>]*>', html)
    assert tags
    assert all('data-event-name="cta_click"' in tag for tag in tags)
    assert all('data-cta-position="' in tag for tag in tags)
    assert not any("@" in tag or re.search(r"\+?\d{10,}", tag) for tag in tags)
    ids = re.findall(r'data-cta-id="([^"]+)"', html)
    assert len(ids) == len(set(ids)), f"duplicate cta ids: {ids}"

    _assert_home_hero_capture(_html(ROOT / "index.html"))


def _assert_home_hero_capture(home: str) -> None:
    primary = re.search(
        r'<a\b(?=[^>]*class="[^"]*button-primary)(?=[^>]*data-cta-position="hero")(?=[^>]*href="#contato")[^>]*>.*?</a>',
        home,
        re.S,
    )
    assert primary and 'data-event-name="cta_click"' in primary.group(0)
    assert "solicitar proposta" in _visible_text(primary.group(0))
    tag = primary.group(0).split(">", 1)[0]
    assert "@" not in tag and not re.search(r"\+?\d{10,}", tag)
    contact = re.search(r'<section\b[^>]*id="contato"[^>]*>.*?</section>', home, re.S)
    assert contact
    assert 'data-runtime-profile="shared_lead_form_v1"' in contact.group(0)
    assert 'data-receipt-required="true"' in contact.group(0)


def test_home_hero_capture_rejects_lost_attribution_intake_or_pii() -> None:
    home = _html(ROOT / "index.html")
    _assert_home_hero_capture(home)
    for old, new in (
        ('data-cta-position="hero" data-event-name="cta_click" href="#contato"', 'data-cta-position="hero" href="#contato"'),
        ('href="#contato"', 'href="/triagem-tecnica/"'),
        ('data-receipt-required="true"', 'data-receipt-required="false"'),
        ('data-cta-position="hero"', 'data-cta-position="hero" data-email="test@example.invalid"'),
        ('data-cta-position="hero"', 'data-cta-position="hero" data-phone="5500000000000"'),
    ):
        assert old in home
        with pytest.raises(AssertionError):
            _assert_home_hero_capture(home.replace(old, new))


def test_every_bundle_transition_is_attributable_to_its_origin() -> None:
    """The most valuable transition of the page cannot stay anonymous."""
    html = _html()
    links = re.findall(
        r'<a\b[^>]*href="/diagnostico-b2g-expansao/"[^>]*>', html
    )
    assert len(links) >= 8, f"expected the bundle link on every example, got {len(links)}"
    ids, positions = [], []
    for link in links:
        cta_id = re.search(r'data-cta-id="([^"]+)"', link)
        position = re.search(r'data-cta-position="([^"]+)"', link)
        assert cta_id, f"unattributed bundle link: {link}"
        assert position, f"bundle link without position: {link}"
        assert 'data-asset-id="entregas-exemplos-hub"' in link, link
        assert 'data-event-name="cta_click"' in link, link
        ids.append(cta_id.group(1))
        positions.append(position.group(1))
    assert len(set(ids)) == len(ids), ids
    assert len(set(positions)) == len(positions), positions
    for number in range(1, 9):
        assert f"example_{number:02d}_price" in positions, number
    assert "UNKNOWN_SERVICE" not in html


# ---------------------------------------------------------------------------
# Esquema ilustrativo: veracidade e comunicacao sao DOIS aceites separados
# ---------------------------------------------------------------------------
#
# Um esquema pode ser perfeitamente honesto e, ainda assim, reprovar
# comercialmente -- foi o que aconteceu quando cada bloco anunciava que "por si
# so nao comprova experiencia" e mandava o visitante para credenciais e limites.
# Aquilo satisfazia a veracidade e produzia autossabotagem na mesma frase. Os
# dois aceites abaixo precisam passar; nenhum substitui o outro.

_SCHEMA_BLOCK = re.compile(
    r'<div class="capability-group__schema">(.*?)</div>', re.S
)


def _schema_blocks() -> list[str]:
    blocks = _SCHEMA_BLOCK.findall(_html())
    assert blocks, "nenhum esquema ilustrativo na pagina"
    return blocks


def _assert_schema_veracity(block: str) -> None:
    text = re.sub(r"<[^>]+>", " ", block)
    # Identificacao inequivoca, proxima e legivel -- no proprio bloco. Decisao
    # do proprietario 2026-09-18 (CONFENGE-LAPIDACAO-COMERCIAL-20260918): o
    # rotulo basta para identificar o esquema; a negativa que o reexplicava
    # ("sem obra executada e sem dados de cliente", repetida em cada bloco e na
    # legenda da prancha) esta superada e nao volta.
    assert "Esquema ilustrativo da entrega" in block, block[:160]
    assert "sem obra executada e sem dados de cliente" not in text, text[:200]
    assert "sem dados de cliente" not in text, text[:200]
    # Nada que simule trabalho executado ou responsabilidade assumida.
    for forbidden in ("ART ", "CREA-", "assinado por", "carimbo", "aprovado em",
                      "cliente:", "contratante:", "obra executada em"):
        assert forbidden.casefold() not in text.casefold(), (forbidden, text[:200])
    # Sem numeros que pareçam medicao ou calculo de um trabalho real.
    assert not re.search(r"\b\d+[,.]\d+\s*(?:m²|m2|m³|m3|kN|MPa|kg)\b", text), text[:200]


def test_schema_veracity_acceptance() -> None:
    """VERACIDADE: o esquema nunca pode passar por experiencia ou caso de cliente."""
    for block in _schema_blocks():
        _assert_schema_veracity(block)


def test_schema_veracity_counterproof() -> None:
    """Contraprova: tirar o rotulo de UM bloco reprova so aquele bloco; devolver a
    negativa superada tambem reprova."""
    blocks = _schema_blocks()
    stripped = blocks[0].replace("Esquema ilustrativo da entrega", "Como a entrega se organiza")
    assert stripped != blocks[0]
    with pytest.raises(AssertionError):
        _assert_schema_veracity(stripped)
    for other in blocks[1:]:
        _assert_schema_veracity(other)
    relapsed = blocks[0].replace(
        "Para que serve cada peça.",
        "Para que serve cada peça. Modelo do conteúdo, sem obra executada e sem dados de cliente.",
    )
    assert relapsed != blocks[0]
    with pytest.raises(AssertionError):
        _assert_schema_veracity(relapsed)


def test_schema_communication_acceptance() -> None:
    """COMUNICACAO: identificar nao e se autonegar.

    O criterio interno -- impedir que o esquema passe por experiencia -- ja e
    cumprido pela identificacao e pela informacao material. Publicar, alem
    disso, que a propria entrega "nao comprova" nada, e desviar dali para
    bastidor, tira do visitante justamente o que ele veio entender.
    """
    for block in _schema_blocks():
        text = re.sub(r"<[^>]+>", " ", block)
        lowered = text.casefold()
        for self_negation in ("não comprova", "nao comprova", "por si só não",
                              "não prova", "nao prova", "não é prova", "não demonstra"):
            assert self_negation not in lowered, (self_negation, text[:200])
        # O encaminhamento para bastidor sai do bloco comercial.
        assert 'href="/confianca/"' not in block, block[:200]
        # E o bloco explica CONTEUDO e UTILIDADE, que e o que o visitante veio ver.
        assert "capability-group__schema-title" in block
        assert "capability-group__schema-list" in block
        assert "capability-group__schema-note" in block
        assert "para que serve" in lowered, text[:200]


def test_every_announced_family_has_its_own_distinguishable_schema() -> None:
    """Inspecao, pericia/avaliacao e seguranca do trabalho sao servicos distintos.

    Enquanto os tres dividiam um unico bloco, a pagina anunciava as familias mas
    nao deixava a diferenca do servico inequivoca.
    """
    html = _html()
    for heading in ("Projetos, revisão e compatibilização",
                    "Quantitativos e orçamento",
                    "Inspeção e diagnóstico de edificações",
                    "Perícia, assistência técnica e avaliação",
                    "Segurança do trabalho"):
        assert f"<h3>{heading}</h3>" in html, heading
    # O summary passou a conter <strong> com a identificacao, entao o titulo
    # nao e mais texto puro: capturar o conteudo inteiro e limpar as tags.
    titles = [re.sub(r"<[^>]+>", " ", t).strip()
              for t in re.findall(r'class="capability-group__schema-title">([\s\S]*?)</summary>', html)]
    assert len(titles) == 5, titles
    assert len(set(titles)) == 5, titles


# ---------------------------------------------------------------------------
# BOFU-FECHAMENTO-20260919: indice acessivel, frentes 03/04 e fechamento sem
# beco B2G (A11Y-FRAGMENTOS-01, HOME-HUB-03/04/11, B-01, CTX-06)
# ---------------------------------------------------------------------------

_DECISION_NAV_LABELS = {
    "01": "Onde disputar?",
    "02": "Fontes dos números?",
    "03": "O que decidir?",
    "04": "Órgãos prioritários?",
    "05": "Contratos a vencer?",
    "06": "Mapa dos concorrentes?",
    "07": "Escala dos contratos?",
    "08": "Onde alocar?",
}


def _capability_group(html: str, index: str) -> str:
    match = re.search(
        rf'<li><span class="list-ruled__index">{index}</span><article class="capability-group">(.*?)</article></li>',
        html,
        re.S,
    )
    assert match, f"capability group {index} missing"
    return match.group(1)


def _assert_decision_nav_names_match_visible_text(html: str) -> None:
    """WCAG 2.5.3: the accessible name starts with everything the link renders,
    ordinal included ("01 Onde disputar?"), then the decision question. The
    ordinal is plain visible text (no aria-hidden: what a sighted visitor sees
    and what a voice-control user says are the same string), and a space
    follows it so text runs concatenate the way axe's
    label-content-name-mismatch reads them (BOFU-FECHAMENTO-20260919)."""
    nav = re.search(r'<nav class="offer-decision-nav[^"]*".*?</nav>', html, re.S)
    assert nav, "decision nav missing"
    links = re.findall(r"<a\b([^>]*)>(.*?)</a>", nav.group(0), re.S)
    assert len(links) == 8, len(links)
    for attrs, inner in links:
        number = re.search(r'href="#entrega-(\d\d)"', attrs).group(1)
        label = _DECISION_NAV_LABELS[number]
        aria = re.search(r'aria-label="([^"]*)"', attrs)
        assert aria, f"decision link {number} lost its aria-label"
        assert aria.group(1).startswith(f"{number} {label} "), (number, aria.group(1))
        assert len(aria.group(1)) > len(f"{number} {label}") + 1, (number, aria.group(1))
        assert f"<span>{number}</span> " in inner, (number, inner)
        assert "aria-hidden" not in inner, (number, inner)
        rendered = _visible_text(inner)
        assert rendered == f"{number} {label}".casefold(), (number, rendered)
        assert rendered in aria.group(1).casefold(), (number, rendered, aria.group(1))


def test_decision_nav_accessible_names_start_with_the_visible_label() -> None:
    _assert_decision_nav_names_match_visible_text(_html())


def _assert_front_03_names_reception_reform_and_as_built(html: str) -> None:
    group = _capability_group(html, "03")
    for fragment in ("recebimento-entrega", "reforma-condominio", "documentacao-as-built"):
        assert f'href="/inspecao-diagnostico-edificacoes/#{fragment}"' in group, fragment
    assert 'href="/inspecao-diagnostico-edificacoes/"' in group


def test_front_03_reaches_reception_reform_and_as_built() -> None:
    _assert_front_03_names_reception_reform_and_as_built(_html())


def _assert_front_04_is_the_party_role_with_valuation_link(html: str) -> None:
    group = _capability_group(html, "04")
    body = re.search(r"<h3>.*?</h3><p>(.*?)</p>", group, re.S).group(1)
    # "Laudo pericial" e a peca do perito do juizo, que a CONFENGE nao vende.
    assert "laudo pericial" not in body.casefold(), body
    assert "da parte" in body, body
    assert "laudo de avaliação de imóvel" in body, body
    assert 'href="/servicos/#servico-avaliacao"' in group
    assert 'href="/assistencia-tecnica-pericial-engenharia/"' in group


def test_front_04_names_the_party_role_and_links_valuation() -> None:
    _assert_front_04_is_the_party_role_with_valuation_link(_html())


def _assert_hub_closes_for_private_demand_too(html: str) -> None:
    aside = re.search(r'<h2 id="entregas-check-title">.*?</dl>', html, re.S)
    assert aside, "'Em 30 segundos' missing"
    text = _visible_text(aside.group(0))
    assert "proposta" in text and "r$ 599" in text
    assert text.index("proposta") < text.index("r$ 599"), text
    close = re.search(r'<ul class="contact-alt">(.*?)</ul>', html, re.S)
    assert close, "contact-alt missing"
    close_links = re.findall(r'<a\b[^>]*data-cta-position="page_close"[^>]*>', close.group(1))
    assert any('href="/servicos/"' in link for link in close_links), close_links
    assert any('href="/diagnostico-b2g-expansao/"' in link for link in close_links), close_links
    main = re.search(r'<main id="conteudo">(.*?)</main>', html, re.S).group(1)
    whatsapp = re.findall(
        r'<a\b[^>]*href="https://wa\.me/5548988344559\?text=([^"]+)"[^>]*>', close.group(1)
    )
    assert whatsapp, "contact-alt has no contextual WhatsApp channel"
    assert len(unquote(whatsapp[0])) >= 20
    assert "wa.me/5548988344559" in main
    assert "mailto:tiago.sasaki@confenge.com.br" in close.group(1)


def test_hub_closes_for_private_demand_too() -> None:
    _assert_hub_closes_for_private_demand_too(_html())
