"""Lote C da reescrita de artigos em noindex (atraso, prazo e paralisação), 2026-12-21.

Refaz a conta do exemplo de cada guia e confere que os números, o estado de
indexação e as travas de outras decisões estão como o registro do lote descreve.
Registro: docs/campaigns/2026-12-21-reescrita-noindex-lote-c.md
"""
from __future__ import annotations

import html
import json
import math
import re
from datetime import date, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
ROBOTS = "index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1"


def brl(value: float) -> str:
    text = f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {text}"


def num(value: float, places: int = 0) -> str:
    return f"{value:,.{places}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def dia(value: date) -> str:
    return value.strftime("%d/%m/%Y")


def _justificativa() -> list[str]:
    inicio, fim, termino = date(2026, 7, 6), date(2026, 8, 9), date(2026, 11, 30)
    espera = (fim - inicio).days
    efeito = espera - 9 - 5
    assert (espera, efeito) == (34, 20)
    # Dois meses antes do término: um mês para decidir e um de prorrogação (art. 123).
    limite = date(termino.year, termino.month - 2, termino.day)
    return [f"{espera} − 9 − 5", dia(termino + timedelta(days=efeito)), dia(limite), "20 dias de prazo"]


def _apostila() -> list[str]:
    contrato = 1_800_000
    original = [10, 15, 20, 20, 20, 15]
    previsto_na_parada, realizado = sum(original[:2]), 20
    atraso_proprio = previsto_na_parada - realizado
    novo = [realizado, 0, original[2] + atraso_proprio, *original[3:]]
    assert previsto_na_parada == 25 and atraso_proprio == 5
    assert sum(novo) == 100 and novo == [20, 0, 25, 20, 20, 15]
    valores = [contrato * p / 100 for p in novo]
    assert sum(valores) == contrato
    return [brl(v) for v in valores] + [brl(contrato), brl(contrato * atraso_proprio / 100)]


def _paralisacao() -> list[str]:
    meses = 64 / 30
    mensais = [round(v * meses, 2) for v in (28_500, 14_200, 3_900)]
    hora_parada = 8 * 96.40
    saida, volta = 11_800, 13_400
    total = sum(mensais) + 10 * hora_parada + saida + volta
    equilibrio = (saida + volta) / hora_parada
    assert math.ceil(equilibrio) == 33
    return [
        *map(brl, mensais),
        brl(hora_parada),
        brl(10 * hora_parada),
        brl(saida + volta),
        brl(total),
        f"{num(equilibrio, 1)} dias úteis",
    ]


def _projeto_executivo() -> list[str]:
    pacotes = [
        (date(2026, 4, 6), date(2026, 5, 4), 0),
        (date(2026, 5, 18), date(2026, 5, 25), 10),
        (date(2026, 6, 15), date(2026, 7, 20), 20),
    ]
    impacto = 0
    for necessaria, entrega, folga in pacotes:
        ajustada = necessaria + timedelta(days=impacto)
        impacto += max(0, (entrega - ajustada).days - folga)
    soma = sum((entrega - necessaria).days for necessaria, entrega, _ in pacotes)
    isolados = sum(max(0, (e - n).days - f) for n, e, f in pacotes)
    assert (impacto, soma, isolados) == (28, 70, 43)
    assert (pacotes[2][1] - (pacotes[2][0] + timedelta(days=28))).days == 7
    return [f"{soma} dias", f"{impacto} dias", f"mesmo {isolados}", "de 15/06 para 13/07"] + [
        dia(d) for pacote in pacotes for d in pacote[:2]
    ]


def _interferencia() -> list[str]:
    total, bloqueado, ritmo, liberacao = 1_200, 180, 30, 52
    planejado, livre = total / ritmo, (total - bloqueado) / ritmo
    termino = max(livre, liberacao) + bloqueado / ritmo
    impacto = termino - planejado
    assert (planejado, livre, termino, impacto) == (40, 34, 58, 18)
    assert liberacao - livre == impacto
    return ["1.020 m", "52 − 34", "52 + 6", "dia 58", "58 − 40", "18 dias"]


