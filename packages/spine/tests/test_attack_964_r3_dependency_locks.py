"""Attack on #964, round three, at a18877be.

OPEN, round one's finding 2 narrowed again. The Dockerfile line now refuses CR-only lines, a repeated escape at a line
end and any `<<`, but its whitespace classes still differ from Docker's:
- Docker ignores leading whitespace before an instruction (Dockerfile reference: "leading whitespace before comments (#)
  and instructions (such as RUN) are ignored"); the line reads FROM only after spaces and tabs, so a FROM that follows a
  form feed is not read and its unpinned image is not checked.
- Docker permits only non-line-breaking whitespace inside a parser directive (reference: "Non line-breaking whitespace
  is permitted in a parser directive"); the line's Python `\\s` also takes a vertical tab, so it adopts an escape that
  Docker treats as a comment, joins a line Docker does not, and misses the FROM after it.
Neither form is refused; each is read differently and accepted.
"""
import pathlib
import tempfile
import unittest

from road import dependencies

REFERENCE = "pgvector/pgvector:pg18@sha256:" + "c" * 64
LOCK = "--require-hashes\n--only-binary=:all:\nexample==1.0 --hash=sha256:" + "a" * 64 + "\n"
NODE = "FROM node:26-slim@sha256:" + "a" * 64 + " AS console\n"
PYTHON = "FROM python:3.14-slim@sha256:" + "b" * 64 + "\n"
UNPINNED = "FROM registry.example.edu/unpinned-base:latest AS final\nRUN echo the shipped stage\n"


class DependencyLockLineRoundThree(unittest.TestCase):
    def tree(self, dockerfile):
        tree = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        for path, text in (("road/requirements.txt", LOCK),
                           ("packages/spine/tests/db_util.py", f"IMAGE = {REFERENCE!r}\n"),
                           ("Dockerfile", dockerfile)):
            (tree / path).parent.mkdir(parents=True, exist_ok=True)
            (tree / path).write_bytes(text.encode("utf-8"))
        return tree

    def test_controls_the_line_refuses(self):
        """Control: the same FROM after spaces, and the same backtick line with no escape directive, are refused."""
        for text in (NODE + PYTHON + "  " + UNPINNED, NODE + PYTHON + "RUN echo step `\n" + UNPINNED):
            with self.subTest(text=text):
                self.assertEqual(dependencies.check_locks(self.tree(text))[0], "FAIL")

    @unittest.expectedFailure
    def test_the_line_reads_whitespace_as_docker_does(self):
        """EXPECTED_FAILURE: #742 builds and runs the shipping image from the Dockerfile; no supported path builds it today (.github/workflows/deploy-gate-a.yml waits for the founder)
        EXPECTED_FAILURE_PATH: Dockerfile
        EXPECTED_FAILURE_PATH: road/dependencies.py
        EXPECTED_FAILURE_PATH: .github/workflows/deploy-gate-a.yml
        """
        for name, text in (
                ("a form feed before FROM", NODE + PYTHON + "\x0c" + UNPINNED),
                ("a vertical tab inside the escape directive",
                 "#\x0bescape=`\n" + NODE + PYTHON + "RUN echo step `\n" + UNPINNED)):
            with self.subTest(name):
                verdict, words = dependencies.check_locks(self.tree(text))
                self.assertEqual(verdict, "FAIL", words)


if __name__ == "__main__":
    unittest.main()
