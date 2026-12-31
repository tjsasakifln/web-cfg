#!/usr/bin/env python3
"""Render the CONFENGE engineering-project page family from one data contract.

The pages are source artifacts and are intentionally dependency-free.  This
renderer escapes all editorial data, emits stable JSON-LD and supports the same
write/check workflow used by the rest of the repository.

Usage:
    python scripts/site/render_project_pages.py --write
    python scripts/site/render_project_pages.py --check
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.site.public_footer import render_public_footer  # noqa: E402
from scripts.site.navigation_discovery import render_navigation, render_discovery_bar
from scripts.site.shell_nav import load_brand  # noqa: E402
from scripts.site.credential_registry import claims_for_surface, load_registry  # noqa: E402

DATA = ROOT / "data/projects/project-pages.v1.json"
# Hero authority line (competitive benchmark of 2026-12-16): the technical leadership,
# titles, registry and analysed volume come from the credential registry and
# appear only on routes the registry lists in projection_surfaces.  Each claim
# uses one explicit wording that must stay in its allowed_wording list.
TRUST_WORDING = (
    ("person-titles-civil-sst", "Engenheiro Civil e Engenheiro de Segurança do Trabalho"),
    ("person-crea-active", "Registro profissional ativo no CREA-SC 166954-1"),
    ("person-analyzed-volume", "Mais de R$ 700 milhões em obras e projetos analisados"),
)
SPECIALIST_ROUTE = "/especialista/tiago-jun-sasaki/"


@lru_cache(maxsize=1)
def _credential_registry() -> dict[str, Any]:
    return load_registry()
SITE = "https://confenge.com.br"


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def local_bridge_href(value: Any) -> str:
    if not isinstance(value, str):
        raise ValueError("market intelligence bridge href must be a string")
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc or not parsed.path.startswith("/") or "\\" in value or any(ord(c) < 32 for c in value):
        raise ValueError(f"market intelligence bridge href must be local: {value}")
    return value


def _icon(name: str) -> str:
    return f'<svg class="pp-icon" aria-hidden="true"><use href="#pp-{esc(name)}"></use></svg>'


SPRITE = """<svg class="pp-sprite" aria-hidden="true" width="0" height="0">
<symbol id="pp-arrow" viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></symbol>
<symbol id="pp-menu" viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16"/></symbol>
</svg>"""


def _crumbs(page: dict[str, Any], by_route: dict[str, dict[str, Any]]) -> list[dict[str, str]]:
    # Offer pages sit under their practice hub, which sits under /projetos/.
    chain: list[dict[str, str]] = []
    parent_route = page.get("parent")
    while parent_route:
        parent = by_route[parent_route]
        chain.append({"name": parent["breadcrumb"], "route": parent["route"]})
        parent_route = parent.get("parent")
    crumbs = [{"name": "Início", "route": "/"}, *reversed(chain)]
    crumbs.append({"name": page["breadcrumb"], "route": page["route"]})
    return crumbs


def _jsonld(page: dict[str, Any], crumbs: list[dict[str, str]]) -> str:
    url = f"{SITE}{page['route']}"
    graph: list[dict[str, Any]] = [
        {
            "@type": "WebPage",
            "@id": f"{url}#webpage",
            "url": url,
            "name": page["title"],
            "description": page["description"],
            "datePublished": page["published_at"],
            "dateModified": page["modified_at"],
            "inLanguage": "pt-BR",
            "isPartOf": {"@id": f"{SITE}/#website"},
            "breadcrumb": {"@id": f"{url}#breadcrumb"},
        },
        {
            "@type": "BreadcrumbList",
            "@id": f"{url}#breadcrumb",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": index,
                    "name": crumb["name"],
                    "item": f"{SITE}{crumb['route']}",
                }
                for index, crumb in enumerate(crumbs, start=1)
            ],
        },
    ]
    service_type = page.get("service_type")
    if service_type:
        graph[0]["about"] = {"@id": f"{url}#service"}
        graph.append(
            {
                "@type": "Service",
                "@id": f"{url}#service",
                "name": page["h1"],
                "serviceType": service_type,
                "description": page["description"],
                "provider": {"@id": f"{SITE}/#organization"},
                "url": url,
            }
        )
    return json.dumps(
        {"@context": "https://schema.org", "@graph": graph},
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    )


def _contact_context(page: dict[str, Any]) -> str:
    # Versioned editorial context only. No visitor input or contact data enters
    # the URL, analytics attributes or prefilled direct-channel message.
    return str(page.get("whatsapp_context") or page["breadcrumb"].lower())


def _contact_journey(page: dict[str, Any]) -> str:
    # Institutional pages welcome any engineering need. Only service pages
    # select a project journey before the visitor has described the request.
    if page["id"] == "structural-report":
        return "obra"  # laudo de estrutura existente, como a inspeção da edificação
    return "projeto" if page.get("service_type") else "outro"


def _contact_attrs(page: dict[str, Any]) -> str:
    values = {
        "journey": _contact_journey(page),
        "tema": _contact_context(page),
        "route-family": page["id"],
        "asset-id": page["id"],
        "origem": page["route"],
        "origin-url": page["route"],
    }
    return " ".join(f'data-{key}="{esc(value)}"' for key, value in values.items())


def _proposal_href() -> str:
    # Public internal URLs remain canonical. Attribution uses the existing
    # data-* listener, sessionStorage and public window.name fallback.
    return "/#contato"


# The header and mobile menu open the on-page contact section, with every
# channel. The hero and the contextual call after the deliverables open the
# request form directly, as the event contract expects for project CTAs.
LOCAL_PROPOSAL_HREF = "#contato-projetos"
LOCAL_PROPOSAL_LABEL = "Solicitar proposta"
FORM_PROPOSAL_LABEL = "Preencher a solicitação de proposta"


def _local_proposal_cta(page: dict[str, Any], *, position: str, css: str) -> str:
    return (
        f'<a class="{css}" href="{_proposal_href()}" data-event-name="project_cta_click" '
        f'{_contact_attrs(page)} data-cta-id="{esc(page["id"])}-{position}" '
        f'data-cta-position="{position}">{LOCAL_PROPOSAL_LABEL} {_icon("arrow")}</a>'
    )


DEFAULT_CONTACT_FIELDS = ("Finalidade", "Fase", "Local", "Documentos disponíveis")


def _contact_fields(page: dict[str, Any]) -> tuple[str, ...]:
    return tuple(page.get("contact_fields") or DEFAULT_CONTACT_FIELDS)


def _contact_fields_sentence(page: dict[str, Any]) -> str:
    fields = [
        field if field[:2].isupper() else field[0].lower() + field[1:]
        for field in _contact_fields(page)
    ]
    if len(fields) == 1:
        return fields[0]
    return ", ".join(fields[:-1]) + " e " + fields[-1]


def _whatsapp_href(page: dict[str, Any]) -> str:
    message = (
        "Olá. Quero solicitar uma proposta para " + _contact_context(page)
        + ". Posso informar " + _contact_fields_sentence(page) + "."
    )
    return f"https://wa.me/5548988344559?text={quote(message, safe='')}"


def _header(active: str, page: dict[str, Any]) -> str:
    nav = render_navigation(kind="pp-desktop", current=page["route"], active=active)
    mobile = render_navigation(kind="pp-mobile", current=page["route"], active=active)
    return f"""<header class="pp-header">