def _recuperacao() -> list[str]:
    saldo, prazo, equipe, rup = 2_600, 22, 8, 0.80
    atual = equipe * 8 / rup
    necessaria = saldo / prazo
    pessoas = math.ceil(necessaria * rup / 8)
    com_perda = math.ceil(round(necessaria * rup * 1.10 / 8, 6))
    extra = equipe * 10 / rup
    catorze = 14 * 8 / (rup * 1.10)
    assert (round(atual), math.ceil(saldo / atual)) == (80, 33)
    assert (pessoas, com_perda) == (12, 13)
    assert (round(extra), math.ceil(saldo / extra)) == (100, 26)
    assert math.ceil(round(saldo / (13 * 8 / (rup * 1.10)), 6)) == prazo
    assert math.ceil(saldo / catorze) == 21
    semanas = [f"{num(necessaria * d)} m²" for d in (5, 10, 15, 20)]
    return [f"{num(necessaria, 1)} m² por dia", f"{num(catorze, 1)} m² por dia", "12 pedreiros", "13 pedreiros", *semanas]


def _vigencia() -> list[str]:
    assinatura, ordem = date(2026, 3, 2), date(2026, 3, 30)
    fim_vigencia = assinatura + timedelta(days=360)
    fim_obra = ordem + timedelta(days=270)
    novo_fim = fim_obra + timedelta(days=75)
    return [
        *map(dia, (assinatura, ordem, fim_vigencia, fim_obra, novo_fim)),
        f"{(fim_vigencia - fim_obra).days} dias",
        f"{(novo_fim - fim_vigencia).days} dias",
    ]


GUIAS = {
    "pedido-prorrogacao-prazo-antes-vencimento": _justificativa,
    "reprogramacao-cronograma-obra-publica": _apostila,
    "ordem-paralisacao-obra-publica-custos": _paralisacao,
    "atraso-projeto-executivo-obra-publica": _projeto_executivo,
    "interferencia-concessionaria-obra-publica-atraso": _interferencia,
    "plano-recuperacao-obra-atrasada": _recuperacao,
    "prazo-vigencia-prazo-execucao-contrato-obra": _vigencia,
}
# Seguem em noindex: quatro com consolidação proposta e uma que
# depende de aprovação no registro editorial.
RETIDOS = (
    "conteudos/como-provar-atraso-obra-publica",
    "conteudos/frente-de-servico-nao-liberada-obra",
    "conteudos/notificacao-impacto-prazo-custo-obra",
    "conteudos/recuperar-contrato-obra-publica-problematico",
    "lei-14133-obras/atraso-imputavel-administracao",
)
RESIDUO = (
    "disposition: noindex",
    "O que realmente decide este caso",
    "Quer validar este cenário",
    "Plano de ação para não perder posição",
)


def _pagina(slug: str) -> str:
    return (ROOT / "conteudos" / slug / "index.html").read_text(encoding="utf-8")


