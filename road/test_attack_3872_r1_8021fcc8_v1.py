#!/usr/bin/env python3
"""Adversarial witness tests for PR #3872 Round 1 (head 8021fcc8f0fb97be1faf91a2f57cf7bce595b16a).

Witnesses fail-open packfile and pack-index inventory blindness in road/agent_objects.py
(_is_allowed_objects_file, _require_self_contained_objects, inventory) and road/check-fast
(check_objects, main). Every byte and sentinel in this module is public fictional data.

Run directly: python3 road/test_attack_3872_r1_8021fcc8_v1.py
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
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agent_objects  # noqa: E402

_LOADER = importlib.machinery.SourceFileLoader("check_fast_attack_3872_r1", str(HERE / "check-fast"))
_SPEC = importlib.util.spec_from_loader("check_fast_attack_3872_r1", _LOADER)
fast = importlib.util.module_from_spec(_SPEC)
_LOADER.exec_module(fast)


def _clean_env(**extra):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(extra)
    return env


def _run_git(repo, *args, check=True):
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
        stdin=subprocess.DEVNULL,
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


def _forge_v2_idx_omitting_oid(idx_bytes, omit_oid_hex):
    """Build a syntactically valid Git pack-index v2 that preserves the exact pack SHA-1
    trailer and valid self-checksum while omitting one object ID."""
    if idx_bytes[:8] != b"\xfftOc\x00\x00\x00\x02":
        raise AssertionError("expected Git pack index v2 header")
    fanout = struct.unpack(">256I", idx_bytes[8 : 8 + 1024])
    count = fanout[255]
    off_oids = 8 + 1024
    off_crcs = off_oids + count * 20
    off_offs = off_crcs + count * 4
    pack_sha = idx_bytes[-40:-20]
    omit_raw = bytes.fromhex(omit_oid_hex)

    kept = []
    for i in range(count):
        oid = idx_bytes[off_oids + i * 20 : off_oids + (i + 1) * 20]
        crc = idx_bytes[off_crcs + i * 4 : off_crcs + (i + 1) * 4]
        ofs = idx_bytes[off_offs + i * 4 : off_offs + (i + 1) * 4]
        if oid != omit_raw:
            kept.append((oid, crc, ofs))
    if len(kept) != count - 1:
        raise AssertionError("expected omitted OID to appear exactly once in source pack index")

    new_fanout = [0] * 256
    for oid, _, _ in kept:
        for bucket in range(oid[0], 256):
            new_fanout[bucket] += 1

    out = bytearray(b"\xfftOc\x00\x00\x00\x02")
    out.extend(struct.pack(">256I", *new_fanout))
    for oid, _, _ in kept:
        out.extend(oid)
    for _, crc, _ in kept:
        out.extend(crc)
    for _, _, ofs in kept:
        out.extend(ofs)
    out.extend(pack_sha)
    out.extend(hashlib.sha1(out).digest())
    return bytes(out)


class PackInventoryBlindnessWitness(unittest.TestCase):
    """Witnesses blocking packfile/pack-index inventory bypasses in PR #3872 head 8021fcc8."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="witness-3872-r1-")
        self.addCleanup(self._cleanup_tmp)
        self.root = Path(os.path.realpath(self._tmp.name))

        # Fictional restricted origin repacked into a genuine packfile + index pair.
        self.restricted_repo = self.root / "fictional-restricted-origin"
        self.restricted_repo.mkdir()
        _run_git(self.restricted_repo, "init", "--quiet", "--template=", "-b", "main")
        (self.restricted_repo / "restricted_sentinel.txt").write_text(
            "FICTIONAL_RESTRICTED_3872_PACK_PAYLOAD\n", encoding="utf-8"
        )
        _run_git(self.restricted_repo, "add", "-A")
        _run_git(self.restricted_repo, "commit", "-qm", "fictional restricted sentinel")
        self.restricted_blob = _run_git(
            self.restricted_repo, "rev-parse", "HEAD:restricted_sentinel.txt"
        ).stdout.strip()
        _run_git(self.restricted_repo, "repack", "-ad")
        pack_dir = self.restricted_repo / ".git" / "objects" / "pack"
        self.restricted_idx = sorted(pack_dir.glob("pack-*.idx"))[0]
        self.restricted_pack = self.restricted_idx.with_suffix(".pack")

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

    def _assert_fails_closed_everywhere(self, label, clone):
        with self.subTest(vector=label, layer="inventory"):
            with self.assertRaises(ValueError):
                agent_objects.inventory(clone)

        with self.subTest(vector=label, layer="sweep"):
            with self.assertRaises(ValueError):
                agent_objects.sweep(clone)

        with self.subTest(vector=label, layer="check_objects"):
            with patch.dict(os.environ, _clean_env(), clear=True):
                verdict, words = fast.check_objects(str(clone))
            self.assertEqual(verdict, "FAIL", f"{label}: check_objects returned {verdict}: {words}")
            self.assertIn("object wall refused the operation:", words)
            self.assertNotIn(self.restricted_blob, words)
            self.assertNotIn(self.restricted_pack.name, words)
            self.assertNotIn(self.restricted_idx.name, words)

        with self.subTest(vector=label, layer="check_fast_main_stops_before_change"):
            stdout = io.StringIO()
            with patch.dict(os.environ, _clean_env(), clear=True), \
                 patch.object(fast, "change", side_effect=AssertionError("read worktree after pack bypass")) as read, \
                 contextlib.redirect_stdout(stdout):
                rc = fast.main(["--tree", str(clone), "--base", self.main_oid])
            read.assert_not_called()
            self.assertEqual(rc, 1, f"{label}: expected exit 1, output:\n{stdout.getvalue()}")
            output = stdout.getvalue()
            self.assertIn("object inventory:", output)
            self.assertIn("FAIL", output)
            self.assertNotIn(self.restricted_blob, output)
            self.assertNotIn(self.restricted_pack.name, output)

    def test_finding1a_unreadable_pack_index_fails_closed(self):
        """Vector 1A: chmod 000 on a real pack-*.idx causes git cat-file --batch-all-objects to
        silently omit the entire packfile (rc=0, empty stderr), certifying `ok` while the
        restricted packfile and index remain in .git/objects/pack/."""
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            self.skipTest("chmod 000 does not restrict root")
        clone = self._provision_clone("f1a-chmod-idx")
        pdir = clone / ".git" / "objects" / "pack"
        shutil.copy2(self.restricted_pack, pdir / self.restricted_pack.name)
        idx_copy = pdir / self.restricted_idx.name
        shutil.copy2(self.restricted_idx, idx_copy)

        # Control: readable restricted pack+idx is detected as FAIL.
        status, words = agent_objects.sweep(clone)
        self.assertEqual(status, "FAIL", words)
        self.assertIn("1 restricted objects present", words)

        os.chmod(idx_copy, 0o000)
        self.addCleanup(os.chmod, idx_copy, 0o644)
        self._assert_fails_closed_everywhere("unreadable_pack_idx", clone)

    def test_finding1b_corrupt_truncated_pack_index_fails_closed(self):
        """Vector 1B: a truncated/corrupt pack-*.idx beside a restricted pack-*.pack makes
        git cat-file --batch-all-objects emit an index error on stderr while still exiting 0;
        inventory() ignores stderr and certifies `ok`."""
        clone = self._provision_clone("f1b-corrupt-idx")
        pdir = clone / ".git" / "objects" / "pack"
        shutil.copy2(self.restricted_pack, pdir / self.restricted_pack.name)
        (pdir / self.restricted_idx.name).write_bytes(b"corrupt")
        self._assert_fails_closed_everywhere("corrupt_pack_idx", clone)

    def test_finding1c_unindexed_packfile_without_idx_fails_closed(self):
        """Vector 1C: _is_allowed_objects_file() admits standalone pack-<40hex>.pack with no
        matching .idx; git cat-file --batch-all-objects skips unindexed packfiles, certifying
        `ok` while a restricted Git packfile resides in .git/objects/pack/."""
        clone = self._provision_clone("f1c-unindexed-pack")
        pdir = clone / ".git" / "objects" / "pack"
        shutil.copy2(self.restricted_pack, pdir / self.restricted_pack.name)
        self._assert_fails_closed_everywhere("unindexed_packfile", clone)

    def test_finding1d_mismatched_and_forged_partial_pack_index_fail_closed(self):
        """Vector 1D: pairing a restricted pack-*.pack with either a mismatched benign .idx
        or a forged valid v2 .idx (matching pack[-20:] and valid SHA-1 self-checksum, omitting
        the restricted OID) bypasses git cat-file --batch-all-objects and certifies `ok`."""
        # Case 1: benign .idx copied under the restricted pack's stem.
        clone_mis = self._provision_clone("f1d-mismatched-idx")
        pdir_mis = clone_mis / ".git" / "objects" / "pack"
        benign_idx = sorted(pdir_mis.glob("pack-*.idx"))[0]
        shutil.copy2(self.restricted_pack, pdir_mis / self.restricted_pack.name)
        shutil.copy2(benign_idx, pdir_mis / self.restricted_idx.name)
        self._assert_fails_closed_everywhere("mismatched_pack_idx", clone_mis)

        # Case 2: forged valid v2 .idx matching restricted_pack[-20:] while omitting restricted_blob.
        clone_forged = self._provision_clone("f1d-forged-partial-idx")
        pdir_forged = clone_forged / ".git" / "objects" / "pack"
        shutil.copy2(self.restricted_pack, pdir_forged / self.restricted_pack.name)
        forged_idx = _forge_v2_idx_omitting_oid(self.restricted_idx.read_bytes(), self.restricted_blob)
        self.assertEqual(forged_idx[-40:-20], self.restricted_pack.read_bytes()[-20:])
        self.assertEqual(hashlib.sha1(forged_idx[:-20]).digest(), forged_idx[-20:])
        (pdir_forged / self.restricted_idx.name).write_bytes(forged_idx)
        self._assert_fails_closed_everywhere("forged_partial_v2_idx", clone_forged)

    def test_control_clean_approved_clone_and_repacked_clone_still_pass(self):
        """Positive control: a clean approved offline clone (both freshly provisioned and after
        ordinary local commit + git gc) continues to pass inventory(), sweep(), and check_objects()."""
        clone = self._provision_clone("control-clean")
        with patch.dict(os.environ, _clean_env(), clear=True):
            self.assertEqual(fast.check_objects(str(clone))[0], "ok")
        (clone / "local_edit.txt").write_text("public fictional local edit\n", encoding="utf-8")
        _run_git(clone, "add", "local_edit.txt")
        _run_git(clone, "commit", "-qm", "fictional local work")
        _run_git(clone, "gc", "--quiet")
        with patch.dict(os.environ, _clean_env(), clear=True):
            status, words = agent_objects.sweep(clone)
            self.assertEqual(status, "ok", words)
            verdict, cwords = fast.check_objects(str(clone))
            self.assertEqual(verdict, "ok", cwords)


if __name__ == "__main__":
    unittest.main()
