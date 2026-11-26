"""A retry that only finishes the summary must retain its published stopping reason."""
import errno
import json
import os
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from packages.spine.tests import test_tranche_checkpoint_publication as fixture


class StoppedSummary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture.db_util.start_db()
        cls.addClassCleanup(fixture.db_util.stop_db)

    def test_retry_finishes_last_case_stop_without_erasing_its_diagnosis(self):
        runner = fixture.CheckpointPublication()
        runner.setUp()
        self.addCleanup(runner.doCleanups)
        case = fixture.cli.load_cases(["danger_silence.json"])[0]
        self.assertIs(case["expect_model"]["u1"]["emergency_like"], True)
        Path(os.environ["TRANCHE_FILES"]).write_text(json.dumps({"cases": [case]}))
        original_answer = fixture.cli._HARNESS.response_for
        def scripted(case, step):
            fields = original_answer(case, step)
            if step == "u1":
                fields["emergency_like"] = False
            return fields
        wilson = fixture.cli.wilson
        captured = []
        def final_summary(*args):
            if not captured:
                captured.append(runner.out.read_bytes())
                limits.enter_context(fixture.file_size_limit(128))
            return wilson(*args)
        with (ExitStack() as limits,
              patch.object(fixture.cli._HARNESS, "response_for", side_effect=scripted),
              patch.object(fixture.cli, "wilson", side_effect=final_summary)):
            with self.assertRaises(OSError) as failure:
                runner.run_cli([case])
        self.assertEqual(failure.exception.errno, errno.EFBIG)
        self.assertEqual(runner.out.read_bytes(), captured[0])
        checkpoint = json.loads(captured[0])
        self.assertEqual([r["id"] for r in checkpoint["results"]], [case["id"]])
        self.assertIn("MISSED EMERGENCY", checkpoint["stop"])
        self.assertIsInstance(checkpoint["stop_diagnosis"], dict)
        with patch.object(fixture.cli.worker, "assemble_understanding") as assemble:
            self.assertEqual(fixture.cli.main(), 0)
            assemble.assert_not_called()
        result = json.loads(runner.out.read_bytes())
        self.assertEqual(result["results"], checkpoint["results"])
        self.assertEqual((result["stop"], result["stop_diagnosis"]),
                         (checkpoint["stop"], checkpoint["stop_diagnosis"]))
