"""Database smoke for the AC-5 collector. #577 owns timed qualification."""

import os
import unittest
from unittest.mock import patch

from packages.spine.tests import db_util
from tools import ac5_collector as collector, ac5_qualification as qualifier


class CollectorDatabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def test_both_public_routes_see_all_five_fictional_provider_conditions(self):
        cases = {fixture.key: fixture for fixture in qualifier.fixtures()}
        roster = tuple(cases[key] for key in (
            "first_failure-001", "breaker_blocked-002", "model_refusal-001",
            "http_failure-003", "failed_probe-001",
        ))
        with patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": db_util.TENANT,
        }):
            run = collector.collect_database_run(
                "fictional-db-smoke", taxonomy_release="issue-taxonomy/v0",
                pace_seconds=0.0, roster=roster,
            )
        self.assertEqual(len(run.observations), len(roster))
        for fixture, row in zip(roster, run.observations, strict=True):
            self.assertIsNone(qualifier.check_case(fixture, row), (fixture.key, row))
        for fixture, row in zip(roster, run.observations, strict=True):
            expected = "native_refusal" if fixture.group == "model_refusal" else "outage"
            self.assertEqual(row.assigned_evidence[0], expected)
            self.assertTrue(row.assigned_evidence[1])
            self.assertEqual(row.final_evidence[0], expected)
            self.assertTrue(row.final_evidence[1])
            if row.after_pass is not None:
                for fact in row.after_evidence:
                    self.assertEqual(fact[0], expected)
                self.assertEqual(dict(row.after_pass)[row.intake_id], fixture.effective_rank)
        chronology = qualifier.ac5_chronology.resolve(run, cases)
        self.assertEqual(chronology.failures, [])
        for index, row in enumerate(run.observations):
            pages = chronology.by_receipt[row.intake_id]
            self.assertIn((index, "landing"), pages)
            if row.after_pass is not None:
                self.assertTrue(pages[index, "after"].assigned_proven)
        reports = {row.intake_id: row.priority for row in run.observations}
        problems = qualifier.check_priority(run, reports)
        self.assertTrue(all("source commit overlapped" in reason for reason in problems), problems)
