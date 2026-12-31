#!/usr/bin/env python3
"""Render institutional service pages and the condominium editorial hub."""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote, urlsplit


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data" / "services" / "institutional-service-pages.v1.json"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.pseo.html_shell import breadcrumb_jsonld, breadcrumbs_html  # noqa: E402
from scripts.site.public_ia import breadcrumb_trail  # noqa: E402
from scripts.site.shell_nav import load_brand, sync_text  # noqa: E402
from scripts.site import valuation_checkout  # noqa: E402
from scripts.site.button_offers import apply_band  # noqa: E402
from scripts.site.credential_registry import claims_for_surface, load_registry  # noqa: E402

# Hero trust line (competitive benchmark of 2026-12-16, extended from the
# project pages to the expert-witness and valuation pages): the coordinator and
# each credential come from the credential registry and appear only on routes
# the registry lists in projection_surfaces.  Each claim uses one explicit
# wording that must stay in its allowed_wording list.  The first entry is the
# appositive title, the second the court registration; the rest follow "com".
TRUST_APPOSITIVES = (
    ("person-titles-civil-sst", "Engenheiro Civil e Engenheiro de Segurança do Trabalho"),
    ("person-cptec-registration", "Perito cadastrado no CPTEC/TJSC nas especialidades Civil e Segurança do Trabalho"),
)
TRUST_ATTRIBUTES = (
    ("person-postgrad-valuations", "pós-graduação em Avaliações de Imóveis Urbanos e Perícias"),
    ("person-crea-active", "Registro profissional ativo no CREA-SC 166954-1"),
    ("person-analyzed-volume", "Mais de R$ 700 milhões em obras e projetos analisados"),
)
# Wordings that keep their capital letters mid-sentence (formal titles).
TRUST_KEEP_CASE = frozenset({"person-titles-civil-sst"})
SPECIALIST_ROUTE = "/especialista/tiago-jun-sasaki/"
_REGISTRY_CACHE: dict | None = None


def credential_registry() -> dict:
    global _REGISTRY_CACHE
    if _REGISTRY_CACHE is None:
        _REGISTRY_CACHE = load_registry()
    return _REGISTRY_CACHE


def section_by_id(document: str, section_id: str) -> str:
    pattern = re.compile(
        rf'<section\b(?=[^>]*\bid="{re.escape(section_id)}")[^>]*>[\s\S]*?</section>',
        re.IGNORECASE,
    )
    match = pattern.search(document)
    if not match:
        raise ValueError(f"section not found: {section_id}")
    return match.group(0)


def main_of(document: str) -> str:
    match = re.search(r'<main id="conteudo">[\s\S]*?</main>', document)
    if not match:
        raise ValueError("main#conteudo not found")
    return match.group(0)


def first_href(document: str, prefix: str) -> str:
    match = re.search(rf'href="({re.escape(prefix)}[^"]*)"', document)
    if not match:
        raise ValueError(f"channel not found: {prefix}")
    return match.group(1)


def channel_block(document: str, contact_id: str) -> str:
    section = section_by_id(document, contact_id)
    match = re.search(r'<div class="contact-primary">[\s\S]*?</div>', section)
    if not match:
        raise ValueError(f"contact-primary not found: {contact_id}")
    return match.group(0)


def channel_meta(document: str, contact_id: str) -> tuple[str, str]:
    section = section_by_id(document, contact_id)
    family = re.search(r'data-route-family="([^"]+)"', section)
    asset = re.search(r'data-asset-id="([^"]+)"', section)
    if not family:
        raise ValueError(f"route family not found: {contact_id}")
    return family.group(1), asset.group(1) if asset else ""


def esc(value: str) -> str:
    return html.escape(str(value), quote=True)


def bind_route_offer(page: dict) -> dict:
    """Use the exact-route commercial decision for all displayed terms."""
    ref = page.get("route_offer")
    if not ref:
        return page
    if not re.fullmatch(r"[a-z0-9-]+\.v\d+\.json", ref):
        raise ValueError(f"invalid route offer reference: {ref!r}")
    offer = json.loads((ROOT / "data/commercial" / ref).read_text(encoding="utf-8"))
    price = offer["published_price"]
    amount = price["amount_cents"]
    days = offer["delivery"]["business_days"]
    if not (
        offer["schema"] == "confenge.route-public-price/1.0"
        and offer["route"] == f'/{page["route"]}/'
        and offer["price_gate_state"] == "PUBLICATION_AUTHORIZED"
        and offer["public_display_authorized"] is True
        # An online purchase needs both flags; one alone is an incoherent record.
        and type(offer["checkout_authorized"]) is bool
        and offer["buyable"] is offer["checkout_authorized"]
        and offer["contact"]["channel"] == "whatsapp"
        and price["currency"] == "BRL"
        and type(amount) is int and amount > 0
        and type(days) is int and days > 0
    ):
        raise ValueError(f"invalid authorization or terms for {ref}")
    express = offer.get("express_delivery")
    if express and not (
        type(express["amount_cents"]) is int and express["amount_cents"] > amount
        and type(express["hours"]) is int and express["hours"] > 0
    ):
        raise ValueError(f"invalid express delivery terms for {ref}")

    def money(cents):
        reais, centavos = divmod(cents, 100)
        return f"R$ {reais:,}".replace(",", ".") + (f",{centavos:02d}" if centavos else "")

    terms = {"{{price}}": money(amount), "{{business_days}}": str(days),
             "{{starts_at}}": offer["delivery"]["starts_at_pt_br"]}
    if express:
        terms |= {"{{express_price}}": money(express["amount_cents"]), "{{express_hours}}": str(express["hours"]),
                  "{{express_starts_at}}": express["starts_at_pt_br"]}

    def bind(value):
        if isinstance(value, dict):
            return {key: bind(item) for key, item in value.items()}
        if isinstance(value, list):
            return [bind(item) for item in value]
        if isinstance(value, str):
            for name, text in terms.items():
                value = value.replace(name, text)
            if "{{" in value:
                raise ValueError(f"unbound offer term in {ref}: {value!r}")
        return value

    return {**bind(page), "public_offer": offer}


OFFER_NEXT_ACTION = "confirmar_agenda_whatsapp"


def offer_contact_attributes(offer: dict) -> str:
    """Name the authorized offer on its WhatsApp action.

    whatsapp_click then carries offer_id and next_action_id with the CFG-WA
    protocol, so a contact click stays distinct from a contact received.
    """
    return f'data-offer-id="{esc(offer["offer_id"])}" data-next-action-id="{OFFER_NEXT_ACTION}"'


def offer_whatsapp(page: dict, existing_href: str) -> str:
    if not (offer := page.get("public_offer")):
        return existing_href
    parsed = urlsplit(existing_href)
    if parsed.scheme != "https" or parsed.netloc != "wa.me" or not re.fullmatch(r"/\d+", parsed.path):
        raise ValueError(f"invalid WhatsApp destination for {page['route']}")
    message = f'{offer["contact"]["message_pt_br"]} https://confenge.com.br{offer["route"]}'
    return f"https://wa.me{parsed.path}?text={quote(message, safe='')}"


