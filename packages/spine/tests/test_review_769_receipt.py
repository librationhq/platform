"""A scripted provider answers the public tranche CLI on an isolated fictional database."""
import json
import os
import runpy
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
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


class ReceiptReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def setUp(self):
        self.directory = Path(self.enterContext(TemporaryDirectory()))
        self.output = self.directory / "checkpoint.json"
        self.corpus = self.directory / "review.json"
        self.packets = tranche.load_cases(["packet_blanks.json"])
        self.stamp = "2026-08-14T02:15:00Z"
        self.report_ids = set()
        self.run_ids = set()

    def invoke(self, dispatch, *, fresh=True, shipped=False):
        if shipped:
            filename = "packet_blanks.json"
        else:
            self.corpus.write_text(json.dumps({"cases": [case for case, _ in dispatch]}))
            filename = str(self.corpus)
        pending = iter(dispatch)
        prompts = {}
        steps = []
        route = SimpleNamespace(provider=None, model_id="corpus-scripted", model_version="structural")

        def build(*args, **kwargs):
            case, override = next(pending)

            def call(step, prompt, on_progress):
                on_progress()
                steps.append(step)
                fields = tranche._HARNESS.response_for(case, step)
                if step == "u7":
                    fields.pop("source_and_timestamp", None)
                    fields.update(override)
                    prompts[case["id"]] = prompt
                return CallResult(fields, 13, 7, "fictional-review")

            return call

        env = dict(SPINE_DATABASE_URL=db_util.DSN, TRANCHE_FILES=filename, TRANCHE_OUT=str(self.output))
        with patch.dict(os.environ, env):
            if fresh:
                os.environ["TRANCHE_FRESH_U7"] = "1"
            else:
                os.environ.pop("TRANCHE_FRESH_U7", None)
            with (patch.object(tranche.worker, "_ingredients", return_value=([], tranche._HARNESS.TAXONOMY_RELEASE, route)),
                  patch.object(tranche.worker, "build_call", side_effect=build),
                  redirect_stdout(StringIO()), self.assertRaises(SystemExit) as done):
                runpy.run_path(tranche.__file__, run_name="__main__")
            self.assertEqual(done.exception.code, 0)
        result = json.loads(self.output.read_text())
        with psycopg.connect(db_util.DSN) as conn:
            for row in result["results"]:
                capture = row.get("u7_source_capture", {})
                if row["id"] not in prompts or "run_id" not in capture:
                    continue
                ident, report, channel, received, hsh, model, prose = conn.execute(
                    "SELECT a.run_id, r.report_id, r.source_channel, r.received_at, a.prompt_hash, a.model_id,"
                    " (SELECT count(*) FROM spine.ai_prose p WHERE p.run_id = a.run_id) "
                    "FROM spine.reports r JOIN spine.ai_runs a USING (tenant_id, card_id) "
                    "WHERE a.step = 'u7' AND r.report_id=%s AND a.run_id=%s",
                    (capture["report_id"], capture["run_id"])).fetchone()
                self.assertNotIn(ident, self.run_ids)
                self.assertNotIn(report, self.report_ids)
                self.run_ids.add(ident)
                self.report_ids.add(report)
                self.assertEqual(channel, capture["channel"])
                self.assertEqual(received.astimezone(timezone.utc), datetime.fromisoformat(capture["received"]))
                prompt = prompts[row["id"]]
                self.assertIn("  channel: " + channel + "\n", prompt.user)
                self.assertIn("  received: " + capture["received"] + "\n", prompt.user)
                self.assertEqual((hsh, model, prose), (prompt_hash(prompt), "corpus-scripted", 0))
        return result, steps
