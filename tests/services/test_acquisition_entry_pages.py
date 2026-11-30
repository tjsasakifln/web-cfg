from datetime import date
from pathlib import Path
import re
from xml.etree import ElementTree

import pytest

from scripts.organic.sitemap_graph import substantial_lastmod_from_html
from scripts.site.search_metadata import inspect_search_head


ROOT = Path(__file__).resolve().parents[2]


def read(route: str) -> tuple[str, str]:
    document = (ROOT / route.strip("/") / "index.html").read_text(encoding="utf-8")
    return document, document.split("<main", 1)[1].split("</main>", 1)[0]


def tagged_link(body: str, cta_id: str) -> dict[str, str]:
    links = [dict(re.findall(r'([\w-]+)="([^"]*)"', match))
             for match in re.findall(r"<a\b[^>]*>", body)]
    return next(link for link in links if link.get("data-cta-id") == cta_id)


@pytest.mark.parametrize(
    "route,title,delivery,source,hero_cta,local_destination,form_cta,family",
    [
        ("/projetos/estruturas/", "Projeto estrutural", "memória de cálculo", "/projetos/",
         "structures-hero", "/#contato", "structures-final", "structures"),
        ("/inspecao-diagnostico-edificacoes/", "Inspeção predial e laudo técnico", "relatório ou laudo",
         "/conteudos/laudo-de-reforma/", "inspecao-diagnostico-edificacoes-hero-proposal", "#contato-inspecao",
         "inspecao-diagnostico-edificacoes-contact-calm", "inspecao-diagnostico-edificacoes"),
        ("/revisao-tecnica-projetos-engenharia/", "Revisão técnica de projetos", "relatório",
         "/conteudos/revisao-compatibilizacao-ou-elaboracao-projetos/",
         "revisao-tecnica-projetos-engenharia-hero-proposal", "#contato-revisao",
         "revisao-tecnica-projetos-engenharia-contact-calm", "private-engineering-project-review"),
    ],
)
def test_acquisition_entries_keep_distinct_search_and_intake(
    route, title, delivery, source, hero_cta, local_destination, form_cta, family,
):
    document, body = read(route)
    head = inspect_search_head(document, route)
    assert head["canonical"] == f"https://confenge.com.br{route}"
    assert title in head["title"]
    assert delivery in body.split("</section>", 1)[0]
    assert not head["noindex"] and not head["problems"]
    namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    sitemap = ElementTree.parse(ROOT / "sitemap.xml")
    entries = [entry for entry in sitemap.findall("sm:url", namespace)
               if entry.findtext("sm:loc", namespaces=namespace) == head["canonical"]]
    assert len(entries) == 1
    substantive_change = substantial_lastmod_from_html(document, as_of=date.today())
    assert substantive_change is not None
    assert entries[0].findtext("sm:lastmod", namespaces=namespace) == substantive_change
    assert f'href="{route}"' in read(source)[1]
    assert tagged_link(body, hero_cta)["href"] == local_destination
    if local_destination.startswith("#"):
        assert body.count(f'id="{local_destination[1:]}"') == 1
    form_link = tagged_link(body, form_cta)
    assert form_link["href"] == "/#contato"
    assert form_link["data-origin-url"] == route
    assert form_link["data-route-family"] == family
    assert 'href="https://wa.me/' in body and 'href="mailto:' in body


def test_evidence_and_other_purchase_routes_stay_distinct():
    inspection_route = "/inspecao-diagnostico-edificacoes/"
    document, inspection = read(inspection_route)
    head = inspect_search_head(document, inspection_route)
    assert "documentação do construído (as-built)" in head["description"]
    assert 'id="documentacao-as-built"' in inspection
    _, review = read("/revisao-tecnica-projetos-engenharia/")
    assert 'href="/inspecao-diagnostico-edificacoes/#criterios-de-inspecao"' in inspection
    assert "Em uma janela fictícia" in inspection and "A origem ainda não foi confirmada" in inspection
    assert 'href="/casos/demonstrativo-projeto-privado/#revisao"' in review
    assert 'href="/quantitativos-orcamento-obras/"' in review
    assert 'href="/compatibilizacao-projetos-engenharia/"' in read("/projetos/")[1]

def test_sitemap_index_carries_latest_service_refresh():
    namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    index = ElementTree.parse(ROOT / "sitemap-index.xml")
    main_members = [entry for entry in index.findall("sm:sitemap", namespace)
                    if entry.findtext("sm:loc", namespaces=namespace) == "https://confenge.com.br/sitemap.xml"]
    assert len(main_members) == 1
    child = ElementTree.parse(ROOT / "sitemap.xml")
    child_dates = [date.fromisoformat(node.text) for node in child.findall("sm:url/sm:lastmod", namespace)]
    assert child_dates
    assert main_members[0].findtext("sm:lastmod", namespaces=namespace) == max(child_dates).isoformat()