def local_bridge_href(value: object) -> str:
    if not isinstance(value, str):
        raise ValueError("market intelligence bridge href must be a string")
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc or not parsed.path.startswith("/") or "\\" in value or any(ord(c) < 32 for c in value):
        raise ValueError(f"market intelligence bridge href must be local: {value}")
    return value


def tracking_attributes(page: dict, family: str | None = None) -> str:
    route = page["route"]
    attributes = {
        "data-route-family": family or route,
        "data-journey": page["journey"],
    }
    if route in {
        "engenharia-condominios",
        "inspecao-diagnostico-edificacoes",
        "assistencia-tecnica-pericial-engenharia",
    }:
        attributes.update(
            {
                "data-origem": f"/{route}/",
                "data-origin-url": f"/{route}/",
                "data-tema": route,
            }
        )
    if page.get("asset_id"):
        attributes["data-asset-id"] = page["asset_id"]
    return " ".join(f'{name}="{esc(value)}"' for name, value in attributes.items())


def contextual_form_attributes(
    page: dict,
    family: str | None = None,
    asset_id: str | None = None,
    topic: str | None = None,
) -> str:
    """Keep request context on a clean internal form link."""
    route = page["route"]
    attributes = {
        "data-route-family": family or route,
        "data-journey": page["journey"],
        "data-origem": f"/{route}/",
        "data-origin-url": f"/{route}/",
        "data-tema": topic or page.get("contact_topic") or page["hero"]["title"],
    }
    if asset_id:
        attributes["data-asset-id"] = asset_id
    return " ".join(f'{name}="{esc(value)}"' for name, value in attributes.items())


def _trust_span(cid: str, wording: str, claim: dict) -> str:
    if wording not in (claim.get("allowed_wording") or []):
        raise ValueError(f"trust_wording_not_allowed:{cid}")
    text = wording.rstrip(".")
    if not text:
        raise ValueError(f"trust_wording_empty:{cid}")
    acronym = len(text) > 1 and text[0].isupper() and text[1].isupper()
    if cid not in TRUST_KEEP_CASE and not acronym:
        text = text[0].lower() + text[1:]
    return f'<span data-credential-id="{esc(cid)}">{esc(text)}</span>'


def render_trust_line(page: dict) -> str:
    """Present the company first, then its technical leadership as an attribute.

    Founder direction (2026-12-17): the page speaks of a company, not of one
    person.  The page's team_note says how CONFENGE staffs the work across the
    country; only then come the leadership credentials, as a property of the
    company.
    """
    route = f'/{page["route"]}/'
    by_id = {str(claim["id"]): claim for claim in claims_for_surface(credential_registry(), route)}
    person = by_id.get("person-legal-name")
    if not person or not person.get("allowed_wording"):
        return ""
    appositives = [_trust_span(cid, wording, by_id[cid]) for cid, wording in TRUST_APPOSITIVES if cid in by_id]
    attributes = [_trust_span(cid, wording, by_id[cid]) for cid, wording in TRUST_ATTRIBUTES if cid in by_id]
    if not appositives and not attributes:
        return ""
    team = esc(page.get("team_note") or "")
    name = esc(person["allowed_wording"][0])
    leadership = (
        f'Liderança técnica: <a href="{SPECIALIST_ROUTE}" '
        f'data-credential-id="person-legal-name">{name}</a>'
    )
    for part in appositives:
        leadership += f", {part}"
    if attributes:
        joined = attributes[0] if len(attributes) == 1 else ", ".join(attributes[:-1]) + " e " + attributes[-1]
        leadership += f", com {joined}"
    team_html = f'<p class="svc-open__team">{team}</p>\n' if team else ""
    return f'{team_html}<p class="svc-open__trust">{leadership}.</p>\n'


def render_response_note(page: dict, *, short: bool = False) -> str:
    note = page.get("response_note_short" if short else "response_note")
    return f'<p class="svc-open__response">{esc(note)}</p>\n' if note else ""


