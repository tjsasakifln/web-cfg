"""Brand contract gates for CONFENGE value communication."""

from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.site.brand import (  # noqa: E402
    approved_cases,
    commercial_pages,
    find_forbidden_in_text,
    load_brand,
    load_cases,
    load_proof,
    public_proof_claims,
    validate_brand_contract,
)


def test_brand_contract_valid():
    result = validate_brand_contract()
    assert result["ok"], result["errors"]


def test_public_proof_only_verified():
    claims = public_proof_claims()
    assert claims, "expected at least one public verified claim"
    for c in claims:
        assert c["status"] == "VERIFIED"
        assert c["public_allowed"] is True


def test_no_approved_fabricated_cases():
    cases = load_cases()
    for c in cases.get("cases") or []:
        if c.get("public_status") == "APPROVED":
            assert c.get("client_authorized") is True
            assert c.get("outcome")
    # Currently zero approved is OK
    assert approved_cases() == []


def _visible_home_text(html: str) -> str:
    """Texto que uma pessoa le na home: sem script, style, svg e sem tags."""
    import html as _h

    stripped = re.sub(r"(?is)<(script|style|svg|noscript)[^>]*>.*?</\1>", " ", html)
    stripped = re.sub(r"(?s)<!--.*?-->", " ", stripped)
    return _h.unescape(re.sub(r"<[^>]+>", " ", stripped))


class _MetadataParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_head = False
        self.head_count = 0
        self.head_end_count = 0
        self.metas: list[tuple[bool, list[tuple[str, str | None]]]] = []

    def handle_starttag(self, tag, attrs):
        if tag == "head":
            self.in_head = True
            self.head_count += 1
        elif tag == "meta":
            self.metas.append((self.in_head, attrs))

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False
            self.head_end_count += 1


def _unique_head_meta_content(html: str, key: str, *, attribute: str = "property") -> str:
    """Leia um metadado único no head sem depender da ordem dos atributos."""
    assert attribute in ("name", "property"), "unsupported metadata selector"
    parser = _MetadataParser()
    parser.feed(html)
    parser.close()
    assert parser.head_count == parser.head_end_count == 1, "expected exactly one complete head"
    matches = [
        (in_head, attrs)
        for in_head, attrs in parser.metas
        if (attribute, key) in attrs
    ]
    assert len(matches) == 1, f"expected exactly one {key}, got {len(matches)}"
    in_head, attrs = matches[0]
    assert in_head, f"{key} must be inside head"
    assert [value for name, value in attrs if name == attribute] == [key]
    other_attribute = "property" if attribute == "name" else "name"
    assert not any(name == other_attribute for name, _ in attrs), f"ambiguous selector for {key}"
    content = [value for name, value in attrs if name == "content"]
    assert (
        len(content) == 1 and isinstance(content[0], str) and content[0].strip()
    ), f"missing or duplicate content for {key}"
    return content[0]


def _assert_unique_meta_content(html: str, property_name: str, expected: str) -> None:
    """A representação dos atributos pode variar; unicidade e valor são exatos."""
    assert _unique_head_meta_content(html, property_name) == expected


def test_metadata_contract_accepts_attribute_order_and_html_serialization():
    expected = "Projetos & serviços de engenharia"
    for meta in (
        '<meta content="Projetos &amp; serviços de engenharia" property="og:title"/>',
        "<meta property='og:title' content='Projetos &amp; serviços de engenharia'>",
        '<META PROPERTY="og:title" data-extra="ok" CONTENT="Projetos &amp; serviços de engenharia">',
    ):
        _assert_unique_meta_content(f"<head>{meta}</head><body></body>", "og:title", expected)


def test_metadata_contract_rejects_missing_duplicate_or_wrong_values():
    correct = '<meta property="og:title" content="Mensagem atual">'
    invalid = (
        "<head></head>",
        '<head><meta property="og:title" content="Mensagem anterior"></head>',
        f"<head>{correct}{correct}</head>",
        '<head><meta property="og:title" content="Mensagem atual" content="Outra"></head>',
        '<head><meta property="og:title" property="outra" content="Mensagem atual"></head>',
        '<head><meta property="og:title"></head>',
        f"<head></head><body>{correct}</body>",
        f"<head>{correct}</head><head></head>",
    )
    for html in invalid:
        try:
            _assert_unique_meta_content(html, "og:title", "Mensagem atual")
        except AssertionError:
            continue
        raise AssertionError(f"invalid metadata accepted: {html}")


