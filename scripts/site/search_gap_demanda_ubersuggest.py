"""Lote de 28/12/2026: temas de volume alto no Ubersuggest que o site ainda não respondia.

Cada módulo traz o guia (`GUIDE`) e a figura de abertura (`desenho`).
"""

from __future__ import annotations

import search_gap_ubersuggest_alvenaria_estrutural as alvenaria_estrutural
import search_gap_ubersuggest_cno as cno
import search_gap_ubersuggest_nr10 as nr10
import search_gap_ubersuggest_nr12 as nr12
import search_gap_ubersuggest_nr17 as nr17
import search_gap_ubersuggest_nr33 as nr33
import search_gap_ubersuggest_planta_de_casa as planta_de_casa
import search_gap_ubersuggest_pncp as pncp
import search_gap_ubersuggest_retrofit as retrofit
import search_gap_ubersuggest_steel_frame as steel_frame
import search_gap_ubersuggest_usucapiao as usucapiao

MODULOS = (
    steel_frame, alvenaria_estrutural, planta_de_casa, retrofit,
    nr12, nr10, nr17, nr33, cno, usucapiao, pncp,
)

GUIDES = [m.GUIDE for m in MODULOS]
FIGURAS = {m.GUIDE["slug"]: m.desenho for m in MODULOS}
