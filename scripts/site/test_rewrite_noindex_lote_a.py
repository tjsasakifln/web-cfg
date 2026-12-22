"""Lote A da reescrita dos artigos noindex (reequilíbrio, custos e riscos), 2026-12-21.

Refaz cada conta dos exemplos a partir dos dados de entrada e confere que o
resultado está na página. Os registros de descoberta (hub, sitemap, disposição)
são da integração dos quatro lotes e não são cobrados aqui.
Registro: docs/campaigns/2026-12-21-reescrita-noindex-lote-a.md
"""
from __future__ import annotations

import html
import json
import re
from datetime import date, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
ROBOTS = "index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1"


def num(value: float, places: int = 2) -> str:
    return f"{value:,.{places}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def brl(value: float) -> str:
    sinal = "−" if round(value, 2) < 0 else ""
    return f"{sinal}R$ {num(abs(value))}"


def pct(value: float) -> str:
    return num(value * 100) + "%"


def dia(value: date) -> str:
    return value.strftime("%d/%m/%Y")


def _pedido() -> list[str]:
    reajuste = 1.06
    aco = (9.10 - 6.80 * reajuste) * 120_000
    concreto = (498.00 - 480.00 * reajuste) * 2_400
    chapa = (37.10 - 38.00 * reajuste) * 9_000
    liquido = aco + concreto + chapa
    so_notas = (9.10 - 6.80) * 120_000
    return [brl(aco), brl(concreto), brl(chapa), brl(liquido), brl(so_notas), brl(so_notas - liquido)]


def _imprevisao() -> list[str]:
    proposta, metros, saldo = 92.00, 8_500, 6_400_000.00
    lucro = saldo * 0.07
    reajustado = proposta * 1.06
    esperado = [brl(reajustado), brl(lucro)]
    for alta in (0.12, 0.47):
        preco = proposta * (1 + alta)
        efeito = (preco - reajustado) * metros
        esperado += [brl(preco), brl(preco - reajustado), brl(efeito), pct(efeito / saldo), pct(efeito / lucro)]
    assert 0.12 < 0.14 and 0.47 > 3 * 0.14
    return esperado


def _fato_administracao() -> list[str]:
    limite, decisao = date(2027, 5, 5), date(2027, 6, 24)
    dias = (decisao - limite).days
    equipe = 46_500 / 30 * dias
    equipamento = 2 * 420 * dias
    saldo = 2_400_000.00
    liquida = saldo * (1 - 0.03)
    novo = liquida / (1 - 0.05)
    return [
        f"{dias} dias", f"{(decisao - date(2027, 6, 5)).days} dias",
        brl(equipe), brl(equipamento), brl(equipe + equipamento),
        brl(saldo * 0.02), brl(liquida), brl(novo), brl(novo - saldo),
    ]


def _administracao_local() -> list[str]:
    custo_direto = 5_000_000.00
    item = custo_direto * 0.0623
    mensal = 0.5 * 16_000 + 7_800 + 4_200 + 1_800
    return [
        brl(custo_direto * 0.0349), brl(custo_direto * 0.0887), brl(item), brl(item / 12),
        brl(item * 0.08), brl(item * 0.02), brl(mensal), brl(mensal * 4), brl(item / 12 * 4),
    ]


def _prazo() -> list[str]:
    antes, medido, saldo, diferenca = 150, 310, 540, 640.00
    total = antes + medido + saldo
    assert total == 1_000
    return [
        brl(medido * diferenca), brl(saldo * diferenca), brl((medido + saldo) * diferenca),
        brl(total * diferenca), brl(antes * diferenca),
    ]


FERIADOS = {date(2027, 4, 21)}  # Tiradentes, quarta-feira


def _util(value: date) -> bool:
    return value.weekday() < 5 and value not in FERIADOS


def _dias_uteis(inicio: date, quantidade: int, passo: int) -> list[date]:
    """Dias úteis contados com exclusão do dia de início (Lei 14.133, art. 183)."""
    dias, atual = [], inicio
    while len(dias) < quantidade:
        atual += timedelta(days=passo)
        if _util(atual):
            dias.append(atual)
    return dias


def _negado() -> list[str]:
    pedido, reajuste, quedas, anteriores = 412_000.00, 96_500.00, 41_300.00, 58_200.00
    revisto = pedido - reajuste - quedas - anteriores
    ciencia = date(2027, 4, 15)
    assert ciencia.weekday() == 3
    curto = _dias_uteis(ciencia, 3, 1)
    comeco = _dias_uteis(ciencia, 1, 1)[0]
    longo = _dias_uteis(comeco, 3, 1)
    assert comeco == date(2027, 4, 16)
    assert [d.day for d in curto] == [16, 19, 20] and [d.day for d in longo] == [19, 20, 22]
    return [brl(pedido), brl(-reajuste), brl(-quedas), brl(-anteriores), brl(revisto), pct(revisto / pedido), dia(curto[-1]), dia(longo[-1])]