<div class="pp-container pp-header__inner">
<a class="pp-brand" href="/" aria-label="CONFENGE, página inicial"><img src="/assets/logo-confenge-500-f8a83f6d.png" width="224" height="58" alt="CONFENGE Inteligência Técnica"/></a>
<nav class="pp-nav" aria-label="Navegação principal">{nav}</nav>
<a class="pp-button pp-button--compact" href="#contato-projetos" data-value-first-cta="true" data-event-name="project_cta_click" {_contact_attrs(page)} data-cta-id="project-header" data-cta-position="header">Solicitar proposta</a>
<details class="pp-mobile"><summary aria-label="Menu">{_icon('menu')}<span>Menu</span></summary><nav class="pp-mobile-nav" aria-label="Navegação móvel">{mobile}<a href="#contato-projetos" data-value-first-cta="true" data-event-name="project_cta_click" {_contact_attrs(page)} data-cta-id="project-header-mobile" data-cta-position="mobile-menu">Solicitar proposta</a></nav></details>
</div>
</header>
{render_discovery_bar()}"""


def _active_header_route(page: dict[str, Any]) -> str:
    route = page["route"]
    if route == "/como-trabalhamos/":
        return "/conteudos/"
    project_branch = {
        "/edificacoes/",
        "/terceirizacao-projetos-engenharia/",
        "/projeto-estrutural-concreto-armado/",
        "/projeto-estrutura-metalica/",
        "/projeto-eletrico/",
        "/projeto-hidrossanitario/",
        "/projeto-de-fundacoes/",
        "/reforco-estrutural/",
        "/laudo-estrutural/",
        "/projeto-prevencao-incendio/",
        "/projeto-spda/",
    }
    if route.startswith("/projetos/") or route in project_branch:
        return "/projetos/"
    return route


def _footer(modified_at: str, published_at: str) -> str:
    months = (
        "janeiro", "fevereiro", "março", "abril", "maio", "junho",
        "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
    )
    parsed = date.fromisoformat(modified_at)
    display_date = f"{parsed.day} de {months[parsed.month - 1]} de {parsed.year}"
    return render_public_footer(
        published_at=published_at,
        modified_at=modified_at,
        modified_label=display_date,
    )


def _breadcrumbs(crumbs: list[dict[str, str]]) -> str:
    rows = []
    for index, crumb in enumerate(crumbs):
        current = index == len(crumbs) - 1
        if current:
            rows.append(f'<li aria-current="page">{esc(crumb["name"])}</li>')
        else:
            rows.append(f'<li><a href="{esc(crumb["route"])}">{esc(crumb["name"])}</a></li>')
    return f'<nav class="breadcrumbs pp-breadcrumb pp-container" aria-label="Trilha de navegação"><ol>{"".join(rows)}</ol></nav>'


def _scope_groups(page: dict[str, Any]) -> str:
    groups = []
    for group in page["scope_groups"]:
        items = "".join(f"<li>{esc(item)}</li>" for item in group["items"])
        anchor = f' id="{esc(group["id"])}"' if group.get("id") else ""
        groups.append(
            f'<article class="pp-scope"{anchor}><p class="pp-kicker">{esc(group["label"])}</p>'
            f'<h3>{esc(group["title"])}</h3><p>{esc(group["body"])}</p><ul>{items}</ul></article>'
        )
    return "".join(groups)


def _deliverables(page: dict[str, Any]) -> str:
    rows = []
    for index, item in enumerate(page["deliverables"], start=1):
        rows.append(
            f'<li><span class="pp-number">{index:02d}</span><div><h3>{esc(item["title"])}</h3>'
            f'<p>{esc(item["body"])}</p><p class="pp-use"><strong>Uso na decisão:</strong> {esc(item["use"])}</p></div></li>'
        )
    return "".join(rows)


def _method(page: dict[str, Any]) -> str:
    return "".join(
        f'<li><span>{index:02d}</span><div><p class="pp-kicker">{esc(step["label"])}</p>'
        f'<h3>{esc(step["title"])}</h3><p>{esc(step["body"])}</p></div></li>'
        for index, step in enumerate(page["method"], start=1)
    )


def _interfaces(page: dict[str, Any]) -> str:
    return "".join(
        f'<article><h3>{esc(item["title"])}</h3><p>{esc(item["body"])}</p></article>'
        for item in page["interfaces"]
    )


def _related(page: dict[str, Any]) -> str:
    return "".join(
        f'<li><a href="{esc(item["route"])}"><span>{esc(item["label"])}</span>'
        f'<strong>{esc(item["title"])}</strong>{_icon("arrow")}</a></li>'
        for item in page["related"]
    )


SECTION_NAV = {
    "scope": ("escopo", "Atuação"),
    "deliverables": ("entregaveis", "Entregas"),
    "interfaces": ("coordenacao", "Integração"),
    "technical_review": ("criterios-tecnicos", "Critérios técnicos"),
    "method": ("metodo", "Desenvolvimento"),
    "inputs": ("insumos", "Informações iniciais"),
    "responsibility": ("responsabilidade", "Responsabilidade"),
    "questions": ("duvidas-contratacao", "Dúvidas"),
    "leadership": ("lideranca", "Liderança"),
    "contact": ("contato-projetos", "Proposta"),
    "partnership": ("parcerias", "Parcerias"),
    "related": ("relacionadas", "Relacionadas"),
}


def _page_index(page: dict[str, Any]) -> str:
    section_nav = dict(SECTION_NAV)
    if "topics" in page:
        section_nav["topics"] = (esc(page["topics"]["id"]), esc(page["topics"]["nav"]))
    links = "".join(
        f'<a href="#{anchor}">{label}</a>'
        for key in page["section_order"]
        if key in section_nav
        for anchor, label in (section_nav[key],)
        if key != "related"
    )
    return f'<nav class="pp-index pp-container" aria-label="Nesta página">{links}</nav>'


def _readings(items: list[dict[str, str]]) -> str:
    return "".join(
        f'<div><dt>{esc(item["label"])}</dt><dd>{esc(item["value"])}</dd></div>'
        for item in items
    )


def _technical_panel(panel: dict[str, Any]) -> str:
    return f'''<aside class="pp-hero__visual" aria-labelledby="technical-panel-title">
<header><p class="pp-sheet__label">{esc(panel['label'])}</p>
<h2 class="pp-sheet__title" id="technical-panel-title">{esc(panel['title'])}</h2>
<p class="pp-sheet__caption">{esc(panel['caption'])}</p></header>
<dl class="pp-sheet__readings">{_readings(panel['rows'])}</dl>
<a class="pp-sheet__link" href="#criterios-tecnicos">Conhecer os critérios técnicos {_icon('arrow')}</a>
</aside>'''


def _figure(figure: dict[str, Any]) -> str:
    """Pre-rendered 3D figure (scripts/site/figures3d). Visitors receive only the image."""
    base = f"/assets/figures3d/{figure['asset']}"
    sizes = "(max-width: 840px) calc(100vw - 28px), 580px"

    def srcset(ext: str) -> str:
        return ", ".join(f"{base}-{width}.{ext} {width}w" for width in (560, 840, 1120))

    return (
        f'<figure class="pp-figure" id="figura-{esc(figure["asset"])}"><picture><source type="image/avif" srcset="{esc(srcset("avif"))}" sizes="{sizes}"/>'
        f'<img src="{esc(base)}-1120.webp" srcset="{esc(srcset("webp"))}" sizes="{sizes}" width="1120" height="534" '
        f'alt="{esc(figure["alt"])}" decoding="async" fetchpriority="low"/></picture>\n'
        f'<figcaption><strong>{esc(figure["title"])}</strong> · {esc(figure["caption"])} Exemplo demonstrativo.</figcaption></figure>'
    )


def _trust_line(page: dict[str, Any]) -> str:
    """Name the technical leadership and its projectable credentials, after the company line."""
    by_id = {
        str(claim["id"]): claim
        for claim in claims_for_surface(_credential_registry(), page["route"])
    }
    person = by_id.get("person-legal-name")
    if not person or not person.get("allowed_wording"):
        return ""
    parts: list[str] = []
    for cid, wording in TRUST_WORDING:
        claim = by_id.get(cid)
        if not claim:
            continue
        if wording not in (claim.get("allowed_wording") or []):
            raise ValueError(f"trust_wording_not_allowed:{cid}")
        text = wording.rstrip(".")
        # Mid-sentence wordings start in lower case; acronyms keep their case.
        if cid != "person-titles-civil-sst" and not text[:2].isupper():
            text = text[0].lower() + text[1:]
        parts.append(f'<span data-credential-id="{esc(cid)}">{esc(text)}</span>')
    if not parts:
        return ""
    name = esc(person["allowed_wording"][0])
    head = parts[0] if parts and "person-titles-civil-sst" in parts[0] else ""
    rest = parts[1:] if head else parts
    sentence = f'Liderança técnica: <a href="{SPECIALIST_ROUTE}" data-credential-id="person-legal-name">{name}</a>'
    if head:
        sentence += f", {head}"
    if rest:
        sentence += ", com " + " e ".join(rest)
    return f'<p class="pp-trust">{sentence}.</p>'


def _team_line(page: dict[str, Any]) -> str:
    """The company comes first; the person is its technical leadership (founder, 2026-12-17)."""
    note = (page.get("team_note") or "").strip()
    return f'<p class="pp-team">{esc(note)}</p>' if note else ""


def _response_note(page: dict[str, Any], *, short: bool = False) -> str:
    note = page.get("response_note_short" if short else "response_note")
    return f'<p class="pp-response">{esc(note)}</p>' if note else ""


def _online_offer(page: dict[str, Any]) -> str:
    offer = page.get("online_offer")
    if not offer:
        return ""
    return (
        f'<div class="pp-online-offer"><p>{esc(offer["text"])}</p>'
        f'<a class="pp-text-link" href="{esc(offer["href"])}" data-event-name="offer_cta_click" '
        f'{_contact_attrs(page)} data-cta-id="{esc(page["id"])}-online-offer" '
        f'data-cta-position="hero-online-offer">{esc(offer["label"])} {_icon("arrow")}</a></div>'
    )


def _hero_side(page: dict[str, Any]) -> str:
    panel = _technical_panel(page["technical_panel"])
    if "figure" not in page:
        return panel
    return f'<div class="pp-hero__side">{_figure(page["figure"])}\n{panel}\n</div>'


def _render_section(key: str, page: dict[str, Any]) -> str:
    if key == "questions":
        def answer(item: dict[str, Any]) -> str:
            links = "".join(
                f'<li><a class="pp-text-link" href="{esc(local_bridge_href(link["href"]))}">{esc(link["label"])}</a></li>'
                for link in item.get("links", [])
            )
            next_steps = f"<ul>{links}</ul>" if links else ""
            return f'<article><h3>{esc(item["question"])}</h3><p>{esc(item["answer"])}</p>{next_steps}</article>'

        questions = "".join(answer(item) for item in page["questions"])
        layout = ' class="pp-interface-grid"' if len(page["questions"]) > 1 else ""
        return f'''<section class="pp-section pp-section--soft" id="duvidas-contratacao" aria-labelledby="questions-title"><div class="pp-container"><header class="pp-section__head"><p class="pp-kicker">Antes de contratar</p><h2 id="questions-title">Dúvidas sobre a contratação</h2></header><div{layout}>{questions}</div></div></section>'''
    if key == "scope":
        return f'''<section class="pp-section" id="escopo" aria-labelledby="scope-title"><div class="pp-container"><header class="pp-section__head"><p class="pp-kicker">{esc(page.get('scope_kicker', 'Atuação técnica'))}</p><h2 id="scope-title">{esc(page['scope_title'])}</h2><p>{esc(page['scope_intro'])}</p></header><div class="pp-scope-grid">{_scope_groups(page)}</div></div></section>'''
    if key == "topics":
        topics = page["topics"]

        def topic(item: dict[str, Any]) -> str:
            link = item.get("link")
            next_step = (
                f'<p><a class="pp-text-link" href="{esc(local_bridge_href(link["href"]))}">{esc(link["label"])} {_icon("arrow")}</a></p>'
                if link
                else ""
            )
            return f'<article><h3>{esc(item["title"])}</h3><p>{esc(item["body"])}</p>{next_step}</article>'

        items = "".join(topic(item) for item in topics["items"])
        return f'''<section class="pp-section pp-section--rule" id="{esc(topics['id'])}" aria-labelledby="topics-title"><div class="pp-container"><header class="pp-section__head"><p class="pp-kicker">{esc(topics['kicker'])}</p><h2 id="topics-title">{esc(topics['title'])}</h2><p>{esc(topics['intro'])}</p></header><div class="pp-interface-grid">{items}</div></div></section>'''
    if key == "deliverables":
        return f'''<section class="pp-section pp-section--ink" id="entregaveis" aria-labelledby="deliverables-title"><div class="pp-container"><header class="pp-section__head"><p class="pp-kicker">{esc(page.get('deliverables_kicker', 'Documentação e resultados'))}</p><h2 id="deliverables-title">{esc(page.get('deliverables_title', 'Entregas que sustentam a próxima decisão.'))}</h2><p>{esc(page.get('deliverables_intro', 'A proposta relaciona entregáveis, formatos, revisões e finalidade de uso para que o pacote técnico seja compreendido e contratado com clareza.'))}</p></header><ol class="pp-deliverables">{_deliverables(page)}</ol><div class="pp-actions">{_local_proposal_cta(page, position="after-deliverables", css="pp-button pp-button--light")}</div></div></section>'''
    if key == "interfaces":
        return f'''<section class="pp-section pp-section--soft" id="coordenacao" aria-labelledby="interfaces-title"><div class="pp-container"><header class="pp-section__head"><p class="pp-kicker">{esc(page.get('interfaces_kicker', 'Integração'))}</p><h2 id="interfaces-title">{esc(page['interfaces_title'])}</h2><p>{esc(page['interfaces_intro'])}</p></header><div class="pp-interface-grid">{_interfaces(page)}</div></div></section>'''
    if key == "technical_review":
        review = page["technical_review"]
        proof = review.get("proof")
        proof_link = f'<p><a class="pp-text-link" href="{esc(proof["href"])}">{esc(proof["label"])} {_icon("arrow")}</a></p>' if proof else ""
        return f'''<section class="pp-section pp-section--soft" id="criterios-tecnicos" aria-labelledby="criteria-title">
<span id="demonstracao" aria-hidden="true"></span>
<div class="pp-container pp-demo"><div><p class="pp-kicker">Critérios técnicos</p>
<h2 id="criteria-title">{esc(review['title'])}</h2><p>{esc(review['body'])}</p>{proof_link}</div>
<article class="pp-record" aria-labelledby="technical-review-title"><h3 id="technical-review-title">{esc(review['label'])}</h3>
<dl>{_readings(review['rows'])}</dl>
<a class="pp-text-link" href="#entregaveis">{esc(review['link_label'])} {_icon('arrow')}</a>
</article></div></section>'''
    if key == "method":
        return f'''<section class="pp-section pp-section--rule" id="metodo" aria-labelledby="method-title"><div class="pp-container"><header class="pp-section__head"><p class="pp-kicker">{esc(page.get('method_kicker', 'Desenvolvimento'))}</p><h2 id="method-title">{esc(page['method_title'])}</h2><p>{esc(page['method_intro'])}</p></header><ol class="pp-method">{_method(page)}</ol></div></section>'''
    if key == "inputs":
        requirements = "".join(f"<li>{esc(item)}</li>" for item in page["requirements"])
        return f'''<section class="pp-section pp-section--soft" id="insumos" aria-labelledby="inputs-title"><div class="pp-container pp-inputs"><div><p class="pp-kicker">Para preparar a proposta</p><h2 id="inputs-title">Comece com as informações que já possui.</h2><p>{esc(page.get('inputs_intro', 'Finalidade, fase, local e documentos disponíveis já permitem iniciar a conversa. A CONFENGE ajuda a identificar as informações adicionais necessárias para formar o escopo.'))}</p></div><ul>{requirements}</ul></div></section>'''
    if key == "responsibility":
        return f'''<section class="pp-section" id="responsabilidade" aria-labelledby="responsibility-title"><div class="pp-container pp-responsibility"><div><p class="pp-kicker">Responsabilidade técnica</p><h2 id="responsibility-title">{esc(page.get('responsibility_title', 'Responsáveis definidos para o objeto contratado.'))}</h2></div><p>{esc(page.get('responsibility_body', 'A proposta identifica objeto, disciplinas, autoria, interfaces e condições de campo. A responsabilidade técnica e as formalidades profissionais são confirmadas para as atividades efetivamente contratadas.'))}</p></div></section>'''
    if key == "leadership":
        leadership = page["leadership"]
        items = "".join(
            f'<article><h3>{esc(item["title"])}</h3><p>{esc(item["body"])}</p></article>'
            for item in leadership["items"]
        )
        return f'''<section class="pp-section pp-section--soft" id="lideranca" aria-labelledby="leadership-title"><div class="pp-container"><header class="pp-section__head"><p class="pp-kicker">Liderança técnica</p><h2 id="leadership-title">{esc(leadership['title'])}</h2><p>{esc(leadership['intro'])}</p></header><div class="pp-interface-grid">{items}</div></div></section>'''
    if key == "contact":
        return _contact_section(page)
    if key == "partnership":
        partnership = page["partnership"]
        return f'''<section class="pp-section pp-section--soft" id="parcerias" aria-labelledby="partnership-title"><div class="pp-container"><header class="pp-section__head"><p class="pp-kicker">{esc(partnership['kicker'])}</p><h2 id="partnership-title">{esc(partnership['title'])}</h2><p>{esc(partnership['body'])}</p><p><a class="pp-text-link" href="{esc(partnership['href'])}">{esc(partnership['cta'])} {_icon('arrow')}</a></p></header></div></section>'''
    if key == "related":
        bridge = page.get("market_intelligence_bridge")
        bridge_html = ""
        if bridge:
            href = local_bridge_href(bridge.get("href"))
            bridge_html = (
                f'<p>{esc(bridge["before_link"])}<a href="{esc(href)}">'
                f'{esc(bridge["link_label"])}</a>{esc(bridge["after_link"])}</p>'
            )
        return f'''<section class="pp-section pp-section--related" id="relacionadas" aria-labelledby="related-title"><div class="pp-container"><header class="pp-section__head"><p class="pp-kicker">Continue a análise</p><h2 id="related-title">Páginas relacionadas</h2></header>{bridge_html}<ul>{_related(page)}</ul></div></section>'''
    raise ValueError(f"unknown project section: {key}")


def _contact_section(page: dict[str, Any]) -> str:
    whatsapp_context = _contact_context(page)
    whatsapp = _whatsapp_href(page)
    email_subject = quote("Solicitação de proposta de engenharia", safe="")
    email_body = quote(
        "Olá, equipe CONFENGE.\n\nQuero solicitar uma proposta para " + whatsapp_context
        + ".\n\n" + "".join(f"{field}:\n" for field in _contact_fields(page)),
        safe="",
    )
    email = (
        "mailto:tiago.sasaki@confenge.com.br?subject=" + email_subject
        + "&amp;body=" + email_body
    )
    return f'''<section class="pp-section pp-section--cta" id="contato-projetos" aria-labelledby="proposal-title"><div class="pp-container pp-cta"><div><p class="pp-kicker">Solicite uma proposta</p><h2 id="proposal-title">{esc(page.get('proposal_title', 'Conte o que precisa projetar ou decidir.'))}</h2><p>{esc(page.get('proposal_body', 'Envie a finalidade, a fase, o local e as referências que já possui. A CONFENGE retorna com as perguntas necessárias para definir disciplinas, entregas e condições da proposta.'))}</p>{_response_note(page, short=True)}</div><div class="pp-cta__actions"><a class="pp-button pp-button--light" href="{_proposal_href()}" data-event-name="project_cta_click" {_contact_attrs(page)} data-cta-id="{esc(page['id'])}-final" data-cta-position="final">{FORM_PROPOSAL_LABEL} {_icon('arrow')}</a><a class="pp-whatsapp" href="{esc(whatsapp)}" target="_blank" rel="noopener" data-event-name="whatsapp_click" {_contact_attrs(page)} data-cta-id="{esc(page['id'])}-whatsapp" data-cta-position="final">Conversar pelo WhatsApp</a><div class="pp-direct"><a href="{email}" data-event-name="email_click" {_contact_attrs(page)} data-cta-id="{esc(page['id'])}-email" data-cta-position="final">Enviar por e-mail</a><a href="tel:+5548988344559" {_contact_attrs(page)} data-cta-id="{esc(page['id'])}-phone" data-cta-position="final">Ligar: (48) 98834-4559</a></div></div></div></section>'''


def _render(page: dict[str, Any], by_route: dict[str, dict[str, Any]]) -> str:
    route = page["route"]
    crumbs = _crumbs(page, by_route)
    sections = "\n".join(_render_section(key, page) for key in page["section_order"])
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
<link rel="stylesheet" href="/styles.css"/><link rel="stylesheet" href="/assets/project-practices.css"/>
<script>document.documentElement.classList.replace('no-js','js');</script>
<script defer src="/script.js"></script>
<script type="application/ld+json">{_jsonld(page, crumbs)}</script>
</head>
<body data-content-cluster="engineering-projects" data-project-page="{esc(page['id'])}">
<a class="skip-link" href="#conteudo">Pular para o conteúdo</a>
{SPRITE}
{_header(_active_header_route(page), page)}
<main id="conteudo">
{_breadcrumbs(crumbs)}
<section class="pp-hero" aria-labelledby="page-title">
<div class="pp-container pp-hero__grid"><div class="pp-hero__copy">
<p class="pp-eyebrow">{esc(page['eyebrow'])}</p><h1 id="page-title">{esc(page['h1'])}</h1>
<p class="pp-lead">{esc(page['lead'])}</p>
<div class="pp-actions">{_local_proposal_cta(page, position="hero", css="pp-button")}<a class="pp-text-link" href="{esc(_whatsapp_href(page))}" target="_blank" rel="noopener" data-event-name="whatsapp_click" {_contact_attrs(page)} data-cta-id="{esc(page['id'])}-hero-whatsapp" data-cta-position="hero">Conversar pelo WhatsApp</a></div>
{_response_note(page)}{_team_line(page)}{_trust_line(page)}{_online_offer(page)}</div>
{_hero_side(page)}
<div class="pp-hero__support">
<p class="pp-summary">{esc(page['summary'])}</p>
<p class="pp-note">{esc(page['hero_note'])}</p></div>
</div></section>
{_page_index(page)}
{sections}
</main>
{_footer(page['modified_at'], page['published_at'])}
</body>
</html>
"""

    from scripts.site.search_metadata import normalize_metadata_html

    return normalize_metadata_html(rendered, route)


