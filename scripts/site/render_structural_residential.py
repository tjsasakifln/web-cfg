#!/usr/bin/env python3
"""Render /projeto-estrutural-residencial/, the landing page for people who
arrive from the CONFENGE videos and from searches for a residential structure.

Editorial data: data/projects/structural-residential.v1.json. Prices are never
typed there: they are computed from the authorized structural discipline in
data/projects-ready/service-offer.v1.json, with the same integer rounding the
checkout uses.

Usage:
    python scripts/site/render_structural_residential.py --write
    python scripts/site/render_structural_residential.py --check
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.site import project_offer  # noqa: E402
from scripts.site.render_project_pages import (  # noqa: E402
    DATA as PROJECT_DATA,
    SITE,
    SPRITE,
    _breadcrumbs,
    _crumbs,
    _footer,
    _header,
    _icon,
    _jsonld,
    _related,
    _trust_line,
    esc,
)

DATA = ROOT / "data/projects/structural-residential.v1.json"
OFFER = ROOT / "data/projects-ready/service-offer.v1.json"
WHATSAPP = "https://wa.me/5548988344559"
FORM_ID = "formulario-contato"
TABLE_AREAS = (70, 100, 120, 150, 200, 250, 300)
CALC_AREA = 150
CALC_DAYS = 28
TABLE_DAYS = (28, 21, 15, 10, 5)
# The next-state contract (render_cta_form_next_state.mjs) owns the form hints and
# this mark; the strings below repeat its canonical output so both --check agree.
OPTIONAL = ' <span class="optional-mark">opcional</span>'
UFS = "AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split()


def structural_price_cents(area_m2: int, days: int, offer: dict[str, Any]) -> int:
    """Regular price, before any discount, as the checkout computes it."""
    return project_offer.regular_cents(offer, "estrutura", area_m2, days)


def same_price_days(offer: dict[str, Any]) -> str:
    reference = project_offer.discipline(offer, "estrutura")["deadlineReferenceDays"]
    return f"{reference} a {offer['pricing']['deadlineMax']} dias"


def brl(cents: int) -> str:
    whole, fraction = divmod(cents, 100)
    return f"R$ {whole:,}".replace(",", ".") + f",{fraction:02d}"


def entry_prices(offer: dict[str, Any]) -> dict[str, str]:
    """Public rate and its minimum, without the extra charge of short deadlines."""
    pricing = offer["pricing"]
    rate = next(d for d in pricing["disciplines"] if d["id"] == "estrutura")["rateCents"]
    return {"rate": brl(rate), "min": brl(structural_price_cents(pricing["areaMin"], pricing["deadlineMax"], offer))}


def change_percent(before: float, after: float, exponent: int) -> int:
    return round(((after / before) ** exponent - 1) * 100)


def load_offer() -> dict[str, Any]:
    offer = json.loads(OFFER.read_text(encoding="utf-8"))
    authorization = offer["authorization"]
    if authorization["state"] != "EXECUTE_NOW" or authorization["publicPrices"] is not True:
        raise ValueError("structural offer price is not authorized for publication")
    return offer


def _attrs(page: dict[str, Any], *, cta: str, position: str, tema: str = "") -> str:
    values = {
        "journey": "projeto",
        "tema": tema or page["whatsapp_context"],
        "route-family": page["id"],
        "asset-id": page["id"],
        "origem": page["route"],
        "origin-url": page["route"],
        "cta-id": f"{page['id']}-{cta}",
        "cta-position": position,
    }
    return " ".join(f'data-{key}="{esc(value)}"' for key, value in values.items())


def whatsapp_href(message: str) -> str:
    return f"{WHATSAPP}?text={quote('Olá, CONFENGE. ' + message, safe='')}"


def _whatsapp(page: dict[str, Any], message: str, label: str, *, cta: str, position: str, css: str, tema: str = "") -> str:
    return (
        f'<a class="{css}" href="{esc(whatsapp_href(message))}" target="_blank" rel="noopener" '
        f'data-event-name="whatsapp_click" {_attrs(page, cta=cta, position=position, tema=tema)}>{esc(label)}</a>'
    )


def _form_cta(page: dict[str, Any], label: str, *, cta: str, position: str, css: str, need: str, topic: str = "", tema: str = "") -> str:
    topic_attr = f' data-brief-topic="{esc(topic)}"' if topic else ""
    return (
        f'<a class="{css}" href="#{FORM_ID}" data-event-name="project_cta_click" data-brief-need="{esc(need)}"{topic_attr} '
        f'{_attrs(page, cta=cta, position=position, tema=tema)}>{esc(label)}</a>'
    )


GENERIC_MESSAGE = "Quero falar sobre o projeto estrutural da minha casa."
REVIEW_MESSAGE = "Quero uma segunda opinião sobre um projeto estrutural que recebi."


def _hero(data: dict[str, Any], offer: dict[str, Any]) -> str:
    page = data["page"]
    pricing = offer["pricing"]
    discipline = next(d for d in pricing["disciplines"] if d["id"] == "estrutura")
    minimum = structural_price_cents(pricing["areaMin"], pricing["deadlineMax"], offer)
    chips = "".join(
        f'<li><a href="#{esc(t["id"])}" data-topic-link="{esc(t["id"])}">{esc(t["chip"])}</a></li>' for t in data["topics"]
    )
    default = data["default_match"]
    one = pricing["firstContract"]["percentByCount"][0]
    return f'''<section class="pp-hero sl-hero" aria-labelledby="page-title"><div class="pp-container">
<div class="sl-hero__top"><div>
<p class="pp-eyebrow eyebrow">{esc(page['eyebrow'])}</p><h1 id="page-title">{esc(page['h1'])}</h1>
<p class="pp-lead hero-lead">{esc(page['lead'])}</p>
<p class="sl-match__text"><strong data-topic-match-label>{esc(default['label'])}</strong> <a class="sl-match__link" href="#temas" data-topic-match-link>{esc(default['text'])}</a></p></div>
<div class="sl-hero__actions"><a class="pp-button button-primary" data-hero-simulator href="/projetos-prontos/#monte-seu-projeto" data-event-name="project_cta_click" {_attrs(page, cta="hero-simulator", position="hero")}>Calcular o preço e contratar</a>{_form_cta(page, "Pedir proposta em 3 passos", cta="hero-form", position="hero", css="pp-button button-primary", need="").replace("<a ", "<a data-hero-form hidden ", 1)}
{_whatsapp(page, GENERIC_MESSAGE, "Falar no WhatsApp", cta="hero-whatsapp", position="hero", css="pp-button pp-button--outline sl-wa")}
<p class="pp-response">{esc(page['response_note'])}</p></div></div>
<div class="sl-offers">
<article class="sl-offer" aria-labelledby="oferta-projeto"><h2 id="oferta-projeto">Projeto completo com ART</h2>
<p class="sl-price" data-rate-price><strong>{brl(discipline['rateCents'])}/m²</strong> <span>de {same_price_days(offer)}, com mínimo de {brl(minimum)}</span></p>
<p class="offer-substance" data-rate-scope>Casa nova em sistema convencional, de {pricing['areaMin']} a {pricing['areaMax']:,} m² e até dois pavimentos. <span data-first-contract="{project_offer.ends_at(offer)}"><strong>{one}% a menos na 1ª contratação</strong>, até {project_offer.last_day(offer)}.</span></p>
<p class="sl-offer__links"><a class="pp-button pp-button--outline" data-rate-cta href="/projetos-prontos/#monte-seu-projeto" data-event-name="project_cta_click" {_attrs(page, cta="offer-project-simulator", position="hero-offer")}>Calcular o preço</a><a class="sl-link" href="#preco-e-prazo">Ver condições</a></p></article>
<article class="sl-offer" aria-labelledby="oferta-revisao"><h2 id="oferta-revisao">Segunda opinião estrutural</h2>
<p class="sl-price"><strong>Preço por proposta</strong> <span>com prazo combinado, conforme as pranchas e a fase da obra</span></p>
<p>Para quem já tem as pranchas. Você recebe um relatório com os pontos a corrigir e a prioridade de cada um.</p>
<p class="sl-offer__links">{_form_cta(page, "Pedir segunda opinião", cta="offer-review-form", position="hero-offer", css="pp-button pp-button--outline", need="revisao", tema="segunda opinião estrutural")}{_whatsapp(page, REVIEW_MESSAGE, "Falar no WhatsApp", cta="offer-review-whatsapp", position="hero-offer", css="sl-link", tema="segunda opinião estrutural")}</p></article>
</div>
<div class="sl-match"><ul class="sl-chips" aria-label="Temas desta página">{chips}</ul></div>
{_trust_line(page)}
</div></section>'''


def _table(caption: str, head: list[str], rows: list[list[str]], css: str = "") -> str:
    header = "".join(f'<th scope="col">{esc(cell)}</th>' for cell in head)
    body = "".join(
        f'<tr><th scope="row">{esc(row[0])}</th>' + "".join(f"<td>{esc(cell)}</td>" for cell in row[1:]) + "</tr>" for row in rows
    )
    return (
        f'<div class="sl-table-wrap" tabindex="0" role="region" aria-label="{esc(caption)}"><table class="sl-table{css}">'
        f"<caption>{esc(caption)}</caption><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table></div>"
    )


def _calculator(page: dict[str, Any], offer: dict[str, Any]) -> str:
    """Area and deadline to price. Same formula as the checkout, which quotes again."""
    pricing = offer["pricing"]
    discipline = next(d for d in pricing["disciplines"] if d["id"] == "estrutura")
    data = {
        "rate-cents": discipline["rateCents"], "min-cents": discipline["minCents"],
        "area-min": pricing["areaMin"], "area-max": pricing["areaMax"],
        "reference-days": discipline["deadlineReferenceDays"],
        "caps": esc(json.dumps(discipline["caps"], separators=(",", ":"))),
    }
    attrs = " ".join(f'data-{key}="{value}"' for key, value in data.items())
    options = "".join(f'<option value="{d}"{" selected" if d == CALC_DAYS else ""}>{d} dias</option>' for d in TABLE_DAYS)
    return f'''<div class="sl-calc" data-price-calc {attrs}><h3>Calcule para a sua casa</h3>
<div class="sl-calc__fields"><div class="field"><label for="calc-area">Área total, em m²</label><input id="calc-area" inputmode="decimal" autocomplete="off" maxlength="8" value="{CALC_AREA}" aria-describedby="calc-hint calc-total"/></div>
<div class="field"><label for="calc-days">Prazo</label><select id="calc-days">{options}</select></div></div>
<p class="sl-calc__context"><span data-calc-context>{CALC_AREA} m² em {CALC_DAYS} dias</span></p>
<p class="sl-calc__total" id="calc-total" role="status" aria-live="polite"><strong data-calc-total>{brl(structural_price_cents(CALC_AREA, CALC_DAYS, offer))}</strong></p>
<p class="sl-small" id="calc-hint">Some as áreas dos dois pavimentos, se for sobrado. Casa nova em sistema convencional, com ART incluída.</p>
<p class="sl-actions"><a class="pp-button" href="/projetos-prontos/#monte-seu-projeto" data-event-name="project_cta_click" {_attrs(page, cta="price-simulator", position="price")}>Contratar no simulador</a></p></div>'''


def _price_section(data: dict[str, Any], offer: dict[str, Any]) -> str:
    page = data["page"]
    pricing = offer["pricing"]
    entry = entry_prices(offer)
    discipline = project_offer.discipline(offer, "estrutura")

    def price(area: int, days: int) -> str:
        return brl(structural_price_cents(area, days, offer))

    table = _table(
        "Tabela de preço do projeto estrutural de casa nova, com ART",
        ["Área", same_price_days(offer), *(f"{days} dias" for days in TABLE_DAYS[1:])],
        [[f"{area} m²", *(price(area, days) for days in TABLE_DAYS)] for area in TABLE_AREAS],
    )
    return f'''<section class="pp-section pp-section--soft" id="preco-e-prazo" aria-labelledby="price-title"><div class="pp-container">
<header class="sl-head"><h2 id="price-title">Quanto custa um projeto estrutural residencial</h2><p>O valor do projeto estrutural é de {entry['rate']} por m², com mínimo de {entry['min']}, e é o mesmo de {same_price_days(offer)}. Uma casa de 150 m² sai por {price(150, 28)} em 28 dias ou {price(150, 15)} em 15 dias, com ART.</p><p data-first-contract="{project_offer.ends_at(offer)}"><strong>Na primeira contratação, aprove a prévia ou receba 100% de volta.</strong> O desconto é de {pricing["firstContract"]["percentByCount"][0]}% só com o estrutural e de {pricing["firstContract"]["percentByCount"][2]}% com o elétrico e o hidrossanitário juntos, até {project_offer.last_day(offer)}, uma vez por CPF ou CNPJ. <a class="sl-link" href="/projetos-prontos/#primeira-contratacao">Ver a oferta</a></p></header>
<div class="sl-price-grid"><div>{table}
<p class="sl-small">Até 100 m² vale o valor mínimo de cada prazo. Acima de 100 e até 200 m², o preço tem teto de {brl(discipline['caps'][0]['maxCents'])} a partir de 28 dias. A contratação online vai até {pricing['areaMax']:,} m². Prazos em dias corridos, com início e data final confirmados por escrito depois do pagamento e dos documentos completos. Leia as <a href="/projetos-prontos/condicoes/">condições da contratação</a>.</p></div>
{_calculator(page, offer)}</div>
<div class="sl-criteria"><div><h3>Para qual casa vale este preço</h3><ul><li>Casa nova para uma família, de {pricing['areaMin']} a {pricing['areaMax']:,} m² e até dois pavimentos</li><li>Sistema construtivo convencional, como concreto armado e alvenaria</li><li>Terreno plano ou com declive suave</li></ul></div>
<div><h3>O que pede proposta própria</h3><p>Steel frame, container, contenção, subsolo, piscina, terreno inclinado e reforma. O valor depende do sistema, do solo e do que já existe no local.</p><p>{_form_cta(page, "Pedir proposta para minha obra", cta="price-form", position="price", css="sl-link", need="")}</p></div>
<div><h3 id="criterios-revisao">Quando pedir a segunda opinião</h3><ul><li>Você tem as pranchas da estrutura, mesmo sem o memorial de cálculo</li><li>A obra ainda não começou ou já está em andamento</li><li>Você quer saber o que perguntar ao autor, que continua responsável pelo projeto</li></ul></div></div>
</div></section>'''


def _simulator_link(page: dict[str, Any], topic: dict[str, Any]) -> str:
    if not topic.get("simulator"):
        return ""
    return (
        '<a class="pp-button" href="/projetos-prontos/#monte-seu-projeto" data-event-name="project_cta_click" '
        f'{_attrs(page, cta=topic["id"] + "-simulator", position="topic")}>Calcular o preço</a>'
    )


def _topics(data: dict[str, Any]) -> str:
    page = data["page"]
    blocks = []
    for topic in data["topics"]:
        items = "".join(f"<li>{esc(item)}</li>" for item in topic["items"])
        blocks.append(
            f'<article class="sl-topic" id="{esc(topic["id"])}" data-topic="{esc(topic["id"])}" data-topic-subject="{esc(topic["subject"])}" '
            f'data-topic-need="{esc(topic["need"])}"{" data-topic-own-proposal" if topic.get("own_proposal") else ""} data-topic-keywords="{esc(" ".join(topic["keywords"]))}" data-topic-message="{esc(topic["whatsapp"])}">'
            f'<h3>{esc(topic["title"])}</h3><div class="sl-topic__body"><p>{esc(topic["body"])}</p><p class="sl-topic__terms">{esc(topic["terms"])}</p></div>'
            f'<div class="sl-topic__scope"><p><strong>O projeto define</strong></p><ul>{items}</ul></div>'
            f'<p class="sl-topic__actions">{_simulator_link(page, topic)}{_whatsapp(page, topic["whatsapp"], "Falar no WhatsApp", cta=topic["id"] + "-whatsapp", position="topic", css="pp-button sl-wa", tema=topic["subject"])}'
            f'{_form_cta(page, "Pedir proposta", cta=topic["id"] + "-form", position="topic", css="sl-link", need=topic["need"], topic=topic["id"], tema=topic["subject"])}</p></article>'
        )
    return (
        '<section class="pp-section" id="temas" aria-labelledby="topics-title"><div class="pp-container">'
        '<header class="sl-head"><h2 id="topics-title">Projeto estrutural para cada tipo de casa e de obra</h2>'
        '<p>Cada caso pede um cálculo diferente. Vá direto ao seu.</p></header>'
        + "".join(blocks) + "</div></section>"
    )


def _bar(value: float, peak: float, label: str) -> str:
    width = round(100 * value / peak, 1)
    return (
        f'<svg class="sl-bar" viewBox="0 0 100 6" preserveAspectRatio="none" aria-hidden="true">'
        f'<rect width="100" height="6" class="sl-bar__track"/><rect width="{width}" height="6" class="sl-bar__{label}"/></svg>'
    )


def _comparison(item: dict[str, Any]) -> str:
    rows = []
    for measure in item["measures"]:
        ratio = (item["after"] / item["before"]) ** measure["exponent"]
        peak = max(1.0, ratio)
        change = change_percent(item["before"], item["after"], measure["exponent"])
        word = "menos" if change < 0 else "mais"
        rows.append(
            f'<div class="sl-measure"><p><span>{esc(measure["label"])}</span> <strong>{abs(change)}% a {word}</strong></p>'
            f'<div class="sl-measure__row"><span>Antes</span>{_bar(1.0, peak, "before")}</div>'
            f'<div class="sl-measure__row"><span>Depois</span>{_bar(ratio, peak, "after")}</div></div>'
        )
    return (
        f'<article class="sl-compare" id="comparativo-{esc(item["id"])}"><h3>{esc(item["title"])}</h3>'
        f'<p class="sl-compare__change"><span><b>Antes</b> {esc(item["before_label"])}</span><span><b>Depois</b> {esc(item["after_label"])}</span></p>'
        f'{"".join(rows)}<p class="sl-small">{esc(item["note"])} Exemplo demonstrativo.</p></article>'
    )


def _figure(figure: dict[str, Any]) -> str:
    base = f"/assets/figures3d/{figure['asset']}"
    sizes = "(max-width: 840px) calc(100vw - 28px), 590px"

    def srcset(ext: str) -> str:
        return ", ".join(f"{base}-{width}.{ext} {width}w" for width in (560, 840, 1120))

    return (
        f'<figure class="pp-figure"><picture><source type="image/avif" srcset="{srcset("avif")}" sizes="{sizes}"/>'
        f'<img src="{base}-1120.webp" srcset="{srcset("webp")}" sizes="{sizes}" width="1120" height="{figure["height"]}" '
        f'alt="{esc(figure["alt"])}" loading="lazy" decoding="async"/></picture>'
        f'<figcaption><strong>{esc(figure["title"])}</strong> · {esc(figure["caption"])} Exemplo demonstrativo.</figcaption></figure>'
    )


def _proof(data: dict[str, Any]) -> str:
    comparisons = "".join(_comparison(item) for item in data["comparisons"])
    return f'''<section class="pp-section pp-section--soft" id="antes-e-depois" aria-labelledby="proof-title"><div class="pp-container">
<header class="sl-head"><h2 id="proof-title">O que muda quando a estrutura é calculada</h2><p>Duas decisões comuns em casas, antes e depois do cálculo. Toda melhoria tem um efeito em outro ponto, e o projeto mostra os dois lados.</p></header>
<div class="sl-compare-grid">{comparisons}</div>
</div></section>'''


def _deliverables(data: dict[str, Any]) -> str:
    block = data["deliverables"]
    table = _table(
        "As peças do projeto e para que servem", ["Peça", "O que mostra", "Para que serve na obra"],
        [[i["name"], i["content"], i["use"]] for i in block["items"]], " sl-table--text",
    )
    figures = "".join(_figure(figure) for figure in data["figures"])
    return f'''<section class="pp-section pp-section--soft" id="o-que-vem" aria-labelledby="deliverables-title"><div class="pp-container">
<header class="sl-head"><h2 id="deliverables-title">{esc(block["title"])}</h2><p>{esc(block["lead"])}</p></header>
{table}
<div class="sl-figures">{figures}</div>
<p class="sl-actions"><a class="sl-link" href="/casos/demonstrativo-projeto-privado/">Ver um exemplo de projeto, com as peças da entrega</a></p>
</div></section>'''


def _floors(data: dict[str, Any]) -> str:
    block = data["floors"]
    table = _table(
        "Estrutura de casa térrea e de sobrado", ["Parte", "Casa térrea", "Sobrado"],
        [[i["name"], i["one"], i["two"]] for i in block["rows"]], " sl-table--text",
    )
    return f'''<section class="pp-section" id="terrea-ou-sobrado" aria-labelledby="floors-title"><div class="pp-container">
<header class="sl-head"><h2 id="floors-title">{esc(block["title"])}</h2><p>{esc(block["lead"])}</p></header>
{table}
</div></section>'''


def _hiring(data: dict[str, Any]) -> str:
    page, quotes, process = data["page"], data["quotes"], data["process"]
    table = _table(
        "Perguntas para comparar orçamentos", ["Pergunte", "Na contratação online da CONFENGE"],
        [[i["ask"], i["answer"]] for i in quotes["rows"]], " sl-table--text",
    )
    steps = "".join(f'<li><strong>{esc(i["name"])}</strong> {esc(i["text"])}</li>' for i in process["steps"])
    return f'''<section class="pp-section" id="comparar-orcamentos" aria-labelledby="quotes-title"><div class="pp-container">
<header class="sl-head"><h2 id="quotes-title">{esc(quotes["title"])}</h2><p>{esc(quotes["lead"])}</p></header>
<div class="sl-price-grid"><div>{table}</div>
<div class="sl-process"><h3>{esc(process["title"])}</h3><ol>{steps}</ol>
<p class="sl-actions"><a class="pp-button" href="/projetos-prontos/#monte-seu-projeto" data-event-name="project_cta_click" {_attrs(page, cta="compare-simulator", position="compare")}>Contratar no simulador</a> {_form_cta(page, "Pedir proposta", cta="compare-form", position="compare", css="sl-link", need="")}</p></div></div>
</div></section>'''


def _faq(data: dict[str, Any]) -> str:
    rows = "".join(
        f'<details><summary>{esc(item["q"])}</summary><p>{esc(item["a"])}</p></details>' for item in data["faq"]
    )
    return (
        '<section class="pp-section" id="duvidas" aria-labelledby="faq-title"><div class="pp-container sl-faq">'
        f'<h2 id="faq-title">Dúvidas antes de contratar</h2><div>{rows}</div></div></section>'
    )


def _options(items: list[tuple[str, str]], placeholder: str = "") -> str:
    first = f'<option value="">{esc(placeholder)}</option>' if placeholder else ""
    return first + "".join(f'<option value="{esc(value)}">{esc(label)}</option>' for value, label in items)


def _form(data: dict[str, Any]) -> str:
    page = data["page"]
    pid, route = page["id"], page["route"]
    wa = esc(whatsapp_href(GENERIC_MESSAGE))
    mail = "mailto:tiago.sasaki@confenge.com.br?subject=" + quote("Projeto estrutural residencial", safe="")
    needs = _options([(n["id"], n["label"]) for n in data["needs"]])
    # The topic is the shared `tema` field, so the answer is sent even by a plain POST.
    general = page["whatsapp_context"]
    topics = _options([(general, "Selecione, se quiser")] + [(t["subject"], t["chip"]) for t in data["topics"]] + [(f"{general}, outro tema", "Outro tema")])
    phases = _options([(p, p) for p in data["phases"]], "Selecione, se quiser")
    ufs = _options([(uf, uf) for uf in UFS], "Selecione")
    return f'''<section class="pp-section sl-contact" id="contato-projetos" aria-labelledby="proposal-title"><div class="pp-container sl-contact__grid">
<div><h2 id="proposal-title">Conte sua obra em três passos</h2><p>Não precisa ter tudo pronto. Com a cidade, a área e a fase, a equipe já sabe o que perguntar e o que propor.</p>
<p class="pp-response">{esc(page['response_note'])}</p>
<p class="sl-actions">{_whatsapp(page, GENERIC_MESSAGE, "Prefiro o WhatsApp", cta="contact-whatsapp", position="form-alternative", css="pp-button sl-wa")}
<a class="sl-link" href="{esc(mail)}" data-event-name="email_click" {_attrs(page, cta="contact-email", position="form-alternative")}>Enviar por e-mail</a></p></div>
<form class="contact-form sl-form" id="{FORM_ID}" name="diagnostico-confenge" method="POST" action="/.netlify/functions/lead" data-capture-form data-offer-id="" data-cta-position="form" data-cta-id="{pid}-submit" data-ajax="true" data-receipt-required="true" data-success-inline="true" data-form-contract="next-state/v1" data-next-state-profile="service_fit_review" data-runtime-profile="shared_lead_form_v1" data-route-family="{pid}" data-asset-id="{pid}" data-journey="projeto" data-origem="{route}" data-origin-url="{route}"><p class="form-hint" data-form-value>Conte sua necessidade e indique um canal para retorno. Você pode começar com as informações que já tiver.</p>
<p class="form-hint" data-field-purpose>Obrigatórios: nome, um canal de retorno (WhatsApp ou e-mail) e o consentimento; os demais campos são opcionais. WhatsApp aceita DDD e 10 ou 11 dígitos; e-mail precisa de domínio e extensão completos.</p>
<noscript><p class="form-hint form-nojs-note">Sem JavaScript, este formulário não envia. Use o <a href="{wa}">WhatsApp</a> ou o <a href="{esc(mail)}">e-mail</a> ao lado.</p></noscript>
<input type="hidden" name="offer_id" value=""/><input type="hidden" name="terms_id" value=""/><input type="hidden" name="form-name" value="diagnostico-confenge"/><input type="hidden" id="estagio" name="estagio" value="projeto, revisão ou compatibilização"/><input type="hidden" id="jornada-hidden" name="jornada" value="projeto"/>
<input type="hidden" name="asset_id" value="{pid}"/><input type="hidden" name="source_asset_id" value="{pid}"/><input type="hidden" name="route_family" value="{pid}"/><input type="hidden" name="cta_id" value="{pid}-submit"/><input type="hidden" name="origem" value="{route}"/><input type="hidden" name="landing_page" value="{SITE}{route}"/><input type="hidden" name="mensagem" value="" data-brief-output/>
<div class="sl-honeypot" aria-hidden="true"><label for="project-website">Não preencha este campo</label><input id="project-website" name="bot-field" tabindex="-1" autocomplete="off"/></div>
<ol class="sl-progress" aria-hidden="true"><li data-brief-progress="1">Obra</li><li data-brief-progress="2">Local</li><li data-brief-progress="3">Contato</li></ol>
<fieldset class="sl-step is-active" data-brief-step="1"><legend tabindex="-1">1. O que você precisa?</legend>
<div class="field"><label for="brief-need">Serviço{OPTIONAL}</label><select id="brief-need" data-brief="need">{needs}</select></div>
<div class="field"><label for="brief-topic">Tema{OPTIONAL}</label><select id="brief-topic" name="tema" data-brief="topic">{topics}</select></div>
<p class="sl-step__nav"><button class="pp-button" type="button" data-brief-next>Continuar</button></p></fieldset>
<fieldset class="sl-step" data-brief-step="2"><legend tabindex="-1">2. Onde é a obra e em que fase está?</legend>
<div class="sl-fields"><div class="field"><label for="brief-city">Cidade{OPTIONAL}</label><input id="brief-city" data-brief="city" autocomplete="address-level2" maxlength="80"/></div>
<div class="field"><label for="brief-uf">UF{OPTIONAL}</label><select id="brief-uf" data-brief="uf" autocomplete="address-level1">{ufs}</select></div>
<div class="field"><label for="brief-area">Área, em m²{OPTIONAL}</label><input id="brief-area" data-brief="area" inputmode="decimal" maxlength="9"/></div>
<div class="field"><label for="brief-phase">Fase{OPTIONAL}</label><select id="brief-phase" data-brief="phase">{phases}</select></div>
<div class="field sl-wide"><label for="brief-notes">Algo mais?{OPTIONAL}</label><textarea id="brief-notes" data-brief="notes" rows="3" maxlength="1200" placeholder="Conte o que preocupa você. Não inclua dados sensíveis."></textarea></div></div>
<p class="sl-step__nav"><button class="pp-button" type="button" data-brief-next>Continuar</button><button class="sl-back" type="button" data-brief-back>Voltar</button></p></fieldset>
<fieldset class="sl-step" data-brief-step="3"><legend tabindex="-1">3. Como falamos com você?</legend>
<div class="sl-fields"><div class="field sl-wide"><label for="nome">Nome</label><input id="nome" name="nome" autocomplete="name" minlength="2" maxlength="120" required/></div>
<div class="field"><label for="telefone">WhatsApp</label><input id="telefone" name="telefone" type="tel" inputmode="tel" autocomplete="tel" maxlength="20" aria-describedby="contato-hint" pattern="(\\+?55[\\s.\\-]?)?\\(?\\d{{2}}\\)?[\\s.\\-]?9?\\d{{4}}[\\s.\\-]?\\d{{4}}" title="Informe DDD e número, com 10 ou 11 dígitos."/></div>
<div class="field"><label for="email">E-mail</label><input id="email" name="email" type="email" autocomplete="email" maxlength="180" aria-describedby="contato-hint" inputmode="email" pattern="[^@\\s]+@[^@\\s]+\\.[A-Za-z]{{2,}}" title="Informe um e-mail completo, como nome@empresa.com.br."/></div>
<p id="contato-hint" class="form-hint sl-wide">Informe WhatsApp com DDD ou e-mail. Um dos dois basta. Com o e-mail e a área da casa nova, a referência de preço chega na hora.</p></div>
<label class="consent" for="consentimento"><input id="consentimento" name="consentimento" type="checkbox" value="true" required/><span>Autorizo o uso destes dados para atender esta solicitação, conforme a <a href="/privacidade/">Política de Privacidade</a>. Este envio não me inscreve em comunicações promocionais.</span></label>
<div id="turnstile-slot" class="turnstile-slot" hidden data-turnstile-sitekey=""><div class="cf-turnstile" data-theme="light" data-size="compact"></div></div>
<p class="sl-step__nav"><button class="pp-button" type="submit" data-cta-id="{pid}-submit">Solicitar proposta</button><button class="sl-back" type="button" data-brief-back>Voltar</button></p></fieldset>
<p class="form-status" id="form-status" role="status" aria-live="polite"></p>
<p class="form-hint" data-form-boundary>Compartilhe referências técnicas não sigilosas por e-mail ou WhatsApp. Para documentos confidenciais, combinamos uma forma reservada de envio. Dados usados apenas para este retorno; retenção de até 730 dias. A exclusão pode ser pedida pelos canais da <a href="/privacidade/">Política de Privacidade</a>, com o protocolo.</p>
</form></div></section>'''


def _structured_data(page: dict[str, Any], crumbs: list[dict[str, str]], offer: dict[str, Any]) -> str:
    """Add the online offer to the shared graph, with its floor and its limits.

    The rate is a starting price, so it is a `minPrice` per square metre and never
    an `Offer.price`, which a reader could take for the price of the whole project.
    """
    pricing = offer["pricing"]
    discipline = next(d for d in pricing["disciplines"] if d["id"] == "estrutura")
    minimum = structural_price_cents(pricing["areaMin"], pricing["deadlineMax"], offer)
    entry = entry_prices(offer)
    payload = json.loads(_jsonld(page, crumbs))
    service = next(node for node in payload["@graph"] if node["@type"] == "Service")
    service["termsOfService"] = f"{SITE}/projetos-prontos/condicoes/"
    service["offers"] = {
        "@type": "Offer",
        "name": "Projeto estrutural de casa nova em sistema convencional",
        "description": f"{entry['rate']}/m² de {same_price_days(offer)}, com mínimo de {entry['min']}, para casa nova de até dois pavimentos.",
        "url": f"{SITE}/projetos-prontos/#monte-seu-projeto",
        "priceSpecification": {
            "@type": "UnitPriceSpecification",
            "priceCurrency": offer["currency"],
            "minPrice": discipline["rateCents"] / 100,
            "unitCode": "MTK",
            "referenceQuantity": {"@type": "QuantitativeValue", "value": 1, "unitCode": "MTK"},
            "eligibleQuantity": {
                "@type": "QuantitativeValue", "minValue": pricing["areaMin"], "maxValue": pricing["areaMax"], "unitCode": "MTK",
            },
            "eligibleTransactionVolume": {"@type": "PriceSpecification", "priceCurrency": offer["currency"], "minPrice": minimum / 100},
        },
    }
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def render(data: dict[str, Any], offer: dict[str, Any], by_route: dict[str, dict[str, Any]]) -> str:
    page = dict(data["page"])
    page["description"] = page["description"].format(**entry_prices(offer))
    data = {**data, "page": page}
    route = page["route"]
    crumbs = _crumbs(page, by_route)
    index = "".join(
        f'<a href="#{anchor}">{label}</a>'
        for anchor, label in (
            ("preco-e-prazo", "Preço e prazo"), ("temas", "Temas"), ("o-que-vem", "O que vem no projeto"),
            ("comparar-orcamentos", "Comparar orçamentos"), ("duvidas", "Dúvidas"), ("contato-projetos", "Proposta"),
        )
    )
    related = (
        '<section class="pp-section pp-section--related" id="relacionadas" aria-labelledby="related-title"><div class="pp-container">'
        f'<h2 id="related-title" class="sl-related-title">Continue pelo seu caso</h2><ul>{_related(data)}</ul></div></section>'
    )
    rendered = f"""<!DOCTYPE html>
