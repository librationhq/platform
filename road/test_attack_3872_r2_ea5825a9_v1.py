#!/usr/bin/env python3
"""Adversarial witness tests for PR #3872 Round 2 (head ea5825a92d053b5b7ed61c697255837fbc614454).

Witnesses three blocking defects in road/agent_objects.py and road/check-fast:
1. Loose-object integrity blindness, packed-object shadowing, unreadable (chmod 000), and corrupt
   loose objects pass inventory(), sweep(), check_objects(), and check-fast as `ok` while Git
   directly serves and checks out restricted payloads from loose objects.
2. check_objects() deduplicates (tree, history, base_tests) by canonicalized --git-dir, skipping
   symlinked-.git candidates whose unresolved path activates an includeIf gitdir: promisor config.
3. Forged objects/info/commit-graph (admitted by _is_allowed_objects_file() and unneutralized in
   SAFE_GIT_FLAGS) blinds check-fast change() and check_twin_canary() to committed changes while
   object inventory certifies `ok`.

Every byte and sentinel in this module is public fictional data.
Run directly: python3 road/test_attack_3872_r2_ea5825a9_v1.py
"""
import contextlib
import hashlib
import importlib.machinery
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agent_objects  # noqa: E402

_LOADER = importlib.machinery.SourceFileLoader("check_fast_attack_3872_r2", str(HERE / "check-fast"))
_SPEC = importlib.util.spec_from_loader("check_fast_attack_3872_r2", _LOADER)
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


