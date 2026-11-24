"""Attack on #883 at 544bdbf8, round two (worker judge-883-b198214).

A test module whose import raises anything but ImportError ends its whole unittest process
before a test runs. Without a receipt the suite's log and the oracle's failing-shard tail name
it, through unittest's traceback. With the receipt that the required suite and the oracle
shards now use, nothing in either log says which of the lane's modules it was. The Checks
record does name it, as the lane's last activity.

Nothing here starts a database or a container: the modules are fictional and import no database
helper, and the oracle runs in its scratch-root mode.
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SUITE = REPO / "road" / "suite.py"
ANNOTATIONS = REPO / "road" / "suite_annotations.py"
SHARDS = REPO / "evals" / "statespec_shards.py"
BROKEN = "test_route_owner_constant"
IMPORTS = {
    "AttributeError": "from packages.spine.tests import route_helpers\nOWNER = route_helpers.RENAMED\n",
    "RuntimeError": "raise RuntimeError('FICTIONAL_IMPORT_PROSE')\n",
}
CASE = """import unittest


class Case(unittest.TestCase):
    def test_report_is_acknowledged(self):
        self.assertTrue(True)
"""
GENERATES = """import importlib
import unittest
from pathlib import Path

Path(__file__).with_name("generated_FICTIONAL_PRIVATE.py").write_text(
    "import unittest\\n"
    "class Generated(unittest.TestCase):\\n"
    "    def test_fails(self):\\n"
    "        self.fail('FICTIONAL_IMPORT_PROSE')\\n")
importlib.invalidate_caches()
from packages.spine.tests.generated_FICTIONAL_PRIVATE import Generated  # noqa: E402,F401
"""


def named(log):
    """The log lines that name the broken module, other than the job's plan and timing tables."""
    return [line for line in log.splitlines()
            if BROKEN in line and not line.startswith(("suite: job ", "ROAD-SECONDS\t"))]


class ImportCrashStaysNamed(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.env = {k: v for k, v in os.environ.items()
                    if k not in ("SPINE_TEST_RECEIPT_DIR", "SPINE_SHARD_INDEX", "SPINE_SHARDS")}
        self.env["PYTHONDONTWRITEBYTECODE"] = "1"

    def tree(self, label, **modules):
        tree = self.root / label
        tests = tree / "packages" / "spine" / "tests"
        tests.mkdir(parents=True)
        (tests / "__init__.py").write_text("", encoding="ascii")
        (tests / "route_helpers.py").write_text("CURRENT = 'facilities'\n", encoding="ascii")
        for name, source in modules.items():
            (tests / f"{name}.py").write_text(source, encoding="ascii")
        git = ["git", "-C", str(tree)]
        subprocess.run([*git, "init", "--quiet"], check=True)
        subprocess.run([*git, "add", "-A"], check=True)
        subprocess.run([*git, "-c", "user.name=Example", "-c", "user.email=example@example.edu",
                        "commit", "--quiet", "-m", "Fictional modules"], check=True)
        commit = subprocess.run([*git, "rev-parse", "HEAD"], check=True, capture_output=True, text=True)
        return tree, commit.stdout.strip()

    def crash(self, error):
        return self.tree(error, test_intake_ack=CASE, test_zz_last=CASE, **{BROKEN: IMPORTS[error] + CASE})

    def run_suite(self, tree, receipts=None):
        extra = ["--receipt-dir", str(receipts)] if receipts else []
        return subprocess.run([sys.executable, str(SUITE), "run", "--tree", str(tree), "--job", "1/1",
                               "--workers", "1", *extra], cwd=tree, env=self.env,
                              capture_output=True, text=True, timeout=60)

    def run_oracle(self, tree, receipts=None):
        env = dict(self.env, SPINE_TESTS_ROOT=str(tree), SPINE_SHARDS="1", SPINE_SHARD_INDEX="",
                   SPINE_SHARD_LOCK=str(self.root / "lock"))
        if receipts:
            env["SPINE_TEST_RECEIPT_DIR"] = str(receipts)
        return subprocess.run([sys.executable, str(SHARDS)], cwd=tree, env=env,
                              capture_output=True, text=True, timeout=60)

    def published(self, tree, commit, receipts):
        done = subprocess.run([sys.executable, str(ANNOTATIONS), "publish", "--tree", str(tree),
                               "--commit", commit, "--receipt-dir", str(receipts)],
                              env=self.env, capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def check_named(self, run):
        for error in IMPORTS:
            with self.subTest(error=error):
                tree, _commit = self.crash(error)
                ran = run(tree, self.root / f"receipts-{error}")
                self.assertEqual(ran.returncode, 1, ran.stdout + ran.stderr)
                self.assertNotIn("FICTIONAL_IMPORT_PROSE", ran.stdout + ran.stderr)
                self.assertTrue(named(ran.stdout + ran.stderr),
                                f"no line says which module's import ended the run:\n{ran.stdout}")

    def test_without_a_receipt_both_logs_name_the_module(self):
        # The contrast: what the job log says before #883.
        for error in IMPORTS:
            for run in (self.run_suite, self.run_oracle):
                with self.subTest(error=error, run=run.__name__):
                    tree, _commit = self.tree(f"{error}-{run.__name__}", test_intake_ack=CASE,
                                              test_zz_last=CASE, **{BROKEN: IMPORTS[error] + CASE})
                    ran = run(tree)
                    self.assertEqual(ran.returncode, 1, ran.stdout + ran.stderr)
                    self.assertTrue(named(ran.stdout + ran.stderr), ran.stdout)

    def test_the_checks_record_names_the_module_as_the_lanes_last_activity(self):
        tree, commit = self.crash("AttributeError")
        receipts = self.root / "receipts"
        self.assertEqual(self.run_suite(tree, receipts).returncode, 1)
        self.assertIn(BROKEN, self.published(tree, commit, receipts))

    def test_the_suite_log_names_the_module_whose_import_ended_the_run(self):
        self.check_named(self.run_suite)

    def test_the_oracle_log_names_the_module_whose_import_ended_the_run(self):
        self.check_named(self.run_oracle)

    @unittest.expectedFailure
    def test_checks_withholds_a_test_name_from_an_untracked_module(self):
        """EXPECTED_FAILURE: A test collected from a file the run itself created (untracked) is supported.
        EXPECTED_FAILURE_PATH: road/suite_annotations.py
        """
        tree, commit = self.tree("untracked", test_generates=GENERATES)
        receipts = self.root / "receipts"
        self.assertEqual(self.run_suite(tree, receipts).returncode, 1)
        self.assertNotIn("FICTIONAL_PRIVATE", self.published(tree, commit, receipts))


if __name__ == "__main__":
    unittest.main()
