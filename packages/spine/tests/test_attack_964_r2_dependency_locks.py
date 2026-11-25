"""Attack on #964, round two, at 582c1190.

1. BLOCKING. road/suite.image now loads road/runner/guest-image/database_image.py from beside itself. The protected
   guest-workload fixture stages its fictional job checkouts with road/suite.py alone
   (road/runner/guest-workload/test_workload.py, the two `shutil.copyfile(... "suite.py" ...)` calls and the locked
   oracle that imports road.suite), so `road/suite.py image` there raises FileNotFoundError and the workload reports
   "prerequisite unavailable" (exit 70). Three of its tests (four cases) that pass at 3630a7d0 fail at 582c1190 and on
   its composition with main. This witness stages the checkout the same way.
2. OPEN. The Dockerfile line still reads as FROM lines that Docker does not: a heredoc body, and the line after an escape
   that is itself escaped. Docker's reference shows that a line ending in two escape characters continues (the
   `COPY testfile.txt c:\\` example under the escape directive), and that heredoc lines are the body of the RUN or COPY
   that opens them. The line registers the stage alias such a hidden line declares, so a later `FROM <alias>`, which
   Docker resolves to an unpinned external image, is skipped.
"""
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

from road import dependencies

ROOT = pathlib.Path(__file__).resolve().parents[3]
REFERENCE = "pgvector/pgvector:pg18@sha256:" + "c" * 64
LOCK = "--require-hashes\n--only-binary=:all:\nexample==1.0 --hash=sha256:" + "a" * 64 + "\n"
NODE = "FROM node:26-slim@sha256:" + "a" * 64 + " AS console\n"
PYTHON = "FROM python:3.14-slim@sha256:" + "b" * 64 + "\n"
HIDDEN = "FROM registry.example.edu/base@sha256:" + "d" * 64 + " AS unpinned-base\n"
USED = "FROM unpinned-base\nRUN echo the shipped stage\n"


class SuiteImageInAStagedCheckout(unittest.TestCase):
    def test_a_checkout_staged_as_the_guest_workload_fixture_stages_it_reads_the_image(self):
        """road/suite.py copied alone, as the protected workload fixture copies it, must still answer `image`."""
        tree = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        (tree / "road").mkdir()
        shutil.copyfile(ROOT / "road/suite.py", tree / "road/suite.py")
        (tree / "packages/spine/tests").mkdir(parents=True)
        (tree / "packages/spine/tests/db_util.py").write_text(f"IMAGE = {REFERENCE!r}\n", encoding="utf-8")
        answer = subprocess.run([sys.executable, "road/suite.py", "image", "--tree", "."], cwd=tree,
                                capture_output=True, text=True, timeout=60)
        self.assertEqual((answer.returncode, answer.stdout), (0, REFERENCE + "\n"), answer.stderr[-400:])


class DependencyLockLineRoundTwo(unittest.TestCase):
    def tree(self, dockerfile):
        tree = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        for path, text in (("road/requirements.txt", LOCK),
                           ("packages/spine/tests/db_util.py", f"IMAGE = {REFERENCE!r}\n"),
                           ("Dockerfile", dockerfile)):
            (tree / path).parent.mkdir(parents=True, exist_ok=True)
            (tree / path).write_bytes(text.encode("utf-8"))
        return tree

    def test_controls_the_line_refuses(self):
        """Control: the same alias used before any stage declares it is refused today."""
        verdict, _ = dependencies.check_locks(self.tree(NODE + PYTHON + USED))
        self.assertEqual(verdict, "FAIL")

    @unittest.expectedFailure
    def test_the_line_sees_only_the_stages_docker_reads(self):
        """EXPECTED_FAILURE: #742 builds and runs the shipping image from the Dockerfile; no supported path builds it today (.github/workflows/deploy-gate-a.yml waits for the founder)
        EXPECTED_FAILURE_PATH: Dockerfile
        EXPECTED_FAILURE_PATH: road/dependencies.py
        EXPECTED_FAILURE_PATH: .github/workflows/deploy-gate-a.yml
        """
        for name, text in (
                ("an escaped escape at the end of a line", NODE + PYTHON + "RUN echo step \\\\\n" + HIDDEN + USED),
                ("a heredoc body", NODE + PYTHON + "COPY <<EOF /etc/note\n" + HIDDEN + "EOF\n" + USED)):
            with self.subTest(name):
                verdict, words = dependencies.check_locks(self.tree(text))
                self.assertEqual(verdict, "FAIL", words)


if __name__ == "__main__":
    unittest.main()
