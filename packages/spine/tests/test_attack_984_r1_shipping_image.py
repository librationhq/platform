"""Attack on #984, round one, at 6d86326f: the shipping image proof and the base the Dockerfile declares.

FINDING 1 (BLOCKING). #964's round-three attack left an OPEN defect under an expected-failure mark that waits for
"#742 builds and runs the shipping image from the Dockerfile" and names `Dockerfile` and `road/dependencies.py`.
#984 is that build: it touches both paths and runs the image in the required `fixed` job. The defect still stands:
`road/dependencies.py` (`external_images`, line 69) reads FROM only after spaces and tabs, and adopts a parser
directive across a vertical tab, while Docker ignores any leading whitespace before an instruction. So the
repository's own Dockerfile, with its pinned final FROM kept as an unused stage and a final stage of the mutable
`python:3.14-slim` after a form feed, a no-break space, or a backtick line under a vertical-tab escape directive, is
reported "the base ... images carry digests". The new proof (`road/shipping_image.py`) builds that Dockerfile, reads
the same `external_images` (line 128) and never compares the built image's base with the declared digest, so both
required checks would pass an image whose base can change under the same name. The law (section 4): a change that
claims the condition makes the test pass or brings the founder the decision. Neither is done; the unchanged #964
witness even reads as cured on this head, only because its fixture lacks the runtime lock the head now requires.

FINDING 2 (OPEN). The new contract test `test_the_required_hosted_fixed_job_verifies_the_shipping_image_after_the_
shared_phases` (road/test_checks.py:1776) reads the `fixed` job as the text between `\n  fixed:\n` and
`\n  checks:\n`. A job placed between them is read as part of `fixed`, so the proof moved into such a job, which the
deciding `checks` job does not need, passes the guard while a failing proof no longer fails `checks`.

Fictional data only. No database, no Docker.
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from road import dependencies

REPO = pathlib.Path(__file__).resolve().parents[3]
PINNED = re.compile(r"(?m)^FROM python:\S+@sha256:[0-9a-f]{64}$")
GUARD = "Workflows.test_the_required_hosted_fixed_job_verifies_the_shipping_image_after_the_shared_phases"
PROOF = "      - name: Verify the built shipping image\n        run: python3 road/shipping_image.py .\n"


class TheBaseDockerBuildsIsTheBaseTheCheckReads(unittest.TestCase):
    """FINDING 1. Each Dockerfile below is the repository's own, with one more final stage on a mutable tag."""

    def tree(self, dockerfile):
        tree = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        for rel in (*dependencies.LOCKS, "packages/spine/tests/db_util.py"):
            (tree / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPO / rel, tree / rel)
        (tree / "Dockerfile").write_bytes(dockerfile.encode("utf-8"))
        return tree

    def released(self, before_final, directive=""):
        text = (REPO / "Dockerfile").read_text(encoding="utf-8")
        pinned = PINNED.search(text)[0]
        return directive + text.replace(pinned, pinned + " AS declared\n" + before_final + "FROM python:3.14-slim", 1)

    def test_controls_the_check_reads_the_same_final_FROM_after_spaces(self):
        own = (REPO / "Dockerfile").read_text(encoding="utf-8")
        self.assertEqual(dependencies.check_locks(self.tree(own))[0], "ok")
        for name, text in (("spaces", self.released("  ")),
                           ("a backtick line with no escape directive", self.released("RUN echo step `\n"))):
            with self.subTest(name):
                self.assertEqual(dependencies.check_locks(self.tree(text))[0], "FAIL")

    def test_a_final_FROM_that_docker_reads_is_read_or_refused_by_the_check(self):
        for name, text in (
                ("a form feed before FROM", self.released("\f")),
                ("a no-break space before FROM", self.released(" ")),
                ("a vertical tab inside the escape directive", self.released("RUN echo step `\n", "#\vescape=`\n"))):
            with self.subTest(name):
                verdict, words = dependencies.check_locks(self.tree(text))
                self.assertEqual(verdict, "FAIL", f"{name}: the check said {words!r} of a Dockerfile whose final "
                                                  "stage Docker builds from the mutable python:3.14-slim")


class TheGuardHoldsTheProofInTheDecidingJob(unittest.TestCase):
    """FINDING 2. The repository's own guard, run on throwaway copies of its workflow."""

    def guard(self, workflow):
        tree = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        shutil.copytree(REPO / "road", tree / "road", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(REPO / ".github" / "workflows", tree / ".github" / "workflows")
        (tree / ".github/workflows/checks.yml").write_text(workflow, encoding="utf-8")
        return subprocess.run([sys.executable, "road/test_checks.py", GUARD], cwd=tree, capture_output=True,
                              text=True, timeout=300)

    def published(self):
        text = (REPO / ".github/workflows/checks.yml").read_text(encoding="utf-8")
        self.assertEqual(text.count(PROOF), 1)
        return text

    def test_control_the_guard_passes_the_published_workflow_and_refuses_a_removed_proof(self):
        self.assertEqual(self.guard(self.published()).returncode, 0)
        self.assertNotEqual(self.guard(self.published().replace(PROOF, "")).returncode, 0)

    @unittest.expectedFailure
    def test_the_guard_refuses_a_proof_in_a_job_the_deciding_job_does_not_need(self):
        """EXPECTED_FAILURE: a later edit of the required workflow that puts a job between `fixed` and `checks` and moves the image proof into it
        EXPECTED_FAILURE_PATH: .github/workflows/checks.yml
        EXPECTED_FAILURE_PATH: road/test_checks.py
        """
        job = ("\n  image:\n    name: image\n    runs-on: ubuntu-latest\n    timeout-minutes: 20\n"
               "    permissions:\n      contents: read\n    steps:\n" + PROOF)
        moved = self.published().replace(PROOF, "").replace("\n  checks:\n", job + "\n  checks:\n", 1)
        self.assertIn("    needs: [tier, fast, suite, fixed]\n", moved)  # `checks` does not need `image`
        self.assertNotEqual(self.guard(moved).returncode, 0,
                            "the guard passed a workflow in which a failing image proof no longer fails `checks`")


if __name__ == "__main__":
    unittest.main()
