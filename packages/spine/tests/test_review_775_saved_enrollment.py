"""Resuming the remaining corpus file retains the enrolled rows already sealed."""
import json
import unittest
from unittest.mock import patch

import psycopg

from evals.tranche import run_tranche as tranche
from packages.spine.tests import db_util, test_tranche_u7_source_metric as metric


class SavedEnrollment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def test_suffix_replay_preserves_unavailable_count_for_a_saved_enrolled_row(self):
        cli = metric.TrancheSourceMetric()
        cli.setUp()
        self.addCleanup(cli.doCleanups)
        first, second = [
            (dict(cli.packets[1], id=f"fictional.review.saved.{i}", tranche_u7_received_at=cli.stamp),
             {"source_and_timestamp": "channel: member_sms, received: " + cli.stamp})
            for i in (1, 2)
        ]
        both = cli.directory / "both.json"
        suffix = cli.directory / "remaining.json"
        cli.corpus = both
        assemble = tranche.worker.assemble_understanding
        started = []

        def stop_before_second(*args, **kwargs):
            if started:
                raise RuntimeError("fixture stopped after the first case checkpoint")
            started.append(True)
            return assemble(*args, **kwargs)

        with (patch.object(tranche.worker, "assemble_understanding", stop_before_second),
              self.assertRaisesRegex(RuntimeError, "after the first case checkpoint")):
            cli.invoke([first, second], fresh=False, standalone=True)
        partial = json.loads(cli.output.read_text())
        self.assertNotIn("strata", partial)
        old, = partial["results"]
        self.assertNotIn("u7_fresh_source", old)
        capture = old["u7_source_capture"]
        self.assertEqual(capture["status"], "observed")
        with psycopg.connect(db_util.DSN) as conn:
            sql, = conn.execute(
                "SELECT r.source_channel, a.model_id FROM spine.reports r "
                "JOIN spine.ai_runs a USING (tenant_id, card_id) "
                "WHERE r.report_id=%s AND a.run_id=%s AND a.step='u7'",
                (capture["report_id"], capture["run_id"])).fetchall()
        self.assertEqual(sql, ("member_sms", "corpus-scripted"))

        # A continuation can name just the remaining corpus without dispatching the first card again.
        cli.corpus = suffix
        resumed, steps = cli.invoke([second], standalone=True)
        self.assertEqual(len(steps), 7)
        self.assertEqual(resumed["results"][0], old)
        self.assertEqual(resumed["results"][1]["u7_fresh_source"], "correct")
        cli.corpus = both
        complete, steps = cli.invoke([first, second], standalone=True)
        self.assertEqual(steps, [])
        cli.corpus = suffix
        replay, steps = cli.invoke([second], standalone=True)
        self.assertEqual(steps, [])

        for report in (resumed, complete, replay):
            self.assertEqual(report["cases_run"], 2)
            self.assertEqual(report["results"], complete["results"])
            self.assertEqual(report["strata"], complete["strata"])
        expected = {"correct": 1, "wrong": 0, "n": 1, "unavailable": 1}
        self.assertEqual(complete["u7_fresh_source"], expected)
        with self.subTest(selection="remaining file after interruption"):
            self.assertEqual(resumed["u7_fresh_source"], expected)
        with self.subTest(selection="remaining file after completion"):
            self.assertEqual(replay["u7_fresh_source"], expected)
