#!/usr/bin/env python3
"""Render task-first navigation hubs from data/site/brand.json.

Issue #183: the header labels "Serviços" and "Problemas que resolvemos" used to
point at home anchors (/#ofertas, /#jornadas), which drops a visitor who arrived
on an internal page back onto the home page. These two hubs are the destinations
that match the labels, and they are generated — never hand-edited — so the menu,
the mobile menu and the footer stay on one taxonomy.

Usage:
    python3 scripts/site/render_nav_hubs.py --check
    python3 scripts/site/render_nav_hubs.py --write
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
OFFER_FIT_MATRIX = ROOT / "data/commercial/offer-fit-matrix.v1.json"
DELIVERABLES_REGISTRY = ROOT / "data/commercial/deliverables-registry.v1.json"
WHATSAPP_MESSAGES = ROOT / "data/site/whatsapp-messages.json"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.pseo.html_shell import (  # noqa: E402
    FOOTER,
    HEADER,
    SVG_SPRITE,
    breadcrumb_jsonld,
    breadcrumbs_html,
    wa_link,
)
from scripts.demonstrative.plates.inline import render as inline_plates  # noqa: E402
from scripts.site.public_ia import breadcrumb_trail, load_ia_map  # noqa: E402
from scripts.site.shell_nav import (  # noqa: E402
    hub,
    load_brand,
    problem_clusters,
    problem_stages,
    sync_text,
)

SITE = "https://confenge.com.br"
SCRIPT_SRC = "/script.js"
MANAGED_EXTENSIONS = [
    (
        "<!-- GENERATED:CONTRACT-DEFENSE-HUB:START -->",
        "<!-- GENERATED:CONTRACT-DEFENSE-HUB:END -->",
        '<link href="/styles-offers.css" rel="stylesheet"/>',
    ),
]


def _proof_html(meta: dict[str, Any]) -> str:
    """Escaped proof sentence with its one verifiable destination linked.

    The first-fold contract (#327) asks for a reason to believe that a skeptical
    visitor can check without registering. A sentence claiming public tools or
    published examples is a claim; the link is the check. The anchor text stays
    inside `proof`, so the visible sentence and the data stay identical.
    """
    proof = e(meta["proof"])
    link = meta.get("proof_link")
    if not link:
        return proof
    anchor = e(link["text"])
    if anchor not in proof:
        raise SystemExit(
            f"proof_link.text is absent from proof: {link['text']!r}"
        )
    return proof.replace(anchor, f'<a href="{e(link["href"])}">{anchor}</a>', 1)


def e(value: Any) -> str:
    return html_lib.escape("" if value is None else str(value), quote=True)


def _offer_fit_copy(route_key: str) -> dict[str, str]:
    payload = json.loads(OFFER_FIT_MATRIX.read_text(encoding="utf-8"))
    copy = (payload.get("route_copy") or {}).get(route_key) or {}
    headline = copy.get("headline")
    body = copy.get("body")
    if not headline or not body:
        raise ValueError(f"offer-fit route_copy missing for {route_key}")
    return {"headline": str(headline), "body": str(body)}


def _price_terms(deliverable_id: str) -> str:
    """Published price and deadline of one registry item, as the hub card prints them.

    The situations block repeats a price only when the same page already publishes it
    inside the generated contract-products block; reading the registry keeps both
    surfaces equal by construction instead of by a hand-typed literal.
    """
    payload = json.loads(DELIVERABLES_REGISTRY.read_text(encoding="utf-8"))
    row = next(
        (r for r in payload.get("deliverables") or [] if r.get("deliverable_id") == deliverable_id),
        None,
    )
    if row is None:
        raise ValueError(f"deliverable missing in registry: {deliverable_id}")
    cents = int(row["price"]["amount_cents"])
    reais = f"{cents // 100:,}".replace(",", ".")
    sla = row.get("sla") or {}
    lo, hi = sla.get("business_days_min"), sla.get("business_days_max")
    if lo is None:
        raise ValueError(f"deliverable without business days: {deliverable_id}")
    days = f"{lo} dias úteis" if lo == hi else f"{lo} a {hi} dias úteis"
    return f"R$ {reais}, {days}"


def _whatsapp(key: str) -> str:
    payload = json.loads(WHATSAPP_MESSAGES.read_text(encoding="utf-8"))
    message = (payload.get("messages") or {}).get(key)
    if not message:
        raise ValueError(f"whatsapp message missing: {key}")
    return wa_link(message)


def _need_rows(rows: list[dict[str, str]], *, start: int = 1) -> str:
    """One need per ruled row: index, the need in the visitor's words, then the
    work and its use, and the one path (SALTO-INSTITUCIONAL-02: hub index)."""
    return "".join(
        '<li><span class="hub-list__index">{n:02d}</span><div><h3><a href="{url}">{title}</a></h3>'
        '<p>{blurb}</p></div><div class="hub-list__action"><a href="{url}">{action} '
        '<svg class="icon"><use href="#i-arrow"></use></svg></a></div></li>'.format(
            n=start + i,
            url=e(row["url"]),
            title=e(row["title"]),
            blurb=e(row["blurb"]),
            action="Descrever pelo WhatsApp" if row["url"].startswith("https://wa.me/") else ("Registrar o evento" if row["url"].startswith("#") else "Ver a página"),
        )
        for i, row in enumerate(rows)
    )


def _form_preselect_attrs(row: dict[str, Any]) -> str:
    """data-contract-event / data-estagio do CTA que leva ao formulário da própria
    página: o bundle (js/modules/nav.js, DATASET_TO_FIELD) pré-seleciona o
    evento no <select> e grava o estágio no hidden; sem JavaScript, o servidor
    deriva o mesmo estágio do evento escolhido."""
    attrs = ""
    if row.get("form_contract_event"):
        attrs += f' data-contract-event="{e(row["form_contract_event"])}"'
    if row.get("form_estagio"):
        attrs += f' data-estagio="{e(row["form_estagio"])}"'
    return attrs


def _situation_block(situation: dict[str, Any], *, start: int) -> str:
    """One contract event as a group of the ruled index: the situation, the work
    assumed, and one ruled row per path."""
    return (
        f'<li class="list-ruled__group" id="{e(situation["id"])}">'
        f'<span class="t-kicker">{e(situation["title"])}</span>'
        f'<p>{e(situation["work"])}</p></li>'
        + "".join(
            f'<li><span class="list-ruled__index">{start + i:02d}</span>'
            f'<article class="corporate-service-row"><h3>{e(row["title"])}</h3>'
            f'<p>{e(row["blurb"])}</p>'
            f'<div class="contact-actions"><a class="list-ruled__action" href="{e(row["url"])}">'
            + e(row.get("action") or ("Descrever pelo WhatsApp" if row["url"].startswith("https://wa.me/") else "Ver a página"))
            + ' <svg class="icon"><use href="#i-arrow"></use></svg></a>'
            + (
                f' <a class="list-ruled__action"{_form_preselect_attrs(row)} href="{e(row["form_anchor"])}">Registrar no formulário '
                '<svg class="icon"><use href="#i-arrow"></use></svg></a>'
                if row.get("form_anchor")
                else ""
            )
            + (
                ' <a class="list-ruled__action" data-event-name="cta_click" '
                f'data-cta-id="{e(row["tool"]["cta_id"])}" data-cta-position="related_resources" '
                f'href="{e(row["tool"]["href"])}">{e(row["tool"]["label"])} '
                '<svg class="icon"><use href="#i-arrow"></use></svg></a>'
                if row.get("tool")
                else ""
            )
            + "</div></article></li>"
            for i, row in enumerate(situation["rows"])
        )
    )


def _breadcrumbs(url: str, current: str) -> str:
    return breadcrumbs_html(breadcrumb_trail(url, current_label=current))


def _jsonld(
    url: str, title: str, description: str, crumb: str, items: list[dict[str, str]]
) -> str:
    graph = [
        {
            "@type": "WebPage",
            "@id": f"{SITE}{url}#webpage",
            "url": f"{SITE}{url}",
            "name": title,
            "description": description,
            "isPartOf": {"@id": f"{SITE}/#website"},
            "publisher": {"@id": f"{SITE}/#organization"},
        },
        {
            **breadcrumb_jsonld(breadcrumb_trail(url, current_label=crumb)),
            "@id": f"{SITE}{url}#breadcrumb",
        },
        {
            "@type": "ItemList",
            "@id": f"{SITE}{url}#itemlist",
            "numberOfItems": len(items),
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": i + 1,
                    "name": it["name"],
                    "url": f"{SITE}{it['url']}",
                }
                for i, it in enumerate(items)
            ],
        },
    ]
    payload = {"@context": "https://schema.org", "@graph": graph}
    return (
        '<script type="application/ld+json">'
        + json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        + "</script>"
    )


def _sync_corporate_services_jsonld(text: str) -> str:
    """Project the canonical SST route label into /servicos/ ItemList JSON-LD."""
    route = "/seguranca-trabalho-apoio-tecnico/"
    label = str((load_ia_map().get("breadcrumb_labels") or {}).get(route) or "")
    if not label:
        raise ValueError(f"canonical breadcrumb label missing for {route}")
    target = f"{SITE}{route}"
    matches = 0

    def sync_block(match: re.Match[str]) -> str:
        nonlocal matches
        payload = json.loads(match.group(2))

        def walk(node: Any) -> None:
            nonlocal matches
            if isinstance(node, dict):
                if node.get("@type") == "ListItem" and node.get("url") == target:
                    node["name"] = label
                    matches += 1
                for value in node.values():
                    walk(value)
            elif isinstance(node, list):
                for value in node:
                    walk(value)

        walk(payload)
        return (
            match.group(1)
            + json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
            + match.group(3)
        )

    updated = re.sub(
        r'(<script\b[^>]*type="application/ld\+json"[^>]*>)([\s\S]*?)(</script>)',
        sync_block,
        text,
        flags=re.IGNORECASE,
    )
    if matches != 1:
        raise ValueError(f"expected one SST ItemList entry in /servicos/, found {matches}")
    return updated


def _document(
    *,
    url: str,
    title: str,
    description: str,
    body: str,
    crumb: str,
    items: list[dict[str, str]],
    cluster: str,
) -> str:
    document = f"""<!DOCTYPE html>
<html class="no-js" lang="pt-BR">
<head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1" name="viewport"/>
<title>{e(title)}</title>
<meta content="{e(description)}" name="description"/>
<meta content="index,follow" name="robots"/>
<meta content="#061a33" name="theme-color"/>
<link href="{SITE}{url}" rel="canonical"/>
<meta content="website" property="og:type"/>
<meta content="{e(title)}" property="og:title"/>
<meta content="{e(description)}" property="og:description"/>
<meta content="{SITE}{url}" property="og:url"/>
<script>document.documentElement.classList.replace('no-js','js');</script>
<link rel="preload" as="font" type="font/woff2" href="/assets/archivo-var-latin-b19be0f7.woff2" crossorigin="anonymous"/>
<link href="/styles.css" rel="stylesheet"/>
<link href="/styles-hubs.css" rel="stylesheet"/>
<link href="/assets/editorial.css" rel="stylesheet"/>
<script defer="" src="{SCRIPT_SRC}"></script>
<meta content="Engº Tiago Sasaki" name="author"/>
{_jsonld(url, title, description, crumb, items)}
</head>
<body data-content-cluster="{e(cluster)}">
<a class="skip-link" href="#conteudo">Pular para o conteúdo</a>
{SVG_SPRITE}
{HEADER}
<main id="conteudo">
{_breadcrumbs(url, crumb)}
{body}
</main>
{FOOTER}
</body>
</html>
"""
    # One shell source: the same normalizer that keeps every shipped page aligned.
    # The demonstrative plate slots are materialised here so `--check` and
    # `scripts.demonstrative.plates.inline --check` agree on the same bytes.
    return sync_text(inline_plates(document), load_brand(), url)


def _preserve_managed_extensions(rendered: str, current: str | None) -> str:
    """Keep independently rendered public blocks without hiding broken markers."""
    if current is None:
        return rendered
    next_document = rendered
    for start, end, stylesheet in MANAGED_EXTENSIONS:
        start_count = current.count(start)
        end_count = current.count(end)
        if start_count != end_count:
            raise ValueError(
                f"managed extension marker mismatch: {start}={start_count}, {end}={end_count}"
            )
        if start_count == 0:
            continue
        if start_count != 1:
            raise ValueError(f"managed extension must be unique: {start}={start_count}")
        block_start = current.index(start)
        block_end = current.index(end, block_start) + len(end)
        block = current[block_start:block_end]
        if "</main>" not in next_document:
            raise ValueError("managed extension insertion point missing: </main>")
        next_document = next_document.replace("</main>", f"{block}\n</main>", 1)
        if stylesheet and stylesheet not in next_document:
            if "</head>" not in next_document:
                raise ValueError("managed extension stylesheet insertion point missing: </head>")
            next_document = next_document.replace("</head>", f"{stylesheet}\n</head>", 1)
    return next_document


def _preserve_staged_shell(rendered: str, current: str | None, url: str) -> str:
    """Keep generated hub bodies checked while MV-04 chrome awaits integration."""
    if current is None:
        return rendered
    rollout = load_ia_map().get("rollout") or {}
    if rollout.get("shell_scope") != "campaign_routes_only":
        return rendered
    if url in set(rollout.get("campaign_routes") or []):
        return rendered
    next_document = rendered
    for tag in ("header", "footer"):
        pattern = re.compile(rf"<{tag}\b[\s\S]*?</{tag}>", re.IGNORECASE)
        existing = pattern.search(current)
        if existing and pattern.search(next_document):
            next_document = pattern.sub(existing.group(0), next_document, count=1)
    return next_document


def _services_situations() -> list[dict[str, Any]]:
    """Buyer situations of the public-works vertical, each with the work assumed,
    the delivery and its use, and one main path (plus one support path only when
    the destination differs).

    Price and deadline are published once on this page, in the generated
    contract-products block; the rows name the deliverable and the path only
    (SALTO-INSTITUCIONAL-02, lote B, revisão: the row list must not read as a
    second catalogue).
    """
    return [
        {
            "id": "situacao-edital",
            "short": "Edital",
            "title": "Edital publicado e a decisão de entrar",
            "work": (
                "Lemos o edital, a habilitação, o acervo e a planilha e escrevemos o que a "
                "proposta precisa cobrir para não perder margem depois da assinatura. Você "
                "decide participar ou recusar com a leitura pronta; o resultado do certame "
                "pertence à disputa."
            ),
            "rows": [
                {
                    "url": "/diagnostico-pre-licitacao/",
                    "title": "Decidir se disputa o edital",
                    "blurb": (
                        "Leitura crítica do edital, habilitação, acervo e riscos, para decidir "
                        "participar ou recusar antes de comprometer capital."
                    ),
                },
                {
                    "url": "/auditoria-orcamento-licitacao/",
                    "title": "Conferir planilha, BDI e exequibilidade",
                    "blurb": (
                        "Preço unitário, referência SINAPI e SICRO e composição de BDI conferidos "
                        "antes de assinar a proposta."
                    ),
                },
            ],
        },
        {
            "id": "situacao-medicao",
            "short": "Medição e glosa",
            "title": "Medição glosada ou pagamento retido",
            "work": (
                "Lemos o critério contratual de medição, o boletim contestado e a memória de "
                "quantitativos, apuramos em reais o que está glosado ou retido e escrevemos a "
                "posição técnica que a sua empresa apresenta ao fiscal."
            ),
            "rows": [
                {
                    "url": "/medicoes-glosas-obras-publicas/",
                    "title": "Dossiê de Medição, Glosa e Pagamento",
                    "blurb": (
                        "Um período de medição por unidade. Cronologia com prova, diferença em "
                        "reais entre medido e glosado, itens controvertidos e parcela "
                        "incontroversa para protocolar a contestação. O órgão decide o ateste e "
                        "o pagamento."
                    ),
                },
            ],
        },
        {
            "id": "situacao-aditivo",
            "short": "Aditivo e prazo",
            "title": "Serviço extra, aditivo ou prazo estourando",
            "work": (
                "Separamos o que mudou de escopo, custo ou prazo, ligamos cada mudança ao "
                "registro contemporâneo da obra e calculamos o efeito em reais e em dias, "
                "para instruir o pedido antes de executar sem cobertura."
            ),
            "rows": [
                {
                    "url": "/aditivos-obras-publicas/",
                    "title": "Dossiê de Aditivo e Serviço Extra",
                    "blurb": (
                        "Prova da mudança de escopo, custo e prazo, na forma que instrui o aditivo."
                    ),
                },
                {
                    "url": "/atrasos-prorrogacao-obras-publicas/",
                    "title": "Dossiê de Atraso e Prorrogação",
                    "blurb": (
                        "Causa, responsabilidade e dias afetados no caminho crítico para instruir "
                        "o pedido de prorrogação."
                    ),
                },
            ],
        },
        {
            "id": "situacao-reequilibrio",
            "short": "Reequilíbrio e margem",
            "title": "Custo que saiu da curva e margem ameaçada",
            "work": (
                "Reconstruímos fato, nexo e cálculo do desequilíbrio, ou localizamos os eventos "
                "do contrato que ainda merecem ação, e entregamos o número e a prova que "
                "sustentam o pedido. O deferimento é decisão da Administração."
            ),
            "rows": [
                {
                    "url": "/reequilibrio-obras-publicas/",
                    "title": "Dossiê de Reequilíbrio Econômico-Financeiro",
                    "blurb": (
                        "Fato, nexo, impacto e cálculo ligados aos documentos que a Administração "
                        "exige no pedido."
                    ),
                    "tool": {
                        "href": "/ferramentas/checklist-reequilibrio/",
                        "label": "Checklist de reequilíbrio",
                        "cta_id": "obras-publicas-resource-checklist",
                    },
                },
                {
                    "url": "/defesa-margem-contratos-publicos/",
                    "title": "Diagnóstico de Riscos à Margem",
                    "blurb": (
                        "Eventos localizados e ordenados por prioridade antes de virarem perda; "
                        "o valor vira crédito em um dossiê contratado em 30 dias."
                    ),
                },
            ],
        },
        {
            "id": "situacao-rotina",
            "short": "Rotina de contratos",
            "title": "Vários contratos e eventos o ano inteiro",
            "work": (
                "Assumimos a rotina de registro, comunicação formal e controle de prazos de "
                "cada contrato, ou a pauta semanal de decisão da frente pública, para que o "
                "conflito não encontre a empresa sem prova."
            ),
            "rows": [
                {
                    "url": "/acompanhamento-contratos-obras/",
                    "title": "Acompanhamento Preventivo do Contrato Público",
                    "blurb": (
                        "Cadência semanal de registro e uma reunião executiva por mês, por "
                        "contrato; a mensalidade é confirmada na primeira conversa."
                    ),
                },
                {
                    "url": "/diretoria-b2g/",
                    "title": "Diretoria Fracionada para o Mercado Público",
                    "blurb": (
                        "Prioridades, decisão de participar ou recusar, indicadores e memória das "
                        "decisões, sem montar diretoria interna; mensalidade publicada na página."
                    ),
                },
            ],
        },
        {
            "id": "situacao-orgao",
            "short": "Órgão público",
            "title": "Órgão público planejando a contratação de uma obra",
            # BOFU-INTEGRAL-20260919: the órgão sees what the proposal can name for the
            # object (Lei 14.133/2021, fase preparatória), the limits, and two channels.
            "work": (
                "Do lado do órgão, estruturamos tecnicamente a fase preparatória da contratação, "
                "no rito da Lei 14.133/2021, com a IN SEGES 58/2022 e a IN SEGES 81/2022 como "
                "referência quando aplicáveis ao objeto. A proposta nomeia, para o objeto, quais "
                "módulos técnicos entram: DOD ou DFD (conforme a nomenclatura do ente), ETP, termo "
                "de referência ou projeto, quantitativos, orçamento de referência, cronograma, "
                "critérios de medição, matriz de riscos; sem peça implícita: capacidade, campo e "
                "responsabilidade profissional são confirmados na proposta. Cada módulo "
                "entra com premissas, levantamentos de campo e limites registrados; a ART cobre cada "
                "módulo de engenharia efetivamente produzido, e não há ART de ato administrativo. O "
                "trabalho não é parecer jurídico nem ato administrativo: aprovação, assinatura e "
                "decisão continuam com a autoridade do órgão, e o êxito do certame não é prometido. "
                "Não atuamos para contratante e contratada no mesmo contrato; o conflito é "
                "verificado antes da proposta."
            ),
            "rows": [
                {
                    "url": _whatsapp("orgao_planejamento"),
                    "action": "Falar pelo WhatsApp",
                    "title": "Conversar sobre a contratação que o órgão planeja",
                    # BOFU-FECHAMENTO-20260919 (FAMILIAS-PUBLICAS-01 / HOME-HUB-05): o
                    # formulario do hub tem a opcao propria do orgao e campos opcionais da
                    # fase preparatoria; o CTA pre-seleciona o evento (data-contract-event,
                    # js/modules/nav.js) e o servidor grava o mesmo estagio sem JavaScript.
                    "blurb": (
                        "Descreva o objeto, a etapa da preparação e, se souber, o regulamento "
                        "ou a origem do recurso, pelo WhatsApp ou pelo formulário desta página (em "
                        '"Evento observado", escolha "Órgão planejando a contratação de obra ou '
                        'serviço"; os campos da fase preparatória são opcionais). Contexto '
                        "incompleto não impede o contato. A resposta nomeia os módulos que o objeto "
                        "pede, o que o órgão recebe e o que falta reunir; o valor sai na proposta, "
                        "depois da leitura do caso."
                    ),
                    "form_anchor": "#captura-contrato",
                    "form_contract_event": "planejamento_contratacao",
                    "form_estagio": "planejamento-contratacao-publica",
                },
            ],
        },
    ]


def _other_needs() -> list[dict[str, str]]:
    """Needs of contract that have their own page or line but no situation block above."""
    return [
        {
            "url": "/defesa-tecnica-contratos-publicos/",
            "title": "Notificação, multa ou sanção para responder",
            "blurb": (
                "Subsídio Técnico para Notificação ou Sanção: fatos e provas técnicas para a "
                "resposta, coordenada com o jurídico da empresa."
            ),
        },
        {
            "url": "#entrega-21",
            "title": "Reajuste pela cláusula e pela data-base do contrato",
            "blurb": (
                "Cálculo de Reajuste Contratual: pedido pelo formulário desta página, onde o "
                "preço e o prazo estão publicados."
            ),
        },
        {
            "url": "/bid-room-licitacoes-obras/",
            "title": "Proposta crítica que exige coordenação de várias frentes",
            "blurb": (
                "Operação de Proposta para Licitação Crítica: leitura, habilitação, acervo, "
                "orçamento, cronograma e revisão independente; o nível de trabalho é definido "
                "na conversa inicial."
            ),
        },
        {
            "url": "/diagnostico-b2g-360/",
            "title": "Não sabe onde a operação perde tempo e margem",
            "blurb": (
                "Diagnóstico da Operação em Obras Públicas: mapa de perdas e prioridades para "
                "90 dias, antes de escolher o próximo trabalho."
            ),
        },
        {
            "url": "/diagnostico-b2g-expansao/",
            "title": "Decidir onde crescer no mercado público",
            "blurb": (
                "Diagnóstico de Expansão no Mercado Público: mercado, órgãos, concorrentes e "
                "preços reunidos para a mesma decisão, com preço publicado na página."
            ),
        },
        {
            "url": "/entregas/#enquadrar",
            "title": "Uma análise avulsa de licitações ou mercado, com preço publicado",
            "blurb": (
                "Radar de licitações, mapa de órgãos, concorrentes e referências de preço, "
                "cada uma com exemplo demonstrativo para consultar antes de pedir."
            ),
        },
        {
            # BOFU-FECHAMENTO-20260919 (HOME-HUB-08): a contratada com demanda combinada
            # (projeto executivo, quantitativos da proposta, inspeção, PGR do canteiro)
            # tinha saída só pelo cabeçalho; a proposta é uma, com responsável nomeado.
            "url": "/servicos/",
            "title": "A obra do contrato também precisa de projeto, quantitativos, inspeção ou SST",
            "blurb": (
                "Serviços de engenharia: projeto, quantitativos e orçamento, inspeção ou "
                "segurança do trabalho entram na mesma proposta, com um responsável nomeado."
            ),
        },
    ]


def _services_body(brand: dict[str, Any]) -> tuple[str, list[dict[str, str]]]:
    meta = hub(brand, "services")
    problems = hub(brand, "problems")
    situations = _services_situations()
    others = _other_needs()
    items: list[dict[str, str]] = []
    seen: set[str] = set()
    for situation in situations:
        for row in situation["rows"]:
            if row["url"].startswith("/") and "#" not in row["url"] and row["url"] not in seen:
                seen.add(row["url"])
                items.append({"name": row["title"].split(":")[0], "url": row["url"]})
    for row in others:
        if row["url"].startswith("/") and "#" not in row["url"] and row["url"] not in seen:
            seen.add(row["url"])
            # O título visível nomeia a situação do comprador; o item do
            # ItemList é o produto, nomeado no início do texto de apoio.
            product = row["blurb"].split(":")[0].strip() if ":" in row["blurb"] else row["title"]
            items.append({"name": product, "url": row["url"]})
    items.append(
        {
            "name": "Análises técnicas documentadas de contratos públicos",
            "url": "/analises-contratos-publicos/",
        }
    )
    parts: list[str] = []
    counter = 1
    for situation in situations:
        parts.append(_situation_block(situation, start=counter))
        counter += len(situation["rows"])
    situations_html = "".join(parts)
    index_html = "".join(
        f'<li><a href="#{e(s_["id"])}"><span>{i:02d}</span>{e(s_["short"])}</a></li>'
        for i, s_ in enumerate(situations, start=1)
    )
    medicao = _price_terms("CFG-D18")
    # LAPIDACAO-COMERCIAL-20260918 (D10): a 390x844 a primeira acao de contato
    # do hub ficava a ~1170 px (item 08 do indice). A abertura ganha, abaixo do
    # botao dominante para a oferta, a acao subordinada para o formulario da
    # propria pagina (#captura-contrato), no mesmo padrao dos pilares
    # (primario + secundario em .svc-open__actions), sem CSS novo e sem mover
    # o H1, a chamada ou o botao principal.
    return (
        f"""<section aria-labelledby="hub-title" class="svc-open">
<div class="container">
<div class="svc-open__grid">
<div class="svc-open__copy">
<p class="eyebrow t-kicker">{e(meta["eyebrow"])}</p>
<h1 class="t-service" id="hub-title">{e(meta["h1"])}</h1>
<p class="section-lead svc-open__lead">{e(meta["lead"])}</p>
<div class="svc-open__actions" data-commercial-route="medicoes-glosas">
<a class="button button-primary" data-asset-family="hub" data-asset-id="servicos-obras-publicas" data-cta-id="hub-servicos-medicoes-glosas" data-cta-position="hub_services" data-journey="contrato" data-route-family="medicoes-glosas" href="/medicoes-glosas-obras-publicas/">Conhecer o apoio para medições e glosas <svg class="icon"><use href="#i-arrow"></use></svg></a>
<a class="button button-secondary" data-asset-family="hub" data-asset-id="servicos-obras-publicas" data-cta-id="hub-servicos-registrar-evento" data-cta-position="hub_services" data-event-name="cta_click" data-journey="contrato" data-route-family="servicos-obras-publicas" href="#captura-contrato">Solicitar proposta</a>
</div>
<p class="section-proof svc-open__note">{_proof_html(meta)}</p>
<p class="t-caption">Se a decisão ainda é disputar ou recusar, veja o <a class="text-link" href="#situacao-edital">apoio para analisar o edital</a>.</p>
<p class="t-caption">Sua empresa tem um contrato público em andamento? <a class="text-link" data-cta-id="hub-servicos-empresa-whatsapp" data-cta-position="hub_services" data-event-name="whatsapp_click" href="{e(_whatsapp("contrato_pressao"))}" rel="noopener" target="_blank">Descrever o contrato pelo WhatsApp</a>.</p>
<p class="t-caption">Para órgãos públicos, apoiamos a preparação técnica da contratação. Veja <a href="#situacao-orgao">planejamento de obra pública</a>.</p>
</div>
<aside class="aside-note" aria-labelledby="hub-route-title">
<h2 id="hub-route-title">Apoio técnico para contratos públicos</h2>
<dl>
<div><dt>Medição, glosa e pagamento</dt><dd>{e(medicao)} por período analisado. Organizamos medições, evidências e quantitativos para apoiar a posição técnica diante da fiscalização.</dd></div>
<div><dt>Outras necessidades</dt><dd>Edital, aditivo, atraso, reequilíbrio e planejamento de contratação têm frentes próprias abaixo.</dd></div>
</dl>
</aside>
</div>
<nav class="page-index" aria-label="Eventos desta página">
<span class="page-index__label">Selecione a necessidade do contrato</span>
<ol>
{index_html}
<li><a href="#hub-outras"><span>{len(situations) + 1:02d}</span>Outras necessidades</a></li>
<li><a href="#contract-products-title"><span>{len(situations) + 2:02d}</span>Documentos e condições</a></li>
<li><a href="#captura-contrato"><span>{len(situations) + 3:02d}</span>Registrar o evento</a></li>
</ol>
</nav>
</div>
</section>
<section aria-labelledby="hub-exemplo" class="sec sec--tight sec--soft" id="exemplo-demonstrativo">
<div class="container">
<span class="t-kicker">Exemplo demonstrativo</span>
<h2 class="t-editorial" id="hub-exemplo">O que um dossiê separa: mesma parede, quatro números</h2>
<p class="measure">Antes do contato, veja como o trabalho chega às suas mãos: a mesma alvenaria lida como executado declarado, medido no boletim, evidenciado por fotos datadas e a régua do critério contratual. A diferença e a lacuna de prova saem escritas; o ateste continua com o órgão contratante. O exemplo completo está na página de <a href="/medicoes-glosas-obras-publicas/#exemplo-demonstrativo">medições, glosas e pagamentos</a>.</p>
<figure class="plate plate--dominant" aria-labelledby="hub-exemplo-cap">
<div class="plate__sheet"><!-- plate:medicao-parede --><!-- /plate --></div>
<figcaption class="plate__caption" id="hub-exemplo-cap"><span class="t-kicker">Exemplo demonstrativo · Obra pública</span><b>120 m²</b> executados declarados, <b>90 m²</b> medidos no boletim, <b>80 m²</b> evidenciados por fotos datadas, e o critério contratual como régua. Cada dossiê desta página separa os quatro recortes do seu evento e diz o que a prova sustenta.</figcaption>
</figure>
</div>
</section>
<section aria-labelledby="hub-situacoes" class="sec sec--tight" id="situacoes">
<div class="container">
<div class="sec-head sec-head--split">
<span class="t-kicker">Serviços por evento contratual</span>
<div>
<h2 class="t-editorial" id="hub-situacoes">Em que ponto do contrato você está?</h2>
<p>Localize o evento que está na sua mesa. Cada situação diz o que a CONFENGE analisa e prepara e indica o caminho para ver as entregas ou solicitar proposta. Os valores publicados ficam nas ofertas correspondentes.</p>
</div>
</div>
<ol class="list-ruled list-ruled--areas">{situations_html}</ol>
</div>
</section>
<section aria-labelledby="hub-outras-title" class="sec sec--tight sec--soft" id="hub-outras">
<div class="container">
<div class="sec-head sec-head--split">
<span class="t-kicker">Outras necessidades de contrato</span>
<div>
<h2 class="t-editorial" id="hub-outras-title">Notificação, reajuste, proposta crítica e outras decisões</h2>
<p>Veja o que é entregue em cada caso e abra a página ou registre o evento.</p>
</div>
</div>
<ol class="hub-list">{_need_rows(others)}</ol>
</div>
</section>
<section aria-labelledby="hub-next" class="sec sec--tight sec--rule-top">
<div class="container narrow">
<span class="t-kicker">Fale sobre a demanda</span>
<h2 class="t-editorial" id="hub-next">Conte o que precisa resolver no contrato.</h2>
<p class="t-callout">Diga qual é o evento (glosa, medição, aditivo, reequilíbrio ou atraso) e o prazo que está correndo, mesmo com o contexto ainda incompleto.</p>
<div class="contact-primary">
<a class="button button-primary" data-cta-position="hub_services_next" data-event-name="whatsapp_click" href="{e(_whatsapp("contrato_pressao"))}" rel="noopener" target="_blank">Solicitar proposta pelo WhatsApp <svg class="icon"><use href="#i-arrow"></use></svg></a>
<ul class="contact-alt">
<li><a href="{e(problems["url"])}">Reconhecer o problema pelo ciclo do contrato</a></li>
<li><a href="/ferramentas/">Calcular limite de aditivo, atraso, reequilíbrio ou margem nas ferramentas públicas</a></li>
<li><a href="/analises-contratos-publicos/">Examinar análises técnicas documentadas</a></li>
</ul>
</div>
<p class="t-caption">As análises técnicas mostram como a documentação, os cálculos e os critérios contratuais podem ser organizados em cada situação.</p>
</div>
</section>""",
        items,
    )


def _problems_body(brand: dict[str, Any]) -> tuple[str, list[dict[str, str]]]:
    meta = hub(brand, "problems")
    services = hub(brand, "services")
    corporate = hub(brand, "corporate_services")
    clusters = problem_clusters(brand)
    stages = problem_stages(brand)
    fit = _offer_fit_copy("problemas-que-resolvemos")
    blocks = []
    index = []
    items = []
    counter = 1
    for stage in stages:
        rows = [c for c in clusters if c.get("stage") == stage["id"]]
        if not rows:
            continue
        entries = "".join(
            f'<li><span class="list-ruled__index">{counter + i:02d}</span>'
            f'<article class="corporate-service-row"><h3>{e(row["label"])}</h3>'
            f'<p>{e(row["summary"])}</p>'
            f'<div class="contact-actions"><a class="list-ruled__action" href="{e(row["url"])}">Ver a página do evento '
            f'<svg class="icon"><use href="#i-arrow"></use></svg></a></div></article></li>'
            for i, row in enumerate(rows)
        )
        counter += len(rows)
        for row in rows:
            items.append({"name": row["label"], "url": row["url"]})
        blocks.append(
            f'<li class="list-ruled__group" id="stage-{e(stage["id"])}">'
            f'<span class="t-kicker">{e(stage["label"])}</span><p>{e(stage["hint"])}</p></li>{entries}'
        )
        index.append(f'<li><a href="#stage-{e(stage["id"])}"><span>{len(index) + 1:02d}</span>{e(stage["label"])}</a></li>')
    stages_html = "".join(blocks)
    index_html = "".join(index)
    return (
        f"""<section aria-labelledby="hub-title" class="svc-open">
<div class="container">
<div class="svc-open__grid">
<div class="svc-open__copy">
<p class="eyebrow t-kicker">{e(meta["eyebrow"])}</p>
<h1 class="t-service" id="hub-title">{e(meta["h1"])}</h1>
<p class="section-lead svc-open__lead">{e(meta["lead"])}</p>
<div class="svc-open__actions" data-commercial-route="defesa-margem">
<a class="button button-primary" data-asset-family="hub" data-asset-id="problemas-que-resolvemos" data-cta-id="hub-problemas-defesa-margem" data-cta-position="hub_problems" data-journey="contrato" data-route-family="problemas-que-resolvemos" href="/defesa-margem-contratos-publicos/">Ver o Diagnóstico de Riscos à Margem <svg class="icon"><use href="#i-arrow"></use></svg></a>
<a class="button button-secondary" data-cta-id="hub-problemas-whatsapp" data-cta-position="hub_problems" data-event-name="whatsapp_click" href="{e(_whatsapp("contrato_pressao"))}" rel="noopener" target="_blank">Descrever o contrato pelo WhatsApp</a>
</div>
<p class="section-proof svc-open__note">{_proof_html(meta)}</p>
</div>
<aside class="aside-note" aria-labelledby="hub-route-title">
<h2 id="hub-route-title">Mais de um evento aberto</h2>
<dl>
<div><dt>Diagnóstico de Riscos à Margem</dt><dd>Localizamos os eventos do contrato que ainda podem virar perda e devolvemos a lista por prioridade, com o documento que sustenta cada um, enquanto o registro ainda existe.</dd></div>
<div><dt>Um evento só?</dt><dd>O índice abaixo leva à página do evento: o que assumimos, o que você recebe e para que serve.</dd></div>
</dl>
</aside>
</div>
<nav class="page-index" aria-label="Onde você está no ciclo do contrato?">
<span class="page-index__label">Onde você está no ciclo do contrato?</span>
<ol>
{index_html}
<li><a href="#fit-economico"><span>{len(index) + 1:02d}</span>Qual formato cabe</a></li>
<li><a href="#hub-next"><span>{len(index) + 2:02d}</span>Descrever o contrato</a></li>
</ol>
</nav>
</div>
</section>
<section aria-labelledby="hub-exemplo" class="sec sec--tight sec--soft" id="exemplo-demonstrativo">
<div class="container">
<span class="t-kicker">Exemplo demonstrativo</span>
<h2 class="t-editorial" id="hub-exemplo">O evento no tempo do contrato: aditivo contra o limite</h2>
<p class="measure">Um contrato hipotético de obra nova, dois termos aditivos formalizados e um aditivo proposto que ultrapassa o limite de 25% do art. 125: é assim que cada evento desta página é lido, no tempo do contrato e contra a régua legal, antes de virar pedido. O exemplo completo está na página de <a href="/aditivos-obras-publicas/#exemplo-demonstrativo">aditivos e serviços extras</a>.</p>
<figure class="plate plate--dominant" aria-labelledby="hub-exemplo-cap">
<div class="plate__sheet"><!-- plate:aditivo-limite --><!-- /plate --></div>
<figcaption class="plate__caption" id="hub-exemplo-cap"><span class="t-kicker">Exemplo demonstrativo · Obra pública</span>Dois termos formalizados somam <b>18%</b> do valor inicial atualizado; o aditivo proposto levaria o acumulado a <b>27%</b>, <b>2%</b> acima do limite de 25% para obra nova. O dossiê registra o excesso e pede revisão de escopo ou de enquadramento; a decisão sobre o termo é do órgão contratante.</figcaption>
</figure>
</div>
</section>
<section aria-labelledby="hub-stages" class="sec sec--tight" id="ciclo">
<div class="container">
<div class="sec-head sec-head--split">
<span class="t-kicker">Ciclo do contrato</span>
<div>
<h2 class="t-editorial" id="hub-stages">Onde você está no ciclo do contrato?</h2>
<p>Cada evento leva à página que diz o que assumimos, o que você recebe e para que serve. Você pode descrever o caso mesmo sem saber nomear o evento.</p>
</div>
</div>
<ol class="list-ruled list-ruled--areas">{stages_html}</ol>
</div>
</section>
<section class="sec sec--tight sec--soft" id="fit-economico" data-offer-fit="1" aria-labelledby="fit-title">
<div class="container narrow">
<span class="t-kicker">Qual formato cabe no seu caso</span>
<h2 class="t-editorial" id="fit-title">{e(fit["headline"])}</h2>
<p>Antes de escolher entre um dossiê do evento, um diagnóstico ou uma rotina mensal, vale saber o que muda de um para outro: o dossiê responde a um evento com número e prova; o diagnóstico ordena o que atacar primeiro; a rotina mantém o registro em dia o ano inteiro.</p>
<p>{e(fit["body"])}</p>
<p><a class="text-link" href="{e(services["url"])}#situacoes">Ver preço e prazo publicados por situação em Obras públicas <svg class="icon"><use href="#i-arrow"></use></svg></a></p>
</div>
</section>
<section aria-labelledby="hub-next-title" class="sec sec--tight sec--dark" id="hub-next">
<div class="container narrow">
<span class="t-kicker">Ainda não sabe nomear o evento?</span>
<h2 class="t-editorial" id="hub-next-title">Descreva o contrato e o que aconteceu.</h2>
<p class="t-callout">É uma conversa técnica, sem contratação nem pagamento; sem formulário e sem documento sensível neste primeiro contato. A resposta nomeia o serviço, o que você recebe e o que falta reunir. Casos urgentes de contrato: resposta em até 1 dia útil; demais, em até 2 dias úteis.</p>
<div class="contact-primary">
<a class="button button-primary" data-cta-position="hub_problems_next" data-event-name="whatsapp_click" href="{e(_whatsapp("contrato_pressao"))}" rel="noopener" target="_blank">Descrever o contrato pelo WhatsApp <svg class="icon"><use href="#i-arrow"></use></svg></a>
<ul class="contact-alt">
<li><a href="{e(services["url"])}">Serviços para obras públicas por situação</a></li>
<li><a href="{e(corporate["url"])}">Outra situação: projeto, imóvel, perícia ou segurança do trabalho</a></li>
<li><a href="/ferramentas/">Calcular o seu caso nas ferramentas públicas</a></li>
</ul>
</div>
</div>
</section>
<section class="authority-method container" id="metodo" data-surface-type="hub">
<p>Autor institucional: CONFENGE · Responsável técnico: <a href="/especialista/tiago-jun-sasaki/">Engº Tiago Sasaki</a>.</p>
<p>Método: cada situação desta página leva ao serviço, ao documento entregue e às condições publicadas na página correspondente; preço e prazo aparecem uma vez, onde estão autorizados.</p>
<p>Limitação: esta página orienta a escolha do serviço; não é parecer jurídico nem promessa de resultado. <a href="/triagem-tecnica/#corrigir-o-site">Encontrou um erro?</a></p>
</section>""",
        items,
    )


def _corporate_services_body(meta: dict) -> tuple[str, list[dict[str, str]]]:
    """Institutional services hub: disciplines and technical fronts, not a
    numbered classifieds list of isolated buyer problems."""
    items = [
        {"name": "Projetos de engenharia", "url": "/projetos-complementares-engenharia/"},
        {"name": "Revisão técnica de projetos", "url": "/revisao-tecnica-projetos-engenharia/"},
        {"name": "Compatibilização de projetos", "url": "/compatibilizacao-projetos-engenharia/"},
        {"name": "Quantitativos e orçamento", "url": "/quantitativos-orcamento-obras/"},
        {"name": "Inspeção e diagnóstico", "url": "/inspecao-diagnostico-edificacoes/"},
        {"name": "Assistência técnica em disputas", "url": "/assistencia-tecnica-pericial-engenharia/"},
        {"name": "Avaliação de imóvel", "url": "/avaliacao-imoveis-urbanos/"},
        {"name": "Segurança do trabalho", "url": "/seguranca-trabalho-apoio-tecnico/"},
        {"name": "Obras públicas", "url": "/servicos-obras-publicas/"},
        {"name": "Inteligência de mercado sob encomenda", "url": "/inteligencia/"},
        {"name": "Software sob medida para engenharia", "url": "/servicos/software-sob-medida-engenharia/"},
    ]
    return (
        f"""<section aria-labelledby="services-title" class="svc-open">
<div class="container"><div class="svc-open__grid"><div class="svc-open__copy">
<p class="eyebrow t-kicker">{e(meta["eyebrow"])}</p>
<h1 class="t-service" id="services-title">{e(meta["h1"])}</h1>
<p class="section-lead svc-open__lead">{e(meta["lead"])}</p>
<div class="svc-open__actions"><a class="button button-primary" data-asset-id="corporate_services_hub_v1" data-cta-id="services-proposal" data-hub-link="servicos-contato" data-route-family="servicos-corporativos" href="/triagem-tecnica/">Solicitar proposta <svg class="icon"><use href="#i-arrow"></use></svg></a><a class="button button-secondary" href="#areas">Conhecer as áreas</a></div>
</div><aside class="service-samples" aria-labelledby="services-brief-title">
<p class="t-kicker">Entregas de engenharia</p><h2 id="services-brief-title">Conteúdo técnico para cada etapa</h2>
<details name="amostras-servicos" open><summary>Projetos e coordenação</summary>
<div class="service-samples__body"><strong>Da concepção ao detalhamento</strong>
<p>Cálculos, desenhos, memoriais e especificações desenvolvidos com as interfaces entre disciplinas e as condições de execução.</p>
<a class="text-link" data-event-name="cta_click" data-cta-id="services-project-deliverables" data-cta-position="hero_scope" href="/projetos/">Conhecer disciplinas e entregas</a></div></details>
<details name="amostras-servicos"><summary>Quantitativos e orçamento</summary>
<div class="service-samples__body"><strong>Uma base comum para contratar e controlar</strong>
<p>Quantidades ligadas ao projeto, critérios de medição, composições e referências de preço organizados para a finalidade da contratação.</p>
<a class="text-link" data-event-name="cta_click" data-cta-id="services-sample-quantity" data-cta-position="hero_scope" href="/quantitativos-orcamento-obras/">Conhecer a documentação do orçamento</a></div></details>
<details name="amostras-servicos"><summary>Inspeção e análise técnica</summary>
<div class="service-samples__body"><strong>Fundamentação para intervir e decidir</strong>
<p>Condição da edificação, registros, hipóteses e investigações organizados em relatórios com conclusões e orientações técnicas.</p>
<a class="text-link" data-event-name="cta_click" data-cta-id="services-sample-inspection" data-cta-position="hero_scope" href="/inspecao-diagnostico-edificacoes/">Conhecer inspeção e diagnóstico</a></div></details>
</aside></div></div>
</section>
<section aria-labelledby="areas-title" class="sec" id="areas"><div class="container"><header class="sec-head sec-head--split"><span class="t-kicker">Áreas de atuação</span><div><h2 class="t-editorial" id="areas-title">Qual serviço você procura?</h2><p>Comece pelo que precisa resolver. Cada área leva às entregas e ao pedido de proposta.</p></div></header>
<div class="grid-3">
<article class="corporate-service-row" id="servico-projeto"><span class="t-kicker">Projetos</span><h3>Estruturas, instalações e infraestrutura</h3><p>Vai construir ou adaptar? Entregamos concepção, análise, dimensionamento e detalhamento coordenados, para aprovar, orçar ou executar.</p><p>Edificações, infraestrutura e indústria: estruturas em concreto, aço, pré-moldados e fundações; instalações elétricas, hidrossanitárias, mecânicas, incêndio, automação e sistemas especiais; implantação, drenagem, vias, saneamento e contenções.</p><p id="servico-revisao">A <a class="text-link" href="/revisao-tecnica-projetos-engenharia/">revisão técnica de projetos</a> confere critérios e documentos de projeto já desenvolvidos.</p><p id="servico-compatibilizacao">A <a class="text-link" href="/compatibilizacao-projetos-engenharia/">compatibilização de projetos</a> cruza peças de disciplinas diferentes para orientar os ajustes necessários.</p><div class="contact-actions"><a class="list-ruled__action" data-asset-id="corporate_services_hub_v1" data-cta-id="services-private-elaboration" data-hub-link="servicos-complementares-landing" data-route-family="servicos-corporativos" href="/projetos-complementares-engenharia/">Conhecer projetos de engenharia <svg class="icon"><use href="#i-arrow"></use></svg></a><a class="text-link" href="/projeto-estrutural-concreto-armado/">Projeto estrutural</a><a class="text-link" href="/projeto-de-fundacoes/">Projeto de fundação</a><a class="text-link" href="/projeto-estrutura-metalica/">Estrutura metálica</a><a class="text-link" href="/reforco-estrutural/">Reforço estrutural</a><a class="text-link" href="/projeto-eletrico/">Projeto elétrico</a><a class="text-link" href="/projeto-hidrossanitario/">Projeto hidrossanitário</a><a class="text-link" href="/projeto-prevencao-incendio/">Projeto de incêndio (PPCI)</a><a class="text-link" href="/projeto-spda/">Projeto de SPDA</a><a class="text-link" href="/projetos/">Ver disciplinas de projeto</a><a class="text-link" href="/parcerias-engenharia/">Parcerias de engenharia</a></div></article>
<article class="corporate-service-row" id="servico-orcamento" data-hub-link="servicos-orcamento"><span class="t-kicker">Coordenação e orçamento</span><h3>Revisão, compatibilização, quantitativos e orçamento</h3><p>Já tem projeto e precisa saber o que vai contratar? Conferimos os documentos recebidos, coordenamos as interfaces entre disciplinas e entregamos quantitativos, memória de cálculo e orçamento para comparar propostas, contratar e planejar a execução.</p><div class="contact-actions"><a class="list-ruled__action" data-hub-link="servicos-revisao-landing" href="/revisao-tecnica-projetos-engenharia/">Revisar um projeto <svg class="icon"><use href="#i-arrow"></use></svg></a><a class="text-link" data-hub-link="servicos-compat-landing" href="/compatibilizacao-projetos-engenharia/">Compatibilizar disciplinas</a><a class="text-link" href="/quantitativos-orcamento-obras/">Quantitativos e orçamento</a></div></article>
<article class="corporate-service-row" id="servico-diagnostico"><span class="t-kicker">Condição, prova e operação</span><h3>Inspeção, assistência técnica e segurança do trabalho</h3><p>Uma fissura sem causa definida, uma disputa ou uma exigência de segurança do trabalho pedem documentos diferentes. Inspecionamos e diagnosticamos a edificação, com relatório ou laudo conforme a finalidade.</p><p id="servico-pericia">Na disputa, a assistência técnica organiza evidências, quesitos e análise de engenharia para a posição da parte.</p><p id="servico-sst">A documentação de segurança do trabalho é elaborada ou revisada para a atividade contratada. Em reclamação ou perícia trabalhista com componente de SST, a assistência técnica é distinta da documentação preventiva: antes de receber material sensível, verificamos conflito, sigilo, partes e etapa do caso.</p><div class="contact-actions"><a class="list-ruled__action" data-hub-link="servicos-inspecao-landing" href="/inspecao-diagnostico-edificacoes/">Inspeção e diagnóstico <svg class="icon"><use href="#i-arrow"></use></svg></a><a class="text-link" href="/laudo-estrutural/">Laudo estrutural</a><a class="text-link" href="/engenharia-condominios/">Engenharia para condomínios</a><a class="text-link" data-hub-link="servicos-pericia-landing" href="/assistencia-tecnica-pericial-engenharia/">Assistência técnica de engenharia</a><a class="text-link" data-asset-id="corporate_services_hub_v1" data-hub-link="servicos-sst-labor-assistance" data-journey="pericia" data-route-family="assistencia-tecnica-pericia-trabalhista" data-tema="Assistência técnica trabalhista em SST" data-origem="/servicos/" data-origin-url="/servicos/" href="/assistencia-tecnica-pericia-trabalhista/">Assistência trabalhista em SST</a><a class="text-link" data-hub-link="servicos-sst-landing" data-cta-id="services-sst-hub" data-cta-position="service_directory" data-event-name="cta_click" data-journey="sst" data-route-family="seguranca-trabalho-apoio-tecnico" data-tema="Documentação técnica de SST" href="/seguranca-trabalho-apoio-tecnico/">Documentação de segurança do trabalho</a><a class="text-link" href="/elaboracao-pgr/">Elaboração de PGR</a><a class="text-link" href="/pgr-documentacao-sst-obras/">PGR para construção civil</a></div></article>
<article class="corporate-service-row" id="servico-avaliacao"><span class="t-kicker">Avaliação de imóveis</span><h3>Avaliação de imóveis urbanos com laudo e ART</h3><p>Conheça o valor de mercado de casa, apartamento, terreno urbano, loja ou galpão. Atendemos em todo o Brasil. O preço é publicado e a compra é online, com entrega em 10 dias úteis ou em 24 horas.</p><p>Em compra, venda, inventário, partilha, garantia ou desapropriação, o laudo formal documenta a data-base, o método e o valor fundamentado.</p><p class="conditions">Uma estimativa preliminar não substitui o laudo. Imóveis rurais e avaliação em massa não entram nesta oferta.</p><div class="contact-actions"><a class="list-ruled__action" data-asset-id="corporate_services_hub_v1" data-hub-link="servicos-avaliacao" data-event-name="cta_click" data-cta-id="services-valuation-offer" data-cta-position="service_directory" data-journey="avaliacao" data-route-family="avaliacao-imoveis-urbanos" data-tema="Avaliação de imóveis urbanos" data-origem="/servicos/" data-origin-url="/servicos/" href="/avaliacao-imoveis-urbanos/">Ver a oferta de avaliação de imóveis <svg class="icon" aria-hidden="true"><use href="#i-arrow"></use></svg></a><a class="text-link" data-asset-id="corporate_services_hub_v1" data-route-family="servicos-corporativos" data-cta-id="services-property-valuation" href="/triagem-tecnica/#avaliacao-imovel">Orientação para outras demandas do imóvel <svg class="icon"><use href="#i-arrow"></use></svg></a></div></article>
<article class="corporate-service-row" id="servico-software"><span class="t-kicker">Desenvolvimento de software</span><h3>Software sob medida para engenharia</h3><p>O orçamento que você remonta a cada obra, a medição que confere à mão ou o levantamento que repete em cada desenho pode virar um programa feito para o seu trabalho.</p><a class="text-link" data-navigation-link="true" data-event-name="cta_click" data-cta-id="services-engineering-software" data-cta-position="service_directory" href="/servicos/software-sob-medida-engenharia/">Ver o que podemos criar</a></article>
</div></div></section>
<section aria-labelledby="public-title" class="sec sec--soft" id="servico-obras-publicas" data-hub-link="servicos-obras-publicas"><div class="container"><div class="sec-head sec-head--split"><span class="t-kicker">Obras públicas</span><div><h2 class="t-editorial" id="public-title">Apoio técnico para licitações, contratos e planejamento de obras.</h2><p>Para empresas que disputam ou executam contratos: análise de edital, conferência de orçamento, apoio técnico à contestação de glosa e instrução de aditivo ou reequilíbrio. Para órgãos públicos: preparação técnica da contratação. Cada serviço tem entregas e condições próprias.</p><a class="button button-secondary" href="/servicos-obras-publicas/">Conhecer obras públicas <svg class="icon"><use href="#i-arrow"></use></svg></a> <a class="text-link" data-hub-link="servicos-medicao" href="/medicoes-glosas-obras-publicas/">Medição, glosa e pagamento</a> <a class="text-link" data-hub-link="servicos-aditivo" href="/aditivos-obras-publicas/">Aditivos em obras públicas</a> <a class="text-link" href="/reequilibrio-obras-publicas/">Reequilíbrio econômico-financeiro</a> <a class="text-link" href="/atrasos-prorrogacao-obras-publicas/">Atraso e prorrogação de prazo</a> <a class="text-link" href="/defesa-tecnica-contratos-publicos/">Defesa técnica de multa e sanção</a> <a class="text-link" href="/auditoria-orcamento-licitacao/">Auditoria de orçamento de licitação</a> <a class="text-link" href="/diagnostico-pre-licitacao/">Análise de edital antes da proposta</a> <a class="text-link" href="/bid-room-licitacoes-obras/">Assessoria para proposta de licitação</a> <a class="text-link" href="/diretoria-b2g/">Consultoria mensal em licitações</a> <a class="text-link" href="/diagnostico-b2g-expansao/">Estudo de mercado para licitar</a> <a class="text-link" href="/acompanhamento-contratos-obras/">Acompanhamento de contrato</a></div></div></div></section>
<section aria-label="Inteligência de mercado" class="sec sec--tight"><div class="container"><p class="section-lead">Para decisões de crescimento, canais, mercado, concorrência, oportunidades ou referências documentais, a CONFENGE também realiza <a class="text-link" data-cta-id="services-market-intelligence" data-cta-position="service_directory" href="/inteligencia/">pesquisa de inteligência de mercado sob encomenda.</a></p></div></section>
<section aria-labelledby="services-contact-title" class="sec sec--dark" id="contato-servicos"><div class="container narrow"><span class="t-kicker">Próximo passo</span><h2 class="t-editorial" id="services-contact-title">Conte o que o empreendimento precisa. Nós estruturamos a proposta.</h2><p>Informe a finalidade, o local, a fase e o que já está disponível, mesmo incompleto ou não listado aqui. A proposta apresenta os trabalhos, as entregas, o prazo e os honorários.</p><div class="contact-primary"><a class="button button-primary" data-asset-id="corporate_services_hub_v1" data-cta-id="services-contact-proposal" data-route-family="servicos-corporativos" href="/triagem-tecnica/">Solicitar proposta <svg class="icon"><use href="#i-arrow"></use></svg></a><a class="text-link" href="https://wa.me/5548988344559?text=Ol%C3%A1%2C%20CONFENGE.%20Quero%20conversar%20sobre%20um%20projeto%20ou%20servi%C3%A7o%20de%20engenharia." rel="noopener" target="_blank">Conversar pelo WhatsApp</a></div></div></section>""",
        items,
    )


def render_pages() -> dict[str, str]:
    brand = load_brand()
    out: dict[str, str] = {}

    corporate_meta = hub(brand, "corporate_services")
    body, items = _corporate_services_body(corporate_meta)
    out[corporate_meta["url"]] = _document(
        url=corporate_meta["url"],
        title=f"{corporate_meta['title']} | CONFENGE",
        description=corporate_meta["description"],
        body=body,
        crumb=corporate_meta["label"],
        items=items,
        cluster="corporate-services",
    )

    services_meta = hub(brand, "services")
    body, items = _services_body(brand)
    out[services_meta["url"]] = _document(
        url=services_meta["url"],
        title=f"{services_meta['title']} | CONFENGE",
        description=services_meta["description"],
        body=body,
        crumb=services_meta["label"],
        items=items,
        cluster="servicos",
    )

    problems_meta = hub(brand, "problems")
    body, items = _problems_body(brand)
    out[problems_meta["url"]] = _document(
        url=problems_meta["url"],
        title=f"{problems_meta['title']} | CONFENGE",
        description=problems_meta["description"],
        body=body,
        crumb=problems_meta["label"],
        items=items,
        cluster="problemas",
    )
    from scripts.site.search_metadata import normalize_metadata_html

    return {route: normalize_metadata_html(text, route) for route, text in out.items()}


def run(write: bool) -> int:
    from scripts.site.button_offers import apply_band

    pages = render_pages()
    drift: list[str] = []
    for url, text in pages.items():
        path = ROOT / url.strip("/") / "index.html"
        current = path.read_text(encoding="utf-8") if path.exists() else None
        text = _preserve_staged_shell(text, current, url)
        text = apply_band(_preserve_managed_extensions(text, current), url)
        if current == text:
            continue
        drift.append(url)
        if write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
    if write:
        print(json.dumps({"rendered": sorted(pages), "updated": drift}, ensure_ascii=False))
        return 0
    if drift:
        print("FAIL nav hubs differ from data/site/brand.json:", drift)
        print("  run: python3 scripts/site/render_nav_hubs.py --write")
        return 1
    print("PASS nav hubs match data/site/brand.json")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)
    return run(write=bool(args.write))


if __name__ == "__main__":
    sys.exit(main())
