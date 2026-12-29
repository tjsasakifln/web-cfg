"""Render the public tool catalogue and its share panels from one registry.

Run with --write to refresh the tracked HTML. --check detects drift.
The application forms, result markup and page routes remain owned by their tools.
"""
from __future__ import annotations

import argparse
import base64
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import urlencode, urlsplit

ROOT = Path(__file__).resolve().parents[2]
HOST = "https://confenge.com.br"
HUB = "/ferramentas/"
SOFTWARE = "/servicos/software-sob-medida-engenharia/"
SOFTWARE_CONTEXT = {
    "dwg": "Precisa adaptar camadas, padronizar pranchas ou processar desenhos em lote?",
    "bim": "Precisa conferir seus próprios critérios em IFC ou extrair dados no padrão do escritório?",
    "orcamento-de-obras": "Precisa reunir composições, validações e relatórios no padrão da sua empresa?",
    "analise-de-viga-continua": "Precisa de uma ferramenta de cálculo com as verificações e a memória que você usa?",
    "modela": "Avalia imóveis com frequência e quer a amostra, os tratamentos e o laudo no formato da sua equipe?",
    "cad-suite": "Sua equipe repete as mesmas etapas de desenho e modelagem em todo projeto?",
    "visualizador-step-iges": "Recebe peças de fornecedores e precisa conferir ou converter tudo no mesmo padrão?",
    "converter-shp-geojson": "Converte camadas de mapa toda semana e quer o fluxo com seus sistemas de coordenadas e atributos?",
    "relatorio-fotografico-vistoria": "Monta relatórios de vistoria com fotos em todo contrato e quer o modelo da sua empresa pronto?",
    "medir-planta": "Tira quantitativos de plantas em PDF com frequência e quer as medições somadas no seu modelo de planilha?",
    "editor-svg": "Prepara figuras e esquemas técnicos sempre com a mesma identidade e legenda?",
    "organizar-pranchas-pdf": "Organiza e numera pranchas a cada entrega e quer o carimbo e a lista de documentos gerados juntos?",
    "visualizador-nuvem-pontos": "Trabalha com levantamentos a laser e precisa extrair cortes e medidas sempre do mesmo jeito?",
    "diagrama-fluxo-de-obra": "Desenha fluxos de obra e de aprovação com os mesmos símbolos e etapas da sua empresa?",
    "geoportal": "Consulta as mesmas camadas públicas para cada terreno e quer o resultado em um relatório só?",
    "croqui-de-obra": "Registra croquis de campo em toda visita e quer as anotações ligadas ao relatório da obra?",
    "criador-tour-360": "Apresenta obras e imóveis em 360° com frequência e quer o tour com a sua marca e os seus pontos de interesse?",
    "prontidao": "Confere a documentação de início de obra em vários empreendimentos e quer a lista com os seus critérios?",
    "caminho-critico-obra": "Atualiza cronogramas de obra toda semana e quer o caminho crítico ligado às suas medições?",
    "calculadora-de-beiral": "Verifica sombreamento em vários projetos e quer as orientações e os padrões de esquadria da sua equipe?",
    "conversor-utm-sirgas-2000": "Converte listas de coordenadas com frequência e quer a conversão ligada ao seu memorial ou levantamento?",
    "calculadora-psicrometrica": "Dimensiona ambientes climatizados com frequência e quer os cálculos com os seus critérios e relatório?",
    "calculadora-bdi": "Monta BDI em cada proposta e quer as faixas, os tributos e o relatório no padrão da sua empresa?",
    "diagrama-unifilar": "Desenha unifilares em todo projeto elétrico e quer os quadros e as cargas preenchidos a partir da sua planilha?",
    "rede-de-agua": "Simula redes com frequência e quer os seus cenários, critérios e relatórios gerados de uma vez?",
    "quantitativos-dxf": "Extrai quantitativos de DXF em toda revisão e quer o resultado direto na sua planilha de orçamento?",
    "epanet-inp": "Roda modelos EPANET com frequência e quer comparar cenários e gerar o relatório automaticamente?",
    "comparador-cronogramas": "Compara versões de cronograma a cada medição e quer o relatório de desvios no seu formato?",
    "inventario-ifc": "Extrai propriedades de modelos IFC em toda entrega e quer a tabela no padrão do seu cliente?",
    "plantas-cortes-ifc": "Gera plantas e cortes de modelos IFC com frequência e quer as pranchas com o seu carimbo?",
    "federacao-bcf": "Coordena modelos de várias disciplinas e quer as regras de conferência e os apontamentos do seu fluxo?",
    "georreferenciador-ifc": "Posiciona modelos IFC em coordenadas reais com frequência e quer isso automático na sua entrega?",
    "memorial-de-calculo": "Escreve memoriais com as mesmas fórmulas em vários projetos e quer o documento montado a partir dos seus dados?",
    "propriedades-de-secoes": "Verifica seções com frequência e quer o seu catálogo de perfis e critérios em um só lugar?",
    "secao-de-concreto-armado": "Dimensiona seções de concreto em série e quer as verificações e o detalhamento no padrão do escritório?",
    "trelicas-e-porticos": "Analisa estruturas parecidas em vários projetos e quer modelos, combinações e relatório no seu padrão?",
    "geotecnia-cpt-estacas": "Interpreta ensaios CPT com frequência e quer os métodos e o relatório de capacidade que a sua equipe usa?",
    "conforto-termico": "Avalia conforto térmico em vários ambientes e quer os seus critérios e o laudo gerados juntos?",
    "energia-solar-fotovoltaica": "Dimensiona sistemas fotovoltaicos com frequência e quer a proposta e o memorial no seu modelo?",
    "radier-solo-elastico": "Calcula radiers com frequência e quer os parâmetros de solo e o relatório no padrão do escritório?",
    "modelador-parametrico-3d": "Modela peças e componentes que mudam só nas medidas e quer gerar as variações automaticamente?",
    "comparador-geometrico-ifc": "Compara revisões de modelos IFC a cada entrega e quer o relatório de diferenças no seu formato?",
}
TITLE = "Ferramentas grátis de engenharia: DWG, IFC e BDI"
DESCRIPTION = (
    "Abra e edite DWG, veja IFC em 3D, calcule BDI e monte orçamento no navegador, sem instalar. "
    "Calcule e edite grátis; exporte quando precisar."
)
CSS = '<link rel="stylesheet" href="/assets/tool-showcase/showcase.css"/>'
HUB_CSS = '<link rel="stylesheet" href="/assets/tool-showcase/vitrine.css"/>'
JS = '<script type="module" src="/assets/tool-showcase/showcase.mjs"></script>'
ROUTE_CSS = {
    "/ferramentas/diagnostico-defesa-margem/": (
        '<link rel="stylesheet" href="/assets/tool-bundles/diagnostico-defesa-margem.css"/>'
    ),
}
# The first frame of a tool page must contain its hero. About 37 KB of site
# header and navigation precede it, so on a busy main thread the parser can
# yield after the header and Chrome paints only the logo and the menu label.
# The hero then paints in a later frame, after the deferred and module scripts
# have run, and the first contentful paint is no longer the largest one: the
# simulated LCP then counts every script and fetch started before that frame
# (2.0-2.6 s in CI against 1.05 s when the hero is in the first frame). A
# render-blocking expectation holds the first render until the hero has been
# parsed; it costs no request, and browsers without support ignore it.
HERO_ID = "tool-hero"
HERO_OPEN = '<header class="tool-page-hero">'
HERO_EXPECT = f'<link rel="expect" href="#{HERO_ID}" blocking="render"/>'
ID = re.compile(r"[a-z][a-z0-9-]*\Z")
PATH = re.compile(r"/(?:[a-z0-9-]+/)+(?:[a-z0-9-]+\.html)?(?:#[a-z0-9-]+)?\Z")
ART = {
    "plan": '<path d="M75 88V25h198v64h-57V62h-52v26H75m24-15V39h63v35m14-35h72v17h-72zM66 17h216M66 13v9m216-9v9M283 28v60m-5-60h11m-11 60h11"/>'
            '<path d="M101 57h52m25 19h25m40-8h21" opacity=".46"/>',
    "iso": '<path d="m85 62 88-43 101 33-89 46Zm0 0v15l100 33 89-46V52m-89 46v12M113 48v-19l61-28 73 23v19m-134-14 73 24 61-29m-61 29v21m-48-36v28m75-20v21" transform="translate(5 7) scale(.95)"/>'
           '<path d="m127 67 43-21 59 19-43 21Z" fill="currentColor" fill-opacity=".19"/>',
    "chart": '<path d="M75 22v70h215M91 77l188-55m-188 39 188-55M91 92l188-55" opacity=".52"/>'
             '<path d="M91 77 279 22" stroke-width="2"/><path d="M105 78h0m21-12h0m25 3h0m18-18h0m29 2h0m22-14h0m18 4h0m24-16h0" stroke-width="7"/>',
    "grid": '<rect x="77" y="20" width="212" height="75" rx="3"/><path d="M146 20v75m73-75v75M77 57h212m-194-8 30-17m38 16h38m38 36 24-18m-168 0h29v19H95zm75 0 24 17m-24 0 24-17m52-26 14-17 14 17z"/>',
    "sheet": '<path d="M104 16h131l26 24v57H104Zm131 0v24h26M121 42h79m-79 15h112m-112 14h58m-58 13h100"/>'
             '<path d="M187 65h57v24h-57z" stroke-dasharray="4 4"/><path d="m222 26 13 14 18-7" opacity=".4"/>',
    "table": '<rect x="83" y="20" width="201" height="76" rx="4"/><path d="M83 40h201M83 57h201M83 76h201m-135-56v76m67-76v76"/>'
             '<path d="M99 49h28m-28 18h19m-19 18h34m26-36h37m-37 18h23m46 0h33m-33 18h24" opacity=".58"/>',
    "bars": '<path d="M76 20v77h207m-194-20h184m-184-20h184m-184-20h184" opacity=".55"/>'
            '<path d="M117 61v35m32-55v55m32-19v19m32-73v73m32-51v51" stroke-width="15"/>',
    "timeline": '<path d="M79 64h208m-193 8v-8m58 8v-8m53 8v-8m60 8v-8"/>'
                '<circle cx="94" cy="64" r="5" fill="currentColor"/><circle cx="152" cy="64" r="5" fill="currentColor"/><circle cx="205" cy="64" r="5" fill="currentColor"/><circle cx="265" cy="64" r="5" fill="currentColor"/>'
                '<path d="M94 52V27h43m15 48v17h35m18-40V24h44m16 51v19h26" opacity=".7"/>',
    "check": '<path d="M109 18h153v79H109zM124 39l5 5 10-12m-15 27 5 5 10-12m-15 27 5 5 10-12M156 37h86m-86 20h70m-70 20h86"/>'
             '<path d="M151 15h66v9h-66z" fill="currentColor" fill-opacity=".3"/>',
    "photo": '<rect x="87" y="21" width="199" height="75" rx="3"/><circle cx="243" cy="39" r="9"/>'
             '<path d="m97 86 47-44 47 37 31-25 53 32m-158-5 44-28 58 28Zm0 0 102 0m-58-28 0 28" />',
    "mesh": '<path d="M74 84l38-36 53 9 30-38 38 39 54 20-36 20H111Zm38-36 52 50 31-79 55 79 37-20m-213 6 91-27 86 41m-139-50 122 10-70 40m31-79 38 39-67-1m-55 41 54-41"/>',
    "profile": '<path d="M77 21v76h212m-204-9 36-19 32 2 42-40 32 9 42-15m-184 69 40-13 32-1 41-32 39 4 32-17m-116 36v25m42-65v65m32-56v56" />',
    "part": '<path d="M115 24h124l34 27v32l-33 14H115l-29-21V49Zm0 0 0 48 125 0 33-21M115 72v25m125-25v25M86 49l29 23"/>'
            '<ellipse cx="149" cy="47" rx="13" ry="8"/><ellipse cx="207" cy="47" rx="13" ry="8"/>',
}


