"""O título não perde o termo pelo qual a página já é encontrada na busca."""
import json
from pathlib import Path
import re
import unicodedata

import pytest

from scripts.site.search_metadata import inspect_search_head

ROOT = Path(__file__).resolve().parents[2]
CONTRACT = json.loads((ROOT / "data/organic/search-title-terms.v1.json").read_text(encoding="utf-8"))


def plain(value: str) -> str:
    """Só letras e números, sem acento; NFKD também iguala m² a m2."""
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    letters = "".join(c for c in decomposed if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", letters).split())


def missing_terms(title: str, terms: list[str]) -> list[str]:
    """Termos ausentes, por palavra inteira. "editar|editor" aceita qualquer uma das formas."""
    words = f" {plain(title)} "
    return [t for t in terms if not any(plain(form) and f" {plain(form)} " in words for form in t.split("|"))]


@pytest.mark.parametrize("route", sorted(CONTRACT["routes"]))
def test_title_keeps_search_terms(route):
    page = ROOT / route.strip("/") / "index.html"
    head = inspect_search_head(page.read_text(encoding="utf-8"), route)
    assert not head["noindex"], f"{route}: rota do contrato deixou de ser indexável"
    terms = CONTRACT["routes"][route]["title_terms"]
    assert terms, f"{route}: sem termo declarado"
    assert missing_terms(head["title"], terms) == []


@pytest.mark.parametrize(
    ("title", "terms", "missing"),
    [
        ("Fossa séptica, filtro e sumidouro: cálculo e medidas", ["nbr 17076", "sumidouro"], ["nbr 17076"]),
        ("Quantos tijolos por m²?", ["m2"], []),
        ("Laudo (NBR 16747): etapas", ["nbr 16747"], []),
        ("Laudo de excelência", ["excel"], ["excel"]),
        ("Editor de DWG", ["editar|editor"], []),
        ("Qualquer título", [""], [""]),
    ],
)
def test_missing_terms(title, terms, missing):
    assert missing_terms(title, terms) == missing
