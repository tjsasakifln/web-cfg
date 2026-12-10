from html.parser import HTMLParser
import copy
import html
import importlib.util
import json
import re
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]
ROUTES = (
    "projetos-complementares-engenharia",
    "revisao-tecnica-projetos-engenharia",
    "compatibilizacao-projetos-engenharia",
    "quantitativos-orcamento-obras",
    "inspecao-diagnostico-edificacoes",
    "assistencia-tecnica-pericial-engenharia",
)
ALL_ROUTES = ROUTES + (
    "avaliacao-imoveis-urbanos",
    "assistencia-tecnica-pericia-trabalhista",
)


def cta_href(document: str, cta_id: str) -> str:
    tag = re.search(
        rf'<a\b(?=[^>]*\bdata-cta-id="{re.escape(cta_id)}")[^>]*>',
        document,
    )
    if not tag:
        raise AssertionError(f"CTA not found: {cta_id}")
    href = re.search(r'\bhref="([^"]+)"', tag.group(0))
    if not href:
        raise AssertionError(f"CTA without href: {cta_id}")
    return html.unescape(href.group(1))


def cta_attributes(document: str, cta_id: str) -> dict[str, str]:
    tag = re.search(
        rf'<a\b(?=[^>]*\bdata-cta-id="{re.escape(cta_id)}")[^>]*>',
        document,
    )
    if not tag:
        raise AssertionError(f"CTA not found: {cta_id}")
    return {
        name: html.unescape(value)
        for name, value in re.findall(r'([\w-]+)="([^"]*)"', tag.group(0))
    }


class PageFacts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.h1_count = 0
        self.figures = 0
        self.proposal_links = 0

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "h1":
            self.h1_count += 1
        elif tag == "figure":
            self.figures += 1
        elif tag == "a" and (
            str(attributes.get("href", "")).startswith("#contato-")
            or attributes.get("data-value-first-cta") == "true"
        ):
            self.proposal_links += 1