def load_registry(root: Path = ROOT) -> dict:
    data = json.loads((root / "data/site/tool-showcase.json").read_text(encoding="utf-8"))
    if data["schema"] != 1:
        raise ValueError("Unknown tool-showcase schema")
    entries = data["entries"]
    ids = {item["id"] for item in entries}
    groups = {group["id"] for group in data["groups"]}
    hrefs = {item["href"] for item in entries}
    if len(ids) != len(entries) or len(hrefs) != len(entries):
        raise ValueError("Each tool needs a unique id and href")
    if len(groups) != len(data["groups"]):
        raise ValueError("Duplicate tool-showcase group")
    for entry in entries:
        if entry["group"] not in groups or not ID.fullmatch(entry["id"]) or entry["art"] not in ART:
            raise ValueError(f"Invalid tool: {entry['id']}")
        file_formats = entry.get("file_formats", [])
        if (not isinstance(file_formats, list) or
                any(not isinstance(value, str) or not re.fullmatch(r"[A-Z0-9]{1,16}", value) for value in file_formats) or
                len(set(file_formats)) != len(file_formats)):
            raise ValueError(f"Invalid file formats: {entry['id']}")
        for href in [entry["href"], *(link for _, link in entry.get("links", []))]:
            if not PATH.fullmatch(href):
                raise ValueError(f"Nonlocal tool destination: {href}")
        if "page" in entry:
            page = entry["page"]
            if urlsplit(entry["href"]).fragment or not entry["href"].endswith("/"):
                raise ValueError(f"Metadata needs a canonical page: {entry['href']}")
            if not set(page["related"]) <= ids - {entry["id"]}:
                raise ValueError(f"Invalid related links: {entry['id']}")
            if "start" in page and not ID.fullmatch(page["start"]):
                raise ValueError(f"Invalid start target: {entry['id']}")
            if "share_fragment" in page and not ID.fullmatch(page["share_fragment"]):
                raise ValueError(f"Invalid example fragment: {entry['id']}")
    return data


