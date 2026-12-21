"""Links relacionados entre guias, a partir de um mapa destino → origens.

O Search Console de 21/12/2026 mostrou 42 URLs do sitemap fora do índice, quase
todas com poucos links internos. Cada destino abaixo recebe links de guias do
mesmo assunto que o Google já indexa.

Nos guias do gerador `publish_search_gap_guides.py`, os links entram no cartão
"Veja também". Nos demais artigos, `apply` cria ou refaz um cartão próprio na
lateral. Rodar de novo produz os mesmos bytes.

    python3 -m scripts.site.related_guide_links          # confere
    python3 -m scripts.site.related_guide_links --write  # aplica
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAX_LINKS = 7
CARD_RE = re.compile(r'<div class="aside-card aside-compact" data-related-guides="1">.*?</div>', re.S)

# destino: (texto do link, origens)
TARGETS: dict[str, tuple[str, tuple[str, ...]]] = {
    # Fora do índice em 21/12/2026
    "arquivo-step-como-abrir": ("Arquivo STEP: como abrir", (
        "arquivo-dxf-o-que-e", "ifc-para-dwg", "converter-dwg-para-pdf")),
    "art-crea-o-que-e": ("ART do CREA: o que é e quem emite", (
        "cat-acervo-tecnico-empresa-ou-profissional", "alvara-de-construcao-como-tirar", "habite-se-como-tirar",
        "como-contratar-engenheiro", "laudo-de-reforma")),
    "bdi-obra-privada": ("BDI em obra privada", (
        "bdi-obra-publica", "composicao-custo-unitario", "planilha-orcamentaria-obra", "cub-custo-unitario-basico",
        "tributos-bdi-obra-publica")),
    "calculo-luminotecnico": ("Cálculo luminotécnico", (
        "como-dimensionar-disjuntor", "planilha-demanda-eletrica-residencial", "queda-de-tensao-calculo",
        "aterramento-eletrico-tn-tt")),
    "como-ler-projeto-estrutural": ("Como ler projeto estrutural", (
        "taxa-de-aco-concreto-armado", "traco-de-concreto", "fundacao-de-casa-qual-escolher",
        "momento-de-inercia-figura-composta", "alvara-de-construcao-como-tirar")),
    "consultar-composicao-sinapi-online": ("Consultar composição do SINAPI online", (
        "sinapi-desonerado-nao-desonerado", "sinapi-ou-sicro-obra-publica", "composicao-custo-unitario",
        "composicao-propria-preco-obra-publica", "planilha-orcamentaria-obra")),
    "corte-e-aterro-calculo": ("Corte e aterro: como calcular", (
        "declividade-terreno-calculo", "coordenadas-utm-o-que-sao", "quanto-custa-construir-casa")),
    "criterio-de-medicao-nao-previsto-contrato": ("Critério de medição não previsto no contrato", (
        "prova-de-medicao-diario-de-obra-fotos", "fiscal-nao-assina-medicao-obra-publica",
        "divergencia-quantitativo-medicao-as-built", "cronograma-fisico-financeiro-obra-publica")),
    "data-base-orcamento-reajuste-obra-publica": ("Data-base do orçamento e reajuste", (
        "sinapi-desonerado-nao-desonerado", "cub-custo-unitario-basico", "orcamento-sigiloso-licitacao-obra",
        "calculo-reequilibrio-economico-financeiro")),
    "demolicao-nao-prevista-obra-publica": ("Demolição não prevista na obra pública", (
        "fiscal-mandou-executar-sem-aditivo", "aditivo-empreitada-por-preco-global",
        "projeto-basico-incompleto-obra-publica", "limite-aditivo-25-50-obra-publica")),
    "formula-de-manning-exemplo": ("Fórmula de Manning com exemplo", (
        "calha-telhado-dimensionamento", "declividade-terreno-calculo", "dimensionamento-caixa-dagua")),
    "geojson-o-que-e": ("GeoJSON: o que é e como abrir", (
        "shapefile-como-abrir", "coordenadas-utm-o-que-sao", "converter-kml-shp", "arquivo-dxf-o-que-e")),
    "georreferenciamento-de-imovel": ("Georreferenciamento de imóvel", (
        "coordenadas-utm-o-que-sao", "shapefile-como-abrir", "converter-kml-shp", "como-avaliar-imovel-para-venda")),
    "impugnacao-laudo-pericial-engenharia": ("Impugnação de laudo pericial de engenharia", (
        "quesitos-pericia-insalubridade-periculosidade", "ptam-ou-laudo-de-avaliacao", "vicio-construtivo-prazos",
        "modelo-laudo-avaliacao-imovel")),
    "juros-atraso-pagamento-contrato-administrativo": ("Juros por atraso no pagamento do contrato", (
        "atraso-na-medicao-obra-publica", "atraso-pagamento-contrato-publico-suspender",
        "pagamento-parcial-etapa-empreitada-global", "fiscal-nao-assina-medicao-obra-publica")),
    "laudo-de-vistoria-imovel": ("Laudo de vistoria de imóvel", (
        "vistoria-entrega-chaves-checklist", "como-avaliar-imovel-para-venda", "infiltracao-apartamento-vizinho",
        "preco-laudo-tecnico", "habite-se-como-tirar")),
    "laudo-tecnico-engenharia": ("Laudo técnico de engenharia", (
        "preco-laudo-tecnico", "piso-ceramico-soltando", "vicio-construtivo-prazos",
        "inspecao-predial-e-obrigatoria", "laudo-de-reforma")),
    "lei-14133-prazos-limites-obras": ("Lei 14.133: prazos e limites em obras", (
        "limite-aditivo-25-50-obra-publica", "garantia-proposta-licitacao-obra",
        "termo-recebimento-provisorio-definitivo-obra", "recurso-inabilitacao-tecnica-licitacao",
        "prorrogacao-prazo-obra-publica-documentos")),
    "medicao-por-evento-obra-publica": ("Medição por evento na obra pública", (
        "empreitada-preco-global-preco-unitario", "pagamento-parcial-etapa-empreitada-global",
        "cronograma-fisico-financeiro-obra-publica", "boletim-medicao-obra-privada")),
    "mei-pequena-empresa-precisa-de-pgr": ("MEI e pequena empresa precisam de PGR?", (
        "pgr-obrigatorio", "nr-1-inventario-de-riscos", "riscos-psicossociais-pgr-nr-1", "pgr-construcao-civil-nr-18")),
    "muro-de-arrimo-calculo": ("Muro de arrimo: cálculo do empuxo", (
        "declividade-terreno-calculo", "fundacao-de-casa-qual-escolher", "capacidade-carga-estaca",
        "taxa-de-aco-concreto-armado")),
    "nr-15-insalubridade": ("NR-15: atividades insalubres", (
        "quesitos-pericia-insalubridade-periculosidade", "pgr-obrigatorio", "apr-analise-preliminar-de-risco",
        "nr-1-inventario-de-riscos")),
    "pagamento-contrato-publico-certidao-vencida": ("Pagamento com certidão vencida", (
        "atraso-pagamento-contrato-publico-suspender", "atraso-na-medicao-obra-publica",
        "impedimento-de-licitar-construtora", "pagamento-parcial-etapa-empreitada-global")),
    "patologias-construcao-civil": ("Patologias na construção civil", (
        "infiltracao-apartamento-vizinho", "inspecao-predial-nbr-16747", "plano-manutencao-predial-nbr-5674",
        "vistoria-entrega-chaves-checklist")),
    "pericia-engenharia-condominio": ("Perícia de engenharia em condomínio", (
        "infiltracao-apartamento-vizinho", "reforma-em-condominio-sindico", "inspecao-predial-e-obrigatoria",
        "plano-manutencao-predial-nbr-5674")),
    "preco-unitario-acima-referencia-proposta-global": ("Preço unitário acima da referência", (
        "empreitada-preco-global-preco-unitario", "comprovacao-exequibilidade-proposta-obra",
        "composicao-propria-preco-obra-publica", "orcamento-sigiloso-licitacao-obra")),
    "produtividade-sinapi-obra-publica": ("Produtividade no SINAPI", (
        "composicao-custo-unitario", "composicao-propria-preco-obra-publica", "caminho-critico-cronograma-exemplo",
        "administracao-local-orcamento-obra-publica")),
    "radier-o-que-e": ("Radier: o que é e quando usar", (
        "traco-de-concreto", "quanto-custa-construir-casa", "capacidade-carga-estaca")),
    "reforma-tributaria-reequilibrio-contrato-obra": ("Reforma tributária e reequilíbrio do contrato", (
        "tributos-bdi-obra-publica", "reajuste-repactuacao-reequilibrio-diferenca",
        "calculo-reequilibrio-economico-financeiro", "bdi-obra-publica")),
    "sondagem-spt-como-ler": ("Sondagem SPT: como ler o boletim", (
        "fundacao-de-casa-qual-escolher", "capacidade-carga-estaca", "declividade-terreno-calculo",
        "quanto-custa-construir-casa")),
    "tabela-sinapi-como-consultar": ("Tabela SINAPI: como consultar", (
        "sinapi-desonerado-nao-desonerado", "planilha-orcamentaria-obra", "curva-abc-orcamento-obra",
        "cub-custo-unitario-basico")),
    "termo-de-referencia-projeto-basico-obra": ("Termo de referência e projeto básico", (
        "projeto-basico-incompleto-obra-publica", "contratacao-integrada-semi-integrada-obra",
        "orcamento-incompleto-edital-obra-publica", "como-contratar-projetos-complementares")),
    "trelica-metodo-dos-nos": ("Treliça pelo método dos nós", (
        "momento-de-inercia-figura-composta", "calha-telhado-dimensionamento", "taxa-de-aco-concreto-armado")),
    "trinca-na-parede": ("Trinca na parede: quando preocupar", (
        "piso-ceramico-soltando", "vicio-construtivo-prazos", "vistoria-entrega-chaves-checklist",
        "laudo-de-reforma", "inspecao-predial-nbr-16747")),
    "umidade-na-parede": ("Umidade na parede: causas", (
        "infiltracao-apartamento-vizinho", "piso-ceramico-soltando", "calha-telhado-dimensionamento",
        "como-avaliar-imovel-para-venda")),
    "vazao-tubulacao-calculo": ("Vazão em tubulação", (
        "dimensionamento-caixa-dagua", "calha-telhado-dimensionamento", "fossa-septica-sumidouro-dimensionamento")),
    "volume-de-concreto-calculo": ("Volume de concreto: como calcular", (
        "calculadora-de-tijolos-por-m2", "planilha-quantitativo-materiais", "fundacao-de-casa-qual-escolher",
        "traco-de-concreto", "taxa-de-aco-concreto-armado")),
    # Indexadas e já exibidas pelo Google, com um único link de entrada
    "fossa-septica-sumidouro-dimensionamento": ("Fossa séptica, filtro e sumidouro", (
        "dimensionamento-caixa-dagua", "habite-se-como-tirar", "alvara-de-construcao-como-tirar",
        "quanto-custa-construir-casa")),
    "piso-ceramico-soltando": ("Piso soltando ou estufado", (
        "vicio-construtivo-prazos", "vistoria-entrega-chaves-checklist", "laudo-de-reforma",
        "reforma-em-condominio-sindico")),
    "calculadora-de-tijolos-por-m2": ("Calculadora de tijolos por m²", (
        "planilha-quantitativo-materiais", "planilha-orcamento-reforma-passo-a-passo", "quanto-custa-construir-casa")),
    "modelo-memorial-descritivo-obra": ("Modelo de memorial descritivo de obra", (
        "alvara-de-construcao-como-tirar", "habite-se-como-tirar", "como-contratar-projetos-complementares")),
    "diario-de-obra-excel": ("Diário de obra em Excel", (
        "cronograma-de-obra-excel", "boletim-medicao-obra-privada", "cronograma-fisico-financeiro-obra-privada")),
    "nr-1-inventario-de-riscos": ("NR-1: inventário de riscos", (
        "pgr-obrigatorio", "riscos-psicossociais-pgr-nr-1", "apr-analise-preliminar-de-risco")),
}


def links_for(slug: str) -> list[tuple[str, str]]:
    """Links (endereço, texto) que o guia `slug` deve levar aos destinos do mapa."""
    return [(f"/conteudos/{target}/", label) for target, (label, sources) in TARGETS.items() if slug in sources]


def merge(slug: str, aside: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Cartão "Veja também" do gerador, sem repetir endereço já presente."""
    present = {href for href, _ in aside}
    return [*aside, *((href, label) for href, label in links_for(slug) if href not in present)]


