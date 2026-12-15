"""A missing receipt clock leaves the confidence of an accepted U7 packet measurable."""
import json
import os
import runpy
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import psycopg

from evals.tranche import run_tranche as tranche
from packages.spine.tests import db_util
from packages.spine.understand.client import CallResult
from packages.spine.understand.runs import prompt_hash


class SealedConfidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def test_unusable_receipt_clock_cannot_hide_measured_confidence_error(self):
        continued = tranche.load_cases(["packet_blanks.json"])[2]
        triaged = next(case for case in tranche.load_cases(["t2_tripwire_lanes.json"])
                       if case["id"] == "tw2.notbreathing.01")
        cases = []
        for template in (continued, triaged):
            for clock, label in (("2026-08-14T02:15:00Z", "zoned"), ("2026-08-14T02:15:00", "unzoned")):
                case_id = f"fictional.review.confidence.{template['expect']['route']}.{label}"
                cases.append(dict(template, id=case_id, report=f"Fictional fixture {case_id}",
                                  classes=["u7.honest_missing"], tranche_u7_received_at=clock,
                                  expect_model=dict(template["expect_model"],
                                                    u7={"source_and_timestamp": None, "confidence": 0.75})))

        pending = iter(cases)
        dispatched = []
        route = SimpleNamespace(provider=None, model_id="corpus-scripted", model_version="structural")

        def build(*args, **kwargs):
            case = next(pending)

            def call(step, prompt, on_progress):
                on_progress()
                fields = tranche._HARNESS.response_for(case, step)
                if step == "u7":
                    dispatched.append(prompt_hash(prompt))
                    fields.pop("source_and_timestamp")
                    fields["confidence"] = 0.5
                return CallResult(fields, 13, 7, "corpus-scripted")

            return call

        directory = Path(self.enterContext(TemporaryDirectory()))
        corpus, output = directory / "cases.json", directory / "checkpoint.json"
        corpus.write_text(json.dumps({"cases": cases}))
        env = dict(TRANCHE_FILES=str(corpus), TRANCHE_OUT=str(output), TRANCHE_FRESH_U7="1",
                   SPINE_DATABASE_URL=db_util.DSN)
        with (patch.dict(os.environ, env),
              patch.object(tranche.worker, "_ingredients", return_value=([], tranche._HARNESS.TAXONOMY_RELEASE, route)),
              patch.object(tranche.worker, "build_call", side_effect=build), redirect_stdout(StringIO()),
              self.assertRaises(SystemExit) as done):
            runpy.run_path(tranche.__file__, run_name="__main__")
        self.assertEqual(done.exception.code, 0)
        rows = json.loads(output.read_bytes())["results"]
        self.assertEqual(len(rows), 4)
        self.assertEqual(len(set(dispatched)), 4)
        with psycopg.connect(db_util.DSN) as conn:
            for case, row, digest in zip(cases, rows, dispatched, strict=True):
                with self.subTest(case=case["id"]):
                    seals = conn.execute(
                        "SELECT a.prompt_hash, a.output->'confidence', a.output ? 'abstained' "
                        "FROM spine.ai_runs a JOIN spine.reports r USING (tenant_id, card_id) "
                        "WHERE a.step='u7' AND a.model_id='corpus-scripted' AND r.content_text=%s",
                        (case["report"],)).fetchall()
                    self.assertEqual(seals, [(digest, 0.5, False)])
                    self.assertEqual(row["route"], case["expect"]["route"])
                    self.assertEqual(row["u7_fresh_source"], "unavailable")
                    self.assertIs(row["passed"], False)
                    self.assertEqual([d.split(":")[0] for d in row["disagreements"]], ["u7.confidence"])
                    self.assertEqual(row["unavailable_fields"], ["u7.source_and_timestamp"])