def plate(art: str, mark: str = "") -> str:
    label = f'<span class="ts-plate-label">{escape(mark)}</span>' if mark else ""
    return (
        f'<div class="ts-plate" data-art="{art}" aria-hidden="true">'
        '<svg viewBox="0 0 360 114" focusable="false" fill="none" stroke="currentColor"'
        f' stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{ART[art]}</svg>'
        f'{label}</div>'
    )


def cta_attrs(key: str, position: str) -> str:
    return f'data-event-name="cta_click" data-cta-id="{key}" data-cta-position="{position}"'


def card(item: dict) -> str:
    tool = item["id"]
    link_tag = {
        "aditivos": ' data-hub-link="ferramentas-limite"',
        "prontidao": ' data-hub-link="ferramentas-prontidao"',
    }.get(tool, "")
    extras = "".join(
        f'<a class="ts-card-secondary" href="{escape(href)}">{escape(label)}</a>'
        for label, href in item.get("links", [])
    )
    share_target = item["href"] if "page" in item else f"{HUB}#ferramenta-{tool}"
    fragment = item.get("page", {}).get("share_fragment")
    if fragment:
        share_target += "#" + fragment
    share = escape(share_url(share_target, "confenge_share"))
    file_formats = " ".join(item.get("file_formats", [])) if "file_formats" in item else item["format"]
    return f'''<li class="ts-card" id="ferramenta-{tool}" data-tool-card="{tool}" data-tool-format="{escape(file_formats)}" data-tool-keywords="{escape(item['keywords'])}"{link_tag}>
{plate(item['art'], item['mark'])}
<div class="ts-card-body"><span class="ts-card-format">{escape(item['format'])}</span>
<h3>{escape(item['title'])}</h3><p>{escape(item['summary'])}</p>
<div class="ts-card-actions"><a class="ts-card-action" href="{escape(item['href'])}" {cta_attrs(f'tool-open-{tool}', 'tool_catalog')}>{escape(item['action'])}<span aria-hidden="true">↗</span></a>
<button type="button" class="ts-card-share" aria-label="Compartilhar: {escape(item['title'])}" data-card-share data-share-title="{escape(item['title'])}" data-share-url="{share}" hidden {cta_attrs(f'tool-share-card-{tool}', 'tool_share')}>
<svg aria-hidden="true" viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 15V3m-4 4 4-4 4 4M5 12v8h14v-8"/></svg></button></div>{extras}
<p role="status" class="ts-card-status"></p>
</div></li>'''


def share_url(path: str, source: str) -> str:
    parsed = urlsplit(path)
    query = urlencode({"utm_source": source, "utm_medium": "referral", "utm_campaign": "ferramentas"})
    return f"{HOST}{parsed.path}?{query}" + (f"#{parsed.fragment}" if parsed.fragment else "")


def export_terms(tool_id: str | None = None, *, public_intro: bool = False) -> str:
    """Expose current export terms before use without loading authentication."""
    scope = ('<strong>A cópia editável FCStd é sempre gratuita. '
             'Para STEP, STL e outras exportações técnicas:</strong> '
             if tool_id == "modelador-parametrico-3d" else "")
    visibility = ' data-public-export-intro' if public_intro else ' hidden'
    fallback = ('Simule e confira resultados sem pagar. Cada conta verificada tem 2 exportações de cortesia por mês; '
                'as seguintes usam 1 crédito. As cortesias renovam todo mês, não acumulam e são compartilhadas entre as ferramentas.'
                if public_intro else '')
    access_href = '#como-funciona' if public_intro else '/ferramentas/#meus-creditos'
    access_label = 'Como funcionam os créditos' if public_intro else 'Minha conta e créditos'
    return ('<p class="tool-export-terms" data-tool-export-terms' + visibility + '>'
            + scope +
            '<span data-tool-export-copy>' + fallback + '</span> '
            f'<a href="{access_href}" data-tool-export-wallet>{access_label}</a></p>')


