"""Lote B da liberação do noindex (aditivos, medição e prova documental), 2026-12-21.

Refaz as contas dos exemplos a partir dos dados de entrada e confere que o
resultado impresso é o mesmo. Também confere cabeça, estrutura, links internos
e o estado das páginas que este lote não libera.
Registro: docs/campaigns/2026-12-21-reescrita-noindex-lote-b.md
"""
from __future__ import annotations

import html
import json
import re
import sys
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal as D
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

ROBOTS = "index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1"


def _q(value, places: int = 2) -> D:
    return D(value).quantize(D(1).scaleb(-places), rounding=ROUND_HALF_UP)


def num(value, places: int = 2) -> str:
    return f"{_q(value, places):,}".replace(",", "X").replace(".", ",").replace("X", ".")


def brl(value) -> str:
    return f"R$ {num(value)}"


def pct(value) -> str:
    return f"{num(D(value) * 100)}%"


def dia(value: date) -> str:
    return value.strftime("%d/%m/%Y")


def mais_um_mes(value: date) -> date:
    ano, mes = (value.year + 1, 1) if value.month == 12 else (value.year, value.month + 1)
    return date(ano, mes, value.day)


def _supressao() -> list[str]:
    base = D(2_400_000)
    acrescimos = [D(0), D(480_000), D(180_000)]
    supressoes = [D(240_000), D(0), D(120_000)]
    limite = base * D("0.25")
    ac, su = sum(acrescimos), sum(supressoes)
    assert ac > limite > su
    assert (ac - su) / base < D("0.25")  # o saldo líquido esconderia o excesso
    material = _q(D(320) * D("142.50"))
    corrigido = _q(material * D("1.0310"))
    return [
        brl(limite), brl(ac), brl(su), pct(ac / base), pct(su / base),
        f"Acima do limite em {brl(ac - limite)}", brl(ac - su), pct((ac - su) / base),
        brl(base + ac - su), f"restavam {brl(limite - sum(acrescimos[:2]))}",
        brl(material), brl(corrigido), brl(corrigido + D(3_850)),
    ]


def _justificativa() -> list[str]:
    contrato, orcamento, referencia, volume = D(2_816_000), D(3_200_000), D("186.40"), D(140) * 5 * D("0.60")
    relacao = contrato / orcamento
    preco = _q(referencia * relacao)
    rachao, escavacao = _q(volume * preco), _q(volume * D("24.80"))
    total = rachao + escavacao
    assert volume == 420 and relacao == D("0.88")
    return [
        f"{num(volume, 0)} m³", f"{brl(preco)} por m³", brl(rachao), brl(escavacao), brl(total),
        pct(total / contrato), brl((referencia - preco) * volume),
    ]


def _sem_termo() -> list[str]:
    preco, alegado, provado = D(118), D(260), D(214)
    custo = D(10_486) + D(6_634) + D(3_210)
    return [
        brl(alegado * preco), brl(provado * preco), brl((alegado - provado) * preco),
        f"{num(alegado - provado, 0)} m × {brl(preco)}", brl(custo), brl(provado * preco - custo),
    ]


def _erro_projeto() -> list[str]:
    planilha, projeto, preco, contrato = D(1_850), D(2_146), D("92.50"), D(4_100_000)
    diferenca = projeto - planilha
    acima = projeto - planilha * D("1.05")
    return [
        f"{num(diferenca, 0)} m²", pct(diferenca / planilha), brl(diferenca * preco),
        pct(diferenca * preco / contrato), f"{num(acima)} m²", brl(acima * preco), brl(contrato / 10),
    ]


def _metodo() -> list[str]:
    extensao = D(180)
    area = extensao * D("3.60") * 2
    dias_antes, dias_depois = extensao / 12, extensao / 6
    antes = area * D("38.50")
    contencao, rebaixamento = area * D(121), dias_depois * D(960)
    return [
        f"{num(area, 0)} m²", brl(antes), brl(contencao), brl(rebaixamento), brl(contencao + rebaixamento),
        f"{num(dias_antes, 0)} dias", f"{num(dias_depois, 0)} dias", brl(contencao + rebaixamento - antes),
    ]