def test_home_has_canonical_copy():
    brand = load_brand()
    hero = brand["hero"]
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    visible = re.sub(r"\s+", " ", _visible_home_text(html)).strip()
    # CAMPANHA-CONFENGE-20261003: a fonte institucional acompanha a home
    # editorial vigente. O contrato protege a proposta de valor que a pessoa
    # realmente encontra — competências, empresa, proposta e o acesso
    # específico a obras públicas — sem exigir na home a taxonomia histórica
    # de ofertas ou as situações comerciais de campanhas anteriores.
    for key in ("eyebrow", "h1", "subheadline", "cta_primary", "cta_secondary"):
        assert hero[key] in visible, key
    assert brand["positioning"]["org_description"] in html
    _assert_unique_meta_content(html, "og:title", hero["og_title"])

    for section_id in (
        "como-conduzimos",
        "entregas",
        "contextos",
        "servicos-complementares",
        "sobre-a-confenge",
        "solicitar-proposta",
        "contato",
    ):
        assert f'id="{section_id}"' in html, section_id

    for public_front in (
        "/projetos/",
        "/quantitativos-orcamento-obras/",
        "/inspecao-diagnostico-edificacoes/",
        "/assistencia-tecnica-pericial-engenharia/",
        "/servicos/#servico-avaliacao",
        "/seguranca-trabalho-apoio-tecnico/",
        "/servicos-obras-publicas/",
    ):
        assert f'href="{public_front}"' in html, public_front

    projects = (ROOT / "projetos" / "index.html").read_text(encoding="utf-8")
    for project_url in ("/projetos/estruturas/", "/projetos/instalacoes/", "/projetos/infraestrutura/", "/projetos/coordenacao-multidisciplinar/"):
        assert f'href="{project_url}"' in projects, project_url

    assert 'href="#contato"' in html
    assert 'href="/projetos/"' in html
    assert 'href="/servicos-obras-publicas/"' in html
    assert "B2G" not in _visible_home_text(html)
    assert 'name="diagnostico-b2g"' in html
    assert 'id="estagio"' in html
    assert 'id="urgencia"' in html
    assert 'data-form-multistep="true"' in html
    assert "enviar documentos para análise" not in html.lower()
    assert "Sem CTA genérico" not in html


def test_offer_pages_exist_with_canonical():
    brand = load_brand()
    for o in brand["offers"]:
        rel = o["url"].strip("/") + "/index.html"
        path = ROOT / rel
        assert path.exists(), rel
        html = path.read_text(encoding="utf-8")
        assert f'rel="canonical" href="https://confenge.com.br{o["url"]}"' in html or f'href="https://confenge.com.br{o["url"]}"' in html
        assert o["name"] in html
        assert o["headline"] in html
        assert "application/ld+json" in html
        assert "extra-cli" not in html.lower()


def test_service_directory_names_distinct_jobs_in_rendered_copy_and_schema():
    page = (ROOT / "servicos" / "index.html").read_text(encoding="utf-8")
    assert 'id="services-title">Serviços de engenharia para decidir o que construir, corrigir ou contestar</h1>' in page
    graph = []
    for text in re.findall(r'<script type="application/ld\+json">([\s\S]*?)</script>', page):
        graph.extend(json.loads(text).get("@graph", []))
    directory = next(item for item in graph if item.get("@type") == "ItemList")
    items = {x["url"]: x["name"] for x in directory["itemListElement"]}
    assert items["https://confenge.com.br/revisao-tecnica-projetos-engenharia/"] == "Revisão técnica de projetos"
    assert items["https://confenge.com.br/compatibilizacao-projetos-engenharia/"] == "Compatibilização de projetos"
    assert items["https://confenge.com.br/inteligencia/"] == "Inteligência de mercado sob encomenda"


