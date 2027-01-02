"""The PT/ES/EN selector opens real pages that declare each other as alternates."""
import json
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SITE = "https://confenge.com.br"
PAGES = {"pt": ("index.html", "/"), "es": ("es/index.html", "/es/"), "en": ("en/index.html", "/en/")}
EXPECTED = {"pt": SITE + "/", "es": SITE + "/es/", "en": SITE + "/en/", "x-default": SITE + "/en/"}


@pytest.mark.parametrize("code", PAGES)
def test_alternates_selector_and_sitemap(code):
    rel, route = PAGES[code]
    html = (ROOT / rel).read_text(encoding="utf-8")
    found = dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"/>', html))
    assert found == EXPECTED
    assert f'<link href="{SITE}{route}" rel="canonical"/>' in html
    assert re.search(r'<html[^>]*\blang="%s' % code, html)
    selector = re.search(r'<nav class="idiomas".*?</nav>', html, re.S).group(0)
    assert re.findall(r'<a href="([^"]+)"', selector) == ["/", "/es/", "/en/"]
    assert re.findall(r'href="([^"]+)"[^>]*aria-current="page"', selector) == [route]
    assert f"<loc>{SITE}{route}</loc>" in (ROOT / "sitemap.xml").read_text(encoding="utf-8")


@pytest.mark.parametrize("code", ["es", "en"])
def test_visitor_abroad_reaches_contact_in_the_page_language(code):
    html = (ROOT / PAGES[code][0]).read_text(encoding="utf-8")
    main = html[html.index("<main"):html.index("</main>")]
    assert "https://wa.me/5548988344559?text=" in main and "mailto:" in main
    assert "+55 48" in main
    assert not re.search(r"Solicitar proposta|Falar pelo|Você|engenharia", main)


@pytest.mark.parametrize("code", ["es", "en"])
def test_build_keeps_header_and_footer_in_the_page_language(code, tmp_path):
    """The artifact steps used to add the Portuguese bar and footer."""
    from scripts.site.public_footer import PublicFooterError, apply_public_footer_tree
    from scripts.site.public_navigation import promote_public_navigation

    rel = PAGES[code][0]
    source = (ROOT / rel).read_text(encoding="utf-8")
    assert promote_public_navigation(source, relative_path=rel, include_portals=True) == source
    page = tmp_path / rel
    page.parent.mkdir()
    page.write_text(source, encoding="utf-8")
    assert apply_public_footer_tree(tmp_path)["changed_files"] == 0
    assert page.read_text(encoding="utf-8") == source
    page.write_text(source.replace("52.407.089/0001-09", "00.000.000/0000-00"), encoding="utf-8")
    with pytest.raises(PublicFooterError, match="language_page_drift"):
        apply_public_footer_tree(tmp_path)


@pytest.mark.parametrize("code", ["es", "en"])
def test_page_shows_every_field_of_the_home(code):
    """Founder, 2027-01-01: the pages abroad are not limited to structural design."""
    html = (ROOT / PAGES[code][0]).read_text(encoding="utf-8")
    home = (ROOT / "index.html").read_text(encoding="utf-8")
    fields = re.findall(r'href="#([a-z]+)"[^>]*data-cta-id="%s-area-([a-z-]+)" data-cta-position="hero_areas"(?: data-atual)?>[^<]' % code, html)
    assert [area for _, area in fields] == re.findall(r'data-area="([^"]+)"', home)
    services = re.findall(r'<div id="([a-z]+)"><dt>', html)
    assert {target for target, _ in fields} | {"coordination"} == set(services)
    opening = re.search(r"<title>(.*?)</title>.*?<h1[^>]*>(.*?)</h1>", html, re.S)
    assert not re.match(r"(?i)structural|cálculo estructural", opening.group(1))
    assert not re.search(r"(?i)structural|estructural", opening.group(2))


@pytest.mark.parametrize("code", ["es", "en"])
def test_page_gives_the_reason_to_hire_with_the_published_numbers(code):
    """Founder, 2027-01-01: price, guarantees and the local engineer come before the list of services."""
    from scripts.site.render_language_pages import RATE, example_prices

    html = (ROOT / PAGES[code][0]).read_text(encoding="utf-8")
    order = [html.index(f'id="{ident}"') for ident in ("price", "guarantees", "how", "services", "contact")]
    assert order == sorted(order)

    offer = json.loads((ROOT / "data/projects-ready/service-offer.v1.json").read_text(encoding="utf-8"))["pricing"]
    late = json.loads((ROOT / "data/commercial/button-offers.v1.json").read_text(encoding="utf-8"))["commitments"]
    total = Decimal(sum(example_prices())) / 100
    dollars = (total / RATE["usd"]).quantize(Decimal(1), ROUND_HALF_UP)
    assert f"US$ {dollars}</td>" in html and f"US$ {dollars}</a>" in html
    assert RATE["date"][code] in html

    guarantees = html[html.index('id="guarantees"'):html.index('id="how"')]
    assert f"{late['lateRefundPercent']}%" in guarantees and "100%" in guarantees and "5%" in guarantees
    assert offer["firstContract"]["lastDay"] == "2027-05-31"
    assert {"en": "May 31, 2027", "es": "31 de mayo de 2027"}[code] in guarantees
    assert offer["firstContract"]["previewBusinessDays"] == 3
    assert {"en": "three business days", "es": "tres días hábiles"}[code] in guarantees


@pytest.mark.parametrize("code", ["es", "en"])
def test_page_never_claims_a_foreign_licence_or_sealing_after_the_fact(code):
    html = (ROOT / PAGES[code][0]).read_text(encoding="utf-8")
    assert {"en": "Your engineer directs and signs.", "es": "Su ingeniero dirige y firma."}[code] in html
    assert not re.search(r"(?i)licensed in (the )?(u\.?s|all)|guaranteed? approval|aprobación garantizada|eurocode|eurocódigo|\bACI\b|\bAISC\b", html)