def share_panel(path: str, title: str, key: str, related: list[dict], fragment: str | None = None, *, paid_export: bool = True) -> str:
    target = f"{path}#{fragment}" if fragment else path
    wa = "https://wa.me/?" + urlencode({"text": f"{title} | CONFENGE\n{share_url(target, 'whatsapp')}"})
    linked = "https://www.linkedin.com/sharing/share-offsite/?" + urlencode({"url": share_url(target, "linkedin")})
    copy_url = share_url(target, "confenge_share")
    more = f'<a href="{HUB}">Ver todas as ferramentas</a>' if path != HUB else ""
    more += "".join(f'<a href="{escape(item["href"])}">{escape(item["title"])}</a>' for item in related)
    text = "Envie a alguém que precisa resolver uma tarefa de engenharia." if path == HUB else (
        "Envie o link da ferramenta para um colega. O link não leva os dados do seu trabalho."
    )
    heading = "Compartilhe as ferramentas CONFENGE" if path == HUB else "Compartilhe esta ferramenta"
    if fragment:
        heading = "Compartilhe o exemplo da ferramenta"
        text = "Seu colega recebe um link para experimentar com dados de demonstração. O seu trabalho fica no seu dispositivo."
    direct_referral = key in {"dwg", "bim"}
    referral_kind = f' data-referral-kind="{key}"' if direct_referral else ""
    if key == "modela":
        referral_path = "/avaliacao-imoveis-urbanos/inferencia/#programa-indicacao"
    else:
        referral_path = f"{HUB}#programa-indicacao" + (f"-{key}" if direct_referral else "")
    referral_heading = "Indique e continue exportando sem pagar" if paid_export else "Ganhe créditos por indicação"
    referral_label = "Gerar link pessoal desta ferramenta" if direct_referral else "Gerar meu link de indicação"
    return f'''<section class="tool-share container" aria-labelledby="tool-share-title" data-tool-share data-share-title="{escape(title)}">
<h2 id="tool-share-title">{heading}</h2>
<p>{text}</p>
<div class="tool-share-social">
<button type="button" data-share-copy hidden {cta_attrs(f'tool-share-copy-{key}', 'tool_share')}>Copiar link</button>
<button type="button" data-share-native hidden {cta_attrs(f'tool-share-native-{key}', 'tool_share')}>Compartilhar…</button>
<a href="{escape(wa)}" target="_blank" rel="noopener noreferrer" {cta_attrs(f'tool-share-wa-{key}', 'tool_share')}>WhatsApp</a>
<a href="{escape(linked)}" target="_blank" rel="noopener noreferrer" {cta_attrs(f'tool-share-linkedin-{key}', 'tool_share')}>LinkedIn</a>
</div>
<label class="tool-share-manual" hidden>Link da ferramenta<input type="text" value="{escape(copy_url)}" readonly data-share-url></label>
<p class="tool-share-status" role="status"></p>
<aside id="programa-indicacao" class="tool-referral-entry" data-referral-entry{referral_kind} hidden aria-label="Programa de indicação">
<h3>{referral_heading}</h3>
<p>Compartilhe seu link pessoal. Quando um colega indicado criar a conta e fizer a primeira exportação, mesmo de cortesia, você ganha 1 crédito para usar nas ferramentas sem pagar. Até 5 créditos por mês.</p>
<a href="{referral_path}" {cta_attrs('tool-referral-entry-' + key, 'tool_share')}>{referral_label}</a>
<a href="/termos-de-uso/#creditos-ferramentas">Ver as regras</a>
</aside>
{f'<div class="tool-share-related">{more}</div>' if more else ''}
</section>'''


def document_title(title: str) -> str:
    branded = f"{title} | CONFENGE"
    return branded if len(branded) <= 65 else title


def meta_tags(path: str, title: str, description: str, image: str) -> str:
    abs_image = f"{HOST}/assets/tool-showcase/{image}.jpg"
    fields = {
        "og:type": "website", "og:locale": "pt_BR", "og:site_name": "CONFENGE",
        "og:title": document_title(title), "og:description": description, "og:url": HOST + path,
        "og:image": abs_image, "og:image:type": "image/jpeg", "og:image:width": "1200",
        "og:image:height": "630", "og:image:alt": f"{title}, ilustração da ferramenta CONFENGE",
        "twitter:card": "summary_large_image", "twitter:title": document_title(title),
        "twitter:description": description, "twitter:image": abs_image,
        "twitter:image:alt": f"{title}, ilustração da ferramenta CONFENGE",
    }
    return "\n".join(
        f'<meta {"name" if name.startswith("twitter:") else "property"}="{name}" content="{escape(value)}"/>'
        for name, value in fields.items()
    )


def marker(html: str, key: str, value: str, anchor: str, *, before: bool = True) -> str:
    start, end = f"<!-- tool-showcase:{key} -->", f"<!-- /tool-showcase:{key} -->"
    block = f"{start}\n{value}\n{end}"
    if start in html or end in html:
        if html.count(start) != 1 or html.count(end) != 1 or html.index(end) < html.index(start):
            raise ValueError(f"Malformed tool-showcase marker {key}")
        a, b = html.index(start), html.index(end) + len(end)
        return html[:a] + block + html[b:]
    if html.count(anchor) != 1:
        raise ValueError(f"Missing or ambiguous anchor {key}: {anchor}")
    return html.replace(anchor, f"{block}\n{anchor}" if before else f"{anchor}\n{block}", 1)


def hero_first_frame(html: str) -> tuple[str, bool]:
    """Give the tool hero its anchor; report whether the page has one."""
    main = html.index("<main")
    hero = html.find(HERO_OPEN.replace(">", f' id="{HERO_ID}">'), main)
    if hero < 0:
        if html.count(HERO_OPEN) != 1 or html.index(HERO_OPEN) < main:
            return html, False
        html = html.replace(HERO_OPEN, HERO_OPEN.replace(">", f' id="{HERO_ID}">'), 1)
    if len(re.findall(r'\bid="' + HERO_ID + '"', html)) != 1:
        raise ValueError(f"Ambiguous #{HERO_ID} anchor")
    return html, True


def set_head(html: str, path: str, title: str, desc: str, key: str, *, updated: str, index: bool = True,
             expect_hero: bool = False) -> str:
    head, rest = html.split("</head>", 1)
    if "<!-- tool-showcase:head -->" not in head:
        head = re.sub(
            r'<meta\b(?=[^>]*\b(?:name|property)=["\x27](?:og:|twitter:|description["\x27]))[^>]*>\n?',
            "", head, flags=re.I,
        )
        head = re.sub(r'<title>.*?</title>\n?', "", head, count=1, flags=re.S | re.I)
        if index:
            head = re.sub(r'<meta\b(?=[^>]*\bname="robots")[^>]*>\n?', "", head, flags=re.I)
    tags = [
        f"<title>{escape(document_title(title))}</title>",
        f'<meta name="description" content="{escape(desc)}"/>',
    ]
    if index:
        tags.extend((
            '<meta name="robots" content="index,follow,max-image-preview:large"/>',
            f'<meta property="og:updated_time" content="{escape(updated)}"/>',
        ))
    css = f"{CSS}\n{HUB_CSS}" if path == HUB else ROUTE_CSS.get(path, CSS)
    if path == HUB or key in SOFTWARE_CONTEXT:
        css += '\n<link rel="stylesheet" href="/assets/engineering-software.css"/>'
    js = JS.replace("showcase.mjs", "showcase.mjs?v=software20261229") if path in {HUB, "/cad/", "/bim/"} else JS
    tags += [meta_tags(path, title, desc, key), css, js]
    if expect_hero:
        tags.append(HERO_EXPECT)
    return marker(head + "</head>", "head", "\n".join(tags), "</head>") + rest


