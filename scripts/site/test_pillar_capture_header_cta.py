"""CONVERSAO-20261128 (P1-2): the header CTA of a page with its own capture
form leads to that form, with the label of the hero action that goes there."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from scripts.site.public_navigation import CANONICAL_CTA, promote_public_navigation

ROOT = Path(__file__).resolve().parents[2]
PILLAR = "medicoes-glosas-obras-publicas/index.html"


def _header_ctas(html: str) -> list[tuple[str, str]]:
    found = []
    header = html.split("</header>", 1)[0]
    for match in re.finditer(r'<a\b[^>]*\bbutton-primary\b[^>]*>(.*?)</a>', header, re.S):
        tag = match.group(0)
        href = re.search(r'href="([^"]*)"', tag).group(1)
        found.append((re.sub(r"<[^>]+>", "", match.group(1)).strip(), href))
    return found


@pytest.mark.parametrize(("slug", "marker"), [
    ("aditivos-obras-publicas", 'data-cta-position="pillar_hero"'),
    ("auditoria-orcamento-licitacao", 'data-cta-position="pillar_hero"'),
    ("diagnostico-pre-licitacao", 'data-cta-position="pillar_hero"'),
    ("medicoes-glosas-obras-publicas", 'data-cta-position="pillar_hero"'),
    ("reequilibrio-obras-publicas", 'data-cta-position="pillar_hero"'),
    ("diagnostico-b2g-360", 'data-cta-position="offer_hero"'),
    ("bid-room-licitacoes-obras", 'data-cta-position="offer_hero"'),
    ("defesa-margem-contratos-publicos", 'data-cta-position="offer_hero"'),
    ("acompanhamento-contratos-obras", 'data-cta-id="pillar_hero"'),
    ("atrasos-prorrogacao-obras-publicas", 'data-cta-id="pillar_hero"'),
    ("defesa-tecnica-contratos-publicos", 'data-cta-id="pillar_hero"'),
])
def test_pillar_header_and_mobile_cta_lead_to_the_page_form(slug: str, marker: str) -> None:
    path = f"{slug}/index.html"
    html = (ROOT / path).read_text(encoding="utf-8")
    hero = re.search(
        rf'<a\b(?=[^>]*{marker})(?=[^>]*href="#captura-pilar")[^>]*>(.*?)</a>',
        html,
        re.S,
    )
    assert hero, "pillar hero action to #captura-pilar"
    label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", hero.group(1))).strip()
    out = promote_public_navigation(html, relative_path=path)
    ctas = _header_ctas(out)
    assert ctas == [(label, "#captura-pilar"), (label, "#captura-pilar")], ctas
    assert f'href="{CANONICAL_CTA[1]}" data' not in out.split("</header>")[0]
    # Idempotent: the canonical audit compares a second pass with the first.
    assert promote_public_navigation(out, relative_path=path) == out


def test_page_without_capture_section_keeps_canonical_cta() -> None:
    html = (ROOT / PILLAR).read_text(encoding="utf-8").replace(
        'id="captura-pilar"', 'data-id="captura-pilar"'
    )
    out = promote_public_navigation(html, relative_path=PILLAR)
    assert _header_ctas(out) == [CANONICAL_CTA, CANONICAL_CTA]


def test_configured_value_first_action_outweighs_capture_fallback() -> None:
    html = (ROOT / PILLAR).read_text(encoding="utf-8")
    out = promote_public_navigation(html, relative_path="quantitativos-orcamento-obras/index.html")
    expected = ("Solicitar proposta de orçamento", "#triagem-quantitativos")
    assert _header_ctas(out) == [expected, expected]


def test_versioned_offer_action_outweighs_capture_fallback_on_desktop() -> None:
    html = (ROOT / PILLAR).read_text(encoding="utf-8")
    html = re.sub(
        r'<a class="button button-primary header-cta"[^>]*>.*?</a>',
        '<a class="button button-primary header-cta" data-cta-kind="offer" '
        'data-next-action-id="buy_example" data-offer-id="example" '
        'href="/entregas/#buy-example">Contratar a entrega</a>',
        html,
        count=1,
        flags=re.S,
    )
    out = promote_public_navigation(html, relative_path=PILLAR)
    assert _header_ctas(out)[0] == ("Contratar a entrega", "/entregas/#buy-example")
