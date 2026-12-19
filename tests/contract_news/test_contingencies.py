"""Contingencies that keep one new story per Sao Paulo day (ADR-NEWS-001, 30/11/2026)."""

from __future__ import annotations

import json
import tempfile
import unittest
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

from editorial_fixtures import editorial_draft
from scripts.contract_news.core import NewsError
from scripts.contract_news.pipeline import Settings, generate, release_reserve, source_state
from test_pipeline import NOW, FakeClient, document, fact

EVENING = NOW + timedelta(hours=6)  # 19:00 in Sao Paulo, after the release hour
NEXT_MORNING = NOW + timedelta(days=1)  # 13:00 the next day
NEXT_EVENING = EVENING + timedelta(days=1)


class ScriptedClient(FakeClient):
    """FakeClient whose generate/review answers follow a script, then default."""

    def __init__(self, drafts=(), reviews=(), failures=()):
        super().__init__()
        self.drafts = list(drafts)
        self.reviews = list(reviews)
        self.failures = list(failures)
        self.contexts = []

    def call(self, stage, facts, rendered=None):
        if self.failures and self.failures[0][0] == stage:
            self.calls.append((stage, facts["id"]))
            raise self.failures.pop(0)[1]
        if stage == "generate":
            self.contexts.append(rendered)
            if self.drafts:
                self.calls.append((stage, facts["id"]))
                return self.drafts.pop(0)(facts)
        if stage == "review" and self.reviews:
            self.calls.append((stage, facts["id"]))
            return self.reviews.pop(0)
        return super().call(stage, facts, rendered)


def unattributed(facts):
    draft = editorial_draft(facts)
    for key in ("title", "description", "lead"):
        draft[key] = draft[key].replace("PNCP", "portal").replace("pncp", "portal")
    draft["paragraphs"] = [p.replace("PNCP", "portal") for p in draft["paragraphs"]]
    draft["editorial"] = json.loads(json.dumps(draft["editorial"]).replace("PNCP", "portal"))
    return draft


REJECTED_REVIEW = {"supported": True, "issues": ["O lead repete o título."], "factual_accuracy": True,
                   "editorial_quality": False, "technical_value": True, "source_traceability": True,
                   "publication_ready": False}


class ContingencyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.settings = Settings(root / "private", root / "public", enabled=True, repairs_per_attempt=1,
                                 transient_retries=1, reserve_max=3)

    def tearDown(self):
        self.tmp.cleanup()

    def run_pipeline(self, *facts, client=None, now=NOW, settings=None):
        return generate(document(*facts, at=now), settings or self.settings, client=client or FakeClient(), now=now)

    def articles(self):
        pointer = json.loads((self.settings.output_dir / "current.json").read_text())
        return json.loads((self.settings.output_dir / pointer["file"]).read_text())["articles"]

    def ledger(self):
        return json.loads((self.settings.state_dir / "ledger.json").read_text())

    # F1: deterministic validator rejection
    def test_rejected_draft_is_rewritten_once_from_the_same_research(self):
        client = ScriptedClient(drafts=[unattributed])

        result = self.run_pipeline(fact(), client=client)

        self.assertEqual(result["published"], 1)
        stages = [stage for stage, _ in client.calls]
        self.assertEqual(stages, ["research", "analyze", "generate", "generate", "review"])
        revision = client.contexts[1]["revision"]
        self.assertEqual(revision["violation"], "missing_source_attribution")
        self.assertEqual(revision["origin"], "confenge_validation")
        self.assertIn("PNCP", revision["guidance"])
        self.assertEqual(client.contexts[1]["research"], client.contexts[0]["research"])
        attempt, = self.ledger()["attempts"].values()
        self.assertEqual((attempt["status"], attempt["repaired_from"]), ("accepted", "missing_source_attribution"))

    # F1: editorial review rejection carries the reviewer's issues
    def test_review_rejection_is_repaired_with_the_reviewer_issues(self):
        client = ScriptedClient(reviews=[REJECTED_REVIEW])

        result = self.run_pipeline(fact(), client=client)

        self.assertEqual(result["published"], 1)
        self.assertEqual([s for s, _ in client.calls], ["research", "analyze", "generate", "review", "generate", "review"])
        self.assertEqual(client.contexts[1]["revision"]["review_issues"], ["O lead repete o título."])

    def test_a_second_rejection_is_final(self):
        client = ScriptedClient(drafts=[unattributed, unattributed])

        result = self.run_pipeline(fact(), client=client)

        self.assertEqual(result["published"], 0)
        self.assertIn("missing_source_attribution", result["rejections"])
        self.assertEqual([s for s, _ in client.calls].count("generate"), 2)

    def test_repair_is_off_by_default_in_the_library(self):
        client = ScriptedClient(drafts=[unattributed])

        result = self.run_pipeline(fact(), client=client, settings=replace(self.settings, repairs_per_attempt=0))

        self.assertEqual(result["published"], 0)
        self.assertEqual([s for s, _ in client.calls], ["research", "analyze", "generate"])

    def test_repair_never_exceeds_the_daily_call_ceiling(self):
        # 12 calls: two articles use 8, the third needs 4 and has no room for a repair.
        client = ScriptedClient(drafts=[editorial_draft, editorial_draft, unattributed])
        settings = replace(self.settings, max_per_run=2, reserve_max=0)
        self.run_pipeline(fact(1), fact(2), client=client, settings=settings)
        result = self.run_pipeline(fact(1), fact(2), fact(3), client=client, settings=settings)

        self.assertEqual(result["published"], 0)
        self.assertEqual(self.ledger()["budget"][str(NOW.date())]["calls"], 11)
        self.assertNotIn("repaired_from", [a for a in self.ledger()["attempts"].values() if a["status"] == "rejected"][0])

    # F4: transient inference failures
    def test_a_transient_api_failure_is_retried_once(self):
        client = ScriptedClient(failures=[("research", NewsError("anthropic_http_503"))])

        result = self.run_pipeline(fact(), client=client)

        self.assertEqual(result["published"], 1)
        self.assertEqual([s for s, _ in client.calls], ["research", "research", "analyze", "generate", "review"])
        self.assertEqual(self.ledger()["budget"][str(NOW.date())]["calls"], 5)

    def test_a_permanent_api_failure_is_not_retried(self):
        client = ScriptedClient(failures=[("research", NewsError("anthropic_http_401"))])

        result = self.run_pipeline(fact(), client=client)

        self.assertEqual(result["published"], 0)
        self.assertEqual([s for s, _ in client.calls], ["research"])

    def test_an_account_failure_spends_neither_the_contract_nor_the_day(self):
        client = ScriptedClient(failures=[("research", NewsError("anthropic_credit_exhausted"))])

        failed = self.run_pipeline(fact(1), fact(2), client=client)

        self.assertEqual(failed["rejections"], ["anthropic_credit_exhausted"])
        self.assertEqual(len(client.calls), 1)
        budget = self.ledger()["budget"][str(NOW.date())]
        self.assertEqual((budget["attempts"], budget["calls"]), (0, 0))
        self.assertEqual(self.run_pipeline(fact(1), fact(2))["published"], 1)

    def test_contracts_spent_by_the_former_provider_outage_get_one_new_attempt(self):
        self.run_pipeline(fact(), client=ScriptedClient(failures=[("research", NewsError("openai_agents_turn_failed"))]))
        refused = self.run_pipeline(fact(), client=ScriptedClient(failures=[("research", NewsError("anthropic_refusal"))]))
        self.assertEqual(refused["attempted"], 1)
        self.assertEqual(self.run_pipeline(fact())["attempted"], 0)

    def test_two_transient_failures_end_the_attempt(self):
        client = ScriptedClient(failures=[("analyze", NewsError("anthropic_timeout")),
                                          ("analyze", NewsError("anthropic_timeout"))])

        result = self.run_pipeline(fact(), client=client)

        self.assertEqual(result["rejections"], ["anthropic_timeout"])

    # F3/F5/F6: supply, inference or scheduling fail for a whole day
    def test_a_second_new_story_of_the_day_is_held_in_reserve(self):
        result = self.run_pipeline(fact(1), fact(2))

        self.assertEqual((result["published"], result["reserved"]), (1, 1))
        self.assertEqual(len(self.articles()), 1)
        held, = self.ledger()["reserve"]
        self.assertNotIn(held, {article["id"] for article in self.articles()})
        self.assertEqual(source_state(self.settings.state_dir)["published_ids"], sorted([fact(1)["id"], fact(2)["id"]]))

    def test_reserve_approved_after_last_public_snapshot_survives_reload(self):
        self.run_pipeline(fact(1))
        published_snapshot = self.ledger()["changed_at"]

        approved_later = self.run_pipeline(fact(2), now=NOW + timedelta(minutes=30))
        self.assertEqual((approved_later["published"], approved_later["reserved"]), (0, 1))
        self.assertEqual(self.ledger()["changed_at"], published_snapshot)
        self.assertEqual(len(self.articles()), 1)

        result = release_reserve(self.settings, now=NEXT_EVENING)
        self.assertEqual((result["published"], result["reserve_status"]), (1, "released"))
        released = next(article for article in self.articles() if article["id"] == fact(2)["id"])
        self.assertEqual(released["published_at"], NEXT_EVENING.isoformat().replace("+00:00", "Z"))
        self.assertEqual(self.ledger()["reserve"], {})

    def test_reserve_rejects_dates_that_do_not_match_its_approval(self):
        self.run_pipeline(fact(1), fact(2))
        ledger = self.ledger()
        row, = ledger["reserve"].values()
        row["article"]["modified_at"] = (NOW - timedelta(minutes=1)).isoformat()
        (self.settings.state_dir / "ledger.json").write_text(json.dumps(ledger))
        with self.assertRaisesRegex(NewsError, "invalid_article_times"):
            release_reserve(self.settings, now=NEXT_EVENING)
        self.assertEqual(len(self.articles()), 1)

    def test_the_reserve_covers_a_day_without_supply_only_in_the_evening(self):
        self.run_pipeline(fact(1), fact(2))
        held, = self.ledger()["reserve"]

        morning = self.run_pipeline(now=NEXT_MORNING)
        self.assertEqual(morning["reserve_status"], "waiting")
        self.assertFalse(morning["daily_target_met"])

        evening = self.run_pipeline(now=NEXT_EVENING)
        self.assertEqual(evening["reserve_status"], "released")
        self.assertTrue(evening["daily_target_met"])
        released = next(article for article in self.articles() if article["id"] == held)
        self.assertEqual(released["published_at"], NEXT_EVENING.isoformat().replace("+00:00", "Z"))
        self.assertEqual(self.ledger()["reserve"], {})

    def test_release_reserve_works_without_producer_or_api(self):
        self.run_pipeline(fact(1), fact(2))

        result = release_reserve(self.settings, now=NEXT_EVENING)

        self.assertEqual((result["status"], result["reserve_status"], result["daily_target_met"]),
                         ("published", "released", True))
        self.assertEqual(len(self.articles()), 2)
        again = release_reserve(self.settings, now=NEXT_EVENING + timedelta(minutes=5))
        self.assertEqual((again["status"], again["reserve_status"]), ("unchanged", "target_met"))
        self.assertEqual(len(self.articles()), 2)

    def test_a_fresh_story_keeps_the_reserve_for_another_day(self):
        self.run_pipeline(fact(1), fact(2))

        # 09:00 the next day: the fixture's source check is still within 26 hours.
        result = self.run_pipeline(fact(3), now=NOW + timedelta(hours=20))

        self.assertEqual(result["new_published"], 1)
        self.assertEqual(result["reserve_status"], "target_met")
        self.assertEqual(len(self.ledger()["reserve"]), 1)

    def test_stale_reserve_is_dropped_instead_of_published(self):
        self.run_pipeline(fact(1), fact(2))

        result = release_reserve(self.settings, now=EVENING + timedelta(days=6))

        self.assertEqual((result["reserve_status"], result["reserve_dropped"]), ("empty", 1))
        self.assertFalse(result["daily_target_met"])
        self.assertEqual(len(self.articles()), 1)

    def test_changed_facts_discard_the_held_text(self):
        self.run_pipeline(fact(1), fact(2))
        changed = fact(2, value="2100000.0000")

        result = self.run_pipeline(changed, now=NOW + timedelta(minutes=30))

        self.assertEqual(result["reserved"], 1)  # rewritten from the new facts and held again
        held = self.ledger()["reserve"][changed["id"]]
        self.assertEqual(held["article"]["facts"]["value"]["amount"], "2100000.0000")

    def test_reserve_is_bounded(self):
        settings = replace(self.settings, reserve_max=1)
        self.run_pipeline(fact(1), fact(2), settings=settings)

        result = self.run_pipeline(fact(3), now=NOW + timedelta(minutes=30), settings=settings)

        self.assertEqual((result["reserved"], result["new_published"]), (0, 1))
        self.assertEqual(len(self.ledger()["reserve"]), 1)

    def test_release_respects_the_kill_switch(self):
        self.run_pipeline(fact(1), fact(2))
        (self.settings.state_dir / "STOP").touch()

        self.assertEqual(release_reserve(self.settings, now=NEXT_EVENING)["status"], "disabled")
        self.assertEqual(len(self.articles()), 1)

    def test_contingency_limits_are_bounded(self):
        for field, value in (("repairs_per_attempt", 2), ("transient_retries", 2), ("reserve_max", 5),
                             ("release_from_hour", 24), ("reserve_max", -1)):
            with self.subTest(field=field, value=value), self.assertRaises(NewsError):
                replace(self.settings, **{field: value}).validate()


if __name__ == "__main__":
    unittest.main()