def _mudancas() -> list[str]:
    contrato = D(1_960_000)
    assinado, exposto, aguardando, supressao = D(84_200), D(36_750), D(22_900), D(18_400)
    acrescimos = assinado + exposto + aguardando
    return [
        num(acrescimos, 0), pct(acrescimos / contrato), pct(supressao / contrato), brl(acrescimos - supressao),
        f"Formalizar até {dia(mais_um_mes(date(2026, 11, 4)))}",
    ]


def _ordem_servico() -> list[str]:
    inicio = date(2026, 1, 12)
    termino = inicio + timedelta(days=150)
    suspensao = (date(2026, 3, 19) - date(2026, 3, 2)).days + 1
    return [dia(termino), f"{suspensao} dias", dia(termino + timedelta(days=suspensao))]


def _fiscal() -> list[str]:
    decisao = mais_um_mes(date(2026, 2, 9))
    return [brl(4_850), brl(3 * 4_850), dia(decisao), dia(mais_um_mes(decisao))]


def _pleito() -> list[str]:
    area = {date(2026, 3, 5) + timedelta(days=i) for i in range(20)}
    projeto = {date(2026, 3, 17) + timedelta(days=i) for i in range(15)}
    assert max(area) == date(2026, 3, 24) and max(projeto) == date(2026, 3, 31)
    diaria = D(2_150)
    escavadeira = 20 * 8 * D("64.80")
    uniao, soma = len(area | projeto), len(area) + len(projeto)
    return [
        f"{len(area & projeto)} dias", f"{uniao} dias", brl(uniao * diaria), brl(escavadeira),
        brl(uniao * diaria + escavadeira), brl(soma * diaria), brl((soma - uniao) * diaria),
    ]


def _boletim() -> list[str]:
    itens = [
        (D(3_200), D(1_900), D(640), D("18.60")),
        (D(850), D(280), D(165), D("312.40")),
        (D(2_400), D(1_050), D(480), D("27.90")),
        (D(14), D(5), D(3), D(4_860)),
    ]
    saida: list[str] = []
    for contratada, anterior, periodo, preco in itens:
        acumulada = anterior + periodo
        saida += [
            " ".join(num(v, 0) for v in (contratada, anterior, periodo, acumulada, contratada - acumulada)),
            f"{brl(preco)} {brl(periodo * preco)} {brl(acumulada * preco)}",
        ]
    contrato = sum(c * p for c, _, _, p in itens)
    mes = sum(q * p for _, _, q, p in itens)
    acumulado = sum((a + q) * p for _, a, q, p in itens)
    contestado = 12 * D("312.40")
    return saida + [
        brl(contrato), brl(mes), brl(acumulado), pct(acumulado / contrato), brl(contrato - acumulado),
        brl(contestado), brl(mes - contestado), f"cerca de {num(165 * D('1.30') * D('2.98'), 0)} m³",
    ]


GUIAS = {
    "compensacao-acrescimo-supressao-aditivo": _supressao,
    "servico-nao-previsto-na-planilha-obra-publica": _justificativa,
    "servico-executado-sem-termo-aditivo": _sem_termo,
    "erro-de-projeto-gera-aditivo-obra-publica": _erro_projeto,
    "mudanca-metodo-construtivo-obra-publica-aditivo": _metodo,
    "controle-mudancas-obra-publica": _mudancas,
    "ata-reuniao-ordem-servico-obra-publica": _ordem_servico,
    "comunicacao-fiscal-contrato-obra-publica": _fiscal,
    "pleito-tecnico-obra-publica": _pleito,
    "auditoria-contrato-obra-publica-mensal": _boletim,
}

# Termo principal de cada página: um por página, sem repetição no lote.
TERMOS = {
    "compensacao-acrescimo-supressao-aditivo": "supressão contratual",
    "servico-nao-previsto-na-planilha-obra-publica": "justificativa técnica de aditivo de obra",
    "servico-executado-sem-termo-aditivo": "serviço executado sem termo aditivo",
    "erro-de-projeto-gera-aditivo-obra-publica": "erro de projeto",
    "mudanca-metodo-construtivo-obra-publica-aditivo": "método construtivo",
    "controle-mudancas-obra-publica": "controle de mudanças em projetos",
    "ata-reuniao-ordem-servico-obra-publica": "ordem de serviço de obra",
    "comunicacao-fiscal-contrato-obra-publica": "fiscal de contrato",
    "pleito-tecnico-obra-publica": "pleito contratual de obra",
    "auditoria-contrato-obra-publica-mensal": "boletim de medição de obra pública",
}

