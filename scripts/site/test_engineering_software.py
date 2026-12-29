"""Public discovery and direct-contact contract for engineering software."""
from __future__ import annotations

from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from xml.etree import ElementTree as ET

import pytest

from scripts.site.public_navigation import promote_public_navigation
from scripts.site.sync_content_directory_schema import DirectoryParser

ROOT = Path(__file__).resolve().parents[2]
SITE = "https://confenge.com.br"
SERVICE = "/servicos/software-sob-medida-engenharia/"
SHEETS = "/conteudos/automatizar-planilhas-de-engenharia/"
CAD_BIM = "/conteudos/automacao-cad-bim/"
ROUTES = (SERVICE, SHEETS, CAD_BIM)
CONSULTATION = "#consulta-software"


class Page(HTMLParser):
    def __init__(self, route, *, html=None):
        super().__init__(convert_charrefs=True)
        self.main = False
        self.main_links = []
        self.header_contact = []
        self.header_ctas = []
        self.main_ids = []
        self.main_forms = 0
        self.active_link = None
        self.meta = {}
        self.canonical = []
        self.feed(html if html is not None else (ROOT / route.strip("/") / "index.html").read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "main":
            self.main = True
        if self.main and "id" in a:
            self.main_ids.append(a["id"])
        if self.main and tag == "form":
            self.main_forms += 1
        if self.main and tag == "a":
            a["visible_label"] = ""
            self.main_links.append(a)
            self.active_link = a
        if tag == "a" and a.get("data-value-first-cta") == "true":
            self.header_contact.append(a.get("href"))
            self.header_ctas.append(a)
        if tag == "meta" and "name" in a:
            self.meta[a["name"]] = a.get("content", "")
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical.append(a["href"])

    def handle_endtag(self, tag):
        if tag == "a":
            self.active_link = None
        if tag == "main":
            self.main = False

    def handle_data(self, data):
        if self.active_link is not None:
            self.active_link["visible_label"] += data

    @property
    def destinations(self):
        return {a.get("href") for a in self.main_links}


def read_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    ("route", "tools"),
    [
        (SERVICE, {"/ferramentas/", "/ferramentas/planilhas/", "/cad/", "/bim/"}),
        (SHEETS, {"/ferramentas/planilhas/", "/ferramentas/orcamento-de-obras/"}),
        (CAD_BIM, {"/cad/", "/bim/", "/ferramentas/inventario-ifc/"}),
    ],
)
def test_pages_are_discoverable_and_contact_is_contextual(route, tools):
    page = Page(route)
    url = SITE + route
    assert page.canonical == [url]
    assert page.header_contact == [CONSULTATION, CONSULTATION]
    assert page.main_ids.count(CONSULTATION[1:]) == 1
    assert page.main_forms == 0
    assert "noindex" not in page.meta.get("robots", "").lower()
    sitemap = ET.parse(ROOT / "sitemap.xml")
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    assert [value.text for value in sitemap.findall("sm:url/sm:loc", ns)].count(url) == 1
    assert (ROOT / "sitemap.txt").read_text(encoding="utf-8").splitlines().count(url) == 1
    assert tools <= page.destinations
    if route != SERVICE:
        assert SERVICE in page.destinations

    contact = read_json("data/site/brand.json")["contact"]
    for event, base in [("whatsapp_click", contact["whatsapp_base"]), ("email_click", "mailto:" + contact["email"])]:
        channels = [a for a in page.main_links if a.get("data-event-name") == event]
        general = [a for a in channels if a.get("data-cta-position") == "software_contact"]
        assert len(general) == 1
        # O serviço repete na abertura o mesmo WhatsApp do contato geral.
        hero = [a for a in channels if a.get("data-cta-position") == "hero"]
        assert len(hero) == int(route == SERVICE and event == "whatsapp_click")
        assert all(a["href"] == general[0]["href"] for a in hero)
        scoped = [a for a in channels if a not in general and a not in hero]
        assert bool(scoped) == (route == SERVICE and event == "whatsapp_click")
        for link in scoped:
            assert link["data-cta-position"] == "software_scope"
            assert "data-offer-exposure" in link
            draft = parse_qs(urlsplit(link["href"]).query)["text"][0]
            assert link["href"].split("?", 1)[0] == base
            assert link["aria-label"].split(": ", 1)[1] in draft
            assert draft.endswith(f"Página: {url}")
            assert {"Tarefa e frequência:", "Resultado esperado:", "Uso individual ou em equipe:"} <= set(draft.splitlines())
        assert len({a["data-cta-id"] for a in channels}) == len(channels)
        link = general[0]
        target = urlsplit(link["href"])
        assert link.get("data-cta-id")
        assert link["href"].split("?", 1)[0] == base
        query = parse_qs(target.query)
        message = query["text" if event == "whatsapp_click" else "body"][0]
        assert message.endswith(f"Página: {url}")
        assert "engenharia" in message.lower()
        assert {"Tarefa e frequência:", "Resultado esperado:", "Uso individual ou em equipe:"} <= set(message.splitlines())
        if event == "email_click":
            assert query["subject"] == ["Consulta sobre software para engenharia"]
            assert link["visible_label"] == contact["email"]


