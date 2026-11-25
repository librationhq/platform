"""Attack on #964 at 3630a7d0: road/check-fast's `dependency locks` line says "the base and test database images
carry digests". Each case below is fictional input that the line approves while the program that consumes the
file uses an image with no digest.

1. BLOCKING. The line reads the database image with road/suite.image, which returns the FIRST module-level
   `IMAGE = "..."` of db_util.py. Python binds the LAST. A db_util.py that rebinds IMAGE to the bare tag (plainly,
   or with an annotation, which the protected provisioner's one-assignment rule does not count either) passes the
   line; CI pre-pulls the digest and the fixture then starts the mutable tag.
2. OPEN. road/dependencies.external_images splits lines with str.splitlines and reads the escape directive without
   the BOM Docker strips. A form feed after a trailing escape, or a BOM before `# escape=`, hides a FROM line from
   the line that Docker's parser reads (it splits on newlines only and continues a line only when the escape is
   followed by spaces or tabs). No supported path builds the Dockerfile today.
"""
import pathlib
import runpy
import tempfile
import unittest

from road import dependencies

PINNED_DB = 'IMAGE = "pgvector/pgvector:pg18@sha256:' + "c" * 64 + '"\n'
LOCK = "--require-hashes\n--only-binary=:all:\nexample==1.0 --hash=sha256:" + "a" * 64 + "\n"
NODE = "FROM node:26-slim@sha256:" + "a" * 64 + " AS console\n"
PYTHON = "FROM python:3.14-slim@sha256:" + "b" * 64 + "\n"
UNPINNED = "FROM registry.example.edu/unpinned-base:latest AS final\nRUN echo the shipped stage\n"


class DependencyLockLine(unittest.TestCase):
    def tree(self, db_util=PINNED_DB, dockerfile=NODE + PYTHON):
        tree = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        for path, text in (("road/requirements.txt", LOCK), ("packages/spine/tests/db_util.py", db_util),
                           ("Dockerfile", dockerfile)):
            (tree / path).parent.mkdir(parents=True, exist_ok=True)
            (tree / path).write_bytes(text.encode("utf-8"))
        return tree

    def test_the_line_reads_the_database_image_the_fixture_starts(self):
        """The line must not approve a db_util.py whose IMAGE, as Python binds it, has no digest."""
        for rebinding in ('IMAGE = "pgvector/pgvector:pg18"\n', 'IMAGE: str = "pgvector/pgvector:pg18"\n'):
            with self.subTest(rebinding=rebinding):
                tree = self.tree(db_util=PINNED_DB + rebinding)
                started = runpy.run_path(str(tree / "packages/spine/tests/db_util.py"))["IMAGE"]
                self.assertEqual(started, "pgvector/pgvector:pg18", "the fixture would start the bare tag")
                verdict, words = dependencies.check_locks(tree)
                self.assertEqual(verdict, "FAIL", words)

    def test_a_visible_unpinned_stage_is_refused(self):
        """Control: the same unpinned stage on its own line is refused today."""
        verdict, _ = dependencies.check_locks(self.tree(dockerfile=NODE + PYTHON + "RUN echo build step\n" + UNPINNED))
        self.assertEqual(verdict, "FAIL")

    @unittest.expectedFailure
    def test_the_line_sees_every_stage_docker_reads(self):
        """EXPECTED_FAILURE: #742 builds and runs the shipping image from the Dockerfile; no supported path builds it today (.github/workflows/deploy-gate-a.yml waits for the founder)
        EXPECTED_FAILURE_PATH: Dockerfile
        EXPECTED_FAILURE_PATH: road/dependencies.py
        EXPECTED_FAILURE_PATH: .github/workflows/deploy-gate-a.yml
        """
        for name, text in (
                ("a form feed after the trailing escape", NODE + PYTHON + "RUN echo build step \\\x0c\n" + UNPINNED),
                ("a BOM before the escape directive",
                 "﻿# escape=`\n" + NODE + PYTHON + "RUN echo build step \\\n" + UNPINNED)):
            with self.subTest(name):
                verdict, words = dependencies.check_locks(self.tree(dockerfile=text))
                self.assertEqual(verdict, "FAIL", words)


if __name__ == "__main__":
    unittest.main()