# Propostas de consolidação, páginas travadas e páginas de lei à espera de
# aprovação editorial: nenhuma delas é liberada por este lote.
NAO_LIBERADOS = (
    "conteudos/preco-de-item-novo-aditivo-obra-publica",
    "conteudos/quantitativo-insuficiente-planilha-obra-publica",
    "conteudos/servico-executado-sem-projeto-aprovado",
    "conteudos/indenizacao-servico-extracontratual-obra-publica",
    "conteudos/parcela-incontroversa-medicao-contrato-publico",
    "conteudos/erros-comunicacao-contrato-publico-construtora",
    "conteudos/divergencia-diario-obra-fiscalizacao",
    "conteudos/registro-contemporaneo-pleito-obra",
    "conteudos/cronologia-contrato-obra-publica",
    "conteudos/aditivo-qualitativo-quantitativo",
    "conteudos/glosa-de-medicao-obra-publica",
    "conteudos/medicao-de-obra-publica-rejeitada",
    "lei-14133-obras/art-124-alteracao-contratual-obra",
    "lei-14133-obras/parcela-incontroversa-medicao-pagamento",
)

RESIDUO = (
    "Pergunta que este guia resolve",
    "Leitura crítica (red team)",
    "Achado → causa → consequência",
    "disposition: noindex",
)


def _pagina(slug: str) -> str:
    return (ROOT / "conteudos" / slug / "index.html").read_text(encoding="utf-8")


