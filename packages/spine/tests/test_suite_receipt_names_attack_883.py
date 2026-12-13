"""Attack on #883 at b198214b (worker judge-883-b198214): a failure must stay named.

A fictional tree holds a passing module, a module whose import fails (it imports a helper
name the tree no longer has) and a module whose class fixture fails. Run without a receipt,
the suite's worker log names both failing modules, as unittest reports them. Run with the
receipt that the required suite and the oracle shards now use, the job log and the Checks
annotation must still say which module failed. Today the import failure is named in neither
("ERROR: outer fixture or loader" in the log, "unknown error: unknown" in the annotation),
and the fixture failure is named in the annotation but not in the log.

The tests start no database and no container: every module here is fictional and imports
no database helper, and the oracle runs in its scratch-root mode.
"""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SUITE = REPO / "road" / "suite.py"
ANNOTATIONS = REPO / "road" / "suite_annotations.py"
SHARDS = REPO / "evals" / "statespec_shards.py"
PACKAGE = "packages.spine.tests"
BROKEN_IMPORT = "test_route_helper_import"
BROKEN_FIXTURE = "test_route_fixture_setup"

HELPER = """def route_owner(kind):
    return "facilities" if kind == "leak" else "grounds"
"""
PASSING = """import unittest


class IntakeAcknowledgement(unittest.TestCase):
    def test_report_is_acknowledged(self):
        self.assertEqual(1 + 1, 2)
"""
IMPORT_FAILS = """import unittest

from packages.spine.tests.route_helpers import route_owner_renamed  # noqa: F401


class RouteAfterImport(unittest.TestCase):
    def test_leak_routes_to_facilities(self):
        self.assertTrue(True)
"""
FIXTURE_FAILS = """import unittest


class RouteFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raise RuntimeError("fictional fixture could not start")

    def test_never_reached(self):
        self.assertTrue(True)
"""


def failure_lines(text):
    return [line for line in text.splitlines() if re.search(r"\b(ERROR|FAIL):", line)]


class FailingModuleStaysNamed(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.tree = self.root / "tree"
        tests = self.tree / "packages" / "spine" / "tests"
        tests.mkdir(parents=True)
        (tests / "__init__.py").write_text("", encoding="ascii")
        (tests / "route_helpers.py").write_text(HELPER, encoding="ascii")
        (tests / "test_intake_ack.py").write_text(PASSING, encoding="ascii")
        (tests / f"{BROKEN_IMPORT}.py").write_text(IMPORT_FAILS, encoding="ascii")
        (tests / f"{BROKEN_FIXTURE}.py").write_text(FIXTURE_FAILS, encoding="ascii")
        git = ["git", "-C", str(self.tree)]
        subprocess.run([*git, "init", "--quiet"], check=True)
        subprocess.run([*git, "add", "-A"], check=True)
        subprocess.run([*git, "-c", "user.name=Example", "-c", "user.email=example@example.edu",
                        "commit", "--quiet", "-m", "Fictional failing modules"], check=True)
        self.commit = subprocess.run([*git, "rev-parse", "HEAD"], check=True, capture_output=True,
                                     text=True).stdout.strip()
        self.env = {k: v for k, v in os.environ.items()
                    if k not in ("SPINE_TEST_RECEIPT_DIR", "SPINE_SHARD_INDEX", "SPINE_SHARDS")}
        self.env["PYTHONDONTWRITEBYTECODE"] = "1"

    def suite(self, *extra):
        return subprocess.run([sys.executable, str(SUITE), "run", "--tree", str(self.tree), "--job", "1/1",
                               "--workers", "1", *extra], cwd=self.tree, env=self.env,
                              capture_output=True, text=True, timeout=60)

    def errors_published(self, receipts):
        published = subprocess.run([sys.executable, str(ANNOTATIONS), "publish", "--tree", str(self.tree),
                                    "--commit", self.commit, "--receipt-dir", str(receipts)],
                                   env=self.env, capture_output=True, text=True, timeout=60)
        self.assertEqual(published.returncode, 0, published.stderr)
        return [line for line in published.stdout.splitlines() if line.startswith("::error ")]

    def test_without_a_receipt_the_suite_log_names_both_failing_modules(self):
        # The contrast: the workflow before #883 echoed this log, and it names both modules.
        ran = self.suite()
        self.assertEqual(ran.returncode, 1, ran.stdout + ran.stderr)
        failures = failure_lines(ran.stdout)
        self.assertTrue(any(BROKEN_IMPORT in line for line in failures), failures)
        self.assertTrue(any(BROKEN_FIXTURE in line for line in failures), failures)

    def test_the_suite_log_and_its_annotation_name_the_module_that_failed_to_import(self):
        receipts = self.root / "suite-receipt"
        ran = self.suite("--receipt-dir", str(receipts))
        self.assertEqual(ran.returncode, 1, ran.stdout + ran.stderr)
        failures = failure_lines(ran.stdout)
        self.assertTrue(failures, ran.stdout)
        self.assertTrue(any(BROKEN_IMPORT in line for line in failures),
                        f"the job log does not say which module failed to import: {failures}")
        errors = self.errors_published(receipts)
        self.assertTrue(any(BROKEN_IMPORT in line for line in errors),
                        f"the Checks annotation does not say which module failed to import: {errors}")

    def test_the_suite_log_names_the_module_whose_fixture_failed_as_its_annotation_does(self):
        receipts = self.root / "suite-receipt"
        ran = self.suite("--receipt-dir", str(receipts))
        self.assertEqual(ran.returncode, 1, ran.stdout + ran.stderr)
        errors = self.errors_published(receipts)
        self.assertTrue(any(BROKEN_FIXTURE in line for line in errors), errors)
        failures = failure_lines(ran.stdout)
        self.assertTrue(any(BROKEN_FIXTURE in line for line in failures),
                        f"Checks names the failed fixture's module and the job log does not: {failures}")

    def test_the_oracle_tail_and_its_annotation_name_the_module_that_failed_to_import(self):
        receipts = self.root / "oracle-receipt"
        env = dict(self.env, SPINE_TESTS_ROOT=str(self.tree), SPINE_SHARDS="1", SPINE_SHARD_INDEX="",
                   SPINE_SHARD_LOCK=str(self.root / "lock"), SPINE_TEST_RECEIPT_DIR=str(receipts))
        ran = subprocess.run([sys.executable, str(SHARDS)], cwd=self.tree, env=env,
                             capture_output=True, text=True, timeout=60)
        self.assertEqual(ran.returncode, 1, ran.stdout + ran.stderr)
        failures = failure_lines(ran.stdout)
        self.assertTrue(failures, ran.stdout)
        self.assertTrue(any(BROKEN_IMPORT in line for line in failures),
                        f"the oracle's failing-shard tail does not say which module failed to import: {failures}")
        errors = self.errors_published(receipts)
        self.assertTrue(any(BROKEN_IMPORT in line for line in errors),
                        f"the Checks annotation does not say which module failed to import: {errors}")


if __name__ == "__main__":
    unittest.main()