<html class="no-js" lang="pt-BR">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>{esc(page['title'])} | CONFENGE</title>
<meta name="description" content="{esc(page['description'])}"/>
<meta name="robots" content="index,follow,max-image-preview:large"/>
<meta name="theme-color" content="#081b2e"/>
<link rel="canonical" href="{SITE}{esc(route)}"/>
<link rel="icon" href="/assets/favicon-32.png" sizes="32x32" type="image/png"/>
<link rel="manifest" href="/manifest.webmanifest"/>
<meta property="og:type" content="website"/><meta property="og:locale" content="pt_BR"/>
<meta property="og:site_name" content="CONFENGE"/><meta property="og:title" content="{esc(page['title'])}"/>
<meta property="og:description" content="{esc(page['description'])}"/><meta property="og:url" content="{SITE}{esc(route)}"/>
<meta property="og:image" content="{SITE}/assets/og-confenge.jpg"/>
<link rel="preload" as="font" type="font/woff2" href="/assets/archivo-var-latin-b19be0f7.woff2" crossorigin="anonymous"/>
<link rel="stylesheet" href="/styles.css"/><link rel="stylesheet" href="/assets/project-practices.css"/><link rel="stylesheet" href="/assets/structural-residential.css"/>
<script>document.documentElement.classList.replace('no-js','js');</script>
<script defer src="/script.js"></script><script type="module" src="/assets/js/structural-residential.mjs"></script>
<script type="application/ld+json">{_structured_data(page, crumbs, offer)}</script>
</head>
<body data-content-cluster="engineering-projects" data-project-page="{esc(page['id'])}">
<a class="skip-link" href="#conteudo">Pular para o conteúdo</a>
{SPRITE}
{_header('/projetos/', page)}
<main id="conteudo">
{_breadcrumbs(crumbs)}
{_hero(data, offer)}
<nav class="pp-index pp-container" aria-label="Nesta página">{index}</nav>
{_price_section(data, offer)}
{_topics(data)}
{_deliverables(data)}
{_floors(data)}
{_proof(data)}
{_hiring(data)}
{_faq(data)}
{_form(data)}
{related}
</main>
{_footer(page['modified_at'], page['published_at'])}
</body>
</html>
""".replace("1,000 m²", "1.000 m²")

    from scripts.site.search_metadata import normalize_metadata_html

    return project_offer.with_expiry(normalize_metadata_html(rendered, route))


def build() -> tuple[Path, str]:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    hubs = json.loads(PROJECT_DATA.read_text(encoding="utf-8"))["pages"]
    by_route = {item["route"]: item for item in hubs}
    target = ROOT / data["page"]["route"].strip("/") / "index.html"
    return target, render(data, load_offer(), by_route)


def main() -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    target, rendered = build()
    if args.write:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered, encoding="utf-8")
        print(f"wrote {target.relative_to(ROOT)}")
        return 0
    if not target.is_file() or target.read_text(encoding="utf-8") != rendered:
        print(f"STALE: {target.relative_to(ROOT)}; run with --write", file=sys.stderr)
        return 1
    print("structural residential page: current")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