def test_public_works_openings_distinguish_stage_and_use_relevant_proof_and_tools():
    works = (ROOT / "servicos-obras-publicas" / "index.html").read_text(encoding="utf-8")
    problems = (ROOT / "problemas-que-resolvemos" / "index.html").read_text(encoding="utf-8")
    tools = (ROOT / "ferramentas" / "index.html").read_text(encoding="utf-8")
    hero = works.split('class="svc-open"', 1)[1].split("</section>", 1)[0]
    assert "Antes da disputa" in hero and "Na execução" in hero
    assert 'href="#situacao-edital"' in hero and 'href="#situacao-orgao"' in hero
    assert 'href="/servicos-obras-publicas/#exemplo-demonstrativo">Veja um dossiê demonstrativo' in hero
    assert 'id="exemplo-demonstrativo"' in works
    assert 'href="/ferramentas/#obras">ferramentas para obras e contratos' in problems
    assert 'id="obras"' in tools


def test_contract_defense_headline_matches_visible_h1():
    offer = next(o for o in load_brand()["offers"] if o["id"] == "contract-defense")
    html = (ROOT / offer["url"].strip("/") / "index.html").read_text(encoding="utf-8")
    headings = re.findall(r"(?is)<h1\b[^>]*>(.*?)</h1>", html)
    assert len(headings) == 1, "contract defense must have exactly one h1"
    visible_h1 = re.sub(r"\s+", " ", _visible_home_text(headings[0])).strip()
    assert visible_h1 == offer["headline"]


def test_forbidden_phrases_on_commercial_pages():
    brand = load_brand()
    phrases = brand["forbidden_phrases"]
    pages = [
        ROOT / "index.html",
        ROOT / "diretoria-b2g" / "index.html",
        ROOT / "diagnostico-b2g-360" / "index.html",
        ROOT / "bid-room-licitacoes-obras" / "index.html",
        ROOT / "defesa-margem-contratos-publicos" / "index.html",
        ROOT / "inteligencia" / "index.html",
        ROOT / "radar" / "index.html",
        ROOT / "llms.txt",
    ]
    failures = []
    for p in pages:
        text = p.read_text(encoding="utf-8")
        hits = find_forbidden_in_text(text, phrases)
        # allow methodology page to discuss limits; commercial pages must be clean
        if hits:
            failures.append(f"{p.relative_to(ROOT)}: {hits}")
    assert not failures, failures


def test_org_description_consistent():
    brand = load_brand()
    org = brand["positioning"]["org_description"]
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert org in html
    shell = (ROOT / "scripts" / "pseo" / "html_shell.py").read_text(encoding="utf-8")
    # shell loads brand dynamically — ensure fallback matches thesis
    assert "Diretoria B2G" in shell or "org_description" in shell


def _home_whatsapp_links(html: str) -> list[tuple[str, str]]:
    """Cada link do WhatsApp da home com a tag de abertura e o texto decodificado."""
    import urllib.parse

    out = []
    for match in re.finditer(r"<a\b[^>]*wa\.me/5548988344559([^\"']*)[^>]*>", html):
        query = match.group(1).replace("&amp;", "&").lstrip("?")
        text = urllib.parse.parse_qs(query).get("text", [""])[0]
        out.append((match.group(0), text))
    return out


def test_whatsapp_contextual_on_home():
    """Todo canal de WhatsApp da home tem de chegar com contexto.

    Regra substituida (campanha 2026-09-10): a versao anterior exigia UMA de
    quatro frases congeladas de obra publica ("problema urgente", "decisao
    critica"). Isso obrigava o canal GERAL da home a declarar contrato publico,
    reclassificando a disciplina de quem chega com projeto, pericia ou seguranca
    do trabalho -- o proprio defeito que a campanha corrige.

    A regra que entra e mais forte, nao mais frouxa: em vez de UM link com uma
    frase especifica, TODOS os links precisam ser contextuais, seja pelo texto
    pre-escrito, seja porque o script preenche a mensagem com a situacao que o
    visitante acabou de escolher.
    """
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    links = _home_whatsapp_links(html)
    assert links, "a home precisa de pelo menos um canal de WhatsApp"

    for tag, text in links:
        scripted = "data-situation-whatsapp" in tag
        assert scripted or text.strip(), f"canal sem contexto: {tag[:120]}"

    prefilled = [text for _tag, text in links if text.strip()]
    assert prefilled, "nenhum canal chega com mensagem escrita"
    # O contexto tem de nomear a situacao em palavras do visitante, sem prender
    # a home a uma unica disciplina.
    assert any(
        re.search(r"projeto|servi[çc]o de engenharia|situa[çc][ãa]o t[ée]cnica|obra|im[óo]vel|per[íi]cia", t, re.I)
        for t in prefilled
    ), prefilled


