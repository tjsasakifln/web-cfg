"""Regenerating an article must not reintroduce attribution URL variants."""

import csv
import json
from decimal import Decimal
from html.parser import HTMLParser
from pathlib import Path
import re
import sys

import pytest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.organic.apply_orcamento_cluster_rewrite import HANDLERS
from scripts.organic.canonical_hrefs import parameterized_internal_hrefs
from scripts.organic.sitemap_graph import extract_canonical, load_graph_locs, meta_robots_noindex
from scripts.site import inbound_first_remediate as remediator
from scripts.site.inbound_first_remediate import SITE, build_inventory, load_terminal_migrations
from scripts.site.public_copy_scope import visible_text


CASES = [
    (
        "administracao-local-orcamento-obra-publica",
        "edital",
        "Administração local no orçamento: direto, BDI ou planilha?",
    ),
    (
        "bdi-diferenciado-obra-publica",
        "edital",
        "BDI diferenciado em materiais e equipamentos",
    ),
    (
        "comprovacao-exequibilidade-proposta-obra",
        "edital",
        "Exequibilidade da proposta: o que comprovar",
    ),
    (
        "data-base-orcamento-reajuste-obra-publica",
        "edital",
        "Data-base e reajuste: meses sem cobertura",
    ),
    (
        "matriz-de-riscos-reequilibrio-economico-financeiro",
        "contrato",
        "Matriz de riscos pode impedir o reequilíbrio econômico-financeiro?",
    ),
    (
        "mobilizacao-desmobilizacao-orcamento-obra",
        "edital",
        "Mobilização e desmobilização na planilha",
    ),
    (
        "sinapi-ou-sicro-obra-publica",
        "edital",
        "SINAPI ou SICRO: a referência de cada serviço",
    ),
]


class Anchors(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.items = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.items.append(dict(attrs))


def contact_link(document):
    section = re.search(
        r'<section\b(?=[^>]*\bid="diagnostico-confenge")[^>]*>.*?</section>',
        document,
        re.S,
    )
    assert section, "missing article contact section"
    parser = Anchors()
    parser.feed(section.group())
    links = [a for a in parser.items if a.get("data-cta-position") == "form"]
    assert len(links) == 1, "article needs one unambiguous contact-form destination"
    return links[0]


@pytest.mark.parametrize("slug,journey,topic", CASES, ids=[row[0] for row in CASES])
def test_regenerated_contact_keeps_canonical_url_and_public_context(slug, journey, topic):
    source = (ROOT / "conteudos" / slug / "index.html").read_text(encoding="utf-8")
    generated = HANDLERS[slug](source)

    # Run the real page generator, not a parallel implementation of its helper.
    # The old helper regressed every case from zero variants to one query URL.
    assert parameterized_internal_hrefs(generated) == []
    link = contact_link(generated)
    expected_destination = (
        "/diagnostico-pre-licitacao/#captura-pilar"
        if slug == "comprovacao-exequibilidade-proposta-obra"
        else "/#contato"
    )
    assert link["href"] == expected_destination
    assert link["data-journey"] == journey
    assert link["data-tema"] == topic
    assert link["data-origem"] == f"/conteudos/{slug}/"

    # A subsequent regeneration must preserve the same destination and context.
    repeated = HANDLERS[slug](generated)
    assert parameterized_internal_hrefs(repeated) == []
    assert contact_link(repeated) == link


EXEQUIBILIDADE = "/conteudos/comprovacao-exequibilidade-proposta-obra/"
DOADORAS = [
    "/conteudos/desagio-licitacao-obra-publica/",
    "/conteudos/proposta-inexequivel-obra-publica-lei-14133/",
]


@pytest.mark.parametrize("source", DOADORAS)
def test_duplicate_exequibilidade_url_redirects_directly_to_indexable_owner(source):
    def read(route):
        return (ROOT / route.strip("/") / "index.html").read_text(encoding="utf-8")

    rules = [
        line.split()
        for line in (ROOT / "_redirects").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    assert [parts for parts in rules if parts[0] == source] == [[source, EXEQUIBILIDADE, "301!"]]
    assert all(parts[0] != EXEQUIBILIDADE for parts in rules)
    assert extract_canonical(read(source)) == SITE + EXEQUIBILIDADE
    assert meta_robots_noindex(read(source))
    assert extract_canonical(read(EXEQUIBILIDADE)) == SITE + EXEQUIBILIDADE
    assert not meta_robots_noindex(read(EXEQUIBILIDADE))
    for discovery in (load_graph_locs(ROOT), (ROOT / "sitemap.txt").read_text().splitlines()):
        assert SITE + source not in discovery
        assert discovery.count(SITE + EXEQUIBILIDADE) == 1
    assert f'href="{source}"' not in read("/conteudos/")
    assert load_terminal_migrations()[source]["destination"] == EXEQUIBILIDADE

    matrix = ROOT / "docs" / "seo" / "URL-DISPOSITION-MATRIX"
    with matrix.with_suffix(".csv").open(encoding="utf-8") as handle:
        checked_csv = list(csv.DictReader(handle))
    for rows in (checked_csv, json.loads(matrix.with_suffix(".json").read_text()), build_inventory({})):
        matches = [row for row in rows if row["url"] == source]
        assert len(matches) == 1
        row = matches[0]
        assert row["disposition"] == "REDIRECT_301"
        assert row["canonical"] == SITE + EXEQUIBILIDADE
        assert row["in_sitemap"] in (False, "False")


def test_registered_library_donor_cannot_reenter_discovery_via_index_tag(tmp_path, monkeypatch):
    monkeypatch.setattr(remediator, "ROOT", tmp_path)
    for route in (EXEQUIBILIDADE, *DOADORAS):
        source = tmp_path / route.strip("/") / "index.html"
        source.parent.mkdir(parents=True)
        source.write_text('<html><head><meta name="robots" content="index,follow"></head></html>')
    decisions = remediator.indexable_map()
    assert decisions[EXEQUIBILIDADE] is True
    assert all(decisions[route] is False for route in DOADORAS)


def test_table_recomputes_desagio_and_tcu_guarantee_example():
    slug = EXEQUIBILIDADE.strip("/").split("/")[-1]
    rendered = (ROOT / "conteudos" / slug / "index.html").read_text(encoding="utf-8")
    assert HANDLERS[slug](rendered) == rendered
    section = re.search(r'<section id="garantia-adicional">.*?</section>', rendered, re.S).group()
    body = re.search(r"<tbody>(.*?)</tbody>", section, re.S).group(1)
    rows = re.findall(r"<tr>(.*?)</tr>", body, re.S)
    assert len(rows) == 3
    base = Decimal("4800000")
    for row, proposal in zip(rows, (4_080_000, 3_840_000, 3_480_000), strict=True):
        cells = [visible_text(cell).strip() for cell in re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", row, re.S)]
        value, relation, desagio, guarantee = cells
        assert int(value.replace(".", "")) == proposal
        assert Decimal(relation.rstrip("%").replace(",", ".")) == proposal * 100 / base
        assert Decimal(desagio.rstrip("%").replace(",", ".")) == (base - proposal) * 100 / base
        required = max(0, base * Decimal("0.85") - proposal)
        if required == 0:
            assert guarantee == "Não acionada"
        else:
            assert int(guarantee.split(",")[0].replace(".", "")) == required
    assert "3.600.000 reais" in section and base * Decimal("0.75") == 3_600_000
    assert 'href="/auditoria-orcamento-licitacao/"' in rendered
    assert 'href="https://licitacoesecontratos.tcu.gov.br/5-4-4-garantia-adicional-2/"' in rendered