def _texto(pagina: str) -> str:
    corpo = pagina[pagina.index("<main") : pagina.index("</main>")]
    corpo = re.sub(r"<script.*?</script>", " ", corpo, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", corpo))).replace("\xa0", " ")


def _grafo(pagina: str) -> dict[str, dict]:
    bloco = re.search(r'<script type="application/ld\+json">(.*?)</script>', pagina, re.S).group(1)
    return {item["@type"]: item for item in json.loads(bloco)["@graph"]}


def _robots(pagina: str) -> str:
    meta = re.search(r'<meta[^>]*name="robots"[^>]*>', pagina).group(0)
    return re.search(r'content="([^"]*)"', meta).group(1)


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_exemplo_refeito_esta_na_pagina(slug):
    texto = _texto(_pagina(slug))
    faltando = [valor for valor in GUIAS[slug]() if valor not in texto]
    assert not faltando, f"{slug}: números do exemplo fora da página: {faltando}"


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_guia_tem_cabeca_indexavel_e_uma_intencao(slug):
    pagina = _pagina(slug)
    url = f"https://confenge.com.br/conteudos/{slug}/"
    assert _robots(pagina) == ROBOTS
    canonicos = re.findall(r'<link[^>]*rel="canonical"[^>]*>', pagina)
    assert len(canonicos) == 1 and f'href="{url}"' in canonicos[0]
    h1 = re.findall(r"<h1[^>]*>(.*?)</h1>", pagina, re.S)
    assert len(h1) == 1
    titulo = html.unescape(re.search(r"<title>(.*?)</title>", pagina, re.S).group(1))
    descricao = html.unescape(re.search(r'<meta content="([^"]*)" name="description"/>', pagina).group(1))
    assert len(titulo) <= 65, titulo
    assert 140 <= len(descricao) <= 160, (len(descricao), descricao)
    termo = TERMOS[slug]
    assert html.unescape(h1[0]).lower().startswith(termo) or termo in html.unescape(h1[0]).lower()
    assert titulo.lower().startswith(termo.split(" de obra")[0]), titulo
    for marca in ('class="answer-box"', "<table", 'id="fontes"', "planalto.gov.br", 'data-commercial-bridge="1"', "/ferramentas/"):
        assert marca in pagina, f"{slug}: falta {marca}"
    for residuo in RESIDUO:
        assert residuo not in pagina, f"{slug}: resíduo de modelo: {residuo}"


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_dados_estruturados_dizem_o_mesmo_que_a_pagina(slug):
    from scripts.site.public_copy_scope import visible_text

    pagina = _pagina(slug)
    grafo = _grafo(pagina)
    artigo = grafo["Article"]
    assert artigo["headline"] == html.unescape(re.search(r"<h1[^>]*>(.*?)</h1>", pagina, re.S).group(1))
    assert artigo["dateModified"] == "2026-12-21"
    corpo = re.search(r"<article\b.*?</article>", pagina, re.S).group(0)
    assert artigo["wordCount"] == len(visible_text(corpo).split())
    visiveis = [
        (html.unescape(p), html.unescape(re.sub(r"<[^>]+>", "", r)))
        for p, r in re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", pagina, re.S)
    ]
    marcadas = [(q["name"], q["acceptedAnswer"]["text"]) for q in grafo["FAQPage"]["mainEntity"]]
    assert visiveis and visiveis == marcadas


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_links_internos_existem_e_nao_levam_a_noindex(slug):
    pagina = _pagina(slug)
    corpo = pagina[pagina.index("<main") : pagina.index("</main>")]
    ancoras = set(re.findall(r'\bid="([^"]+)"', pagina))
    for destino in re.findall(r'href="([^"]+)"', corpo):
        if destino.startswith("#"):
            assert destino[1:] in ancoras, f"{slug}: âncora {destino}"
            continue
        if not destino.startswith("/"):
            continue
        caminho, _, fragmento = destino.partition("#")
        arquivo = ROOT / caminho.strip("/") / "index.html"
        assert arquivo.is_file(), f"{slug}: {destino}"
        alvo = arquivo.read_text(encoding="utf-8")
        assert "noindex" not in _robots(alvo), f"{slug}: link para noindex {destino}"
        assert not fragmento or f'id="{fragmento}"' in alvo, f"{slug}: {destino}"


@pytest.mark.parametrize("caminho", NAO_LIBERADOS)
def test_paginas_nao_liberadas_continuam_noindex(caminho):
    pagina = (ROOT / caminho / "index.html").read_text(encoding="utf-8")
    assert "noindex" in _robots(pagina), caminho


def test_um_termo_principal_por_pagina():
    assert set(TERMOS) == set(GUIAS)
    assert len(set(TERMOS.values())) == len(TERMOS)


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_valores_do_exemplo_nao_viram_preco_de_oferta(slug):
    """Os valores são de exemplo; o gate de conversão não pode lê-los como preço da CONFENGE."""
    from scripts.site.inbound_gates import _displays_price, _main_html

    assert not _displays_price(_main_html(_pagina(slug))), slug


def test_anexo_das_paginas_de_lei_fecha_as_contas():
    """O texto proposto para as duas páginas de lei fica no registro, sem alterar as páginas."""
    registro = (ROOT / "docs/campaigns/2026-12-21-reescrita-noindex-lote-b.md").read_text(encoding="utf-8")
    anexo = registro[registro.index("## Anexo: textos propostos") :]

    contrato = D(1_800_000)
    supressao = 640 * D("78.00")
    unitario = D("131.00") * D("0.90")
    acrescimo = 640 * unitario
    medicao = D(386_400)
    revestimento, aterro = 48 * D("112.50"), 35 * D("214.00")
    discussao = revestimento + aterro
    livre = medicao - discussao
    for esperado in (
        f"{brl(supressao)}, ou {pct(supressao / contrato)}",
        brl(unitario),
        f"{brl(acrescimo)}, ou {pct(acrescimo / contrato)}",
        f"| {brl(acrescimo - supressao)} |",
        f"| {brl(revestimento)} |",
        f"| {brl(aterro)} |",
        f"| {brl(discussao)} |",
        f"{brl(livre)}, ou {pct(livre / medicao)} da medição",
        f"liberação de {brl(livre)}",
    ):
        assert esperado in anexo, esperado

    titulos = re.findall(r"\*\*Título:\*\* `(.+?)`", anexo)
    descricoes = re.findall(r"\*\*Descrição:\*\* `(.+?)`", anexo)
    assert len(titulos) == len(descricoes) == 2
    assert all(len(f"{t} | CONFENGE") <= 65 for t in titulos), [len(t) for t in titulos]
    assert all(140 <= len(d) <= 160 for d in descricoes), [len(d) for d in descricoes]