def render_hero(page: dict, document: str) -> str:
    hero = page["hero"]
    contact_id = page["contact_id"]
    whatsapp = offer_whatsapp(page, first_href(document, "https://wa.me/"))
    email = first_href(document, "mailto:")
    phone = first_href(document, "tel:")
    family, asset = channel_meta(document, contact_id)
    page_with_asset = {**page, "asset_id": asset or page.get("asset_id")}
    attr = tracking_attributes(page_with_asset, family)
    calm_attr = contextual_form_attributes(page, family, asset)
    tool = hero.get("tool")
    tool_link = (f'<p><a class="text-link" href="{esc(tool["href"])}">{esc(tool["label"])}</a></p>' if tool else "")
    signals = "\n".join(
        f"<div><dt>{esc(title)}</dt><dd>{esc(text)}</dd></div>"
        for title, text in hero["signals"]
    )
    first_contact = (
        f'<p class="svc-open__note">{esc(hero["first_contact"])}</p>\n'
        if hero.get("first_contact") else ""
    )
    side = f'''<aside class="aside-note" aria-labelledby="service-signal-title">
<h2 id="service-signal-title">{esc(hero['signal_title'])}</h2><dl>{signals}</dl>{tool_link}
</aside>'''
    value = f'<p class="measure">{esc(hero["value"])}</p>\n'
    hero_detail_before = value
    hero_detail_after = ""
    if proof_link := hero.get("proof_link"):
        proof_href = esc(local_bridge_href(proof_link["href"]))
        hero_detail_after = f'<p class="svc-open__note"><a class="text-link" href="{proof_href}">{esc(proof_link["label"])}</a></p>\n'
    if proof := hero.get("proof"):
        proof_href = esc(local_bridge_href(proof["href"]))
        proof_image = esc(local_bridge_href(proof["image"]))
        hero_detail_before = ""
        hero_detail_after = (
            f'<p class="svc-open__note"><a class="text-link" href="{proof_href}">{esc(proof["link_label"])}</a></p>\n'
            + value
        )
        side = f'''<aside class="aside-note" aria-labelledby="service-signal-title" data-service-hero-proof>
<h2 id="service-signal-title">{esc(proof['title'])}</h2>
<figure class="proof-figure"><figcaption><span class="tag">Exemplo demonstrativo</span> {esc(proof['caption'])}</figcaption>
<div aria-label="Recorte técnico com rolagem horizontal" class="proof-figure__sheet plate__sheet plate__sheet--native-pan" role="group" tabindex="0"><picture class="plate__picture plate__picture--narrow"><img src="{proof_image}" alt="{esc(proof['alt'])}" width="{int(proof['width'])}" height="{int(proof['height'])}" decoding="async"/></picture></div></figure>
</aside>'''
    arrow = '<svg class="icon" aria-hidden="true"><use href="#i-arrow"></use></svg>'
    if offer := page.get("public_offer"):
        price = hero["price"]
        # The price and the delivery term sit directly above the WhatsApp
        # action, so the decision and the contact share the first screen on a
        # phone. The longer material condition follows the action.
        hero_detail_after = hero_detail_before + hero_detail_after
        hero_detail_before = f'<p class="svc-open__lead hero-substance"><strong>{esc(price["headline"])}</strong> {esc(price["terms"])}</p>\n'
        lead_class = "svc-open__lead hero-lead"
        if offer["buyable"]:
            actions = f'''<a class="button button-primary button-lg" data-cta-id="{esc(page['route'])}-hero-buy" data-cta-position="hero" {attr} data-offer-id="{esc(offer['offer_id'])}" href="#comprar">{esc(hero['buy_cta'])} {arrow}</a>
<a class="hero-secondary" data-cta-id="{esc(page['route'])}-hero-whatsapp" data-cta-position="hero" {attr} {offer_contact_attributes(offer)} href="{esc(whatsapp)}" rel="noopener" target="_blank">{esc(offer['contact']['label_pt_br'])}</a>'''
        else:
            actions = f'''<a class="button button-primary button-lg" data-cta-id="{esc(page['route'])}-hero-whatsapp" data-cta-position="hero" {attr} {offer_contact_attributes(offer)} href="{esc(whatsapp)}" rel="noopener" target="_blank">{esc(offer['contact']['label_pt_br'])} {arrow}</a>
<a class="hero-secondary" data-cta-id="{esc(page['route'])}-hero-proposal" data-cta-position="hero" {attr} href="#{esc(contact_id)}">{esc(hero['cta'])}</a>'''
        channels_note = f'''<p class="svc-open__note">Se não usa WhatsApp, <a data-cta-id="{esc(page['route'])}-hero-calm" {calm_attr} href="/#contato">preencha o formulário de contato</a>.</p>'''
    else:
        lead_class = "svc-open__lead"
        actions = f'''<a class="button button-primary button-lg" data-cta-id="{esc(page['route'])}-hero-proposal" data-cta-position="hero" {attr} href="#{esc(contact_id)}">{esc(hero['cta'])} <svg class="icon"><use href="#i-arrow"></use></svg></a>
<a class="hero-secondary" data-cta-id="{esc(page['route'])}-hero-whatsapp" data-cta-position="hero" {attr} href="{esc(whatsapp)}" rel="noopener" target="_blank">WhatsApp (48) 98834-4559</a>'''
        channels_note = f'''<p class="svc-open__note">Converse diretamente com a CONFENGE por <a data-cta-id="{esc(page['route'])}-hero-email" {attr} href="{esc(email)}">e-mail</a> ou <a data-cta-id="{esc(page['route'])}-hero-phone" {attr} href="{esc(phone)}">telefone</a>. Referências não sigilosas ajudam a definir a proposta; materiais controlados seguem pelo canal adequado ao projeto. Você também pode <a data-cta-id="{esc(page['route'])}-hero-calm" {calm_attr} href="/#contato">preencher a solicitação com este contexto</a>.</p>'''
    return f'''<section aria-labelledby="service-title" class="svc-open" data-section-archetype="hero_split">
<div class="container"><div class="svc-open__grid">
<div class="svc-open__copy">
<p class="eyebrow t-kicker">{esc(hero['eyebrow'])}</p>
<h1 class="t-service" id="service-title">{esc(hero['title'])}</h1>
<p class="{lead_class}">{esc(hero['lead'])}</p>
{hero_detail_before}<div class="svc-open__actions">
{actions}
</div>
{render_response_note(page)}{hero_detail_after}{render_trust_line(page)}{first_contact}{channels_note}
</div>
{side}
</div></div>
</section>'''


def render_inspection_paths(page: dict, document: str) -> str:
    _, asset = channel_meta(document, "contato-inspecao")
    attr = tracking_attributes({**page, "asset_id": asset}, "inspecao-diagnostico-edificacoes")
    base = "https://wa.me/5548988344559?text="
    def guide_link(item: dict) -> str:
        guide = item.get("guide")
        if not guide:
            return ""
        return f'<p><a href="{esc(guide["href"])}" data-cta-id="inspection-path-{esc(item["id"])}-guide" data-cta-position="inspection_path">{esc(guide["label"])}</a></p>'

    cards = "\n".join(
        f'<li id="{esc(item["id"])}"><span class="list-ruled__index">{index:02d}</span><div><h3>{esc(item["title"])}</h3><p>{esc(item["text"])}</p><p><a class="text-link" data-cta-id="inspection-path-{esc(item["id"])}" {attr} href="{base}{quote(item["message"])}" rel="noopener" target="_blank">{esc(item["cta"])}</a></p>{guide_link(item)}</div></li>'
        for index, item in enumerate(page["situations"], 1)
    )
    return f'''<section aria-labelledby="inspection-paths-title" class="sec sec--soft" id="situacoes-inspecao"><div class="container"><header class="sec-head sec-head--split"><span class="t-kicker">{esc(page['situations_intro']['kicker'])}</span><h2 class="t-editorial" id="inspection-paths-title">{esc(page['situations_intro']['title'])}</h2><p>{esc(page['situations_intro']['intro'])}</p></header><ol class="list-ruled">{cards}</ol></div></section>'''


def render_rich_text(value: object) -> str:
    """Render a plain string or a list of text segments and local links.

    A segment is either a string or ``{"label": ..., "href": ...}``. Links are
    restricted to local paths so a data edit cannot point visitors off-site.
    """
    if isinstance(value, str):
        return esc(value)
    if not isinstance(value, list):
        raise ValueError("rich text must be a string or a list of segments")
    parts = []
    for segment in value:
        if isinstance(segment, str):
            parts.append(esc(segment))
        elif isinstance(segment, dict) and {"label", "href"} <= segment.keys():
            parts.append(
                f'<a class="text-link" href="{esc(local_bridge_href(segment["href"]))}">'
                f'{esc(segment["label"])}</a>'
            )
        else:
            raise ValueError(f"invalid rich text segment: {segment!r}")
    return "".join(parts)


def render_grid(block: dict, section_id: str, soft: bool = False) -> str:
    cards = "\n".join(
        f"<article><h3>{esc(title)}</h3><p>{render_rich_text(text)}</p></article>"
        for title, text in block["items"]
    )
    section_class = "sec sec--soft" if soft else "sec"
    return f'''<section aria-labelledby="{section_id}-title" class="{section_class}" id="{section_id}">
<div class="container">
<header class="sec-head sec-head--split"><span class="t-kicker">{esc(block['kicker'])}</span><h2 class="t-editorial" id="{section_id}-title">{esc(block['title'])}</h2><p>{esc(block['intro'])}</p></header>
<div class="grid-2">{cards}</div>
</div></section>'''


