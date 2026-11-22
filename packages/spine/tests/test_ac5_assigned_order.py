"""Standalone grades for a retry already committed by the first operator read."""

import unittest
from contextlib import contextmanager
from dataclasses import replace
from threading import Event

from packages.spine.tests import test_ac5_collector as routes
from packages.spine.tests.test_ac5_campaign_observations import collect
from packages.spine.tests.test_ac5_priority_during_polling import grade
from tools import ac5_collector as collector


class AssignedOrder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.controls = (collect("fictional-base-a"), collect("fictional-base-b"))

    def test_private_rank_snapshot_cannot_substitute_for_the_assigned_pass_event(self):
        original = self.controls[0]
        row, *others = original.observations
        run = replace(original, run_id="fictional-missing-pass",
                      observations=(replace(row, assigned_evidence=None), *others))
        status, order, failures = grade([*self.controls, run])
        self.assertEqual((status, order), (1, "unknown"), failures)
        self.assertTrue(any("missing assigned committed outage" in problem for problem in failures))

    def closed_receipt(self, *, retry_before_landing):
        """Show one actionable page, then close the card after its provider retry."""
        site = routes.CollectorRoutes()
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
                    self.assertTrue(promoted.wait(3))
                if len(receipts) == 1:
                    if not retry_before_landing:
                        retry(receipt)
                    site.rows[receipt.card_id]["base"] = "closed_not_campus"
                    site.drop.add(receipt.card_id)
            with site.evidence_window(receipts) as read:
                yield read

        try:
            site.setUp()
            run = collector.collect_run(site.client, "fictional-early-retry", drive,
                                        evidence_window=source, poll_seconds=.001)
        finally:
            site.doCleanups()
        row = next(row for row in run.observations if row.fixture_key == target_key)
        self.assertEqual(row.assigned_evidence[0], "outage")
        self.assertEqual(row.landing_evidence[0][0], "native_refusal" if retry_before_landing else "outage")
        self.assertEqual(row.landing_evidence[0], row.landing_evidence[1])
        self.assertEqual(dict(zip(row.observed_queue, row.observed_ranks))[row.intake_id],
                         1 if retry_before_landing else 2)
        self.assertNotIn(row.intake_id, dict(row.after_pass))
        self.assertEqual([side[0] for side in row.after_evidence], ["native_refusal"] * 2)
        return grade([*self.controls, run])

    def test_refusal_before_first_page_changes_the_observed_rank_and_survives_closure(self):
        self.assertEqual(self.closed_receipt(retry_before_landing=True), (0, "observed pages passed", []))

    def test_closure_after_a_later_retry_cannot_establish_its_unseen_promoted_rank(self):
        status, order, failures = self.closed_receipt(retry_before_landing=False)
        self.assertEqual((status, order), (1, "unknown"), failures)
        self.assertTrue(any("missing post-pass receipt" in problem for problem in failures))
