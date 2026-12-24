#!/usr/bin/env python3
"""Adversarial witness tests for PR #1254 Round 6 (head 1586cde2f29a94768a8c6204f6e0a39ca75d0273).

Every byte and sentinel in this module is public fictional data.
Run directly: python3 road/test_agent_objects_r6_attack.py
"""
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

_LOADER = importlib.machinery.SourceFileLoader("check_fast_r6_attack", str(HERE / "check-fast"))
fast = importlib.util.module_from_spec(importlib.util.spec_from_loader("check_fast_r6_attack", _LOADER))
_LOADER.exec_module(fast)


def clean_env(**extra):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(extra)
    return env


def run_git(repo, *args, env=None, check=True, input_data=None):
    return subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.edu",
         "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *args],
        input=input_data,
        stdin=None if input_data is not None else subprocess.DEVNULL,
        capture_output=True, text=True, check=check, env=clean_env() if env is None else env,
    )


def raw_local_objects(repo):
    proc = subprocess.run(
        ["git", "--no-lazy-fetch", "--no-replace-objects", "-C", str(repo),
         "cat-file", "--batch-all-objects", "--unordered", "--batch-check=%(objectname)"],
        stdin=subprocess.DEVNULL, capture_output=True, text=True, check=True,
        env=clean_env(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                      GIT_ALLOW_PROTOCOL="", GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0"),
    )
    return set(proc.stdout.splitlines())


class AgentObjectsR6AttackWitness(unittest.TestCase):
    """Witnesses blocking wall-bypass defects remaining in PR #1254 head 1586cde2."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="witness-1254-r6-")
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(os.path.realpath(self._tmp.name))

        # Fictional restricted origin supporting partial-clone lazy fetches.
        self.sec = self.root / "fictional-restricted-origin"
        self.sec.mkdir()
        run_git(self.sec, "init", "--quiet", "--template=", "-b", "main")
        run_git(self.sec, "config", "uploadpack.allowFilter", "true")
        run_git(self.sec, "config", "uploadpack.allowAnySHA1InWant", "true")
        (self.sec / "restricted_sentinel.txt").write_text("FICTIONAL_RESTRICTED_PAYLOAD\n", encoding="utf-8")
        run_git(self.sec, "add", "-A")
        run_git(self.sec, "commit", "-qm", "fictional restricted sentinel")
        self.sec_tree = run_git(self.sec, "rev-parse", "HEAD^{tree}").stdout.strip()
        self.sec_blob = run_git(self.sec, "rev-parse", "HEAD:restricted_sentinel.txt").stdout.strip()

        # Fictional approved source bundle + manifest + independent SHA-256 pin.
        src = self.root / "fictional-approved-source"
        src.mkdir()
        run_git(src, "init", "--quiet", "--template=", "-b", "main")
        (src / "guide.txt").write_text("first public guide\n", encoding="utf-8")
        run_git(src, "add", "-A")
        run_git(src, "commit", "-qm", "fictional baseline")
        self.base = run_git(src, "rev-parse", "HEAD").stdout.strip()

        (src / "guide.txt").write_text("published guide\n", encoding="utf-8")
        run_git(src, "add", "-A")
        run_git(src, "commit", "-qm", "public main")
        self.main_oid = run_git(src, "rev-parse", "HEAD").stdout.strip()

        run_git(src, "checkout", "-qb", "candidate")
        (src / "candidate.txt").write_text("fictional addition\n", encoding="utf-8")
        run_git(src, "add", "-A")
        run_git(src, "commit", "-qm", "public candidate")
        self.cand = run_git(src, "rev-parse", "HEAD").stdout.strip()

        self.bundle = self.root / "approved.bundle"
        run_git(src, "bundle", "create", str(self.bundle), "--branches")
        manifest = {
            "version": 1,
            "bundle_sha256": hashlib.sha256(self.bundle.read_bytes()).hexdigest(),
            "objects": sorted(raw_local_objects(src)),
            "restricted": [self.sec_tree, self.sec_blob],
            "refs": {"main": self.main_oid, "base": self.base, "candidate": self.cand},
        }
        self.record = self.root / "approval.json"
        self.record.write_text(json.dumps(manifest), encoding="ascii")
        self.pin = hashlib.sha256(self.record.read_bytes()).hexdigest()

        self.promisor_cfg_text = (
            '[protocol]\n\tallow = always\n'
            '[remote "origin"]\n'
            f'\turl = file://{self.sec}\n'
            '\tpromisor = true\n'
            '\tpartialclonefilter = blob:none\n'
        )

    def _provision_clone(self, name):
        dest = self.root / name
        proc = subprocess.run(
            ["sh", str(HERE / "clone-for-agents"), "--approved",
             str(self.bundle), str(self.record), self.pin, str(dest)],
            stdin=subprocess.DEVNULL, capture_output=True, text=True, env=clean_env(),
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return dest

    def _point_head_to_missing_restricted_tree(self, repo):
        raw_commit = (
            f"tree {self.sec_tree}\nparent {self.main_oid}\n"
            "author t <t@example.edu> 1700000000 +0000\n"
            "committer t <t@example.edu> 1700000000 +0000\n\nfictional missing tree ref\n"
        )
        c_oid = run_git(
            repo, "hash-object", "-t", "commit", "--literally", "-w", "--stdin",
            input_data=raw_commit,
        ).stdout.strip()
        run_git(repo, "update-ref", "HEAD", c_oid)
        return c_oid

    def _assert_check_fast_blocks_without_fetch(self, label, tree, history, store_repo):
        self.assertNotIn(self.sec_tree, raw_local_objects(store_repo))
        with patch.dict(os.environ, clean_env(), clear=True):
            verdict, words = fast.check_objects(str(tree), str(history))
        with self.subTest(vector=label, check="check_objects_fails_closed"):
            self.assertEqual(verdict, "FAIL", f"{label}: check_objects returned {verdict}: {words}")

        stdout = io.StringIO()
        with patch.dict(os.environ, clean_env(), clear=True), \
             patch.object(fast, "inspect_names", side_effect=RuntimeError("stop after change")), \
             contextlib.redirect_stdout(stdout):
            rc = fast.main(["--tree", str(tree), "--history", str(history), "--base", self.main_oid])

        with self.subTest(vector=label, check="no_restricted_fetch_during_check_fast"):
            self.assertEqual(rc, 1, f"{label}: expected exit 1")
            self.assertNotIn(
                self.sec_tree, raw_local_objects(store_repo),
                f"{label}: check-fast lazy-fetched restricted tree into approved object store",
            )
            obj_lines = [line for line in stdout.getvalue().splitlines() if "object inventory:" in line]
            self.assertTrue(
                obj_lines and obj_lines[0].startswith("FAIL"),
                f"{label}: object inventory did not FAIL:\n{stdout.getvalue()}",
            )

    def test_finding1_linked_worktree_config_and_includeif_bypass_check_objects_dedup(self):
        """Finding 1 (road/check-fast:406-417): check_objects() deduplicates (tree, history, base_tests)
        by --git-common-dir (seen_stores), skipping sweep()/inventory() on distinct linked worktrees
        that share common_dir. Because each worktree has its own $GIT_DIR, branch, and effective Git
        config (extensions.worktreeConfig + config.worktree, includeIf onbranch:, or includeIf gitdir:),
        check_objects() returns ok and check-fast immediately lazy-fetches a restricted object into
        the shared approved object store during change()."""
        inc_cfg = self.root / "worktree-promisor.cfg"
        inc_cfg.write_text(self.promisor_cfg_text, encoding="utf-8")

        # Vector 1A: --tree=main_wt (clean), --history=linked_wt with config.worktree promisor.
        main_wt = self._provision_clone("f1a-main")
        run_git(main_wt, "config", "core.repositoryFormatVersion", "1")
        run_git(main_wt, "config", "extensions.worktreeConfig", "true")
        hist_wt = self.root / "f1a-hist"
        run_git(main_wt, "worktree", "add", "--quiet", "--detach", str(hist_wt), "main")
        self._point_head_to_missing_restricted_tree(hist_wt)
        wt_gitdir = Path(run_git(hist_wt, "rev-parse", "--path-format=absolute", "--git-dir").stdout.strip())
        (wt_gitdir / "config.worktree").write_text(self.promisor_cfg_text, encoding="utf-8")
        self._assert_check_fast_blocks_without_fetch("worktreeConfig_history", main_wt, hist_wt, main_wt)

        # Vector 1B: Reverse --tree=linked_wt (clean), --history=main_wt with main config.worktree promisor.
        main_wt = self._provision_clone("f1b-main")
        run_git(main_wt, "config", "core.repositoryFormatVersion", "1")
        run_git(main_wt, "config", "extensions.worktreeConfig", "true")
        tree_wt = self.root / "f1b-linked"
        run_git(main_wt, "worktree", "add", "--quiet", "--detach", str(tree_wt), "main")
        self._point_head_to_missing_restricted_tree(main_wt)
        (main_wt / ".git" / "config.worktree").write_text(self.promisor_cfg_text, encoding="utf-8")
        self._assert_check_fast_blocks_without_fetch("worktreeConfig_reverse", tree_wt, main_wt, main_wt)

        # Vector 1C: Standard linked worktree WITHOUT extensions.worktreeConfig, via includeIf onbranch.
        main_wt = self._provision_clone("f1c-main")
        hist_wt = self.root / "f1c-hist"
        run_git(main_wt, "worktree", "add", "--quiet", str(hist_wt), "qualified/candidate")
        self._point_head_to_missing_restricted_tree(hist_wt)
        with (main_wt / ".git" / "config").open("a", encoding="utf-8") as fh:
            fh.write(f'\n[includeIf "onbranch:qualified/candidate"]\n\tpath = {inc_cfg}\n')
        self._assert_check_fast_blocks_without_fetch("includeIf_onbranch", main_wt, hist_wt, main_wt)

        # Vector 1D: Standard linked worktree WITHOUT extensions.worktreeConfig, via includeIf gitdir.
        main_wt = self._provision_clone("f1d-main")
        hist_wt = self.root / "f1d-hist"
        run_git(main_wt, "worktree", "add", "--quiet", "--detach", str(hist_wt), "main")
        self._point_head_to_missing_restricted_tree(hist_wt)
        with (main_wt / ".git" / "config").open("a", encoding="utf-8") as fh:
            fh.write(f'\n[includeIf "gitdir:**/worktrees/**"]\n\tpath = {inc_cfg}\n')
        self._assert_check_fast_blocks_without_fetch("includeIf_gitdir", main_wt, hist_wt, main_wt)

        # Vector 1E: --base-tests passed as a linked worktree with config.worktree promisor.
        main_wt = self._provision_clone("f1e-main")
        run_git(main_wt, "config", "core.repositoryFormatVersion", "1")
        run_git(main_wt, "config", "extensions.worktreeConfig", "true")
        bt_wt = self.root / "f1e-base-tests"
        run_git(main_wt, "worktree", "add", "--quiet", "--detach", str(bt_wt), "main")
        wt_gitdir = Path(run_git(bt_wt, "rev-parse", "--path-format=absolute", "--git-dir").stdout.strip())
        (wt_gitdir / "config.worktree").write_text(self.promisor_cfg_text, encoding="utf-8")
        with self.subTest(vector="worktreeConfig_base_tests", check="check_objects_fails_closed"):
            with patch.dict(os.environ, clean_env(), clear=True):
                verdict, words = fast.check_objects(str(main_wt), str(main_wt), str(bt_wt))
            self.assertEqual(verdict, "FAIL", f"worktreeConfig_base_tests: check_objects returned {verdict}: {words}")

    def test_finding2_symlinked_objects_dir_bypass_self_contained_store_and_lazy_fetch(self):
        """Finding 2 (road/agent_objects.py:73-79 & road/check-fast:406-417): inventory() checks only
        objects/info/alternates and objects/info/http-alternates without refusing symlinked objects
        directories, and check_objects() deduplicates by common_dir without detecting when an
        unconfigured promisor repo shares the approved clone's real objects/ directory via symlink.
        check-fast proceeds past object inventory and lazy-fetches restricted objects straight into
        the approved clone's object store."""
        # Vector 2A: Approved clone's .git/objects is a symlink to an unconfigured promisor repo's objects/.
        approved = self._provision_clone("f2a-approved")
        other = self.root / "f2a-unconf-promisor"
        other.mkdir()
        run_git(other, "init", "--quiet", "--template=", "-b", "main")
        with (other / ".git" / "config").open("a", encoding="utf-8") as fh:
            fh.write("\n" + self.promisor_cfg_text)
        shutil.rmtree(other / ".git" / "objects")
        shutil.move(str(approved / ".git" / "objects"), str(other / ".git" / "objects"))
        os.symlink(str(other / ".git" / "objects"), str(approved / ".git" / "objects"))
        self._point_head_to_missing_restricted_tree(other)

        with self.subTest(vector="approved_objects_symlink_to_external", check="inventory_refuses_symlink_objects"):
            with self.assertRaises(ValueError):
                agent_objects.inventory(approved)
        self._assert_check_fast_blocks_without_fetch("approved_objects_symlink", approved, other, approved)

        # Vector 2B: Unmodified approved clone + unconfigured promisor --history whose .git/objects
        # symlinks to the approved clone's real .git/objects directory.
        approved2 = self._provision_clone("f2b-approved")
        other2 = self.root / "f2b-unconf-promisor"
        other2.mkdir()
        run_git(other2, "init", "--quiet", "--template=", "-b", "main")
        with (other2 / ".git" / "config").open("a", encoding="utf-8") as fh:
            fh.write("\n" + self.promisor_cfg_text)
        shutil.rmtree(other2 / ".git" / "objects")
        os.symlink(str(approved2 / ".git" / "objects"), str(other2 / ".git" / "objects"))
        self._point_head_to_missing_restricted_tree(other2)

        self._assert_check_fast_blocks_without_fetch("history_objects_symlink", approved2, other2, approved2)

    def test_finding3_case_variant_promisor_pack_marker_fails_closed(self):
        """Finding 3 (road/agent_objects.py:88): inventory() uses case-sensitive
        entry.name.endswith('.promisor'), passing uppercase/mixed-case *.PROMISOR markers in
        objects/pack/ that case-insensitive filesystems (macOS APFS) and Git's file_exists()
        resolve identically to *.promisor."""
        clone = self._provision_clone("f3-case-promisor")
        pack_dir = clone / ".git" / "objects" / "pack"
        pack_dir.mkdir(parents=True, exist_ok=True)

        for name, is_symlink in (
            ("pack-fictional.PROMISOR", False),
            ("pack-fictional.Promisor", False),
            ("pack-link.PROMISOR", True),
        ):
            marker = pack_dir / name
            if is_symlink:
                os.symlink("/nonexistent/secret-promisor-target", marker)
            else:
                marker.write_text("", encoding="ascii")
            try:
                with self.subTest(marker=name, check="inventory_refuses_case_variant"):
                    with self.assertRaisesRegex(ValueError, "non-promisor object store"):
                        agent_objects.inventory(clone)
                with self.subTest(marker=name, check="check_objects_refuses_case_variant"):
                    with patch.dict(os.environ, clean_env(), clear=True):
                        verdict, words = fast.check_objects(str(clone))
                    self.assertEqual(verdict, "FAIL", f"{name}: check_objects returned {verdict}: {words}")
                    self.assertNotIn("secret-promisor-target", words)
            finally:
                if os.path.lexists(marker):
                    marker.unlink()


if __name__ == "__main__":
    unittest.main()
