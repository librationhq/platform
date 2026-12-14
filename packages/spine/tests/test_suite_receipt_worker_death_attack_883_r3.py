"""The suite log names the active test when a worker dies, with or without a receipt."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SUITE = Path(__file__).resolve().parents[3] / "road" / "suite.py"
DIES = """import os
import unittest


class Route(unittest.TestCase):
    def test_worker_dies_here(self):
        os._exit(7)
"""


class WorkerDeathStaysNamed(unittest.TestCase):
    def suite_log(self, *extra):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        tests = root / "packages" / "spine" / "tests"
        tests.mkdir(parents=True)
        (tests / "__init__.py").write_text("", encoding="ascii")
        (tests / "test_route_worker.py").write_text(DIES, encoding="ascii")
        args = [word.replace("RECEIPTS", str(root / "receipts")) for word in extra]
        ran = subprocess.run([sys.executable, str(SUITE), "run", "--tree", str(root), "--job", "1/1", *args],
                             cwd=root, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
                             capture_output=True, text=True, timeout=60)
        self.assertEqual(ran.returncode, 1, ran.stdout + ran.stderr)
        return ran.stdout

    def test_without_a_receipt_the_log_names_the_test_the_worker_died_in(self):
        self.assertIn("test_worker_dies_here", self.suite_log())

    def test_with_a_receipt_the_log_names_the_test_the_worker_died_in(self):
        self.assertIn("test_worker_dies_here", self.suite_log("--receipt-dir", "RECEIPTS"))


if __name__ == "__main__":
    unittest.main()
