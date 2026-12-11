"""Peças comuns aos guias de lacunas de busca (gerador e ondas)."""

from __future__ import annotations

from urllib.parse import quote

WHATSAPP = "https://wa.me/5548988344559"


def cta(href: str, label: str, cta_id: str, primary: bool = False) -> str:
    cls = ' class="button button-primary"' if primary else ""
    return (
        f'<a{cls} href="{href}" data-event-name="cta_click" data-cta-id="{cta_id}" '
        f'data-cta-position="article_body">{label}</a>'
    )


def tools_box(intro: str, links: list[tuple[str, str]], outro: str = "") -> str:
    """Bloco "Ferramentas para este caso" com links rastreados por ferramenta.

    `intro` e `outro` envolvem a lista; cada link é (caminho, rótulo)."""
    parts = []
    for href, label in links:
        tool = href.rstrip("/").rsplit("/", 1)[-1]
        parts.append(f'<a href="{href}" data-cta-position="article_tools" data-tool-link="{tool}">{label}</a>')
    if len(parts) > 1:
        joined = ", ".join(parts[:-1]) + " e " + parts[-1]
    else:
        joined = parts[0]
    return (
        '<section class="article-tools" id="ferramentas-do-caso" data-article-tools="1">'
        f'<h2>Ferramentas para este caso</h2><p>{intro} {joined}{outro}.</p></section>'
    )


def whatsapp_line(subject: str) -> str:
    return f'Para conversar sobre {subject}, <a href="{WHATSAPP}">fale com a CONFENGE pelo WhatsApp</a>.'


def valuation_agenda_link(source: str, cta_id: str) -> str:
    text = f"Olá, CONFENGE. Quero confirmar a agenda da avaliação de um imóvel urbano. Tipo de imóvel: ___. Município/UF: ___. Finalidade: ___. Li https://confenge.com.br{source}"
    return (f'<a href="{WHATSAPP}?text={quote(text, safe="")}" data-cta-id="{cta_id}" '
            'data-cta-position="article_body">confirme a agenda pelo WhatsApp</a>')
