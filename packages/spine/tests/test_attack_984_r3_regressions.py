"""Regression witnesses for #984, kept after round three at 155bec6b. Every test here passes on that head.

They hold the cures of the attacks' findings, so that a later change that undoes one fails here:
- round one, FINDING 1 (reading half): a final FROM that Docker reads after a form feed, a no-break space, or a
  backtick line under a vertical-tab `escape` directive is read or refused by `road/dependencies.py`; without this
  file, removing the directive guard (`road/dependencies.py:63-64`) leaves every other test green;
- round one, FINDING 2: the guard refuses the image proof moved into a job that `checks` does not need;
- round two, FINDING 2: the guard refuses a `checks` verdict step marked `continue-on-error`.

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
VERDICT = "        run: python3 road/decide.py verdict --jobs fast,suite,fixed\n"


class TheBaseDockerBuildsIsTheBaseTheCheckReads(unittest.TestCase):
    """Round one's FINDING 1, its reading half: the repository's Dockerfile with one more final stage on a mutable tag."""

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
    """The repository's own guard, run on throwaway copies of its workflow."""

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
        self.assertEqual(text.count(VERDICT), 1)
        return text

    def test_control_the_guard_passes_the_published_workflow_and_refuses_a_removed_proof(self):
        self.assertEqual(self.guard(self.published()).returncode, 0)
        self.assertNotEqual(self.guard(self.published().replace(PROOF, "")).returncode, 0)

    def test_the_guard_refuses_a_proof_in_a_job_the_deciding_job_does_not_need(self):
        """Round one's FINDING 2, cured at 49a05019."""
        job = ("\n  image:\n    name: image\n    runs-on: ubuntu-latest\n    timeout-minutes: 20\n"
               "    permissions:\n      contents: read\n    steps:\n" + PROOF)
        moved = self.published().replace(PROOF, "").replace("\n  checks:\n", job + "\n  checks:\n", 1)
        self.assertIn("    needs: [tier, fast, suite, fixed]\n", moved)
        self.assertNotEqual(self.guard(moved).returncode, 0,
                            "the guard passed a workflow in which a failing image proof no longer fails `checks`")

    def test_the_guard_refuses_a_verdict_step_that_continues_on_error(self):
        """Round two's FINDING 2, cured at 155bec6b."""
        continued = self.published().replace(VERDICT, VERDICT + "        continue-on-error: true\n", 1)
        self.assertNotEqual(self.guard(continued).returncode, 0,
                            "the guard passed a `checks` job that concludes success when its verdict exits 1")


if __name__ == "__main__":
    unittest.main()
