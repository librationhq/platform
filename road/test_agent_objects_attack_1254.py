#!/usr/bin/env python3
"""road/test_agent_objects_attack_1254.py: the attacker's witness on pull request 1254 (road/agent_objects.py and
road/check-fast's first line, "object inventory"). Every repository here is made in a temporary folder from public
fictional text; nothing is fetched.     python3 road/test_agent_objects_attack_1254.py"""
import contextlib, importlib.machinery, importlib.util, io, os, shutil, subprocess, sys, tempfile, unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_loader = importlib.machinery.SourceFileLoader("check_fast_attack_1254", os.path.join(HERE, "check-fast"))
fast = importlib.util.module_from_spec(importlib.util.spec_from_loader("check_fast_attack_1254", _loader))
_loader.exec_module(fast)

FICTIONAL = {"GIT_AUTHOR_NAME": "Fixture", "GIT_AUTHOR_EMAIL": "fixture@example.edu",
             "GIT_COMMITTER_NAME": "Fixture", "GIT_COMMITTER_EMAIL": "fixture@example.edu"}


class AStrangersCloneOwnedByAnotherAccount(unittest.TestCase):
    """A clone that was never provisioned, in a folder owned by another account that the caller's global Git
    configuration trusts (`safe.directory`): a container, a shared checkout. Git's own switch
    GIT_TEST_ASSUME_DIFFERENT_OWNER stands in for the other owner, set by a `git` placed first on PATH, so the
    repository's owner is the only thing that differs. check-fast's own Git calls read the clone; the new first
    line runs Git with the global configuration replaced by /dev/null, Git refuses the folder, the line says FAIL,
    and check-fast stops before any other check."""

    def setUp(self):
        real = shutil.which("git")
        if real is None:
            self.skipTest("no git on PATH")
        self.dir = tempfile.mkdtemp(prefix="attack-1254-")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        self.repo = os.path.join(self.dir, "strangers-clone")
        os.mkdir(self.repo)
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(FICTIONAL, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        with open(os.path.join(self.repo, "guide.txt"), "w", encoding="utf-8") as fh:
            fh.write("a public fictional guide\n")
        for args in (["init", "-q", "--template=", "-b", "main"], ["add", "guide.txt"],
                     ["-c", "commit.gpgsign=false", "commit", "-q", "-m", "fictional"]):
            subprocess.run(["git", "-C", self.repo, *args], env=env, check=True, capture_output=True)
        self.shim = os.path.join(self.dir, "other-owner")
        os.mkdir(self.shim)
        with open(os.path.join(self.shim, "git"), "w", encoding="utf-8") as fh:
            fh.write(f'#!/bin/sh\nGIT_TEST_ASSUME_DIFFERENT_OWNER=1 exec "{real}" "$@"\n')
        os.chmod(os.path.join(self.shim, "git"), 0o755)
        self.trusting = os.path.join(self.dir, "trusting.gitconfig")
        with open(self.trusting, "w", encoding="utf-8") as fh:
            fh.write("[safe]\n\tdirectory = *\n")
        self.env = {"PATH": self.shim + os.pathsep + os.environ.get("PATH", ""), "GIT_CONFIG_GLOBAL": self.trusting}
        # The stand-in is real: without the trusting configuration Git refuses this folder, with it Git reads it.
        with patch.dict(os.environ, dict(self.env, GIT_CONFIG_GLOBAL=os.devnull)):
            if fast._git(self.repo, "rev-parse", "--verify", "HEAD").returncode == 0:
                self.skipTest("this git has no ownership check to stand in for another owner")

    @unittest.expectedFailure
    def test_an_unprovisioned_clone_git_trusts_is_a_note_and_check_fast_goes_on(self):
        """EXPECTED_FAILURE: check-fast runs on a checkout owned by another account, trusted by safe.directory in the caller's global or system Git configuration (a container or a shared checkout); neither the agents' machine nor the hosted fast job runs that way today.
        EXPECTED_FAILURE_PATH: road/agent_objects.py
        EXPECTED_FAILURE_PATH: road/check-fast
        """
        with patch.dict(os.environ, self.env):
            self.assertEqual(fast._git(self.repo, "rev-parse", "--verify", "HEAD").returncode, 0)  # check-fast's own Git
            out = io.StringIO()
            with patch.object(fast, "change", side_effect=RuntimeError("stop after the first line")), \
                    contextlib.redirect_stdout(out):
                fast.main(["--tree", self.repo])
        first = out.getvalue().splitlines()[0]
        self.assertIn("object inventory", first)
        self.assertTrue(first.startswith("note"), first)  # today: "FAIL ... object wall refused the operation"


if __name__ == "__main__":
    unittest.main()
