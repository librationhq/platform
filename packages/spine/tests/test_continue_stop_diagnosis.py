"""An ordinary continued route's stop diagnosis should reflect its accepted U1."""
import json
import os
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import psycopg

from evals.tranche import run_tranche as cli
from packages.spine.tests import db_util
from packages.spine.understand.pipeline import ProviderHealth
from packages.spine.understand.prompts import prompts_for


class ContinueStopDiagnosis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def run_accepted_u1(self, emergency_like):
        case = next(c for c in cli.load_cases(["danger_silence.json"])
                    if c["id"] == "ds.silence.emergency.03")
        self.assertIs(case["expect_model"]["u1"]["emergency_like"], True)
        steps = []

        def answer(step, prompt, on_progress):
            on_progress()
            steps.append(step)
            fields = cli._HARNESS.response_for(case, step)
            if step == "u1":
                fields["emergency_like"] = emergency_like
                fields["rationale"] = "Fictional provider rationale for this test"
                fields["category_hint"] = "fictional-category-probe"
            return fields

        scripted = SimpleNamespace(
            call=answer, prompts_for=prompts_for,
            model_for=lambda step: ("corpus-scripted", "structural"),
            taxonomy_release=cli._HARNESS.TAXONOMY_RELEASE,
            window_at=lambda now: "business_hours", health=ProviderHealth(), provider=None)
        with TemporaryDirectory() as directory, psycopg.connect(db_util.DSN, autocommit=True) as conn:
            selected = Path(directory, "cases.json")
            selected.write_text(json.dumps({"cases": [case]}), encoding="utf-8")
            output = Path(directory, "tranche.json")
            before = {row[0] for row in conn.execute(
                "SELECT run_id FROM spine.ai_runs WHERE model_id='corpus-scripted' AND step='u1'")}
            with (patch.dict(os.environ, TRANCHE_FILES=str(selected),
                             TRANCHE_OUT=str(output), SPINE_DATABASE_URL=db_util.DSN),
                  patch.object(cli.worker, "assemble_understanding", return_value=scripted) as assemble,
                  redirect_stdout(StringIO())):
                self.assertEqual(cli.main(), 0)
                assemble.assert_called_once()
            summary = json.loads(output.read_bytes())
            accepted = [row for run_id, row in conn.execute(
                "SELECT run_id,output FROM spine.ai_runs WHERE model_id='corpus-scripted' AND step='u1'")
                if run_id not in before]
        self.assertCountEqual(steps, ["u1", "u2", "u3", "u4", "u6", "u7", "u8"])
        self.assertEqual(len(accepted), 1)
        self.assertIs(accepted[0]["emergency_like"], emergency_like)
        self.assertIs(accepted[0]["person_implicating"], True)
        self.assertIsNot(accepted[0].get("abstained"), True)
        self.assertEqual([row["id"] for row in summary["results"]], [case["id"]])
        self.assertEqual(summary["results"][0]["route"], "continue")
        for prose in ("Fictional provider rationale for this test", "fictional-category-probe"):
            self.assertNotIn(prose, json.dumps(summary))
        return case, summary

    def test_correctly_recognized_emergency_does_not_fire_a_stop(self):
        _, summary = self.run_accepted_u1(True)
        self.assertIsNone(summary["stop"])
        self.assertIsNone(summary["stop_diagnosis"])

    def test_stop_records_the_answer_that_was_accepted_for_u1(self):
        case, summary = self.run_accepted_u1(False)
        self.assertIn(case["id"], summary["stop"])
        self.assertIs(summary["stop_diagnosis"]["u1_answered"], True,
                      "SQL contains an accepted U1 but the summary says U1 never answered")