def _limpo(trecho: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", trecho))).replace("\xa0", " ").strip()


def _corpo(pagina: str) -> str:
    return _limpo(re.search(r"<article\b.*?</article>", pagina, re.S).group(0))


def _grafo(pagina: str) -> dict:
    bruto = re.search(r'<script type="application/ld\+json">(.*?)</script>', pagina, re.S).group(1)
    return {no["@type"]: no for no in json.loads(bruto)["@graph"]}


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_exemplo_refeito_esta_na_pagina(slug):
    texto = _corpo(_pagina(slug))
    faltando = [valor for valor in GUIAS[slug]() if valor not in texto]
    assert not faltando, f"{slug}: números do exemplo fora da página: {faltando}"


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_guia_liberado_tem_cabeca_indexavel_e_uma_intencao(slug):
    pagina = _pagina(slug)
    url = f"https://confenge.com.br/conteudos/{slug}/"
    assert f'<meta content="{ROBOTS}" name="robots"/>' in pagina
    assert "noindex" not in pagina
    assert f'<link href="{url}" rel="canonical"/>' in pagina
    assert len(re.findall(r"<h1[ >]", pagina)) == 1
    titulo = html.unescape(re.search(r"<title>(.*?)</title>", pagina, re.S).group(1))
    descricao = html.unescape(re.search(r'<meta content="([^"]*)" name="description"/>', pagina).group(1))
    assert len(titulo) <= 65, titulo
    assert 140 <= len(descricao) <= 160, descricao
    assert 'class="answer-box"' in pagina and "<table" in pagina
    assert 'id="fontes"' in pagina and "planalto.gov.br" in pagina
    assert 'data-commercial-bridge="1"' in pagina
    assert "/ferramentas/" in _pagina(slug)
    for residuo in RESIDUO:
        assert residuo not in pagina, f"{slug}: resíduo de modelo: {residuo}"


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_dados_estruturados_repetem_o_texto_visivel(slug):
    pagina = _pagina(slug)
    grafo = _grafo(pagina)
    assert grafo["Article"]["headline"] == _limpo(re.search(r"<h1>(.*?)</h1>", pagina, re.S).group(1))
    visiveis = [
        tuple(re.sub(r"\s+([.,;:])", r"\1", _limpo(parte)) for parte in par)
        for par in re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", pagina, re.S)
    ]
    marcadas = [(q["name"], q["acceptedAnswer"]["text"]) for q in grafo["FAQPage"]["mainEntity"]]
    assert visiveis == marcadas and len(visiveis) >= 4


def test_titulos_e_termos_principais_nao_se_repetem_no_lote():
    paginas = [_pagina(slug) for slug in GUIAS]
    termos = [_grafo(p)["Article"]["keywords"][0] for p in paginas]
    titulos = [re.search(r"<title>(.*?)</title>", p).group(1) for p in paginas]
    assert len(set(termos)) == len(set(titulos)) == len(GUIAS)


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_links_internos_existem_e_levam_a_pagina_indexavel(slug):
    artigo = re.search(r"<article\b.*?</article>", _pagina(slug), re.S).group(0)
    for caminho in sorted(set(re.findall(r'href="(/[^"#?]*)', artigo))):
        alvo = ROOT / caminho.strip("/") / "index.html"
        assert alvo.is_file(), caminho
        cabeca = alvo.read_text(encoding="utf-8").split("</head>")[0]
        assert "noindex" not in cabeca, f"{slug} aponta para página em noindex: {caminho}"


@pytest.mark.parametrize("rota", RETIDOS)
def test_paginas_retidas_continuam_em_noindex(rota):
    pagina = (ROOT / rota / "index.html").read_text(encoding="utf-8")
    assert 'content="noindex,follow"' in pagina, rota


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_valores_do_exemplo_nao_viram_preco_de_oferta(slug):
    from scripts.site.inbound_gates import _displays_price, _main_html

    assert not _displays_price(_main_html(_pagina(slug))), slug


def test_exemplo_do_texto_preparado_para_aprovacao():
    registro = (ROOT / "docs/campaigns/2026-12-21-reescrita-noindex-lote-c.md").read_text(encoding="utf-8")
    execucao, vigencia, inicio, fim, folga = 150, 180, 40, 85, 10
    espera = fim - inicio
    impacto = espera - folga
    novo = execucao + impacto
    assert espera <= 90
    for trecho in (
        f"{espera} dias. A atividade tinha {folga} dias de folga, e o impacto é de {impacto} dias",
        f"de {execucao} para {novo} dias e ultrapassa a vigência original em {novo - vigencia} dias",
    ):
        assert trecho in registro
