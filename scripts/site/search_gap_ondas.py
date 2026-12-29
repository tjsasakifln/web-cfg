"""Agrega as ondas de guias de lacunas de busca publicadas pelo gerador."""

from __future__ import annotations

from search_gap_onda1 import GUIDES as ONDA1
from search_gap_onda2 import GUIDES as ONDA2
from search_gap_onda3 import GUIDES as ONDA3
from search_gap_onda4 import GUIDES as ONDA4
from search_gap_onda5 import GUIDES as ONDA5
from search_gap_onda6 import GUIDES as ONDA6
from search_gap_onda7 import GUIDES as ONDA7
from search_gap_onda8 import GUIDES as ONDA8
from search_gap_onda9 import GUIDES as ONDA9
from search_gap_ubersuggest_laudo_pgr import GUIDES as UBERSUGGEST_LAUDO_PGR
from search_gap_top5_demanda import GUIDES as TOP5_DEMANDA
from search_gap_demanda_vidiq import GUIDES as DEMANDA_VIDIQ
from search_gap_demanda_ubersuggest import GUIDES as DEMANDA_UBERSUGGEST

ONDAS = [
    *ONDA1,
    *ONDA2,
    *ONDA3,
    *ONDA4,
    *ONDA5,
    *ONDA6,
    *ONDA7,
    *ONDA8,
    *ONDA9,
    *UBERSUGGEST_LAUDO_PGR,
    *TOP5_DEMANDA,
    *DEMANDA_VIDIQ,
    *DEMANDA_UBERSUGGEST,
]