def test_radar_not_empty_wave_message():
    html = (ROOT / "radar" / "index.html").read_text(encoding="utf-8")
    assert "nenhum item publicado nesta onda" not in html.lower()
    assert "noindex" in html
    assert "Configurar meu radar" in html or "configurar meu radar" in html.lower()
    assert "preview (revisão)" not in html.lower()
    # Must survive build:site — source template in build.py
    build_src = (ROOT / "scripts" / "pseo" / "build.py").read_text(encoding="utf-8")
    assert "Configurar meu radar de oportunidades" in build_src
    assert "Radar evergreen de oportunidades" not in build_src


def test_inteligencia_hub_decision_copy():
    html = (ROOT / "inteligencia" / "index.html").read_text(encoding="utf-8")
    assert "Pesquisa de mercado para escolher clientes, canais, produtos e movimentos com mais clareza." in html
    assert "A CONFENGE transforma registros públicos e pesquisa documental em recortes úteis" in html
    expected_offers = {
        "/inteligencia/orgaos/": "Mapear clientes, distribuidores e parceiros",
        "/inteligencia/mercados/": "Avaliar mercado, expansão e produtos",
        "/inteligencia/concorrencia/": "Analisar concorrentes, carteiras e empresas",
        "/inteligencia/acompanhamento/": "Acompanhar oportunidades e mudanças relevantes",
        "/inteligencia/precos/": "Pesquisar referências comparáveis",
        "/inteligencia/pesquisa-sob-encomenda/": "Contratar pesquisa sob encomenda",
    }
    for href, label in expected_offers.items():
        assert f'href="{href}">{label}</a>' in html
    assert "critérios de evidência" not in html.lower()
    assert "revisão editorial" not in html.lower()
    assert "sem ranking proprietário" not in html.lower()
    build_src = (ROOT / "scripts" / "pseo" / "build.py").read_text(encoding="utf-8")
    assert "Pesquisa de mercado para escolher clientes, canais, produtos e movimentos com mais clareza." in build_src
    assert "A CONFENGE transforma registros públicos e pesquisa documental em recortes úteis" in build_src
    assert "critérios de evidência" not in build_src
    assert "sem ranking proprietário" not in build_src


def _llms_positioning_errors(text: str) -> set[str]:
    lower = text.lower()
    errors = set()
    if not re.search(r"obras? públicas? e privadas?", lower):
        errors.add("corporate_public_private_scope_missing")
    if "https://confenge.com.br/servicos/" not in text:
        errors.add("corporate_services_missing")
    if "obras públicas são uma especialidade" not in lower or "/servicos-obras-publicas/" not in text:
        errors.add("legitimate_public_works_vertical_missing")
    if not all(
        path in text
        for path in (
            "/servicos/#servico-projeto",
            "/servicos/#servico-diagnostico",
            "/servicos/#servico-pericia",
            "/servicos/#servico-sst",
            "/quantitativos-orcamento-obras/",
            "/entregas/",
        )
    ):
        errors.add("service_or_delivery_path_missing")
    if not all(audience in lower for audience in ("pessoas físicas", "condomínios", "empresas", "órgãos públicos")):
        errors.add("inclusive_audience_missing")
    if "tiago.sasaki@confenge.com.br" not in lower or "+55 48 98834-4559" not in text:
        errors.add("direct_contact_missing")
    if "não recebe arquivos" not in lower or "não conclui contratação" not in lower:
        errors.add("contact_boundary_missing")
    if "exclusivamente obras públicas" in lower or "somente construtoras" in lower:
        errors.add("corporate_scope_narrowed_to_b2g")
    return errors


