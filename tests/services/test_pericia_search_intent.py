"""Perícia routes answer the procedural stage and the vocabulary lawyers use.

Covers the 2026-11-28 search/conversion campaign for the civil and labor
technical-assistance routes, plus the renderer features they rely on
(rich-text links, labelled related guides and the measured engagement bridge).
"""

from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CIVIL = "assistencia-tecnica-pericial-engenharia"
LABOR = "assistencia-tecnica-pericia-trabalhista"


def read(route: str) -> str:
    return (ROOT / route / "index.html").read_text(encoding="utf-8")


def renderer():
    spec = importlib.util.spec_from_file_location(
        "institutional_service_renderer",
        ROOT / "scripts/site/render_institutional_service_pages.py",
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_labor_route_uses_insalubrity_and_hazard_vocabulary() -> None:
    document = read(LABOR)
    title = re.search(r"<title>([^<]+)</title>", document).group(1)
    assert "insalubridade e periculosidade" in title
    h1 = re.search(r'<h1 class="t-service" id="service-title">([^<]+)</h1>', document).group(1)
    assert "insalubridade e periculosidade" in h1
    for phrase in ("NR-15", "NR-16", "empresa ou do reclamante", "Lei 5.584/1970", "Súmula 341", "art. 195"):
        assert phrase in document, phrase


def test_labor_route_points_to_the_published_specialist_page_for_responsibility() -> None:
    document = read(LABOR)
    proposal = document.split('id="proposta-tecnica"', 1)[1].split("</section>", 1)[0]
    assert "<b>Responsabilidade.</b>" in proposal
    assert 'href="/especialista/tiago-jun-sasaki/"' in proposal
    # Professional titles appear only inside the registry-backed hero line,
    # and only because the registry lists this route as a projection surface.
    registry = json.loads((ROOT / "data/site/credential-registry.json").read_text(encoding="utf-8"))
    titles = next(c for c in registry["claims"] if c["id"] == "person-titles-civil-sst")
    assert f"/{LABOR}/" in titles["projection_surfaces"]
    trust_match = re.search(r'<p class="svc-open__trust">.*?</p>', document, re.DOTALL)
    assert trust_match
    trust = trust_match.group(0)
    assert document.count("Engenheiro de Segurança do Trabalho") == 1
    assert "Engenheiro de Segurança do Trabalho" in trust
    contact = document.split('id="contato-assistencia-tecnica-pericia-trabalhista"', 1)[1]
    assert "a finalidade, o município e o prazo desejado" not in contact


def test_civil_route_recognises_the_cpc_milestones_before_capabilities() -> None:
    document = read(CIVIL)
    assert document.index('id="etapas-da-assistencia"') < document.index('id="competencias"')
    for phrase in (
        "art. 465, § 1º",
        "art. 466, § 2º",
        "art. 477, § 1º",
        "art. 381",
        "art. 472",
        "Quem paga os honorários do assistente técnico?",
        "Vícios construtivos",
        "Recebeu a intimação da nomeação do perito",
    ):
        assert phrase in document, phrase


def test_both_routes_link_the_conflict_check_with_a_measured_cta() -> None:
    for route in (CIVIL, LABOR):
        document = read(route)
        anchor = re.search(r'<a\b[^>]*href="/conflitos/#primeira-etapa"[^>]*>', document)
        assert anchor, route
        assert f'data-cta-id="{route}-conflict-check"' in anchor.group(0)
    assert 'id="primeira-etapa"' in (ROOT / "conflitos" / "index.html").read_text(encoding="utf-8")


def test_related_guides_and_whatsapp_prefill_carry_context_without_pii() -> None:
    civil, labor = read(CIVIL), read(LABOR)
    inspection = read("inspecao-diagnostico-edificacoes")
    assert 'href="/avaliacao-imoveis-urbanos/">Conhecer a avaliação de imóveis</a>' in civil
    assert 'href="/inspecao-diagnostico-edificacoes/">Conhecer a inspeção e o diagnóstico</a>' in civil
    assert 'href="/assistencia-tecnica-pericial-engenharia/">Conhecer a assistência técnica em perícias</a>' in inspection
    assert 'href="/seguranca-trabalho-apoio-tecnico/">Conhecer a segurança do trabalho</a>' in labor
    for document in (civil, labor):
        texts = re.findall(r'href="https://wa\.me/\d+\?text=([^"]+)"', document)
        assert texts
        for text in texts:
            assert "Etapa%3A%20___" in text and "Prazo%20em%20curso%3A%20___" in text


def test_complementary_projects_link_each_discipline_and_national_wording() -> None:
    document = read("projetos-complementares-engenharia")
    competence = document.split('id="competencias"', 1)[1].split("</section>", 1)[0]
    for href in (
        "/projeto-estrutural-concreto-armado/",
        "/projeto-estrutura-metalica/",
        "/projeto-eletrico/",
        "/projeto-hidrossanitario/",
    ):
        assert f'href="{href}"' in competence
        assert (ROOT / href.strip("/") / "index.html").is_file()
    constitution = json.loads(
        (ROOT / "data/corporate/commercial-constitution.v1.json").read_text(encoding="utf-8")
    )
    canonical = constitution["national_service"]["canonical_wording_pt_br"].replace(" — ", ", ")
    assert canonical in document
    assert "—" not in competence


def test_renderer_rich_text_and_guides_keep_links_local_and_labelled() -> None:
    module = renderer()
    html = module.render_rich_text(["A ", {"label": "rota", "href": "/x/"}, " b"])
    assert html == 'A <a class="text-link" href="/x/">rota</a> b'
    for bad in ([{"label": "fora", "href": "https://example.com/"}], [3]):
        try:
            module.render_rich_text(bad)
        except ValueError:
            pass
        else:  # pragma: no cover - failure path
            raise AssertionError(bad)
    guides = module.render_related_guides(
        {"title": "T", "intro": "I", "items": [["A", "B", "/a/"], ["C", "D", "/c/", "Ver C"]]}
    )
    assert ">Ler orientação</a>" in guides and ">Ver C</a>" in guides
    engagement = module.render_engagement(
        {
            "kicker": "K",
            "title": "T",
            "intro": "I",
            "items": [],
            "bridge": {"before_link": "a ", "link_label": "b", "href": "/b/", "after_link": ".", "cta_id": "x"},
        },
        "proposta-tecnica",
    )
    assert '<a data-cta-id="x" data-cta-position="engagement" href="/b/">b</a>' in engagement


GENERATED_ROUTES = (
    "projetos-complementares-engenharia",
    "revisao-tecnica-projetos-engenharia",
    "compatibilizacao-projetos-engenharia",
    "quantitativos-orcamento-obras",
    "inspecao-diagnostico-edificacoes",
    "assistencia-tecnica-pericial-engenharia",
    "avaliacao-imoveis-urbanos",
    "assistencia-tecnica-pericia-trabalhista",
    "engenharia-condominios",
)


def test_contact_block_leads_with_the_expected_channel_and_keeps_alternatives() -> None:
    for route in GENERATED_ROUTES:
        document = read(route)
        block = re.search(r'<div class="contact-primary">[\s\S]*?</div>', document).group(0)
        primary = re.findall(r'<a\b[^>]*class="button button-primary"[^>]*>([^<]*)</a>', block)
        offer = route == "avaliacao-imoveis-urbanos"
        assert primary == ["Comprar o laudo online" if offer else "Preencher a solicitação"], route
        first = re.search(r'<a\b[^>]*class="button button-primary"[^>]*>', block).group(0)
        form = re.search(r'<a\b[^>]*-contact-calm[^>]*>', block).group(0)
        assert 'href="/#contato"' in form, route
        assert ('href="#comprar"' in first) if offer else first == form, route
        whatsapp = re.search(r'<a\b[^>]*href="https://wa\.me/[^>]*>([^<]*)</a>', block)
        label = "Tirar dúvidas pelo WhatsApp" if offer else "Conversar pelo WhatsApp"
        assert whatsapp and whatsapp.group(1) == label, route
        assert ("button" in whatsapp.group(0).split("href")[0]) is offer, route
        # One contextual form CTA per contact section, not a duplicate note.
        assert document.count(f'data-cta-id="{"condominios" if route == "engenharia-condominios" else route}-contact-calm"') == 1


def test_deliverables_offer_the_hero_proposal_path_inline() -> None:
    data = json.loads((ROOT / "data/services/institutional-service-pages.v1.json").read_text(encoding="utf-8"))
    for page in data["pages"]:
        document = read(page["route"])
        section_id = page.get("deliverables_id", "entregas-servico")
        section = document.split(f'id="{section_id}"', 1)[1].split("</section>", 1)[0]
        tag = re.search(
            rf'<a\b[^>]*data-cta-id="{re.escape(page["route"])}-deliverables-(?:proposal|buy)"[^>]*>([^<]*)</a>',
            section,
        )
        assert tag, page["route"]
        buy = page["hero"].get("buy_cta")
        assert tag.group(1) == (buy or page["hero"]["cta"])
        assert f'href="#{"comprar" if buy else page["contact_id"]}"' in tag.group(0)
        assert f'id="{page["contact_id"]}"' in document
        assert "position:fixed" not in section and "sticky" not in section