def apply(html: str, slug: str) -> str:
    """Cria ou refaz o cartão nos artigos que não vêm do gerador de guias."""
    links = links_for(slug)
    html = CARD_RE.sub("", html)
    if not links:
        return html
    start = html.find('<aside class="article-aside"')
    end = html.find("</aside>", start)
    if start < 0 or end < 0:
        raise ValueError(f"related_guide_links_aside_missing:{slug}")
    rest = html[:end].rstrip()
    # Um endereço que a lateral já traz não é repetido.
    links = [item for item in links if f'href="{item[0]}"' not in html[start:end]]
    if not links:
        return html
    anchors = "".join(f'<a href="{href}">{label}</a>' for href, label in links)
    tail = html[len(rest):end]
    return (
        f'{rest}<div class="aside-card aside-compact" data-related-guides="1">'
        f"<strong>Veja também</strong>{anchors}</div>{tail}{html[end:]}"
    )


def generated_slugs() -> set[str]:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from publish_search_gap_guides import GUIDES

    return {g["slug"] for g in GUIDES}


def check(root: Path = ROOT, write: bool = False) -> dict:
    changed: list[str] = []
    errors: list[str] = []
    generated = generated_slugs()
    sources = sorted({slug for _, origins in TARGETS.values() for slug in origins})
    for target, (_, origins) in TARGETS.items():
        page = root / "conteudos" / target / "index.html"
        if not page.is_file() or 'content="noindex' in page.read_text(encoding="utf-8"):
            errors.append(f"target_not_indexable:{target}")
        if target in origins or len(origins) != len(set(origins)) or len(origins) < 3:
            errors.append(f"invalid_sources:{target}")
    for slug in sources:
        if len(links_for(slug)) > MAX_LINKS:
            errors.append(f"too_many_links:{slug}")
        page = root / "conteudos" / slug / "index.html"
        if not page.is_file():
            errors.append(f"missing_source:{slug}")
            continue
        text = page.read_text(encoding="utf-8")
        if slug in generated:
            missing = [href for href, _ in links_for(slug) if f'<a href="{href}">' not in text]
            if missing and not write:
                changed.append(slug)
            continue
        updated = apply(text, slug)
        if updated != text:
            changed.append(slug)
            if write:
                page.write_text(updated, encoding="utf-8")
    return {"ok": not errors and (write or not changed), "sources": len(sources), "targets": len(TARGETS),
            "changed": changed, "errors": errors}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    result = check(write=parser.parse_args(argv).write)
    print(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
