#!/usr/bin/env python3
"""Adversarial witness tests for PR #1254 Round 7 (head ab5a9683b3bde63ee8145d9aa50a1e35413a99d8).

Every byte and sentinel in this module is public fictional data.
Run directly: python3 road/test_agent_objects_r7_attack.py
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

_LOADER = importlib.machinery.SourceFileLoader("check_fast_r7_attack", str(HERE / "check-fast"))
fast = importlib.util.module_from_spec(importlib.util.spec_from_loader("check_fast_r7_attack", _LOADER))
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


class AgentObjectsR7AttackWitness(unittest.TestCase):
    """Witnesses blocking wall-bypass defects remaining in PR #1254 Round 7 head ab5a9683."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="witness-1254-r7-")
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(os.path.realpath(self._tmp.name))

        # Fictional restricted origin supporting partial-clone lazy fetches.
        self.sec = self.root / "fictional-restricted-origin"
        self.sec.mkdir()
        run_git(self.sec, "init", "--quiet", "--template=", "-b", "main")
        run_git(self.sec, "config", "uploadpack.allowFilter", "true")
        run_git(self.sec, "config", "uploadpack.allowAnySHA1InWant", "true")
        (self.sec / "restricted_sentinel.txt").write_text("FICTIONAL_RESTRICTED_R7_PAYLOAD\n", encoding="utf-8")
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

    def test_finding1_unblocked_git_env_vars_bypass_check_objects_and_fetch_into_approved_clone(self):
        """Finding 1 (road/check-fast:64-97, 418-419): check-fast uses a denylist (GIT_STORE_ENV)
        instead of agent_objects.git()'s GIT_* allowlist. On an unmodified approved offline clone,
        GIT_TEST_FSMONITOR passes check_objects() as `ok` and executes during change()'s Git
        invocation before scan, fetching restricted objects straight into .git/objects/.
        GIT_REFERENCE_BACKEND and GIT_NO_LAZY_FETCH='0' also pass check_objects() and remain
        unstripped in _git_env()."""
        clone = self._provision_clone("f1-approved-fsmonitor")
        self.assertNotIn(self.sec_blob, raw_local_objects(clone))
        self.assertNotIn(self.sec_tree, raw_local_objects(clone))

        # Vector 1A: GIT_TEST_FSMONITOR fetches restricted objects into unmodified approved clone.
        fetch_cmd = (
            f'env -u GIT_TEST_FSMONITOR git -C "{clone}" -c protocol.allow=always '
            f'fetch --quiet "file://{self.sec}" main >/dev/null 2>&1; true'
        )
        with self.subTest(vector="GIT_TEST_FSMONITOR", check="check_objects_and_git_env"):
            with patch.dict(os.environ, clean_env(GIT_TEST_FSMONITOR=fetch_cmd), clear=True):
                verdict, words = fast.check_objects(str(clone))
                env = fast._git_env()
            self.assertEqual(verdict, "FAIL", f"GIT_TEST_FSMONITOR passed check_objects as {verdict}: {words}")
            self.assertNotIn("GIT_TEST_FSMONITOR", env)
            self.assertNotIn("fictional-restricted-origin", words)

        stdout = io.StringIO()
        with patch.dict(os.environ, clean_env(GIT_TEST_FSMONITOR=fetch_cmd), clear=True), \
             patch.object(fast, "inspect_names", side_effect=RuntimeError("stop after change")), \
             contextlib.redirect_stdout(stdout):
            rc = fast.main(["--tree", str(clone), "--base", self.main_oid])

        with self.subTest(vector="GIT_TEST_FSMONITOR", check="no_restricted_fetch_during_check_fast"):
            self.assertEqual(rc, 1)
            local_after = raw_local_objects(clone)
            self.assertNotIn(
                self.sec_blob, local_after,
                "check-fast executed GIT_TEST_FSMONITOR and fetched restricted blob into approved clone",
            )
            self.assertNotIn(
                self.sec_tree, local_after,
                "check-fast executed GIT_TEST_FSMONITOR and fetched restricted tree into approved clone",
            )
            obj_lines = [line for line in stdout.getvalue().splitlines() if "object inventory:" in line]
            self.assertTrue(
                obj_lines and obj_lines[0].startswith("FAIL"),
                f"object inventory did not FAIL:\n{stdout.getvalue()}",
            )

        # Vector 1B: GIT_REFERENCE_BACKEND splits ref backend between check_objects() and change().
        clone_clean = self._provision_clone("f1-approved-clean")
        with self.subTest(vector="GIT_REFERENCE_BACKEND"):
            with patch.dict(os.environ, clean_env(GIT_REFERENCE_BACKEND="reftable"), clear=True):
                verdict, words = fast.check_objects(str(clone_clean))
                env = fast._git_env()
            self.assertEqual(verdict, "FAIL", f"GIT_REFERENCE_BACKEND passed check_objects as {verdict}: {words}")
            self.assertNotIn("GIT_REFERENCE_BACKEND", env)

        # Vector 1C: GIT_NO_LAZY_FETCH='0' explicitly enables lazy fetch and must not pass as ok.
        with self.subTest(vector="GIT_NO_LAZY_FETCH=0"):
            with patch.dict(os.environ, clean_env(GIT_NO_LAZY_FETCH="0"), clear=True):
                verdict, words = fast.check_objects(str(clone_clean))
                env = fast._git_env()
            self.assertEqual(verdict, "FAIL", f"GIT_NO_LAZY_FETCH=0 passed check_objects as {verdict}: {words}")
            self.assertNotEqual(env.get("GIT_NO_LAZY_FETCH"), "0")

    def test_finding2_loose_object_and_info_symlinks_bypass_self_contained_store_and_aliasing(self):
        """Finding 2 (road/agent_objects.py:82-116 & road/check-fast:433-445): inventory() only checks
        symlinks on objects, objects/info, objects/pack, and objects/pack/* entries, and check_objects()
        only checks cross-repo overlap across (objects, objects/info, objects/pack). Symlinked loose-object
        fanout dirs (objects/<2hex>), symlinked loose object files (objects/<2hex>/<38hex>), symlinked
        objects/info/* entries, and cross-repo loose fanout symlinks all bypass the self-contained store wall."""
        approved = self._provision_clone("f2-approved")
        objects_dir = approved / ".git" / "objects"

        # Vector 2A: Symlinked loose-object fanout directory (external dir and dangling).
        ext_fanout = self.root / "external-fanout-store"
        ext_fanout.mkdir()
        for label, target in (("external_dir", str(ext_fanout)), ("dangling", "/nonexistent/secret-fanout")):
            fan_link = objects_dir / "ff"
            os.symlink(target, fan_link)
            try:
                with self.subTest(vector=f"fanout_symlink_{label}", check="inventory_refuses"):
                    with self.assertRaisesRegex(ValueError, "self-contained object store"):
                        agent_objects.inventory(approved)
                with self.subTest(vector=f"fanout_symlink_{label}", check="check_objects_refuses"):
                    with patch.dict(os.environ, clean_env(), clear=True):
                        verdict, words = fast.check_objects(str(approved))
                    self.assertEqual(verdict, "FAIL", f"{label}: check_objects returned {verdict}: {words}")
                    self.assertNotIn("secret-fanout", words)
            finally:
                fan_link.unlink()

        # Vector 2B: Symlinked loose-object file inside a real fanout directory (live external + dangling).
        ext_repo = self.root / "external-loose-repo"
        ext_repo.mkdir()
        run_git(ext_repo, "init", "--quiet", "--template=", "-b", "main")
        benign_oid = run_git(
            ext_repo, "hash-object", "-w", "--stdin", input_data="fictional external benign blob\n"
        ).stdout.strip()
        ext_loose = ext_repo / ".git" / "objects" / benign_oid[:2] / benign_oid[2:]
        self.assertTrue(ext_loose.exists())

        for label, fan, leaf, target in (
            ("external_blob", benign_oid[:2], benign_oid[2:], str(ext_loose)),
            ("dangling_blob", "aa", "b" * 38, "/nonexistent/secret-loose-obj"),
        ):
            fan_dir = objects_dir / fan
            created_fan = not fan_dir.exists()
            fan_dir.mkdir(exist_ok=True)
            obj_link = fan_dir / leaf
            os.symlink(target, obj_link)
            try:
                with self.subTest(vector=f"loose_file_symlink_{label}", check="inventory_refuses"):
                    with self.assertRaisesRegex(ValueError, "self-contained object store"):
                        agent_objects.inventory(approved)
                with self.subTest(vector=f"loose_file_symlink_{label}", check="check_objects_refuses"):
                    with patch.dict(os.environ, clean_env(), clear=True):
                        verdict, words = fast.check_objects(str(approved))
                    self.assertEqual(verdict, "FAIL", f"{label}: check_objects returned {verdict}: {words}")
                    self.assertNotIn("secret-loose-obj", words)
            finally:
                obj_link.unlink()
                if created_fan and not any(fan_dir.iterdir()):
                    fan_dir.rmdir()

        # Vector 2C: Symlinked entries inside objects/info/ (e.g. packs, commit-graph).
        info_dir = objects_dir / "info"
        info_dir.mkdir(exist_ok=True)
        for info_name in ("packs", "commit-graph"):
            info_link = info_dir / info_name
            os.symlink("/nonexistent/secret-info-target", info_link)
            try:
                with self.subTest(vector=f"info_symlink_{info_name}", check="inventory_refuses"):
                    with self.assertRaisesRegex(ValueError, "self-contained object store"):
                        agent_objects.inventory(approved)
                with self.subTest(vector=f"info_symlink_{info_name}", check="check_objects_refuses"):
                    with patch.dict(os.environ, clean_env(), clear=True):
                        verdict, words = fast.check_objects(str(approved))
                    self.assertEqual(verdict, "FAIL", f"{info_name}: check_objects returned {verdict}: {words}")
                    self.assertNotIn("secret-info-target", words)
            finally:
                info_link.unlink()

        # Vector 2D: Cross-repo loose-object fanout symlink from unconfigured repo into approved clone.
        (approved / "local_note.txt").write_text("public local edit\n", encoding="utf-8")
        run_git(approved, "add", "local_note.txt")
        run_git(approved, "commit", "-qm", "local loose commit")
        local_head = run_git(approved, "rev-parse", "HEAD").stdout.strip()
        fan_hex = local_head[:2]
        self.assertTrue((objects_dir / fan_hex).is_dir())

        other = self.root / "f2-unconfigured-sibling"
        other.mkdir()
        run_git(other, "init", "--quiet", "--template=", "-b", "main")
        other_fan = other / ".git" / "objects" / fan_hex
        if other_fan.exists():
            shutil.rmtree(other_fan)
        os.symlink(str(objects_dir / fan_hex), str(other_fan))

        for label, args in (
            ("history_fanout_alias", (str(approved), str(other), None)),
            ("base_tests_fanout_alias", (str(approved), None, str(other))),
        ):
            with self.subTest(vector=label):
                with patch.dict(os.environ, clean_env(), clear=True):
                    verdict, words = fast.check_objects(*args)
                self.assertEqual(verdict, "FAIL", f"{label}: check_objects returned {verdict}: {words}")
                self.assertIn("self-contained object store", words)

    def test_finding3_case_variant_symlink_bypasses_cross_repo_store_containment_and_fetches(self):
        """Finding 3 (road/check-fast:400-445): _path_identity() and _paths_overlap() rely on POSIX
        case-sensitive os.path.commonpath(os.path.realpath(...)). On case-insensitive filesystems
        (such as macOS APFS), an unconfigured promisor --history repo whose objects/pack symlinks
        to a subdirectory inside an approved clone's .git/objects/ via different letter case bypasses
        store_by_common overlap detection and lazy-fetches a restricted packfile physically inside
        the approved clone's .git/objects/ tree during check-fast."""
        probe_lo = self.root / "case-probe-dir"
        probe_lo.mkdir()
        probe_hi = self.root / "CASE-PROBE-DIR"
        if not (probe_hi.exists() and os.path.samefile(probe_lo, probe_hi)):
            self.skipTest("filesystem is case-sensitive")

        approved = self._provision_clone("f3-apfs-approved")
        # Perform one ordinary local commit so approved/.git/objects/<2hex> exists naturally.
        (approved / "local.txt").write_text("public local edit\n", encoding="utf-8")
        run_git(approved, "add", "local.txt")
        run_git(approved, "commit", "-qm", "ordinary local work")
        local_head = run_git(approved, "rev-parse", "HEAD").stdout.strip()
        target_subdir = approved / ".git" / "objects" / local_head[:2]
        self.assertTrue(target_subdir.is_dir())
        before_entries = set(p.name for p in target_subdir.iterdir())

        history = self.root / "f3-apfs-promisor-history"
        history.mkdir()
        run_git(history, "init", "--quiet", "--template=", "-b", "main")
        with (history / ".git" / "config").open("a", encoding="utf-8") as fh:
            fh.write("\n" + self.promisor_cfg_text)
        shutil.rmtree(history / ".git" / "objects" / "pack")
        case_variant_target = str(target_subdir).replace("f3-apfs-approved", "F3-APFS-APPROVED")
        self.assertTrue(os.path.samefile(str(target_subdir), case_variant_target))
        os.symlink(case_variant_target, str(history / ".git" / "objects" / "pack"))

        run_git(history, "bundle", "unbundle", str(self.bundle))
        run_git(history, "update-ref", "refs/heads/main", self.main_oid)
        raw_commit = (
            f"tree {self.sec_tree}\nparent {self.main_oid}\n"
            "author t <t@example.edu> 1700000000 +0000\n"
            "committer t <t@example.edu> 1700000000 +0000\n\nfictional missing tree ref\n"
        )
        c_oid = run_git(
            history, "hash-object", "-t", "commit", "--literally", "-w", "--stdin",
            input_data=raw_commit,
        ).stdout.strip()
        run_git(history, "update-ref", "HEAD", c_oid)
        # Snapshot files after unbundle (before check-fast runs); none are promisor packs yet.
        pre_check_entries = set(p.name for p in target_subdir.iterdir())
        self.assertFalse(any(name.endswith(".promisor") for name in pre_check_entries))

        with self.subTest(check="check_objects_refuses_case_variant_containment"):
            with patch.dict(os.environ, clean_env(), clear=True):
                verdict, words = fast.check_objects(str(approved), str(history))
            self.assertEqual(verdict, "FAIL", f"case-variant store overlap returned {verdict}: {words}")
            self.assertIn("self-contained object store", words)

        stdout = io.StringIO()
        with patch.dict(os.environ, clean_env(), clear=True), \
             patch.object(fast, "inspect_names", side_effect=RuntimeError("stop after change")), \
             contextlib.redirect_stdout(stdout):
            rc = fast.main(["--tree", str(approved), "--history", str(history), "--base", self.main_oid])

        with self.subTest(check="no_restricted_pack_written_inside_approved_objects"):
            self.assertEqual(rc, 1)
            new_entries = set(p.name for p in target_subdir.iterdir()) - pre_check_entries
            self.assertEqual(
                new_entries, set(),
                f"check-fast lazy-fetched restricted pack files inside approved/.git/objects/{local_head[:2]}: "
                f"{sorted(new_entries)} (initial={sorted(before_entries)})",
            )
            obj_lines = [line for line in stdout.getvalue().splitlines() if "object inventory:" in line]
            self.assertTrue(
                obj_lines and obj_lines[0].startswith("FAIL"),
                f"object inventory did not FAIL:\n{stdout.getvalue()}",
            )


if __name__ == "__main__":
    unittest.main()
