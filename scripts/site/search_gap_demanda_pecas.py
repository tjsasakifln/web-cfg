"""Peças comuns aos guias de 22/12/2026 (procura no Ubersuggest e no vidIQ)."""

from __future__ import annotations

from search_gap_common import cta
from search_gap_top5_demanda import figura, zap

COMUM = {"published": "2026-12-22", "published_label": "22 de dezembro de 2026", "tools": "", "tool_backlinks": []}


def tabela(legenda: str, cabecalho: list[str], linhas: list[tuple[str, ...]]) -> str:
    th = "".join(f'<th scope="col">{c}</th>' for c in cabecalho)
    trs = "\n".join(
        f'<tr><th scope="row">{linha[0]}</th>' + "".join(f"<td>{c}</td>" for c in linha[1:]) + "</tr>" for linha in linhas
    )
    return (f'<div class="table-scroll"><table>\n<caption>{legenda}</caption>\n<thead><tr>{th}</tr></thead>\n'
            f"<tbody>\n{trs}\n</tbody></table></div>")


def fontes(itens: list[tuple[str, str]], nota: str = "As contas são exemplos demonstrativos.",
           data: str = "22 de dezembro de 2026") -> str:
    lis = "".join(f'<li><a href="{href}">{rotulo}</a></li>' for href, rotulo in itens)
    return (f'<section id="fontes">\n<h2>Fontes consultadas</h2>\n<ul>{lis}</ul>\n'
            f"<p>Consulta em {data}. {nota}</p>\n</section>\n")


def meio(pergunta: str, href: str, rotulo: str, slug: str) -> str:
    return f'<p>{pergunta}</p>\n<p>{cta(href, rotulo, f"guia-{slug}-meio", primary=True)}</p>'


def decisao(titulo: str, texto: str, href: str, rotulo: str, slug: str, mensagem: str) -> str:
    return f"""
<h2>{titulo}</h2>
<p>{texto}</p>
<p>{cta(href, rotulo, f"guia-{slug}-proposta", primary=True)}</p>
<p>{zap(mensagem, "Enviar o caso pelo WhatsApp", f"guia-{slug}-whatsapp")}</p>
"""


__all__ = ["COMUM", "decisao", "figura", "fontes", "meio", "tabela"]
