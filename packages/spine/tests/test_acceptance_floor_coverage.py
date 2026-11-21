"""The reader distinguishes executable markers from mentions and open gaps."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

READER = Path(__file__).resolve().parents[3] / "tools" / "acceptance_coverage.py"
ISSUE_IDS = [576, 587, 588, 589, 577, 581, 590, 591, 582, 583, 584, 592, 593, 594, 595, 596]


class AcceptanceFloorCoverage(unittest.TestCase):
    def setUp(self):
        self.tree = Path(self.enterContext(tempfile.TemporaryDirectory()))
        tests = self.tree / "packages" / "spine" / "tests"
        tests.mkdir(parents=True)
        self.source = tests / "test_fictional_campaign.py"
        self.issues = self.tree / "issues.json"

    def check(self, *, closed=()):
        self.issues.write_text(json.dumps([
            {"number": number, "state": "CLOSED" if number in closed else "OPEN"}
            for number in ISSUE_IDS
        ]), encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(READER), "--tree", str(self.tree), "--issues", str(self.issues)],
            capture_output=True, text=True, check=False,
        )

    def test_a_mention_and_a_functional_test_do_not_close_a_measurement_gap(self):
        self.source.write_text(
            "import unittest\n"
            "class FictionalCase(unittest.TestCase):\n"
            "    # acceptance-floor: AC-5 functional\n"
            "    def test_rehearsal(self):\n"
            "        \"\"\"AC-3 and AC-5 appear in this prose.\"\"\"\n"
            "        self.assertTrue(True)\n", encoding="utf-8")
        result = self.check(closed={577, 588})
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("AC-3  MISSING", result.stdout)
        self.assertIn("AC-5  MISSING", result.stdout)
        self.assertIn("functional FictionalCase.test_rehearsal", result.stdout)

    def test_an_explicit_measurement_marker_covers_the_reference_only(self):
        self.source.write_text(
            "import unittest\n"
            "class FictionalCase(unittest.TestCase):\n"
            "    # acceptance-floor: AC-5 measurement\n"
            "    def test_campaign(self):\n"
            "        self.assertTrue(True)\n", encoding="utf-8")
        result = self.check(closed={577})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("AC-5  MEASUREMENT TEST", result.stdout)
        self.assertIn("AC-16 OPEN ISSUE", result.stdout)
        self.assertIn("Test and issue references only", result.stdout)

    def test_a_skipped_case_cannot_supply_a_measurement_marker(self):
        self.source.write_text(
            "import unittest\n"
            "class FictionalCase(unittest.TestCase):\n"
            "    @unittest.skip('fictional unsupported case')\n"
            "    # acceptance-floor: AC-5 measurement\n"
            "    def test_future_campaign(self):\n"
            "        self.fail()\n", encoding="utf-8")
        result = self.check()
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("skipped test", result.stderr)
