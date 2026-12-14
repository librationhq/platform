"""The first actionable GET can straddle an outage without changing a smoke report's priority."""

import os
import unittest
from contextlib import contextmanager
from threading import Event
from unittest.mock import patch

from packages.spine.tests import db_util
from tools import ac5_collector as collector, ac5_qualification as grader


class FixedTripwireAtLanding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def check_pages(self, *, during):
        keys = ("http_failure-001", "http_failure-002", "http_failure-003")
        roster = tuple(next(f for f in grader.fixtures() if f.key == key) for key in keys)
        allowed = [Event() for _ in roster]
        sealed = [Event() for _ in roster]
        pass_index = iter(range(len(roster)))
        pipeline = collector.run_pipeline
        get_page = collector._sample_page

        def run_pipeline(*args, **kwargs):
            i = next(pass_index)
            self.assertTrue(allowed[i].wait(5))
            result = pipeline(*args, **kwargs)
            sealed[i].set()
            return result

        def capture(client, receipts, window):
            i = len(receipts) - 1

            def release_pipeline():
                allowed[i].set()
                self.assertTrue(sealed[i].wait(5))

            if not (during and i == 1) or allowed[i].is_set():
                release_pipeline()
                return get_page(client, receipts, window)

            @contextmanager
            def bracketing(reports):
                with window(reports) as read:
                    def source():
                        facts = read()
                        if not allowed[i].is_set():
                            # The before-read already saw pending. The actual pass
                            # now commits before the public GET selects its rows.
                            release_pipeline()
                        return facts
                    yield source
            return get_page(client, receipts, bracketing)

        with patch.dict(os.environ, {"SPINE_DATABASE_URL": db_util.DSN, "SPINE_TENANT_ID": db_util.TENANT}), \
                patch.object(collector, "run_pipeline", side_effect=run_pipeline), \
                patch.object(collector, "_sample_page", side_effect=capture):
            run = collector.collect_database_run("fictional-fixed-priority", taxonomy_release="issue-taxonomy/v0",
                                                 pace_seconds=0, roster=roster)
        for fixture, row in zip(roster, run.observations, strict=True):
            self.assertIsNone(grader.check_case(fixture, row))
        smoke = run.observations[1]
        self.assertEqual(smoke.priority, "tripwire")
        self.assertEqual(smoke.polling_pages, ())
        self.assertEqual([fact[0] for fact in smoke.landing_evidence],
                         ["pending" if during else "outage", "outage"])
        self.assertEqual(smoke.landing_evidence[1], smoke.final_evidence)
        self.assertEqual(smoke.assigned_evidence[0], "outage")
        position = smoke.observed_queue.index(smoke.intake_id)
        self.assertEqual(smoke.observed_ranks[position], 1)
        self.assertLess(position, smoke.observed_ranks.index(3))
        self.assertEqual((roster[1].rank_before_floor, roster[1].effective_rank), (1, 1))
        return grader.check_priority(run, {row.intake_id: row.priority for row in run.observations})

    def test_an_outage_on_either_side_of_the_first_source_read_preserves_a_known_rank(self):
        self.assertEqual(self.check_pages(during=False), [])
        self.assertEqual(self.check_pages(during=True), [])
