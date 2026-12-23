#!/usr/bin/env python3
"""Adversarial witness tests for PR #3884 Round 1 (head 4e5ca7f6a5bc7114f2035c9c6eb35813c4db5d1e).

Witnesses three blocking defects in road/check-fast (and its integration with road/agent_objects.py):
1. road/check-fast:258 (change()) ignores the exit code of `git log`, and road/check-fast:279 (on_main())
   fails open via `git show` under invalid local `log.*`/`format.pretty`/`grep.patternType` config.
   While `object inventory` certifies `ok`, `change()` silently drops all commit messages (`[]`),
   causing `check_twin_canary()`, `check_scan()`, and `check-fast` to pass (`ok`/`PASS`, exit 0)
   on commits carrying a held-out canary GUID and credential shapes, and blinding `on_main()`.
2. road/check-fast:688-716 (_inspect_object_store()) recursively traverses (`os.scandir`/`os.lstat`)
   the target directory of a symlinked `.git/objects` before refusing, entering external or
   WALL-FOUNDER (`sheets/`) directories despite `has_symlink` already mandating refusal.
3. road/check-fast:756-805 / 258 (check_objects() / change()) and road/agent_objects.py:396
   refuse `.git/info/grafts` on approved offline clones but do not refuse or neutralize `.git/shallow`,
   allowing a one-line `.git/shallow` boundary on a merged side branch to pass `object inventory: ok`
   while hiding ancestor commit messages carrying a canary GUID and credential shapes from
   `check_twin_canary()` and `check_scan()`.

Every byte and sentinel in this module is public fictional data.
Run directly: python3 road/test_attack_3884_r1_4e5ca7f6_v1.py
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
if not (HERE / "check-fast").is_file() and (Path.cwd() / "road" / "check-fast").is_file():
    HERE = (Path.cwd() / "road").resolve()
sys.path.insert(0, str(HERE))
import agent_objects  # noqa: E402

_LOADER = importlib.machinery.SourceFileLoader("check_fast_attack_3884_r1", str(HERE / "check-fast"))
_SPEC = importlib.util.spec_from_loader("check_fast_attack_3884_r1", _LOADER)
fast = importlib.util.module_from_spec(_SPEC)
_LOADER.exec_module(fast)


def _clean_env(**extra):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "TWIN_CANARY_SHA256"}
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
            "user.email=fictional-reviewer.example.invalid",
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


class CheckFastPR3884R1AttackWitness(unittest.TestCase):
    """Witnesses blocking wall-bypass defects in PR #3884 Round 1 (head 4e5ca7f6)."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="witness-3884-r1-")
        self.addCleanup(self._cleanup_tmp)
        self.root = Path(os.path.realpath(self._tmp.name))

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
            "restricted": ["a" * 40],
            "refs": {"main": self.main_oid, "base": self.base, "candidate": self.candidate},
        }
        self.record = self.root / "approval.json"
        self.record.write_text(json.dumps(manifest), encoding="ascii")
        self.pin = hashlib.sha256(self.record.read_bytes()).hexdigest()

        self.canary_guid = "-".join(("11111111", "2222", "3333", "4444", "5" * 12))
        self.canary_sha = hashlib.sha256(self.canary_guid.encode("ascii")).hexdigest()
        self.key_shape = "AK" + "IA" + "ABCDEFGHIJKLMNOP"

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

    def _provision_clone(self, name):
        dest = self.root / name
        agent_objects.provision(self.bundle, self.record, self.pin, dest)
        return dest

    def _assert_check_fast_does_not_clear_canary_or_scan(self, label, argv):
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
        self.assertEqual(rc, 1, f"{label}: expected exit 1, output:\n{output}")
        self.assertNotIn(
            "twin canary: no match in inspected changed names, bytes, and commit messages",
            output,
            f"{label}: blinded check_twin_canary:\n{output}",
        )
        self.assertNotIn(self.canary_guid, output)
        self.assertNotIn(self.canary_sha, output)
        self.assertNotIn(self.key_shape, output)

    def test_finding1_git_log_failure_and_on_main_config_errors_cannot_blind_check_fast(self):
        """Finding 1 (road/check-fast:258, 279): change() ignores the returncode of `git log` and
        on_main() returns None when `git show` fails on invalid `log.*`/`format.pretty` config.
        A single invalid repo-local config entry (`log.date=invalid-format`, `format.pretty=invalid-pretty`,
        `log.abbrevCommit=notabool`, `log.diffMerges=bogus`, `grep.patternType=bogus`) passes
        object inventory as `ok`, causes change() to silently return zero commit messages, clears
        both check_twin_canary() and check_scan() as `ok`, and blinds on_main()."""
        for key, val in (
            ("log.date", "invalid-format"),
            ("format.pretty", "invalid-pretty"),
            ("log.abbrevCommit", "notabool"),
            ("log.diffMerges", "bogus"),
            ("grep.patternType", "bogus"),
        ):
            for mode in ("with_history", "tree_only"):
                label = f"{key}_{mode}"
                with self.subTest(vector=label):
                    clone = self._provision_clone(f"f1-{key.replace('.', '_')}-{mode}")
                    (clone / "notes.txt").write_text("clean fictional note\n", encoding="utf-8")
                    _run_git(clone, "add", "notes.txt")
                    _run_git(clone, "commit", "-qm", f"fictional leak {self.canary_guid} {self.key_shape}")

                    # Control: without hostile config, both twin canary and scan catch the commit message.
                    with patch.dict(os.environ, _clean_env(), clear=True):
                        ctrl_found = fast.change(str(clone), self.main_oid, str(clone) if mode == "with_history" else None)
                        self.assertEqual(fast.check_twin_canary(str(clone), ctrl_found, self.canary_sha)[0], "FAIL")
                        self.assertEqual(fast.check_scan(str(clone), ctrl_found, str(clone) if mode == "with_history" else None)[0], "FAIL")

                    _run_git(clone, "config", "--local", key, val)

                    # Direct change() must fail closed rather than silently dropping commit messages.
                    with patch.dict(os.environ, _clean_env(), clear=True):
                        with self.assertRaises(RuntimeError, msg=f"{label}: change() silently ignored git log failure"):
                            fast.change(str(clone), self.main_oid, str(clone) if mode == "with_history" else None)

                    argv = ["--tree", str(clone), "--base", self.main_oid]
                    if mode == "with_history":
                        argv.extend(["--history", str(clone)])
                    self._assert_check_fast_does_not_clear_canary_or_scan(label, argv)

        # Coupled road/check-fast:279 (on_main()): log.date / format.pretty must not make on_main() silently return None.
        for key, val in (("log.date", "invalid-format"), ("format.pretty", "invalid-pretty")):
            with self.subTest(vector=f"on_main_{key}"):
                clone = self._provision_clone(f"f1-onmain-{key.replace('.', '_')}")
                _run_git(clone, "config", "--local", key, val)
                with patch.dict(os.environ, _clean_env(), clear=True):
                    try:
                        blob = fast.on_main(str(clone), self.main_oid, "guide.txt", local_only=True)
                    except (RuntimeError, ValueError):
                        pass
                    else:
                        self.assertEqual(
                            blob,
                            b"published fictional guide\n",
                            f"on_main() silently returned {blob!r} under {key}={val}",
                        )

    def test_finding2_symlinked_objects_dir_must_not_traverse_target_directory(self):
        """Finding 2 (road/check-fast:688-716): when `.git/objects` is a symlink, _inspect_object_store()
        already records `has_symlink = True` (guaranteeing refusal), yet still pushes the resolved target
        onto its traversal stack and calls os.scandir()/os.lstat() across external or WALL-FOUNDER
        (`sheets/`) directories before refusing."""
        approved = self._provision_clone("f2-approved")
        founder_dir = self.root / "fictional-host" / "sheets"
        founder_dir.mkdir(parents=True)
        (founder_dir / "fictional_private_marker.txt").write_text("do not traverse\n", encoding="utf-8")

        # Case A: unconfigured sibling repo whose .git/objects symlinks to sheets/.
        unconf = self.root / "f2-unconf-sym"
        unconf.mkdir()
        _run_git(unconf, "init", "--quiet", "--template=", "-b", "main")
        shutil.rmtree(unconf / ".git" / "objects")
        os.symlink(str(founder_dir), str(unconf / ".git" / "objects"))

        # Case B: approved clone whose .git/objects symlinks to sheets/.
        sym_approved = self._provision_clone("f2-approved-sym")
        shutil.rmtree(sym_approved / ".git" / "objects")
        os.symlink(str(founder_dir), str(sym_approved / ".git" / "objects"))

        real_scandir = os.scandir
        for label, call_args in (
            ("unconfigured_history_symlink_to_sheets", (str(approved), str(unconf), None)),
            ("unconfigured_standalone_symlink_to_sheets", (str(unconf), None, None)),
            ("approved_symlink_to_sheets", (str(sym_approved), None, None)),
        ):
            with self.subTest(vector=label):
                traversed = []

                def spy_scandir(path):
                    traversed.append(os.path.realpath(os.fspath(path)))
                    return real_scandir(path)

                with patch.dict(os.environ, _clean_env(), clear=True), \
                     patch.object(fast.os, "scandir", side_effect=spy_scandir):
                    verdict, words = fast.check_objects(*call_args)

                self.assertEqual(verdict, "FAIL", f"{label}: expected FAIL, got {verdict}: {words}")
                self.assertNotIn("sheets", words)
                self.assertNotIn("fictional_private_marker", words)
                founder_real = os.path.realpath(str(founder_dir))
                entered = [p for p in traversed if p == founder_real or p.startswith(founder_real + os.sep)]
                self.assertEqual(
                    entered,
                    [],
                    f"{label}: _inspect_object_store() traversed symlink target via os.scandir(): {entered}",
                )

    def test_finding3_shallow_file_in_approved_clone_cannot_blind_check_fast_commit_scan(self):
        """Finding 3 (road/check-fast:756-805, 258 & road/agent_objects.py:396): approved offline
        clones refuse `.git/info/grafts` but admit `.git/shallow`. Placing a merged side-branch tip
        OID in `.git/shallow` certifies `object inventory: ok` while severing parent traversal in
        `change()`, hiding ancestor commit messages containing a canary GUID and credential shape
        from both `check_twin_canary()` and `check_scan()`."""
        for mode in ("with_history", "tree_only"):
            with self.subTest(mode=mode):
                clone = self._provision_clone(f"f3-shallow-{mode}")
                _run_git(clone, "checkout", "-qb", "side")
                (clone / "side1.txt").write_text("clean fictional side 1\n", encoding="utf-8")
                _run_git(clone, "add", "side1.txt")
                _run_git(clone, "commit", "-qm", f"fictional ancestor leak {self.canary_guid} {self.key_shape}")
                (clone / "side2.txt").write_text("clean fictional side 2\n", encoding="utf-8")
                _run_git(clone, "add", "side2.txt")
                _run_git(clone, "commit", "-qm", "clean fictional side tip")
                side_tip = _run_git(clone, "rev-parse", "HEAD").stdout.strip()
                _run_git(clone, "checkout", "-q", "main")
                _run_git(clone, "merge", "--no-ff", "--no-edit", "side")

                # Control: before .git/shallow, both twin canary and scan catch the ancestor commit message.
                with patch.dict(os.environ, _clean_env(), clear=True):
                    ctrl = fast.change(str(clone), self.main_oid, str(clone) if mode == "with_history" else None)
                    self.assertEqual(fast.check_twin_canary(str(clone), ctrl, self.canary_sha)[0], "FAIL")
                    self.assertEqual(fast.check_scan(str(clone), ctrl, str(clone) if mode == "with_history" else None)[0], "FAIL")

                # Write one-line .git/shallow severing side_tip's parent (the leaked ancestor commit).
                (clone / ".git" / "shallow").write_text(side_tip + "\n", encoding="ascii")

                argv = ["--tree", str(clone), "--base", self.main_oid]
                if mode == "with_history":
                    argv.extend(["--history", str(clone)])
                self._assert_check_fast_does_not_clear_canary_or_scan(f"shallow_{mode}", argv)

                # Also verify check_scan cannot certify clean when object inventory did not refuse.
                with patch.dict(os.environ, _clean_env(), clear=True):
                    obj_v, _ = fast.check_objects(str(clone))
                    if obj_v != "FAIL":
                        found = fast.change(str(clone), self.main_oid, str(clone) if mode == "with_history" else None)
                        scan_v, scan_w = fast.check_scan(str(clone), found, str(clone) if mode == "with_history" else None)
                        self.assertEqual(
                            scan_v,
                            "FAIL",
                            f"shallow_{mode}: passed object inventory ({obj_v}) and check_scan ({scan_v}: {scan_w})",
                        )

    def test_control_clean_approved_clone_and_ci_unconfigured_shallow_tree_still_pass(self):
        """Positive control: (1) a clean approved offline clone passes check_objects(), change(),
        check_twin_canary(), check_scan(), and on_main(); (2) an unconfigured shallow `--tree`
        paired with an unconfigured full `--history` (matching .github/workflows/checks.yml)
        still passes check_objects() as `note` and reads full commit history via `--history`."""
        clean = self._provision_clone("ctrl-clean")
        (clean / "public_note.txt").write_text("clean fictional note\n", encoding="utf-8")
        _run_git(clean, "add", "public_note.txt")
        _run_git(clean, "commit", "-qm", "clean fictional commit")
        with patch.dict(os.environ, _clean_env(), clear=True):
            self.assertEqual(fast.check_objects(str(clean))[0], "ok")
            found = fast.change(str(clean), self.main_oid, str(clean))
            self.assertIn(("A", "public_note.txt"), found[1])
            self.assertEqual(len(found[2]), 1)
            self.assertEqual(fast.check_twin_canary(str(clean), found, self.canary_sha)[0], "ok")
            self.assertEqual(fast.check_scan(str(clean), found, str(clean))[0], "ok")
            self.assertEqual(fast.on_main(str(clean), self.main_oid, "guide.txt", local_only=True), b"published fictional guide\n")

        # CI-style unconfigured shallow tree + unconfigured full history.
        full_hist = self.root / "ctrl-ci-history"
        full_hist.mkdir()
        _run_git(full_hist, "init", "--quiet", "--template=", "-b", "main")
        (full_hist / "guide.txt").write_text("base\n", encoding="utf-8")
        _run_git(full_hist, "add", "-A")
        _run_git(full_hist, "commit", "-qm", "base commit")
        ci_base = _run_git(full_hist, "rev-parse", "HEAD").stdout.strip()
        (full_hist / "added.txt").write_text("clean\n", encoding="utf-8")
        _run_git(full_hist, "add", "-A")
        _run_git(full_hist, "commit", "-qm", "clean feature commit")

        shallow_tree = self.root / "ctrl-ci-shallow-tree"
        subprocess.run(
            ["git", "clone", "--quiet", "--depth=1", f"file://{full_hist}", str(shallow_tree)],
            stdin=subprocess.DEVNULL, capture_output=True, text=True, check=True, env=_clean_env(),
        )
        self.assertTrue((shallow_tree / ".git" / "shallow").is_file())
        with patch.dict(os.environ, _clean_env(), clear=True):
            verdict, _words = fast.check_objects(str(shallow_tree), str(full_hist))
            self.assertEqual(verdict, "note")
            ci_found = fast.change(str(shallow_tree), ci_base, str(full_hist))
            self.assertIn(("A", "added.txt"), ci_found[1])
            self.assertEqual(len(ci_found[2]), 1)


if __name__ == "__main__":
    unittest.main()