def test_existing_entry_points_keep_tool_and_guide_navigation():
    for route in (
        "/ferramentas/",
        "/ferramentas/planilhas/",
        "/cad/",
        "/bim/",
        "/ferramentas/orcamento-de-obras/",
        "/ferramentas/analise-de-viga-continua/",
        "/servicos/",
    ):
        links = [a for a in Page(route).main_links if a.get("href") == SERVICE]
        # The editor also names the offer while it loads and in its own bar.
        assert len(links) == (3 if route == "/cad/" else 1), route
        assert links[0].get("data-navigation-link") == "true", route
    directory = DirectoryParser()
    directory.feed((ROOT / "conteudos/index.html").read_text(encoding="utf-8"))
    policy = read_json("seo/content-disposition-2026-08-02.json")["items"]
    for guide in (SHEETS, CAD_BIM):
        assert directory.urls.count(SITE + guide) == 1
        assert [item["disposition"] for item in policy if item["path"] == guide] == ["manter"]
    assert {SHEETS, CAD_BIM} <= Page(SERVICE).destinations
    assert "/servicos/" in Page(SERVICE).destinations


@pytest.mark.parametrize(
    ("path", "search_marker", "cta_id", "first_result_marker"),
    [
        ("ferramentas/index.html", 'id="ts-query"', "tool-catalog-engineering-software", 'class="ts-card"'),
        ("ferramentas/planilhas/index.html", 'id="ps-search"', "tool-planilhas-engineering-software", 'class="ps-catalog-item"'),
    ],
)
def test_discovery_follows_search_but_is_not_buried_after_results(path, search_marker, cta_id, first_result_marker):
    source = (ROOT / path).read_text(encoding="utf-8")
    assert source.index(search_marker) < source.index(f'data-cta-id="{cta_id}"') < source.index(first_result_marker)


@pytest.mark.parametrize("route", ROUTES)
def test_artifact_navigation_preserves_the_contact_cta_identity(route):
    relative = route.strip("/") + "/index.html"
    text = (ROOT / relative).read_text(encoding="utf-8")
    rendered = promote_public_navigation(text, relative_path=relative)
    page = Page(route, html=rendered)
    assert page.header_ctas == Page(route, html=text).header_ctas
    prefix = "engineering-software" if route == SERVICE else "engineering-software-guide"
    assert [
        (link["data-cta-id"], link["data-event-name"], link["href"])
        for link in page.header_ctas
    ] == [(f"{prefix}-{device}", "cta_click", CONSULTATION) for device in ("header", "mobile")]


def test_consultation_uses_existing_commercial_ownership():
    matrix = read_json("data/corporate/intent-family-matrix.v1.json")
    intent = next(i for i in matrix["intent_families"] if i["intent_family"] == "automatizar_rotina_engenharia")
    assert intent["terminal_action"] == "REQUEST_SCOPE_REVIEW"
    assert not intent["offer_ids"]
    family = next(s for s in matrix["service_families"] if s["id"] == intent["canonical_service_family"])
    assert family["operational_domain"] == "building_engineering_documentation"
    registry = read_json("data/organic/public-family-registry.json")
    for route in ROUTES:
        match = [f for f in registry["families"] if route in f["match"].get("routes", [])]
        assert len(match) == 1
        record = match[0]
        assert record["intent_family"] == intent["intent_family"]
        assert record["canonical_service_family"] == family["id"]
        assert record["nucleus_id"] == family["operational_domain"]
        # The priced service page declares the direct channel without a form.
        assert record["terminal_action"] == ("capture_form_or_whatsapp" if route == SERVICE else "whatsapp")
        assert not record["debt"]


def test_the_offer_is_named_at_every_permanent_point():
    offer = "Criamos softwares de engenharia sob encomenda"
    cad = (ROOT / "cad/index.html").read_text(encoding="utf-8")
    loading = cad[cad.index('<div class="cad-loading"'):cad.index('<div class="cad-issue"')]
    bar = cad[cad.index('<div class="cad-foot"'):cad.index('<details class="cad-help"')]
    assert offer in loading and 'data-cta-id="cad-loading-software-page"' in loading
    assert offer in bar and 'data-cta-id="cad-bar-software"' in bar
    # Leaving the editor in the same tab would discard the open drawing.
    for block in (loading, bar):
        page = Page("/cad/", html=f"<main>{block}</main>")
        assert page.main_links
        assert all(a.get("target") == "_blank" and "noopener" in a.get("rel", "") for a in page.main_links)
    for path in ("ferramentas/index.html", "ferramentas/orcamento-de-obras/index.html", "ferramentas/planilhas/index.html"):
        assert offer in (ROOT / path).read_text(encoding="utf-8"), path


def test_diagnostic_price_is_the_only_one_and_matches_its_authorization():
    record = read_json("data/commercial/engineering-software-diagnostic-public-price.v1.json")
    assert record["price_gate_state"] == "PUBLICATION_AUTHORIZED"
    assert record["public_display_authorized"] is True
    assert (record["checkout_authorized"], record["buyable"], record["margin_validated"]) == (False,) * 3
    label = record["published_price"]["label_pt_br"]
    assert int(label.removeprefix("R$ ")) * 100 == record["published_price"]["amount_cents"]
    html = (ROOT / SERVICE.strip("/") / "index.html").read_text(encoding="utf-8")
    assert html.count("R$") == 1
    start = html.index('id="diagnostico"')
    assert label in html[start:html.index("</article>", start)]
    assert '"price"' not in html and '"offers"' not in html
    families = read_json("data/organic/public-family-registry.json")["families"]
    family = next(f for f in families if SERVICE in f.get("match", {}).get("routes", []))
    assert (family["profile"], family["terminal_action"]) == ("priced_offer", "capture_form_or_whatsapp")