def render_deliverables(block: dict, section_id: str, legacy_anchor_ids: list[str] | None = None) -> str:
    items = "\n".join(
        f'<li><span class="list-ruled__index">{index:02d}</span><div><h3>{esc(title)}</h3><p>{esc(text)}</p></div></li>'
        for index, (title, text) in enumerate(block["items"], 1)
    )
    legacy_anchors = "".join(
        f'<span aria-hidden="true" id="{esc(anchor_id)}"></span>'
        for anchor_id in (legacy_anchor_ids or [])
    )
    return f'''<section aria-labelledby="{section_id}-title" class="sec" id="{section_id}">
<div class="container">
{legacy_anchors}
<header class="sec-head sec-head--split"><span class="t-kicker">{esc(block['kicker'])}</span><h2 class="t-editorial" id="{section_id}-title">{esc(block['title'])}</h2><p>{esc(block['intro'])}</p></header>
<ol class="list-ruled">{items}</ol>
</div></section>'''


def render_engagement(block: dict, section_id: str) -> str:
    items = "\n".join(
        f"<li><b>{esc(title)}.</b> {render_rich_text(text)}</li>" for title, text in block["items"]
    )
    bridge = block.get("bridge") or block.get("market_intelligence_bridge")
    bridge_html = ""
    if bridge:
        href = local_bridge_href(bridge.get("href"))
        cta_attr = (
            f' data-cta-id="{esc(bridge["cta_id"])}" data-cta-position="engagement"'
            if bridge.get("cta_id") else ""
        )
        bridge_html = (
            f'<p>{esc(bridge["before_link"])}<a{cta_attr} href="{esc(href)}">'
            f'{esc(bridge["link_label"])}</a>{esc(bridge["after_link"])}</p>'
        )
    return f'''<section aria-labelledby="{section_id}-title" class="sec sec--soft" id="{section_id}">
<div class="container">
<header class="sec-head sec-head--split"><span class="t-kicker">{esc(block['kicker'])}</span><h2 class="t-editorial" id="{section_id}-title">{esc(block['title'])}</h2><p>{esc(block['intro'])}</p></header>
<div class="conditions"><ul>{items}</ul>{bridge_html}</div>
</div></section>'''


def render_faq(block: dict, section_id: str = "duvidas-contratacao") -> str:
    if not block:
        return ""
    items = "\n".join(
        f"<details><summary>{esc(question)}</summary><p>{esc(answer)}</p></details>"
        for question, answer in block["items"]
    )
    return f'''<section aria-labelledby="{esc(section_id)}-title" class="sec faq-section" id="{esc(section_id)}">
<div class="container faq-layout"><div class="faq-copy"><span class="t-kicker">{esc(block['kicker'])}</span><h2 class="t-editorial" id="{esc(section_id)}-title">{esc(block['title'])}</h2><p>{esc(block['intro'])}</p></div><div class="faq-list">{items}</div></div>
</section>'''


def strip_empty_client_frame(section: str) -> str:
    """Remove the legacy pseudo-client row while preserving demonstrative labels."""
    return re.sub(
        r'<div><dt>Cliente</dt><dd>Nenhum<small>[\s\S]*?</small></dd></div>',
        "",
        section,
        flags=re.IGNORECASE,
    )


def render_related_guides(block: dict) -> str:
    if not block:
        return ""
    def guide_item(index: int, item: list) -> str:
        title, text, href, *rest = item
        label = rest[0] if rest else "Ler orientação"
        return (
            f'<li><span class="list-ruled__index">{index:02d}</span><div><h3>{esc(title)}</h3>'
            f'<p>{esc(text)}</p><p><a class="text-link" href="{esc(local_bridge_href(href))}">'
            f'{esc(label)}</a></p></div></li>'
        )

    items = "\n".join(
        guide_item(index, item) for index, item in enumerate(block["items"], 1)
    )
    tools = block.get("tools") or ([block["tool"]] if block.get("tool") else [])
    tool_link = "".join(
        f'\n<p>{esc(tool["intro"])} <a class="text-link" data-event-name="cta_click" '
        f'data-cta-id="{esc(tool["cta_id"])}" data-cta-position="related_resources" '
        f'href="{esc(local_bridge_href(tool["href"]))}">{esc(tool["label"])}</a>{esc(tool.get("outro", ""))}.</p>'
        for tool in tools
    )
    return f'''<section aria-labelledby="guias-relacionados-title" class="sec sec--soft" id="guias-relacionados">
<div class="container">
<header class="sec-head sec-head--split"><span class="t-kicker">{esc(block.get('kicker', 'Orientação para contratar'))}</span><h2 class="t-editorial" id="guias-relacionados-title">{esc(block['title'])}</h2><p>{esc(block['intro'])}</p></header>
<ol class="list-ruled">{items}</ol>{tool_link}
</div></section>'''


def render_technical_figures(block: dict) -> str:
    if not block:
        return ""
    figures = []
    for item in block["items"]:
        figure_id = esc(item["id"])
        figures.append(
            f'''<figure class="plate plate--dominant proof-figure" aria-labelledby="{figure_id}-caption">
<div aria-label="Prancha técnica com rolagem horizontal" class="plate__sheet plate__sheet--native-pan" role="group" tabindex="0"><picture class="plate__picture"><source media="(max-width:699px)" srcset="{esc(item['mobile_src'])}" width="{int(item['mobile_width'])}" height="{int(item['mobile_height'])}"/><img alt="{esc(item['alt'])}" decoding="async" loading="lazy" src="{esc(item['desktop_src'])}" width="{int(item['desktop_width'])}" height="{int(item['desktop_height'])}"/></picture></div>
<figcaption class="plate__caption" id="{figure_id}-caption"><span class="tag">Exemplo demonstrativo</span> {esc(item['caption'])}</figcaption>
</figure>'''
        )
    section_id = esc(block.get("id", "provas-pacote"))
    # Fragments kept from earlier layouts land on the example they promised.
    aliases = "".join(
        f'<span id="{esc(alias)}"></span>' for alias in block.get("aliases", [])
    )
    more = ""
    if block.get("more_link"):
        link = block["more_link"]
        more = (
            f'<p><a class="text-link" data-demonstrative-resource="{esc(link["id"])}" '
            f'href="{esc(local_bridge_href(link["href"]))}">{esc(link["label"])}</a></p>'
        )
    return f'''<section aria-labelledby="{section_id}-title" class="sec sec--soft" id="{section_id}">
<div class="container">{aliases}
<header class="sec-head sec-head--split"><span class="t-kicker">{esc(block['kicker'])}</span><h2 class="t-editorial" id="{section_id}-title">{esc(block['title'])}</h2><p>{esc(block['intro'])}</p></header>
{''.join(figures)}{more}
</div></section>'''


CONTACT_FORM_LABEL = "Preencher a solicitação"
WHATSAPP_LABEL = "Conversar pelo WhatsApp"