def catalogue(html: str, data: dict) -> str:
    html = set_head(html, HUB, TITLE, DESCRIPTION, "catalogo", updated=data["updated"])
    entries = data["entries"]
    indexed = [entry for entry in entries if entry.get("page", {}).get("index", "page" in entry)]
    collection = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": TITLE,
        "description": DESCRIPTION,
        "url": HOST + HUB,
        "inLanguage": "pt-BR",
        "dateModified": data["updated"],
        "primaryImageOfPage": HOST + "/assets/tool-showcase/catalogo.jpg",
        "mainEntity": {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": n, "name": item["title"], "url": HOST + item["href"]}
            for n, item in enumerate(indexed, 1)
        ]},
    }
    # Remove the former hand-maintained CollectionPage, preserving BreadcrumbList.
    if "<!-- tool-showcase:collection -->" not in html:
        html = re.sub(
            r'<script type="application/ld\+json">\s*\{\s*"@context": "https://schema.org",\s*"@type": "CollectionPage",.*?</script>\n?',
            "", html, count=1, flags=re.S,
        )
    html = marker(html, "collection",
                  f'<script type="application/ld+json">\n{json.dumps(collection, ensure_ascii=False, indent=2)}\n</script>',
                  "</head>")
    group_entries = {
        group["id"]: [entry for entry in entries if entry["group"] == group["id"]]
        for group in data["groups"]
    }
    # Budget work reads in the order of the job: sheet, rate, then takeoffs.
    budget_order = ["orcamento-de-obras", "calculadora-bdi", "medir-planta", "quantitativos-dxf", "ifc-excel"]
    group_entries.get("orcamento", []).sort(
        key=lambda item: budget_order.index(item["id"]) if item["id"] in budget_order else len(budget_order))
    # Keep ready-to-use tools above the advanced CAD example models.
    group_entries["calculo"].sort(key=lambda item: (
        item["id"] != "planilhas-engenharia",
        item["href"].startswith("/cad/aplicativos/#calculo-"),
    ))
    jumps = "".join(
        f'''<a href="#{group["id"]}" data-group-link="{group["id"]}">
<span class="ts-jump-index" aria-hidden="true">{number:02d}</span>
<span class="ts-jump-copy"><strong>{escape(group["jump"])}</strong><small>{len(group_entries[group["id"]])} {'opção' if len(group_entries[group["id"]]) == 1 else 'opções'}</small></span>
<span class="ts-jump-arrow" aria-hidden="true">↘</span></a>'''
        for number, group in enumerate(data["groups"], 1)
    )
    sections = []
    for number, group in enumerate(data["groups"], 1):
        key = group["id"]
        group_items = group_entries[key]
        cards = "\n".join(card(item) for item in group_items)
        sections.append(f'''<section class="ts-section container" data-group="{key}" id="{key}" aria-labelledby="{key}-title">
<div class="ts-section-heading"><div class="ts-section-title"><span class="ts-section-index" aria-hidden="true">{number:02d}</span><div><p class="ts-section-kicker">{len(group_items)} {'opção de uso' if len(group_items) == 1 else 'opções de uso'}</p><h2 id="{key}-title">{escape(group["title"])}</h2></div></div><p>{escape(group["summary"])}</p></div>
<ul class="ts-grid">
{cards}
</ul><button type="button" class="ts-more" data-show-more hidden>Ver todas as opções deste grupo</button></section>''')
    section_html = "\n".join(sections)
    by_id = {item["id"]: item for item in entries}
    starts = [
        ("calculadora-bdi", "Calcular BDI e preço", "Compare cenários grátis e leve a taxa ao orçamento."),
        ("orcamento-de-obras", "Montar um orçamento", "Organize os serviços, confira os custos e salve o orçamento para continuar depois."),
        ("ifc-excel", "Conferir quantitativos IFC", "Consulte as quantidades grátis; o Excel segue a regra de créditos."),
        ("dwg", "Ajustar uma planta", "Abra o desenho, confira medidas e edite no navegador."),
    ]
    quickstarts = "".join(
        f'<li><a href="{escape(by_id[key]["href"])}" {cta_attrs("tool-quick-" + key, "tool_intro")}>'
        f'<span class="ts-quick-copy"><strong>{escape(title)}</strong><small>{escape(result)}</small></span>'
        '<span aria-hidden="true">↗</span></a></li>'
        for key, title, result in starts
    )
    format_labels = {"GEOJSON": "GeoJSON"}
    formats = "".join(f'<option value="{fmt}">{format_labels.get(fmt, fmt)}</option>' for fmt in [
        "DWG", "DXF", "STEP", "IGES", "IFC", "SHP", "GEOJSON", "PDF", "DOCX",
        "XLSX", "CSV", "JPEG", "WEBP", "SVG", "JSON", "TXT",
    ])
    referral_anchors = "".join(
        f'<span id="programa-indicacao-{kind}" aria-hidden="true"></span>'
        for kind in ("dwg", "bim", "planilhas")
    )
    main = f'''<main id="conteudo" class="tool-showcase">
<nav class="breadcrumbs container ts-crumb" aria-label="Navegação estrutural"><ol><li><a href="/">Início</a><span aria-hidden="true">/</span></li><li aria-current="page">Ferramentas</li></ol></nav>
<header class="ts-hero"><div class="container ts-hero-inner">
<div class="ts-hero-copy">
<p class="eyebrow">CONFENGE · Ferramentas grátis</p>
<h1>Ferramentas de engenharia <span>para começar grátis.</span></h1>
<p data-tool-job>Edite plantas, abra modelos, prepare mapas e confira orçamentos no navegador. Teste com um exemplo ou use seu próprio arquivo.</p>
<div class="ts-hero-actions"><a class="button button-primary" href="/ferramentas/planilhas/" {cta_attrs('tool-catalog-planilhas', 'tool_intro')}>Abrir planilhas de engenharia</a><a class="ts-hero-link" href="#ts-browser-title" {cta_attrs('tool-catalog-start', 'tool_intro')}>Buscar outras ferramentas</a><button type="button" class="ts-hero-link" id="meus-creditos" hidden>Minha conta e créditos</button><a class="ts-hero-link" href="/ferramentas/#programa-indicacao" data-referral-entry hidden {cta_attrs('tool-catalog-indicar', 'tool_intro')}>Ganhar créditos por indicação</a></div>
<p id="meus-creditos-status" role="status"></p>
{export_terms(public_intro=True)}
</div>
<nav class="ts-quickstart" aria-label="Comece por uma tarefa"><p>Para usar no dia a dia</p><ul>{quickstarts}</ul></nav>
</div></header>
<section class="ts-browser" aria-labelledby="ts-browser-title"><div class="container">
<div class="ts-browser-heading"><div><p class="ts-browser-kicker">Seu ponto de partida</p><h2 id="ts-browser-title">O que você precisa fazer?</h2></div>
<div class="ts-search" data-tool-search hidden><label for="ts-query">Buscar no catálogo</label><div class="ts-search-field"><svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4 4"/></svg><input type="search" id="ts-query" placeholder="Ex.: planilha, orçamento, viga, IFC" autocomplete="off" maxlength="120"><kbd aria-hidden="true">/</kbd><button type="button" data-search-clear hidden>Limpar</button></div><label class="ts-format-label" for="ts-format">Formato de arquivo<select id="ts-format"><option value="">Todos os formatos</option>{formats}</select></label></div></div>
<nav class="ts-jumps" aria-label="Grupos de ferramentas">{jumps}</nav>
</div></section>
<div class="container"><p class="ts-search-status" role="status" data-search-status></p></div>
<aside class="container tool-software-note" aria-label="Software sob encomenda">
<p class="tool-software-note__offer">Criamos softwares de engenharia sob encomenda</p>
<p>Não encontrou uma ferramenta para o seu jeito de calcular, conferir ou entregar? <a href="{SOFTWARE}" data-offer-exposure data-navigation-link="true" {cta_attrs('tool-catalog-engineering-software', 'related_resources')}>Ver o que podemos criar</a></p>
</aside>
{section_html}
<section class="container ts-how" id="como-funciona" aria-labelledby="ts-how-title">
<p class="ts-browser-kicker">Do primeiro resultado às próximas entregas</p>
<h2 id="ts-how-title">Comece grátis. Exporte quando precisar.</h2>
<ol class="ts-how-steps">
<li><strong>1. Use sempre que precisar</strong><p>Calcule, consulte e edite na tela sem pagar. No orçamento de obras, salve o projeto JSON grátis e reabra nesta ferramenta para continuar em outro dia.</p></li>
<li><strong>2. Exporte pela primeira vez</strong><p>Entre e confirme seu e-mail para usar suas 2 exportações grátis por mês. As cortesias renovam todo mês, não acumulam e são compartilhadas entre as ferramentas.</p></li>
<li><strong>3. Exporte novamente com créditos</strong><p>Cada exportação de resultado após a cortesia usa 1 crédito do mesmo saldo. Os projetos editáveis identificados como gratuitos continuam livres. Créditos avulsos não vencem. Você só precisa de saldo quando quiser emitir outro arquivo por créditos.</p></li>
</ol>
<p>{referral_anchors}<a href="/conteudos/ferramentas-gratis-creditos-indicacao/">Como usar as ferramentas grátis e ganhar créditos por indicação</a></p>
<div class="ts-pricing-heading" id="precos-exportacao"><div><h3>Quanto custa exportar depois da cortesia?</h3><p>Para exportar só de vez em quando, créditos avulsos não exigem assinatura.</p></div><a href="/termos-de-uso/#creditos-ferramentas">Condições de uso dos créditos</a></div>
<p class="ts-pricing-status" data-credit-pricing-status role="status">As opções de compra aparecem aqui quando estão disponíveis. Você pode continuar usando as ferramentas sem comprar.</p>
<noscript><p>Ative o JavaScript para consultar preços disponíveis e abrir a carteira. As condições de uso dos créditos podem ser lidas sem JavaScript.</p></noscript>
<ul class="ts-credit-grid" data-credit-packages aria-label="Opções de créditos para exportação" hidden></ul>
<p class="ts-pricing-note" data-credit-pricing-note hidden>Confira a forma de pagamento e o total antes de confirmar. Os créditos são liberados após a confirmação do pagamento.</p>
<div class="ts-how-questions">
<details><summary>“Ferramentas grátis” significa uso ilimitado?</summary><p>Você pode experimentar e consultar os resultados na tela sem pagar. Cada conta verificada tem 2 exportações grátis por mês. Novas exportações oficiais usam o saldo de créditos. Formatos editáveis que a ferramenta identifica como gratuitos continuam livres.</p></details>
<details><summary>Preciso comprar antes de testar?</summary><p>Não. Comece pela ferramenta e confira o resultado. A conta com e-mail confirmado é necessária para a exportação por créditos, inclusive para as cortesias mensais.</p></details>
<details><summary>Preciso de assinatura para exportar?</summary><p>Não. A conta gratuita não exige cartão. Depois das exportações de cortesia, você pode usar créditos avulsos, que não vencem.</p></details>
<details><summary>Recebo uma exportação grátis em cada ferramenta?</summary><p>Não. A conta tem 2 cortesias por mês para usar entre as ferramentas, sem acúmulo. Depois, o mesmo saldo de créditos serve para novas exportações nas ferramentas participantes.</p></details>
<details><summary>Qual arquivo vou receber?</summary><p>Cada ferramenta informa os formatos disponíveis junto às ações de exportação. Escolha pela tarefa ou pelo filtro de formato do catálogo e confira o resultado antes de exportar.</p></details>
</div>
<a class="button button-primary" href="#ts-browser-title" {cta_attrs('tool-pricing-start-free', 'tool_pricing')}>Escolher uma ferramenta e começar grátis</a>
</section>
<section class="container ts-learn" aria-labelledby="ts-learn-title">
<p class="ts-browser-kicker">Veja como chegar ao resultado</p><h2 id="ts-learn-title">Guias para usar no seu próximo trabalho</h2>
<ul class="ts-learn-grid">
<li><a href="/bim/guias/quantitativos-ifc-para-excel/" {cta_attrs('tool-guide-ifc-excel', 'tool_catalog')}><strong>Quantitativos IFC para Excel</strong><span>Entenda comprimentos, áreas e volumes antes de levar o modelo à planilha.</span></a></li>
<li><a href="/bim/guias/pdf-escaneado-para-dwg/" {cta_attrs('tool-guide-pdf-dwg', 'tool_catalog')}><strong>PDF escaneado para DWG</strong><span>Prepare a imagem, ajuste a escala e confira o desenho convertido.</span></a></li>
<li><a href="/cad/guias/escala-e-unidade-do-dwg/" {cta_attrs('tool-guide-dwg-scale', 'tool_catalog')}><strong>Escala e unidade do DWG</strong><span>Confira as medidas antes de editar ou aproveitar um desenho recebido.</span></a></li>
<li><a href="/bim/guias/dwg-para-ifc-paredes/" {cta_attrs('tool-guide-dwg-ifc', 'tool_catalog')}><strong>DWG em paredes IFC</strong><span>Escolha os eixos, confira as unidades e atribua altura e espessura às paredes.</span></a></li>
<li><a href="/bim/guias/medir-distancia-area-foto/" {cta_attrs('tool-guide-medir-foto', 'tool_catalog')}><strong>Medir em uma foto de obra</strong><span>Use uma medida conhecida no mesmo plano e confira distâncias e áreas.</span></a></li>
</ul>
</section>
<div class="container ts-end" id="metodo">
<h2>Do resultado na tela à entrega de engenharia</h2>
<p data-tool-decision>Comece pela tarefa que você tem em mãos e use um arquivo de exemplo quando houver. Nas ferramentas de contratos, o resultado separa fato, cálculo, inferência e o que ainda é desconhecido. Usar uma ferramenta não é etapa obrigatória para pedir um serviço.</p>
<div>
<p>Quando o resultado precisa virar trabalho de engenharia, a CONFENGE conduz do levantamento à entrega técnica:</p>
<ul>
<li><a href="/quantitativos-orcamento-obras/">Levantamento de quantitativos e orçamento</a> com memória de cálculo.</li>
<li><a href="/revisao-tecnica-projetos-engenharia/">Revisão técnica de projetos</a> com os achados localizados por documento e revisão.</li>
<li><a href="/compatibilizacao-projetos-engenharia/">Compatibilização de projetos</a> com as interferências registradas e os ajustes conduzidos com os autores.</li>
<li><a href="/projetos/">Projetos de engenharia por disciplina</a>.</li>
<li><a href="/avaliacao-imoveis-urbanos/">Avaliação profissional de imóveis</a>, em laudo ou análise preliminar conforme a finalidade.</li>
<li><a href="/servicos-obras-publicas/">Engenharia de contratos de obras públicas</a>.</li>
</ul>
<p>Conte o que precisa resolver, o local, o prazo e o que já tem, mesmo incompleto. A conversa inicial serve para preparar a proposta, com os trabalhos, as entregas, o prazo e os honorários.</p>
</div>
<a href="/triagem-tecnica/">Solicitar proposta</a>
<p>Responsável técnico: <a href="/especialista/tiago-jun-sasaki/">Engº Tiago Sasaki</a> · <a href="/triagem-tecnica/#corrigir-o-site">Encontrou um erro?</a></p>
<p><a href="/diagnostico-b2g-expansao/" data-cta-id="ferramentas-hub-diagnostico-expansao" data-cta-position="hub_tools" data-route-family="ferramentas" data-asset-id="ferramentas-hub" data-asset-family="tool" data-journey="operacao">Conhecer o Diagnóstico de Expansão no Mercado Público</a></p>
</div>
{share_panel(HUB, 'Ferramentas de engenharia online', 'catalogo', [])}
</main>'''
    if len(re.findall(r'<main\b[^>]*\bid="conteudo"', html)) != 1:
        raise ValueError("Missing or ambiguous catalogue main")
    html = re.sub(r'<main\b[^>]*\bid="conteudo"[^>]*>.*?</main>', lambda _: main, html, count=1, flags=re.S)
    html = re.sub(r'<script src="/assets/js/(?:tool-persist|tools-common)\.js"></script>\n?', "", html)
    html = re.sub(r'<link (?:href="/assets/editorial-tool.css" rel="stylesheet"|rel="stylesheet" href="/styles-tools.css")/>\n?', "", html)
    return html


