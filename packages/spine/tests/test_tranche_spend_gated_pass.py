"""A measured U1 gate and an interrupted pass seal one call apiece."""
import json
import os
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import psycopg

from evals.tranche import run_tranche, spend_calibration
from packages.spine.tests import db_util
from packages.spine.tests.test_pipeline import _claim
from packages.spine.understand import pipeline
from packages.spine.understand.client import CallResult


class GatedTrancheCost(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def test_completed_gate_and_interrupted_pass_each_seal_one_measured_call(self):
        directory = Path(self.enterContext(TemporaryDirectory()))
        corpus = directory / "cases.json"
        checkpoint = directory / "results.json"
        cases = [
            {"id": "interrupted", "report": "The fictional hall light flickers.", "classes": []},
            {"id": "gated", "report": "The fictional off-campus aquarium has new hours.",
             "classes": [], "expect": {"route": "triage_review"}},
        ]
        corpus.write_text(json.dumps(cases))
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            route = run_tranche.route_in_force(conn, None)
        active = []
        dispatches = []

        def build(**kwargs):
            case_id = cases[len(active)]["id"]
            active.append(case_id)

            def call(step, prompt, on_progress):
                on_progress()
                dispatches.append((case_id, step))
                answer = _claim(step, campus_relevant=(case_id != "gated"))
                return CallResult(answer, 2000, 1000, kwargs["model"])

            return call

        original_prompts = pipeline._round_prompts

        def prompts(source, steps, claims):
            if active[-1] == "interrupted" and "u2" in steps:
                raise ValueError("fictional interruption after first seal")
            return original_prompts(source, steps, claims)

        environment = {"SPINE_DATABASE_URL": db_util.DSN, "TRANCHE_FILES": str(corpus),
                       "TRANCHE_OUT": str(checkpoint)}
        ingredients = ([], run_tranche._HARNESS.TAXONOMY_RELEASE, route)
        with (patch.dict(os.environ, environment),
              patch.object(run_tranche.worker, "_ingredients", return_value=ingredients),
              patch.object(run_tranche.worker, "build_call", side_effect=build),
              patch.object(pipeline, "_round_prompts", side_effect=prompts),
              redirect_stdout(StringIO())):
            self.assertEqual(run_tranche.main(), 0)
            first = json.loads(checkpoint.read_text())
            self.assertEqual(run_tranche.main(), 0)
        self.assertEqual(json.loads(checkpoint.read_text())["results"], first["results"])
        self.assertEqual(dispatches, [("interrupted", "u1"), ("gated", "u1")])
        interrupted, gated = first["results"]
        self.assertTrue(interrupted["route"].startswith("RUNNER_ERROR"))
        self.assertEqual(interrupted["report_spend_evidence"]["status"], "pending")
        self.assertEqual((gated["route"], gated["passed"]), ("triage_review", True))
        with psycopg.connect(db_util.DSN) as conn:
            receipts = conn.execute(
                "SELECT a.step, a.tokens_in, a.tokens_out, a.tokens_estimated, a.model_served, "
                "e.literal, e.payload->>'gated_at_u1' FROM spine.reports r "
                "JOIN spine.ai_runs a USING (tenant_id, card_id) "
                "JOIN spine.event_staging e USING (tenant_id, card_id) "
                "WHERE r.tenant_id=%s AND r.content_text=%s AND e.literal=%s",
                (db_util.TENANT, cases[1]["report"], "understand.pipeline_completed"),
            ).fetchall()
        self.assertEqual(receipts, [("u1", 2000, 1000, False, route.model_id,
                                    "understand.pipeline_completed", "true")])
        evidence = gated["report_spend_evidence"]
        self.assertEqual(evidence["status"], "observed", evidence)
        monthly = spend_calibration.monthly_measurement(first, month=evidence["completed_at"][:7])
        seal_month = spend_calibration.monthly_measurement(first, month=evidence["calls"][0]["sealed_at"][:7])
        self.assertEqual(
            (monthly["observed_reports"], monthly["unattributed_reports"],
             monthly["observed_report_max_usd"], seal_month["observed_seal_minute_max_usd"]),
            (1, 1, "0.021", "0.021"),
        )

    def test_post_pass_accounting_crosses_into_next_utc_month(self):
        directory = Path(self.enterContext(TemporaryDirectory()))
        corpus = directory / "cases.json"
        checkpoint = directory / "results.json"
        corpus.write_text(json.dumps([{"id": "month-end", "report": "A fictional hall light flickers.",
                                       "classes": [], "expect": {"route": "continue"}}]))
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            route = run_tranche.route_in_force(conn, None)
        original_walk = run_tranche.understand_and_route
        original_total = run_tranche.spend.spend_this_month_usd
        boundary = None
        clock_reading = None

        class Clock:
            @staticmethod
            def now(tz):
                return clock_reading if clock_reading else datetime.now(tz)

        def complete_before_month_end(*args, **kwargs):
            nonlocal boundary, clock_reading
            walked = original_walk(*args, **kwargs)
            now = datetime.now(timezone.utc)
            next_month = now.replace(day=28) + timedelta(days=4)
            boundary = next_month.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            clock_reading = boundary - timedelta(milliseconds=1)
            return walked

        def read_total(*args, **kwargs):
            nonlocal clock_reading
            total = original_total(*args, **kwargs)
            if boundary is not None:
                clock_reading = boundary + timedelta(milliseconds=1)
            return total

        def call(step, prompt, on_progress):
            on_progress()
            return CallResult(_claim(step), 1000, 200, route.model_id)

        environment = {"SPINE_DATABASE_URL": db_util.DSN, "TRANCHE_FILES": str(corpus),
                       "TRANCHE_OUT": str(checkpoint)}
        ingredients = ([], run_tranche._HARNESS.TAXONOMY_RELEASE, route)
        with (patch.dict(os.environ, environment),
              patch.object(run_tranche.worker, "_ingredients", return_value=ingredients),
              patch.object(run_tranche.worker, "build_call", return_value=call),
              patch.object(run_tranche, "understand_and_route", side_effect=complete_before_month_end),
              patch.object(run_tranche.spend, "spend_this_month_usd", side_effect=read_total),
              patch.object(run_tranche, "datetime", Clock),
              redirect_stdout(StringIO())):
            self.assertEqual(run_tranche.main(), 0)
        saved = json.loads(checkpoint.read_text())
        report, = saved["results"]
        self.assertEqual((report["route"], report["passed"]), ("continue", True))
        self.assertEqual(report["report_spend_evidence"]["status"], "observed")
        last_month = (boundary - timedelta(milliseconds=1)).strftime("%Y-%m")
        first = spend_calibration.monthly_measurement(saved, month=last_month)
        following = spend_calibration.monthly_measurement(saved, month=boundary.strftime("%Y-%m"))
        self.assertEqual((first["observed_reports"], first["observed_report_max_usd"],
                          following["observed_reports"], following["observed_report_max_usd"]),
                         (1, "0.042", 0, None))
