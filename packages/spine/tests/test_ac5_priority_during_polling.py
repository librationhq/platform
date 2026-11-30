"""The queue can serve a waiting person while another receipt is still processing."""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from unittest.mock import patch

from packages.spine.tests import test_ac5_collector as routes
from packages.spine.tests.test_ac5_campaign_observations import collect
from tools import ac5_collector as collector
from tools import ac5_qualification as grader


def grade(runs):
    with TemporaryDirectory() as directory:
        path = Path(directory) / "fictional-campaign.json"
        collector.write_transcript(path, runs)
        result = subprocess.run([sys.executable, grader.__file__, "--require-queue-order",
                                 "--observations", str(path)], capture_output=True, text=True)
    report = json.loads(result.stdout)
    return result.returncode, report["queue_order"], report["failures"]


class PollingPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.other_runs = [collect("fictional-a"), collect("fictional-b")]

    def test_waiting_refusal_is_graded_on_page_seen_before_next_receipt_is_actionable(self):
        source = ("native_refusal", "fictional-waiting-step")
        sampled = Event()
        witness = []
        waiting = []
        target = "AC-5 first_failure-004."
        site = routes.CollectorRoutes()

        def drive(receipt, call, health):
            if not site.rows[receipt.card_id]["content_text"].endswith(target):
                return site.drive(receipt, call, health)
            with site.commit_lock:
                old = next(row for row in site.rows.values()
                           if row["content_text"].endswith("AC-5 first_failure-001."))
                waiting.append(old["report_id"])
                site.step_store[old["report_id"]] = source
            self.assertTrue(sampled.wait(3))
            with site.commit_lock:
                old["intake_rank"] = 1
            return site.drive(receipt, call, health)

        original = collector._sample_page
        def observe(*args):
            sample = original(*args)
            _, rows, order, _, earlier = sample
            if waiting and earlier.get(waiting[0]) == source and not sampled.is_set():
                new = next(row for row in rows if row["content_text"].endswith(target))
                pos = order.index((waiting[0], 3))
                witness.append((new["base"], any(rank == 2 for _, rank in order[:pos])))
                sampled.set()
            return sample

        try:
            site.setUp()
            with patch.object(collector, "_sample_page", side_effect=observe):
                run = collector.collect_run(site.client, "fictional-poll", drive, poll_seconds=0.001)
        finally:
            site.doCleanups()
        self.assertEqual(witness, [("received", True)])
        row = next(r for r in run.observations if r.fixture_key == "first_failure-004")
        self.assertEqual(dict(zip(row.observed_queue, row.observed_ranks))[waiting[0]], 1)
        status, order, failures = grade([*self.other_runs, run])
        self.assertNotEqual(status, 0, f"Graded {order!r} after serving a stale rank: {failures}")

    def test_case_handled_after_a_correct_actionable_landing(self):
        target = "AC-5 http_failure-003."
        captured = []
        site = routes.CollectorRoutes()
        original = collector._operator_landing

        def observe(*args):
            result = original(*args)
            row = result[1]
            if row and row["content_text"].endswith(target):
                self.assertEqual(row["intake_rank"], 2)
                self.assertEqual([f[0] for f in result[3]], ["outage", "outage"])
                captured.append(row["report_id"])
            return result

        sample_page = collector._sample_page
        def handled_between_pages(client, receipts, window):
            if captured and receipts[-1].report_id == captured[0]:
                # The operator has disposed of this fictional report. Its registered
                # event remains committed, and closed cards leave the public queue.
                site.rows[receipts[-1].card_id]["base"] = "closed_not_campus"
                site.drop.add(receipts[-1].card_id)
            return sample_page(client, receipts, window)

        try:
            site.setUp()
            with patch.object(collector, "_operator_landing", side_effect=observe), \
                    patch.object(collector, "_sample_page", side_effect=handled_between_pages):
                run = collector.collect_run(site.client, "fictional-handled", site.drive, poll_seconds=0.001)
        finally:
            site.doCleanups()
        [report_id] = captured
        row = next(r for r in run.observations if r.fixture_key == "http_failure-003")
        self.assertEqual(dict(zip(row.observed_queue, row.observed_ranks))[report_id], 2)
        self.assertEqual(set(row.observed_ranks), {1, 2, 3})
        self.assertNotIn(report_id, dict(row.after_pass))
        self.assertEqual(row.final_evidence, row.landing_evidence[0])
        status, order, failures = grade([*self.other_runs, run])
        self.assertEqual(status, 0, f"Graded {order!r} for a case already handled: {failures[:1]}")
