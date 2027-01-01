"""Contract of /projeto-estrutural-residencial/: price, offers, topics and form."""

from __future__ import annotations

import html
import json
import re
import unittest
from urllib.parse import parse_qs, urlsplit

from scripts.site import render_structural_residential as renderer

ROOT = renderer.ROOT


class StructuralResidentialPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads(renderer.DATA.read_text(encoding="utf-8"))
        cls.offer = renderer.load_offer()
        cls.target, cls.source = renderer.build()

    def test_rendered_page_is_current(self) -> None:
        self.assertEqual(self.source, self.target.read_text(encoding="utf-8"))

    def test_editorial_data_never_types_a_price(self) -> None:
        self.assertNotIn("R$", renderer.DATA.read_text(encoding="utf-8"))

    def test_every_published_price_comes_from_the_authorized_offer(self) -> None:
        expected = {
            renderer.brl(renderer.structural_price_cents(area, days, self.offer))
            for area in (*renderer.TABLE_AREAS, self.offer["pricing"]["areaMin"])
            for days in renderer.TABLE_DAYS
        }
        rate = next(d for d in self.offer["pricing"]["disciplines"] if d["id"] == "estrutura")["rateCents"]
        expected.add(renderer.brl(rate))
        body = re.sub(r'<[^>]*data-credential-id="person-analyzed-volume"[^>]*>[^<]*', "", self.source)
        found = set(re.findall(r"R\$\s*[\d.]+(?:,\d+)?", body))
        self.assertTrue(found)
        self.assertLessEqual(found, expected)

    def test_each_table_cell_matches_its_area_and_deadline(self) -> None:
        table = self.source.split('<table class="sl-table">', 1)[1].split("</table>", 1)[0]
        days = [int(d) for d in re.findall(r'<th scope="col">(\d+)(?: a \d+)? dias</th>', table)]
        self.assertEqual(list(renderer.TABLE_DAYS), days)
        self.assertIn(self.offer["pricing"]["deadlineMin"], days)
        rows = re.findall(r'<th scope="row">(\d+) m²</th>(.*?)</tr>', table)
        self.assertEqual(len(renderer.TABLE_AREAS), len(rows))
        for area, cells in rows:
            self.assertEqual(
                [renderer.brl(renderer.structural_price_cents(int(area), d, self.offer)) for d in days],
                re.findall(r"<td>([^<]+)</td>", cells),
            )

    def test_topics_outside_the_rate_say_so(self) -> None:
        for topic in self.data["topics"]:
            block = self.source.split(f'id="{topic["id"]}"', 1)[1].split("</article>", 1)[0]
            own = bool(topic.get("own_proposal"))
            self.assertEqual(own, "data-topic-own-proposal" in block, topic["id"])
            self.assertEqual(own, "na proposta" in topic["terms"], topic["id"])

    def test_price_rule_matches_the_offer_formula(self) -> None:
        self.assertEqual(83600, renderer.structural_price_cents(100, 90, self.offer))
        self.assertEqual(83600, renderer.structural_price_cents(50, 90, self.offer))
        self.assertEqual(129200, renderer.structural_price_cents(200, 60, self.offer))
        self.assertEqual(93686, renderer.structural_price_cents(70, 21, self.offer))
        self.assertEqual(169727, renderer.structural_price_cents(200, 15, self.offer))

    def test_unauthorized_offer_cannot_be_rendered(self) -> None:
        original = renderer.OFFER
        broken = json.loads(original.read_text(encoding="utf-8"))
        broken["authorization"]["publicPrices"] = False

        class Stub:
            @staticmethod
            def read_text(encoding: str) -> str:
                return json.dumps(broken)

        renderer.OFFER = Stub()
        try:
            with self.assertRaises(ValueError):
                renderer.load_offer()
        finally:
            renderer.OFFER = original

    def test_first_fold_has_two_offers_and_a_direct_whatsapp(self) -> None:
        hero = self.source.split('class="pp-hero sl-hero"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(2, hero.count('<article class="sl-offer"'))
        self.assertIn("Projeto completo com ART", hero)
        self.assertIn("Segunda opinião estrutural", hero)
        self.assertLess(hero.index("https://wa.me/"), hero.index("sl-offers"))

    def test_second_opinion_has_no_invented_price(self) -> None:
        card = self.source.split('id="oferta-revisao"', 1)[1].split("</article>", 1)[0]
        self.assertNotIn("R$", card)
        self.assertIn("Preço por proposta", card)

    def test_each_topic_has_anchor_whatsapp_and_form_context(self) -> None:
        for topic in self.data["topics"]:
            with self.subTest(topic=topic["id"]):
                block = self.source.split(f'<article class="sl-topic" id="{topic["id"]}"', 1)[1].split("</article>", 1)[0]
                link = html.unescape(re.search(r'href="(https://wa\.me/[^"]+)"', block).group(1))
                self.assertIn(topic["whatsapp"], parse_qs(urlsplit(link).query)["text"][0])
                self.assertIn(f'data-brief-topic="{topic["id"]}"', block)
                self.assertIn(f'href="#{topic["id"]}"', self.source)

    def test_form_keeps_the_shared_contract_and_three_steps(self) -> None:
        form = self.source.split('id="formulario-contato"', 1)[1].split("</form>", 1)[0]
        self.assertEqual(3, form.count("<fieldset"))
        names = set(re.findall(r'\bname="([^"]+)"', form))
        self.assertLessEqual(
            {n for n in names if not n.startswith("data")},
            {"diagnostico-confenge", "offer_id", "terms_id", "form-name", "estagio", "jornada", "asset_id",
             "source_asset_id", "route_family", "cta_id", "origem", "landing_page", "tema", "mensagem", "bot-field",
             "nome", "telefone", "email", "consentimento"},
        )
        for control in re.findall(r"<(?:input|select|textarea)\b[^>]*data-brief=[^>]*>", form):
            # Only the topic has a name: it is the shared `tema` field.
            self.assertEqual('data-brief="topic"' in control, ' name="tema"' in control, control)

    def test_comparisons_are_calculated_and_labelled(self) -> None:
        self.assertEqual(-51, renderer.change_percent(5.0, 3.5, 2))
        self.assertEqual(-76, renderer.change_percent(5.0, 3.5, 4))
        self.assertEqual(-49, renderer.change_percent(40, 50, -3))
        self.assertEqual(25, renderer.change_percent(40, 50, 1))
        for text in ("51% a menos", "76% a menos", "49% a menos", "25% a mais"):
            self.assertIn(text, self.source)
        self.assertEqual(4, self.source.count("Exemplo demonstrativo."))

    def test_structured_offer_is_a_floor_with_its_limits(self) -> None:
        payload = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', self.source, re.S).group(1))
        service = next(node for node in payload["@graph"] if node["@type"] == "Service")
        offer, spec = service["offers"], service["offers"]["priceSpecification"]
        pricing = self.offer["pricing"]
        rate = next(d for d in pricing["disciplines"] if d["id"] == "estrutura")
        self.assertNotIn("price", offer)
        self.assertNotIn("price", spec)
        self.assertEqual(("BRL", "MTK", rate["rateCents"] / 100), (spec["priceCurrency"], spec["unitCode"], spec["minPrice"]))
        self.assertEqual(rate["minCents"] / 100, spec["eligibleTransactionVolume"]["minPrice"])
        self.assertEqual((pricing["areaMin"], pricing["areaMax"]), (spec["eligibleQuantity"]["minValue"], spec["eligibleQuantity"]["maxValue"]))
        self.assertNotIn("FAQPage", self.source)

    def test_search_snippet_and_headings_answer_the_price_query(self) -> None:
        description = html.unescape(re.search(r'<meta name="description" content="([^"]+)"', self.source).group(1))
        for value in renderer.entry_prices(self.offer).values():
            self.assertIn(value, description)
        self.assertLessEqual(len(description), 160)
        self.assertEqual(1, self.source.count("<h1"))
        headings = " ".join(re.findall(r"<h2[^>]*>(.*?)</h2>", self.source))
        for text in ("Quanto custa um projeto estrutural residencial", "Casa térrea e sobrado", "O que vem no projeto estrutural"):
            self.assertIn(text, headings)

    def test_calculator_starts_with_the_authorized_price(self) -> None:
        calc = self.source.split("data-price-calc", 1)[1].split("</section>", 1)[0]
        price = renderer.brl(renderer.structural_price_cents(renderer.CALC_AREA, renderer.CALC_DAYS, self.offer))
        self.assertIn(f"<strong data-calc-total>{price}</strong>", calc)
        # Without JavaScript the amount still says which house it is for.
        self.assertIn(f"{renderer.CALC_AREA} m² em {renderer.CALC_DAYS} dias</span>", calc)

    def test_no_testimonial_and_only_the_registered_crea_number(self) -> None:
        self.assertNotRegex(self.source.lower(), r"depoimento|cliente satisfeito")
        self.assertEqual({"166954-1"}, set(re.findall(r"CREA-SC (\d+-\d)", self.source)))


if __name__ == "__main__":
    unittest.main()
