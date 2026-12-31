from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from guide_invites import INVITES, WITHOUT_INVITE  # noqa: E402
from publish_search_gap_guides import GUIDES  # noqa: E402


def article(slug: str) -> str:
    html = (ROOT / "conteudos" / slug / "index.html").read_text(encoding="utf-8")
    return html.split('<article class="article-main">')[1].split("</article>")[0]


class GuideInvitesTest(unittest.TestCase):
    def test_every_guide_has_one_passage_or_a_declared_exception(self) -> None:
        slugs = {g["slug"] for g in GUIDES}
        self.assertLessEqual(set(INVITES) | WITHOUT_INVITE, slugs)
        for slug in slugs:
            html = article(slug)
            own = "data-service-link=" in html
            self.assertEqual(own + (slug in INVITES) + (slug in WITHOUT_INVITE), 1, slug)

    def test_single_contact_point_before_the_final_block(self) -> None:
        for g in GUIDES:
            slug = g["slug"]
            middle = article(slug).split('id="aplicar"')[0]
            expected = 0 if slug in WITHOUT_INVITE else 1
            self.assertEqual(middle.count(f'data-cta-id="convite-{slug}-whatsapp"'), expected, slug)

    def test_answer_comes_before_the_invite(self) -> None:
        for slug in INVITES:
            before = article(slug).split("data-guide-invite=")[0]
            self.assertIn("<h2", before, slug)
            self.assertRegex(before.split("</h2>", 1)[1], r"<(p|ul|ol|table|form)\b", slug)

    def test_no_repeated_sentence_and_indexable_destination(self) -> None:
        texts = [text for _, text in INVITES.values()]
        self.assertEqual(len(texts), len(set(texts)))
        for service, text in INVITES.values():
            self.assertEqual(len(re.findall(r"\[[^\]]+\]", text)), 1, text)
            html = (ROOT / service / "index.html").read_text(encoding="utf-8")
            self.assertNotIn('content="noindex', html, service)


if __name__ == "__main__":
    unittest.main()
