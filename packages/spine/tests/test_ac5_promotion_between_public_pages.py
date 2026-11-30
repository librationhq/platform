"""An intervening provider retry can promote a waiting report between public reads."""

import unittest
from contextlib import contextmanager

from packages.spine.tests import test_ac5_collector as routes
from packages.spine.tests.test_ac5_campaign_observations import collect
from packages.spine.tests.test_ac5_priority_during_polling import grade
from tools import ac5_collector as collector


class BetweenPublicPages(unittest.TestCase):
    def test_two_correct_public_pages_survive_a_retry_on_either_side_of_the_private_sample(self):
        baseline = [collect("fictional-control-a"), collect("fictional-control-b")]
        target = "http_failure-003"
        for retry_first in (False, True):
            with self.subTest(retry_first=retry_first):
                site = routes.CollectorRoutes()
                steps = []

                def retry(receipt):
                    original = site.step_store[receipt.report_id]
                    fault = collector.Fault("model_refusal")
                    facts = site.drive(receipt, fault, collector.ObservedHealth("model_refusal"))
                    self.assertTrue(fault.native_refusal)
                    self.assertEqual(facts["causes"], {"refusal"})
                    steps.extend([original, site.step_store[receipt.report_id]])

                @contextmanager
                def source(receipts):
                    receipt = receipts[-1]
                    # Only the private end-of-pass lookup requests this single receipt.
                    single = (len(receipts) == 1 and
                              site.rows[receipt.card_id]["content_text"].endswith(f"AC-5 {target}."))
                    if single and retry_first:
                        retry(receipt)
                    with site.evidence_window(receipts) as read:
                        yield read
                    if single and not retry_first:
                        retry(receipt)

                try:
                    site.setUp()
                    run = collector.collect_run(site.client, "fictional-between-pages", site.drive,
                                                evidence_window=source, poll_seconds=0.001)
                finally:
                    site.doCleanups()

                row = next(r for r in run.observations if r.fixture_key == target)
                self.assertEqual(row.outcome, "http_5xx")
                self.assertEqual(row.http_status, 503)
                outage, refusal = steps
                self.assertEqual((outage[0], refusal[0]), ("outage", "native_refusal"))
                self.assertNotEqual(outage[1], refusal[1])
                self.assertEqual(row.landing_evidence, (outage, outage))
                self.assertEqual(dict(zip(row.observed_queue, row.observed_ranks))[row.intake_id], 2)
                self.assertEqual(row.after_evidence, (refusal, refusal))
                self.assertEqual(dict(row.after_pass)[row.intake_id], 1)
                self.assertEqual({rank for _, rank in row.after_pass}, {1, 2, 3})
                self.assertEqual(row.final_evidence, refusal if retry_first else outage)
                self.assertEqual(grade([*baseline, run]), (0, "observed pages passed", []))
