"""Validação da oferta nacional autorizada de avaliação de imóvel urbano."""

import html
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2]
ROUTE = "/avaliacao-imoveis-urbanos/"
SITE = "https://confenge.com.br"
GUIDES = (
    "/conteudos/modelo-laudo-avaliacao-imovel/",
    "/conteudos/como-avaliar-imovel-para-venda/",
    "/conteudos/ptam-ou-laudo-de-avaliacao/",
)


def page(route):
    return (ROOT / route.lstrip("/") / "index.html").read_text(encoding="utf-8")


def json_file(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def test_offer_authorization_is_exact_route_and_does_not_activate_checkout():
    record = json_file("data/commercial/urban-property-valuation-public-price.v1.json")
    assert record["route"] == ROUTE
    assert record["public_display_authorized"] is True
    for field in ("checkout_authorized", "buyable", "margin_validated"):
        assert record[field] is False
    assert record["published_price"]["amount_cents"] == 89900
    assert record["published_price"]["currency"] == "BRL"
    assert record["delivery"]["business_days"] == 10
    express = record["express_delivery"]
    assert express["amount_cents"] == 2 * record["published_price"]["amount_cents"] == 179800
    assert express["hours"] == 24
    assert (ROOT / record["founder_decision"]["record"]).is_file()
    registry = json_file("data/organic/public-family-registry.json")
    family = next(f for f in registry["families"] if ROUTE in f["match"].get("routes", []))
    assert family["profile"] == "priced_offer"
    catalog = json_file("data/offers/multivertical/catalog.v2.json")
    offer = next(o for o in catalog["offers"] if o["offer_id"] == record["offer_id"])
    assert offer["price_model"]["public_amount_cents"] is None
    assert offer["sla_window"]["public_days"] is None


def test_first_fold_terms_and_both_primary_agenda_links():
    landing = page(ROUTE)
    hero = landing.split('class="svc-open"', 1)[1].split("</section>", 1)[0]
    visible = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", hero)))
    for phrase in ("R$ 899 por imóvel", "laudo e ART incluídos", "10 dias úteis", "24 horas por R$ 1.798", "todo o Brasil",
                   "disponibilidade da agenda pelo WhatsApp", "documentos necessários"):
        assert phrase in visible, phrase
    assert "R$ 599" not in landing
    assert "{{" not in landing
    # A página diz quando a contagem começa: a regra geral no topo, a regra
    # das 24 horas por inteiro uma vez e a resposta da dúvida em outras palavras.
    assert "O prazo começa na data de início confirmada" in visible
    assert "A contagem começa quando a agenda está confirmada" in landing
    start = "As 24 horas contam a partir da confirmação da agenda, dos documentos completos e da vistoria realizada, quando ela for necessária."
    assert landing.count(start) == 1
    assert "O prazo começa na data de início confirmada, após o recebimento dos documentos necessários." in landing
    assert not re.search(r"a partir de R\$|ART quando aplicável ao ato|comprar agora|pagar agora", landing, re.I)
    contact = landing.split('id="contato-avaliacao-imoveis-urbanos"', 1)[1]
    for section in (hero, contact):
        primary = re.search(r'<a\b[^>]*class="button button-primary[^>]*href="([^"]+)"', section)
        href = urlsplit(html.unescape(primary.group(1)))
        assert (href.scheme, href.netloc, href.path) == ("https", "wa.me", "/5548988344559")
        message = parse_qs(href.query)["text"][0]
        assert SITE + ROUTE in message and all(q in message for q in ("Tipo de imóvel:", "Município/UF:", "Finalidade:"))
        assert not re.search(r"CPF|matrícula|documento pessoal", message, re.I)


def test_indexable_content_and_downloads_support_one_commercial_destination():
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    for route in (ROUTE, *GUIDES):
        markup = page(route)
        assert markup.count(f'<link rel="canonical" href="{SITE}{route}"') == 1
        assert re.search(r'<meta name="robots" content="index,follow', markup)
        assert len(re.findall(r"<h1(?:\s|>)", markup)) == 1
        title = html.unescape(re.search(r"<title>([^<]+)</title>", markup).group(1))
        assert 30 <= len(title) <= 65, title
        assert f"<loc>{SITE}{route}</loc>" in sitemap
        if route != ROUTE:
            article = markup.split('<article class="article-main">', 1)[1].split("</article>", 1)[0]
            assert f'href="{ROUTE}"' in article and "R$ 899" not in article and "R$ 599" not in article
    directory = page("/servicos/")
    assert 'data-cta-id="services-valuation-offer"' in directory and 'id="servico-avaliacao"' in directory
    assert f'href="{ROUTE}" data-event-name="cta_click" data-cta-id="home-valuation-offer"' in page("/")
    assets = ROOT / "assets/avaliacao-imobiliaria"
    for ext in ("docx", "pdf"):
        basename = f"roteiro-para-laudo-avaliacao-imovel.{ext}"
        assert f'href="/assets/avaliacao-imobiliaria/{basename}" download' in page(GUIDES[0])
        assert (assets / basename).is_file()
    with ZipFile(assets / "roteiro-para-laudo-avaliacao-imovel.docx") as docx:
        assert docx.testzip() is None
        assert docx.read("word/document.xml").count(b"<w:sdt>") == 8
    assert (assets / "roteiro-para-laudo-avaliacao-imovel.pdf").read_bytes().startswith(b"%PDF-")