def test_llms_positioning():
    text = (ROOT / "llms.txt").read_text(encoding="utf-8")
    assert _llms_positioning_errors(text) == set()
    assert "Diretoria Fracionada para o Mercado Público" in text
    assert "/diretoria-b2g/" in text
    assert "lance ótimo" not in text.lower() or "não" in text.lower()
    assert "extra-cli" not in text.lower()

    catalog = (ROOT / "entregas" / "index.html").read_text(encoding="utf-8")
    cards = re.findall(
        r'<article\b[^>]*data-public-state="PUBLISHED"[^>]*>(.*?)</article>',
        catalog,
        re.I | re.S,
    )
    assert len(cards) == 8
    for card in cards:
        name = re.search(r"<h2\b[^>]*>([^<]+)</h2>", card, re.I)
        price = re.search(r'class="vitrine-item__price"[\s\S]*?<strong>(R\$\s*[\d.]+)</strong>', card, re.I)
        assert name and price
        assert name.group(1).strip() in text
        assert price.group(1).strip() in text


def test_llms_scope_guard_rejects_b2g_only_but_accepts_a_legitimate_vertical():
    b2g_only = """
    # CONFENGE
    Consultoria exclusivamente para obras públicas e somente construtoras.
    Serviços: https://confenge.com.br/servicos-obras-publicas/
    """
    assert "corporate_public_private_scope_missing" in _llms_positioning_errors(b2g_only)
    assert "corporate_scope_narrowed_to_b2g" in _llms_positioning_errors(b2g_only)

    current = (ROOT / "llms.txt").read_text(encoding="utf-8")
    assert "legitimate_public_works_vertical_missing" not in _llms_positioning_errors(current)
    assert "corporate_scope_narrowed_to_b2g" not in _llms_positioning_errors(current)


def test_sitemap_includes_offers():
    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    for path in (
        "/diagnostico-b2g-360/",
        "/diretoria-b2g/",
        "/bid-room-licitacoes-obras/",
        "/defesa-margem-contratos-publicos/",
    ):
        assert f"https://confenge.com.br{path}" in sm


def test_pillar_urls_preserved():
    for slug in (
        "medicoes-glosas-obras-publicas",
        "aditivos-obras-publicas",
        "reequilibrio-obras-publicas",
        "defesa-tecnica-contratos-publicos",
        "acompanhamento-contratos-obras",
        "atrasos-prorrogacao-obras-publicas",
        "diagnostico-pre-licitacao",
        "auditoria-orcamento-licitacao",
    ):
        p = ROOT / slug / "index.html"
        assert p.exists()
        html = p.read_text(encoding="utf-8")
        assert f"https://confenge.com.br/{slug}/" in html
        # The bridge to the recurring offer survives either as the legacy
        # `.commercial-bridge` card or, on a recomposed pillar (2026-09-17), as
        # the subordinate line tagged `data-cta-position="pillar_bridge"`.
        assert "commercial-bridge" in html or 'data-cta-position="pillar_bridge"' in html


def test_content_not_overwhelmed_by_sales_copy():
    """Technical guides must retain informational focus — sample check."""
    sample = ROOT / "conteudos"
    if not sample.exists():
        return
    guides = list(sample.glob("*/index.html"))[:5]
    for g in guides:
        html = g.read_text(encoding="utf-8")
        # guides should not become pure sales landing pages
        sales_markers = html.lower().count("diagnosticar minha operação")
        assert sales_markers <= 3, f"{g} over-commercialized"


def test_home_jsonld_matches_corporate_positioning_and_preserves_b2g_services():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    m = re.search(r'<script type="application/ld\+json">(\{.*?\})</script>', html, re.S)
    assert m, "jsonld missing"
    data = json.loads(m.group(1))
    graph = data.get("@graph", [])
    org = next(n for n in graph if n.get("@type") == "Organization")
    person = next(n for n in graph if n.get("@type") == "Person")
    assert org["description"] == load_brand()["positioning"]["org_description"]
    assert person["jobTitle"] == "Engenheiro Civil e Engenheiro de Segurança do Trabalho"
    assert "consultor B2G" not in person["jobTitle"]
    service_urls = {n.get("url") for n in graph if n.get("@type") == "Service"}
    assert "https://confenge.com.br/diretoria-b2g/" in service_urls
    assert "https://confenge.com.br/bid-room-licitacoes-obras/" in service_urls


if __name__ == "__main__":
    tests = [v for k, v in list(globals().items()) if k.startswith("test_") and callable(v)]
    failed = 0
    for t in tests:
        try:
            t()
            print("OK", t.__name__)
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print("FAIL", t.__name__, exc)
    sys.exit(1 if failed else 0)