class InstitutionalServicePagesTest(unittest.TestCase):
    def test_elaboration_hero_and_service_hub_show_proof_and_separate_jobs(self):
        route = "projetos-complementares-engenharia"
        page = (ROOT / route / "index.html").read_text(encoding="utf-8")
        hero = page.split('class="svc-open"', 1)[1].split("</section>", 1)[0]
        proof = page.split('id="provas-pacote"', 1)[1].split("</section>", 1)[0]
        self.assertIn("elabora projetos de estruturas, instalações e infraestrutura", hero)
        self.assertIn(f'href="/{route}/#provas-pacote"', hero)
        self.assertEqual(proof.count("Exemplo demonstrativo"), 2)
        self.assertEqual(cta_href(hero, f"{route}-hero-proposal"), "#escopo-projeto")
        self.assertIn('<time datetime="2026-11-28">28/11/2026</time>', page)
        hub = (ROOT / "servicos" / "index.html").read_text(encoding="utf-8")
        for anchor, owner in (
            ("servico-revisao", "/revisao-tecnica-projetos-engenharia/"),
            ("servico-compatibilizacao", "/compatibilizacao-projetos-engenharia/"),
        ):
            paragraph = hub.split(f'id="{anchor}"', 1)[1].split("</p>", 1)[0]
            self.assertIn(f'href="{owner}"', paragraph)
        self.assertEqual(cta_href(hub, "services-private-elaboration"), f"/{route}/")

    def test_project_service_openings_connect_the_right_demo_to_existing_intake(self):
        cases = (
            ("revisao-tecnica-projetos-engenharia", "revisao", "contato-revisao", "pergunta ao autor, não como defeito"),
            ("compatibilizacao-projetos-engenharia", "compatibilizacao", "pedido-compatibilizacao", "correção foi conferida na R01"),
        )
        demo_route = "/casos/demonstrativo-projeto-privado/"
        demo = (ROOT / demo_route.strip("/") / "index.html").read_text(encoding="utf-8")
        for route, anchor, contact_id, evidence in cases:
            with self.subTest(route=route):
                document = (ROOT / route / "index.html").read_text(encoding="utf-8")
                opening = re.search(r'<section\b[^>]*class="svc-open"[^>]*>[\s\S]*?</section>', document)
                self.assertIsNotNone(opening)
                opening = opening.group(0)
                self.assertIn("data-service-hero-proof", opening)
                self.assertIn("Exemplo demonstrativo", opening)
                self.assertIn(evidence, opening)
                self.assertIn(f'href="{demo_route}#{anchor}"', opening)
                self.assertIn(f'id="{anchor}"', demo)
                asset = "revisao-conferencia-mobile.svg"
                self.assertIn(f'"/assets/pranchas/{asset}"', opening)
                self.assertTrue((ROOT / "assets" / "pranchas" / asset).is_file())
                self.assertRegex(opening, r'<div\b[^>]*plate__sheet--native-pan[^>]*role="group"[^>]*tabindex="0"[^>]*>')
                self.assertIn('<picture class="plate__picture plate__picture--narrow">', opening)
                self.assertLess(opening.index(f'href="{demo_route}#{anchor}"'), opening.index("data-service-hero-proof"))
                self.assertIn("a cidade", opening)
                self.assertIn("Não é preciso anexar", opening)
                self.assertEqual(cta_href(opening, f"{route}-hero-proposal"), f"#{contact_id}")
                self.assertIn(f'id="{contact_id}"', document)

    def test_pages_replace_the_legacy_template_with_service_specific_content(self):
        forbidden = (
            "Em 30 segundos",
            'aria-label="Nesta página"',
            ">Prova antes do método<",
            ">Exemplo conferível<",
            ">Quem assina<",
            "Arquitetura pronta, faltam",
            "sem formulário",
            "sem anexo",
            "não recebe arquivo",
            "não recebe planta",
            "não envie o processo",
            "primeiro contato é em texto",
            "Identidade, método e limites",
            "Quem responde e como conferir",
            'id="metodo-',
            'id="limites-materiais"',
            'class="page-index"',
        )

        for route in ROUTES:
            with self.subTest(route=route):
                html = (ROOT / route / "index.html").read_text(encoding="utf-8")
                parser = PageFacts()
                parser.feed(html)

                self.assertEqual(parser.h1_count, 1)
                self.assertTrue(parser.figures >= 1 or 'data-commercial-presentation="technical-scope"' in html)
                self.assertGreaterEqual(parser.proposal_links, 1)
                self.assertIn("Solicit", html)
                self.assertIn('id="competencias"', html)
                self.assertTrue(
                    'id="entregas-servico"' in html or 'id="entregaveis"' in html
                )
                self.assertIn('id="proposta-tecnica"', html)
                self.assertIn("Referências não sigilosas", html)
                for phrase in forbidden:
                    self.assertNotIn(phrase, html)

    def test_each_route_names_its_real_competence_and_deliverable(self):
        expected = {
            "projetos-complementares-engenharia": (
                "Estruturas",
                "Instalações",
                "Desenhos técnicos",
                "Memórias e especificações",
            ),
            "revisao-tecnica-projetos-engenharia": (
                "Revisão documental",
                "Mapa de achados",
                "Implicação técnica",
                "Interlocução",
            ),
            "compatibilizacao-projetos-engenharia": (
                "Matriz de interfaces",
                "Registro de apontamentos",
                "Controle de versões",
                "Gestão de decisões",
            ),
            "quantitativos-orcamento-obras": (
                "Banco de quantitativos",
                "Memória de medição",
                "Planilha orçamentária",
                "Equalização",
            ),
            "inspecao-diagnostico-edificacoes": (
                "Registro de condição",
                "Análise técnica",
                "Plano de aprofundamento",
                "Encaminhamento",
            ),
            "assistencia-tecnica-pericial-engenharia": (
                "Triagem pré-litígio",
                "Matriz de evidências",
                "Quesitos e pontos controvertidos",
                "Manifestação ou parecer",
            ),
        }
        for route, phrases in expected.items():
            with self.subTest(route=route):
                html = (ROOT / route / "index.html").read_text(encoding="utf-8")
                for phrase in phrases:
                    self.assertIn(phrase, html)

    def test_service_pages_offer_a_direct_contextual_form_without_removing_channels(self):
        source = ROOT / "data" / "services" / "institutional-service-pages.v1.json"
        data = json.loads(source.read_text(encoding="utf-8"))
        route_families = {
            "projetos-complementares-engenharia": "complementary-engineering-elaboration",
            "revisao-tecnica-projetos-engenharia": "private-engineering-project-review",
            "compatibilizacao-projetos-engenharia": "engineering-projects-coordination-clash",
            "quantitativos-orcamento-obras": "private-engineering-quantities-budget",
            "inspecao-diagnostico-edificacoes": "inspecao-diagnostico-edificacoes",
            "assistencia-tecnica-pericial-engenharia": "assistencia-tecnica-pericial-engenharia",
            "avaliacao-imoveis-urbanos": "avaliacao-imoveis-urbanos",
            "assistencia-tecnica-pericia-trabalhista": "assistencia-tecnica-pericia-trabalhista",
        }
        for page in data["pages"]:
            route = page["route"]
            document = (ROOT / route / "index.html").read_text(encoding="utf-8")
            with self.subTest(route=route):
                for suffix in ("hero-calm", "contact-calm"):
                    cta_id = f"{route}-{suffix}"
                    attrs = cta_attributes(document, cta_id)
                    self.assertEqual(cta_href(document, cta_id), "/#contato")
                    self.assertNotIn("?", attrs["href"])
                    self.assertEqual(attrs["data-journey"], page["journey"])
                    self.assertEqual(attrs["data-tema"], page.get("contact_topic") or page["hero"]["title"])
                    self.assertEqual(attrs["data-origem"], f"/{route}/")
                    self.assertEqual(attrs["data-origin-url"], f"/{route}/")
                    self.assertEqual(attrs["data-route-family"], route_families[route])
                    self.assertTrue(attrs["data-asset-id"])
                self.assertIn('href="https://wa.me/', document)
                self.assertIn('href="mailto:', document)
                self.assertIn('href="tel:', document)
                self.assertIn('href="/triagem-tecnica/">Solicitar proposta', document)
                self.assertIn(
                    'aria-label="Navegação estrutural" class="breadcrumbs container"',
                    document,
                )

    def test_new_routes_keep_distinct_buyer_journeys(self):
        source = ROOT / "data" / "services" / "institutional-service-pages.v1.json"
        data = json.loads(source.read_text(encoding="utf-8"))
        journeys = {page["route"]: page["journey"] for page in data["pages"]}

        self.assertEqual(journeys["avaliacao-imoveis-urbanos"], "avaliacao")
        self.assertEqual(journeys["assistencia-tecnica-pericia-trabalhista"], "pericia")

        for page in data["pages"]:
            route = page["route"]
            journey = page["journey"]
            document = (ROOT / route / "index.html").read_text(encoding="utf-8")
            contact = re.search(
                rf'<section\b(?=[^>]*\bid="{re.escape(page["contact_id"])}")[^>]*>[\s\S]*?</section>',
                document,
            )
            self.assertIsNotNone(contact, route)
            channel = re.search(
                r'<div class="contact-primary">[\s\S]*?</div>',
                contact.group(0),
            )
            self.assertIsNotNone(channel, route)
            anchors = re.findall(r'<a\b[^>]*>', channel.group(0))
            self.assertGreaterEqual(len(anchors), 3, route)
            for anchor in anchors:
                self.assertEqual(
                    re.findall(r'\bdata-journey="([^"]*)"', anchor),
                    [journey],
                    f"{route}: {anchor}",
                )

    def test_new_routes_publish_the_source_material_change_date(self):
        source = ROOT / "data" / "services" / "institutional-service-pages.v1.json"
        data = json.loads(source.read_text(encoding="utf-8"))
        pages = {page["route"]: page for page in data["pages"]}

        for route, date, label in (
            ("avaliacao-imoveis-urbanos", "2026-12-10", "10 de dezembro de 2026"),
            ("assistencia-tecnica-pericia-trabalhista", "2026-11-28", "28 de novembro de 2026"),
        ):
            with self.subTest(route=route):
                self.assertEqual(pages[route]["last_material_change"], date)
                document = (ROOT / route / "index.html").read_text(encoding="utf-8")
                self.assertIn(
                    f'<time datetime="{date}">{label}</time>',
                    document,
                )
                block = re.search(
                    r'<script type="application/ld\+json">([\s\S]*?)</script>',
                    document,
                )
                self.assertIsNotNone(block)
                schema = json.loads(html.unescape(block.group(1)))
                webpage = next(
                    item for item in schema["@graph"] if item.get("@type") == "WebPage"
                )
                self.assertEqual(webpage["dateModified"], date)

    def test_new_routes_keep_demonstrative_scope_and_contracting_boundaries(self):
        valuation = (ROOT / "avaliacao-imoveis-urbanos" / "index.html").read_text(
            encoding="utf-8"
        )
        labor = (
            ROOT / "assistencia-tecnica-pericia-trabalhista" / "index.html"
        ).read_text(encoding="utf-8")

        for phrase in (
            "Situação inteiramente fictícia",
            "Não é laudo, avaliação de mercado nem trabalho de cliente",
            "finalidade",
            "data-base",
            "método",
            "avaliação rural ou em massa não integra esta oferta",
            "Combinamos o acesso e o trabalho de campo conforme o imóvel, o município e a finalidade",
            "Política de Privacidade",
        ):
            self.assertIn(phrase, valuation)
        for phrase in (
            "Caso inteiramente fictício",
            "Não há trabalhador, empresa, processo ou laudo real",
            "verificação de conflito",
            "sem assumir a representação jurídica ou a função do perito do juízo",
            "examinados como prova",
            "A elaboração ou atualização desses documentos é feita pela frente de segurança do trabalho",
            "A assistência examina PGR, LTCAT e laudos da empresa?",
            "Política de Privacidade",
        ):
            self.assertIn(phrase, labor)
        self.assertNotIn("trabalho entregue a cliente", valuation)
        self.assertNotIn("resultado de cliente", labor)

    def test_routes_use_different_information_orders(self):
        observed = set()
        for route in ROUTES:
            html = (ROOT / route / "index.html").read_text(encoding="utf-8")
            positions = {
                key: html.index(marker)
                for key, marker in {
                    "competence": 'id="competencias"',
                    "delivery": (
                        'id="entregaveis"'
                        if route == "projetos-complementares-engenharia"
                        else 'id="entregas-servico"'
                    ),
                    "proposal": 'id="proposta-tecnica"',
                }.items()
            }
            technical_markers = (
                'id="amostra-disponivel"',
                'id="extrato-demonstrativo"',
                'id="registro-interferencias"',
                'id="banco-disciplinas"',
            )
            positions["technical"] = min(
                html.index(marker) for marker in technical_markers if marker in html
            )
            observed.add(tuple(key for key, _ in sorted(positions.items(), key=lambda item: item[1])))
        self.assertGreaterEqual(len(observed), 4)

    def test_services_publish_specific_technical_scope_without_classroom_examples(self):
        for route in ROUTES:
            with self.subTest(route=route):
                document = (ROOT / route / "index.html").read_text(encoding="utf-8")
                self.assertIn('data-commercial-presentation="technical-scope"', document)
                for phrase in ("19,60", "6,84", "banheiro", "WN-01", "2,30 m", "0,40 mm"):
                    self.assertNotIn(phrase, document)
        quantity = (ROOT / "quantitativos-orcamento-obras/index.html").read_text(encoding="utf-8")
        self.assertEqual(
            cta_href(quantity, "quantitativos-resource-budget"),
            "/ferramentas/orcamento-de-obras/",
        )
        self.assertEqual(quantity.count('data-cta-id="quantitativos-resource-budget"'), 1)
        for term in ("critérios de medição", "composições", "data-base", "equalização"):
            self.assertIn(term, quantity.lower())
        for route in ("demonstrativo-projeto-privado", "demonstrativo-infraestrutura"):
            self.assertIn(f'href="/casos/{route}/#quantitativos"', quantity)
            self.assertTrue((ROOT / "casos" / route / "index.html").is_file())

    def test_renderer_and_source_are_stable(self):
        source = ROOT / "data" / "services" / "institutional-service-pages.v1.json"
        data = json.loads(source.read_text(encoding="utf-8"))
        self.assertEqual({page["route"] for page in data["pages"]}, set(ALL_ROUTES))
        result = subprocess.run(
            [sys.executable, "-X", "utf8", "scripts/site/render_institutional_service_pages.py"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_renderer_owns_scope_and_does_not_restore_old_demonstrations(self):
        spec = importlib.util.spec_from_file_location(
            "institutional_service_renderer",
            ROOT / "scripts/site/render_institutional_service_pages.py",
        )
        renderer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(renderer)
        data = json.loads(renderer.SOURCE.read_text(encoding="utf-8"))
        for page in data["pages"]:
            if not page.get("technical_scope"):
                continue
            document = (ROOT / page["route"] / "index.html").read_text(encoding="utf-8")
            self.assertEqual(renderer.render_page(page, document), document)
            damaged = re.sub(
                r'<section\b(?=[^>]*data-commercial-presentation="technical-scope")[^>]*>[\s\S]*?</section>',
                '<section id="legacy-example">Banheiro 6,84 m²</section>', document,
            )
            self.assertNotEqual(damaged, document)
            restored = renderer.render_page(page, damaged)
            self.assertEqual(restored, document)
            ids = re.findall(r'(?<![\w-])id="([^"]+)"', restored)
            self.assertEqual(len(ids), len(set(ids)), page["route"])



if __name__ == "__main__":
    unittest.main()
