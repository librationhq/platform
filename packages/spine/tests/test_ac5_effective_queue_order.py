"""AC-5 must distinguish the public queue's effective priority lanes."""

import unittest

from packages.spine.tests.test_ac5_campaign_observations import collect, grade
from tools import ac5_qualification as grader


def order_like_console(rows):
    # 0018's spine.triage_rank gives native refusal rank 1,
    # independently of the report's original language/words.
    tier = {"normal": 3, "lep_low_confidence": 2, "tripwire_lexicon": 1}
    for row in rows:
        if row.base == "triage_review":
            refused = "AC-5 model_refusal-" in row.content_text
            row.intake_rank = 1 if refused else tier[row.intake_priority]
    rows.sort(key=lambda row: (row.intake_rank, row.card_created_at, str(row.card_id)))


class EffectiveQueueOrder(unittest.TestCase):
    def test_ordinary_intake_with_native_refusal_earns_its_place_in_the_first_lane(self):
        observed = []
        def serve_lawful_order(rows):
            order_like_console(rows)
            keys = {row.content_text.rsplit(" ", 1)[1]: i for i, row in enumerate(rows)}
            if "http_failure-003." in keys:
                normal = keys["model_refusal-001."]
                lep = keys["http_failure-003."]
                if rows[lep].base == "triage_review":
                    observed.append((rows[normal].intake_priority, rows[normal].intake_rank,
                                     rows[lep].intake_rank, normal < lep))

        run = collect("fictional-refusal-first", queue_change=serve_lawful_order)
        self.assertIn(("normal", 1, 2, True), observed)
        outcomes = {r.fixture_key: r.outcome for r in run.observations}
        self.assertEqual(outcomes["model_refusal-001"], "native_refusal")
        self.assertEqual(outcomes["http_failure-003"], "http_5xx")
        other_runs = [collect(name, queue_change=order_like_console)
                      for name in ("fictional-lawful-a", "fictional-lawful-b")]
        status, timed, failures = grade([*other_runs, run])
        self.assertEqual(timed, 780)
        self.assertEqual(status, 0, f"Lawfully ranked queue rejected: {failures[:1]}")

    def test_tripwire_and_lep_have_distinct_positions_in_an_outage(self):
        observed = []

        def lep_before_tripwire(rows):
            if len(rows) == 3 and all(row.base == "triage_review" for row in rows):
                # Both priority rows still precede the ordinary row.
                rows.sort(key=lambda row: {"lep_low_confidence": 0, "tripwire_lexicon": 1,
                                           "normal": 2}[row.intake_priority])
                observed.append(tuple(row.intake_priority for row in rows))

        roster = [f for f in grader.fixtures() if f.group == "breaker_blocked"][:3]
        run = collect("fictional-tripwire-behind-lep", roster=roster, queue_change=lep_before_tripwire)
        self.assertIn(("lep_low_confidence", "tripwire_lexicon", "normal"), observed)
        self.assertTrue(all(r.breaker == "open" and r.outcome == "no_provider_call"
                            for r in run.observations))
        for fixture, row in zip(roster, run.observations, strict=True):
            self.assertIsNone(grader.check_case(fixture, row))
        reports = {row.intake_id: fixture.priority for fixture, row
                   in zip(roster, run.observations, strict=True)}
        failures = grader.check_priority(run, reports)
        self.assertTrue(failures, "Inverted priority lanes accepted without a finding")
