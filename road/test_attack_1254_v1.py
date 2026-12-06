#!/usr/bin/env python3
"""Failing witness tests for PR #1254 (head 043c45b6): road/check-fast::_is_git_repo() unanchored stderr bypass."""
import contextlib
import hashlib
import importlib.machinery
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agent_objects  # noqa: E402

_LOADER = importlib.machinery.SourceFileLoader("check_fast_attack_1254", str(HERE / "check-fast"))
_SPEC = importlib.util.spec_from_loader("check_fast_attack_1254", _LOADER)
fast = importlib.util.module_from_spec(_SPEC)
_LOADER.exec_module(fast)

BYPASS_SEGMENT = "not a git repository (or any"


def _git(repo, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(
        GIT_AUTHOR_NAME="Fictional Reviewer",
        GIT_AUTHOR_EMAIL="reviewer@example.edu",
        GIT_COMMITTER_NAME="Fictional Reviewer",
        GIT_COMMITTER_EMAIL="reviewer@example.edu",
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_NOSYSTEM="1",
    )
    proc = subprocess.run(["git", "-C", str(repo), *args], env=env, capture_output=True, check=True)
    return proc.stdout.decode("utf-8").strip()


class IsGitRepoSubstringBypassWitness(unittest.TestCase):
    """Witnesses for road/check-fast:376 unanchored `b'not a git repository (or any' in proc.stderr`."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="witness-1254-")
        self.addCleanup(self._cleanup)
        self.root = Path(self.tmp)
        self.exported = self.root / "exported-tree"
        self.exported.mkdir()
        (self.exported / "guide.txt").write_text("published fictional guide\n", encoding="utf-8")

        self.source = self.root / "fictional-source"
        self.source.mkdir()
        _git(self.source, "init", "--quiet", "--template=", "-b", "main")
        (self.source / "guide.txt").write_text("first fictional guide\n", encoding="utf-8")
        _git(self.source, "add", ".")
        _git(self.source, "commit", "-qm", "fictional baseline")
        self.base = _git(self.source, "rev-parse", "HEAD")

        (self.source / "guide.txt").write_text("published fictional guide\n", encoding="utf-8")
        _git(self.source, "add", ".")
        _git(self.source, "commit", "-qm", "public main")
        self.main = _git(self.source, "rev-parse", "HEAD")

        _git(self.source, "checkout", "-qb", "candidate")
        (self.source / "candidate.txt").write_text("fictional addition\n", encoding="utf-8")
        _git(self.source, "add", ".")
        _git(self.source, "commit", "-qm", "public candidate")
        self.candidate = _git(self.source, "rev-parse", "HEAD")

        bundle = self.root / "approved.bundle"
        _git(self.source, "bundle", "create", str(bundle), "--branches")
        objects = _git(self.source, "cat-file", "--batch-all-objects", "--batch-check=%(objectname)").splitlines()
        manifest = {
            "version": 1,
            "bundle_sha256": hashlib.sha256(bundle.read_bytes()).hexdigest(),
            "objects": sorted(objects),
            "restricted": ["a" * 40],
            "refs": {"main": self.main, "base": self.base, "candidate": self.candidate},
        }
        record = self.root / "approval.json"
        record.write_text(json.dumps(manifest), encoding="ascii")
        pin = hashlib.sha256(record.read_bytes()).hexdigest()

        self.clean_clone = self.root / "clean-clone"
        agent_objects.provision(bundle, record, pin, self.clean_clone)

        bad_manifest = dict(manifest, objects=[o for o in objects if o != self.base], restricted=[self.base])
        self.bad_record = self.root / "bad-approval.json"
        self.bad_record.write_text(json.dumps(bad_manifest), encoding="ascii")
        self.bad_pin = hashlib.sha256(self.bad_record.read_bytes()).hexdigest()

    def _cleanup(self):
        for dirpath, dirnames, _ in os.walk(self.tmp):
            for name in dirnames:
                p = os.path.join(dirpath, name)
                if not os.path.islink(p):
                    try:
                        os.chmod(p, 0o755)
                    except OSError:
                        pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_corrupt_bare_repo_include_path_containing_phrase_fails_closed(self):
        """Real Git bare repo with corrupt included config under a path containing the phrase must FAIL closed."""
        bare = self.root / "contaminated-bare.git"
        subprocess.run(["git", "clone", "--quiet", "--bare", str(self.source), str(bare)], check=True)
        shutil.copyfile(self.bad_record, bare / "agent-object-approval.json")
        _git(bare, "config", "--local", "agentObjects.approvalSHA256", self.bad_pin)

        bad_inc_dir = self.root / BYPASS_SEGMENT
        bad_inc_dir.mkdir(parents=True, exist_ok=True)
        bad_inc = bad_inc_dir / "bad.cfg"
        bad_inc.write_text("[corrupt\n", encoding="utf-8")
        with (bare / "config").open("a", encoding="utf-8") as fh:
            fh.write(f"\n[include]\n\tpath = {bad_inc}\n")

        with self.subTest("helper"):
            with self.assertRaisesRegex(ValueError, "local Git operation refused or incomplete"):
                fast._is_git_repo(str(bare))

        with self.subTest("check_objects_mixed_with_clean_tree"):
            verdict, words = fast.check_objects(str(self.clean_clone), str(bare))
            self.assertEqual(verdict, "FAIL", words)
            self.assertIn("local Git operation refused or incomplete", words)

        with self.subTest("main_stops_before_change"):
            stdout = io.StringIO()
            with patch.object(fast, "change", side_effect=AssertionError("read worktree after corrupt bare repo")) as read, \
                    contextlib.redirect_stdout(stdout):
                self.assertEqual(fast.main(["--tree", str(self.exported), "--history", str(bare)]), 1)
            read.assert_not_called()
            self.assertIn("local Git operation refused or incomplete", stdout.getvalue())

    def test_unreadable_repo_under_path_containing_phrase_fails_closed(self):
        """Real Git repo with mode 000 under a path containing the phrase must FAIL closed, not skip."""
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            self.skipTest("chmod 000 does not restrict root")
        holder = self.root / BYPASS_SEGMENT
        holder.mkdir(parents=True, exist_ok=True)
        repo = holder / "contaminated-worktree"
        subprocess.run(["git", "clone", "--quiet", str(self.source), str(repo)], check=True)
        shutil.copyfile(self.bad_record, repo / ".git" / "agent-object-approval.json")
        _git(repo, "config", "--local", "agentObjects.approvalSHA256", self.bad_pin)

        os.chmod(repo, 0o000)
        self.addCleanup(os.chmod, repo, 0o755)

        with self.subTest("helper"):
            with self.assertRaisesRegex(ValueError, "local Git operation refused or incomplete"):
                fast._is_git_repo(str(repo))

        with self.subTest("check_objects_mixed_with_clean_tree"):
            verdict, words = fast.check_objects(str(self.clean_clone), str(repo))
            self.assertEqual(verdict, "FAIL", words)
            self.assertIn("local Git operation refused or incomplete", words)

        with self.subTest("main_stops_before_change"):
            stdout = io.StringIO()
            with patch.object(fast, "change", side_effect=AssertionError("read worktree after unreadable repo")) as read, \
                    contextlib.redirect_stdout(stdout):
                self.assertEqual(fast.main(["--tree", str(self.exported), "--history", str(repo)]), 1)
            read.assert_not_called()
            self.assertIn("local Git operation refused or incomplete", stdout.getvalue())

    def test_dubious_ownership_path_containing_phrase_fails_closed(self):
        """Cross-owner dubious ownership error echoing a path containing the phrase must FAIL closed."""
        stderr = f"fatal: detected dubious ownership in repository at '/tmp/{BYPASS_SEGMENT}/secret-owner-repo'\n".encode()
        fake = subprocess.CompletedProcess(["git"], 128, stdout=b"", stderr=stderr)
        with patch.object(agent_objects, "git", return_value=fake):
            with self.subTest("helper"):
                with self.assertRaisesRegex(ValueError, "local Git operation refused or incomplete"):
                    fast._is_git_repo(str(self.exported))
            with self.subTest("check_objects"):
                verdict, words = fast.check_objects(str(self.exported))
                self.assertEqual(verdict, "FAIL", words)
                self.assertEqual(words, "object wall refused the operation: local Git operation refused or incomplete")
                self.assertNotIn("secret", words)


if __name__ == "__main__":
    unittest.main()
