"""The reader distinguishes executable markers from mentions and open gaps."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
READER = REPO_ROOT / "tools" / "acceptance_coverage.py"
ISSUE_IDS = [576, 587, 588, 589, 577, 581, 590, 591, 582, 583, 584, 592, 593, 594, 595, 596]


class AcceptanceFloorCoverage(unittest.TestCase):
    def setUp(self):
        self.tree = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.tests = self.tree / "packages" / "spine" / "tests"
        self.tests.mkdir(parents=True)
        self.source = self.tests / "test_fictional_campaign.py"
        self.issues = self.tree / "issues.json"

    def check(self, *, closed=(), tree=None, issues_payload=None):
        if issues_payload is None:
            issues_payload = [
                {"number": number, "state": "CLOSED" if number in closed else "OPEN"}
                for number in ISSUE_IDS
            ]
        self.issues.write_text(json.dumps(issues_payload), encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(READER), "--tree", str(tree or self.tree), "--issues", str(self.issues)],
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

    def test_raise_skip_test_and_self_skip_test_are_refused(self):
        cases = {
            "raise_unittest_SkipTest": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        raise unittest.SkipTest('later')\n"
            ),
            "raise_imported_SkipTest": (
                "import unittest\n"
                "from unittest import SkipTest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        raise SkipTest('later')\n"
            ),
            "raise_aliased_SkipTest": (
                "import unittest\n"
                "from unittest import SkipTest as Pending\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        raise Pending('later')\n"
            ),
            "self_skipTest": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.skipTest('later')\n"
            ),
        }
        for label, body in cases.items():
            with self.subTest(label):
                self.source.write_text(body, encoding="utf-8")
                result = self.check(closed={577})
                self.assertEqual(result.returncode, 2, f"{label}: {result.stdout}\n{result.stderr}")
                self.assertIn("skipped test", result.stderr)

    def test_fixture_and_helper_skips_are_refused(self):
        cases = {
            "setUp_skip": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    def setUp(self):\n"
                "        self.skipTest('fixture skip')\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "setUpClass_skip": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    @classmethod\n"
                "    def setUpClass(cls):\n"
                "        raise unittest.SkipTest('class fixture skip')\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "setUpModule_skip": (
                "import unittest\n"
                "def setUpModule():\n"
                "    raise unittest.SkipTest('module fixture skip')\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "inherited_setUp_skip": (
                "import unittest\n"
                "class _Base(unittest.TestCase):\n"
                "    def setUp(self):\n"
                "        raise unittest.SkipTest('base fixture skip')\n"
                "class FictionalCase(_Base):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "class_helper_skip": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    def _require_ready(self):\n"
                "        self.skipTest('helper skip')\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self._require_ready()\n"
            ),
            "module_helper_skip": (
                "import unittest\n"
                "def _gate():\n"
                "    raise unittest.SkipTest('module helper skip')\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        _gate()\n"
            ),
            "transitive_helper_skip": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    def _inner(self):\n"
                "        raise unittest.SkipTest('deep helper skip')\n"
                "    def _outer(self):\n"
                "        self._inner()\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self._outer()\n"
            ),
            "asyncSetUp_skip": (
                "import unittest\n"
                "class FictionalCase(unittest.IsolatedAsyncioTestCase):\n"
                "    async def asyncSetUp(self):\n"
                "        self.skipTest('async fixture skip')\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    async def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
        }
        for label, body in cases.items():
            with self.subTest(label):
                self.source.write_text(body, encoding="utf-8")
                result = self.check(closed={577})
                self.assertEqual(result.returncode, 2, f"{label}: {result.stdout}\n{result.stderr}")
                self.assertIn("skipped test", result.stderr)

    def test_aliased_and_conditional_skip_and_expected_failure_decorators_are_refused(self):
        cases = {
            "aliased_skip": (
                "import unittest\n"
                "from unittest import skip as pending\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    @pending('later')\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "aliased_expectedFailure": (
                "import unittest\n"
                "from unittest import expectedFailure as ef\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    @ef\n"
                "    def test_m(self):\n"
                "        self.fail()\n"
            ),
            "skipIf_false_condition": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    @unittest.skipIf(False, 'conditional')\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "aliased_skipIf_false_condition": (
                "import unittest\n"
                "from unittest import skipIf as maybe_skip\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    @maybe_skip(False, 'conditional')\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "skipUnless_true_condition": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    @unittest.skipUnless(True, 'conditional')\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "expectedFailure_direct": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    @unittest.expectedFailure\n"
                "    def test_m(self):\n"
                "        self.fail()\n"
            ),
            "class_level_aliased_skip": (
                "import unittest\n"
                "from unittest import skip as pending\n"
                "@pending('whole class')\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "base_class_skipIf": (
                "import unittest\n"
                "@unittest.skipIf(False, 'base conditional')\n"
                "class _Base(unittest.TestCase):\n"
                "    pass\n"
                "class FictionalCase(_Base):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
        }
        for label, body in cases.items():
            with self.subTest(label):
                self.source.write_text(body, encoding="utf-8")
                result = self.check(closed={577})
                self.assertEqual(result.returncode, 2, f"{label}: {result.stdout}\n{result.stderr}")
                self.assertIn("skipped test", result.stderr)

    def test_shadowed_duplicate_test_method_is_refused(self):
        cases = {
            "shadowed_by_skipped": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
                "    @unittest.skip('shadowing definition')\n"
                "    def test_m(self):\n"
                "        self.fail()\n"
            ),
            "shadowed_by_replacement": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
        }
        for label, body in cases.items():
            with self.subTest(label):
                self.source.write_text(body, encoding="utf-8")
                result = self.check(closed={577})
                self.assertEqual(result.returncode, 2, f"{label}: {result.stdout}\n{result.stderr}")
                self.assertIn("shadowed test method", result.stderr)

    def test_detached_or_inline_markers_are_refused(self):
        cases = {
            "module_level": (
                "import unittest\n"
                "# acceptance-floor: AC-5 measurement\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "inline_comment": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    def test_m(self):\n"
                "        x = 1  # acceptance-floor: AC-5 measurement\n"
                "        self.assertEqual(x, 1)\n"
            ),
        }
        for label, body in cases.items():
            with self.subTest(label):
                self.source.write_text(body, encoding="utf-8")
                result = self.check(closed={577})
                self.assertEqual(result.returncode, 2, f"{label}: {result.stdout}\n{result.stderr}")
                self.assertIn("collected unittest method", result.stderr)

    def test_decoy_non_unittest_testcase_class_is_refused(self):
        self.source.write_text(
            "class TestCase:\n"
            "    pass\n"
            "class NotATest(TestCase):\n"
            "    # acceptance-floor: AC-5 measurement\n"
            "    def test_fake(self):\n"
            "        return True\n", encoding="utf-8")
        result = self.check(closed={577})
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("collected unittest method", result.stderr)

    def test_async_def_on_plain_testcase_is_refused(self):
        self.source.write_text(
            "import unittest\n"
            "class PlainCase(unittest.TestCase):\n"
            "    # acceptance-floor: AC-5 measurement\n"
            "    async def test_vacuous(self):\n"
            "        self.assertTrue(True)\n", encoding="utf-8")
        result = self.check(closed={577})
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("IsolatedAsyncioTestCase", result.stderr)

    def test_marker_above_decorator_and_stacked_markers_are_accepted(self):
        self.source.write_text(
            "import unittest\n"
            "from unittest.mock import patch\n"
            "class FictionalCase(unittest.TestCase):\n"
            "    # acceptance-floor: AC-1 functional\n"
            "    # acceptance-floor: AC-5 measurement\n"
            "    @patch('builtins.len', return_value=1)\n"
            "    def test_stacked(self, _mock_len):\n"
            "        self.assertEqual(len([]), 1)\n", encoding="utf-8")
        result = self.check(closed={577})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("AC-1  OPEN ISSUE", result.stdout)
        self.assertIn("functional FictionalCase.test_stacked", result.stdout)
        self.assertIn("AC-5  MEASUREMENT TEST", result.stdout)
        self.assertIn("measurement FictionalCase.test_stacked", result.stdout)

    def test_fixture_subclasses_isolated_asyncio_prefix_and_test_glob_are_accepted(self):
        (self.tests / "shared_campus.py").write_text(
            "import unittest\n"
            "class _Campus(unittest.TestCase):\n"
            "    pass\n", encoding="utf-8")
        self.source.write_text(
            "import unittest\n"
            "from shared_campus import _Campus\n"
            "class _Walks(_Campus):\n"
            "    pass\n"
            "class ConcreteWalk(_Walks):\n"
            "    # acceptance-floor: AC-5 measurement\n"
            "    def testWalkWithoutUnderscore(self):\n"
            "        self.assertTrue(True)\n"
            "class AsyncWalk(unittest.IsolatedAsyncioTestCase):\n"
            "    # acceptance-floor: AC-6 measurement\n"
            "    async def test_async_floor(self):\n"
            "        self.assertTrue(True)\n", encoding="utf-8")
        (self.tests / "testnodash.py").write_text(
            "import unittest\n"
            "class NoUnderscoreModuleCase(unittest.TestCase):\n"
            "    # acceptance-floor: AC-7 measurement\n"
            "    def testSeven(self):\n"
            "        self.assertTrue(True)\n", encoding="utf-8")
        result = self.check(closed={577, 581, 590})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("AC-5  MEASUREMENT TEST", result.stdout)
        self.assertIn("measurement ConcreteWalk.testWalkWithoutUnderscore", result.stdout)
        self.assertIn("AC-6  MEASUREMENT TEST", result.stdout)
        self.assertIn("measurement AsyncWalk.test_async_floor", result.stdout)
        self.assertIn("AC-7  MEASUREMENT TEST", result.stdout)
        self.assertIn("measurement NoUnderscoreModuleCase.testSeven", result.stdout)

    def test_incomplete_issue_snapshot_is_refused(self):
        self.source.write_text(
            "import unittest\n"
            "class FictionalCase(unittest.TestCase):\n"
            "    # acceptance-floor: AC-5 measurement\n"
            "    def test_campaign(self):\n"
            "        self.assertTrue(True)\n", encoding="utf-8")
        for label, payload in [
            ("empty", []),
            ("truncated", [{"number": n, "state": "OPEN"} for n in ISSUE_IDS if n != 577]),
        ]:
            with self.subTest(label):
                result = self.check(issues_payload=payload)
                self.assertEqual(result.returncode, 2, f"{label}: {result.stdout}\n{result.stderr}")
                self.assertIn("missing tracked issue", result.stderr)

    def test_marker_spacing_typos_and_invalid_syntax_are_refused(self):
        bad_markers = [
            "#acceptance-floor: AC-5 measurement",
            "#  acceptance-floor: AC-5 measurement",
            "# acceptance-floor : AC-5 measurement",
            "# ACCEPTANCE-FLOOR: AC-5 measurement",
            "# acceptance-floor: AC-0 measurement",
            "# acceptance-floor: AC-17 measurement",
            "# acceptance-floor: AC-5 bogus",
        ]
        for marker in bad_markers:
            with self.subTest(marker):
                self.source.write_text(
                    "import unittest\n"
                    "class FictionalCase(unittest.TestCase):\n"
                    f"    {marker}\n"
                    "    def test_m(self):\n"
                    "        self.assertTrue(True)\n", encoding="utf-8")
                result = self.check(closed={577})
                self.assertEqual(result.returncode, 2, f"{marker}: {result.stdout}\n{result.stderr}")
                self.assertIn("invalid acceptance floor marker", result.stderr)

    def test_repository_tree_annotations_are_discovered_offline(self):
        result = self.check(tree=REPO_ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("AC-1  OPEN ISSUE", result.stdout)
        self.assertIn(
            "functional EntranceOpener."
            "test_the_ENTRANCE_OPENER_is_REPORTED_by_WEB_and_ENDS_RESOLVED_by_ROUTES_and_BEATS_alone",
            result.stdout,
        )
        self.assertIn("AC-5  OPEN ISSUE", result.stdout)
        self.assertIn(
            "functional DegradedLandingTest.test_AC5_a_raw_report_reaches_the_operator_under_5_SECONDS",
            result.stdout,
        )
        self.assertIn("AC-10 OPEN ISSUE", result.stdout)
        self.assertIn("functional CrashReplay.test_K1_killed_BEFORE_the_durable_claim", result.stdout)
