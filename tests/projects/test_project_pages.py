from __future__ import annotations

import importlib.util
import json
import re
import unittest
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/projects/project-pages.v1.json"
RENDERER = ROOT / "scripts/site/render_project_pages.py"


def load_renderer():
    spec = importlib.util.spec_from_file_location("render_project_pages", RENDERER)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ProjectHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: set[str] = set()
        self.links: list[dict[str, str | None]] = []
        self.images: list[dict[str, str | None]] = []
        self.h1 = 0
        self.main = 0
        self.jsonld: list[str] = []
        self._jsonld = False
        self._jsonld_buffer: list[str] = []
        self._link: dict[str, str | None] | None = None

    def handle_starttag(self, tag: str, attrs) -> None:
        attributes = dict(attrs)
        if attributes.get("id"):
            self.ids.add(attributes["id"])
        if tag == "a":
            attributes["text"] = ""
            self.links.append(attributes)
            self._link = attributes
        elif tag == "img":
            self.images.append(attributes)
        elif tag == "h1":
            self.h1 += 1
        elif tag == "main":
            self.main += 1
        elif tag == "script" and attributes.get("type") == "application/ld+json":
            self._jsonld = True
            self._jsonld_buffer = []

    def handle_data(self, data: str) -> None:
        if self._link is not None:
            self._link["text"] = str(self._link["text"]) + data
        if self._jsonld:
            self._jsonld_buffer.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a":
            self._link = None
        if tag == "script" and self._jsonld:
            self.jsonld.append("".join(self._jsonld_buffer))
            self._jsonld = False


class TestProjectPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.payload = json.loads(DATA.read_text(encoding="utf-8"))
        cls.pages = cls.payload["pages"]
        cls.renderer = load_renderer()
        cls.rendered = cls.renderer.render_pages()

    def test_contract_has_expected_unique_routes(self) -> None:
        routes = [page["route"] for page in self.pages]
        self.assertEqual(18, len(routes))
        self.assertEqual(len(routes), len(set(routes)))
        self.assertIn("/projetos/", routes)
        self.assertIn("/projetos/estruturas/", routes)
        self.assertIn("/projetos/instalacoes/", routes)
        self.assertIn("/projetos/infraestrutura/", routes)
        self.assertIn("/projetos/coordenacao-multidisciplinar/", routes)

    def test_renderer_is_deterministic_and_sources_are_current(self) -> None:
        self.assertEqual(self.rendered, self.renderer.render_pages())
        for route, source in self.rendered.items():
            path = ROOT / route.strip("/") / "index.html"
            self.assertTrue(path.is_file(), route)
            self.assertEqual(source, path.read_text(encoding="utf-8"), route)

    def test_purchase_questions_link_to_the_distinct_service_routes(self) -> None:
        expected = {
            "/projetos/": [
                "/projetos-complementares-engenharia/",
                "/revisao-tecnica-projetos-engenharia/",
                "/compatibilizacao-projetos-engenharia/",
            ],
            "/projetos/coordenacao-multidisciplinar/": [
                "/compatibilizacao-projetos-engenharia/",
            ],
        }
        for route, paths in expected.items():
            source = self.rendered[route]
            questions = source.split('id="duvidas-contratacao"', 1)[1].split("</section>", 1)[0]
            parser = ProjectHTMLParser()
            parser.feed(questions)
            self.assertEqual(paths, [link["href"] for link in parser.links])
            self.assertTrue(all((ROOT / path.strip("/") / "index.html").is_file() for path in paths))
            modified = next(page for page in self.pages if page["route"] == route)["modified_at"]
            self.assertGreaterEqual(modified, "2026-11-28")
            self.assertIn(f'"dateModified":"{modified}"', source)
        coordination = self.rendered["/projetos/coordenacao-multidisciplinar/"]
        self.assertIn("acompanha as decisões ao longo das revisões", coordination)
        self.assertIn("A compatibilização cruza as peças disponíveis", coordination)

    def test_discipline_questions_reach_house_offer_review_and_responsible(self) -> None:
        house = ["/projetos-prontos/#monte-seu-projeto", "/projetos-prontos/condicoes/"]
        responsible = ["/especialista/tiago-jun-sasaki/"]
        review = [
            "/revisao-tecnica-projetos-engenharia/",
            "/compatibilizacao-projetos-engenharia/",
            "/quantitativos-orcamento-obras/",
        ]
        # A house price question goes first to the page that owns that search.
        residential = ["/projeto-estrutural-residencial/"]
        existing = ["/laudo-estrutural/", "/reforco-estrutural/"]
        expected = {
            "/projeto-estrutural-concreto-armado/": residential + house + responsible + review + existing,
            "/projeto-estrutura-metalica/": responsible + review + existing,
            "/projeto-eletrico/": house + responsible + review,
            "/projeto-hidrossanitario/": house + responsible + review,
            "/edificacoes/": ["/projetos-prontos/condicoes/"],
        }
        for route, paths in expected.items():
            with self.subTest(route=route):
                source = self.rendered[route]
                questions = source.split('id="duvidas-contratacao"', 1)[1].split("</section>", 1)[0]
                parser = ProjectHTMLParser()
                parser.feed(questions)
                self.assertEqual(paths, [link["href"] for link in parser.links])
                for path in paths:
                    target = urlsplit(path)
                    self.assertTrue((ROOT / target.path.strip("/") / "index.html").is_file(), path)
                    if target.fragment:
                        page = (ROOT / target.path.strip("/") / "index.html").read_text(encoding="utf-8")
                        rendered_page = self.rendered.get(target.path, page)
                        self.assertIn(f'id="{target.fragment}"', rendered_page, path)
                modified = next(page for page in self.pages if page["route"] == route)["modified_at"]
                self.assertGreaterEqual(modified, "2026-11-28")
                self.assertIn(f'"dateModified":"{modified}"', source)
                self.assertNotIn("—", questions)
                self.assertNotIn("–", questions)
        # The house offer keeps its own published price: discipline pages link to it, never repeat it.
        # The analysed-volume credential is the only BRL amount these pages may carry.
        for page in self.pages:
            route = page["route"]
            volume = (
                '<span data-credential-id="person-analyzed-volume">'
                "mais de R$ 700 milhões em obras e projetos analisados</span>"
            )
            source = self.rendered[route]
            if route != "/empresa/":
                self.assertEqual(1, source.count(volume), route)
            # The fixed-price band (2026-12-30) is the other place where amounts appear.
            source = re.sub(r"<!-- (oferta-direta(?:-linha)?):inicio -->.*?<!-- \1:fim -->", "", source, flags=re.S)
            plain = unescape(re.sub(r"<[^>]+>", " ", source.replace(volume, "", 1)))
            self.assertNotIn("R$", plain, route)
            self.assertNotIn("/m²", plain, route)
        for route in (
            "/projeto-estrutural-concreto-armado/",
            "/projeto-estrutura-metalica/",
            "/projeto-eletrico/",
            "/projeto-hidrossanitario/",
        ):
            with self.subTest(route=route, block="related"):
                related = self.rendered[route].split('id="relacionadas"', 1)[1].split("</section>", 1)[0]
                self.assertIn('href="/projetos-complementares-engenharia/"', related)
                self.assertIn('href="/revisao-tecnica-projetos-engenharia/"', related)
                self.assertIn("Referências normativas", self.rendered[route])
        electrical = self.rendered["/projeto-eletrico/"]
        self.assertNotIn("média ou alta tensão", electrical)
        team = (
            "Média tensão, entrada de energia e subestação são conduzidas por equipe de engenharia "
            "coordenada pela CONFENGE, com o engenheiro eletricista responsável e a ART da atividade "
            "identificados na proposta."
        )
        electrical_page = next(page for page in self.pages if page["route"] == "/projeto-eletrico/")
        self.assertIn(team, electrical_page["summary"])
        art = next(q for q in electrical_page["questions"] if q["question"] == "Quem assina o projeto e emite a ART?")
        self.assertIn(team, art["answer"])
        self.assertNotIn("Entradas e subestações quando aplicáveis", electrical)
        self.assertIn("com engenheiro eletricista e ART identificados na proposta", electrical)

    def test_semantics_capture_and_schema(self) -> None:
        for page in self.pages:
            with self.subTest(route=page["route"]):
                source = self.rendered[page["route"]]
                parser = ProjectHTMLParser()
                parser.feed(source)
                self.assertEqual(1, parser.main)
                self.assertEqual(1, parser.h1)
                self.assertIn("contato-projetos", parser.ids)
                self.assertIn("conteudo", parser.ids)
                self.assertTrue(all(image.get("alt") for image in parser.images))
                project_ctas = [
                    link for link in parser.links
                    if link.get("data-event-name") == "project_cta_click"
                ]
                self.assertEqual(5, len(project_ctas))
                self.assertTrue(all(link.get("data-cta-id") for link in project_ctas))
                self.assertTrue(all(link.get("data-cta-position") for link in project_ctas))
                self.assertIn('<summary aria-label="Menu">', source)
                self.assertLess(
                    source.index('<div class="pp-actions">'),
                    source.index('<p class="pp-summary">'),
                    "primary project CTA must precede supporting summary copy",
                )
                menu_routes = {
                    item["href"] for item in self.renderer.load_brand()["navigation"]["desktop"]
                }
                active_header = [
                    link["href"] for link in parser.links
                    if link.get("aria-current") == "page" and link.get("href") in menu_routes
                ]
                active_route = self.renderer._active_header_route(page)
                if page["route"] == "/como-trabalhamos/":
                    self.assertEqual(active_route, "/conteudos/")
                self.assertEqual(active_header, [active_route, active_route] if active_route in menu_routes else [])
                if page["route"] == "/empresa/":
                    self.assertNotIn("/empresa/", menu_routes)
                    self.assertTrue(any(link.get("href") == "/empresa/" and link.get("data-cta-position") == "header_utility" for link in parser.links))
                whatsapp = [
                    link for link in parser.links
                    if str(link.get("href", "")).startswith("https://wa.me/")
                    # The fixed-price band (2026-12-30) has its own contextual link.
                    and link.get("data-cta-id") != "oferta-direta-whatsapp"
                ]
                self.assertEqual(2, len(whatsapp))
                self.assertEqual({"hero", "final"}, {link.get("data-cta-position") for link in whatsapp})
                self.assertEqual(whatsapp[0]["href"], whatsapp[1]["href"])
                for link in whatsapp:
                    self.assertEqual("whatsapp_click", link.get("data-event-name"))
                    journey = "projeto" if page.get("service_type") else "outro"
                    if page["id"] == "structural-report":
                        journey = "obra"  # estrutura existente: mesma jornada da inspeção
                    self.assertEqual(journey, link.get("data-journey"))
                    self.assertEqual(page["id"], link.get("data-route-family"))
                self.assertEqual(1, len(parser.jsonld))
                graph = json.loads(parser.jsonld[0])["@graph"]
                types = {item["@type"] for item in graph}
                page_type = "AboutPage" if page["route"] == "/empresa/" else "WebPage"
                self.assertIn(page_type, types)
                self.assertIn("BreadcrumbList", types)
                webpage = next(item for item in graph if item["@type"] == page_type)
                if page_type == "AboutPage":
                    self.assertEqual({"@id": "https://confenge.com.br/#organization"}, webpage["about"])
                self.assertEqual(
                    page.get("published_at", self.payload["published_at"]),
                    webpage["datePublished"],
                )
                self.assertEqual(
                    page.get("modified_at", self.payload["modified_at"]),
                    webpage["dateModified"],
                )
                self.assertIn(
                    f'datetime="{page.get("modified_at", self.payload["modified_at"])}"',
                    source,
                )
                self.assertIn('href="/servicos/"', source)
                self.assertIn('href="/servicos-obras-publicas/"', source)
                if page.get("service_type"):
                    self.assertIn("Service", types)

    def test_proposal_reaches_canonical_form_with_contextual_attributes(self) -> None:
        # SEO uses one clean destination; public context belongs in data-*
        # and is exercised with the runtime listener in the attribution suite.
        for page in self.pages:
            with self.subTest(route=page["route"]):
                parser = ProjectHTMLParser()
                parser.feed(self.rendered[page["route"]])
                # Same label, same destination: header, hero and the call after the
                # deliverables open the on-page contact section; only the final link
                # leaves for the canonical form and says so.
                for position, href, label in (
                    ("hero", "/#contato", "Solicitar proposta"),
                    ("after-deliverables", "/#contato", "Solicitar proposta"),
                    ("final", "/#contato", "Preencher a solicitação de proposta"),
                ):
                    link = next(link for link in parser.links if link.get("data-cta-id") == f"{page['id']}-{position}")
                    self.assertEqual(href, link["href"])
                    self.assertEqual(label, link["text"].strip())
                    self.assertEqual(position, link.get("data-cta-position"))
                    journey = "projeto" if page.get("service_type") else "outro"
                    if page["id"] == "structural-report":
                        journey = "obra"  # estrutura existente: mesma jornada da inspeção
                    self.assertEqual(journey, link.get("data-journey"))
                    self.assertEqual(page.get("whatsapp_context") or page["breadcrumb"].lower(), link.get("data-tema"))
                    self.assertEqual(page["id"], link.get("data-route-family"))
                    self.assertEqual(page["id"], link.get("data-asset-id"))
                    self.assertEqual(page["route"], link.get("data-origem"))
                header = next(link for link in parser.links if link.get("data-cta-id") == "project-header")
                self.assertEqual("#contato-projetos", header["href"])
                journey = "projeto" if page.get("service_type") else "outro"
                if page["id"] == "structural-report":
                    journey = "obra"
                self.assertEqual(journey, header.get("data-journey"))

    def test_editorial_contact_context_cannot_inject_link_attributes(self) -> None:
        page = dict(self.pages[0], whatsapp_context='elétrica & água "especial" <teste>')
        source = self.renderer._contact_section(page)
        parser = ProjectHTMLParser()
        parser.feed(source)
        contact = next(link for link in parser.links if link.get("data-cta-id") == f"{page['id']}-final")
        self.assertEqual("/#contato", contact["href"])
        self.assertEqual(page["whatsapp_context"], contact["data-tema"])
        self.assertNotIn("<teste>", source)

    def test_project_hub_keeps_general_specialties_and_specific_disciplines_in_main(self) -> None:
        source = self.rendered["/projetos/"]
        main = re.search(r"<main[^>]*>(.*?)</main>", source, re.S)
        self.assertIsNotNone(main)
        for route in (
            "/projetos/estruturas/", "/projetos/instalacoes/",
            "/projeto-estrutural-concreto-armado/", "/projeto-estrutura-metalica/",
            "/projeto-eletrico/", "/projeto-hidrossanitario/",
        ):
            self.assertIn(f'href="{route}"', main.group(1), route)

    def test_technical_scope_is_readable_html_and_reaches_deliverables(self) -> None:
        for page in self.pages:
            with self.subTest(route=page["route"]):
                source = self.rendered[page["route"]]
                hero = re.search(r'<aside class="pp-hero__visual"[^>]*>(.*?)</aside>', source, re.S)
                record = re.search(r'<article class="pp-record"[^>]*>(.*?)</article>', source, re.S)
                self.assertIsNotNone(hero)
                self.assertIsNotNone(record)
                for element, rows in (
                    (hero, page["technical_panel"]["rows"]),
                    (record, page["technical_review"]["rows"]),
                ):
                    markup = element.group(1)
                    self.assertGreaterEqual(len(rows), 3)
                    for tag, field in (("dt", "label"), ("dd", "value")):
                        entries = re.findall(rf"<{tag}\b[^>]*>(.*?)</{tag}>", markup, re.S)
                        texts = [unescape(re.sub(r"<[^>]+>", "", entry)).strip() for entry in entries]
                        self.assertEqual([row[field] for row in rows], texts)
                    # Service descriptions must not masquerade as drawings or
                    # completed client work; text stays accessible without JS.
                    self.assertNotIn("<img", markup)
                    self.assertNotIn("Exemplo demonstrativo", markup)
                self.assertIn('href="#criterios-tecnicos"', hero.group(1))
                self.assertIn('href="#entregaveis"', record.group(1))
                self.assertIn(page["technical_review"]["link_label"], unescape(record.group(1)))

    def test_page_composition_follows_purpose_instead_of_one_fixed_sequence(self) -> None:
        orders = {
            tuple(page.get("section_order", self.payload["shared"]["default_section_order"]))
            for page in self.pages
        }
        self.assertGreaterEqual(len(orders), 4)
        company = next(page for page in self.pages if page["id"] == "company")
        process = next(page for page in self.pages if page["id"] == "how-we-work")
        self.assertIn("leadership", company["section_order"])
        self.assertEqual("method", process["section_order"][0])
        self.assertNotIn("responsibility", company["section_order"])
        self.assertNotIn("inputs", process["section_order"])

    def test_proposal_cta_and_institutional_leadership_are_affirmative(self) -> None:
        for page in self.pages:
            with self.subTest(route=page["route"]):
                self.assertEqual("Solicitar proposta", page["cta"])
                source = self.rendered[page["route"]]
                self.assertGreaterEqual(source.count("Solicitar proposta"), 4)
                self.assertNotIn("Solicitar avaliação do escopo", source)
                self.assertNotIn("Método como prova", source)
                self.assertNotIn("Aceite técnico vem depois", source)
        company = self.rendered["/empresa/"]
        self.assertIn("Engenheiro Civil formado pela Escola de Engenharia de São Carlos", company)
        self.assertIn("cada disciplina é desenvolvida e assinada pelo profissional habilitado", company)

    def test_retired_teaching_cases_are_not_promoted_as_commercial_proof(self) -> None:
        retired = (
            "Banheiro R01", "4,32 m²", "6,84 m²", "10 cm", "40 × 40 cm",
            "42 m³", "/casos/demonstrativo-projeto-privado/",
            "/casos/demonstrativo-infraestrutura/",
            "/assets/project-practices/details/", "sample-source",
        )
        for page in self.pages:
            with self.subTest(route=page["route"]):
                self.assertNotIn("visual", page)
                self.assertNotIn("demonstration", page)
                for text in retired:
                    self.assertNotIn(text, self.rendered[page["route"]])

    def test_technical_navigation_and_legacy_anchor_resolve(self) -> None:
        for page in self.pages:
            with self.subTest(route=page["route"]):
                parser = ProjectHTMLParser()
                parser.feed(self.rendered[page["route"]])
                for anchor in ("criterios-tecnicos", "demonstracao", "entregaveis"):
                    self.assertIn(anchor, parser.ids)
                for link in parser.links:
                    destination = urlsplit(str(link.get("href", "")))
                    if destination.fragment and not destination.path and not destination.netloc:
                        self.assertIn(destination.fragment, parser.ids)

    def test_editorial_depth_and_no_placeholder_language(self) -> None:
        forbidden = re.compile(
            r"\b(lorem ipsum|todo|placeholder|fazemos tudo|referência no mercado|"
            r"soluções sob medida|excelência|equipe fixa de)\b",
            re.IGNORECASE,
        )
        for page in self.pages:
            with self.subTest(route=page["route"]):
                # Shared brand/navigation copy belongs to the global shell, not
                # to the page's editorial-depth contract.
                editorial = re.sub(
                    r'<footer\b[^>]*\bclass="[^"]*\bsite-footer\b[^"]*"[^>]*>.*?</footer>',
                    "",
                    self.rendered[page["route"]],
                    flags=re.IGNORECASE | re.DOTALL,
                )
                plain = re.sub(r"<[^>]+>", " ", editorial)
                self.assertGreater(len(plain.split()), 650)
                self.assertIsNone(forbidden.search(plain))
                self.assertIn(page["technical_review"]["label"], plain)
                section_order = page.get(
                    "section_order", self.payload["shared"]["default_section_order"]
                )
                if "responsibility" in section_order:
                    self.assertIn("Responsabilidade técnica", plain)

    def test_hero_puts_company_before_leadership_and_response_time(self) -> None:
        registry = json.loads((ROOT / "data/site/credential-registry.json").read_text(encoding="utf-8"))
        claims = {claim["id"]: claim for claim in registry["claims"]}
        thanks = (ROOT / "obrigado.html").read_text(encoding="utf-8")
        thanks_plain = " ".join(re.sub(r"<[^>]+>", " ", thanks).split())
        # The promise shown before the form is the one the receipt page keeps.
        self.assertIn("retorno em até 2 dias úteis", thanks_plain)
        for page in self.pages:
            route = page["route"]
            with self.subTest(route=route):
                source = self.rendered[route]
                hero = source.split('<section class="pp-hero"', 1)[1].split("</section>", 1)[0]
                contact = source.split('id="contato-projetos"', 1)[1].split("</section>", 1)[0]
                self.assertIn("Retorno em até 2 dias úteis", hero)
                self.assertIn("Retorno em até 2 dias úteis", contact)
                listed = route in claims["person-analyzed-volume"]["projection_surfaces"]
                team_text = "A CONFENGE atua nacionalmente com profissionais selecionados e habilitados"
                self.assertIn(f'<p class="pp-team">{team_text}', hero)
                self.assertNotIn("emitidos com ART", hero)
                if route == "/empresa/":
                    # The company page already carries a full leadership section.
                    self.assertFalse(listed)
                    self.assertNotIn('class="pp-trust"', hero)
                    continue
                self.assertTrue(listed, route)
                self.assertIn('class="pp-trust"', hero)
                self.assertIn('href="/especialista/tiago-jun-sasaki/"', hero)
                for cid in ("person-titles-civil-sst", "person-crea-active", "person-analyzed-volume"):
                    self.assertIn(f'data-credential-id="{cid}"', hero)
                    self.assertIn(route, claims[cid]["projection_surfaces"])
                self.assertIn("mais de R$ 700 milhões em obras e projetos analisados", hero)
                self.assertNotRegex(hero, r"(?i)autodeclarad|self[.-]attested")
                # The company comes first; the person is its technical leadership, not the company.
                self.assertLess(hero.index('class="pp-team"'), hero.index('class="pp-trust"'))
                self.assertNotIn(route, claims["service-art-nf"]["projection_surfaces"])
                self.assertIn("Liderança técnica:", hero)
                self.assertNotIn("Coordenação técnica de", hero)
        # Private registry identifiers never reach these pages.
        from scripts.site.credential_registry import PRIVATE_PERSONAL_CREDENTIAL_IDS

        private_values = set()
        for cid in PRIVATE_PERSONAL_CREDENTIAL_IDS:
            claim = claims[cid]
            self.assertEqual([], claim["projection_surfaces"])
            found = re.findall(r"\d[\d.-]{4,}\d", " ".join(claim["allowed_wording"]))
            self.assertTrue(found, cid)
            for value in found:
                digits = re.sub(r"\D", "", value)
                private_values.update({value, digits, re.split(r"-", value)[0].replace(".", "")})
        for page in self.pages:
            for value in private_values:
                self.assertNotIn(value, self.rendered[page["route"]])

    def test_trust_line_projects_only_registered_wordings(self) -> None:
        renderer = load_renderer()
        page = {"route": "/projeto-spda/"}
        claims = [
            {"id": "person-legal-name", "entity": "person", "status": "VERIFIED", "revoked": False,
             "allowed_wording": ["Tiago Jun Sasaki"], "projection_surfaces": ["/projeto-spda/"]},
            {"id": "person-analyzed-volume", "entity": "person", "status": "SELF_ATTESTED", "revoked": False,
             "allowed_wording": ["Mais de R$ 700 milhões em obras e projetos analisados"],
             "projection_surfaces": ["/projeto-spda/"]},
        ]
        original = renderer._credential_registry
        try:
            renderer._credential_registry = lambda: {"claims": claims}
            line = renderer._trust_line(page)
            self.assertIn("Liderança técnica:", line)
            self.assertEqual("", renderer._team_line({"team_note": "  "}))
            self.assertEqual("", renderer._team_line({}))
            self.assertEqual(
                '<p class="pp-team">A &amp; B &lt;x&gt;</p>',
                renderer._team_line({"team_note": " A & B <x> "}),
            )
            self.assertIn("com <span data-credential-id=\"person-analyzed-volume\">mais de R$ 700", line)
            self.assertNotIn("person-crea-active", line)
            claims[1]["status"] = "WITHHELD"
            self.assertEqual("", renderer._trust_line(page))
            claims[1]["status"] = "SELF_ATTESTED"
            claims[1]["allowed_wording"] = ["Outro texto"]
            with self.assertRaises(ValueError):
                renderer._trust_line(page)
            claims[0]["allowed_wording"] = []
            self.assertEqual("", renderer._trust_line(page))
            self.assertEqual("", renderer._trust_line({"route": "/sem-superficie/"}))
        finally:
            renderer._credential_registry = original
        self.assertEqual("município", renderer._contact_fields_sentence({"contact_fields": ["Município"]}))
        self.assertEqual(
            "ART e local", renderer._contact_fields_sentence({"contact_fields": ["ART", "Local"]})
        )

    def test_discipline_heroes_reach_the_online_house_calculator(self) -> None:
        offer = json.loads((ROOT / "data/projects-ready/service-offer.v1.json").read_text(encoding="utf-8"))
        pricing = offer["pricing"]
        area = f"{pricing['areaMin']} a {pricing['areaMax']:,} m²".replace(",", ".")
        self.assertEqual(2, offer["scope"]["maxFloors"])
        self.assertIn("declividade suave", offer["scope"]["description"])
        for exclusion in ("subsolo", "piscina", "contenções especiais"):
            self.assertIn(exclusion, offer["scope"]["description"])
        offered = {"/projeto-estrutural-concreto-armado/", "/projeto-eletrico/", "/projeto-hidrossanitario/"}
        for page in self.pages:
            route = page["route"]
            hero = self.rendered[route].split('<section class="pp-hero"', 1)[1].split("</section>", 1)[0]
            with self.subTest(route=route):
                if route not in offered:
                    self.assertNotIn("pp-online-offer", hero)
                    continue
                block = hero.split('class="pp-online-offer"', 1)[1].split("</div>", 1)[0]
                text = unescape(re.sub(r"<[^>]+>", " ", block))
                for condition in (
                    "unifamiliar nova", "dois pavimentos", area, "declividade suave",
                    "sem subsolo, piscina ou contenções especiais", "área e o prazo",
                ):
                    self.assertIn(condition, text)
                parser = ProjectHTMLParser()
                parser.feed(block)
                (link,) = parser.links
                self.assertEqual("/projetos-prontos/#monte-seu-projeto", link["href"])
                self.assertEqual("offer_cta_click", link.get("data-event-name"))
                self.assertEqual(route, link.get("data-origem"))
                self.assertEqual(page["id"], link.get("data-route-family"))
        ready = (ROOT / "projetos-prontos/index.html").read_text(encoding="utf-8")
        self.assertIn('id="monte-seu-projeto"', ready)

    def test_structural_report_asks_for_report_inputs_and_states_region_once(self) -> None:
        source = self.rendered["/laudo-estrutural/"]
        inputs = source.split('id="insumos"', 1)[1].split("</section>", 1)[0]
        self.assertNotIn("projeto precisa sustentar", inputs)
        self.assertIn("Quem vai receber o laudo", inputs)
        channels = " ".join(re.findall(r'href="((?:https://wa\.me|mailto:)[^"]+)"', source))
        decoded = unquote(unescape(channels))
        self.assertIn("pergunta que o laudo precisa responder", decoded.lower())
        for text in (inputs, decoded):
            self.assertNotRegex(text.lower(), r"\bfase\b")
        plain = re.sub(r"<[^>]+>", " ", source.split("<main", 1)[1])
        self.assertEqual(1, plain.count("A vistoria presencial é feita em todas as regiões do Brasil, com agendamento."))
        # Other pages keep the project fields.
        electrical = unquote(self.rendered["/projeto-eletrico/"])
        self.assertIn("finalidade, fase, local e documentos disponíveis", electrical)

    def test_css_has_mobile_focus_and_reduced_motion_contracts(self) -> None:
        css = (ROOT / "assets/project-practices.css").read_text(encoding="utf-8")
        self.assertIn("@media (max-width: 720px)", css)
        self.assertIn("@media (prefers-reduced-motion: reduce)", css)
        self.assertIn(":focus-visible", css)
        self.assertNotIn("overflow-x: hidden", css)
        self.assertNotIn(".pp-footer", css)
        self.assertIn(".pp-mobile summary", css)

    def test_whatsapp_context_is_visitor_language(self) -> None:
        for route in ("/como-trabalhamos/", "/empresa/"):
            source = self.rendered[route]
            self.assertNotIn("escopo%20de%20empresa", source)
            self.assertNotIn("escopo%20de%20como%20trabalhamos", source)
            self.assertIn("solicitar%20uma%20proposta", source)

    def test_projects_hub_has_generated_contextual_partnership_path(self) -> None:
        page = next(page for page in self.pages if page["id"] == "projects-hub")
        source = self.rendered[page["route"]]
        partnership = page["partnership"]
        self.assertIn("partnership", page["section_order"])
        self.assertIn('href="#parcerias">Parcerias</a>', source)
        self.assertIn('id="parcerias"', source)
        self.assertIn(partnership["title"], source)
        self.assertIn(f'href="{partnership["href"]}"', source)


if __name__ == "__main__":
    unittest.main()
