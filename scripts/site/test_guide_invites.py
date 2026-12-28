from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from guide_invites import INVITES, QUESTIONS, WITHOUT_INVITE, invite, route  # noqa: E402
from publish_search_gap_guides import GUIDES  # noqa: E402


class GuideInvitesTest(unittest.TestCase):
    def test_every_guide_has_an_invite_or_a_declared_exception(self) -> None:
        slugs = {g["slug"] for g in GUIDES}
        self.assertLessEqual(WITHOUT_INVITE, slugs)
        for g in GUIDES:
            if g["slug"] not in WITHOUT_INVITE:
                self.assertIn(g["bridge"], INVITES, g["slug"])

    def test_own_questions_belong_to_guides_with_invite(self) -> None:
        slugs = {g["slug"] for g in GUIDES} - WITHOUT_INVITE
        self.assertLessEqual(set(QUESTIONS), slugs)

    def test_no_unused_service(self) -> None:
        used = {g["bridge"] for g in GUIDES if g["slug"] not in WITHOUT_INVITE}
        self.assertEqual(used, set(INVITES))

    def test_destinations_are_indexable(self) -> None:
        for service in INVITES:
            html = (ROOT / route(service) / "index.html").read_text(encoding="utf-8")
            self.assertNotIn('content="noindex', html, service)

    def test_published_page_shows_the_invite_once_before_the_body(self) -> None:
        for g in GUIDES:
            html = (ROOT / "conteudos" / g["slug"] / "index.html").read_text(encoding="utf-8")
            expected = 0 if g["slug"] in WITHOUT_INVITE else 1
            self.assertEqual(html.count("data-guide-invite="), expected, g["slug"])
            if expected:
                self.assertLess(html.index("data-guide-invite="), html.index('id="aplicar"'), g["slug"])
                start = html.index("data-guide-invite=")
                self.assertIn("?text=", html[start:html.index("</p>", start)], g["slug"])

    def test_exception_renders_nothing(self) -> None:
        self.assertEqual(invite("geojson-o-que-e", "projetos-infraestrutura", "https://wa.me/1"), "")


if __name__ == "__main__":
    unittest.main()
