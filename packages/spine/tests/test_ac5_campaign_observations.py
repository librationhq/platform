"""Fictional AC-5 campaigns collected through public intake and operator queue."""

import json
import subprocess
import sys
import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from packages.spine.tests import test_ac5_collector as routes
from tools import ac5_collector as collector
from tools import ac5_qualification as grader


def collect(run_id, *, roster=None, queue_change=None):
    class FictionalRoutes(routes.CollectorRoutes):
        def read_queue(self, conn, *, tenant_id):
            page = super().read_queue(conn, tenant_id=tenant_id)
            if queue_change:
                queue_change(page.rows)
            return page

    site = FictionalRoutes()
    try:
        site.setUp()
        return collector.collect_run(
            site.client, run_id, site.drive, roster=roster, poll_seconds=0.001,
        )
    finally:
        site.doCleanups()


def grade(runs):
    with TemporaryDirectory() as temp:
        path = Path(temp) / "fictional.json"
        collector.write_transcript(path, runs)
        result = subprocess.run(
            [sys.executable, grader.__file__, "--observations", str(path)],
            capture_output=True, text=True, check=False,
        )
    details = json.loads(result.stdout)
    count = sum(group["timed"] for group in details["statistics"])
    return result.returncode, count, details["failures"]


class CampaignObservations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = [collect("fictional-first"), collect("fictional-second")]

    def assert_campaign_rejected(self, run):
        status, timed, failures = grade([*self.baseline, run])
        self.assertNotEqual(status, 0, f"Grader credited {timed} timed reports. Failures: {failures}")

    def test_a_listed_fixture_requires_its_own_submitted_report(self):
        roster = list(grader.fixtures())
        self.assertEqual((roster[3].key, roster[4].key), ("first_failure-004", "first_failure-005"))
        roster[4] = replace(roster[4], text=roster[3].text)
        run = collect("fictional-repeated-input", roster=roster)
        self.assertEqual(len({row.intake_raw for row in run.observations}), 259)
        self.assertEqual(len({row.intake_id for row in run.observations}), 260)
        self.assert_campaign_rejected(run)

    def test_priority_comparison_includes_a_smoke_report_dropped_into_the_ordinary_lane(self):
        target = "first_failure-002"
        observed_behind_ordinary = []

        def lower_smoke_report(rows):
            for row in rows:
                if row.content_text.endswith(f"AC-5 {target}."):
                    row.intake_priority = "normal"
                    row.intake_rank = 2
            rows.sort(key=lambda row: (row.intake_rank, str(row.card_id)))
            for i, row in enumerate(rows):
                if row.content_text.endswith(f"AC-5 {target}.") and row.base == "triage_review":
                    observed_behind_ordinary.append(any(r.intake_priority == "normal" for r in rows[:i]))

        run = collect("fictional-smoke-in-ordinary", queue_change=lower_smoke_report)
        row = next(row for row in run.observations if row.fixture_key == target)
        self.assertIn("smoke", row.intake_raw)
        self.assertIn(True, observed_behind_ordinary)
        self.assertEqual(row.priority, "ordinary")
        self.assertEqual(len(run.priority), 64)
        self.assert_campaign_rejected(run)

    def test_a_later_ordinary_arrival_must_not_overtake_waiting_priority_reports(self):
        inversions = []

        def ordinary_to_front(rows):
            for i, row in enumerate(rows):
                if row.content_text.endswith("AC-5 failed_probe-020."):
                    rows.insert(0, rows.pop(i))
                    if row.base == "triage_review":
                        inversions.append((rows[0].intake_priority, rows[1].intake_priority))
                    break

        run = collect("fictional-last-ordinary-first", queue_change=ordinary_to_front)
        self.assertIn(("normal", "tripwire_lexicon"), inversions)
        self.assertEqual(len(run.priority), 65)
        self.assert_campaign_rejected(run)
