"""Peças comuns aos guias de 28/12/2026 (ranking de lacunas do Ubersuggest)."""

from __future__ import annotations

from functools import partial

from search_gap_common import tools_box
from search_gap_demanda_pecas import decisao, figura, meio, tabela as _tabela
from search_gap_demanda_pecas import fontes as _fontes

COMUM = {"published": "2026-12-28", "published_label": "28 de dezembro de 2026", "tools": "", "tool_backlinks": []}
fontes = partial(_fontes, data="28 de dezembro de 2026")

__all__ = ["COMUM", "decisao", "figura", "fontes", "meio", "tabela", "tools_box"]


def tabela(legenda: str, cabecalho: list[str], linhas: list[tuple[str, ...]]) -> str:
    """Tabela do guia. Com duas colunas, cabe no celular sem a largura mínima da rolagem."""
    html = _tabela(legenda, cabecalho, linhas)
    return html.replace('<div class="table-scroll">', "<div>", 1) if len(cabecalho) == 2 else html
