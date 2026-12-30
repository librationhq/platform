"""An early public rank can be checked only against what was known at that GET."""

import unittest
from dataclasses import replace
from threading import Event
from unittest.mock import patch

from packages.spine.tests import test_ac5_collector as routes
from tools import ac5_collector as collector
from tools import ac5_qualification as grader


class ArrivalOrder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        roster = grader.fixtures()[:3]  # ordinary, lexical tripwire, LEP
        sampled = {fixture.text: Event() for fixture in roster}
        site = routes.CollectorRoutes()
        original = collector._sample_page

        def drive(receipt, call, health):
            text = site.rows[receipt.card_id]["content_text"]
            if not sampled[text].wait(5):
                raise AssertionError("The early public GET never returned")
            return site.drive(receipt, call, health)

        def sample(*args):
            result = original(*args)
            for row in result[1]:
                if row["base"] == "received":
                    sampled[row["content_text"]].set()
            return result

        try:
            site.setUp()
            with patch.object(collector, "_sample_page", side_effect=sample):
                cls.run_record = collector.collect_run(site.client, "fictional-arrivals", drive,
                                                       roster=roster, poll_seconds=.001)
        finally:
            site.doCleanups()

    def grade_last_poll(self, index, *, rank, evidence, missing_assignment=False):
        rows = list(self.run_record.observations)
        row = rows[index]
        *earlier, last = row.polling_pages
        self.assertEqual(last.current, (row.intake_id, row.intake_card_id, "received", False))
        self.assertEqual(last.evidence, (("pending", None), ("pending", None)))
        page = [(key, rank if key == row.intake_id else old) for key, old in last.page]
        page.sort(key=lambda item: item[1])
        last = replace(last, page=page, evidence=evidence)
        rows[index] = replace(row, polling_pages=(*earlier, last),
                              assigned_evidence=None if missing_assignment else row.assigned_evidence)
        return grader.check_priority(replace(self.run_record, observations=rows),
                                     {r.intake_id: r.priority for r in rows})

    def test_tripwire_rank_is_known_from_intake_even_without_early_provider_facts(self):
        self.assertEqual(self.grade_last_poll(1, rank=1, evidence=(None, None)), [])
        failures = self.grade_last_poll(1, rank=3, evidence=(None, None))
        self.assertEqual(len(failures), 1, failures)
        self.assertIn("expected effective rank 1", failures[0])

    def test_an_ordinary_arrival_cannot_claim_a_refusal_rank_while_its_pass_is_pending(self):
        pending = (("pending", None), ("pending", None))
        self.assertEqual(self.grade_last_poll(0, rank=3, evidence=pending), [])
        failures = self.grade_last_poll(0, rank=1, evidence=pending)
        self.assertEqual(len(failures), 1, failures)
        self.assertIn("expected effective rank 3", failures[0])

    def test_an_ordinary_outage_committing_during_the_get_preserves_rank_three(self):
        ordinary = self.run_record.observations[0]
        bracket = (("pending", None), ordinary.assigned_evidence)
        self.assertEqual(self.grade_last_poll(0, rank=3, evidence=bracket), [])

    def test_one_early_source_read_still_constrains_a_tripwires_later_evidence(self):
        bracket = (("native_refusal", "fictional-early-refusal"), None)
        failures = self.grade_last_poll(1, rank=1, evidence=bracket)
        self.assertTrue(any("independent source records disagree" in problem for problem in failures))

    def test_conflicting_provider_reads_cannot_hide_a_wrong_lexical_rank(self):
        tripwire = self.run_record.observations[1]
        backwards = (tripwire.assigned_evidence, ("pending", None))
        failures = self.grade_last_poll(1, rank=3, evidence=backwards)
        self.assertTrue(any("independent source records disagree" in problem for problem in failures))
        self.assertTrue(any("expected effective rank 1" in problem for problem in failures))

    def test_a_waiting_lep_report_owes_rank_two_before_and_while_its_outage_commits(self):
        # Ruling 264: unread before the outage commits and after it, so the overlap
        # hides nothing. An overlap that does change the rank stays unknown:
        # `test_committed_step_overlapping_the_exact_queue_get_leaves_order_unknown`.
        lep = self.run_record.observations[2]
        pending = ("pending", None)
        for bracket in ((pending, pending), (pending, lep.assigned_evidence)):
            with self.subTest(bracket=bracket):
                self.assertEqual(self.grade_last_poll(2, rank=2, evidence=bracket), [])
                failures = self.grade_last_poll(2, rank=3, evidence=bracket)
                self.assertEqual(len(failures), 1, failures)
                self.assertIn("expected effective rank 2", failures[0])

    def test_a_correct_early_tripwire_cannot_establish_an_unseen_assigned_event(self):
        failures = self.grade_last_poll(1, rank=1, evidence=(None, None), missing_assignment=True)
        self.assertEqual(len(failures), 1, failures)
        self.assertIn("unknown order, missing assigned committed outage", failures[0])