def render_pages() -> dict[str, str]:
    payload = json.loads(DATA.read_text(encoding="utf-8"))
    shared = payload["shared"]
    pages = []
    for source in payload["pages"]:
        page = dict(source)
        page["published_at"] = source.get("published_at", payload["published_at"])
        page["modified_at"] = source.get("modified_at", payload["modified_at"])
        page["method"] = source.get("method", shared["method"])
        page["response_note"] = source.get("response_note", shared.get("response_note"))
        page["team_note"] = source.get("team_note", shared.get("team_note"))
        page["response_note_short"] = source.get(
            "response_note_short", shared.get("response_note_short")
        )
        base_requirements = (
            [] if source.get("replace_shared_requirements") else shared["requirements"]
        )
        page["requirements"] = [*base_requirements, *source.get("requirements", [])]
        page["section_order"] = list(source.get(
            "section_order", shared["default_section_order"]
        ))
        if page.get("questions") and "questions" not in page["section_order"]:
            page["section_order"].insert(page["section_order"].index("contact"), "questions")
        # What the visitor searches for (techniques, types, uses) follows the scope.
        if page.get("topics") and "topics" not in page["section_order"]:
            page["section_order"].insert(page["section_order"].index("scope") + 1, "topics")
        pages.append(page)
    by_route = {page["route"]: page for page in pages}
    from scripts.site.button_offers import apply_band

    return {page["route"]: apply_band(_render(page, by_route), page["route"]) for page in pages}


def run(*, write: bool) -> int:
    drift: list[str] = []
    pages = render_pages()
    for route, rendered in pages.items():
        path = ROOT / route.strip("/") / "index.html"
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current == rendered:
            continue
        drift.append(route)
        if write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(rendered, encoding="utf-8", newline="\n")
    if write:
        print(json.dumps({"rendered": sorted(pages), "updated": sorted(drift)}, ensure_ascii=False))
        return 0
    if drift:
        print("FAIL project pages differ from data/projects/project-pages.v1.json:")
        print("\n".join(f"  {route}" for route in sorted(drift)))
        print("Run: python scripts/site/render_project_pages.py --write")
        return 1
    print(f"PASS {len(pages)} project pages match project-pages.v1.json")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    return run(write=args.write)


if __name__ == "__main__":
    sys.exit(main())
