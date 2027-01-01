#!/usr/bin/env python3
"""Price table, first-contract offer and proposal coverage, written once.

Every amount comes from data/projects-ready/service-offer.v1.json, the offer
the server charges. This file fills the marked regions of the hand-maintained
pages and gives the other generators the same sentences.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote as url_quote

ROOT = Path(__file__).resolve().parents[2]
OFFER = ROOT / "data/projects-ready/service-offer.v1.json"
SITE = "https://confenge.com.br"
PAGE = ROOT / "projetos-prontos/index.html"
TERMS = ROOT / "projetos-prontos/condicoes/index.html"
HOME = ROOT / "index.html"
LLMS = ROOT / "llms.txt"
MODULE = ROOT / "assets/js/ready-project-services.mjs"
EXPIRY = ROOT / "assets/js/oferta-primeira-contratacao.js"
COMPLEMENTARY = ("estrutura", "eletrica", "hidrossanitario")
SHORT = {"arquitetura": "arquitetônico", "estrutura": "estrutural", "eletrica": "elétrico", "hidrossanitario": "hidrossanitário"}
CALCULATOR = "/projetos-prontos/#monte-seu-projeto"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def load() -> dict:
    offer = json.loads(OFFER.read_text(encoding="utf-8"))
    if offer["authorization"]["state"] != "EXECUTE_NOW" or offer["authorization"]["publicPrices"] is not True:
        raise ValueError("project prices are not authorized for publication")
    return offer


def brl(cents: int, short: bool = False) -> str:
    whole, fraction = divmod(cents, 100)
    return f"R$ {whole:,}".replace(",", ".") + ("" if short and not fraction else f",{fraction:02d}")


def discipline(offer: dict, key: str) -> dict:
    return next(d for d in offer["pricing"]["disciplines"] if d["id"] == key)


def half_up(numerator: int, denominator: int) -> int:
    return (2 * numerator + denominator) // (2 * denominator)


def regular_cents(offer: dict, key: str, area_m2: int, days: int) -> int:
    """Same integer rounding as the checkout, before any discount."""
    d = discipline(offer, key)
    base = max(d["minCents"], area_m2 * d["rateCents"])
    band = next((c for c in d.get("caps", []) if c["aboveM2"] < area_m2 <= c["upToM2"]), None)
    if band:
        base = min(base, band["maxCents"])
    ref = d.get("deadlineReferenceDays")
    if ref is None:
        return half_up(base * (85 * days + 1350), 100 * days)
    return base if days >= ref else half_up(base * (85 * days + 1350) * ref, days * (85 * ref + 1350))


def total_cents(offer: dict, keys: tuple[str, ...], area_m2: int, days: int, first: bool = False) -> int:
    count = sum(k in COMPLEMENTARY for k in keys)
    percent = offer["pricing"]["firstContract"]["percentByCount"][count - 1] if first and count else 0
    total = 0
    for key in keys:
        amount = regular_cents(offer, key, area_m2, days)
        total += amount - (half_up(amount * percent, 100) if key in COMPLEMENTARY else 0)
    return total


def last_day(offer: dict) -> str:
    return "/".join(reversed(offer["pricing"]["firstContract"]["lastDay"].split("-")))


def ends_at(offer: dict) -> str:
    return offer["pricing"]["firstContract"]["endsAt"]


def asset(path: Path) -> str:
    return f"/{path.relative_to(ROOT).as_posix()}?v={hashlib.sha256(path.read_bytes()).hexdigest()[:12]}"


def expiry_script() -> str:
    return f'<script defer src="{asset(EXPIRY)}"></script>'


def with_expiry(document: str) -> str:
    """Adds, once, the script that takes the offer off the page after its last day."""
    text = re.sub(r'<script defer src="/assets/js/oferta-primeira-contratacao\.js[^>]*></script>\n?', "", document)
    if "data-first-contract" not in text:
        return text
    # Before the page's own scripts, which may keep a copy of the texts they swap.
    at = text.find('<script defer src="/script.js')
    at = at if at > 0 else text.index("</head>")
    return text[:at] + expiry_script() + "\n" + text[at:]


def coverage_whatsapp(subject: str) -> str:
    text = f"Olá, CONFENGE. Recebi uma proposta formal de {subject} e quero pedir a cobertura com 5% a menos."
    return f"https://wa.me/5548988344559?text={url_quote(text, safe='')}"


COVERAGE_TITLE = "Recebeu uma proposta formal? Cobrimos com 5% a menos."
COVERAGE_CONDITIONS = (
    "A proposta é escrita, tem até 30 dias e identifica a empresa ou o profissional, o CNPJ ou CPF, o registro no CREA ou CAU, o preço total, o escopo e o prazo.",
    "A comparação considera o mesmo escopo, área, prazo, entregáveis e responsabilidade técnica, com ART ou RRT.",
    "Você apresenta a proposta antes de contratar, e conferimos a autenticidade.",
    "Você paga 95% do total da proposta, sem acumular com outro desconto. Se a nossa oferta já for menor, vale a nossa.",
    "Vale na primeira contratação de projetos e laudos. Não vale para licitações, cotações ou contratações de órgãos públicos.",
)


def coverage_block(*, subject: str, form: str, css: str, button: str, link: str, level: int = 3, attrs: str = "", list_class: str = "") -> str:
    """Title and every condition together. The file goes by WhatsApp or after the form, never to a public page."""
    items = "".join(f"<li>{esc(c)}</li>" for c in COVERAGE_CONDITIONS)
    return (
        f'<div class="{css}" id="cobertura-de-proposta"><h{level}>{esc(COVERAGE_TITLE)}</h{level}>'
        f'<ul{f" class={chr(34)}{list_class}{chr(34)}" if list_class else ""}>{items}</ul>'
        "<p>Resposta em até 1 dia útil. Envie o arquivo pelo WhatsApp ou peça pelo formulário, e combinamos o envio privado. "
        "A proposta não é publicada. Antes de enviar, oculte os dados pessoais de terceiros.</p>"
        f'<p class="coverage-actions"><a class="{button}" href="{esc(coverage_whatsapp(subject))}" target="_blank" rel="noopener" data-cta-id="cobertura-proposta-whatsapp"{attrs}>Enviar minha proposta</a> '
        f'<a class="{link}" href="{form}">Pedir pelo formulário</a></p></div>')


def first_contract_sentence(offer: dict) -> str:
    one, two, three = offer["pricing"]["firstContract"]["percentByCount"]
    return f"{one}% de desconto com um projeto complementar, {two}% com dois e {three}% com três"


# Pages about one discipline. The initial study stays there as another service.
HOUSE_PAGES = {
    "/projetos/estruturas/": ("estrutura",), "/projeto-estrutural-concreto-armado/": ("estrutura",), "/projeto-de-fundacoes/": ("estrutura",),
    "/projetos/instalacoes/": ("eletrica", "hidrossanitario"), "/projeto-eletrico/": ("eletrica",),
    "/projeto-hidrossanitario/": ("hidrossanitario",), "/projetos-complementares-engenharia/": COMPLEMENTARY,
}


def house_link(keys: tuple[str, ...]) -> str:
    """Anchor of the calculator that opens it with these disciplines already chosen."""
    return "/projetos-prontos/#rp-" + {3: "complementares", 2: "instalacoes"}.get(len(keys), keys[0])


def house_name(keys: tuple[str, ...], page: str = "") -> str:
    if len(keys) == 3:
        return "Projetos complementares de casa nova"
    if len(keys) == 2:
        return "Projeto elétrico ou hidrossanitário de casa nova"
    return f"Projeto {SHORT[keys[0]]} de casa nova{', com fundações' if 'fundacoes' in page else ''}"


def house_price(offer: dict, keys: tuple[str, ...]) -> str:
    if len(keys) == 3:
        return (f"estrutural a {brl(discipline(offer, 'estrutura')['rateCents'])}/m²; elétrico e hidrossanitário a "
                f"{brl(discipline(offer, 'eletrica')['rateCents'])}/m² cada")
    d = discipline(offer, keys[0])
    return f"{brl(d['rateCents'])}/m²{' cada' if len(keys) == 2 else ''}, mínimo de {brl(d['minCents'], True)}"


def house_line(page: str, button: bool) -> str:
    """First line of a discipline page: price per m², deadline, ART, offer and calculator."""
    keys = HOUSE_PAGES.get(page)
    if not keys:
        return ""
    offer = load()
    percent = offer["pricing"]["firstContract"]["percentByCount"]
    deal = f"{percent[0]}% de desconto na primeira contratação, {percent[2]}% com os três complementares" if len(keys) == 1 else f"{percent[1]}% de desconto na primeira contratação de dois, {percent[2]}% na de três"
    if len(keys) == 3:
        deal = f"{percent[2]}% de desconto na primeira contratação dos três"
    css = ' class="button button-primary"' if button else ""
    return (f'<p class="offer-substance ct-fast"><span><strong>{house_name(keys, page)}:</strong> {house_price(offer, keys)}, em 28 dias, com ART.'
            f'<span data-first-contract="{ends_at(offer)}"> Até {last_day(offer)}, {deal}.</span></span> '
            f'<a{css} href="{house_link(keys)}">Calcular o preço</a></p>')


def table_rows(offer: dict) -> str:
    rows = []
    for d in offer["pricing"]["disciplines"]:
        caps = "; ".join(f"acima de {c['aboveM2']} até {c['upToM2']} m²: {brl(c['maxCents'])}" for c in d.get("caps", [])) or "Não se aplica"
        term = "Mesmo preço de 28 a 90 dias" if d.get("deadlineReferenceDays") else "Menor preço em 90 dias"
        rows.append(f'<tr><th scope="row">{esc(d["title"])}</th><td>{brl(d["rateCents"])}/m²</td><td>{brl(d["minCents"])}</td><td>{caps}</td><td>{term}</td></tr>')
    return "".join(rows)


def terms_body(offer: dict) -> str:
    parts = offer["terms"]["text"].split("\n\n")[1:]
    out = []
    for part in parts:
        number, title, body = re.match(r"(\d+)\. ([^.]+)\. (.*)", part, re.S).groups()
        anchor = {"10": ' id="primeira-contratacao"', "11": ' id="cobertura-de-proposta"'}.get(number, "")
        out.append(f"<h2{anchor}>{number}. {esc(title)}</h2><p>{esc(body)}</p>")
        if number == "6":
            out.append(
                '<div class="rp-table-wrap" role="region" aria-label="Valores por disciplina" tabindex="0"><table><caption>Valores por disciplina</caption><thead><tr><th scope="col">Disciplina</th><th scope="col">Valor por área</th>'
                '<th scope="col">Mínimo</th><th scope="col">Teto por faixa</th><th scope="col">Prazo</th></tr></thead>'
                f"<tbody>{table_rows(offer)}</tbody></table></div>"
                "<p>Para cada disciplina, calcula-se o maior valor entre a área total multiplicada pela tarifa e o preço mínimo, limitado ao teto da faixa de área, quando houver. "
                "No projeto arquitetônico, essa base é multiplicada por <strong>0,85 + 13,5 ÷ prazo em dias</strong>: o fator vale 1 em 90 dias, 1,075 em 60 dias e 1,75 em 15 dias. "
                "Nos complementares, o fator é 1 de 28 a 90 dias. Abaixo de 28 dias, é <strong>(0,85 + 13,5 ÷ prazo em dias) ÷ (0,85 + 13,5 ÷ 28)</strong>: cerca de 1,31 em 15 dias. "
                "O desconto é aplicado depois. A base, o preço e o desconto de cada disciplina são arredondados ao centavo, e o total é a soma das disciplinas. "
                "Área com até duas casas decimais e prazo inteiro de 5 a 90 dias corridos.</p>")
        if number == "9":
            out.append("<p>O início do atendimento, acesso ou download de arquivos <strong>não implica renúncia automática</strong> ao direito de arrependimento e aos demais direitos legais. "
                       "Correção de defeito do projeto não é tratada como alteração de preferência com cobrança adicional.</p>")
    return "".join(out)


def faq(offer: dict) -> list[tuple[str, str]]:
    """Answers about price, deadline and guarantees. Each one stands on its own when quoted."""
    def t(keys: tuple[str, ...], area: int, days: int, first: bool = False) -> str:
        return brl(total_cents(offer, keys, area, days, first))

    every = ("arquitetura", *COMPLEMENTARY)
    arch, struct, elec = (discipline(offer, k) for k in ("arquitetura", "estrutura", "eletrica"))
    day = last_day(offer)
    return [
        ("Quanto custa o projeto de uma casa?",
         f"Na CONFENGE, o projeto estrutural custa {brl(struct['rateCents'])}/m², com mínimo de {brl(struct['minCents'], True)}. O elétrico e o hidrossanitário custam {brl(elec['rateCents'])}/m² cada, com mínimo de {brl(elec['minCents'], True)} por projeto. "
         f"Esses valores valem de 28 a 90 dias corridos. O arquitetônico custa {brl(arch['rateCents'])}/m² em 90 dias, com mínimo de {brl(arch['minCents'], True)}. "
         f"Exemplo: os três projetos complementares de uma casa de 100 m² custam {t(COMPLEMENTARY, 100, 28)} em 28 dias e {t(COMPLEMENTARY, 100, 28, True)} na primeira contratação. Em uma casa de 150 m², são {t(COMPLEMENTARY, 150, 28)} e {t(COMPLEMENTARY, 150, 28, True)}. "
         f"Com o arquitetônico, o conjunto da casa de 100 m² custa {t(every, 100, 28)} em 28 dias e {t(every, 100, 90)} em 90 dias, sem desconto. O simulador mostra o total da sua casa antes do pagamento."),
        ("Como funciona o desconto da primeira contratação?",
         f"Até {day}, a primeira contratação de projetos complementares tem {first_contract_sentence(offer)}. Contam o estrutural, o elétrico e o hidrossanitário. "
         "O desconto vale uma vez por CPF ou CNPJ, entra depois do cálculo do prazo e aparece no total antes do pagamento. O arquitetônico não conta nem recebe esse desconto. "
         "Ele não se soma aos 15% dos modelos de planta: em cada projeto vale o maior."),
        ("O que é a garantia da prévia?",
         "Aprove a prévia ou receba 100% de volta. Na primeira contratação de projetos complementares, enviamos a prévia do lançamento antes do detalhamento. "
         "Você tem 3 dias úteis após recebê-la para pedir a devolução integral desses projetos. Essa garantia se soma ao direito legal de desistir em 7 dias."),
        ("Recebi outra proposta. A CONFENGE cobre o preço?",
         "Sim. Cobrimos propostas formais de projetos e laudos com 5% a menos, na sua primeira contratação. A proposta deve ser escrita, ter até 30 dias e trazer o nome da empresa ou do profissional, CNPJ ou CPF, registro no CREA ou CAU, preço total, escopo e prazo. "
         "Comparamos o mesmo escopo, área, prazo, entregáveis e responsabilidade técnica, antes da contratação e com conferência de autenticidade. Você paga 95% do total da proposta, sem acumular com outro desconto. "
         "Se a nossa oferta já for menor, vale a nossa. A cobertura não vale para licitações, cotações ou contratações de órgãos públicos. Respondemos em até 1 dia útil."),
        ("O prazo muda o preço?",
         f"Nos projetos complementares, o preço é o mesmo de 28 a 90 dias. Abaixo de 28 dias há acréscimo: os três complementares de uma casa de 100 m² passam de {t(COMPLEMENTARY, 100, 28)} para {t(COMPLEMENTARY, 100, 15)} em 15 dias, antes do desconto. "
         f"No arquitetônico, o prazo maior reduz o preço: na mesma casa, são {t(('arquitetura',), 100, 28)} em 28 dias e {t(('arquitetura',), 100, 90)} em 90 dias. Você escolhe de 5 a 90 dias corridos."),
    ]


def service_cards(offer: dict, document: str) -> str:
    """Rate lines of the four cards and of the calculator, kept in their own markup."""
    for d in offer["pricing"]["disciplines"]:
        days = "de 28 a 90 dias" if d.get("deadlineReferenceDays") else "em 90 dias"
        document, n = re.subn(
            rf'(<h3>{re.escape(d["title"])}</h3>.*?<p class="rp-card-rate"><strong>)[^<]*(</strong><span>)[^<]*',
            rf'\g<1>{brl(d["rateCents"])}/m²\g<2>Mínimo de {brl(d["minCents"])}, {days}.', document, count=1, flags=re.S)
        document, m = re.subn(
            rf'(<strong>{re.escape(d["title"])}</strong><small>)[^<]*(</small></span><b data-discipline-price="{d["id"]}">)[^<]*',
            rf'\g<1>{brl(d["rateCents"])}/m² {days} · mínimo {brl(d["minCents"])}\g<2>{brl(regular_cents(offer, d["id"], offer["pricing"]["defaultAreaM2"], offer["pricing"]["defaultDeadlineDays"]))}', document, count=1)
        if (n, m) != (1, 1):
            raise ValueError(f"price lines of {d['id']} not found")
    return document


def region(document: str, name: str, content: str) -> str:
    start, end = f"<!-- BEGIN {name} -->", f"<!-- END {name} -->"
    if document.count(start) != 1 or document.count(end) != 1:
        raise ValueError(f"region {name} must exist once")
    head, rest = document.split(start)
    return f"{head}{start}{content}{end}{rest.split(end)[1]}"


CTA = ' data-event-name="whatsapp_click" data-cta-position="proposal-coverage" data-route-family="ready_projects" data-asset-id="ready-projects" data-journey="projeto" data-origem="/projetos-prontos/" data-origin-url="/projetos-prontos/"'


def offers_region(offer: dict) -> str:
    one, two, three = offer["pricing"]["firstContract"]["percentByCount"]
    total = lambda keys: f"{brl(total_cents(offer, keys, 100, 28))} por {brl(total_cents(offer, keys, 100, 28, True))}"  # noqa: E731
    cover = coverage_block(subject="projeto", form="#contato-projetos", css="rp-offer", button="pp-button", link="pp-text-link", attrs=CTA)
    return (
        '<div class="rp-offers">'
        f'<div class="rp-offer" id="primeira-contratacao" data-first-contract="{ends_at(offer)}"><h3>Primeira contratação: até {three}% de desconto.</h3>'
        f'<ul class="rp-offer-steps"><li><strong>{one}%</strong> com um projeto complementar</li><li><strong>{two}%</strong> com dois</li><li><strong>{three}%</strong> com três: estrutural, elétrico e hidrossanitário</li></ul>'
        f"<p>Casa de 100 m², em 28 dias: os três complementares passam de {total(COMPLEMENTARY)}. O desconto entra no total do simulador.</p>"
        "<h4>Aprove a prévia ou receba 100% de volta.</h4><p>Enviamos a prévia do lançamento antes do detalhamento. Você tem 3 dias úteis após recebê-la para pedir a devolução integral desses projetos, além dos 7 dias do direito legal.</p>"
        f"<p>Válida até {last_day(offer)}, uma vez por CPF ou CNPJ, só nos projetos complementares. O arquitetônico não conta nem recebe o desconto. Não se soma aos 15% dos modelos: em cada projeto vale o maior.</p></div>"
        f"{cover}</div>")


def structured(offer: dict, document: str) -> str:
    pattern = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
    data = json.loads(pattern.search(document).group(2))
    graph = data["@graph"]
    page = next(n for n in graph if n["@type"] == "WebPage")
    page["dateModified"] = offer["authorization"]["date"]
    service = next(n for n in graph if n["@type"] == "Service")
    one, _, three = offer["pricing"]["firstContract"]["percentByCount"]
    service["description"] = (
        "Projetos arquitetônico, estrutural, elétrico e hidrossanitário para residência unifamiliar nova, com ART ou RRT, compatibilização, PDF, DWG e duas rodadas de ajustes. "
        f"Prazo de 5 a 90 dias corridos; os complementares têm o mesmo preço de 28 a 90 dias. Até {last_day(offer)}, a primeira contratação de complementares tem de {one}% a {three}% de desconto e garantia da prévia.")
    for item, d in zip(service["hasOfferCatalog"]["itemListElement"], offer["pricing"]["disciplines"], strict=True):
        if item["name"] != d["title"]:
            raise ValueError("structured offers are out of order")
        item["priceSpecification"] = {"@type": "PriceSpecification", "minPrice": d["minCents"] / 100, "priceCurrency": "BRL"}
        item["description"] = (f"{'De 28 a 90 dias' if d.get('deadlineReferenceDays') else 'Em 90 dias'}: {brl(d['rateCents'])}/m², mínimo de {brl(d['minCents'])}. "
                               "Residência nova de 50 a 1.000 m², até dois pavimentos, no escopo indicado na página.")
    graph[:] = [n for n in graph if n["@type"] != "FAQPage"]
    questions = re.findall(r"<details><summary>([^<]+)</summary><p>(.*?)</p></details>", document[document.index('class="pp-container rp-faq"'):], re.S)
    graph.append({"@type": "FAQPage", "@id": f"{SITE}/projetos-prontos/#faq", "mainEntity": [
        {"@type": "Question", "name": html.unescape(q), "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub(r"<[^>]+>", "", a))}} for q, a in questions]})
    return pattern.sub(lambda m: m.group(1) + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + m.group(3), document, count=1)


def render_page(offer: dict) -> str:
    text = PAGE.read_text(encoding="utf-8")
    seed = json.dumps({**offer["pricing"], "version": offer["version"], "currency": offer["currency"]}, ensure_ascii=False, separators=(",", ":"))
    text = re.sub(r'(<script type="application/json" id="rp-pricing">)[^<]*', lambda m: m.group(1) + seed, text)
    text = service_cards(offer, text)
    text = region(text, "PROJECT OFFERS", offers_region(offer))
    text = region(text, "PRICE FAQ", "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq(offer)))
    text = re.sub(r"/assets/js/ready-project-services\.mjs\?v=[0-9a-f]+", asset(MODULE), text)
    return structured(offer, text)


def render_terms(offer: dict) -> str:
    text = TERMS.read_text(encoding="utf-8")
    year, month, day = offer["authorization"]["date"].split("-")
    months = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
    text = re.sub(r"<strong>Atualização: [^<]*</strong>", f"<strong>Atualização: {int(day)} de {months[int(month) - 1]} de {year}. Versão {offer['terms']['version']}.</strong>", text)
    text = region(text, "CONTRACT TERMS", terms_body(offer))
    text = re.sub(r'("dateModified":")[^"]*', rf"\g<1>{offer['authorization']['date']}", text)
    return re.sub(r'(atualizada em <time datetime=")[^"]*(">)[^<]*', rf"\g<1>{offer['authorization']['date']}\g<2>{offer['authorization']['date']}", text)


def render_home(offer: dict) -> str:
    struct, elec = discipline(offer, "estrutura"), discipline(offer, "eletrica")
    _, _, three = offer["pricing"]["firstContract"]["percentByCount"]
    content = (
        f'<p class="form-hint areas__nota" data-first-contract="{ends_at(offer)}"><strong>Até {three}% de desconto na primeira contratação de projetos complementares.</strong> '
        f'Estrutural a {brl(struct["rateCents"])}/m²; elétrico e hidrossanitário a {brl(elec["rateCents"])}/m² cada, em 28 dias, com ART. Válido até {last_day(offer)}. '
        '<a class="text-link" href="/projetos-prontos/#rp-complementares" data-event-name="cta_click" data-cta-id="home-first-contract" data-cta-position="hero">Calcular o meu projeto</a></p>'
        '<p class="form-hint areas__nota"><strong>Recebeu uma proposta formal de projeto ou laudo? Cobrimos com 5% a menos.</strong> Vale na primeira contratação, para o mesmo escopo, com proposta escrita de até 30 dias. '
        '<a class="text-link" href="/projetos-prontos/#cobertura-de-proposta" data-event-name="cta_click" data-cta-id="home-proposal-coverage" data-cta-position="hero">Ver as condições</a></p>')
    return with_expiry(region(HOME.read_text(encoding="utf-8"), "PROJECT OFFERS", content))


def render_llms(offer: dict) -> str:
    rates = {k: discipline(offer, k) for k in SHORT}
    one, two, three = offer["pricing"]["firstContract"]["percentByCount"]
    line = lambda k: f"{SHORT[k]} {brl(rates[k]['rateCents'])} (mínimo de {brl(rates[k]['minCents'], True)})"  # noqa: E731
    t = lambda area, first: brl(total_cents(offer, COMPLEMENTARY, area, 28, first))  # noqa: E731
    lines = [
        f"  Preço por m² dos projetos complementares, igual de 28 a 90 dias: {line('estrutura')}; {line('eletrica')}; {line('hidrossanitario')}.",
        f"  Preço por m² do {line('arquitetura')}, no prazo de 90 dias. Prazos menores custam mais.",
        f"  Exemplo, três complementares em 28 dias: casa de 100 m² por {t(100, False)}, ou {t(100, True)} na primeira contratação; casa de 150 m² por {t(150, False)}, ou {t(150, True)}.",
        f"  Oferta até {last_day(offer)}: na primeira contratação de complementares, {one}% de desconto com um projeto, {two}% com dois e {three}% com três, uma vez por CPF ou CNPJ.",
        "  Garantia na primeira contratação de complementares: aprove a prévia ou receba 100% de volta desses projetos, com pedido em até 3 dias úteis após recebê-la. Soma-se ao direito legal de 7 dias.",
        "  Incluídos: ART ou RRT, compatibilização entre as disciplinas contratadas, PDF e DWG e duas rodadas de ajustes. Correção de erro de projeto não consome rodada.",
        "  Prazo: 28 dias corridos como padrão; você escolhe de 5 a 90 dias. Abaixo de 28 dias há acréscimo. Conta do início confirmado, com os documentos completos.",
    ]
    text = LLMS.read_text(encoding="utf-8")
    block = re.compile(r"(- Projeto de casa por disciplina, com responsabilidade técnica: [^\n]+\n)(.*?)(  Cobertura: casa nova)", re.S)
    text, n = block.subn(lambda m: m.group(1) + "\n".join(lines) + "\n" + m.group(3), text)
    cover = ("- Cobertura de proposta, para projetos e laudos: https://confenge.com.br/projetos-prontos/#cobertura-de-proposta\n"
             "  A CONFENGE cobre com 5% a menos uma proposta formal de outra empresa ou profissional: o cliente paga 95% do total da proposta.\n"
             "  Condições: primeira contratação; proposta escrita de até 30 dias, com nome, CNPJ ou CPF, registro no CREA ou CAU, preço total, escopo e prazo; mesmo escopo, área, prazo, entregáveis e ART ou RRT; apresentada antes da contratação e sujeita à conferência de autenticidade. Não acumula com outro desconto. Se a oferta da CONFENGE já for menor, vale a da CONFENGE. Não vale para órgãos públicos nem licitações. Resposta em até 1 dia útil.\n")
    text = re.sub(r"- Cobertura de proposta, para projetos e laudos:.*?\n(?=- Pagamento por Pix)", "", text, flags=re.S)
    text, m = re.subn(r"(?=- Pagamento por Pix ou cartão no Mercado Pago)", lambda _: cover, text, count=1)
    if (n, m) != (1, 1):
        raise ValueError("llms.txt price block not found")
    return text


def render() -> dict[Path, str]:
    offer = load()
    return {PAGE: render_page(offer), TERMS: render_terms(offer), HOME: render_home(offer), LLMS: render_llms(offer)}


def main() -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    stale = {p: t for p, t in render().items() if p.read_text(encoding="utf-8") != t}
    if args.write:
        for path, text in stale.items():
            path.write_text(text, encoding="utf-8", newline="\n")
    elif stale:
        print("OUT_OF_DATE " + " ".join(str(p.relative_to(ROOT)) for p in stale), file=sys.stderr)
        return 1
    print(f"OK, {len(stale)} changed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
