"""CONVERSAO-20261128 (P1-2): the header CTA of a page with its own capture
form leads to that form, with the label of the hero action that goes there."""

from __future__ import annotations

import re
from pathlib import Path

from scripts.site.public_navigation import CANONICAL_CTA, promote_public_navigation

ROOT = Path(__file__).resolve().parents[2]
PILLAR = "medicoes-glosas-obras-publicas/index.html"


def _header_ctas(html: str) -> list[tuple[str, str]]:
    found = []
    for match in re.finditer(r'<a\b[^>]*\bbutton-primary\b[^>]*>(.*?)</a>', html, re.S):
        tag = match.group(0)
        if 'header_cta' not in tag and 'data-cta-position="mobile_nav"' not in tag:
            continue
        href = re.search(r'href="([^"]*)"', tag).group(1)
        found.append((re.sub(r"<[^>]+>", "", match.group(1)).strip(), href))
    return found


def test_pillar_header_and_mobile_cta_lead_to_the_page_form() -> None:
    html = (ROOT / PILLAR).read_text(encoding="utf-8")
    hero = re.search(
        r'<a\b(?=[^>]*data-cta-position="pillar_hero")(?=[^>]*href="#captura-pilar")[^>]*>(.*?)</a>',
        html,
        re.S,
    )
    assert hero, "pillar hero action to #captura-pilar"
    label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", hero.group(1))).strip()
    out = promote_public_navigation(html, relative_path=PILLAR)
    ctas = _header_ctas(out)
    assert ctas == [(label, "#captura-pilar"), (label, "#captura-pilar")], ctas
    assert f'href="{CANONICAL_CTA[1]}" data' not in out.split("</header>")[0]
    # Idempotent: the canonical audit compares a second pass with the first.
    assert promote_public_navigation(out, relative_path=PILLAR) == out


def test_page_without_capture_section_keeps_canonical_cta() -> None:
    html = (
        '<header class="site-header"><div class="container header-inner">'
        '<a class="brand" href="/">CONFENGE</a>'
        '<a class="button button-primary header-cta" href="/triagem-tecnica/">Solicitar proposta</a>'
        "</div></header><main>"
        '<a data-cta-position="pillar_hero" href="#captura-pilar">Descrever</a></main>'
    )
    out = promote_public_navigation(html, relative_path="exemplo/index.html")
    assert 'href="#captura-pilar">Descrever</a></main>' in out
    assert re.search(r'header-cta"[^>]*href="/triagem-tecnica/"', out)