def _curva_abc() -> list[str]:
    insumos = {
        "concreto": (1_800, 520.00, 546.00),
        "aco": (140_000, 6.50, 8.84),
        "esquadrias": (620, 780.00, 811.20),
        "blocos": (95_000, 3.20, 3.04),
        "cabos": (18_000, 14.00, 18.90),
        "tinta": (4_500, 22.00, 22.66),
    }
    antes = {k: q * a for k, (q, a, _) in insumos.items()}
    depois = {k: q * b for k, (q, _, b) in insumos.items()}
    total_antes, total_depois = sum(antes.values()), sum(depois.values())
    liquido = total_depois - total_antes * 1.05
    esperado = [brl(total_antes), brl(total_depois), brl(liquido), pct(liquido / 7_200_000)]
    acumulado = 0.0
    ordem_antes = sorted(antes, key=antes.get, reverse=True)
    for posicao, nome in enumerate(sorted(depois, key=depois.get, reverse=True), 1):
        acumulado += depois[nome]
        esperado += [
            brl(antes[nome]), brl(depois[nome]), brl(depois[nome] - antes[nome] * 1.05),
            f"{ordem_antes.index(nome) + 1}º ({pct(antes[nome] / total_antes)})",
            f"{posicao}º ({pct(depois[nome] / total_depois)})", pct(acumulado / total_depois),
        ]
    assert ordem_antes[1] == "aco" and max(depois, key=depois.get) == "aco"
    ganho = {k: depois[k] - antes[k] * 1.05 for k in insumos}
    assert ganho["aco"] > 3 * ganho["cabos"] and abs(ganho["concreto"]) < 0.005
    assert all(ganho[k] < 0 for k in ("esquadrias", "blocos", "tinta"))
    return esperado + [brl(sum(depois[k] - antes[k] for k in ("aco", "cabos")))]


def _impugnacao() -> list[str]:
    diferenca = 1_250 - 980
    custo = diferenca * 612.40
    abertura = date(2027, 4, 26)
    assert abertura.weekday() == 0
    ultimo = _dias_uteis(abertura, 3, -1)[-1]
    vespera = _dias_uteis(abertura, 1, -1)[0]
    # A resposta venceria em 26/04 e fica limitada ao último dia útil anterior.
    assert min(_dias_uteis(ultimo, 3, 1)[-1], vespera) == date(2027, 4, 23)
    return [f"{diferenca} m³", pct(diferenca / 1_250), brl(custo), pct(custo / 4_850_000), dia(ultimo)]


GUIAS = {
    "documentos-reequilibrio-obra-publica": (_pedido, "pedido de reequilíbrio"),
    "evento-previsivel-consequencias-incalculaveis-reequilibrio": (_imprevisao, "teoria da imprevisão em contratos administrativos"),
    "demora-decisao-administracao-contrato-obra": (_fato_administracao, "fato da administração e fato do príncipe"),
    "administracao-local-prolongada-obra-publica": (_administracao_local, "administração local de obra"),
    "reequilibrio-antes-da-prorrogacao-contrato": (_prazo, "prazo para pedir reequilíbrio"),
    "pedido-de-reequilibrio-negado": (_negado, "pedido de reequilíbrio negado"),
    "curva-abc-reequilibrio-contrato": (_curva_abc, "curva abc no reequilíbrio"),
    "clausula-matriz-risco-abusiva-edital": (_impugnacao, "impugnação ao edital"),
}
# Seguem noindex até a decisão de consolidar, de manter ou de destravar.
RETIDOS = (
    "notas-fiscais-reequilibrio-contrato",
    "prova-custos-adicionais-obra-publica",
    "aumento-material-reequilibrio-contrato-publico",
    "reequilibrio-empreitada-preco-global",
    "reequilibrio-apos-fim-do-contrato",
    "aceleracao-obra-publica-custo-adicional",
    "custos-indiretos-atraso-administracao-obra",
    "jogo-de-planilha-aditivo-obra-publica",
)
RESIDUO = (
    "Pergunta que este guia resolve", "Leitura crítica (red team)",
    "Achado → causa → consequência", "disposition: noindex", "—", "–",
)


def _pagina(slug: str) -> str:
    return (ROOT / "conteudos" / slug / "index.html").read_text(encoding="utf-8")


def _main(pagina: str) -> str:
    return re.search(r"<main\b.*?</main>", pagina, re.S).group(0)


def _texto(fragmento: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragmento))).strip()


