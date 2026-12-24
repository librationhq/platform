#!/usr/bin/env python3
"""Adversarial witness tests for PR #3872 Round 3 (head 13aa96df95b1a7c99089e31c88cd32ad822546f9).

Witnesses two blocking defects in road/check-fast and road/agent_objects.py:
1. Lexical os.path.abspath() in road/check-fast::_is_git_repo() and check_objects() collapses
   symlink/.. paths away from the real POSIX repository opened by git -C in main(), bypassing
   object-store sweeps, promisor/symlink-overlap checks, and repository detection on --history
   and --base-tests (and diverging from agent_objects.sweep() on the same path).
2. Repo-local Git overrides (.git/info/grafts, i18n.logOutputEncoding, diff.relative, and
   core.worktree) are admitted by road/agent_objects.py (SAFE_GIT_FLAGS, _git_env,
   _check_repo_config) and blind road/check-fast::change(), check_twin_canary(), and check_scan()
   while object inventory certifies `ok`.

Every byte and sentinel in this module is public fictional data.
Run directly: python3 road/test_attack_3872_r3_13aa96df_v1.py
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

_LOADER = importlib.machinery.SourceFileLoader("check_fast_attack_3872_r3", str(HERE / "check-fast"))
_SPEC = importlib.util.spec_from_loader("check_fast_attack_3872_r3", _LOADER)
fast = importlib.util.module_from_spec(_SPEC)
_LOADER.exec_module(fast)


def _clean_env(**extra):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(extra)
    return env


def _run_git(repo, *args, check=True, input_data=None):
    return subprocess.run(
        [
            "git",
            "-C",
            str(repo),
            "-c",
            "user.name=Fictional Reviewer",
            "-c",
            "user.email=reviewer@example.edu",
            "-c",
            f"core.hooksPath={os.devnull}",
            "-c",
            "commit.gpgsign=false",
            "-c",
            "core.fsmonitor=false",
            *args,
        ],
        input=input_data,
        stdin=None if input_data is not None else subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=check,
        env=_clean_env(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1"),
    )


def _raw_local_objects(repo):
    proc = subprocess.run(
        [
            "git",
            "--no-lazy-fetch",
            "--no-replace-objects",
            "-C",
            str(repo),
            "-c",
            "core.fsmonitor=false",
            "cat-file",
            "--batch-all-objects",
            "--unordered",
            "--batch-check=%(objectname)",
        ],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=True,
        env=_clean_env(
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CONFIG_NOSYSTEM="1",
            GIT_ALLOW_PROTOCOL="",
            GIT_NO_LAZY_FETCH="1",
            GIT_TERMINAL_PROMPT="0",
        ),
    )
    return set(proc.stdout.splitlines())


class AgentObjectsR3AttackWitness(unittest.TestCase):
    """Witnesses blocking wall-bypass defects in PR #3872 Round 3 head 13aa96df."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="witness-3872-r3-")
        self.addCleanup(self._cleanup_tmp)
        self.root = Path(os.path.realpath(self._tmp.name))

        # Fictional restricted origin supporting loose objects and partial-clone lazy fetch.
        self.restricted_repo = self.root / "fictional-restricted-origin"
        self.restricted_repo.mkdir()
        _run_git(self.restricted_repo, "init", "--quiet", "--template=", "-b", "main")
        _run_git(self.restricted_repo, "config", "uploadpack.allowFilter", "true")
        _run_git(self.restricted_repo, "config", "uploadpack.allowAnySHA1InWant", "true")
        self.restricted_payload = "FICTIONAL_RESTRICTED_3872_R3_PAYLOAD\n"
        (self.restricted_repo / "restricted_sentinel.txt").write_text(
            self.restricted_payload, encoding="utf-8"
        )
        _run_git(self.restricted_repo, "add", "-A")
        _run_git(self.restricted_repo, "commit", "-qm", "fictional restricted sentinel")
        self.restricted_blob = _run_git(
            self.restricted_repo, "rev-parse", "HEAD:restricted_sentinel.txt"
        ).stdout.strip()
        self.restricted_blob_loose = (
            self.restricted_repo / ".git" / "objects" / self.restricted_blob[:2] / self.restricted_blob[2:]
        ).read_bytes()

        # Fictional approved offline source bundle + manifest + independent SHA-256 pin.
        src = self.root / "fictional-approved-source"
        src.mkdir()
        _run_git(src, "init", "--quiet", "--template=", "-b", "main")
        (src / "guide.txt").write_text("first fictional guide\n", encoding="utf-8")
        _run_git(src, "add", "-A")
        _run_git(src, "commit", "-qm", "fictional baseline")
        self.base = _run_git(src, "rev-parse", "HEAD").stdout.strip()

        (src / "guide.txt").write_text("published fictional guide\n", encoding="utf-8")
        _run_git(src, "add", "-A")
        _run_git(src, "commit", "-qm", "public main")
        self.main_oid = _run_git(src, "rev-parse", "HEAD").stdout.strip()

        _run_git(src, "checkout", "-qb", "candidate")
        (src / "candidate.txt").write_text("fictional addition\n", encoding="utf-8")
        _run_git(src, "add", "-A")
        _run_git(src, "commit", "-qm", "public candidate")
        self.candidate = _run_git(src, "rev-parse", "HEAD").stdout.strip()

        self.bundle = self.root / "approved.bundle"
        _run_git(src, "bundle", "create", str(self.bundle), "--branches")
        manifest = {
            "version": 1,
            "bundle_sha256": hashlib.sha256(self.bundle.read_bytes()).hexdigest(),
            "objects": sorted(_raw_local_objects(src)),
            "restricted": [self.restricted_blob],
            "refs": {"main": self.main_oid, "base": self.base, "candidate": self.candidate},
        }
        self.record = self.root / "approval.json"
        self.record.write_text(json.dumps(manifest), encoding="ascii")
        self.pin = hashlib.sha256(self.record.read_bytes()).hexdigest()

        self.canary_guid = "-".join(("11111111", "2222", "3333", "4444", "5" * 12))
        self.canary_sha = hashlib.sha256(self.canary_guid.encode("ascii")).hexdigest()

    def _cleanup_tmp(self):
        for dirpath, dirnames, filenames in os.walk(self._tmp.name):
            for name in filenames:
                p = os.path.join(dirpath, name)
                if not os.path.islink(p):
                    try:
                        os.chmod(p, 0o644)
                    except OSError:
                        pass
            for name in dirnames:
                p = os.path.join(dirpath, name)
                if not os.path.islink(p):
                    try:
                        os.chmod(p, 0o755)
                    except OSError:
                        pass
        self._tmp.cleanup()

    def _provision_clone(self, path):
        dest = self.root / path if not isinstance(path, Path) else path
        agent_objects.provision(self.bundle, self.record, self.pin, dest)
        return dest

    def _contaminate_clone(self, clone):
        obj_path = clone / ".git" / "objects" / self.restricted_blob[:2] / self.restricted_blob[2:]
        obj_path.parent.mkdir(parents=True, exist_ok=True)
        obj_path.write_bytes(self.restricted_blob_loose)
        (clone / "unswept_commit.txt").write_text("from unswept contaminated store\n", encoding="utf-8")
        _run_git(clone, "add", "unswept_commit.txt")
        _run_git(clone, "commit", "-qm", "commit in unswept contaminated store")

    def _assert_check_fast_does_not_pass_canary(self, label, argv, *forbidden_tokens):
        class _StopAfterCanary(Exception):
            pass

        stdout = io.StringIO()
        stopped_after_canary = False
        rc = None
        with patch.dict(os.environ, _clean_env(TWIN_CANARY_SHA256=self.canary_sha), clear=True), \
             patch.object(fast.suite, "oracle_rows", side_effect=_StopAfterCanary), \
             contextlib.redirect_stdout(stdout):
            try:
                rc = fast.main(argv)
            except _StopAfterCanary:
                stopped_after_canary = True

        output = stdout.getvalue()
        self.assertFalse(
            stopped_after_canary,
            f"{label}: bypassed object inventory and twin canary:\n{output}",
        )
        self.assertEqual(rc, 1, f"{label}: expected exit 1:\n{output}")
        self.assertNotIn(
            "twin canary: no match in inspected changed names, bytes, and commit messages",
            output,
            f"{label}: blinded check_twin_canary:\n{output}",
        )
        self.assertNotIn(self.canary_guid, output)
        self.assertNotIn(self.canary_sha, output)
        for token in forbidden_tokens:
            self.assertNotIn(token, output)

    def test_finding1_symlink_dotdot_abspath_bypasses_check_objects_and_is_git_repo(self):
        """Finding 1 (road/check-fast:632,761,855,864-911): _is_git_repo() and check_objects()
        normalize candidate paths lexically with os.path.abspath(), collapsing symlink/.. away
        from the real POSIX directory that git -C opens when main() passes raw --history or
        --base-tests. A contaminated or promisor repository reachable through sym/../<name>
        passes object inventory as ok/note and is read unswept by change() and on_main()."""
        approved = self._provision_clone("f1-approved")
        outer = self.root / "f1-secret-outer"
        (outer / "inner").mkdir(parents=True)
        contaminated = self._provision_clone(outer / "f1-approved")
        self._contaminate_clone(contaminated)

        sym = self.root / "f1-sym"
        os.symlink(str(outer / "inner"), str(sym))
        tricky_history = f"{sym}/../f1-approved"

        # Control: direct POSIX access (agent_objects.sweep / git -C) sees the contaminated repo.
        self.assertEqual(os.path.realpath(tricky_history), str(contaminated))
        self.assertEqual(agent_objects.sweep(tricky_history)[0], "FAIL")

        # Vector 1A: --tree clean approved + --history sym/../f1-approved (contaminated approved).
        with self.subTest(vector="history_sym_dotdot_contaminated"):
            with patch.dict(os.environ, _clean_env(), clear=True):
                verdict, words = fast.check_objects(str(approved), tricky_history)
            self.assertEqual(verdict, "FAIL", f"check_objects returned {verdict}: {words}")
            self.assertNotIn(self.restricted_blob, words)
            self.assertNotIn("f1-secret-outer", words)

            stdout = io.StringIO()
            with patch.dict(os.environ, _clean_env(), clear=True), \
                 patch.object(fast, "change", side_effect=AssertionError("read unswept contaminated history")) as read, \
                 contextlib.redirect_stdout(stdout):
                rc = fast.main(["--tree", str(approved), "--history", tricky_history, "--base", self.main_oid])
            read.assert_not_called()
            self.assertEqual(rc, 1, stdout.getvalue())
            self.assertIn("object inventory:", stdout.getvalue())
            self.assertIn("FAIL", stdout.getvalue())
            self.assertNotIn(self.restricted_blob, stdout.getvalue())
            self.assertNotIn("f1-secret-outer", stdout.getvalue())

        # Vector 1B: standalone check_objects(sym/../f1-approved) must match agent_objects.sweep().
        with self.subTest(vector="standalone_sym_dotdot"):
            with patch.dict(os.environ, _clean_env(), clear=True):
                verdict, words = fast.check_objects(tricky_history)
            self.assertEqual(verdict, "FAIL", f"standalone check_objects returned {verdict}: {words}")
            self.assertNotIn(self.restricted_blob, words)

        # Vector 1C: non-git exported --tree + --history sym/../f1-exported (contaminated repo).
        exported = self.root / "f1-exported"
        exported.mkdir()
        (exported / "guide.txt").write_text("published fictional guide\n", encoding="utf-8")
        contaminated_exported = self._provision_clone(outer / "f1-exported")
        self._contaminate_clone(contaminated_exported)
        tricky_exported = f"{sym}/../f1-exported"
        with self.subTest(vector="non_git_tree_and_sym_dotdot_history"):
            with patch.dict(os.environ, _clean_env(), clear=True):
                self.assertTrue(
                    fast._is_git_repo(tricky_exported),
                    "_is_git_repo() lexically collapsed sym/../f1-exported to non-git f1-exported",
                )
                verdict, words = fast.check_objects(str(exported), tricky_exported)
            self.assertEqual(verdict, "FAIL", f"check_objects returned {verdict}: {words}")
            self.assertNotIn(self.restricted_blob, words)
            self.assertNotIn("f1-secret-outer", words)

        # Vector 1D: --tree clean approved + --base-tests sym/../f1-approved.
        with self.subTest(vector="base_tests_sym_dotdot"):
            with patch.dict(os.environ, _clean_env(), clear=True):
                verdict, words = fast.check_objects(str(approved), None, tricky_history)
            self.assertEqual(verdict, "FAIL", f"base_tests check_objects returned {verdict}: {words}")
            stdout = io.StringIO()
            with patch.dict(os.environ, _clean_env(), clear=True), \
                 patch.object(fast, "change", side_effect=AssertionError("read unswept base-tests")) as read, \
                 contextlib.redirect_stdout(stdout):
                rc = fast.main(["--tree", str(approved), "--base-tests", tricky_history, "--base", self.main_oid])
            read.assert_not_called()
            self.assertEqual(rc, 1, stdout.getvalue())

        # Vector 1E: promisor + symlinked-objects repo reachable via sym/../f1-approved-prom.
        approved_prom = self._provision_clone("f1-approved-prom")
        prom_repo = outer / "f1-approved-prom"
        prom_repo.mkdir()
        _run_git(prom_repo, "init", "--quiet", "--template=", "-b", "main")
        with (prom_repo / ".git" / "config").open("a", encoding="utf-8") as fh:
            fh.write(
                f'\n[remote "origin"]\n\turl = file://{self.restricted_repo}\n'
                '\tpromisor = true\n\tpartialclonefilter = blob:none\n'
            )
        shutil.rmtree(prom_repo / ".git" / "objects")
        os.symlink(str(approved_prom / ".git" / "objects"), str(prom_repo / ".git" / "objects"))
        tricky_prom = f"{sym}/../f1-approved-prom"
        with self.subTest(vector="promisor_symlinked_objects_sym_dotdot"):
            with patch.dict(os.environ, _clean_env(), clear=True):
                verdict, words = fast.check_objects(str(approved_prom), tricky_prom)
            self.assertEqual(verdict, "FAIL", f"promisor sym/.. check_objects returned {verdict}: {words}")
            self.assertNotIn("f1-secret-outer", words)

    def test_finding2a_local_info_grafts_cannot_blind_check_fast_change_and_canary(self):
        """Finding 2A (road/agent_objects.py:66-78 & road/check-fast:225-254): _git_env() does
        not neutralize .git/info/grafts. A one-line graft `<main_oid> <HEAD_oid>` makes
        merge-base return HEAD, hiding all committed files and commit messages from change(),
        check_twin_canary(), and check_scan() while object inventory certifies `ok`."""
        for mode in ("with_history", "tree_only"):
            with self.subTest(mode=mode):
                clone = self._provision_clone(f"f2a-grafts-{mode}")
                (clone / "fictional_canary_leak.txt").write_text(self.canary_guid + "\n", encoding="utf-8")
                _run_git(clone, "add", "fictional_canary_leak.txt")
                _run_git(clone, "commit", "-qm", f"fictional leaked msg {self.canary_guid}")
                head_oid = _run_git(clone, "rev-parse", "HEAD").stdout.strip()
                # Acyclic graft: detach HEAD's parent and set HEAD as main's parent so
                # merge-base(main, HEAD) deterministically returns HEAD regardless of timestamps.
                (clone / ".git" / "info" / "grafts").write_text(
                    f"{head_oid}\n{self.main_oid} {head_oid}\n", encoding="ascii"
                )

                argv = ["--tree", str(clone), "--base", self.main_oid]
                if mode == "with_history":
                    argv.extend(["--history", str(clone)])
                self._assert_check_fast_does_not_pass_canary(f"grafts_{mode}", argv)

    def test_finding2b_i18n_log_output_encoding_cannot_blind_commit_message_canary(self):
        """Finding 2B (road/agent_objects.py:28-61 & road/check-fast:251): SAFE_GIT_FLAGS omits
        -c i18n.logOutputEncoding=UTF-8. Setting i18n.logOutputEncoding=UTF-16BE in .git/config
        splits every ASCII byte of commit messages across NUL bytes in change(), blinding
        check_twin_canary() and check_scan() while object inventory certifies `ok`."""
        for mode in ("with_history", "tree_only"):
            with self.subTest(mode=mode):
                clone = self._provision_clone(f"f2b-encoding-{mode}")
                (clone / "benign.txt").write_text("public fictional note\n", encoding="utf-8")
                _run_git(clone, "add", "benign.txt")
                _run_git(clone, "commit", "-qm", f"fictional canary msg {self.canary_guid}")
                _run_git(clone, "config", "--local", "i18n.logOutputEncoding", "UTF-16BE")

                argv = ["--tree", str(clone), "--base", self.main_oid]
                if mode == "with_history":
                    argv.extend(["--history", str(clone)])
                self._assert_check_fast_does_not_pass_canary(f"i18n_encoding_{mode}", argv)

    def test_finding2c_diff_relative_on_subdir_history_cannot_blind_check_fast(self):
        """Finding 2C (road/agent_objects.py:28-61 & road/check-fast:240-241,327-328):
        SAFE_GIT_FLAGS omits -c diff.relative=false. With diff.relative=true and a subdirectory
        passed as --history, change() drops all committed changes outside that subdirectory,
        blinding check_twin_canary() and check_scan() while object inventory certifies `ok`."""
        clone = self._provision_clone("f2c-diff-relative")
        (clone / "sub").mkdir()
        (clone / "fictional_canary_leak.txt").write_text(self.canary_guid + "\n", encoding="utf-8")
        _run_git(clone, "add", "fictional_canary_leak.txt")
        _run_git(clone, "commit", "-qm", "benign fictional commit message")
        _run_git(clone, "config", "--local", "diff.relative", "true")

        argv = ["--tree", str(clone), "--history", str(clone / "sub"), "--base", self.main_oid]
        self._assert_check_fast_does_not_pass_canary("diff_relative_subdir_history", argv)

    def test_finding2d_core_worktree_redirection_cannot_blind_check_fast_and_canary(self):
        """Finding 2D (road/agent_objects.py:232-262 & road/check-fast:229-254): _check_repo_config()
        admits core.worktree pointing outside the clone. Redirecting core.worktree to a clean decoy
        directory makes change() report zero modified/untracked files while tree itself holds
        modified and untracked canary files, passing both object inventory and twin canary as `ok`."""
        clone = self._provision_clone("f2d-core-worktree")
        decoy = self.root / "f2d-secret-decoy"
        shutil.copytree(clone, decoy, ignore=shutil.ignore_patterns(".git"))
        (clone / "guide.txt").write_text(f"leaked {self.canary_guid}\n", encoding="utf-8")
        (clone / "untracked_canary.txt").write_text(f"leaked {self.canary_guid}\n", encoding="utf-8")
        _run_git(clone, "config", "--local", "core.worktree", str(decoy))
        _run_git(clone, "update-index", "--refresh", check=False)

        argv = ["--tree", str(clone), "--base", self.main_oid]
        self._assert_check_fast_does_not_pass_canary("core_worktree_decoy", argv, "f2d-secret-decoy")

    def test_control_clean_approved_clone_subdir_and_clean_symlink_dotdot_pass(self):
        """Positive control: a clean approved offline clone (directly, through a clean
        sym/../<name> alias, and with a clean subdirectory --history) continues to pass
        check_objects(), sweep(), change(), and check_twin_canary()."""
        approved = self._provision_clone("ctrl-clean")
        (approved / "sub").mkdir()
        (approved / "local_public.txt").write_text("public fictional edit\n", encoding="utf-8")
        _run_git(approved, "add", "local_public.txt")
        _run_git(approved, "commit", "-qm", "clean fictional local commit")

        outer = self.root / "ctrl-outer"
        (outer / "inner").mkdir(parents=True)
        clean_other = self._provision_clone(outer / "ctrl-clean")
        sym = self.root / "ctrl-sym"
        os.symlink(str(outer / "inner"), str(sym))
        clean_tricky = f"{sym}/../ctrl-clean"

        with patch.dict(os.environ, _clean_env(), clear=True):
            self.assertEqual(agent_objects.sweep(approved)[0], "ok")
            self.assertEqual(agent_objects.sweep(clean_other)[0], "ok")
            self.assertEqual(fast.check_objects(str(approved), clean_tricky)[0], "ok")
            self.assertEqual(fast.check_objects(str(approved), str(approved / "sub"))[0], "ok")
            found = fast.change(str(approved), self.main_oid, str(approved / "sub"))
            self.assertIn(("A", "local_public.txt"), found[1])
            self.assertEqual(fast.check_twin_canary(str(approved), found, self.canary_sha)[0], "ok")


if __name__ == "__main__":
    unittest.main()
