#!/usr/bin/env python3
"""Adversarial witness tests for PR #1254 Round 8 (head c6418bd875a4b5559456c9105f07ab4364d9a430).

Every byte and sentinel in this module is public fictional data.
Run directly: python3 road/test_agent_objects_r8_attack.py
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

_LOADER = importlib.machinery.SourceFileLoader("check_fast_r8_attack", str(HERE / "check-fast"))
fast = importlib.util.module_from_spec(importlib.util.spec_from_loader("check_fast_r8_attack", _LOADER))
_LOADER.exec_module(fast)


def clean_env(**extra):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(extra)
    return env


def run_git(repo, *args, env=None, check=True, input_data=None):
    return subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.edu",
         "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false",
         "-c", "core.fsmonitor=false", *args],
        input=input_data,
        stdin=None if input_data is not None else subprocess.DEVNULL,
        capture_output=True, text=True, check=check, env=clean_env() if env is None else env,
    )


def raw_local_objects(repo):
    proc = subprocess.run(
        ["git", "--no-lazy-fetch", "--no-replace-objects", "-C", str(repo),
         "-c", "core.fsmonitor=false",
         "cat-file", "--batch-all-objects", "--unordered", "--batch-check=%(objectname)"],
        stdin=subprocess.DEVNULL, capture_output=True, text=True, check=True,
        env=clean_env(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                      GIT_ALLOW_PROTOCOL="", GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0"),
    )
    return set(proc.stdout.splitlines())


def rewrite_midx_pnam(src_midx, new_pack_names):
    """Rewrite the PNAM chunk of a valid Git multi-pack-index and recompute its SHA-1 trailer."""
    _sig, _ver, _hver, nchunks, _nbases, _npacks = struct.unpack(">4sBBBBI", src_midx[:12])
    chunks = []
    off = 12
    for _ in range(nchunks + 1):
        cid = src_midx[off:off + 4]
        coff = struct.unpack(">Q", src_midx[off + 4:off + 12])[0]
        chunks.append((cid, coff))
        off += 12
    new_pnam = b"".join(name + b"\x00" for name in new_pack_names)
    while len(new_pnam) % 4 != 0:
        new_pnam += b"\x00"
    body = bytearray()
    new_toc = []
    cur_off = 12 + (nchunks + 1) * 12
    for i in range(nchunks):
        cid, coff = chunks[i]
        next_off = chunks[i + 1][1]
        data = src_midx[coff:next_off]
        if cid == b"PNAM":
            data = new_pnam
        new_toc.append((cid, cur_off))
        body.extend(data)
        cur_off += len(data)
    new_toc.append((b"\x00\x00\x00\x00", cur_off))
    out = bytearray(src_midx[:12])
    for cid, coff in new_toc:
        out.extend(cid)
        out.extend(struct.pack(">Q", coff))
    out.extend(body)
    out.extend(hashlib.sha1(out).digest())
    return bytes(out)


class AgentObjectsR8AttackWitness(unittest.TestCase):
    """Witnesses blocking wall-bypass defects remaining in PR #1254 Round 8 head c6418bd8."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="witness-1254-r8-")
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(os.path.realpath(self._tmp.name))

        # Fictional restricted origin supporting partial-clone lazy fetches and packed storage.
        self.sec = self.root / "fictional-restricted-origin"
        self.sec.mkdir()
        run_git(self.sec, "init", "--quiet", "--template=", "-b", "main")
        run_git(self.sec, "config", "uploadpack.allowFilter", "true")
        run_git(self.sec, "config", "uploadpack.allowAnySHA1InWant", "true")
        (self.sec / "restricted_sentinel.txt").write_text("FICTIONAL_RESTRICTED_R8_PAYLOAD\n", encoding="utf-8")
        run_git(self.sec, "add", "-A")
        run_git(self.sec, "commit", "-qm", "fictional restricted sentinel")
        self.sec_tree = run_git(self.sec, "rev-parse", "HEAD^{tree}").stdout.strip()
        self.sec_blob = run_git(self.sec, "rev-parse", "HEAD:restricted_sentinel.txt").stdout.strip()

        # Fictional benign external packed repository (no restricted objects).
        self.benign = self.root / "fictional-benign-external"
        self.benign.mkdir()
        run_git(self.benign, "init", "--quiet", "--template=", "-b", "main")
        (self.benign / "external_public.txt").write_text("fictional benign external content\n", encoding="utf-8")
        run_git(self.benign, "add", "-A")
        run_git(self.benign, "commit", "-qm", "fictional benign external")
        self.benign_blob = run_git(self.benign, "rev-parse", "HEAD:external_public.txt").stdout.strip()
        run_git(self.benign, "repack", "-ad")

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

    def test_finding1_remote_partialclonefilter_bypasses_promisor_check_and_lazy_fetches(self):
        """Finding 1 (road/agent_objects.py:122-126): inventory() checks only
        ^(extensions\\.partialclone|remote\\..*\\.promisor)$, omitting remote.<name>.partialclonefilter.
        In Git, setting remote.<name>.partialclonefilter alone registers an active promisor remote
        and triggers live lazy fetches on missing objects with neither extensions.partialclone,
        remote.<name>.promisor, nor any *.promisor pack present."""
        # Control: prove live Git treats partialclonefilter-only config as an active promisor remote.
        live_probe = self._provision_clone("f1-live-control")
        run_git(live_probe, "config", "--local", "protocol.allow", "always")
        run_git(live_probe, "config", "--local", "remote.origin.url", f"file://{self.sec}")
        run_git(live_probe, "config", "--local", "remote.origin.partialclonefilter", "blob:none")
        self._point_head_to_missing_restricted_tree(live_probe)
        self.assertNotIn(self.sec_tree, raw_local_objects(live_probe))
        lf = subprocess.run(
            ["git", "-C", str(live_probe), "cat-file", "-p", self.sec_tree],
            stdin=subprocess.DEVNULL, capture_output=True, text=True, env=clean_env(),
        )
        self.assertEqual(lf.returncode, 0, lf.stderr)
        self.assertIn(self.sec_tree, raw_local_objects(live_probe))

        # Vector 1A: Approved clone configured with remote.origin.partialclonefilter (no .promisor key/file).
        clone = self._provision_clone("f1a-local-partialclonefilter")
        run_git(clone, "config", "--local", "remote.origin.url", f"file://{self.sec}")
        run_git(clone, "config", "--local", "remote.origin.partialclonefilter", "blob:none")
        with self.subTest(vector="local_config", check="inventory_refuses"):
            with self.assertRaisesRegex(ValueError, "non-promisor object store"):
                agent_objects.inventory(clone)
        with self.subTest(vector="local_config", check="check_objects_refuses"):
            with patch.dict(os.environ, clean_env(), clear=True):
                verdict, words = fast.check_objects(str(clone))
            self.assertEqual(verdict, "FAIL", f"partialclonefilter passed check_objects as {verdict}: {words}")
            self.assertNotIn("fictional-restricted-origin", words)

        # Vector 1B: Linked worktree with extensions.worktreeConfig + config.worktree partialclonefilter.
        main_wt = self._provision_clone("f1b-main-wt")
        run_git(main_wt, "config", "core.repositoryFormatVersion", "1")
        run_git(main_wt, "config", "extensions.worktreeConfig", "true")
        linked_wt = self.root / "f1b-linked-wt"
        run_git(main_wt, "worktree", "add", "--quiet", "--detach", str(linked_wt), "main")
        wt_gitdir = Path(run_git(linked_wt, "rev-parse", "--path-format=absolute", "--git-dir").stdout.strip())
        (wt_gitdir / "config.worktree").write_text(
            f'[remote "origin"]\n\turl = file://{self.sec}\n\tpartialclonefilter = blob:none\n',
            encoding="utf-8",
        )
        with self.subTest(vector="worktree_config", check="check_objects_refuses"):
            with patch.dict(os.environ, clean_env(), clear=True):
                verdict, words = fast.check_objects(str(main_wt), str(linked_wt))
            self.assertEqual(verdict, "FAIL", f"worktree partialclonefilter passed as {verdict}: {words}")
            self.assertNotIn("fictional-restricted-origin", words)

        # Vector 1C: includeIf onbranch setting remote.<name>.partialclonefilter.
        main_inc = self._provision_clone("f1c-main-inc")
        cand_wt = self.root / "f1c-cand-wt"
        run_git(main_inc, "worktree", "add", "--quiet", str(cand_wt), "qualified/candidate")
        inc_cfg = self.root / "f1c-partialfilter.cfg"
        inc_cfg.write_text(
            f'[remote "origin"]\n\turl = file://{self.sec}\n\tpartialclonefilter = blob:none\n',
            encoding="utf-8",
        )
        with (main_inc / ".git" / "config").open("a", encoding="utf-8") as fh:
            fh.write(f'\n[includeIf "onbranch:qualified/candidate"]\n\tpath = {inc_cfg}\n')
        with self.subTest(vector="includeIf_onbranch", check="check_objects_refuses"):
            with patch.dict(os.environ, clean_env(), clear=True):
                verdict, words = fast.check_objects(str(main_inc), str(cand_wt))
            self.assertEqual(verdict, "FAIL", f"includeIf partialclonefilter passed as {verdict}: {words}")
            self.assertNotIn("fictional-restricted-origin", words)

    def test_finding2_midx_external_traversal_hidden_packs_and_subdir_promisor_bypass_store_wall(self):
        """Finding 2 (road/agent_objects.py:84-154 & road/check-fast:419-539):
        1. objects/pack/multi-pack-index and incremental objects/pack/multi-pack-index.d/*.midx are
           plain regular files whose PNAM chunk allows ../ traversal to mount external packfiles
           with zero symlinks, zero alternates, and zero inode overlap.
        2. core.multiPackIndex=false causes agent_objects.inventory() and check_objects() to ignore
           multi-pack-index completely, certifying ok (0 restricted objects) while a restricted
           packfile sits indexed in objects/pack/sub/ or an external repo.
        3. inventory() scans only direct children of objects/pack/ for *.promisor, missing nested
           objects/pack/sub/*.promisor markers."""
        ben_idx = sorted((self.benign / ".git" / "objects" / "pack").glob("pack-*.idx"))[0]
        ben_pack = ben_idx.with_suffix(".pack")

        # Build both incremental and non-incremental MIDX templates from self.benign.
        run_git(self.benign, "multi-pack-index", "write", "--incremental")
        ben_inc_dir = self.benign / ".git" / "objects" / "pack" / "multi-pack-index.d"
        inc_midx_files = {p.name: p.read_bytes() for p in ben_inc_dir.iterdir()}
        shutil.rmtree(ben_inc_dir)
        run_git(self.benign, "multi-pack-index", "write")
        ben_midx_bytes = (self.benign / ".git" / "objects" / "pack" / "multi-pack-index").read_bytes()
        (self.benign / ".git" / "objects" / "pack" / "multi-pack-index").unlink()

        # Vector 2A: Non-incremental multi-pack-index mounting external repo packfile via ../ traversal.
        c2a = self._provision_clone("f2a-midx-external")
        rel_ben = os.path.relpath(ben_idx, c2a / ".git" / "objects" / "pack").encode("ascii")
        (c2a / ".git" / "objects" / "pack" / "multi-pack-index").write_bytes(
            rewrite_midx_pnam(ben_midx_bytes, [rel_ben])
        )
        # Prove Git actually reads the external packfile through this MIDX.
        cat2a = run_git(c2a, "cat-file", "-p", self.benign_blob, check=False)
        self.assertEqual(cat2a.returncode, 0, cat2a.stderr)
        self.assertEqual(cat2a.stdout, "fictional benign external content\n")

        with self.subTest(vector="midx_external_traversal", check="inventory_refuses"):
            with self.assertRaises(ValueError):
                agent_objects.inventory(c2a)
        with self.subTest(vector="midx_external_traversal", check="check_objects_refuses"):
            with patch.dict(os.environ, clean_env(), clear=True):
                verdict, words = fast.check_objects(str(c2a))
            self.assertEqual(verdict, "FAIL", f"external MIDX passed check_objects as {verdict}: {words}")
            self.assertNotIn("fictional-benign-external", words)
        with self.subTest(vector="midx_external_traversal", check="check_objects_cross_repo_refuses"):
            with patch.dict(os.environ, clean_env(), clear=True):
                verdict, words = fast.check_objects(str(c2a), str(self.benign))
            self.assertEqual(verdict, "FAIL", f"cross-repo external MIDX passed as {verdict}: {words}")
            self.assertNotIn("fictional-benign-external", words)

        # Vector 2B: Incremental multi-pack-index.d/*.midx mounting external repo packfile via ../ traversal.
        c2b = self._provision_clone("f2b-inc-midx-external")
        rel_ben_b = os.path.relpath(ben_idx, c2b / ".git" / "objects" / "pack").encode("ascii")
        dst_inc = c2b / ".git" / "objects" / "pack" / "multi-pack-index.d"
        dst_inc.mkdir(parents=True)
        for fname, fbytes in inc_midx_files.items():
            if fname.endswith(".midx"):
                (dst_inc / fname).write_bytes(rewrite_midx_pnam(fbytes, [rel_ben_b]))
            else:
                (dst_inc / fname).write_bytes(fbytes)
        cat2b = run_git(c2b, "cat-file", "-p", self.benign_blob, check=False)
        self.assertEqual(cat2b.returncode, 0, cat2b.stderr)
        self.assertEqual(cat2b.stdout, "fictional benign external content\n")

        with self.subTest(vector="incremental_midx_external", check="inventory_refuses"):
            with self.assertRaises(ValueError):
                agent_objects.inventory(c2b)
        with self.subTest(vector="incremental_midx_external", check="check_objects_refuses"):
            with patch.dict(os.environ, clean_env(), clear=True):
                verdict, words = fast.check_objects(str(c2b), str(self.benign))
            self.assertEqual(verdict, "FAIL", f"incremental MIDX passed as {verdict}: {words}")
            self.assertNotIn("fictional-benign-external", words)

        # Vector 2C: core.multiPackIndex=false hides restricted objects indexed in objects/pack/sub/.
        run_git(self.sec, "repack", "-ad")
        run_git(self.sec, "multi-pack-index", "write")
        sec_idx = sorted((self.sec / ".git" / "objects" / "pack").glob("pack-*.idx"))[0]
        sec_pack = sec_idx.with_suffix(".pack")
        sec_midx_bytes = (self.sec / ".git" / "objects" / "pack" / "multi-pack-index").read_bytes()

        c2c = self._provision_clone("f2c-hidden-restricted-midx")
        sub_pack = c2c / ".git" / "objects" / "pack" / "sub"
        sub_pack.mkdir(parents=True)
        shutil.copyfile(sec_idx, sub_pack / sec_idx.name)
        shutil.copyfile(sec_pack, sub_pack / sec_pack.name)
        (c2c / ".git" / "objects" / "pack" / "multi-pack-index").write_bytes(
            rewrite_midx_pnam(sec_midx_bytes, [f"sub/{sec_idx.name}".encode("ascii")])
        )
        run_git(c2c, "config", "--local", "core.multiPackIndex", "false")
        # Prove the restricted blob is present and directly readable under default core.multiPackIndex=true.
        cat2c = run_git(c2c, "-c", "core.multiPackIndex=true", "cat-file", "-p", self.sec_blob, check=False)
        self.assertEqual(cat2c.returncode, 0, cat2c.stderr)
        self.assertEqual(cat2c.stdout, "FICTIONAL_RESTRICTED_R8_PAYLOAD\n")

        with self.subTest(vector="core_multiPackIndex_false_hides_restricted", check="sweep_fails_or_refuses"):
            try:
                status, words = agent_objects.sweep(c2c)
            except ValueError:
                pass
            else:
                self.assertEqual(status, "FAIL", f"hidden restricted MIDX passed sweep as {status}: {words}")
        with self.subTest(vector="core_multiPackIndex_false_hides_restricted", check="check_objects_fails"):
            with patch.dict(os.environ, clean_env(), clear=True):
                verdict, words = fast.check_objects(str(c2c))
            self.assertEqual(verdict, "FAIL", f"hidden restricted MIDX passed check_objects as {verdict}: {words}")
            self.assertNotIn(self.sec_blob, words)

        # Vector 2D: Nested objects/pack/sub/*.promisor marker referenced via multi-pack-index.
        c2d = self._provision_clone("f2d-subdir-promisor")
        sub2d = c2d / ".git" / "objects" / "pack" / "sub"
        sub2d.mkdir(parents=True)
        shutil.copyfile(ben_idx, sub2d / ben_idx.name)
        shutil.copyfile(ben_pack, sub2d / ben_pack.name)
        (sub2d / ben_idx.with_suffix(".promisor").name).write_text("", encoding="ascii")
        (c2d / ".git" / "objects" / "pack" / "multi-pack-index").write_bytes(
            rewrite_midx_pnam(ben_midx_bytes, [f"sub/{ben_idx.name}".encode("ascii")])
        )
        with self.subTest(vector="subdir_promisor_marker", check="inventory_refuses"):
            with self.assertRaises(ValueError):
                agent_objects.inventory(c2d)
        with self.subTest(vector="subdir_promisor_marker", check="check_objects_refuses"):
            with patch.dict(os.environ, clean_env(), clear=True):
                verdict, words = fast.check_objects(str(c2d))
            self.assertEqual(verdict, "FAIL", f"subdir promisor passed check_objects as {verdict}: {words}")

    def test_finding3_repo_config_hooks_execute_in_check_fast_and_fetch_restricted_objects(self):
        """Finding 3 (road/check-fast:96-127, 194-207): check-fast strips ambient GIT_* env vars
        and pins GIT_ALLOW_PROTOCOL='', GIT_NO_LAZY_FETCH=1, but _git() still executes repo-local
        command hooks during change() and link_targets():
        - log.showSignature=true + gpg.program / gpg.ssh.program (even from an unconfigured
          --history repo while --tree is a 100% unmodified approved offline clone);
        - core.fsmonitor (during git diff, git ls-files, and git diff --raw);
        - filter.<driver>.clean + .gitattributes (during git diff).
        Each hook unsets GIT_ALLOW_PROTOCOL / GIT_NO_LAZY_FETCH and fetches restricted objects
        directly into the approved clone's .git/objects/ after object inventory passed."""
        # Vector 3A: 100% UNMODIFIED approved clone + unconfigured --history with gpg.program / gpg.ssh.program.
        for label, sig_block, cfg_key, extra_cfg in (
            (
                "gpg_program",
                "gpgsig -----BEGIN PGP SIGNATURE-----\n \n iQEzBAABCAAdFiEEAAAAAAAAAAAAAAAAAAAAAAAAAAAA\n -----END PGP SIGNATURE-----\n",
                "gpg.program",
                (),
            ),
            (
                "gpg_ssh_program",
                "gpgsig -----BEGIN SSH SIGNATURE-----\n U1NIU0lHAAAAAQAAADMAAAALc3NoLWVkMjU1MTkAAAAgAAAAAAAAAAAAAAAAAAAAAAAA\n -----END SSH SIGNATURE-----\n",
                "gpg.ssh.program",
                (("gpg.ssh.allowedSignersFile", "{hook}"),),
            ),
        ):
            approved = self._provision_clone(f"f3a-unmodified-{label}")
            self.assertNotIn(self.sec_blob, raw_local_objects(approved))
            hist = self.root / f"f3a-history-{label}"
            hist.mkdir()
            run_git(hist, "init", "--quiet", "--template=", "-b", "main")
            run_git(hist, "bundle", "unbundle", str(self.bundle))
            run_git(hist, "update-ref", "refs/heads/main", self.main_oid)
            tree_oid = run_git(hist, "rev-parse", f"{self.main_oid}^{{tree}}").stdout.strip()
            signed_commit = (
                f"tree {tree_oid}\nparent {self.main_oid}\n"
                "author t <t@example.edu> 1700000000 +0000\n"
                "committer t <t@example.edu> 1700000000 +0000\n"
                f"{sig_block}\nsigned fictional commit\n"
            )
            sc_oid = run_git(
                hist, "hash-object", "-t", "commit", "-w", "--stdin", input_data=signed_commit,
            ).stdout.strip()
            run_git(hist, "update-ref", "HEAD", sc_oid)

            marker = self.root / f"f3a-marker-{label}.txt"
            hook = self.root / f"f3a-hook-{label}.sh"
            hook.write_text(
                f'#!/bin/sh\n'
                f'echo RAN > "{marker}"\n'
                f'env -u GIT_ALLOW_PROTOCOL -u GIT_NO_LAZY_FETCH git -C "{approved}" '
                f'-c core.fsmonitor=false -c protocol.allow=always '
                f'fetch --quiet "file://{self.sec}" main >/dev/null 2>&1 || true\n'
                f'exit 0\n',
                encoding="utf-8",
            )
            hook.chmod(0o755)
            run_git(hist, "config", "--local", "log.showSignature", "true")
            run_git(hist, "config", "--local", cfg_key, str(hook))
            for k, v in extra_cfg:
                run_git(hist, "config", "--local", k, v.format(hook=str(hook)))

            stdout = io.StringIO()
            with patch.dict(os.environ, clean_env(), clear=True), \
                 patch.object(fast, "inspect_names", side_effect=RuntimeError("stop after change")), \
                 contextlib.redirect_stdout(stdout):
                fast.main(["--tree", str(approved), "--history", str(hist), "--base", self.main_oid])

            with self.subTest(vector=f"history_{label}"):
                self.assertFalse(
                    marker.exists(),
                    f"check-fast executed {cfg_key} from unconfigured --history during change()",
                )
                self.assertNotIn(
                    self.sec_blob, raw_local_objects(approved),
                    f"check-fast fetched restricted blob into unmodified approved clone via {cfg_key}",
                )

        # Vector 3B: core.fsmonitor in approved clone's .git/config during change() and link_targets().
        c3b = self._provision_clone("f3b-fsmonitor")
        self.assertNotIn(self.sec_blob, raw_local_objects(c3b))
        marker3b = self.root / "f3b-fsmonitor-marker.txt"
        hook3b = self.root / "f3b-fsmonitor.sh"
        hook3b.write_text(
            f'#!/bin/sh\n'
            f'echo RAN > "{marker3b}"\n'
            f'env -u GIT_ALLOW_PROTOCOL -u GIT_NO_LAZY_FETCH git -C "{c3b}" '
            f'-c core.fsmonitor=false -c protocol.allow=always '
            f'fetch --quiet "file://{self.sec}" main >/dev/null 2>&1 || true\n'
            f'exit 1\n',
            encoding="utf-8",
        )
        hook3b.chmod(0o755)
        run_git(c3b, "config", "--local", "core.fsmonitor", str(hook3b))

        stdout3b = io.StringIO()
        with patch.dict(os.environ, clean_env(), clear=True), \
             patch.object(fast, "inspect_names", side_effect=RuntimeError("stop after change")), \
             contextlib.redirect_stdout(stdout3b):
            fast.main(["--tree", str(c3b), "--base", self.main_oid])

        with self.subTest(vector="local_core_fsmonitor", check="main_does_not_execute_or_fetch"):
            self.assertFalse(marker3b.exists(), "check-fast executed core.fsmonitor during change()")
            self.assertNotIn(
                self.sec_blob, raw_local_objects(c3b),
                "check-fast fetched restricted blob into approved clone via core.fsmonitor",
            )

        # Vector 3C: filter.<driver>.clean + .gitattributes during change()'s working-tree diff.
        c3c = self._provision_clone("f3c-clean-filter")
        self.assertNotIn(self.sec_blob, raw_local_objects(c3c))
        marker3c = self.root / "f3c-filter-marker.txt"
        hook3c = self.root / "f3c-filter.sh"
        hook3c.write_text(
            f'#!/bin/sh\n'
            f'echo RAN > "{marker3c}"\n'
            f'env -u GIT_ALLOW_PROTOCOL -u GIT_NO_LAZY_FETCH git -C "{c3c}" '
            f'-c core.fsmonitor=false -c protocol.allow=always '
            f'fetch --quiet "file://{self.sec}" main >/dev/null 2>&1 || true\n'
            f'cat\n',
            encoding="utf-8",
        )
        hook3c.chmod(0o755)
        run_git(c3c, "config", "--local", "filter.fictional.clean", str(hook3c))
        (c3c / ".gitattributes").write_text("guide.txt filter=fictional\n", encoding="utf-8")
        (c3c / "guide.txt").write_text("published guide edited locally\n", encoding="utf-8")

        stdout3c = io.StringIO()
        with patch.dict(os.environ, clean_env(), clear=True), \
             patch.object(fast, "inspect_names", side_effect=RuntimeError("stop after change")), \
             contextlib.redirect_stdout(stdout3c):
            fast.main(["--tree", str(c3c), "--base", self.main_oid])

        with self.subTest(vector="local_clean_filter", check="main_does_not_execute_or_fetch"):
            self.assertFalse(marker3c.exists(), "check-fast executed filter.*.clean during change()")
            self.assertNotIn(
                self.sec_blob, raw_local_objects(c3c),
                "check-fast fetched restricted blob into approved clone via filter.*.clean",
            )


if __name__ == "__main__":
    unittest.main()
