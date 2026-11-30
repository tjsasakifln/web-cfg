from pathlib import Path
import re

import pytest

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
    _, inspection = read("/inspecao-diagnostico-edificacoes/")
    _, review = read("/revisao-tecnica-projetos-engenharia/")
    assert 'href="/inspecao-diagnostico-edificacoes/#criterios-de-inspecao"' in inspection
    assert "Em uma janela fictícia" in inspection and "A origem ainda não foi confirmada" in inspection
    assert 'href="/casos/demonstrativo-projeto-privado/#revisao"' in review
    assert 'href="/quantitativos-orcamento-obras/"' in review
    assert 'href="/compatibilizacao-projetos-engenharia/"' in read("/projetos/")[1]
