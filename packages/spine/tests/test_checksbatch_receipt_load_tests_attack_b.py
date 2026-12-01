"""Attack B on the checks batch, composed (head 1753c664: the timing fix and #883's receipt, merged by hand), OPEN.

With a receipt, road/suite.py's worker hands road/unittest_receipt.py's outer runner a `group` hook, and the runner's
loader answers EVERY loadTestsFromNames call with the worker's whole group, not only unittest.main's one call. A test
module whose `load_tests` hook gathers cases with `loader.loadTestsFromNames(...)` (unittest's own protocol; it runs
green on main today, in road/check-fast and in a run without a receipt) is handed the whole group back inside itself:
under a receipt the worker loads that module again and again until it crashes, runs no test, and its log names no
cause. Once checks.yml passes --receipt-dir, every hosted suite job is a receipt run. No database and no container:
the modules are fictional.
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SUITE = Path(__file__).resolve().parents[3] / "road" / "suite.py"
BUNDLE = """import unittest


def load_tests(loader, tests, pattern):
    return loader.loadTestsFromNames(["packages.spine.tests.cases_shared_for_the_bundle"])
"""
SHARED = """import unittest


class Shared(unittest.TestCase):
    def test_shared_case_runs(self):
        pass
"""
OTHER = """import unittest


class Other(unittest.TestCase):
    def test_other_case_runs(self):
        pass
"""


class LoadTestsHookUnderAReceipt(unittest.TestCase):
    def suite_run(self, *extra):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        tests = root / "packages" / "spine" / "tests"
        tests.mkdir(parents=True)
        (tests / "__init__.py").write_text("", encoding="ascii")
        (tests / "test_a_bundle.py").write_text(BUNDLE, encoding="ascii")
        (tests / "cases_shared_for_the_bundle.py").write_text(SHARED, encoding="ascii")
        (tests / "test_b_other.py").write_text(OTHER, encoding="ascii")
        args = [word.replace("RECEIPTS", str(root / "receipts")) for word in extra]
        return subprocess.run([sys.executable, str(SUITE), "run", "--tree", str(root), "--job", "1/1", *args],
                              cwd=root, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
                              capture_output=True, text=True, timeout=120)

    def test_without_a_receipt_both_modules_run_green(self):
        ran = self.suite_run()
        self.assertEqual(ran.returncode, 0, ran.stdout + ran.stderr)
        self.assertIn("modules=2 tests=2 ", ran.stdout)

    @unittest.expectedFailure
    def test_with_a_receipt_both_modules_run_green(self):
        """EXPECTED_FAILURE: #1244, the receipt runner's group hook answers only unittest.main's own loadTestsFromNames call, so a module's load_tests hook loads what it names (a test module with such a hook; none has one today).
        EXPECTED_FAILURE_PATH: road/unittest_receipt.py
        EXPECTED_FAILURE_PATH: road/suite.py
        """
        ran = self.suite_run("--receipt-dir", "RECEIPTS")
        self.assertEqual(ran.returncode, 0, ran.stdout + ran.stderr)
        self.assertIn("modules=2 tests=2 ", ran.stdout)


if __name__ == "__main__":
    unittest.main()
