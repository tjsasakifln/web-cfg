#!/usr/bin/env python3
"""Links contextuais de guias e ferramentas para os serviços (scripts/site/service_links.py)."""
from __future__ import annotations

import re
import sys
import unittest
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "site"))

import publish_search_gap_guides as guides  # noqa: E402
import service_links as links  # noqa: E402

# Serviços com poucos links no corpo e quantos este mapa precisa manter.
MINIMUM = {
    "laudo-estrutural": 7, "projeto-estrutural-residencial": 6, "reforco-estrutural": 5,
    "projeto-de-fundacoes": 6, "projeto-prevencao-incendio": 4, "projeto-spda": 3,
    "projeto-estrutura-metalica": 3, "pgr-documentacao-sst-obras": 3, "engenharia-condominios": 3,
    "avaliacao-imoveis-urbanos": 3, "elaboracao-pgr": 2, "revisao-atualizacao-pgr": 2,
    "assistencia-tecnica-pericia-trabalhista": 2,
}
PROTECTED = {
    "/cad/", "/conteudos/sinapi-desonerado-nao-desonerado/", "/conteudos/laudo-de-reforma/",
    "/conteudos/fossa-septica-sumidouro-dimensionamento/", "/conteudos/atraso-na-medicao-obra-publica/",
    "/conteudos/fiscal-nao-assina-medicao-obra-publica/", "/conteudos/glosa-por-qualidade-obra-publica/",
    "/conteudos/medicao-por-evento-obra-publica/", "/conteudos/pagamento-parcial-etapa-empreitada-global/",
    "/conteudos/atraso-pagamento-contrato-publico-suspender/",
}
GENERIC = re.compile(r"^(clique|saiba mais|veja mais|aqui|ver mais|confira)\b", re.I)


@lru_cache(maxsize=None)
def rendered(route: str) -> str:
    """Página como sai da fonte: do gerador ou do próprio HTML."""
    for guide in guides.GUIDES:
        if route == f'/conteudos/{guide["slug"]}/':
            return guides.build(guides.TEMPLATE.read_text(encoding="utf-8"), guide)
    return links.apply((ROOT / route.strip("/") / "index.html").read_text(encoding="utf-8"), route)


class ServiceLinks(unittest.TestCase):
    def test_destinations_and_sources_are_indexable(self) -> None:
        for route in [f"/{service}/" for service in links.SERVICES] + list(links.by_route()):
            page = ROOT / route.strip("/") / "index.html"
            self.assertTrue(page.is_file(), route)
            self.assertNotIn('content="noindex', page.read_text(encoding="utf-8"), route)

    def test_protected_pages_are_not_sources(self) -> None:
        self.assertEqual(PROTECTED & set(links.by_route()), set())

    def test_minimum_coverage_of_services_with_few_links(self) -> None:
        for service, minimum in MINIMUM.items():
            self.assertGreaterEqual(len({link.source for link in links.SERVICES[service]}), minimum, service)

    def test_anchors_are_descriptive_and_not_repeated(self) -> None:
        anchors = [links.anchor_of(link) for group in links.SERVICES.values() for link in group]
        self.assertEqual([a for a, n in Counter(a.lower() for a in anchors).items() if n > 1], [])
        for anchor in anchors:
            self.assertIsNone(GENERIC.search(anchor), anchor)
            self.assertTrue(2 <= len(anchor.split()) <= 11, anchor)

    def test_no_page_gets_too_many_or_duplicate_links(self) -> None:
        for route, group in links.by_route().items():
            services = [service for service, _ in group]
            self.assertLessEqual(len(services), links.MAX_PER_PAGE, route)
            self.assertEqual(len(services), len(set(services)), route)

    def test_links_land_in_the_body_once_and_rebuild_the_same_bytes(self) -> None:
        for route, group in links.by_route().items():
            html = rendered(route)
            self.assertEqual(links.apply(html, route), html, route)
            self.assertEqual(html.count("data-service-link="), len(group), route)
            ids = re.findall(r'data-cta-id="([^"]+)"', html)
            for service, link in group:
                self.assertIn(links.render(service, link).split("</p>")[0], html, route)
                self.assertEqual(ids.count(f'servico-{route.strip("/").split("/")[-1]}-{service}'), 1, route)
                start, end = links._section(html, link.section, route)
                self.assertIn(f'data-service-link="{service}"', html[start:end], route)

    def test_body_did_not_already_link_the_service(self) -> None:
        for route, group in links.by_route().items():
            if not route.startswith("/conteudos/"):
                continue
            article = links.PARAGRAPH_RE.sub("", rendered(route)).split('<article class="article-main">')[1]
            body = re.sub(r'<section[^>]*class="article-decision".*?</section>', "", article.split("</article>")[0],
                          flags=re.S)
            # A passagem dos guias sem frase própria tem teste em test_guide_invites.py.
            body = re.sub(r'<p data-guide-invite=.*?</p>', "", body, flags=re.S)
            for service, _ in group:
                self.assertNotIn(f'href="/{service}/', body, route)

    def test_unknown_section_fails(self) -> None:
        with self.assertRaises(ValueError):
            links._section("<main><section id='a'></section></main>", "b", "/x/")


if __name__ == "__main__":
    unittest.main()
