"""Lote 1 da liberação do noindex (orçamento e medições), 2026-12-05.

Refaz a conta do exemplo de cada guia reescrito e confere que os números,
o estado de indexação e os registros de descoberta dizem a mesma coisa.
Registro: docs/campaigns/2026-12-05-reescrita-noindex-lote1.md
"""
from __future__ import annotations

import html
import json
import re
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
ROBOTS = "index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1"


def brl(value: float) -> str:
    text = f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {text}"


def num(value: float, places: int = 2) -> str:
    return f"{value:,.{places}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _juros() -> list[str]:
    parcela = 248_000.00
    dias = (date(2026, 6, 8) - date(2026, 3, 10)).days
    encargos = (6.0 / 100) / 365 * dias * parcela
    correcao = parcela * (1262.50 / 1250.00 - 1)
    assert dias == 90
    return [brl(parcela), brl(encargos), brl(correcao), brl(encargos + correcao)]


def _certidao() -> list[str]:
    nota, multa, dias = 186_500.00, 4_200.00, 45
    return [brl(nota), brl(multa), brl(nota - multa), brl(nota * 0.06 * dias / 365)]


def _criterio() -> list[str]:
    bruta = 12.00 * 2.80
    porta, janela, limite = 0.90 * 2.10, 2.00 * 1.20, 2.00
    contrato = bruta - max(0, porta - limite) - max(0, janela - limite)
    fiscal = bruta - porta - janela
    diferenca = round(contrato - fiscal, 2)
    total = diferenca * 85
    return [
        f"{num(bruta)} m²",
        f"{num(contrato)} m²",
        f"{num(fiscal)} m²",
        f"{num(diferenca)} m²",
        f"{num(total)} m²",
        brl(total * 96.50),
    ]


def _unitario() -> list[str]:
    itens = {
        "escavacao": (4_000, 30.00, 25.00),
        "tubo": (1_500, 200.00, 170.00),
        "reaterro": (3_500, 40.00, 46.00),
        "pavimentacao": (2_000, 150.00, 141.50),
    }
    aditivo = {"reaterro": 1_200, "tubo": -300}
    ref = sum(q * r for q, r, _ in itens.values())
    prop = sum(q * p for q, _, p in itens.values())
    ref2 = sum((q + aditivo.get(k, 0)) * r for k, (q, r, _) in itens.items())
    prop2 = sum((q + aditivo.get(k, 0)) * p for k, (q, _, p) in itens.items())
    desconto = 1 - prop / ref
    teto = ref2 * (1 - desconto)
    return [
        brl(ref),
        brl(prop),
        f"{num(desconto * 100)}%",
        brl(ref2),
        brl(prop2),
        f"{num((1 - prop2 / ref2) * 100)}%",
        brl(teto),
        brl(prop2 - teto),
    ]


def _produtividade() -> list[str]:
    c_ped, c_serv, h_ped, h_serv, qtd = 0.62, 0.31, 28.40, 21.10, 2_400
    mao_de_obra = round(c_ped * h_ped + c_serv * h_serv, 2)
    rup = round(406 / 520, 2)
    c_serv2 = round(c_serv * rup / c_ped, 2)
    mao_de_obra2 = round(rup * h_ped + c_serv2 * h_serv, 2)
    return [
        brl(mao_de_obra),
        num(1 / c_ped),
        num(c_ped * qtd, 0),
        num(c_ped * qtd / 32, 1),
        num(rup),
        brl(mao_de_obra2),
        brl((mao_de_obra2 - mao_de_obra) * qtd),
        num(rup * qtd / 32, 1),
    ]


GUIAS = {
    "juros-atraso-pagamento-contrato-administrativo": _juros,
    "pagamento-contrato-publico-certidao-vencida": _certidao,
    "criterio-de-medicao-nao-previsto-contrato": _criterio,
    "preco-unitario-acima-referencia-proposta-global": _unitario,
    "produtividade-sinapi-obra-publica": _produtividade,
}

# Estas origens continuam fora do índice. As duas de orçamento agora são
# fontes de 301; o gate de migração confere seus destinos separadamente.
RETIDOS = (
    "proposta-inexequivel-obra-publica-lei-14133",
    "desagio-licitacao-obra-publica",
    "glosa-de-medicao-obra-publica",
    "medicao-de-obra-publica-rejeitada",
    "parcela-incontroversa-medicao-contrato-publico",
    "servico-executado-sem-projeto-aprovado",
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


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_exemplo_refeito_esta_na_pagina(slug):
    texto = _texto(_pagina(slug))
    faltando = [valor for valor in GUIAS[slug]() if valor not in texto]
    assert not faltando, f"{slug}: números do exemplo fora da página: {faltando}"


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_guia_liberado_tem_cabeca_indexavel_e_uma_intencao(slug):
    pagina = _pagina(slug)
    url = f"https://confenge.com.br/conteudos/{slug}/"
    assert f'<meta content="{ROBOTS}" name="robots"/>' in pagina
    assert f'<link href="{url}" rel="canonical"/>' in pagina or f'rel="canonical" href="{url}"' in pagina
    assert len(re.findall(r"<h1[ >]", pagina)) == 1
    titulo = html.unescape(re.search(r"<title>(.*?)</title>", pagina, re.S).group(1))
    descricao = html.unescape(re.search(r'<meta content="([^"]*)" name="description"/>', pagina).group(1))
    assert len(titulo) <= 60, titulo
    assert len(descricao) <= 160, descricao
    assert 'class="answer-box"' in pagina and "<table" in pagina
    assert 'id="fontes"' in pagina and "planalto.gov.br" in pagina
    assert 'data-commercial-bridge="1"' in pagina
    assert "/ferramentas/" in pagina
    for residuo in RESIDUO:
        assert residuo not in pagina, f"{slug}: resíduo de modelo: {residuo}"


def test_registros_de_descoberta_concordam_com_o_estado_das_paginas():
    hub = (ROOT / "conteudos" / "index.html").read_text(encoding="utf-8")
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    disposicao = {
        item["slug"]: item["disposition"]
        for item in json.loads(
            (ROOT / "seo" / "content-disposition-2026-08-02.json").read_text(encoding="utf-8")
        )["items"]
    }
    for slug in GUIAS:
        caminho = f"/conteudos/{slug}/"
        assert f'href="{caminho}"' in hub, slug
        assert f"<loc>https://confenge.com.br{caminho}</loc>" in sitemap, slug
        assert disposicao[slug] == "manter", slug
    for slug in RETIDOS:
        caminho = f"/conteudos/{slug}/"
        assert 'content="noindex,follow"' in _pagina(slug), slug
        assert f'href="{caminho}"' not in hub, slug
        assert f"<loc>https://confenge.com.br{caminho}</loc>" not in sitemap, slug
        assert disposicao[slug] != "manter", slug


@pytest.mark.parametrize("slug", sorted(GUIAS))
def test_valores_do_exemplo_nao_viram_preco_de_oferta(slug):
    """Os valores são de exemplo; o gate de conversão não pode lê-los como preço da CONFENGE."""
    from scripts.site.inbound_gates import _displays_price, _main_html

    assert not _displays_price(_main_html(_pagina(slug))), slug