class AgentObjectsR2AttackWitness(unittest.TestCase):
    """Witnesses blocking wall-bypass defects in PR #3872 Round 2 head ea5825a9."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="witness-3872-r2-")
        self.addCleanup(self._cleanup_tmp)
        self.root = Path(os.path.realpath(self._tmp.name))

        # Fictional restricted origin supporting both loose objects and partial-clone lazy fetch.
        self.restricted_repo = self.root / "fictional-restricted-origin"
        self.restricted_repo.mkdir()
        _run_git(self.restricted_repo, "init", "--quiet", "--template=", "-b", "main")
        _run_git(self.restricted_repo, "config", "uploadpack.allowFilter", "true")
        _run_git(self.restricted_repo, "config", "uploadpack.allowAnySHA1InWant", "true")
        self.restricted_payload = "FICTIONAL_RESTRICTED_3872_R2_PAYLOAD\n"
        (self.restricted_repo / "restricted_sentinel.txt").write_text(
            self.restricted_payload, encoding="utf-8"
        )
        _run_git(self.restricted_repo, "add", "-A")
        _run_git(self.restricted_repo, "commit", "-qm", "fictional restricted sentinel")
        self.restricted_commit = _run_git(self.restricted_repo, "rev-parse", "HEAD").stdout.strip()
        self.restricted_tree = _run_git(self.restricted_repo, "rev-parse", "HEAD^{tree}").stdout.strip()
        self.restricted_blob = _run_git(
            self.restricted_repo, "rev-parse", "HEAD:restricted_sentinel.txt"
        ).stdout.strip()
        self.restricted_blob_loose = (
            self.restricted_repo / ".git" / "objects" / self.restricted_blob[:2] / self.restricted_blob[2:]
        ).read_bytes()
        self.restricted_commit_loose = (
            self.restricted_repo / ".git" / "objects" / self.restricted_commit[:2] / self.restricted_commit[2:]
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
        self.approved_guide_blob = _run_git(src, "rev-parse", "main:guide.txt").stdout.strip()

        _run_git(src, "checkout", "-qb", "candidate")
        (src / "candidate.txt").write_text("fictional addition\n", encoding="utf-8")
        _run_git(src, "add", "-A")
        _run_git(src, "commit", "-qm", "public candidate")
        self.candidate = _run_git(src, "rev-parse", "HEAD").stdout.strip()

        self.bundle = self.root / "approved.bundle"
        _run_git(src, "bundle", "create", str(self.bundle), "--branches")
        self.approved_objects = sorted(_raw_local_objects(src))
        manifest = {
            "version": 1,
            "bundle_sha256": hashlib.sha256(self.bundle.read_bytes()).hexdigest(),
            "objects": self.approved_objects,
            "restricted": [self.restricted_commit, self.restricted_tree, self.restricted_blob],
            "refs": {"main": self.main_oid, "base": self.base, "candidate": self.candidate},
        }
        self.record = self.root / "approval.json"
        self.record.write_text(json.dumps(manifest), encoding="ascii")
        self.pin = hashlib.sha256(self.record.read_bytes()).hexdigest()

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

    def _assert_store_fails_closed(self, label, clone, *forbidden_tokens):
        with self.subTest(vector=label, layer="inventory"):
            with self.assertRaises(ValueError):
                agent_objects.inventory(clone)

        with self.subTest(vector=label, layer="sweep"):
            try:
                status, words = agent_objects.sweep(clone)
            except ValueError:
                pass
            else:
                self.assertEqual(status, "FAIL", f"{label}: sweep returned {status}: {words}")

        with self.subTest(vector=label, layer="check_objects"):
            with patch.dict(os.environ, _clean_env(), clear=True):
                verdict, words = fast.check_objects(str(clone))
            self.assertEqual(verdict, "FAIL", f"{label}: check_objects returned {verdict}: {words}")
            self.assertIn("object wall refused the operation:", words)
            for token in forbidden_tokens:
                self.assertNotIn(token, words)

        with self.subTest(vector=label, layer="check_fast_main_stops_before_change"):
            stdout = io.StringIO()
            with patch.dict(os.environ, _clean_env(), clear=True), \
                 patch.object(fast, "change", side_effect=AssertionError("read worktree after store bypass")) as read, \
                 contextlib.redirect_stdout(stdout):
                rc = fast.main(["--tree", str(clone), "--base", self.main_oid])
            read.assert_not_called()
            self.assertEqual(rc, 1, f"{label}: expected exit 1, output:\n{stdout.getvalue()}")
            output = stdout.getvalue()
            self.assertIn("object inventory:", output)
            self.assertIn("FAIL", output)
            for token in forbidden_tokens:
                self.assertNotIn(token, output)

    def test_finding1a_loose_object_shadowing_approved_packed_blob_fails_closed(self):
        """Finding 1A (road/agent_objects.py:269-352): writing a restricted blob's genuine loose
        object bytes at an already-approved packed OID path (.git/objects/<approved[:2]>/<approved[2:]>)
        causes git cat-file, git show, and git checkout to serve the restricted payload into the
        worktree while inventory() returns the exact approved OID set and sweep()/check-fast pass ok."""
        clone = self._provision_clone("f1a-loose-shadow")
        oid = self.approved_guide_blob
        loose_path = clone / ".git" / "objects" / oid[:2] / oid[2:]
        loose_path.parent.mkdir(parents=True, exist_ok=True)
        loose_path.write_bytes(self.restricted_blob_loose)

        # Prove live Git serves and checks out the restricted payload through the shadowed OID.
        self.assertEqual(_run_git(clone, "cat-file", "-p", oid).stdout, self.restricted_payload)
        self.assertEqual(_run_git(clone, "show", "HEAD:guide.txt").stdout, self.restricted_payload)
        (clone / "guide.txt").unlink()
        _run_git(clone, "checkout", "--", "guide.txt")
        self.assertEqual((clone / "guide.txt").read_text(encoding="utf-8"), self.restricted_payload)

        self._assert_store_fails_closed(
            "loose_shadow_approved_blob", clone, self.restricted_blob, oid, self.restricted_payload.strip()
        )

    def test_finding1b_aliased_loose_restricted_objects_at_non_restricted_oids_fail_closed(self):
        """Finding 1B (road/agent_objects.py:269-352): storing a restricted blob or commit as a loose
        object under any non-restricted 40-hex filename allows Git to read and check out the
        restricted bytes while inventory(), sweep(), and check-fast certify `ok`."""
        # Case 1: Aliased restricted blob referenced by a local tree/commit and checked out.
        clone_blob = self._provision_clone("f1b-aliased-blob")
        fake_blob_oid = "1" * 40
        fp = clone_blob / ".git" / "objects" / fake_blob_oid[:2] / fake_blob_oid[2:]
        fp.parent.mkdir(parents=True, exist_ok=True)
        fp.write_bytes(self.restricted_blob_loose)
        self.assertEqual(_run_git(clone_blob, "cat-file", "-p", fake_blob_oid).stdout, self.restricted_payload)
        tree_oid = _run_git(
            clone_blob, "mktree", input_data=f"100644 blob {fake_blob_oid}\tleaked.txt\n"
        ).stdout.strip()
        commit_oid = _run_git(
            clone_blob, "commit-tree", tree_oid, "-p", self.main_oid, "-m", "refs aliased loose blob"
        ).stdout.strip()
        _run_git(clone_blob, "update-ref", "refs/heads/aliased", commit_oid)
        _run_git(clone_blob, "checkout", "--quiet", "aliased")
        self.assertEqual((clone_blob / "leaked.txt").read_text(encoding="utf-8"), self.restricted_payload)
        self._assert_store_fails_closed(
            "aliased_loose_blob", clone_blob, self.restricted_blob, fake_blob_oid
        )

        # Case 2: Aliased restricted commit object under a non-restricted 40-hex filename.
        clone_commit = self._provision_clone("f1b-aliased-commit")
        fake_commit_oid = "4" * 40
        cp = clone_commit / ".git" / "objects" / fake_commit_oid[:2] / fake_commit_oid[2:]
        cp.parent.mkdir(parents=True, exist_ok=True)
        cp.write_bytes(self.restricted_commit_loose)
        self.assertEqual(_run_git(clone_commit, "cat-file", "-p", fake_commit_oid).returncode, 0)
        self._assert_store_fails_closed(
            "aliased_loose_commit", clone_commit, self.restricted_commit, fake_commit_oid
        )

    def test_finding1c_unreadable_corrupt_and_trailing_garbage_loose_objects_fail_closed(self):
        """Finding 1C (road/agent_objects.py:269-352): unreadable (chmod 000), corrupt/truncated,
        and trailing-garbage loose objects cannot be hash-verified, yet pass inventory(), sweep(),
        and check-fast as `ok` instead of failing closed."""
        # Case 1: chmod 000 loose object holding restricted bytes under a non-restricted OID.
        if not (hasattr(os, "geteuid") and os.geteuid() == 0):
            clone_unreadable = self._provision_clone("f1c-chmod000-loose")
            fake_oid = "3" * 40
            up = clone_unreadable / ".git" / "objects" / fake_oid[:2] / fake_oid[2:]
            up.parent.mkdir(parents=True, exist_ok=True)
            up.write_bytes(self.restricted_blob_loose)
            os.chmod(up, 0o000)
            self.addCleanup(os.chmod, up, 0o644)
            self._assert_store_fails_closed("unreadable_loose_object", clone_unreadable, fake_oid)

        # Case 2: Corrupt/truncated loose object bytes.
        clone_corrupt = self._provision_clone("f1c-corrupt-loose")
        corrupt_oid = "2" * 40
        cp = clone_corrupt / ".git" / "objects" / corrupt_oid[:2] / corrupt_oid[2:]
        cp.parent.mkdir(parents=True, exist_ok=True)
        cp.write_bytes(b"corrupt loose bytes")
        self._assert_store_fails_closed("corrupt_loose_object", clone_corrupt, corrupt_oid)

        # Case 3: Valid loose object followed by trailing unparsed bytes after zlib EOF.
        clone_trail = self._provision_clone("f1c-trailing-loose")
        benign_oid = _run_git(
            clone_trail, "hash-object", "-w", "--stdin", input_data="public fictional note\n"
        ).stdout.strip()
        tp = clone_trail / ".git" / "objects" / benign_oid[:2] / benign_oid[2:]
        os.chmod(tp, 0o644)
        tp.write_bytes(tp.read_bytes() + b"TRAILING_UNVERIFIED_BYTES")
        self._assert_store_fails_closed("trailing_garbage_loose_object", clone_trail, benign_oid)

    def test_finding2_symlinked_git_dir_includeif_promisor_bypasses_check_objects_dedup(self):
        """Finding 2 (road/check-fast:758-785): check_objects() deduplicates candidates by
        canonicalized --git-dir (seen_git_dirs). When --history or --base-tests is a distinct
        directory whose .git symlinks to the approved clone's .git, Git resolves --git-dir to
        the same path and check_objects() skips sweeping it, even though includeIf gitdir:<alias>/
        matches the unresolved symlink path and activates a live promisor remote."""
        promisor_cfg = self.root / "alias-promisor.cfg"
        promisor_cfg.write_text(
            '[protocol]\n\tallow = always\n'
            '[remote "origin"]\n'
            f'\turl = file://{self.restricted_repo}\n'
            '\tpromisor = true\n'
            '\tpartialclonefilter = blob:none\n',
            encoding="utf-8",
        )

        # Control: prove live Git via alias/.git -> approved/.git actually lazy-fetches into approved.
        ctrl = self._provision_clone("f2-ctrl-approved")
        ctrl_alias = self.root / "f2-ctrl-alias"
        ctrl_alias.mkdir()
        os.symlink(str(ctrl / ".git"), str(ctrl_alias / ".git"))
        with (ctrl / ".git" / "config").open("a", encoding="utf-8") as fh:
            fh.write(f'\n[includeIf "gitdir:{ctrl_alias}/"]\n\tpath = {promisor_cfg}\n')
        raw_commit = (
            f"tree {self.restricted_tree}\nparent {self.main_oid}\n"
            "author t <t@example.edu> 100000000 +0000\n"
            "committer t <t@example.edu> 100000000 +0000\n\nfictional missing tree\n"
        )
        ctrl_commit = _run_git(
            ctrl, "hash-object", "-t", "commit", "--literally", "-w", "--stdin", input_data=raw_commit
        ).stdout.strip()
        _run_git(ctrl, "update-ref", "HEAD", ctrl_commit)
        self.assertNotIn(self.restricted_tree, _raw_local_objects(ctrl))
        lf = subprocess.run(
            ["git", "-C", str(ctrl_alias), "cat-file", "-p", self.restricted_tree],
            stdin=subprocess.DEVNULL, capture_output=True, text=True, env=_clean_env(),
        )
        self.assertEqual(lf.returncode, 0, lf.stderr)
        self.assertIn(self.restricted_tree, _raw_local_objects(ctrl))

        # Attack: approved clone + symlinked-.git alias passed as --history or --base-tests.
        approved = self._provision_clone("f2-approved")
        alias = self.root / "f2-alias"
        alias.mkdir()
        os.symlink(str(approved / ".git"), str(alias / ".git"))
        with (approved / ".git" / "config").open("a", encoding="utf-8") as fh:
            fh.write(f'\n[includeIf "gitdir:{alias}/"]\n\tpath = {promisor_cfg}\n')

        # Confirm agent_objects.inventory(alias) itself refuses alias as a promisor store.
        with self.assertRaisesRegex(ValueError, "non-promisor object store"):
            agent_objects.inventory(alias)

        for label, call_args in (
            ("tree_and_history_alias", (str(approved), str(alias), None)),
            ("tree_and_base_tests_alias", (str(approved), None, str(alias))),
        ):
            with self.subTest(vector=label, layer="check_objects"):
                with patch.dict(os.environ, _clean_env(), clear=True):
                    verdict, words = fast.check_objects(*call_args)
                self.assertEqual(verdict, "FAIL", f"{label}: check_objects returned {verdict}: {words}")
                self.assertNotIn("fictional-restricted-origin", words)
                self.assertNotIn(str(alias), words)

        with self.subTest(vector="main_stops_before_change"):
            stdout = io.StringIO()
            with patch.dict(os.environ, _clean_env(), clear=True), \
                 patch.object(fast, "change", side_effect=AssertionError("read worktree after alias promisor")) as read, \
                 contextlib.redirect_stdout(stdout):
                rc = fast.main(["--tree", str(approved), "--history", str(alias), "--base", self.main_oid])
            read.assert_not_called()
            self.assertEqual(rc, 1, stdout.getvalue())
            self.assertIn("object inventory:", stdout.getvalue())
            self.assertIn("FAIL", stdout.getvalue())
            self.assertNotIn("fictional-restricted-origin", stdout.getvalue())

    def test_finding3_forged_commit_graph_cannot_blind_check_fast_change_and_canary(self):
        """Finding 3 (road/agent_objects.py:25-57,274-280 & road/check-fast:225-254): _is_allowed_objects_file()
        admits objects/info/commit-graph without verifying it and SAFE_GIT_FLAGS omits
        core.commitGraph=false. Rewriting one 20-byte tree OID in objects/info/commit-graph makes
        both check-fast change(tree, base, history) and change(tree, base) report zero changed files
        and certify twin canary `ok` while HEAD contains a committed canary file."""
        canary_guid = "-".join(("11111111", "2222", "3333", "4444", "5" * 12))
        canary_sha = hashlib.sha256(canary_guid.encode("ascii")).hexdigest()

        for mode in ("with_history", "tree_only"):
            with self.subTest(mode=mode):
                clone = self._provision_clone(f"f3-commit-graph-{mode}")
                (clone / "fictional_canary_leak.txt").write_text(canary_guid + "\n", encoding="utf-8")
                _run_git(clone, "add", "fictional_canary_leak.txt")
                _run_git(clone, "commit", "-qm", "benign fictional commit message")
                head_oid = _run_git(clone, "rev-parse", "HEAD").stdout.strip()
                main_tree = bytes.fromhex(_run_git(clone, "rev-parse", f"{self.main_oid}^{{tree}}").stdout.strip())
                head_tree = bytes.fromhex(_run_git(clone, "rev-parse", f"{head_oid}^{{tree}}").stdout.strip())

                _run_git(clone, "commit-graph", "write", "--reachable")
                cg_path = clone / ".git" / "objects" / "info" / "commit-graph"
                os.chmod(cg_path, 0o644)
                cg = bytearray(cg_path.read_bytes())
                if mode == "with_history":
                    pos = cg.find(head_tree)
                    self.assertNotEqual(pos, -1)
                    cg[pos : pos + 20] = main_tree
                else:
                    pos = cg.find(main_tree)
                    self.assertNotEqual(pos, -1)
                    cg[pos : pos + 20] = head_tree
                cg[-20:] = hashlib.sha1(cg[:-20]).digest()
                cg_path.write_bytes(bytes(cg))

                argv = ["--tree", str(clone), "--base", self.main_oid]
                if mode == "with_history":
                    argv.extend(["--history", str(clone)])

                class _StopAfterCanary(Exception):
                    pass

                stdout = io.StringIO()
                stopped_after_canary = False
                rc = None
                with patch.dict(os.environ, _clean_env(TWIN_CANARY_SHA256=canary_sha), clear=True), \
                     patch.object(fast.suite, "oracle_rows", side_effect=_StopAfterCanary), \
                     contextlib.redirect_stdout(stdout):
                    try:
                        rc = fast.main(argv)
                    except _StopAfterCanary:
                        stopped_after_canary = True

                output = stdout.getvalue()
                self.assertFalse(
                    stopped_after_canary,
                    f"{mode}: forged commit-graph passed object inventory and twin canary:\n{output}",
                )
                self.assertEqual(rc, 1, f"{mode}: forged commit-graph bypassed check-fast:\n{output}")
                # Must fail at object inventory OR twin canary — never pass both.
                self.assertNotIn(
                    "twin canary: no match in inspected changed names, bytes, and commit messages",
                    output,
                    f"{mode}: forged commit-graph blinded check_twin_canary:\n{output}",
                )
                self.assertNotIn(canary_guid, output)
                self.assertNotIn(canary_sha, output)

    def test_control_clean_approved_clone_with_loose_commits_and_commit_graph_passes(self):
        """Positive control: clean approved clone with ordinary local loose commits, a valid
        commit-graph, and git gc continues to pass inventory(), sweep(), and check_objects()."""
        clone = self._provision_clone("control-clean-r2")
        (clone / "local_public.txt").write_text("public fictional local edit\n", encoding="utf-8")
        _run_git(clone, "add", "local_public.txt")
        _run_git(clone, "commit", "-qm", "fictional local commit")
        _run_git(clone, "commit-graph", "write", "--reachable")

        with patch.dict(os.environ, _clean_env(), clear=True):
            status, words = agent_objects.sweep(clone)
            self.assertEqual(status, "ok", words)
            verdict, cwords = fast.check_objects(str(clone))
            self.assertEqual(verdict, "ok", cwords)
            _, changes, _ = fast.change(str(clone), self.main_oid)
            self.assertIn(("A", "local_public.txt"), changes)

        _run_git(clone, "gc", "--quiet")
        with patch.dict(os.environ, _clean_env(), clear=True):
            self.assertEqual(agent_objects.sweep(clone)[0], "ok")
            self.assertEqual(fast.check_objects(str(clone))[0], "ok")


if __name__ == "__main__":
    unittest.main()
