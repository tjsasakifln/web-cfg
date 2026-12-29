"""Links contextuais no corpo: do guia ou da ferramenta para o serviço que resolve o caso.

Fonte única: serviço → (página de origem, seção, frase com a âncora entre colchetes).
Cada frase entra na seção em que o leitor percebe que precisa de um profissional.
O cartão lateral de guias relacionados fica em `related_guide_links.py`, e a seção
de ferramentas, em `article_tool_links.py`.

Nos guias de `publish_search_gap_guides.py`, o gerador chama `apply`. Nas demais
páginas, cuja fonte é o próprio HTML, este módulo grava o parágrafo. Rodar de novo
produz os mesmos bytes.

    python3 -m scripts.site.service_links          # confere
    python3 -m scripts.site.service_links --write  # aplica

Não entram como origem: os guias do grupo de medições e as demais páginas com bytes
presos a evidências aprovadas, `fossa-septica-sumidouro-dimensionamento`, `/cad/` e
`sinapi-desonerado-nao-desonerado`, que têm trabalho ou medição próprios.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guide_invites import contact as guide_contact  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
MAX_PER_PAGE = 3
PARAGRAPH_RE = re.compile(r'<p data-service-link="[^"]*">.*?</p>\n?', re.S)


class Link(NamedTuple):
    source: str  # guia em /conteudos/ ou caminho completo iniciado por "/"
    section: str  # id (ou aria-labelledby) da seção, ou o texto do seu <h2>
    text: str  # frase, com a âncora entre colchetes
    lead: bool = False  # True: depois do primeiro parágrafo; False: no fim da seção


SERVICES: dict[str, tuple[Link, ...]] = {
    "laudo-estrutural": (
        Link("trinca-na-parede", "alerta",
             "Um [laudo estrutural com vistoria e verificação por cálculo] responde se a estrutura está comprometida "
             "e o que fazer primeiro."),
        Link("piso-ceramico-soltando", "perigo",
             "Para saber se o piso é só a parte visível do problema, a CONFENGE faz a [avaliação da estrutura da "
             "edificação]."),
        Link("junta-de-dilatacao", "sinais",
             "Quando os sinais se misturam, a [verificação da estrutura por laudo] separa movimento térmico, recalque "
             "e excesso de carga."),
        Link("patologias-construcao-civil", "ensaios",
             "Se a corrosão ou as fissuras atingem vigas, pilares ou lajes, um [laudo da estrutura de concreto] "
             "reúne ensaios e cálculo na mesma conclusão."),
        Link("laudo-tecnico-engenharia", "tipos",
             "Se a dúvida é trinca, carga nova ou mudança de uso, veja o que entra em um [laudo de estabilidade "
             "estrutural]."),
        Link("inspecao-predial-nbr-16747", "classificacao",
             "Quando a prioridade alta está em viga, pilar, laje ou marquise, a inspeção é aprofundada por um "
             "[laudo estrutural do prédio]."),
        Link("muro-de-arrimo-calculo", "alerta",
             "Para decidir entre drenar, reforçar ou refazer, peça um [laudo sobre a estabilidade do muro]."),
        Link("/ferramentas/relatorio-fotografico-vistoria/", "limites-title",
             "Se as fotos mostram fissuras em viga, pilar ou laje, o próximo passo é um [laudo estrutural assinado "
             "por engenheiro].", lead=True),
    ),
    "reforco-estrutural": (
        Link("trinca-na-parede", "reparo",
             "Quando a causa é falta de capacidade de uma viga, laje ou fundação, a solução é um [projeto de reforço "
             "estrutural], não o acabamento."),
        Link("patologias-construcao-civil", "ordem",
             "Peça de concreto que perdeu seção de aço pode precisar de [reforço de vigas, pilares e lajes], definido "
             "por cálculo antes do reparo."),
        Link("tipos-de-laje", "espessura",
             "Em laje já construída que deforma ou vai receber mais carga, a CONFENGE verifica a peça e projeta o "
             "[reforço da laje]."),
        Link("reforma-em-condominio-sindico", "lista",
             "Se a obra remove apoio, abre a laje ou aumenta a carga, o plano precisa trazer o [cálculo do reforço "
             "da estrutura existente]."),
        Link("alvara-de-construcao-como-tirar", "reforma",
             "Vai retirar parede, abrir vão ou construir um andar sobre a casa? Comece pela [verificação da "
             "estrutura atual e pelo reforço, se preciso]."),
        Link("/ferramentas/propriedades-de-secoes/", "projeto",
             "Para uma viga existente que ficou insuficiente, veja o [projeto de reforço para vigas e pilares].",
             lead=True),
    ),
    "projeto-estrutural-residencial": (
        Link("quanto-custa-construir-casa", "projeto",
             "Vai contratar só a estrutura? Veja o preço por área do [projeto estrutural da casa com ART]."),
        Link("taxa-de-aco-concreto-armado", "estimativa",
             "Para comprar o aço de uma casa pela quantidade certa, você precisa do [projeto estrutural residencial] "
             "com a tabela de armação."),
        Link("volume-de-concreto-calculo", "conferir",
             "Ainda não tem a planta de formas? Ela faz parte do [projeto da estrutura de casas e sobrados]."),
        Link("traco-de-concreto", "usos",
             "Se a sua casa ainda não tem fck definido para sapata, pilar e laje, ele vem no [cálculo estrutural da "
             "residência]."),
        Link("alvara-de-construcao-como-tirar", "parametros",
             "Para a parte da estrutura, a CONFENGE faz o [projeto estrutural de casa térrea ou sobrado]."),
        Link("calculadora-de-tijolos-por-m2", "comprar",
             "Se a parede vai sustentar laje ou outro pavimento, bloco, graute e armadura saem do [projeto "
             "estrutural para a sua casa].", lead=True),
        Link("/ferramentas/planilhas/laje-faixa/", "ps-help-laje-faixa",
             "A laje de uma casa é dimensionada junto com vigas e pilares no [projeto estrutural residencial "
             "completo].", lead=True),
    ),
    "projeto-de-fundacoes": (
        Link("capacidade-carga-estaca", "seguranca",
             "Para definir tipo, comprimento e quantidade de estacas na sua obra, contrate o [projeto de fundações a "
             "partir da sondagem]."),
        Link("radier-o-que-e", "comparar",
             "Com a sondagem em mãos, a CONFENGE compara as alternativas e entrega o [projeto da fundação] escolhida."),
        Link("declividade-terreno-calculo", "campo",
             "Em lote inclinado, a [fundação projetada para o terreno] é definida junto com os platôs e os muros."),
        Link("corte-e-aterro-calculo", "lote",
             "Parte da casa vai ficar sobre aterro? O [projeto de fundações para o lote] precisa considerar essa "
             "diferença de solo."),
        Link("quanto-custa-construir-casa", "variacao",
             "Para o terreno não virar surpresa no orçamento, defina antes o [tipo de fundação em projeto]."),
        Link("/ferramentas/geotecnia-cpt-estacas/", "projeto",
             "Para receber a planta de locação, as cargas e o dimensionamento das estacas, veja o [projeto de "
             "fundações].", lead=True),
        Link("/ferramentas/radier-solo-elastico/", "Do resultado ao projeto",
             "Para levar o radier à obra com espessura, armadura e juntas definidas, peça o [projeto da fundação em "
             "radier].", lead=True),
        Link("/ferramentas/planilhas/sapata-pressao/", "ps-help-sapata-pressao",
             "O dimensionamento completo de sapatas, com recalque e armadura, faz parte do [projeto de fundações da "
             "obra].", lead=True),
    ),
    "projeto-estrutura-metalica": (
        Link("momento-de-inercia-figura-composta", "uso",
             "Em perfis de aço, o mesmo cálculo se soma à flambagem e às ligações no [projeto de estrutura "
             "metálica]."),
        Link("calha-telhado-dimensionamento", "calha",
             "Em galpão, calhas, caimento e terças são definidos em conjunto com o [projeto da cobertura metálica]."),
        Link("/ferramentas/trelicas-e-porticos/", "projeto",
             "Para galpões, coberturas e mezaninos em aço, veja o [projeto de estruturas metálicas com ligações e "
             "montagem].", lead=True),
        Link("/ferramentas/propriedades-de-secoes/", "projeto",
             "Se a seção é um perfil de aço, conheça o [cálculo de estrutura metálica].", lead=True),
    ),
    "projeto-spda": (
        Link("plano-manutencao-predial-nbr-5674", "modelo",
             "Se o prédio não tem o desenho do para-raios ou o laudo apontou falhas, contrate o [projeto de SPDA] "
             "antes de comprar material."),
        Link("aterramento-eletrico-tn-tt", "eletrodo",
             "Quando a edificação precisa de para-raios, descidas e malha de aterramento são definidas no [projeto de "
             "proteção contra descargas atmosféricas]."),
        Link("habite-se-como-tirar", "documentos",
             "Se o laudo do SPDA não fecha porque falta o projeto, a CONFENGE faz a análise de risco e o [projeto do "
             "para-raios conforme a NBR 5419]."),
        Link("/ferramentas/energia-solar-fotovoltaica/", "projeto",
             "Placas no telhado mudam a proteção contra raios: confira se o prédio precisa revisar o [projeto do "
             "sistema de para-raios].", lead=True),
    ),
    "projeto-prevencao-incendio": (
        Link("dimensionamento-caixa-dagua", "predio",
             "O volume dessa reserva é calculado no [projeto de prevenção e combate a incêndio] da edificação."),
        Link("alvara-de-construcao-como-tirar", "pedido",
             "Se o uso ou o porte exige análise dos bombeiros, prepare junto o [projeto de incêndio para aprovação]."),
        Link("inspecao-predial-e-obrigatoria", "conferir",
             "Aproveite para conferir se a licença dos bombeiros está em dia. Se a planta mudou, será preciso "
             "atualizar o [projeto preventivo contra incêndio]."),
        Link("nbr-9050-acessibilidade", "lei",
             "A mudança de uso também pode mudar saídas e equipamentos exigidos pelos bombeiros, definidos no "
             "[projeto de segurança contra incêndio]."),
        Link("/ferramentas/planilhas/reservatorio-consumo/", "ps-help-reservatorio-consumo",
             "A reserva de incêndio, quando exigida, é um cálculo à parte, feito no [projeto de combate a incêndio].", lead=True),
    ),
    "projeto-eletrico": (
        Link("planilha-demanda-eletrica-residencial", "entrada",
             "É esse o papel do [projeto elétrico da casa], que transforma as cargas em quadros, circuitos e "
             "diagrama unifilar.", lead=True),
        Link("btu-ar-condicionado-por-m2", "unidades",
             "Vários aparelhos no mesmo imóvel pedem circuitos próprios e conferência da entrada de energia, feitas "
             "no [projeto elétrico com previsão de climatização]."),
        Link("como-dimensionar-disjuntor", "desarmando",
             "Se os desarmes voltam depois do conserto, pode haver sobrecarga, circuito mal dividido ou defeito na "
             "fiação: vale rever a instalação em um [projeto elétrico com divisão de circuitos]."),
        Link("aterramento-eletrico-tn-tt", "erros",
             "Para corrigir o conjunto e não um ponto isolado, a CONFENGE desenvolve o [projeto da instalação "
             "elétrica], com aterramento, DR e disjuntores coordenados."),
    ),
    "projeto-hidrossanitario": (
        Link("calha-telhado-dimensionamento", "exemplo",
             "Para um telhado com várias águas, o [projeto das águas pluviais do imóvel] define calhas, descidas e o "
             "destino da água."),
        Link("umidade-na-parede", "reparo",
             "Quando a causa é tubulação antiga ou sem registro em planta, um novo [projeto de água e esgoto] orienta a "
             "troca da rede e deixa o registro para o próximo reparo."),
    ),
    "elaboracao-pgr": (
        Link("ltcat-o-que-e", "documentos",
             "Se a empresa ainda não tem o programa, veja como contratar a [elaboração do PGR com inventário e plano "
             "de ação]."),
        Link("pgr-obrigatorio", "quem-precisa",
             "Sua empresa não está dispensada? A CONFENGE faz o [PGR da empresa, com responsável técnico]."),
    ),
    "revisao-atualizacao-pgr": (
        Link("pgr-obrigatorio", "revisao",
             "Se o documento ficou para trás, peça a [atualização do PGR existente] em vez de recomeçar do zero."),
        Link("mei-pequena-empresa-precisa-de-pgr", "continua",
             "Se você já tem um programa e a operação mudou, a [revisão do inventário e do plano de ação] resolve o "
             "ponto desatualizado."),
    ),
    "pgr-documentacao-sst-obras": (
        Link("mei-pequena-empresa-precisa-de-pgr", "contratante",
             "Se o pedido é para entrar em um canteiro, a CONFENGE prepara o [PGR e os documentos de segurança da "
             "obra]."),
        Link("pgr-obrigatorio", "quem-elabora",
             "Para obra em andamento ou por começar, veja a [documentação de segurança do trabalho do canteiro]."),
        Link("pgr-construcao-civil-nr-18", "atualizar",
             "Se a obra já mudou de fase, a CONFENGE atualiza o [PGR do canteiro por etapa da obra]."),
        Link("art-crea-o-que-e", "quando",
             "Se a exigência é do canteiro, veja como contratar o [PGR de obra com responsável técnico]."),
    ),
    "terceirizacao-documentacao-sst": (
        Link("nr-1-inventario-de-riscos", "revisar",
             "Com várias unidades ou contratos para atualizar ao mesmo tempo, vale a [terceirização dos documentos "
             "de SST]."),
        Link("riscos-psicossociais-pgr-nr-1", "documentos",
             "Se a equipe interna não consegue manter esses arquivos em dia, a CONFENGE assume a [documentação de "
             "segurança do trabalho da empresa]."),
    ),
    "assistencia-tecnica-pericia-trabalhista": (
        Link("ltcat-o-que-e", "ruido",
             "O LTCAT serve à Previdência. Se o ruído virou ação de insalubridade, que segue a NR-15, um [assistente "
             "técnico em perícia trabalhista] confere a medição e formula os quesitos."),
        Link("impugnacao-laudo-pericial-engenharia", "erros",
             "Em ação de insalubridade ou periculosidade, veja a [assistência técnica para perícia trabalhista]."),
    ),
    "engenharia-condominios": (
        Link("vicio-construtivo-prazos", "reclamar",
             "Para o síndico chegar à construtora com causa, local e reparo definidos, a CONFENGE oferece [engenharia "
             "para condomínios]."),
        Link("inspecao-predial-e-obrigatoria", "sem-lei",
             "Para começar pelo que é mais urgente no prédio, veja os [serviços de engenharia para síndicos]."),
        Link("piso-ceramico-soltando", "responsabilidade",
             "Se o defeito se repete em várias unidades ou no hall, o condomínio pode pedir uma [vistoria de "
             "engenharia das áreas comuns]."),
        Link("hidrante-de-incendio", "manutencao",
             "Se o teste reprovar mais de um sistema, a [consultoria de engenharia para condomínio] ajuda o síndico a "
             "definir a ordem dos reparos."),
    ),
    "avaliacao-imoveis-urbanos": (
        Link("laudo-de-vistoria-imovel", "usos",
             "A vistoria descreve o estado do imóvel; para saber quanto ele vale, o documento é o [laudo de "
             "avaliação de imóvel com ART]."),
        Link("cub-custo-unitario-basico", "usar",
             "O CUB estima custo de construção, não preço de venda. Para o valor de mercado, peça uma [avaliação de "
             "imóvel urbano pela NBR 14653]."),
        Link("habite-se-como-tirar", "divergencia",
             "Para negociar com um valor fundamentado, considere a [avaliação do imóvel por engenheiro]."),
        Link("art-crea-o-que-e", "rrt",
             "Partilha, negociação ou processo pediu o valor de um imóvel com responsável técnico? Veja a [avaliação "
             "imobiliária com laudo e ART]."),
    ),
    "compatibilizacao-projetos-engenharia": (
        Link("como-ler-projeto-estrutural", "conferir",
             "Se furos, tubos e vigas não fecham entre as pranchas, a [compatibilização dos projetos] resolve o "
             "conflito antes da concretagem."),
        Link("laje-nervurada", "conferir",
             "Se estrutura, elétrica e hidráulica vieram de autores diferentes, faça a [compatibilização entre "
             "estrutura e instalações] antes de montar a fôrma."),
        Link("projeto-as-built", "receber",
             "Se uma reforma vai partir do as built, a [compatibilização de projetos] mostra onde o novo encontra "
             "o que já existe."),
    ),
    "terceirizacao-projetos-engenharia": (
        Link("/ferramentas/visualizador-step-iges/", "uso",
             "Se a equipe precisa de apoio para transformar modelos em desenhos de projeto, conheça a [terceirização "
             "de projetos para empresas].", lead=True),
    ),
    "quantitativos-orcamento-obras": (
        Link("planilha-quantitativo-materiais", "pedido",
             "Se preferir receber a planilha pronta a partir do projeto, contrate o [levantamento de quantitativos "
             "da obra].", lead=True),
        Link("consultar-composicao-sinapi-online", "aplicar",
             "Para sair da consulta e chegar ao preço da obra, veja o serviço de [orçamento com composições SINAPI].",
             lead=True),
        Link("modelo-memorial-descritivo-obra", "conferir",
             "Com o memorial definido, o [orçamento detalhado da reforma ou da obra] dá a mesma lista de serviços a "
             "todos os proponentes.", lead=True),
        Link("diario-de-obra-excel", "aplicar",
             "É o que a CONFENGE faz na [conferência de quantidades e orçamento de obra].", lead=True),
    ),
    "defesa-tecnica-contratos-publicos": (
        Link("/ferramentas/matriz-atraso-obra/", "como-classificar",
             "Se a Administração já notificou ou abriu processo de multa, leve a matriz para a [defesa técnica da "
             "construtora]."),
    ),
    "aditivos-obras-publicas": (
        Link("termo-de-referencia-projeto-basico-obra", "erros",
             "Se o contrato já foi assinado e o projeto mudou, a CONFENGE monta a [justificativa técnica e o cálculo "
             "do aditivo]."),
    ),
}


def route_of(source: str) -> str:
    return source if source.startswith("/") else f"/conteudos/{source}/"


def by_route() -> dict[str, list[tuple[str, Link]]]:
    routes: dict[str, list[tuple[str, Link]]] = {}
    for service, links in SERVICES.items():
        for link in links:
            routes.setdefault(route_of(link.source), []).append((service, link))
    return routes


def anchor_of(link: Link) -> str:
    return re.search(r"\[(.+?)\]", link.text).group(1)


def render(service: str, link: Link) -> str:
    slug = route_of(link.source).strip("/").rsplit("/", 1)[-1]
    tool = link.source.startswith("/ferramentas/")
    position = "tool_result" if tool else "article_body"
    css = 'class="text-link" ' if tool else ""
    before, anchor, after = re.fullmatch(r"(.*?)\[(.+?)\](.*)", link.text, re.S).groups()
    return (
        f'<p data-service-link="{service}">{before}<a {css}href="/{service}/" data-event-name="cta_click" '
        f'data-cta-id="servico-{slug}-{service}" data-cta-position="{position}">{anchor}</a>{after}</p>\n'
    )


def _section(html: str, key: str, route: str) -> tuple[int, int]:
    """Início do conteúdo e posição do </section> da seção `key`."""
    main = html.find("<main")
    name = re.escape(key)
    pattern = re.compile(
        rf'<section\b[^>]*\b(?:id|aria-labelledby)="{name}"[^>]*>|<section\b[^>]*>\s*<h2[^>]*>{name}</h2>')
    found = list(pattern.finditer(html, max(main, 0)))
    if len(found) != 1:
        raise ValueError(f"service_links_section_not_unique:{route}#{key}:{len(found)}")
    start = found[0].end()
    end = html.find("</section>", start)
    if end < 0 or "<section" in html[start:end]:
        raise ValueError(f"service_links_section_nested:{route}#{key}")
    return start, end


def apply(html: str, route: str) -> str:
    """Insere ou refaz os parágrafos da página. Rotas fora do mapa não mudam."""
    links = by_route().get(route)
    if not links:
        return html
    html = PARAGRAPH_RE.sub("", html)
    for service, link in links:
        start, end = _section(html, link.section, route)
        at = end
        if link.lead:
            # Um rótulo pequeno pode vir antes do título: conta a partir do </h2>.
            title = max(html.find("</h2>", start, end), start)
            first = html.find("</p>", title, end)
            if first < 0:
                raise ValueError(f"service_links_paragraph_missing:{route}#{link.section}")
            at = first + len("</p>")
        html = html[:at] + render(service, link) + html[at:]
    if route.startswith("/conteudos/"):
        # Um só contato no meio da leitura: junto da primeira frase de serviço.
        paragraph = PARAGRAPH_RE.search(html)[0]
        contact = guide_contact(PARAGRAPH_RE.sub("", html).split('<article class="article-main">')[-1],
                                route.split("/")[2])
        html = html.replace(paragraph, paragraph.replace("</p>", contact + "</p>"), 1)
    return html


def generated_routes() -> set[str]:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from publish_search_gap_guides import GUIDES

    return {f'/conteudos/{g["slug"]}/' for g in GUIDES}


def check(root: Path = ROOT, write: bool = False) -> dict:
    """Páginas do gerador só são conferidas; as demais são gravadas com `write`."""
    changed, pending, errors = [], [], []
    generated = generated_routes()
    for service in SERVICES:
        page = root / service / "index.html"
        if not page.is_file() or 'content="noindex' in page.read_text(encoding="utf-8"):
            errors.append(f"service_not_indexable:{service}")
    for route in by_route():
        page = root / route.strip("/") / "index.html"
        if not page.is_file():
            errors.append(f"missing_source:{route}")
            continue
        text = page.read_text(encoding="utf-8")
        updated = apply(text, route)
        if updated == text:
            continue
        if route in generated:
            pending.append(route)
            continue
        changed.append(route)
        if write:
            page.write_text(updated, encoding="utf-8")
    ok = not errors and not pending and (write or not changed)
    return {"ok": ok, "services": len(SERVICES), "links": sum(map(len, SERVICES.values())),
            "changed": changed, "generator_pending": pending, "errors": errors}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    result = check(write=parser.parse_args(argv).write)
    print(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
