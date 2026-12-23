#!/usr/bin/env python3
"""Standalone tests for road/agent_objects.py and road/clone-for-agents.

Covers offline approved-bundle provisioning, packfile/index verification,
loose-object integrity and shadowing defenses, commit-graph/graft/encoding/
relative-diff/worktree hardening, promisor and alternates refusal, symlink
isolation, ambient GIT_* stripping, and non-UTF-8 config subsections.

Every byte and sentinel in this module is public fictional data.
Run directly: python3 road/test_agent_objects.py
"""
import hashlib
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
import zlib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agent_objects  # noqa: E402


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
            "user.name=Fictional Author",
            "-c",
            "user.email=author@example.edu",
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


def _forge_v2_idx_omitting_oid(idx_bytes, omit_oid_hex):
    """Build a valid pack-index v2 preserving pack trailer and checksum while omitting one OID."""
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
        raise AssertionError("expected omitted OID to appear exactly once in pack index")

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


class AgentObjectsTests(unittest.TestCase):
    """Standalone unit and adversarial checks for road/agent_objects.py and road/clone-for-agents."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="agent-objects-test-")
        self.addCleanup(self._cleanup_tmp)
        self.root = Path(os.path.realpath(self._tmp.name))

        # Fictional restricted origin with loose and packed representations.
        self.restricted_repo = self.root / "fictional-restricted"
        self.restricted_repo.mkdir()
        _run_git(self.restricted_repo, "init", "--quiet", "--template=", "-b", "main")
        self.restricted_payload = "FICTIONAL_RESTRICTED_SENTINEL_LINE\n"
        (self.restricted_repo / "sentinel.txt").write_text(self.restricted_payload, encoding="utf-8")
        _run_git(self.restricted_repo, "add", "-A")
        _run_git(self.restricted_repo, "commit", "-qm", "fictional restricted commit")
        self.restricted_blob = _run_git(
            self.restricted_repo, "rev-parse", "HEAD:sentinel.txt"
        ).stdout.strip()
        self.restricted_blob_loose = (
            self.restricted_repo / ".git" / "objects" / self.restricted_blob[:2] / self.restricted_blob[2:]
        ).read_bytes()
        _run_git(self.restricted_repo, "repack", "-ad")
        rpack_dir = self.restricted_repo / ".git" / "objects" / "pack"
        self.restricted_idx = sorted(rpack_dir.glob("pack-*.idx"))[0]
        self.restricted_pack = self.restricted_idx.with_suffix(".pack")

        # Fictional approved offline source repository and bundle.
        src = self.root / "fictional-approved"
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
        self.manifest = {
            "version": 1,
            "bundle_sha256": hashlib.sha256(self.bundle.read_bytes()).hexdigest(),
            "objects": self.approved_objects,
            "restricted": [self.restricted_blob],
            "refs": {"main": self.main_oid, "base": self.base, "candidate": self.candidate},
        }
        self.record = self.root / "approval.json"
        self.record.write_text(json.dumps(self.manifest), encoding="ascii")
        self.pin = hashlib.sha256(self.record.read_bytes()).hexdigest()

    def _cleanup_tmp(self):
        for dirpath, dirnames, filenames in os.walk(self._tmp.name):
            for name in filenames:
                path = os.path.join(dirpath, name)
                if not os.path.islink(path):
                    try:
                        os.chmod(path, 0o644)
                    except OSError:
                        pass
            for name in dirnames:
                path = os.path.join(dirpath, name)
                if not os.path.islink(path):
                    try:
                        os.chmod(path, 0o755)
                    except OSError:
                        pass
        self._tmp.cleanup()

    def _provision_clone(self, name):
        dest = self.root / name
        agent_objects.provision(self.bundle, self.record, self.pin, dest)
        return dest

    def _assert_refused(self, clone, pattern=None):
        if pattern is None:
            with self.assertRaises(ValueError):
                agent_objects.inventory(clone)
            with self.assertRaises(ValueError):
                agent_objects.sweep(clone)
        else:
            with self.assertRaisesRegex(ValueError, pattern):
                agent_objects.inventory(clone)
            with self.assertRaisesRegex(ValueError, pattern):
                agent_objects.sweep(clone)

    def test_clone_for_agents_approved_provision_and_clean_gc(self):
        dest = self.root / "cli-clone"
        proc = subprocess.run(
            ["sh", str(HERE / "clone-for-agents"), "--approved", str(self.bundle), str(self.record), self.pin, str(dest)],
            capture_output=True,
            text=True,
            env=_clean_env(),
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(_run_git(dest, "remote").stdout.strip(), "")
        self.assertEqual(_run_git(dest, "rev-parse", "origin/main").stdout.strip(), self.main_oid)
        self.assertEqual(_run_git(dest, "rev-parse", "qualified/base").stdout.strip(), self.base)
        self.assertEqual(_run_git(dest, "rev-parse", "qualified/candidate").stdout.strip(), self.candidate)
        self.assertEqual(_run_git(dest, "config", "--get", "protocol.allow").stdout.strip(), "never")
        self.assertIn(".venv/", (dest / ".git" / "info" / "exclude").read_text(encoding="utf-8").splitlines())

        self.assertEqual(agent_objects.sweep(dest)[0], "ok")
        (dest / "local.txt").write_text("fictional local edit\n", encoding="utf-8")
        _run_git(dest, "add", "local.txt")
        _run_git(dest, "commit", "-qm", "local fictional work")
        _run_git(dest, "gc", "--quiet")
        self.assertEqual(agent_objects.sweep(dest)[0], "ok")

    def test_cli_option_injection_and_invalid_approvals_refused(self):
        opt_proc = subprocess.run(
            ["sh", str(HERE / "clone-for-agents"), "--approved", str(self.bundle), str(self.record), "--pin", str(self.root / "x")],
            capture_output=True,
            text=True,
            env=_clean_env(),
        )
        self.assertNotEqual(opt_proc.returncode, 0)

        bad_record = self.root / "dup.json"
        bad_record.write_text('{"version":1,"version":1}', encoding="ascii")
        bad_pin = hashlib.sha256(bad_record.read_bytes()).hexdigest()
        with self.assertRaisesRegex(ValueError, "duplicate key"):
            agent_objects.approval(bad_record, bad_pin)

        with self.assertRaisesRegex(ValueError, "unverified object approval"):
            agent_objects.provision(self.bundle, self.record, "0" * 64, self.root / "bad-pin")

        overlap = dict(self.manifest, restricted=[self.approved_objects[0]])
        ov_rec = self.root / "overlap.json"
        ov_rec.write_text(json.dumps(overlap), encoding="ascii")
        ov_pin = hashlib.sha256(ov_rec.read_bytes()).hexdigest()
        with self.assertRaisesRegex(ValueError, "overlap"):
            agent_objects.approval(ov_rec, ov_pin)

        missing_ref = dict(self.manifest, objects=[oid for oid in self.approved_objects if oid != self.main_oid])
        mr_rec = self.root / "missing-ref.json"
        mr_rec.write_text(json.dumps(missing_ref), encoding="ascii")
        mr_pin = hashlib.sha256(mr_rec.read_bytes()).hexdigest()
        with self.assertRaisesRegex(ValueError, "absent from the positive inventory"):
            agent_objects.provision(self.bundle, mr_rec, mr_pin, self.root / "missing-ref-dest")

        existing = self.root / "already-exists"
        existing.mkdir()
        with self.assertRaisesRegex(ValueError, "already exists"):
            agent_objects.provision(self.bundle, self.record, self.pin, existing)

    def test_pack_and_index_integrity_defenses(self):
        # Unreadable .idx.
        if not (hasattr(os, "geteuid") and os.geteuid() == 0):
            clone = self._provision_clone("pack-chmod-idx")
            pdir = clone / ".git" / "objects" / "pack"
            shutil.copy2(self.restricted_pack, pdir / self.restricted_pack.name)
            idx_copy = pdir / self.restricted_idx.name
            shutil.copy2(self.restricted_idx, idx_copy)
            self.assertEqual(agent_objects.sweep(clone)[0], "FAIL")
            os.chmod(idx_copy, 0o000)
            try:
                self._assert_refused(clone)
            finally:
                os.chmod(idx_copy, 0o644)

        # Corrupt/truncated .idx.
        clone_corrupt_idx = self._provision_clone("pack-corrupt-idx")
        pdir = clone_corrupt_idx / ".git" / "objects" / "pack"
        shutil.copy2(self.restricted_pack, pdir / self.restricted_pack.name)
        (pdir / self.restricted_idx.name).write_bytes(b"corrupt")
        self._assert_refused(clone_corrupt_idx)

        # Unindexed standalone .pack.
        clone_unindexed = self._provision_clone("pack-unindexed")
        shutil.copy2(self.restricted_pack, clone_unindexed / ".git" / "objects" / "pack" / self.restricted_pack.name)
        self._assert_refused(clone_unindexed, "self-contained object store")

        # Orphan .idx, .rev, .bitmap metadata files.
        clone_orphans = self._provision_clone("pack-orphans")
        pdir = clone_orphans / ".git" / "objects" / "pack"
        orphan_stem = "pack-" + "b" * 40
        for ext in ("idx", "rev", "bitmap"):
            with self.subTest(orphan=ext):
                orphan = pdir / f"{orphan_stem}.{ext}"
                orphan.write_bytes(b"fictional")
                try:
                    self._assert_refused(clone_orphans, "self-contained object store")
                finally:
                    orphan.unlink()

        # Mismatched benign .idx and forged valid v2 .idx omitting restricted OID.
        clone_mis = self._provision_clone("pack-mismatched")
        pdir = clone_mis / ".git" / "objects" / "pack"
        benign_idx = sorted(pdir.glob("pack-*.idx"))[0]
        shutil.copy2(self.restricted_pack, pdir / self.restricted_pack.name)
        shutil.copy2(benign_idx, pdir / self.restricted_idx.name)
        self._assert_refused(clone_mis)

        clone_forged = self._provision_clone("pack-forged-idx")
        pdir = clone_forged / ".git" / "objects" / "pack"
        shutil.copy2(self.restricted_pack, pdir / self.restricted_pack.name)
        forged_idx = _forge_v2_idx_omitting_oid(self.restricted_idx.read_bytes(), self.restricted_blob)
        (pdir / self.restricted_idx.name).write_bytes(forged_idx)
        self._assert_refused(clone_forged)

        # Unreadable and corrupt .pack files.
        clone_pack = self._provision_clone("pack-bad-data")
        pack_file = sorted((clone_pack / ".git" / "objects" / "pack").glob("pack-*.pack"))[0]
        if not (hasattr(os, "geteuid") and os.geteuid() == 0):
            os.chmod(pack_file, 0o000)
            try:
                self._assert_refused(clone_pack)
            finally:
                os.chmod(pack_file, 0o644)
        orig_pack = pack_file.read_bytes()
        try:
            pack_file.write_bytes(b"corrupt pack bytes")
            self._assert_refused(clone_pack)
        finally:
            pack_file.write_bytes(orig_pack)
        self.assertEqual(agent_objects.sweep(clone_pack)[0], "ok")

    def test_loose_object_integrity_shadowing_links_and_commit_graph(self):
        # Shadowing an approved packed blob OID.
        clone_shadow = self._provision_clone("loose-shadow")
        oid = self.approved_guide_blob
        shadow_path = clone_shadow / ".git" / "objects" / oid[:2] / oid[2:]
        shadow_path.parent.mkdir(parents=True, exist_ok=True)
        shadow_path.write_bytes(self.restricted_blob_loose)
        self._assert_refused(clone_shadow)

        # Hardlinked restricted blob at an aliased non-restricted OID.
        clone_alias = self._provision_clone("loose-hardlink-alias")
        src_loose = self.root / "restricted-loose-source"
        src_loose.write_bytes(self.restricted_blob_loose)
        fake_oid = "1" * 40
        alias_path = clone_alias / ".git" / "objects" / fake_oid[:2] / fake_oid[2:]
        alias_path.parent.mkdir(parents=True, exist_ok=True)
        os.link(src_loose, alias_path)
        self._assert_refused(clone_alias)

        # Symlinked loose object.
        clone_sym = self._provision_clone("loose-symlink")
        sym_oid = "2" * 40
        sym_path = clone_sym / ".git" / "objects" / sym_oid[:2] / sym_oid[2:]
        sym_path.parent.mkdir(parents=True, exist_ok=True)
        os.symlink(str(src_loose), str(sym_path))
        self._assert_refused(clone_sym, "self-contained object store")

        # Corrupt, trailing-garbage, non-canonical size, and bad object type.
        clone_bad = self._provision_clone("loose-malformed")
        bad_oid = "3" * 40
        bad_path = clone_bad / ".git" / "objects" / bad_oid[:2] / bad_oid[2:]
        bad_path.parent.mkdir(parents=True, exist_ok=True)
        for label, payload in (
            ("corrupt", b"not zlib"),
            ("trailing", zlib.compress(b"blob 1\x00a") + b"EXTRA"),
            ("leading_zero_size", zlib.compress(b"blob 01\x00a")),
            ("unknown_type", zlib.compress(b"evil 1\x00a")),
        ):
            with self.subTest(case=label):
                bad_path.write_bytes(payload)
                self._assert_refused(clone_bad)
        bad_path.unlink()

        if not (hasattr(os, "geteuid") and os.geteuid() == 0):
            bad_path.write_bytes(zlib.compress(b"blob 1\x00a"))
            os.chmod(bad_path, 0o000)
            try:
                self._assert_refused(clone_bad)
            finally:
                os.chmod(bad_path, 0o644)
                bad_path.unlink()

        # core.commitGraph=false neutralizes a forged objects/info/commit-graph.
        self.assertIn("core.commitGraph=false", agent_objects.SAFE_GIT_FLAGS)
        clone_cg = self._provision_clone("loose-commit-graph")
        (clone_cg / "added.txt").write_text("fictional addition\n", encoding="utf-8")
        _run_git(clone_cg, "add", "added.txt")
        _run_git(clone_cg, "commit", "-qm", "added file")
        head_oid = _run_git(clone_cg, "rev-parse", "HEAD").stdout.strip()
        main_tree = bytes.fromhex(_run_git(clone_cg, "rev-parse", f"{self.main_oid}^{{tree}}").stdout.strip())
        head_tree = bytes.fromhex(_run_git(clone_cg, "rev-parse", f"{head_oid}^{{tree}}").stdout.strip())
        _run_git(clone_cg, "commit-graph", "write", "--reachable")
        cg_path = clone_cg / ".git" / "objects" / "info" / "commit-graph"
        os.chmod(cg_path, 0o644)
        cg = bytearray(cg_path.read_bytes())
        pos = cg.find(head_tree)
        self.assertNotEqual(pos, -1)
        cg[pos : pos + 20] = main_tree
        cg[-20:] = hashlib.sha1(cg[:-20]).digest()
        cg_path.write_bytes(bytes(cg))
        diff = agent_objects.git(clone_cg, "diff", "--name-only", self.main_oid, head_oid).stdout.decode("utf-8")
        self.assertEqual(diff.strip(), "added.txt")

    def test_r3_grafts_encoding_relative_diff_and_worktree_defenses(self):
        # 2A: _git_env() stays clean while agent_objects.git() passes GIT_GRAFT_FILE="".
        with patch.dict(os.environ, {"GIT_GRAFT_FILE": "/fictional/grafts", "GIT_DIR": "/fictional/dir"}):
            clean = agent_objects._git_env()
            self.assertNotIn("GIT_GRAFT_FILE", clean)
            self.assertNotIn("GIT_DIR", clean)

        clone = self._provision_clone("r3-grafts")
        (clone / "new_note.txt").write_text("fictional note\n", encoding="utf-8")
        _run_git(clone, "add", "new_note.txt")
        _run_git(clone, "commit", "-qm", "fictional canary-safe msg")
        head_oid = _run_git(clone, "rev-parse", "HEAD").stdout.strip()

        grafts_path = clone / ".git" / "info" / "grafts"
        grafts_path.parent.mkdir(parents=True, exist_ok=True)

        # Regular file graft: live agent_objects.git() ignores it AND inventory()/sweep() refuse it.
        grafts_path.write_text(f"{head_oid}\n{self.main_oid} {head_oid}\n", encoding="ascii")
        mb = agent_objects.git(clone, "merge-base", self.main_oid, head_oid).stdout.decode("ascii").strip()
        self.assertEqual(mb, self.main_oid)
        seen_envs = []
        real_run = subprocess.run

        def spy_run(cmd, *args, **kwargs):
            seen_envs.append(kwargs.get("env", {}))
            return real_run(cmd, *args, **kwargs)

        with patch.object(agent_objects.subprocess, "run", side_effect=spy_run):
            agent_objects.git(clone, "rev-parse", "HEAD")
        self.assertTrue(seen_envs)
        self.assertEqual(seen_envs[-1].get("GIT_GRAFT_FILE"), "")
        self._assert_refused(clone, "self-contained object store")
        grafts_path.unlink()

        # Symlink graft (including dangling symlink) refused.
        os.symlink(str(self.root / "nonexistent-grafts"), str(grafts_path))
        self._assert_refused(clone, "self-contained object store")
        grafts_path.unlink()

        # Directory graft refused.
        grafts_path.mkdir()
        self._assert_refused(clone, "self-contained object store")
        grafts_path.rmdir()
        self.assertEqual(agent_objects.sweep(clone)[0], "ok")

        # 2B: i18n.logOutputEncoding=UTF-8 pinned in SAFE_GIT_FLAGS and overrides local UTF-16BE.
        self.assertIn("i18n.logOutputEncoding=UTF-8", agent_objects.SAFE_GIT_FLAGS)
        _run_git(clone, "config", "--local", "i18n.logOutputEncoding", "UTF-16BE")
        log_bytes = agent_objects.git(clone, "log", "-1", "--format=%B", head_oid).stdout
        self.assertEqual(log_bytes.decode("utf-8").strip(), "fictional canary-safe msg")

        # 2C: diff.relative=false pinned in SAFE_GIT_FLAGS and overrides local true on subdir.
        self.assertIn("diff.relative=false", agent_objects.SAFE_GIT_FLAGS)
        sub = clone / "sub"
        sub.mkdir()
        _run_git(clone, "config", "--local", "diff.relative", "true")
        rel_diff = agent_objects.git(sub, "diff", "--name-only", self.main_oid, head_oid).stdout.decode("utf-8")
        self.assertEqual(rel_diff.strip(), "new_note.txt")

        # 2D: core.worktree refused by _check_repo_config(), inventory(), and sweep().
        decoy = self.root / "decoy-worktree"
        decoy.mkdir()
        for idx, key in enumerate(("core.worktree", "CORE.WorkTree", "core.sub.worktree")):
            with self.subTest(key=key):
                clone_wt = self._provision_clone(f"r3-wt-{idx}")
                _run_git(clone_wt, "config", "--local", key, str(decoy))
                with self.assertRaisesRegex(ValueError, "self-contained object store"):
                    agent_objects._check_repo_config(clone_wt)
                self._assert_refused(clone_wt, "self-contained object store")

    def test_promisor_alternates_symlinks_env_stripping_and_non_utf8_config(self):
        # Promisor remote and extensions.partialclone refused.
        clone_prom = self._provision_clone("store-promisor")
        _run_git(clone_prom, "config", "--local", "remote.origin.promisor", "true")
        self._assert_refused(clone_prom, "non-promisor object store")

        clone_pc = self._provision_clone("store-partialclone")
        _run_git(clone_pc, "config", "--local", "extensions.partialclone", "origin")
        self._assert_refused(clone_pc, "non-promisor object store")

        # objects/info/alternates refused.
        clone_alt = self._provision_clone("store-alternates")
        (clone_alt / ".git" / "objects" / "info" / "alternates").write_text(
            str(self.restricted_repo / ".git" / "objects") + "\n", encoding="utf-8"
        )
        self._assert_refused(clone_alt, "self-contained object store")

        # Symlinked objects/ directory refused.
        clone_symobj = self._provision_clone("store-symlink-objects")
        obj_dir = clone_symobj / ".git" / "objects"
        real_objs = self.root / "relocated-objects"
        shutil.move(str(obj_dir), str(real_objs))
        os.symlink(str(real_objs), str(obj_dir))
        self._assert_refused(clone_symobj, "self-contained object store")

        # Ambient GIT_* and TWIN_CANARY_SHA256 stripped.
        with patch.dict(
            os.environ,
            {
                "GIT_DIR": "/fictional/git",
                "GIT_OBJECT_DIRECTORY": "/fictional/objects",
                "GIT_ALTERNATE_OBJECT_DIRECTORIES": "/fictional/alt",
                "GIT_CONFIG_GLOBAL": "/fictional/cfg",
                "TWIN_CANARY_SHA256": "f" * 64,
            },
        ):
            env = agent_objects._git_env()
        self.assertNotIn("GIT_DIR", env)
        self.assertNotIn("GIT_OBJECT_DIRECTORY", env)
        self.assertNotIn("GIT_ALTERNATE_OBJECT_DIRECTORIES", env)
        self.assertNotIn("TWIN_CANARY_SHA256", env)
        self.assertEqual(env["GIT_CONFIG_GLOBAL"], os.devnull)
        self.assertEqual(env["GIT_NO_LAZY_FETCH"], "1")

        # Non-UTF-8 config subsection handled cleanly without crashing inventory()/sweep().
        clone_bin = self._provision_clone("store-non-utf8-cfg")
        with (clone_bin / ".git" / "config").open("ab") as fh:
            fh.write(b'[filter "\xffbad"]\n\tclean = false\n')
        self.assertEqual(agent_objects.sweep(clone_bin)[0], "ok")


if __name__ == "__main__":
    unittest.main()
