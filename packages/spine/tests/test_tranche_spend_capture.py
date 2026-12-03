"""The public fictional tranche, its database usage and its offline calibration."""
import json
import os
import subprocess
import sys
import unittest
from datetime import datetime
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import psycopg

from evals.tranche import run_tranche as tranche
from packages.spine.tests import db_util
from packages.spine.tests.test_pipeline import _claim
from packages.spine.understand.client import CallResult


class TrancheSpendCapture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def test_fresh_normal_passes_report_observed_zero_or_pending_and_replay_stored_rows(self):
        directory = Path(self.enterContext(TemporaryDirectory()))
        corpus, checkpoint = directory / "cases.json", directory / "results.json"
        controls = ("measured", "zero", "missing", "unpriced", "different-model")
        cases = [{"id": name, "report": f"Fixture {name}. A light in the hall flickers.",
                  "classes": ["lighting"], "expect": {"route": "continue"}}
                 for name in controls]
        corpus.write_text(json.dumps(cases))
        legacy = {"id": "earlier", "classes": ["lighting"], "passed": True,
                  "route": "continue", "spend_total_usd": 17}
        checkpoint.write_text(json.dumps({"results": [legacy]}))

        def invoke():
            env = {"TRANCHE_FILES": str(corpus), "TRANCHE_OUT": str(checkpoint),
                   "SPINE_DATABASE_URL": db_util.DSN}
            with patch.dict(os.environ, env), redirect_stdout(StringIO()):
                self.assertEqual(tranche.main(), 0)
            return json.loads(checkpoint.read_text())

        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            route = tranche.route_in_force(conn, None)
        unpriced = SimpleNamespace(provider=route.provider, model_id="fictional-unpriced",
                                   model_version="fictional")
        routes = [unpriced if name == "unpriced" else route for name in controls]
        dispatches = iter(controls)
        called = []

        def build(**kwargs):
            name = next(dispatches)
            called.append(name)

            def call(step, prompt, on_progress):
                on_progress()
                if name == "missing" and step == "u2":
                    return _claim(step)  # sealed estimate, without measured tokens
                tokens = (0, 0) if name == "zero" else (1000, 200)
                served = "fictional-other" if name == "different-model" else kwargs["model"]
                return CallResult(_claim(step), *tokens, served)

            return call

        ingredients = [([], tranche._HARNESS.TAXONOMY_RELEASE, r) for r in routes]
        with (patch.object(tranche.worker, "_ingredients", side_effect=ingredients),
              patch.object(tranche.worker, "build_call", side_effect=build)):
            result = invoke()
            self.assertEqual(called, list(controls))
            self.assertEqual(result["recorded_results"][0], legacy)
            self.assertEqual(result["results"][0]["id"], legacy["id"])
            self.assertFalse(result["results"][0]["passed"])
            self.assertEqual(result["results"][0]["resume_assessment"]["state"], "unverified")
            fresh = result["results"][1:]
            self.assertTrue(all(r["route"] == "continue" and r["passed"] for r in fresh))
            self.assertEqual(result["strata"]["lighting"]["pass"], len(controls))
            self.assertEqual(result["strata"]["lighting"]["unverified"], 1)
            self.assertIn("report_spend_evidence", fresh[0])
            evidence = [r["report_spend_evidence"] for r in fresh]
            self.assertEqual([r["status"] for r in evidence],
                             ["observed", "observed", "pending", "pending", "pending"])
            measured, zero = evidence[:2]
            self.assertEqual(len(measured["calls"]), 7)
            self.assertTrue(all(c["priced_usd"] == "0.006" for c in measured["calls"]))
            self.assertTrue(all(c["priced_usd"] == "0" for c in zero["calls"]))
            self.assertTrue(all(c["requested_route"] == c["served_model"] == route.model_id
                                and c["price_source"] and c["price_ratified_at"]
                                for c in measured["calls"]))
            with psycopg.connect(db_util.DSN) as conn:
                stored = conn.execute(
                    "SELECT a.step, a.tokens_in, a.tokens_out FROM spine.ai_runs a "
                    "JOIN spine.reports r USING (tenant_id, card_id) "
                    "WHERE r.tenant_id = %s AND r.content_text = %s ORDER BY a.step",
                    (db_util.TENANT, cases[1]["report"]),
                ).fetchall()
                conclusions = conn.execute(
                    "SELECT e.created_at FROM spine.event_staging e "
                    "JOIN spine.reports r USING (tenant_id, card_id) "
                    "WHERE r.tenant_id = %s AND r.content_text = %s "
                    "AND e.literal = 'understand.pipeline_completed'",
                    (db_util.TENANT, cases[1]["report"]),
                ).fetchall()
            self.assertEqual(conclusions, [(datetime.fromisoformat(zero["completed_at"]),)])
            self.assertEqual([row for row in stored if row[1:] == (0, 0)],
                             [(c["step"], 0, 0) for c in zero["calls"]])
            self.assertEqual(len(stored), 8)
            self.assertTrue(all("calls" not in r for r in evidence[2:]))
            self.assertEqual(invoke()["results"], result["results"])
            self.assertEqual(called, list(controls))

        # Read the real checkpoint in a separate process. No database or provider
        # is configured for this CLI.
        month = measured["completed_at"][:7]
        cli = subprocess.run([sys.executable, "-m", "evals.tranche.spend_calibration",
                              str(checkpoint), "--month", month], capture_output=True,
                             text=True, check=True)
        output = json.loads(cli.stdout)
        self.assertEqual((output["observed_reports"], output["unattributed_reports"]), (2, 4))
        self.assertEqual(output["observed_report_max_usd"], "0.042")
        self.assertEqual(output["paid_review"], "unqualified")
        self.assertEqual(output["rate_limits"], "pending")
