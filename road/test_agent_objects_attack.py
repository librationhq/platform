#!/usr/bin/env python3
"""Adversarial witness tests for PR #1254 (offline agent clone from approved Git objects, #700).

Every byte and sentinel in this module is public fictional data.
Run directly: python3 road/test_agent_objects_attack.py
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

_loader = importlib.machinery.SourceFileLoader("check_fast", str(HERE / "check-fast"))
fast = importlib.util.module_from_spec(importlib.util.spec_from_loader("check_fast", _loader))
_loader.exec_module(fast)


def clean_env(**extra):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(extra)
    return env


def run_git(repo, *args, env=None, check=True):
    return subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.edu",
         "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *args],
        capture_output=True, text=True, check=check, env=clean_env() if env is None else env,
    )


def raw_local_objects(repo):
    proc = subprocess.run(
        ["git", "--no-lazy-fetch", "--no-replace-objects", "-C", str(repo),
         "cat-file", "--batch-all-objects", "--unordered", "--batch-check=%(objectname)"],
        capture_output=True, text=True, check=True,
        env=clean_env(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                      GIT_ALLOW_PROTOCOL="", GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0"),
    )
    return set(proc.stdout.splitlines())


class AgentObjectsAttackWitness(unittest.TestCase):
    """Witnesses blocking wall-bypass defects in road/agent_objects.py and road/check-fast."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(os.path.realpath(self._tmp.name))

    def _build_approved_source(self, restricted_oids):
        src = self.root / "fictional-source"
        src.mkdir()
        run_git(src, "init", "--quiet", "--template=", "-b", "main")
        (src / "guide.txt").write_text("first public guide\n", encoding="utf-8")
        run_git(src, "add", "-A")
        run_git(src, "commit", "-qm", "fictional baseline")
        base = run_git(src, "rev-parse", "HEAD").stdout.strip()

        (src / "guide.txt").write_text("published guide\n", encoding="utf-8")
        run_git(src, "add", "-A")
        run_git(src, "commit", "-qm", "public main")
        main_oid = run_git(src, "rev-parse", "HEAD").stdout.strip()

        run_git(src, "checkout", "-qb", "candidate")
        (src / "candidate.txt").write_text("fictional addition\n", encoding="utf-8")
        run_git(src, "add", "-A")
        run_git(src, "commit", "-qm", "public candidate")
        cand = run_git(src, "rev-parse", "HEAD").stdout.strip()

        bundle = self.root / "approved.bundle"
        run_git(src, "bundle", "create", str(bundle), "--branches")
        objs = sorted(raw_local_objects(src))
        manifest = {
            "version": 1,
            "bundle_sha256": hashlib.sha256(bundle.read_bytes()).hexdigest(),
            "objects": objs,
            "restricted": list(restricted_oids),
            "refs": {"main": main_oid, "base": base, "candidate": cand},
        }
        record = self.root / "approval.json"
        record.write_text(json.dumps(manifest), encoding="ascii")
        pin = hashlib.sha256(record.read_bytes()).hexdigest()
        return bundle, record, pin, main_oid

    def _build_restricted_origin(self):
        sec = self.root / "fictional-restricted-origin"
        sec.mkdir()
        run_git(sec, "init", "--quiet", "--template=", "-b", "main")
        run_git(sec, "config", "uploadpack.allowFilter", "true")
        run_git(sec, "config", "uploadpack.allowAnySHA1InWant", "true")
        (sec / "restricted_sentinel.txt").write_text("FICTIONAL_RESTRICTED_PAYLOAD\n", encoding="utf-8")
        run_git(sec, "add", "-A")
        run_git(sec, "commit", "-qm", "fictional restricted sentinel")
        sec_tree = run_git(sec, "rev-parse", "HEAD^{tree}").stdout.strip()
        sec_blob = run_git(sec, "rev-parse", "HEAD:restricted_sentinel.txt").stdout.strip()
        return sec, sec_tree, sec_blob

    def test_finding1_promisor_partial_clone_fails_closed_before_check_fast_lazy_fetches(self):
        """Finding 1: inventory() rejects objects/info/alternates to enforce a self-contained object
        store, but accepts a partial clone / promisor store (extensions.partialclone,
        remote.<name>.promisor, *.promisor pack). check-fast certifies `object inventory: ok` and
        then lazy-fetches the restricted blob into .git/objects/ during the very same run."""
        origin = self.root / "partial-origin"
        origin.mkdir()
        run_git(origin, "init", "--quiet", "--template=", "-b", "main")
        run_git(origin, "config", "uploadpack.allowFilter", "true")
        (origin / "AGENTS.md").write_text("fictional ratified entry\n", encoding="utf-8")
        (origin / "CLAUDE.md").write_text("fictional ratified entry\n", encoding="utf-8")
        run_git(origin, "add", "-A")
        run_git(origin, "commit", "-qm", "fictional base")
        base_oid = run_git(origin, "rev-parse", "HEAD").stdout.strip()
        restricted_blob = run_git(origin, "rev-parse", "HEAD:AGENTS.md").stdout.strip()

        partial = self.root / "partial-clone"
        subprocess.run(
            ["git", "clone", "--quiet", "--filter=blob:none", "--no-checkout",
             "file://" + str(origin), str(partial)],
            check=True, env=clean_env(),
        )
        # Local worktree differs on AGENTS.md vs CLAUDE.md so check_entry calls on_main().
        (partial / "AGENTS.md").write_text("local edit\n", encoding="utf-8")
        (partial / "CLAUDE.md").write_text("fictional ratified entry\n", encoding="utf-8")

        before_objs = raw_local_objects(partial)
        self.assertNotIn(restricted_blob, before_objs)
        manifest = {
            "version": 1,
            "bundle_sha256": "0" * 64,
            "objects": sorted(before_objs),
            "restricted": [restricted_blob],
            "refs": {"main": base_oid, "base": base_oid, "candidate": base_oid},
        }
        rec = partial / ".git" / "agent-object-approval.json"
        rec.write_text(json.dumps(manifest), encoding="ascii")
        pin = hashlib.sha256(rec.read_bytes()).hexdigest()
        run_git(partial, "config", "--local", "agentObjects.approvalSHA256", pin)

        # 1. inventory() and check_objects() must refuse a promisor / non-self-contained store
        #    BEFORE any lazy fetch can populate the restricted blob.
        with self.subTest(check="inventory_refuses_promisor"):
            with self.assertRaises(ValueError):
                agent_objects.inventory(partial)
        with self.subTest(check="check_objects_refuses_promisor"):
            verdict, words = fast.check_objects(str(partial))
            self.assertEqual(verdict, "FAIL", words)

        # 2. End-to-end check-fast must fail at object inventory and never lazy-fetch restricted_blob.
        stdout = io.StringIO()
        with patch.dict(os.environ, clean_env(), clear=True), \
             patch.object(fast.suite, "oracle_rows", return_value={"checks": [], "gates": []}), \
             patch.object(fast.suite, "no_database", return_value=[]), \
             patch.object(fast, "road_tests", return_value=[]), \
             patch.object(fast, "tests", return_value=("ok", "0")), \
             patch.object(fast, "check_expected_failures", return_value=("note", "none")), \
             patch.object(fast, "check_owners", return_value=("ok", "ok")), \
             patch.object(fast.dependencies, "check_locks", return_value=("ok", "ok")), \
             contextlib.redirect_stdout(stdout):
            rc = fast.main(["--tree", str(partial), "--base", base_oid])
        with self.subTest(check="no_lazy_fetch_during_check_fast"):
            self.assertEqual(rc, 1)
            self.assertNotIn(restricted_blob, raw_local_objects(partial),
                             "check-fast lazy-fetched a restricted blob after object inventory reported ok")
            obj_lines = [line for line in stdout.getvalue().splitlines() if "object inventory:" in line]
            self.assertTrue(obj_lines and obj_lines[0].startswith("FAIL"), stdout.getvalue())

    def test_finding2_check_fast_blocks_git_config_and_protocol_env_on_approved_offline_clone(self):
        """Finding 2: check-fast only checks/strips 6 GIT_STORE_ENV variables, allowing
        GIT_CONFIG_COUNT, GIT_CONFIG_PARAMETERS, or GIT_ALLOW_PROTOCOL+GIT_CONFIG_GLOBAL to pass
        check_objects() as `ok` on an approved offline clone (`protocol.allow = never`, no remotes)
        and then override protocol.allow and lazy-fetch a restricted object during change()."""
        sec, sec_tree, sec_blob = self._build_restricted_origin()
        bundle, record, pin, main_oid = self._build_approved_source([sec_tree, sec_blob])

        global_cfg = self.root / "hostile_global.gitconfig"
        global_cfg.write_text(
            f'[remote "origin"]\n\turl = file://{sec}\n\tpromisor = true\n'
            '\tpartialclonefilter = blob:none\n[extensions]\n\tpartialclone = origin\n',
            encoding="utf-8",
        )
        vectors = {
            "GIT_CONFIG_COUNT": {
                "GIT_CONFIG_COUNT": "5",
                "GIT_CONFIG_KEY_0": "protocol.allow", "GIT_CONFIG_VALUE_0": "always",
                "GIT_CONFIG_KEY_1": "remote.origin.url", "GIT_CONFIG_VALUE_1": f"file://{sec}",
                "GIT_CONFIG_KEY_2": "remote.origin.promisor", "GIT_CONFIG_VALUE_2": "true",
                "GIT_CONFIG_KEY_3": "remote.origin.partialclonefilter", "GIT_CONFIG_VALUE_3": "blob:none",
                "GIT_CONFIG_KEY_4": "extensions.partialclone", "GIT_CONFIG_VALUE_4": "origin",
            },
            "GIT_CONFIG_PARAMETERS": {
                "GIT_CONFIG_PARAMETERS": (
                    f"'protocol.allow=always' 'remote.origin.url=file://{sec}' "
                    "'remote.origin.promisor=true' 'remote.origin.partialclonefilter=blob:none' "
                    "'extensions.partialclone=origin'"
                ),
            },
            "GIT_ALLOW_PROTOCOL+GIT_CONFIG_GLOBAL": {
                "GIT_ALLOW_PROTOCOL": "file",
                "GIT_CONFIG_GLOBAL": str(global_cfg),
            },
        }
        raw_commit = (
            f"tree {sec_tree}\nparent {main_oid}\n"
            "author t <t@example.edu> 1700000000 +0000\n"
            "committer t <t@example.edu> 1700000000 +0000\n\nfictional missing tree ref\n"
        )

        for label, extra_env in vectors.items():
            with self.subTest(vector=label):
                dest = self.root / f"offline-{label.replace('+', '_')}"
                provisioned = subprocess.run(
                    ["sh", str(HERE / "clone-for-agents"), "--approved",
                     str(bundle), str(record), pin, str(dest)],
                    capture_output=True, text=True, env=clean_env(),
                )
                self.assertEqual(provisioned.returncode, 0, provisioned.stdout + provisioned.stderr)
                c_oid = subprocess.run(
                    ["git", "-C", str(dest), "hash-object", "-t", "commit", "--literally", "-w", "--stdin"],
                    input=raw_commit, capture_output=True, text=True, check=True, env=clean_env(),
                ).stdout.strip()
                run_git(dest, "update-ref", "HEAD", c_oid)
                self.assertNotIn(sec_tree, raw_local_objects(dest))

                stdout = io.StringIO()
                with patch.dict(os.environ, clean_env(**extra_env), clear=True), \
                     patch.object(fast, "inspect_names", side_effect=RuntimeError("stop after change")), \
                     contextlib.redirect_stdout(stdout):
                    verdict, words = fast.check_objects(str(dest))
                    rc = fast.main(["--tree", str(dest), "--history", str(dest), "--base", main_oid])

                with self.subTest(check="check_objects_fails_closed"):
                    self.assertEqual(verdict, "FAIL", f"{label}: check_objects returned {verdict}: {words}")
                with self.subTest(check="no_restricted_fetch_during_check_fast"):
                    self.assertEqual(rc, 1)
                    self.assertNotIn(sec_tree, raw_local_objects(dest),
                                     f"{label}: check-fast fetched restricted tree into approved offline clone")

    def test_finding3_sha256_object_store_fails_closed_instead_of_passing_sha1_restricted_sweep(self):
        """Finding 3: inventory() and sweep() never check that the repository uses SHA-1 object
        format. A SHA-256 repository holding the exact bytes of a restricted SHA-1 blob returns
        64-character OIDs that never intersect 40-character restricted IDs, reporting `ok`."""
        _sec, sec_tree, sec_blob = self._build_restricted_origin()
        _bundle, record, pin, _main_oid = self._build_approved_source([sec_tree, sec_blob])

        s256 = self.root / "sha256-store"
        s256.mkdir()
        run_git(s256, "init", "--quiet", "--object-format=sha256", "-b", "main")
        (s256 / "restricted_sentinel.txt").write_text("FICTIONAL_RESTRICTED_PAYLOAD\n", encoding="utf-8")
        run_git(s256, "add", "-A")
        run_git(s256, "commit", "-qm", "holds exact bytes of restricted blob")
        shutil.copyfile(record, s256 / ".git" / "agent-object-approval.json")
        run_git(s256, "config", "--local", "agentObjects.approvalSHA256", pin)

        with self.subTest(check="inventory_refuses_sha256"):
            with self.assertRaises(ValueError):
                agent_objects.inventory(s256)
        with self.subTest(check="sweep_refuses_sha256"):
            with self.assertRaises(ValueError):
                agent_objects.sweep(s256)
        with self.subTest(check="check_objects_refuses_sha256"):
            verdict, words = fast.check_objects(str(s256))
            self.assertEqual(verdict, "FAIL", f"SHA-256 store passed sweep as {verdict}: {words}")


if __name__ == "__main__":
    unittest.main()