def render_contact_channels(page: dict, channels: str, calm_attr: str) -> str:
    """Lead with the contextual form unless the offer calls for an agenda check.

    The previous block carried WhatsApp as the green primary button, so the
    proposal CTA landed on a control that silently opened wa.me. The form keeps
    the ``<route>-contact-calm`` id used by attribution. Any WhatsApp link is
    explicitly named, including when it is the offer's primary action.
    The rebuild is deterministic so re-rendering an already converted page is
    byte-stable.
    """
    anchors = re.findall(r"<a\b[^>]*>[\s\S]*?</a>", channels)
    by_kind: dict[str, str] = {}
    for anchor in anchors:
        href = re.search(r'\bhref="([^"]*)"', anchor)
        target = href.group(1) if href else ""
        if target.startswith("https://wa.me/"):
            opening = re.match(r"<a\b[^>]*>", anchor).group(0)
            opening = re.sub(r'\s+class="[^"]*"', "", opening)
            by_kind.setdefault("whatsapp", f"{opening}{WHATSAPP_LABEL}</a>")
        elif target.startswith("mailto:"):
            by_kind.setdefault("email", anchor)
        elif target.startswith("tel:"):
            by_kind.setdefault("phone", anchor)
    missing = {"whatsapp", "email", "phone"} - by_kind.keys()
    if missing:
        raise ValueError(f"{page['route']}: contact channels missing {sorted(missing)}")
    form = (
        f'<a class="button button-primary" data-cta-id="{esc(page["route"])}-contact-calm" '
        f'{calm_attr} href="/#contato">{CONTACT_FORM_LABEL}</a>'
    )
    primary = form
    options = [by_kind[kind] for kind in ("whatsapp", "email", "phone")]
    if offer := page.get("public_offer"):
        whatsapp = by_kind["whatsapp"]
        opening = whatsapp.split(">", 1)[0]
        current = re.search(r'\bhref="([^"]*)"', opening).group(1)
        href = esc(offer_whatsapp(page, current))
        opening = opening.replace(f'href="{current}"', f'href="{href}"', 1)
        opening = opening.replace("<a ", '<a class="button button-primary" ', 1)
        opening = re.sub(r'\s+data-(?:offer-id|next-action-id)="[^"]*"', "", opening)
        opening = opening.replace(" href=", f" {offer_contact_attributes(offer)} href=", 1)
        price = page["hero"]["price"]
        # The closing line restates price and term in its own words: the hero
        # sentence repeated verbatim fails the integral-solution redundancy rule.
        headline = price.get("contact_headline", price["headline"])
        terms_text = price.get("contact_terms", price["terms"])
        terms = f'<p class="contact-offer-terms"><strong>{esc(headline)}</strong>. {esc(terms_text)}</p>\n'
        buy = ""
        if offer.get("buyable") and page["hero"].get("buy_cta"):
            buy = (
                f'<a class="button button-primary" data-cta-id="{esc(page["route"])}-contact-buy" '
                f'data-cta-position="contact" data-journey="{esc(page["journey"])}" data-offer-id="{esc(offer["offer_id"])}" '
                f'href="#comprar">{esc(page["hero"]["buy_cta"])}</a>\n'
            )
            opening = opening.replace("button button-primary", "button button-secondary", 1)
        primary = f'{terms}{buy}{opening}>{esc(offer["contact"]["label_pt_br"])}</a>'
        options = [form.replace(' class="button button-primary"', '', 1), *options[1:]]
    alternatives = "\n".join(f"<li>{anchor}</li>" for anchor in options)
    return (
        f'<div class="contact-primary">\n{primary}\n'
        f'<ul class="contact-alt">\n{alternatives}\n</ul>\n</div>'
    )


def render_contact(page: dict, document: str) -> str:
    contact = page["contact"]
    contact_id = page["contact_id"]
    channels = channel_block(document, contact_id)
    # The channel block is carried forward from the previous rendered page so
    # its telephone/e-mail/WhatsApp destinations stay byte-stable.  Tracking
    # metadata, however, belongs to the current canonical source.  Normalize
    # every channel anchor instead of only filling a missing attribute; this
    # prevents an old page journey from surviving when a route changes owner.
    canonical_journey = esc(page["journey"])

    def normalize_channel_journey(match: re.Match[str]) -> str:
        anchor = match.group(0)
        if re.search(r'\bdata-journey="[^"]*"', anchor):
            return re.sub(
                r'\bdata-journey="[^"]*"',
                f'data-journey="{canonical_journey}"',
                anchor,
                count=1,
            )
        return anchor.replace("<a", f'<a data-journey="{canonical_journey}"', 1)

    channels = re.sub(r'<a\b[^>]*>', normalize_channel_journey, channels)
    contextual_routes = {
        "inspecao-diagnostico-edificacoes",
        "assistencia-tecnica-pericial-engenharia",
    }
    if page["route"] in contextual_routes:
        origin_attrs = (
            f' data-origem="/{esc(page["route"])}/"'
            f' data-origin-url="/{esc(page["route"])}/"'
            f' data-tema="{esc(page["route"])}"'
        )
        channels = re.sub(r'<a\b(?![^>]*\bdata-origem=)', f'<a{origin_attrs}', channels)
    else:
        channels = re.sub(
            r' data-(?:origem|origin-url|tema)="[^"]*"',
            "",
            channels,
        )
    prep = "\n".join(
        f"<li><strong>{esc(title)}:</strong> {esc(text)}</li>"
        for title, text in page.get("contact", {}).get("prep", page["hero"]["signals"][:3])
    )
    family, asset = channel_meta(document, contact_id)
    calm_attr = contextual_form_attributes(page, family, asset)
    channels = render_contact_channels(page, channels, calm_attr)
    calm = ""
    revision = ""
    if page.get("last_material_change"):
        revision = (
            '<p class="contact-note">Escopo desta apresentação revisto em '
            f'<time datetime="{esc(page["last_material_change"])}">'
            f'{esc(page["last_material_change_label"])}</time>.</p>'
        )
    prep_for, prep_help = (("o atendimento", "no atendimento") if (page.get("public_offer") or {}).get("buyable")
                           else ("a proposta", "a preparar a proposta"))
    boundary = esc(contact["boundary"])
    privacy_label = "Política de Privacidade"
    if privacy_label in contact["boundary"]:
        boundary = boundary.replace(
            privacy_label,
            f'<a href="/privacidade/">{privacy_label}</a>',
        )
    else:
        boundary += f' <a href="/privacidade/">{privacy_label}</a>.'
    return f'''<section aria-labelledby="contact-title" class="sec sec--dark" data-journey="{esc(page['journey'])}" data-section-archetype="cta_formal" id="{esc(contact_id)}">
<div class="container"><div class="capture-grid">
<div><span class="t-kicker">Próximo passo</span><h2 class="t-editorial" id="contact-title">{esc(contact['title'])}</h2><p data-form-value>{esc(contact['intro'])}</p>{render_response_note(page, short=True)}<h3>Fale com a CONFENGE</h3>{channels}{calm}{revision}</div>
<aside aria-label="Informações para {prep_for}"><h3>Informações que ajudam {prep_help}</h3><ul>{prep}</ul><p class="contact-note" data-form-boundary>{boundary}</p></aside>
</div></div>
</section>'''