def tool_page(html: str, item: dict, by_id: dict, updated: str) -> str:
    path, key, page = item["href"], item["id"], item["page"]
    updated = page.get("updated", updated)
    html, has_hero = hero_first_frame(html)
    html = set_head(html, path, page["title"], page["desc"], key, updated=updated, index=page.get("index", True),
                    expect_hero=has_hero)
    # Align the schema for this public tool page, not the dates of its
    # underlying example, evidence or reference material.
    def sync_date(block: re.Match) -> str:
        return re.sub(r'("dateModified"\s*:\s*")[^"]+(")', lambda m: m[1] + updated + m[2], block[0])
    html = re.sub(r'<script type="application/ld\+json">.*?</script>', sync_date, html, flags=re.S)
    if not page.get("export_terms", True):
        if "<!-- tool-showcase:export-terms -->" in html:
            raise ValueError(f"Unexpected credits panel on a tool without paid export: {path}")
    elif "<!-- tool-showcase:export-terms -->" in html:
        html = marker(html, "export-terms", export_terms(key), "")
    else:
        # Keep the introduction ahead of account conditions. This is a short
        # runtime-controlled note, not an authentication gate on tool use.
        end_h1 = html.index("</h1>", html.index("<main")) + len("</h1>")
        intro = re.match(r'\s*<p\b[^>]*>.*?</p>', html[end_h1:], flags=re.S)
        where = end_h1 + intro.end() if intro else end_h1
        html = html[:where] + "\n" + marker("", "export-terms", export_terms(key), "") + html[where:]
    if "brief" in page:
        # Keep existing form and scripting intact. The intro points to the real start control.
        if not re.search(r'\bid=["\x27]' + re.escape(page["start"]) + r'["\x27]', html):
            raise ValueError(f"Missing start fragment: {path}#{page['start']}")
        teaser = (f'<div class="tool-brief container"><div><p>{escape(page["brief"])}</p>'
                  f'<a href="#{page["start"]}" {cta_attrs(f"tool-start-{key}", "tool_intro")}>'
                  f'{escape(page.get("start_label", item["action"]))} <span aria-hidden="true">↗</span></a></div>{plate(item["art"], item["mark"])}</div>')
        if "<!-- tool-showcase:brief -->" in html:
            html = marker(html, "brief", teaser, "")
        else:
            # Modela and the contract tools have a distinct hero. The readiness
            # page starts with a block rather than a header; place after its H1.
            start = html.index("<main")
            end_h1 = html.index("</h1>", start) + len("</h1>")
            hero = re.search(r'<header\b[^>]*class="(?:mp-intro|tool-page-hero)"', html[start:end_h1])
            if key == "modela":
                where = html.index("</div></header>", end_h1)
            else:
                where = html.index("</header>", end_h1) + len("</header>") if hero else end_h1
            html = html[:where] + "\n" + marker("", "brief", teaser, "") + html[where:]
    # The actual results stay in the application. A nearby link points to
    # the public tool share card, never to a serialized result or file.
    if "brief" in page and "tool-result-share" not in html:
        action = "tool-credits" if key == "modela" else "btn-print"
        button = re.search(r'<button\b[^>]*\bid="' + action + r'"[^>]*>.*?</button>', html, re.S)
        if not button:
            raise ValueError(f"Result actions moved: {path}")
        link = '<a class="text-link tool-result-share" href="#tool-share-title">Compartilhar esta ferramenta</a>'
        html = html[:button.end()] + link + html[button.end():]
    html = re.sub(r'(<a\b[^>]*class="text-link tool-result-share"[^>]*>).*?(</a>)',
                  r'\1Compartilhar esta ferramenta\2', html)
    fragment = page.get("share_fragment")
    if fragment and not re.search(r'\bid=["\x27]' + re.escape(fragment) + r'["\x27]', html):
        raise ValueError(f"Missing example fragment: {path}#{fragment}")
    share = share_panel(
        path, item["title"], key, [by_id[ref] for ref in page["related"]], fragment,
        paid_export=page.get("export_terms", True),
    )
    if key in SOFTWARE_CONTEXT:
        share = (
            '<aside class="container tool-software-note" aria-label="Software sob encomenda">'
            '<p class="tool-software-note__offer">Criamos softwares de engenharia sob encomenda</p>'
            f'<p>{escape(SOFTWARE_CONTEXT[key])} '
            f'<a href="{SOFTWARE}" data-offer-exposure data-navigation-link="true" '
            f'{cta_attrs(f"tool-{key}-engineering-software", "related_resources")}>'
            'Ver o que podemos criar</a></p></aside>\n'
        ) + share
    return marker(html, "share", share, "</main>")