def _plano(fragmento: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", fragmento)).strip()


def _grafo(pagina: str) -> dict[str, dict]:
    bruto = re.search(r'<script type="application/ld\+json">(.*?)</script>', pagina, re.S).group(1)
    return {no["@type"]: no for no in json.loads(bruto)["@graph"]}


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_exemplo_refeito_esta_na_pagina(slug):
    texto = _texto(_main(_pagina(slug)))
    assert re.search(r"hipotétic|inventad", texto), slug
    for valor in GUIAS[slug][0]():
        # Fronteira numérica: "4,45%" não pode ser achado dentro de "14,45%".
        assert re.search(rf"(?<![\d.,]){re.escape(valor)}(?!\d)", texto), f"{slug}: {valor} não está na página"


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_guia_tem_cabeca_indexavel_e_uma_intencao(slug):
    pagina = _pagina(slug)
    url = f"https://confenge.com.br/conteudos/{slug}/"
    assert f'<meta content="{ROBOTS}" name="robots"/>' in pagina and "noindex" not in pagina
    assert pagina.count('rel="canonical"') == 1 and f'<link href="{url}" rel="canonical"/>' in pagina
    assert len(re.findall(r"<h1[ >]", pagina)) == 1
    titulo = html.unescape(re.search(r"<title>(.*?)</title>", pagina, re.S).group(1))
    descricao = html.unescape(re.search(r'<meta content="([^"]*)" name="description"/>', pagina).group(1))
    assert len(titulo) <= 65 and titulo.endswith(" | CONFENGE"), titulo
    assert 140 <= len(descricao) <= 160, len(descricao)
    assert f'<meta content="{titulo}" property="og:title"/>' in pagina
    assert f'<meta content="{descricao}" property="og:description"/>' in pagina
    h1 = _plano(re.search(r"<h1>(.*?)</h1>", pagina, re.S).group(1))
    termo = GUIAS[slug][1]
    assert termo in h1.lower() or termo in titulo.lower(), termo
    assert 'class="answer-box"' in pagina and "<table" in pagina
    assert 'id="fontes"' in pagina and "planalto.gov.br" in pagina
    assert 'data-commercial-bridge="1"' in pagina and "/ferramentas/" in _main(pagina)
    for residuo in RESIDUO:
        assert residuo not in _main(pagina), f"{slug}: {residuo}"


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_dados_estruturados_dizem_o_mesmo_que_a_pagina(slug):
    from scripts.site.sync_article_word_counts import sync_word_count

    pagina = _pagina(slug)
    grafo = _grafo(pagina)
    h1 = _plano(re.search(r"<h1>(.*?)</h1>", pagina, re.S).group(1))
    assert grafo["Article"]["headline"] == h1
    assert grafo["Article"]["dateModified"] == "2026-12-21"
    visiveis = [
        (_plano(p), _plano(r))
        for p, r in re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", pagina, re.S)
    ]
    marcadas = [(q["name"], q["acceptedAnswer"]["text"]) for q in grafo["FAQPage"]["mainEntity"]]
    assert visiveis and visiveis == marcadas
    fontes = re.search(r'id="fontes">.*?</section>', pagina, re.S).group(0)
    assert grafo["Article"]["citation"] == re.findall(r'<li><a href="([^"]+)"', fontes)
    assert sync_word_count(pagina) == pagina, "wordCount fora de sincronia"


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_ligacoes_internas_existem_e_nao_levam_a_pagina_retida(slug):
    principal = _main(_pagina(slug))
    ids = set(re.findall(r'\bid="([^"]+)"', principal))
    for ancora in re.findall(r'href="#([^"]+)"', re.sub(r"<use\b[^>]*>", "", principal)):
        assert ancora in ids, ancora
    for caminho in set(re.findall(r'href="(/[^"#?]*)', principal)):
        alvo = ROOT / caminho.strip("/")
        assert (alvo / "index.html" if caminho.endswith("/") else alvo).exists(), caminho
        assert not any(retido in caminho for retido in RETIDOS), caminho


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_valores_do_exemplo_nao_viram_preco_de_oferta(slug):
    from scripts.site.inbound_gates import _displays_price, _main_html

    assert not _displays_price(_main_html(_pagina(slug))), slug


@pytest.mark.parametrize("slug", RETIDOS)
def test_pagina_retida_segue_noindex(slug):
    assert 'content="noindex,follow"' in _pagina(slug), slug


def test_intencoes_nao_se_repetem():
    paginas = {slug: _pagina(slug) for slug in GUIAS}
    titulos = {re.search(r"<title>(.*?)</title>", p, re.S).group(1) for p in paginas.values()}
    assert len(titulos) == len(GUIAS)
    todos = [
        re.search(r"<title>(.*?)</title>", f.read_text(encoding="utf-8"), re.S).group(1)
        for f in (ROOT / "conteudos").glob("*/index.html")
        if f.parent.name not in GUIAS
    ]
    assert not titulos & set(todos)
