"""The plan-model gallery only publishes priced, existing models."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class PlanModelGalleryTest(unittest.TestCase):
    def setUp(self) -> None:
        self.page = (ROOT / "projetos-prontos/index.html").read_text(encoding="utf-8")
        self.offer = json.loads((ROOT / "data/projects-ready/service-offer.v1.json").read_text(encoding="utf-8"))
        self.catalog = json.loads((ROOT / "data/ready-projects/plan-models.v1.json").read_text(encoding="utf-8"))

    def test_catalog_and_offer_agree(self) -> None:
        priced = self.offer["pricing"]["planModels"]["models"]
        self.assertEqual({m["id"] for m in self.catalog["models"]}, set(priced))
        for m in self.catalog["models"]:
            self.assertEqual({"areaM2": m["areaM2"], "floors": m["floors"]}, priced[m["id"]])

    def test_published_cards_point_to_existing_images_and_server_prices(self) -> None:
        block = self.page.split("<!-- BEGIN PLAN MODELS -->", 1)[1].split("<!-- END PLAN MODELS -->", 1)[0]
        priced = self.offer["pricing"]["planModels"]["models"]
        cards = re.findall(r'data-select-model="([^"]+)"[^>]*data-area="(\d+)" data-floors="(\d)"', block)
        for model_id, area, floors in cards:
            self.assertEqual(priced[model_id], {"areaM2": int(area), "floors": int(floors)})
        for src in re.findall(r'(?:src|href)="(/assets/projetos-prontos/plantas/[^"]+)"', block):
            self.assertTrue((ROOT / src.lstrip("/")).is_file(), src)
        self.assertEqual(bool(cards), 'href="#modelos-por-terreno"' in self.page,
                         "the hero links to the gallery only when it is published")


if __name__ == "__main__":
    unittest.main()
