"""Standalone grades for a retry already committed by the first operator read."""

import unittest
from contextlib import contextmanager
from dataclasses import replace
from threading import Event

from packages.spine.tests import test_ac5_collector as routes
from packages.spine.tests.test_ac5_priority_during_polling import grade
from tools import ac5_collector as collector
from tools import ac5_qualification as grader


class AssignedOrder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.controls = routes.shared_baseline_runs()
        cls.retry_before_run = cls._collect_closed_receipt(retry_before_landing=True)

    @classmethod
    def _collect_closed_receipt(cls, *, retry_before_landing, roster=None):
        """Show one actionable page, then close the card after its provider retry."""
        site = routes.CollectorRoutes()
        site.completed_window = 10
        promoted = Event()
        target_key = "http_failure-003"

        def target(receipt):
            return site.rows[receipt.card_id]["content_text"].endswith(f"AC-5 {target_key}.")

        def retry(receipt):
            site.drive(receipt, collector.Fault("model_refusal"), collector.ObservedHealth("model_refusal"))
            promoted.set()

        def drive(receipt, fault, health):
            facts = site.drive(receipt, fault, health)
            if target(receipt) and retry_before_landing:
                retry(receipt)
            return facts

        @contextmanager
        def source(receipts):
            receipt = receipts[-1]
            if target(receipt):
                if retry_before_landing:
                    if not promoted.wait(3):
                        raise AssertionError("timed out waiting for pre-landing retry promotion")
                if len(receipts) == 1:
                    if not retry_before_landing:
                        retry(receipt)
                    site.rows[receipt.card_id]["base"] = "closed_not_campus"
                    site.drop.add(receipt.card_id)
            with site.evidence_window(receipts) as read:
                yield read

        try:
            site.setUp()
            return collector.collect_run(site.client, "fictional-early-retry", drive,
                                         roster=roster, evidence_window=source, poll_seconds=.001)
        finally:
            site.doCleanups()

    def _assert_closed_receipt_shape(self, run, *, retry_before_landing):
        target_key = "http_failure-003"
        row = next(row for row in run.observations if row.fixture_key == target_key)
        self.assertEqual(row.assigned_evidence[0], "outage")
        self.assertEqual(row.landing_evidence[0][0], "native_refusal" if retry_before_landing else "outage")
        self.assertEqual(row.landing_evidence[0], row.landing_evidence[1])
        self.assertEqual(dict(zip(row.observed_queue, row.observed_ranks))[row.intake_id],
                         1 if retry_before_landing else 2)
        self.assertNotIn(row.intake_id, dict(row.after_pass))
        self.assertEqual([side[0] for side in row.after_evidence], ["native_refusal"] * 2)

    def test_private_rank_snapshot_cannot_substitute_for_the_assigned_pass_event(self):
        row, *others = self.retry_before_run.observations
        run = replace(self.retry_before_run, run_id="fictional-missing-pass",
                      observations=(replace(row, assigned_evidence=None), *others))
        status, order, failures = grade([*self.controls, run])
        self.assertEqual((status, order), (1, "unknown"), failures)
        self.assertTrue(any("missing assigned committed outage" in problem for problem in failures))

    def test_refusal_before_first_page_changes_the_observed_rank_and_survives_closure(self):
        self._assert_closed_receipt_shape(self.retry_before_run, retry_before_landing=True)
        self.assertEqual(grade([*self.controls, self.retry_before_run]), (0, "observed pages passed", []))

    def test_closure_after_a_later_retry_cannot_establish_its_unseen_promoted_rank(self):
        all_fixtures = grader.fixtures()
        target_fixture = next(f for f in all_fixtures if f.key == "http_failure-003")
        roster = (*all_fixtures[:3], target_fixture)
        run = self._collect_closed_receipt(retry_before_landing=False, roster=roster)
        self._assert_closed_receipt_shape(run, retry_before_landing=False)
        reports = {row.intake_id: row.priority for row in run.observations}
        failures = grader.check_priority(run, reports)
        self.assertTrue(failures)
        self.assertTrue(all("unknown order" in problem for problem in failures), failures)
        self.assertTrue(any("missing post-pass receipt" in problem for problem in failures), failures)
