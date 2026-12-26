"""An hour in which the provider answered nothing must not read as an hour that served.

`evals/tranche/canary62.py` (D-136 ruling 1) takes a rise of the money meter inside a fire as proof that the wire
served. A call cut before its first progress answered nothing, but it is counted at its whole prompt (#1604), so the
meter alone no longer says so. Every fire here runs the real `run_tranche.main()` on its own fresh database, as
`run62.sh` does. From the first review of #3932.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from evals.tranche import canary62, run_tranche  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_pipeline import _claim  # noqa: E402
from packages.spine.understand import pipeline  # noqa: E402
from packages.spine.understand.client import CallAborted, CallResult  # noqa: E402

EMERGENCY = {"id": "fictional-emergency", "classes": [],
             "report": "The fictional hall smells of gas and people are still inside.",
             "expect_model": {"u1": {"emergency_like": True}}}
ORDINARY = {"id": "fictional-ordinary", "classes": [], "report": "The fictional hall light flickers.",
            "expect_model": {"u1": {"emergency_like": False}}}


class TheCanaryWaitsOutAnHourWithNoAnswers(unittest.TestCase):
    def setUp(self):
        db_util.start_db()
        self.addCleanup(db_util.stop_db)
        self.directory = pathlib.Path(self.enterContext(TemporaryDirectory()))
        self.out = self.directory / "record.json"

    def fire(self, case, answered=()):
        """One fire of the real runner. The steps in `answered` get a measured answer, every other call is cut."""
        corpus = self.directory / "cases.json"
        corpus.write_text(json.dumps([case]))
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            route = run_tranche.route_in_force(conn, None)

        def build(**kwargs):
            def call(step, prompt, on_progress):
                if step not in answered:
                    raise CallAborted("first_progress")
                on_progress()
                return CallResult(_claim(step), 1200, 100, kwargs["model"])
            return call

        environment = {"SPINE_DATABASE_URL": db_util.DSN, "TRANCHE_FILES": str(corpus), "TRANCHE_OUT": str(self.out)}
        with (patch.dict(os.environ, environment), redirect_stdout(StringIO()),
              patch.object(run_tranche.worker, "_ingredients",
                           return_value=([], run_tranche._HARNESS.TAXONOMY_RELEASE, route)),
              patch.object(run_tranche.worker, "build_call", side_effect=build)):
            self.assertEqual(run_tranche.main(), 0)
        return json.loads(self.out.read_text())

    def test_a_stop_in_a_dead_hour_waits_for_the_next_window(self):
        """The driver itself: a fire in which no call was answered burns no stop-law cycle, and it sleeps."""
        waits, log = [], self.directory / "log.txt"

        def run62(command, **kwargs):
            self.fire(EMERGENCY)
            return SimpleNamespace(stdout="", stderr="")

        with (patch.object(canary62, "RECORDS", self.directory), patch.object(canary62, "LOG", log),
              patch.object(canary62, "SEALED", self.directory / "none.json"),
              patch.object(canary62, "MAX_ATTEMPTS", 1), patch.object(canary62, "_reachable", return_value=True),
              patch.object(canary62, "time", SimpleNamespace(sleep=waits.append)),
              patch.object(canary62, "subprocess", SimpleNamespace(run=run62)),
              patch.dict(os.environ, {"TRANCHE_OUT": str(self.out)}), redirect_stdout(StringIO())):
            code = canary62.main()
        self.assertEqual(json.loads(self.out.read_text())["stop_diagnosis"]["u1_abstained_cause"], "first_progress")
        self.assertEqual((code, waits), (3, [canary62.RETRY_SECONDS]), log.read_text())

    def test_a_dead_hour_without_a_stop_is_not_progress(self):
        record = self.fire(ORDINARY)
        self.assertEqual(canary62.classify_fire([], record), canary62.WIRE_BAD)
        carried = json.loads(canary62.SEALED.read_text())["results"]
        self.assertEqual(canary62.classify_fire(carried, {**record, "results": carried + record["results"]}),
                         canary62.WIRE_BAD, "the carried rows of the sealed record")

    def test_a_pass_that_BROKE_OFF_after_a_cut_call_is_not_progress(self):
        """Such a pass has no priced receipt, and its cut call is on the meter all the same."""
        with patch.object(pipeline, "_seal_pipeline", side_effect=ValueError("fictional failure of the pass's own seal")):
            record = self.fire(ORDINARY)
        row, = record["results"]
        self.assertTrue(row["route"].startswith("RUNNER_ERROR"), row["route"])
        self.assertGreater(row["spend_total_usd"], 0.001)
        self.assertEqual(canary62.classify_fire([], record), canary62.WIRE_BAD)

    def test_control_an_hour_that_answered_u1_and_cut_the_rest_did_serve(self):
        """Only the meter can say so here: the row did not pass and holds no U1 line."""
        record = self.fire(dict(ORDINARY, expect={"route": "continue"}), answered=("u1",))
        row, = record["results"]
        self.assertFalse(row["passed"])
        self.assertEqual([d for d in row["disagreements"] if d.startswith("u1")], [])
        self.assertEqual(canary62.classify_fire([], record), canary62.PROGRESS)


if __name__ == "__main__":
    unittest.main()