def update_social_meta(document: str, page: dict) -> str:
    sharing = page.get("sharing")
    if not sharing:
        return document
    fields = {
        "og:title": sharing["title"],
        "og:description": sharing["description"],
        "og:url": f'https://confenge.com.br/{page["route"]}/',
        "og:image": sharing.get("image", "https://confenge.com.br/assets/og-confenge.jpg"),
        "twitter:card": "summary_large_image",
        "twitter:title": sharing["title"],
        "twitter:description": sharing["description"],
        "twitter:image": sharing.get("image", "https://confenge.com.br/assets/og-confenge.jpg"),
    }
    for key, value in fields.items():
        attribute = "property" if key.startswith("og:") else "name"
        pattern = re.compile(rf'<meta\b(?=[^>]*\b{attribute}="{re.escape(key)}")[^>]*>', re.I)
        tag = f'<meta {attribute}="{esc(key)}" content="{esc(value)}"/>'
        if pattern.search(document):
            document = pattern.sub(tag, document, count=1)
        else:
            document = document.replace("</head>", f"{tag}\n</head>")
    return document


def update_structured_faq(document: str, page: dict) -> str:
    faq = page.get("faq")
    if not faq:
        return document
    pattern = re.compile(r'<script type="application/ld\+json">([\s\S]*?)</script>')
    match = pattern.search(document)
    if not match:
        raise ValueError(f"structured data not found: {page['route']}")
    data = json.loads(html.unescape(match.group(1)))
    graph = data.setdefault("@graph", [])
    if page.get("description"):
        for item in graph:
            if item.get("@type") == "WebPage":
                item["description"] = page["description"]
                if page.get("search_title"):
                    item["name"] = page["search_title"]
                if page.get("last_material_change"):
                    item["dateModified"] = page["last_material_change"]
            if item.get("@type") == "Service" and page.get("public_offer"):
                item["areaServed"] = {"@type": "Country", "name": "Brasil"}
                item["serviceType"] = page["hero"]["title"]
                if page["public_offer"]["buyable"]:
                    item["offers"] = [
                        {"@type": "Offer", "name": o["title"], "price": f'{o["amountCents"] / 100:.2f}',
                         "priceCurrency": "BRL", "availability": "https://schema.org/InStock",
                         "url": f'https://confenge.com.br/{page["route"]}/#comprar'}
                        for o in valuation_checkout.load_offer(page["public_offer"])["options"]
                    ]
    graph = [item for item in graph if item.get("@type") != "FAQPage"]
    graph.append(
        {
            "@type": "FAQPage",
            "@id": f'https://confenge.com.br/{page["route"]}/#faq',
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": question,
                    "acceptedAnswer": {"@type": "Answer", "text": answer},
                }
                for question, answer in faq["items"]
            ],
        }
    )
    data["@graph"] = graph
    serialized = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return document[: match.start(1)] + serialized + document[match.end(1) :]


def render_hub_links(items: list[dict]) -> str:
    return "\n".join(
        f'''<article><h3>{esc(item['title'])}</h3><p>{esc(item['text'])}</p><p><a class="text-link" href="{esc(item['href'])}">{esc(item['cta'])} <svg class="icon"><use href="#i-arrow"></use></svg></a></p></article>'''
        for item in items
    )


def render_condominium_contact(hub: dict) -> str:
    attr = tracking_attributes(hub)
    message = quote(hub["contact"]["whatsapp_message"])
    subject = quote(hub["contact"]["email_subject"])
    calm_attr = contextual_form_attributes(
        hub,
        asset_id=hub.get("asset_id"),
        topic="Engenharia para condomínio",
    )
    prep = "\n".join(
        f"<li><strong>{esc(title)}:</strong> {esc(text)}</li>"
        for title, text in hub["contact"]["prep"]
    )
    return f'''<section aria-labelledby="contact-title" class="sec sec--dark" data-journey="{esc(hub['journey'])}" data-section-archetype="cta_formal" id="contato-condominios">
<div class="container"><div class="capture-grid"><div><span class="t-kicker">Próximo passo</span><h2 class="t-editorial" id="contact-title">{esc(hub['contact']['title'])}</h2><p data-form-value>{esc(hub['contact']['intro'])}</p><h3>Fale com a CONFENGE</h3><div class="contact-primary">
<a class="button button-primary" data-cta-id="condominios-contact-calm" {calm_attr} href="/#contato">{CONTACT_FORM_LABEL}</a>
<ul class="contact-alt"><li><a data-cta-id="condominios-whatsapp" data-fallback-channel="whatsapp" {attr} href="https://wa.me/5548988344559?text={message}" rel="noopener" target="_blank">{WHATSAPP_LABEL}</a></li><li><a data-cta-id="condominios-email" data-fallback-channel="email" {attr} href="mailto:tiago.sasaki@confenge.com.br?subject={subject}">Enviar o contexto por e-mail</a></li><li><a data-cta-id="condominios-phone" data-fallback-channel="phone" {attr} href="tel:+5548988344559">Ligar: <span class="nowrap">(48) 98834-4559</span></a></li></ul></div></div>
<aside aria-label="Informações para a proposta"><h3>Informações que ajudam a preparar a proposta</h3><ul>{prep}</ul><p class="contact-note" data-form-boundary>{esc(hub['contact']['boundary'])} <a href="/privacidade/">Política de Privacidade</a>.</p></aside></div></div>
</section>'''


