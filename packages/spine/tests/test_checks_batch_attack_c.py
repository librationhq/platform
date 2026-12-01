"""Attack on the checks batch (composed head 1753c664), line C: failure and recovery. A reviewer's module.

What is left behind once checks.yml (the paste file) passes `--receipt-dir` to `road/suite.py run`: the hosted suite
job's log becomes the receipt's typed lines, with no unittest trailer. Each test builds its own fictional tree in a
temporary folder and drives `road/suite.py run` as the suite job runs it. No database, no container, no network.

OPEN (expected failure, marked). tools/runner_shadow.py (the #657 shadow comparison) reads a hosted suite job's log by
the trailer of each worker ("Ran N tests", "OK"), which a receipt run no longer prints: no hosted run made with this
batch's checks.yml can be compared ("unittest trailer missing"). Condition: a shadow comparison of a hosted run made
after the batch lands (the tool is optional and outside the check path; the runner it qualifies is deferred).
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SUITE = ROOT / "road" / "suite.py"
TESTS = "packages/spine/tests"
GREEN = "import unittest\n\n\nclass Green(unittest.TestCase):\n    def test_one(self):\n        pass\n"


class ShadowComparisonReadsTheHostedLog(unittest.TestCase):
    @unittest.expectedFailure
    def test_the_shadow_reader_reads_a_suite_job_log_made_with_the_receipt(self):
        """EXPECTED_FAILURE: #1245, tools/runner_shadow.py reads a hosted suite job's log made with checks.yml's --receipt-dir (the #657 shadow comparison of a hosted run after the checks batch).
        EXPECTED_FAILURE_PATH: tools/runner_shadow.py
        EXPECTED_FAILURE_PATH: road/suite.py
        EXPECTED_FAILURE_PATH: road/unittest_receipt.py
        """
        self.assertEqual(self.shadow_reads(receipt=True), "read")

    def test_the_shadow_reader_reads_a_suite_job_log_made_without_it(self):
        self.assertEqual(self.shadow_reads(receipt=False), "read")   # the control: today's hosted log is read

    def shadow_reads(self, receipt):
        """Job 1 of 8, two processes, as checks.yml's suite step runs it, on sixteen fictional green modules; then
        tools/runner_shadow.py's reader of one hosted suite job over that step's log. -> "read", or why not."""
        sys.path.insert(0, str(ROOT / "tools"))
        self.addCleanup(sys.path.remove, str(ROOT / "tools"))
        import runner_shadow
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, True)
        for name in ("packages/__init__.py", "packages/spine/__init__.py", f"{TESTS}/__init__.py"):
            Path(folder, name).parent.mkdir(parents=True, exist_ok=True)
            Path(folder, name).write_text("", encoding="ascii")
        for k in range(16):
            Path(folder, TESTS, f"test_green_{k:02d}.py").write_text(GREEN, encoding="ascii")
        args = ["--job", "1/8", "--workers", "2"] + (["--receipt-dir", os.path.join(folder, "receipts")] if receipt else [])
        done = subprocess.run([sys.executable, str(SUITE), "run", "--tree", folder, *args], cwd=folder,
                              env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), capture_output=True, text=True,
                              timeout=120)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        log = done.stdout.splitlines()

        class Job:  # one hosted `suite 1 of 8` job as tools/runner_shadow.py reads it: its suite step and that step's log
            conclusion = "success"

            def step(self, *names):
                return {"name": runner_shadow.SUITE, "number": 9, "conclusion": "success"}

            def log(self, _step):
                return log
        try:
            runner_shadow.suite_result(Job(), 1, 2)
        except runner_shadow.EvidenceError as error:
            return f"not read: {error}"
        return "read"


if __name__ == "__main__":
    unittest.main()
