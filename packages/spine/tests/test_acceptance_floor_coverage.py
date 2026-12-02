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

    def test_cython_or_builtin_callee_and_venv_helpers_do_not_crash(self):
        venv_dir = self.tree / ".venv" / "lib" / "site-packages"
        venv_dir.mkdir(parents=True)
        (venv_dir / "fake_ext.py").write_text(
            "def ext_helper():\n"
            "    return 42\n", encoding="utf-8",
        )
        self.source.write_text(
            "import sys, unittest\n"
            f"sys.path.insert(0, {str(venv_dir)!r})\n"
            "import fake_ext\n"
            "try:\n"
            "    import psycopg\n"
            "    from psycopg_binary.pq import Conninfo as _CythonTarget\n"
            "    _CYTHON_FN = _CythonTarget.get_defaults\n"
            "except Exception:\n"
            "    _CYTHON_FN = len\n"
            "class FictionalCase(unittest.TestCase):\n"
            "    # acceptance-floor: AC-5 measurement\n"
            "    def test_calls_ext_and_cython(self):\n"
            "        self.assertEqual(fake_ext.ext_helper(), 42)\n"
            "        self.assertIsNotNone(_CYTHON_FN)\n"
            "        _CYTHON_FN([]) if _CYTHON_FN is len else _CYTHON_FN()\n", encoding="utf-8",
        )
        result = self.check(closed={577})
        self.assertEqual(result.returncode, 0, f"{result.stdout}\n{result.stderr}")
        self.assertIn("AC-5  MEASUREMENT TEST", result.stdout)

    def test_decorated_and_teardown_and_lambda_fixtures_and_run_override_are_refused(self):
        cases = {
            "patched_setUp": (
                "import unittest\n"
                "from unittest.mock import patch\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    @patch('builtins.len', return_value=1)\n"
                "    def setUp(self, _):\n"
                "        self.skipTest('decorated setUp')\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "patched_setUpClass": (
                "import unittest\n"
                "from unittest.mock import patch\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    @classmethod\n"
                "    @patch('builtins.len', return_value=1)\n"
                "    def setUpClass(cls, _):\n"
                "        raise unittest.SkipTest('decorated setUpClass')\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "patched_setUpModule": (
                "import unittest\n"
                "from unittest.mock import patch\n"
                "@patch('builtins.len', return_value=1)\n"
                "def setUpModule(_):\n"
                "    raise unittest.SkipTest('decorated setUpModule')\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "patched_asyncSetUp": (
                "import unittest\n"
                "from unittest.mock import patch\n"
                "class FictionalCase(unittest.IsolatedAsyncioTestCase):\n"
                "    @patch('builtins.len', return_value=1)\n"
                "    async def asyncSetUp(self, _):\n"
                "        self.skipTest('decorated asyncSetUp')\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    async def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "tearDown_skip": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    def tearDown(self):\n"
                "        self.skipTest('tearDown skip')\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "tearDownClass_skip": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    @classmethod\n"
                "    def tearDownClass(cls):\n"
                "        raise unittest.SkipTest('tearDownClass skip')\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "tearDownModule_skip": (
                "import unittest\n"
                "def tearDownModule():\n"
                "    raise unittest.SkipTest('tearDownModule skip')\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "asyncTearDown_skip": (
                "import unittest\n"
                "class FictionalCase(unittest.IsolatedAsyncioTestCase):\n"
                "    async def asyncTearDown(self):\n"
                "        self.skipTest('asyncTearDown skip')\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    async def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "lambda_setUp_skip": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    setUp = lambda self: self.skipTest('lambda skip')\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "overridden_run": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    def run(self, result=None):\n"
                "        return result\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.fail('never runs')\n"
            ),
        }
        for label, body in cases.items():
            with self.subTest(label):
                self.source.write_text(body, encoding="utf-8")
                result = self.check(closed={577})
                self.assertEqual(result.returncode, 2, f"{label}: {result.stdout}\n{result.stderr}")
                self.assertIn("skipped test", result.stderr)

    def test_advanced_skip_bypasses_fail_closed(self):
        cases = {
            "non_self_param_helper": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    def _gate(case):\n"
                "        case.skipTest('renamed param')\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(case):\n"
                "        case._gate()\n"
            ),
            "aliased_TestCase_skipTest": (
                "import unittest\n"
                "SKIP_FN = unittest.TestCase.skipTest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        SKIP_FN(self, 'aliased skipTest')\n"
            ),
            "local_aliased_skipTest": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        fn = self.skipTest\n"
                "        fn('local alias')\n"
            ),
            "local_SkipTest_subclass": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        class LocalPending(unittest.SkipTest):\n"
                "            pass\n"
                "        raise LocalPending('subclass')\n"
            ),
            "factory_returned_SkipTest": (
                "import unittest\n"
                "def _make_exc():\n"
                "    return unittest.SkipTest('factory')\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        raise _make_exc()\n"
            ),
            "two_hop_local_SkipTest_alias": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        a = unittest.SkipTest\n"
                "        b = a\n"
                "        raise b('two hops')\n"
            ),
            "callable_object_helper_direct": (
                "import unittest\n"
                "class Gate:\n"
                "    def check(self, c):\n"
                "        c.skipTest('gate check')\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        Gate().check(self)\n"
            ),
            "callable_object_helper_call": (
                "import unittest\n"
                "class Gate:\n"
                "    def __call__(self, c):\n"
                "        c.skipTest('gate call')\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        Gate()(self)\n"
            ),
            "prebuilt_skipIf_decorator": (
                "import unittest\n"
                "maybe = unittest.skipIf(False, 'later')\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    @maybe\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "wrapper_conditional_skip_decorator": (
                "import unittest\n"
                "def cond(fn):\n"
                "    return unittest.skipIf(False, 'later')(fn)\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    @cond\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "if_class_rebinding": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
                "if True:\n"
                "    @unittest.skip('rebound class')\n"
                "    class FictionalCase(unittest.TestCase):\n"
                "        def test_m(self):\n"
                "            self.fail()\n"
            ),
            "if_method_rebinding": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
                "    if True:\n"
                "        test_m = unittest.skip('rebound method')(test_m)\n"
            ),
            "addCleanup_skipTest": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.addCleanup(self.skipTest, 'cleanup skip')\n"
            ),
            "dynamic_getattr_skip_call": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        getattr(self, 'skip' + 'Test')('dynamic')\n"
            ),
        }
        for label, body in cases.items():
            with self.subTest(label):
                self.source.write_text(body, encoding="utf-8")
                result = self.check(closed={577})
                self.assertEqual(result.returncode, 2, f"{label}: {result.stdout}\n{result.stderr}")

    def test_unexecuted_generators_async_generators_and_coroutine_wrappers_are_refused(self):
        cases = {
            "sync_generator": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.fail('never runs')\n"
                "        yield\n"
            ),
            "patched_sync_generator": (
                "import unittest\n"
                "from unittest.mock import patch\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    @patch('builtins.len', return_value=1)\n"
                "    def test_m(self, _):\n"
                "        self.fail('never runs')\n"
                "        yield\n"
            ),
            "async_generator": (
                "import unittest\n"
                "class FictionalCase(unittest.IsolatedAsyncioTestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    async def test_m(self):\n"
                "        self.fail('never runs')\n"
                "        yield\n"
            ),
            "coroutine_producing_wraps_decorator": (
                "import functools, unittest\n"
                "def as_coro(fn):\n"
                "    @functools.wraps(fn)\n"
                "    async def wrapper(self):\n"
                "        return fn(self)\n"
                "    return wrapper\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    @as_coro\n"
                "    def test_m(self):\n"
                "        self.fail('never runs')\n"
            ),
        }
        for label, body in cases.items():
            with self.subTest(label):
                self.source.write_text(body, encoding="utf-8")
                result = self.check(closed={577})
                self.assertEqual(result.returncode, 2, f"{label}: {result.stdout}\n{result.stderr}")

    def test_valid_unwrapped_callable_class_and_sync_runner_decorators_are_accepted(self):
        self.source.write_text(
            "import asyncio, functools, unittest\n"
            "def trace_no_wraps(fn):\n"
            "    def wrapper(self):\n"
            "        return fn(self)\n"
            "    return wrapper\n"
            "class CallableDec:\n"
            "    def __init__(self, fn):\n"
            "        self.fn = fn\n"
            "    def __get__(self, instance, owner=None):\n"
            "        if instance is None:\n"
            "            return self\n"
            "        return functools.partial(self, instance)\n"
            "    def __call__(self, *args, **kwargs):\n"
            "        return self.fn(*args, **kwargs)\n"
            "def run_sync(fn):\n"
            "    @functools.wraps(fn)\n"
            "    def wrapper(self):\n"
            "        return asyncio.run(fn(self))\n"
            "    return wrapper\n"
            "class FictionalCase(unittest.TestCase):\n"
            "    # acceptance-floor: AC-5 measurement\n"
            "    @trace_no_wraps\n"
            "    def test_no_wraps(self):\n"
            "        self.assertTrue(True)\n"
            "    # acceptance-floor: AC-6 measurement\n"
            "    @CallableDec\n"
            "    def test_callable_class(self):\n"
            "        self.assertTrue(True)\n"
            "    # acceptance-floor: AC-7 measurement\n"
            "    @run_sync\n"
            "    async def test_sync_wrapped_async(self):\n"
            "        self.assertTrue(True)\n", encoding="utf-8",
        )
        result = self.check(closed={577, 581, 590})
        self.assertEqual(result.returncode, 0, f"{result.stdout}\n{result.stderr}")
        self.assertIn("AC-5  MEASUREMENT TEST", result.stdout)
        self.assertIn("AC-6  MEASUREMENT TEST", result.stdout)
        self.assertIn("AC-7  MEASUREMENT TEST", result.stdout)

        # Verify all three decorated tests (including CallableDec) execute cleanly under unittest.
        run_callable = subprocess.run(
            [sys.executable, "-m", "unittest", f"packages.spine.tests.{self.source.stem}.FictionalCase"],
            cwd=self.tree, capture_output=True, text=True, check=False,
        )
        self.assertEqual(run_callable.returncode, 0, f"{run_callable.stdout}\n{run_callable.stderr}")
        self.assertIn("Ran 3 tests", run_callable.stderr)

        # Negative control: decorator without @wraps that skips or drops fn is still refused.
        for label, dec in (
            ("unwrapped_skip", "def bad(fn):\n    def w(self): self.skipTest('hidden')\n    return w\n"),
            ("unwrapped_drop", "def bad(fn):\n    def w(self): return None\n    return w\n"),
        ):
            with self.subTest(label):
                self.source.write_text(
                    "import unittest\n"
                    f"{dec}"
                    "class FictionalCase(unittest.TestCase):\n"
                    "    # acceptance-floor: AC-5 measurement\n"
                    "    @bad\n"
                    "    def test_m(self):\n"
                    "        self.fail()\n", encoding="utf-8",
                )
                bad_res = self.check(closed={577})
                self.assertEqual(bad_res.returncode, 2, f"{label}: {bad_res.stdout}\n{bad_res.stderr}")

    def test_mixin_class_bare_skipTest_mention_and_import_context_cleanup(self):
        self.source.write_text(
            "import unittest\n"
            "class SharedTests:\n"
            "    # acceptance-floor: AC-5 measurement\n"
            "    def test_shared(self):\n"
            "        self.assertTrue(callable(self.skipTest))\n"
            "class ConcreteCase(SharedTests, unittest.TestCase):\n"
            "    pass\n", encoding="utf-8",
        )
        result = self.check(closed={577})
        self.assertEqual(result.returncode, 0, f"{result.stdout}\n{result.stderr}")
        self.assertIn("AC-5  MEASUREMENT TEST", result.stdout)
        self.assertIn("measurement ConcreteCase.test_shared", result.stdout)

        # Mixin inherited by a concrete class whose setUp skips must fail closed.
        self.source.write_text(
            "import unittest\n"
            "class SharedTests:\n"
            "    # acceptance-floor: AC-5 measurement\n"
            "    def test_shared(self):\n"
            "        self.assertTrue(True)\n"
            "class SkippingConcrete(SharedTests, unittest.TestCase):\n"
            "    def setUp(self):\n"
            "        self.skipTest('concrete skips')\n", encoding="utf-8",
        )
        bad_mixin = self.check(closed={577})
        self.assertEqual(bad_mixin.returncode, 2, f"{bad_mixin.stdout}\n{bad_mixin.stderr}")

        # _import_context removes newly imported modules even when stashed is empty.
        from tools import acceptance_coverage as cov
        marker_mod = "fictional_isolated_temp_mod_1284"
        (self.tests / f"{marker_mod}.py").write_text("VALUE = 1\n", encoding="utf-8")
        self.assertNotIn(marker_mod, sys.modules)
        with cov._import_context(self.tree):
            __import__(marker_mod)
            self.assertIn(marker_mod, sys.modules)
        self.assertNotIn(marker_mod, sys.modules)

    def test_unhashable_objects_magicmock_and_valid_decorators_do_not_crash_or_false_reject(self):
        self.source.write_text(
            "import asyncio, dataclasses, functools, time, unittest\n"
            "from unittest.mock import MagicMock, call\n"
            "@dataclasses.dataclass\n"
            "class UnhashableCallable:\n"
            "    items: list\n"
            "    def __call__(self):\n"
            "        return len(self.items)\n"
            "MOCK_CALLEE = MagicMock(return_value=1)\n"
            "UNHASHABLE_CALL = UnhashableCallable([1, 2])\n"
            "DICT_VAL = {'k': 'v'}\n"
            "LIST_VAL = [1, 2]\n"
            "SET_VAL = {1, 2}\n"
            "CALL_VAL = call('a')\n"
            "def gen_helper():\n"
            "    yield 1\n"
            "def timed_with_gen(fn):\n"
            "    t0 = time.monotonic\n"
            "    def wrapper(self):\n"
            "        list(gen_helper())\n"
            "        _ = t0()\n"
            "        return fn(self)\n"
            "    return wrapper\n"
            "def run_via_closure(fn):\n"
            "    runner = asyncio.run\n"
            "    def wrapper(self):\n"
            "        return runner(fn(self))\n"
            "    return wrapper\n"
            "def _run_batch(cls):\n"
            "    outcomes = {n: RuntimeError('never ran') for n in cls._BATCH}\n"
            "    for n in cls._BATCH:\n"
            "        try:\n"
            "            getattr(cls(n), n)()\n"
            "            outcomes[n] = None\n"
            "        except Exception as err:\n"
            "            outcomes[n] = err\n"
            "    return outcomes\n"
            "class SafeClient:\n"
            "    def get(self, p): return p\n"
            "    def post(self, p): return p\n"
            "class FictionalCase(unittest.TestCase):\n"
            "    _BATCH = ('test_cached',)\n"
            "    _outcomes = None\n"
            "    def setUp(self):\n"
            "        self.client = SafeClient()\n"
            "    # acceptance-floor: AC-5 measurement\n"
            "    def test_unhashables_and_magicmock(self):\n"
            "        d = DICT_VAL\n"
            "        l = LIST_VAL\n"
            "        s = SET_VAL\n"
            "        c = CALL_VAL\n"
            "        u = UNHASHABLE_CALL\n"
            "        m = MOCK_CALLEE\n"
            "        self.assertEqual(u(), 2)\n"
            "        self.assertEqual(m(), 1)\n"
            "        self.assertIsNotNone((d, l, s, c))\n"
            "    # acceptance-floor: AC-6 measurement\n"
            "    @timed_with_gen\n"
            "    def test_decorator_closing_over_stdlib_and_gen_helper(self):\n"
            "        self.assertTrue(True)\n"
            "    # acceptance-floor: AC-7 measurement\n"
            "    @run_via_closure\n"
            "    async def test_decorator_closing_over_asyncio_run(self):\n"
            "        self.assertTrue(True)\n"
            "    # acceptance-floor: AC-8 measurement\n"
            "    @functools.lru_cache(maxsize=4)\n"
            "    def test_cached(self):\n"
            "        self.assertTrue(True)\n"
            "    # acceptance-floor: AC-9 measurement\n"
            "    def test_nested_helper_getattr_client_and_safe_outcome_reraise(self):\n"
            "        from pathlib import Path as _P\n"
            "        def read(report):\n"
            "            return str(_P(report))\n"
            "        self.assertEqual(read('x'), 'x')\n"
            "        for method, path in [('get', '/a'), ('post', '/b')]:\n"
            "            self.assertEqual(getattr(self.client, method)(path), path)\n"
            "        target = 'test_cached'\n"
            "        getattr(FictionalCase(target), target)()\n"
            "        cls = type(self)\n"
            "        if cls._outcomes is None:\n"
            "            cls._outcomes = _run_batch(cls)\n"
            "        failure = cls._outcomes['test_cached']\n"
            "        if failure is not None:\n"
            "            raise failure\n",
            encoding="utf-8",
        )
        result = self.check(closed={577, 581, 590, 591, 582})
        self.assertEqual(result.returncode, 0, f"{result.stdout}\n{result.stderr}")
        for floor in ("AC-5", "AC-6", "AC-7", "AC-8", "AC-9"):
            self.assertIn(f"{floor}  MEASUREMENT TEST", result.stdout)

    def test_round2_skip_and_unexecuted_test_bypasses_are_all_refused(self):
        cases = {
            "partialmethod_setup": (
                "import functools, unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    setUp = functools.partialmethod(unittest.TestCase.skipTest, 'x')\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "partialmethod_helper": (
                "import functools, unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    _bail = functools.partialmethod(unittest.TestCase.skipTest, 'x')\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self._bail()\n"
            ),
            "partial_helper": (
                "import functools, unittest\n"
                "_bail = functools.partial(unittest.TestCase.skipTest)\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        _bail(self, 'x')\n"
            ),
            "two_method_helper_class": (
                "import unittest\n"
                "class Gate:\n"
                "    def check(self, c):\n"
                "        self._inner(c)\n"
                "    def _inner(self, c):\n"
                "        c.skipTest('nested class method')\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        Gate().check(self)\n"
            ),
            "three_level_super_through_patched_midbase": (
                "import unittest\n"
                "from unittest.mock import patch\n"
                "class GrandBase(unittest.TestCase):\n"
                "    def setUp(self):\n"
                "        self.skipTest('grandbase')\n"
                "class MidBase(GrandBase):\n"
                "    @patch('builtins.len', return_value=1)\n"
                "    def setUp(self, _):\n"
                "        super().setUp()\n"
                "class FictionalCase(MidBase):\n"
                "    def setUp(self):\n"
                "        super().setUp()\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "param_throw_skiptest": (
                "import unittest\n"
                "def _throw(e):\n"
                "    raise e\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        _throw(unittest.SkipTest('x'))\n"
            ),
            "default_arg_skiptest": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self, exc=unittest.SkipTest('x')):\n"
                "        raise exc\n"
            ),
            "patch_side_effect_skiptest": (
                "import unittest\n"
                "from unittest.mock import patch\n"
                "def target():\n"
                "    return 1\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    @patch(__name__ + '.target', side_effect=unittest.SkipTest('x'))\n"
                "    def test_m(self, _):\n"
                "        target()\n"
            ),
            "testcase_call_override": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    def __call__(self, *args, **kwargs):\n"
                "        return None\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.fail()\n"
            ),
            "callTestMethod_override": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    def _callTestMethod(self, method):\n"
                "        return None\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self.fail()\n"
            ),
            "self_attr_alias_skiptest": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self._s = self.skipTest\n"
                "        self._s('x')\n"
            ),
            "setup_self_attr_alias_skiptest": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    def setUp(self):\n"
                "        self._s = self.skipTest\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        self._s('x')\n"
            ),
            "getattr_concat_alias_skiptest": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    def test_m(self):\n"
                "        fn = getattr(self, 'skip' + 'Test')\n"
                "        fn('x')\n"
            ),
            "sync_wrapper_unawaited_coroutine": (
                "import unittest\n"
                "def fake_sync(fn):\n"
                "    def w(self):\n"
                "        return fn(self)\n"
                "    return w\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    @fake_sync\n"
                "    async def test_m(self):\n"
                "        self.fail()\n"
            ),
            "inline_lambda_decorator_dropping_body": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    @(lambda fn: lambda self: None)\n"
                "    def test_m(self):\n"
                "        self.fail()\n"
            ),
            "inline_lambda_decorator_dead_capture": (
                "import unittest\n"
                "class FictionalCase(unittest.TestCase):\n"
                "    # acceptance-floor: AC-5 measurement\n"
                "    @(lambda fn: lambda self: (fn, None)[1])\n"
                "    def test_m(self):\n"
                "        self.fail()\n"
            ),
        }
        for label, body in cases.items():
            with self.subTest(bypass=label):
                self.source.write_text(body, encoding="utf-8")
                result = self.check(closed={577})
                self.assertEqual(result.returncode, 2, f"{label}: {result.stdout}\n{result.stderr}")