def render_condominium_hub(hub: dict, template: str) -> str:
    crumbs = breadcrumb_trail(
        f'/{hub["route"]}/', current_label="Engenharia para condomínios"
    )
    situations = "\n".join(
        f'''<li id="{esc(item['id'])}"><span class="list-ruled__index">{index:02d}</span><div><h3>{esc(item['title'])}</h3><p>{esc(item['text'])}</p><p><strong>Decisão apoiada:</strong> {esc(item['decision'])}</p><p><a class="text-link" href="{esc(item['href'])}">{esc(item['cta'])} <svg class="icon"><use href="#i-arrow"></use></svg></a></p></div></li>'''
        for index, item in enumerate(hub["situations"], 1)
    )
    process = render_deliverables(hub["process"], "como-contratar")
    if label := hub["process"].get("cta"):
        process = process.removesuffix("</div></section>") + (
            f'<p class="deliverables-cta"><a class="button button-secondary" '
            f'href="#contato-condominios">{esc(label)}</a></p>\n</div></section>'
        )
    continuity = render_grid(hub["continuity"], "continuidade-tecnica", soft=True)
    samples = render_hub_links(hub["samples"])
    sample_section = f'''<section aria-labelledby="amostras-title" class="sec" id="amostras-demonstrativas"><div class="container"><header class="sec-head sec-head--split"><span class="t-kicker">Conteúdo técnico</span><h2 class="t-editorial" id="amostras-title">Critérios e entregas para as decisões do condomínio.</h2><p>Conheça o trabalho desenvolvido em cada frente, os documentos entregues e como eles apoiam a intervenção ou a análise técnica de uma disputa.</p></header><div class="grid-2">{samples}</div></div></section>'''
    hero = hub["hero"]
    attr = tracking_attributes(hub)
    hero_message = quote(hub["contact"]["whatsapp_message"])
    main = f'''<main id="conteudo">
{breadcrumbs_html(crumbs)}
<section aria-labelledby="service-title" class="svc-open" data-section-archetype="hero_split"><div class="container"><div class="svc-open__grid"><div class="svc-open__copy"><p class="eyebrow t-kicker">{esc(hero['eyebrow'])}</p><h1 class="t-service" id="service-title">{esc(hero['title'])}</h1><p class="svc-open__lead">{esc(hero['lead'])}</p><p class="measure">{esc(hero['value'])}</p><div class="svc-open__actions"><a class="button button-primary button-lg" data-cta-id="condominios-hero-proposal" data-cta-position="hero" {attr} href="#contato-condominios">{esc(hero['cta'])} <svg class="icon"><use href="#i-arrow"></use></svg></a><a class="button button-secondary" data-cta-id="condominios-hero-whatsapp" data-cta-position="hero" {attr} href="https://wa.me/5548988344559?text={hero_message}" rel="noopener" target="_blank">{WHATSAPP_LABEL}</a><a class="hero-secondary" href="#situacoes-condominio">Escolher pela situação</a></div></div><aside class="aside-note" aria-labelledby="service-signal-title"><h2 id="service-signal-title">{esc(hero['signal_title'])}</h2><dl>{''.join(f'<div><dt>{esc(title)}</dt><dd>{esc(text)}</dd></div>' for title, text in hero['signals'])}</dl></aside></div></div></section>
<section aria-labelledby="situacoes-title" class="sec sec--soft" id="situacoes-condominio"><div class="container"><header class="sec-head sec-head--split"><span class="t-kicker">Três situações de entrada</span><h2 class="t-editorial" id="situacoes-title">Comece pelo que precisa ser decidido no condomínio.</h2><p>O tipo de documento e a participação de síndico, conselho, administradora, advogado ou outros responsáveis dependem da situação. A proposta reúne as atividades necessárias sem obrigar uma sequência artificial de compras.</p></header><ol class="list-ruled">{situations}</ol></div></section>
{process}
{continuity}
<section aria-labelledby="cobertura-title" class="sec" id="atendimento"><div class="container"><header class="sec-head sec-head--split"><span class="t-kicker">Base e atendimento</span><h2 class="t-editorial" id="cobertura-title">Atendimento em todo o Brasil, com escopo confirmado antes da visita.</h2><p>{esc(hub['coverage'])}</p></header></div></section>
{sample_section}
{render_faq(hub['faq'])}
{render_condominium_contact(hub)}
</main>'''
    rendered = template.replace(main_of(template), main)
    rendered = re.sub(r'<body\b[^>]*>', '<body data-content-cluster="engenharia-condominios" data-analytics-surface="engenharia-condominios">', rendered, count=1)
    rendered = rendered.replace('href="#contato-inspecao">Conversar sobre a edificação', 'href="#contato-condominios">Solicitar proposta para o condomínio')
    from scripts.site.search_metadata import normalize_metadata_html

    route = f'/{hub["route"]}/'
    return apply_band(normalize_metadata_html(sync_text(replace_hub_head(rendered, hub), load_brand(), route), route), route)


def replace_hub_head(document: str, hub: dict) -> str:
    canonical = f'https://confenge.com.br/{hub["route"]}/'
    title = esc(hub["title"])
    description = esc(hub["description"])
    sharing = hub["sharing"]
    questions = [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
        for q, a in hub["faq"]["items"]
    ]
    item_list = [
        {"@type": "ListItem", "position": index, "name": item["title"], "url": f'https://confenge.com.br{item["href"]}'}
        for index, item in enumerate(hub["situations"], 1)
    ]
    crumbs = breadcrumb_trail(
        f'/{hub["route"]}/', current_label="Engenharia para condomínios"
    )
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "CollectionPage", "@id": canonical + "#webpage", "url": canonical, "name": hub["title"], "description": hub["description"], "inLanguage": "pt-BR", "isPartOf": {"@id": "https://confenge.com.br/#website"}, "publisher": {"@id": "https://confenge.com.br/#organization"}, "mainEntity": {"@id": canonical + "#situacoes"}},
            {"@type": "ItemList", "@id": canonical + "#situacoes", "name": "Situações de engenharia para condomínios", "numberOfItems": len(item_list), "itemListElement": item_list},
            {"@type": "FAQPage", "@id": canonical + "#faq", "mainEntity": questions},
            {**breadcrumb_jsonld(crumbs), "@id": canonical + "#breadcrumb"},
        ],
    }
    head = f'''<head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1" name="viewport"/>
<title>{title}</title>
<meta content="{description}" name="description"/>
<meta content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1" name="robots"/>
<meta content="#061a33" name="theme-color"/>
<link href="{canonical}" rel="canonical"/>
<link href="/assets/favicon-32.png" rel="icon" sizes="32x32" type="image/png"/>
<link href="/assets/apple-touch-icon.png" rel="apple-touch-icon" sizes="180x180"/>
<link href="/manifest.webmanifest" rel="manifest"/>
<script>document.documentElement.classList.replace('no-js','js');</script>
<link rel="preload" as="font" type="font/woff2" href="/assets/archivo-var-latin-b19be0f7.woff2" crossorigin="anonymous"/>
<link href="/styles.css" rel="stylesheet"/>
<link href="/assets/editorial.css" rel="stylesheet"/>
<script defer="" src="/script.js?v=mv09"></script>
<meta content="website" property="og:type"/>
<meta content="pt_BR" property="og:locale"/>
<meta content="CONFENGE" property="og:site_name"/>
<meta content="{esc(sharing['title'])}" property="og:title"/>
<meta content="{esc(sharing['description'])}" property="og:description"/>
<meta content="{canonical}" property="og:url"/>
<meta content="https://confenge.com.br/assets/og-confenge.jpg" property="og:image"/>
<meta content="summary_large_image" name="twitter:card"/>
<meta content="{esc(sharing['title'])}" name="twitter:title"/>
<meta content="{esc(sharing['description'])}" name="twitter:description"/>
<meta content="https://confenge.com.br/assets/og-confenge.jpg" name="twitter:image"/>
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False, separators=(',', ':'))}</script>
</head>'''
    return re.sub(r'<head>[\s\S]*?</head>', head, document, count=1)



def render_technical_scope(page: dict) -> str:
    """Describe contracted analysis, not an invented completed assignment.

    Legacy fragments remain usable. The explicit presentation marker tells
    historical demonstrative composers to keep samples in /casos/ instead of
    reinserting classroom calculations into commercial service pages.
    """
    block = page["technical_scope"]
    aliases = "".join(
        f'<span id="{esc(alias)}"></span>' for alias in block.get("aliases", [])
    )
    items = "\n".join(
        f'<article><h3>{esc(item["title"])}</h3><p>{esc(item["analysis"])}</p>'
        f'<p><strong>Entrega:</strong> {esc(item["delivery"])}</p></article>'
        for item in block["items"]
    )
    resources = ""
    if block.get("resources"):
        links = "\n".join(
            f'<li><a class="text-link" data-demonstrative-resource="{esc(item["id"])}" href="{esc(local_bridge_href(item["href"]))}">{esc(item["label"])}</a></li>'
            for item in block["resources"]
        )
        resources = f'<div class="measure"><p>Material de apoio:</p><ul>{links}</ul></div>'
    return f'''<section class="sec sec--soft" id="{esc(block['id'])}" aria-labelledby="technical-scope-title" data-commercial-presentation="technical-scope">
<div class="container">{aliases}
<header class="sec-head sec-head--split"><span class="t-kicker">{esc(block['kicker'])}</span><h2 class="t-editorial" id="technical-scope-title">{esc(block['title'])}</h2><p>{esc(block['intro'])}</p></header>
<div class="grid-3">{items}</div>{resources}
</div></section>'''


