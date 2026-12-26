"""The queue can serve a waiting person while another receipt is still processing."""

import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from unittest.mock import patch

from packages.spine.tests import test_ac5_collector as routes
from tools import ac5_collector as collector
from tools import ac5_qualification as grader


def grade(runs):
    with TemporaryDirectory() as directory:
        path = Path(directory) / "fictional-campaign.json"
        collector.write_transcript(path, runs)
        buf = io.StringIO()
        with redirect_stdout(buf):
            status = grader.main(["--require-queue-order", "--observations", str(path)])
    report = json.loads(buf.getvalue())
    return status, report["queue_order"], report["failures"]


class PollingPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.other_runs = list(routes.shared_baseline_runs())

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
            self.assertTrue(sampled.wait(60))
            with site.commit_lock:
                old["intake_rank"] = 1
            return site.drive(receipt, call, health)

        original = collector._sample_page
        def observe(*args):
            sample = original(*args)
            _, rows, order, _, earlier = sample
            if waiting and earlier.get(waiting[0]) == (source, source) and not sampled.is_set():
                new = next(row for row in rows if row["content_text"].endswith(target))
                pos = order.index((waiting[0], 3))
                witness.append((new["base"], any(rank == 2 for _, rank in order[:pos])))
                sampled.set()
            return sample

        try:
            site.setUp()
            with patch.object(collector, "_sample_page", side_effect=observe):
                run = collector.collect_run(site.client, "fictional-poll", drive,
                                            roster=grader.fixtures()[:4], poll_seconds=0.001)
        finally:
            site.doCleanups()
        self.assertEqual(witness, [("received", True)])
        row = next(r for r in run.observations if r.fixture_key == "first_failure-004")
        self.assertEqual(dict(zip(row.observed_queue, row.observed_ranks))[waiting[0]], 1)
        reports = {r.intake_id: r.priority for r in run.observations}
        failures = grader.check_priority(run, reports)
        self.assertTrue(failures, "Accepted a stale waiting rank without failure")
        self.assertTrue(
            any(f"expected effective rank 1 for {waiting[0]}, observed 3" in msg for msg in failures),
            failures,
        )

    def test_case_handled_after_a_correct_actionable_landing(self):
        target = "AC-5 http_failure-003."
        captured = []
        site = routes.CollectorRoutes()
        site.completed_window = 10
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
            with routes.ticking_clock(), patch.object(collector, "_operator_landing", side_effect=observe), \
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
