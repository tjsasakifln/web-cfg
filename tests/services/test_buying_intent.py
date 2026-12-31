import html
import json
from pathlib import Path
import re

from scripts.site.search_metadata import inspect_search_head


ROOT = Path(__file__).resolve().parents[2]


def body_for(route):
    raw = (ROOT / route / "index.html").read_text(encoding="utf-8")
    return raw, raw.split("<main", 1)[1].split("</main>", 1)[0]


def test_mediation_checklist_connects_to_the_existing_dossier_and_form():
    raw, body = body_for("medicoes-glosas-obras-publicas")
    answer = body.index("O que conferir no boletim de medição de uma obra pública?")
    assert answer < body.index('id="exemplo-demonstrativo"') < body.index('id="captura-pilar"')
    assert "o que o fiscal aceitou e o que foi contestado" in body[answer:]
    assert 'href="/casos/medicao-glosa-demonstrativo/"' in body
    assert 'href="#captura-pilar"' in body
    assert 'name="diagnostico-confenge"' in body
    assert 'name="origem" value="medicoes-glosas-obras-publicas"' in raw


def test_buyer_answers_match_visible_faq_and_contextual_contact():
    cases = {
        "quantitativos-orcamento-obras": (
            "#triagem-quantitativos",
            [
                "Qual é a diferença entre orçamento sintético e analítico?",
                "Uma estimativa por metro quadrado substitui o orçamento detalhado?",
            ],
        ),
        "assistencia-tecnica-pericial-engenharia": (
            "#contato-assistencia",
            [
                "Qual é a diferença entre perito do juízo e assistente técnico?",
                "O laudo já foi juntado. Ainda posso solicitar um parecer técnico?",
            ],
        ),
        "avaliacao-imoveis-urbanos": (
            "#contato-avaliacao-imoveis-urbanos",
            ["Posso pedir um laudo de avaliação de imóvel para inventário ou partilha?"],
        ),
    }
    for route, (anchor, questions) in cases.items():
        raw, body = body_for(route)
        faq_section = body.split('id="duvidas-contratacao"', 1)[1].split("</section>", 1)[0]
        links = re.findall(r"<a\b[^>]*>", body)
        # The report is sold on its page, so its first action is the purchase.
        action, target = ("buy", "#comprar") if route == "avaliacao-imoveis-urbanos" else ("proposal", anchor)
        assert any(
            f'data-cta-id="{route}-hero-{action}"' in a and f'href="{target}"' in a
            for a in links
        )
        assert body.count(f'id="{anchor[1:]}"') == 1
        head = inspect_search_head(raw, f"/{route}/")
        assert head["canonical"] == f"https://confenge.com.br/{route}/"
        assert not head["noindex"]
        assert not head["problems"]
        structured = json.loads(
            re.search(r'<script type="application/ld\+json">(.+?)</script>', raw, re.S)[1]
        )
        faq = next(node for node in structured["@graph"] if node["@type"] == "FAQPage")
        visible = dict(
            (html.unescape(q), html.unescape(a))
            for q, a in re.findall(r"<summary>([^<]+)</summary><p>([^<]+)</p>", faq_section)
        )
        assert visible == {
            node["name"]: node["acceptedAnswer"]["text"] for node in faq["mainEntity"]
        }
        assert set(questions) <= visible.keys()
        assert faq_section in body[: body.index(f'id="{anchor[1:]}"')]


def test_budget_routes_price_reference_and_contract_regime_to_different_guides():
    _, body = body_for("quantitativos-orcamento-obras")
    section = body.split('id="guias-relacionados"', 1)[1].split("</section>", 1)[0]
    for guide in (
        "sinapi-desonerado-nao-desonerado",
        "empreitada-preco-global-preco-unitario",
    ):
        assert f'href="/conteudos/{guide}/"' in section
        assert (ROOT / "conteudos" / guide / "index.html").is_file()


def test_valuation_distinguishes_formal_report_from_initial_opinion():
    raw, body = body_for("avaliacao-imoveis-urbanos")
    assert "Laudo de avaliação de imóveis urbanos" in inspect_search_head(
        raw, "/avaliacao-imoveis-urbanos/"
    )["title"]
    assert "venda, compra, inventário ou partilha" in body[:body.index('id="service-signal-title"')]
    assert "Uma opinião preliminar ajuda a orientar uma decisão inicial." in body
    assert "Antes de contratar, confirme as exigências do cartório ou do juízo." in body


def test_valuation_names_standard_purposes_field_base_and_dispute_bridge():
    raw, body = body_for("avaliacao-imoveis-urbanos")
    head = inspect_search_head(raw, "/avaliacao-imoveis-urbanos/")
    assert "com ART" in head["title"]
    assert "ABNT NBR 14653" in head["description"]
    for purpose in (
        "Inventário, partilha e divórcio",
        "Garantia e financiamento",
        "Desapropriação e processos judiciais",
    ):
        assert purpose in body
    assert "graus de fundamentação" in body
    assert "Combinamos o acesso e o trabalho de campo conforme o imóvel, o município e a finalidade." in body
    assert "Qual a diferença entre PTAM e laudo de avaliação?" in body
    assert "Por quanto tempo o laudo é válido?" in body
    assert 'href="/assistencia-tecnica-pericial-engenharia/"' in body
    assert 'href="/avaliacao-imoveis-urbanos/#amostra-avaliacao-imoveis-urbanos"' in body
    assert "—" not in body[body.index('id="service-title"'):]


def test_project_review_and_coordination_answer_structural_and_ifc_questions():
    _, review = body_for("revisao-tecnica-projetos-engenharia")
    assert "Vocês revisam projeto estrutural?" in review
    _, coordination = body_for("compatibilizacao-projetos-engenharia")
    assert "modelos BIM em IFC" in coordination