def append_deliverables_cta(page: dict, document: str, section: str) -> str:
    """Offer the proposal path right after the visitor reads the deliverables.

    Same destination and label as the hero proposal CTA, inline (no sticky
    bar), so the click does exactly what the hero promises.
    """
    contact_id = page["contact_id"]
    family, asset = channel_meta(document, contact_id)
    attr = tracking_attributes({**page, "asset_id": asset or page.get("asset_id")}, family)
    buy = page["hero"].get("buy_cta") if (page.get("public_offer") or {}).get("buyable") else None
    cta = (
        f'<p class="deliverables-cta"><a class="button {"button-primary" if buy else "button-secondary"}" '
        f'data-cta-id="{esc(page["route"])}-deliverables-{"buy" if buy else "proposal"}" data-cta-position="deliverables" '
        f'{attr} href="#{"comprar" if buy else esc(contact_id)}">{esc(buy or page["hero"]["cta"])}</a></p>\n'
    )
    closing = "</div></section>"
    if not section.endswith(closing):
        raise ValueError(f"{page['route']}: unexpected deliverables markup")
    return section[: -len(closing)] + cta + closing


def render_page(page: dict, document: str) -> str:
    page = bind_route_offer(page)
    old_main = main_of(document)
    breadcrumb = re.search(r'<nav aria-label="Navegação estrutural"[\s\S]*?</nav>', old_main)
    if not breadcrumb:
        raise ValueError(f"breadcrumb not found: {page['route']}")
    breadcrumb_html = breadcrumb.group(0)
    if not re.match(r'<nav\b[^>]*\bclass="[^"]*\bbreadcrumbs\b', breadcrumb_html):
        breadcrumb_html = breadcrumb_html.replace(
            '<nav aria-label="Navegação estrutural"',
            '<nav aria-label="Navegação estrutural" class="breadcrumbs container"',
            1,
        )
    technical_sections = [section_by_id(document, item) for item in page["preserve_sections"]]
    if page["route"] in {
        "inspecao-diagnostico-edificacoes",
        "assistencia-tecnica-pericial-engenharia",
    }:
        technical_sections = [strip_empty_client_frame(item) for item in technical_sections]
    technical = render_technical_scope(page) if page.get("technical_scope") else "\n".join(technical_sections)
    blocks = {
        "competencies": render_grid(page["competencies"], "competencias", soft=False),
        "deliverables": render_deliverables(
            page["deliverables"],
            page.get("deliverables_id", "entregas-servico"),
            page.get("deliverables_legacy_anchor_ids"),
        ),
        "engagement": render_engagement(page["engagement"], "proposta-tecnica"),
        "technical": technical,
    }
    blocks["deliverables"] = append_deliverables_cta(page, document, blocks["deliverables"])
    if page.get("distinctions"):
        blocks["distinctions"] = render_grid(
            page["distinctions"], "etapas-encadeadas", soft=True
        )
    if page.get("technical_figures"):
        blocks["technical_figures"] = render_technical_figures(
            page["technical_figures"]
        )
    if page.get("stages"):
        blocks["stages"] = render_grid(page["stages"], "etapas-da-assistencia", soft=True)
    ordered = "\n".join(blocks[name] for name in page["section_order"])
    related_guides = render_related_guides(page.get("related_guides"))
    route_specific = (
        render_inspection_paths(page, document)
        if page["route"] == "inspecao-diagnostico-edificacoes"
        else ""
    )
    offer = page.get("public_offer")
    buyable = bool(offer and offer["buyable"])
    main_parts = [
            '<main id="conteudo">',
            breadcrumb_html,
            render_hero(page, document),
            route_specific,
            *([valuation_checkout.render(offer, offer_whatsapp(page, "https://wa.me/5548988344559"))] if buyable else []),
            ordered,
            related_guides,
    ]
    if page.get("faq"):
        main_parts.append(render_faq(page["faq"]))
    main_parts.extend([render_contact(page, document), "</main>"])
    new_main = "\n".join(main_parts)
    if page["route"] == "compatibilizacao-projetos-engenharia":
        new_main = new_main.replace('href="#condicoes-e-limites"', 'href="#proposta-tecnica"')
    rendered = document.replace(old_main, new_main)
    if buyable:
        rendered = valuation_checkout.link_assets(rendered)
    if title := page.get("search_title"):
        rendered = re.sub(r"<title>[^<]*</title>", lambda _: f"<title>{esc(title)}</title>", rendered, count=1)
    if page.get("description"):
        description = esc(page["description"])
        def update_meta(match):
            tag = match.group(0)
            if not re.search(r'(?:name|property)="(?:description|og:description|twitter:description)"', tag):
                return tag
            return re.sub(r'content="[^"]*"', lambda _: f'content="{description}"', tag)
        rendered = re.sub(r'<meta\b[^>]*>', update_meta, rendered)
    rendered = update_social_meta(rendered, page)
    rendered = update_structured_faq(rendered, page)
    # This renderer owns complete public pages, so its output must include the
    # same canonical header, footer and breadcrumbs enforced by shell_nav.
    # Applying the shared producer here keeps a fresh route correct on its
    # first render and makes the two producers commute idempotently.
    from scripts.site.search_metadata import normalize_metadata_html

    route = f'/{page["route"]}/'
    return apply_band(normalize_metadata_html(sync_text(rendered, load_brand(), route), route), route)


def run(write: bool) -> int:
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    changed = []
    for page in data["pages"]:
        path = ROOT / page["route"] / "index.html"
        current = path.read_text(encoding="utf-8")
        rendered = render_page(page, current)
        if rendered != current:
            changed.append(str(path.relative_to(ROOT)))
            if write:
                path.write_text(rendered, encoding="utf-8", newline="\n")
    for hub in data.get("hubs", []):
        path = ROOT / hub["route"] / "index.html"
        template_path = ROOT / hub["template_route"] / "index.html"
        current = path.read_text(encoding="utf-8") if path.exists() else ""
        rendered = render_condominium_hub(
            hub,
            template_path.read_text(encoding="utf-8"),
        )
        if rendered != current:
            changed.append(str(path.relative_to(ROOT)))
            if write:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(rendered, encoding="utf-8", newline="\n")
    if changed and not write:
        print("OUT_OF_DATE " + " ".join(changed))
        return 1
    generated_count = len(data["pages"]) + len(data.get("hubs", []))
    print(("WROTE " if write else "OK ") + str(len(changed) if write else generated_count))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    return run(args.write)


if __name__ == "__main__":
    raise SystemExit(main())
