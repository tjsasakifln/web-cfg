"""Lote D da reescrita dos artigos noindex (sanções, extinção, subcontratação e proposta).

Refaz a conta do exemplo de cada guia e confere que a página publica esses
números, tem cabeça indexável e mantém FAQ e contagem de palavras coerentes.
Registro: docs/campaigns/2026-12-21-reescrita-noindex-lote-d.md
"""
from __future__ import annotations

import html
import json
import re
from datetime import date, timedelta
from pathlib import Path

import pytest

from scripts.site.inbound_gates import _displays_price, _main_html
from scripts.site.sync_article_word_counts import sync_word_count

ROOT = Path(__file__).resolve().parents[2]
ROBOTS = "index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1"


def num(value: float, places: int = 2) -> str:
    # O épsilon evita que 1,175 vire 1,17 por representação binária.
    text = f"{value + 1e-9:,.{places}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


def brl(value: float) -> str:
    return f"R$ {num(value)}"


def pct(value: float) -> str:
    return f"{num(value * 100)}%"


def _mais_meses(inicio: date, meses: int) -> date:
    """Prazo em meses conta de data a data (art. 183, II)."""
    total = inicio.month - 1 + meses
    return inicio.replace(year=inicio.year + total // 12, month=total % 12 + 1)


def _dias_uteis_antes(dia: date, quantidade: int) -> date:
    while quantidade:
        dia -= timedelta(days=1)
        quantidade -= dia.weekday() < 5
    return dia


def _subcontratacao() -> list[str]:
    contrato = 4_800_000.00
    limite = contrato * 0.30
    pacotes = [412_000.00, 586_500.00, 268_000.00, 241_300.00]
    acumulado, saida = 0.0, [brl(contrato), brl(limite)]
    for valor in pacotes:
        acumulado += valor
        saida += [brl(valor), brl(acumulado), pct(acumulado / contrato)]
    tres = sum(pacotes[:3])
    assert tres < limite < acumulado
    pago = 1_356_000.00
    assert pago < limite
    return saida + [brl(limite - tres), brl(acumulado - limite), brl(pago), pct(pago / contrato)]


def _habilitacao() -> list[str]:
    ac, rlp, at, pc, pnc = 3_150_000, 240_000, 5_420_000, 1_900_000, 980_000
    estimado, concreto, pintura = 18_600_000.00, 1_302_000.00, 520_800.00
    pl = at - pc - pnc
    assert pl > estimado * 0.10
    assert pintura < estimado * 0.04 < concreto
    return [
        f"{num(ac + rlp, 0)} ÷ {num(pc + pnc, 0)}",
        num((ac + rlp) / (pc + pnc)),
        num(at / (pc + pnc)),
        num(ac / pc),
        brl(estimado * 0.10),
        brl(pl),
        brl(estimado * 0.04),
        pct(concreto / estimado),
        pct(pintura / estimado),
        f"{num(1_850 * 0.5, 0)} m³",
    ]


def _extincao() -> list[str]:
    contrato = 6_200_000.00
    parcelas = [386_400.00, 71_250.00, 3 * 18_500.00, 48_900.00]
    subtotal, garantia = sum(parcelas), contrato * 0.05
    suspensoes = 34 + 27 + 31
    assert suspensoes > 90
    supressao = 1_736_000.00
    assert supressao > contrato * 0.25
    return [
        _mais_meses(date(2026, 8, 10), 2).strftime("%d/%m/%Y"),
        _mais_meses(date(2026, 3, 2), 3).strftime("%d/%m/%Y"),
        f"{suspensoes} dias úteis",
        pct(supressao / contrato),
        brl(contrato * 0.25),
        *map(brl, parcelas),
        brl(subtotal),
        brl(garantia),
        brl(subtotal + garantia),
    ]


def _dosimetria() -> list[str]:
    contrato, parcela, devido = 3_200_000.00, 148_000.00, 90_000.00
    multa, piso, garantia = contrato * 0.10, contrato * 0.005, contrato * 0.05
    assert parcela * 0.10 < piso
    return [
        brl(piso),
        brl(contrato * 0.30),
        brl(multa),
        pct(parcela / contrato),
        pct(multa / parcela),
        brl(parcela * 0.10),
        brl(multa - devido),
        brl(garantia),
        brl(multa - devido - garantia),
    ]


def _multa_parcial() -> list[str]:
    contrato, etapa, dia = 5_600_000.00, 336_000.00, 0.001
    falta = etapa * (1 - 0.60)
    atraso, justificados = 7 + 12 + 13, 12
    dias = atraso - justificados
    assert (atraso, dias) == (32, 20)
    return [
        brl(falta),
        brl(contrato * dia * atraso),
        brl(contrato * dia * dias),
        brl(etapa * dia * dias),
        brl(falta * dia * dias),
        brl(contrato * dia * justificados),
    ]


def _responsavel_tecnico() -> list[str]:
    concreto = 640 + 410
    return [
        f"{num(concreto, 0)} m³",
        pct(concreto / 900),
        pct(1_350 / 1_200),
        pct(520 / 800),
        f"faltam {800 - 520} m²",
    ]


def _consorcio() -> list[str]:
    estimado = 24_000_000.00
    individual = estimado * 0.10
    exigido = individual * 1.20
    pl_a, pl_b = 1_900_000.00, 1_150_000.00
    ac, pc = (2_800_000.00, 900_000.00), (2_200_000.00, 1_000_000.00)
    assert max(pl_a, pl_b) < individual and pl_a + pl_b > exigido
    assert max(7_500, 5_200) < 12_000 < 7_500 + 5_200
    ponderado = pl_a * 0.60 + pl_b * 0.40
    assert ponderado < exigido
    return [
        brl(individual),
        brl(exigido),
        brl(pl_a + pl_b),
        brl(sum(ac)),
        brl(sum(pc)),
        num(ac[0] / pc[0]),
        num(ac[1] / pc[1]),
        num(sum(ac) / sum(pc)),
        f"{num(7_500 + 5_200, 0)} m²",
        brl(ponderado),
    ]


def _visita() -> list[str]:
    solto, distancia = 6_400 * 1.25, 21 - 8
    adicional, visita = solto * distancia * 1.15, 900.00 + 380.00 + 200.00
    return [
        f"{num(solto, 0)} m³",
        f"{distancia} km",
        brl(adicional),
        brl(visita),
        f"{num(adicional / visita, 1)} vezes",
    ]


def _edital() -> list[str]:
    estimado, abertura = 9_450_000.00, date(2027, 3, 18)
    assert abertura.weekday() == 3
    mes = estimado / 12
    return [
        abertura.strftime("%d/%m/%Y"),
        _dias_uteis_antes(abertura, 3).strftime("%d/%m/%Y"),
        brl(estimado * 0.10),
        brl(estimado * 0.05),
        brl(mes),
        brl(mes * 2),
        f"{487 - 420} m³",
        brl((487 - 420) * 712.40),
    ]


GUIAS = {
    "subcontratacao-obra-publica-autorizacao": _subcontratacao,
    "manutencao-habilitacao-contrato-publico": _habilitacao,
    "extincao-contrato-obra-publica-pelo-contratado": _extincao,
    "dosimetria-multa-contrato-administrativo": _dosimetria,
    "multa-atraso-parcial-contrato-publico": _multa_parcial,
    "troca-responsavel-tecnico-contrato-publico": _responsavel_tecnico,
    "consorcio-subcontratacao-obra-publica": _consorcio,
    "visita-tecnica-licitacao-obra-publica": _visita,
    "analise-edital-obra-publica-construtora": _edital,
}

RESIDUO = (
    "Pergunta que este guia resolve",
    "Leitura crítica (red team)",
    "Achado → causa → consequência",
    "Resposta executiva",
    "disposition: noindex",
    "[object",
)


def _pagina(slug: str) -> str:
    return (ROOT / "conteudos" / slug / "index.html").read_text(encoding="utf-8")


def _limpo(trecho: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", trecho))).strip()


def _corpo(pagina: str) -> str:
    return pagina[pagina.index("<main") : pagina.index("</main>")]


def _grafo(pagina: str) -> dict[str, dict]:
    bruto = re.search(r'<script type="application/ld\+json">(.*?)</script>', pagina, re.S)
    return {no["@type"]: no for no in json.loads(bruto.group(1))["@graph"]}


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_exemplo_refeito_esta_na_pagina(slug):
    texto = _limpo(_corpo(_pagina(slug)))
    faltando = [valor for valor in GUIAS[slug]() if valor not in texto]
    assert not faltando, f"{slug}: números do exemplo fora da página: {faltando}"
    assert "Exemplo hipotético" in texto


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_cabeca_indexavel_e_uma_intencao(slug):
    pagina = _pagina(slug)
    titulo = html.unescape(re.search(r"<title>([^<]*)</title>", pagina).group(1))
    descricao = html.unescape(
        re.search(r'<meta content="([^"]*)" name="description"/>', pagina).group(1)
    )
    assert f'<meta content="{ROBOTS}" name="robots"/>' in pagina
    assert f'href="https://confenge.com.br/conteudos/{slug}/" rel="canonical"' in pagina
    assert len(titulo) <= 65 and titulo.endswith(" | CONFENGE")
    assert 140 <= len(descricao) <= 160
    assert len(re.findall(r"<h1\b", pagina)) == 1
    assert not [trecho for trecho in RESIDUO if trecho in pagina]


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_estrutura_util_do_guia(slug):
    corpo = _corpo(_pagina(slug))
    assert corpo.index('id="resposta"') < corpo.index('class="article-toc"')
    assert "<table" in corpo and "Modelo para adaptar" in corpo
    assert 'id="fontes"' in corpo and "planalto.gov.br" in corpo
    assert "wa.me/5548988344559" in corpo and "#captura-pilar" in corpo
    ids = re.findall(r'\bid="([^"]+)"', corpo)
    assert len(ids) == len(set(ids))
    for alvo in re.findall(r'href="#([^"]+)"', corpo):
        assert alvo in ids or alvo.startswith("i-"), alvo


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_links_internos_levam_a_pagina_indexavel(slug):
    for rota in set(re.findall(r'href="(/[^"#?]*/)(?:#[^"]*)?"', _corpo(_pagina(slug)))):
        destino = ROOT / rota.strip("/") / "index.html"
        assert destino.is_file(), rota
        cabeca = destino.read_text(encoding="utf-8").split("</head>")[0]
        assert 'content="noindex' not in cabeca, rota


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_dados_estruturados_iguais_ao_visivel(slug):
    pagina = _pagina(slug)
    grafo, corpo = _grafo(pagina), _corpo(pagina)
    visivel = [
        (_limpo(p), _limpo(r))
        for p, r in re.findall(r"<summary>(.*?)</summary><p>(.*?)</p>", corpo, re.S)
    ]
    marcado = [(q["name"], q["acceptedAnswer"]["text"]) for q in grafo["FAQPage"]["mainEntity"]]
    assert visivel == marcado and len(visivel) >= 4
    assert grafo["Article"]["headline"] == _limpo(re.search(r"<h1>(.*?)</h1>", corpo).group(1))
    assert grafo["Article"]["dateModified"] == "2026-12-21"
    assert sync_word_count(pagina) == pagina


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_valor_de_exemplo_nao_vira_preco_de_oferta(slug):
    assert not _displays_price(_main_html(_pagina(slug)))


def test_cada_guia_tem_titulo_e_h1_proprios():
    titulos, h1 = {}, {}
    for caminho in (ROOT / "conteudos").glob("*/index.html"):
        pagina = caminho.read_text(encoding="utf-8")
        if 'content="noindex' in pagina.split("</head>")[0]:
            continue
        titulos.setdefault(re.search(r"<title>([^<]*)", pagina).group(1), []).append(caminho.parent.name)
        achado = re.search(r"<h1[^>]*>(.*?)</h1>", pagina, re.S)
        h1.setdefault(_limpo(achado.group(1)), []).append(caminho.parent.name)
    repetidos = [n for grupo in (titulos, h1) for n in grupo.values() if len(n) > 1 and set(n) & set(GUIAS)]
    assert not repetidos
