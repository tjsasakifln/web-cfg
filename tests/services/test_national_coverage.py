"""Decisão do fundador de 30/12/2026: vistorias e demais serviços são nacionais."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGIONAL = re.compile(
    r"(?:vistori|visita|presencia|atendimento|areaServed)[^<>]{0,80}(?:Grande Florian[óo]polis|litoral catarinense)",
    re.IGNORECASE,
)
# Texto de exemplo para outro profissional adaptar; não descreve a CONFENGE.
EXAMPLE = "conteudos/cadastro-profissional-engenharia-confenge/index.html"


def test_public_pages_do_not_limit_field_visits_to_a_region() -> None:
    files = subprocess.check_output(["git", "ls-files", "*.html"], cwd=ROOT, text=True).splitlines()
    assert len(files) > 100
    found = [
        f"{name}: {match.group(0)}"
        for name in files
        if name != EXAMPLE and (ROOT / name).exists()
        for match in REGIONAL.finditer((ROOT / name).read_text(encoding="utf-8"))
    ]
    assert found == []
