"""The PT/ES/EN selector opens real pages that declare each other as alternates."""
import re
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