def rendered_pages(root: Path) -> dict[Path, str]:
    data = load_registry(root)
    by_id = {item["id"]: item for item in data["entries"]}
    result = {}
    hub = root / "ferramentas/index.html"
    result[hub] = catalogue(hub.read_text(encoding="utf-8"), data)
    for item in data["entries"]:
        if "page" in item:
            file = root / item["href"].lstrip("/") / "index.html"
            result[file] = tool_page(file.read_text(encoding="utf-8"), item, by_id, data["updated"])
    return result


def social_sources(output: Path) -> None:
    """Write deterministic share artwork sources for a browser to rasterize."""
    output.mkdir(parents=True, exist_ok=True)
    logo = base64.b64encode((ROOT / "assets/logo-confenge-white-500-1677038e.png").read_bytes()).decode()
    font = base64.b64encode((ROOT / "assets/archivo-var-latin-b19be0f7.woff2").read_bytes()).decode()
    css = (ROOT / "assets/tool-showcase/showcase.css").read_text(encoding="utf-8")
    entries = [
        ("catalogo", "Ferramentas de engenharia online", "DWG · BIM · Imóveis · Obras", "iso", "CAD / BIM"),
        *((item["id"], item["title"], item["format"], item["art"], item["mark"])
          for item in load_registry()["entries"] if "page" in item),
    ]
    for key, title, fmt, art, mark in entries:
        (output / f"{key}.html").write_text(f'''<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<style>{css}
@font-face{{font-family:Archivo;src:url(data:font/woff2;base64,{font}) format("woff2");font-weight:100 900}}
*{{box-sizing:border-box}}body{{margin:0;width:1200px;height:630px;color:#fff;font-family:Archivo,sans-serif;background:radial-gradient(ellipse at 85% 30%,#19675a,#0a273b 60%)}}
.cover{{height:100%;padding:66px 68px;display:grid;grid-template-columns:1.18fr 1fr;gap:34px;align-items:center;background-image:linear-gradient(#a0fbd00d 1px,transparent 1px),linear-gradient(90deg,#a0fbd00d 1px,transparent 1px);background-size:32px 32px}}
.wordmark{{display:block;width:234px;height:auto;margin-bottom:44px}}h1{{color:#fff;font-size:59px;line-height:1.04;letter-spacing:-.04em;margin:16px 0;font-weight:760;max-width:17ch}}p{{color:#baf8d7;font-size:20px;font-weight:700;letter-spacing:.055em}}
.cover .ts-plate{{border:1px solid #b0e9d482;border-radius:18px;background:#0e3140;padding:22px;box-shadow:0 20px 80px #03172380}}.cover .ts-plate svg{{height:200px}}.cover .ts-plate-label{{font-size:16px;left:18px;bottom:16px}}.origin{{font-size:17px;letter-spacing:.025em;color:#d3f6ed;margin-top:28px}}
</style><body><div class="cover"><div><img class="wordmark" src="data:image/png;base64,{logo}" alt="CONFENGE"><p>{escape(fmt)}</p>
<h1>{escape(title)}</h1><div class="origin">confenge.com.br</div></div>{plate(art, mark)}</div></body></html>''',
                                           encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", action="store_true")
    group.add_argument("--check", action="store_true")
    group.add_argument("--social-sources", type=Path)
    args = parser.parse_args()
    if args.social_sources:
        social_sources(args.social_sources)
        return 0
    changed = []
    for file, rendered in rendered_pages(ROOT).items():
        if file.read_text(encoding="utf-8") != rendered:
            changed.append(str(file.relative_to(ROOT)))
            if args.write:
                file.write_text(rendered, encoding="utf-8", newline="\n")
    if changed:
        print("Rendered" if args.write else "Tool catalogue drift", ", ".join(changed))
    return int(bool(changed) and args.check)


if __name__ == "__main__":
    raise SystemExit(main())
