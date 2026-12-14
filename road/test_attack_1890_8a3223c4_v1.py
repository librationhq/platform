#!/usr/bin/env python3
"""Attack witness for PR #1890 (head 8a3223c4a1e5ffa3b3a13b02b10ee6c566c659a8):
1. Configuring TWIN_CANARY_SHA256 breaks #754's metadata-before-candidate-reads invariant
   and causes road/test_checks.py (PortablePathAdoption) to fail whenever check-fast runs
   with TWIN_CANARY_SHA256 set.
2. road/check-fast leaves TWIN_CANARY_SHA256 in the environment of untrusted candidate
   subprocesses (tests, pii-lint, road tests), leaking the configured digest to PR code
   and allowing failing command checks to print the digest on check-fast stdout.
"""
import contextlib
import hashlib
import importlib.machinery
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import codeowners, suite, tier  # noqa: E402


def _load_check_fast():
    loader = importlib.machinery.SourceFileLoader("check_fast_attack_v1", os.path.join(HERE, "check-fast"))
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader("check_fast_attack_v1", loader))
    loader.exec_module(mod)
    return mod


fast = _load_check_fast()

FICTIONAL_CANARY = "01234567-4567-4000-8abc-0123456789ab"
FICTIONAL_DIGEST = hashlib.sha256(FICTIONAL_CANARY.encode()).hexdigest()


def _put(root, rel, text=""):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


def _git(repo, *args):
    env = {k: v for k, v in os.environ.items() if k != "GIT_NO_LAZY_FETCH"}
    subprocess.run(
        ["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.edu",
         "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *args],
        capture_output=True, text=True, check=True, env=env,
    )


class TwinCanaryAttack1890(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = os.path.realpath(self._tmp.name)

    def _made_tree(self):
        tree = os.path.join(self.dir, "tree")
        _put(tree, "evals/run_evals.py", textwrap.dedent("""\
            GATES = [("canon-pins", "python3 -c pass"), ("spine-statespec", "false"), ("db-apply", "false")]
            GATE_CHECKS = [("pii-lint", "python3 -m unittest packages.spine.tests.test_register")]
            GATE_CHECK_WAIVERS = {}
            def run_card_guard(): return True
            """))
        passing = "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self): pass\n"
        _put(tree, f"{suite.TESTS}/test_register.py", passing)
        _put(tree, f"{suite.TESTS}/test_plain.py", passing)
        _put(tree, "road/test_road.py", "pass\n")
        _put(tree, "road/test_checks.py", "pass\n")
        with open(os.path.join(HERE, "path_map.toml"), encoding="utf-8") as fh:
            _put(tree, "road/path_map.toml", fh.read())
        _put(tree, ".github/CODEOWNERS", codeowners.render(tier.load_map()))
        _put(tree, "road/requirements.txt",
             "--require-hashes\n--only-binary=:all:\npytest==8.3.4 \\\n    --hash=sha256:" + "a" * 64 + "\n")
        _put(tree, f"{suite.TESTS}/db_util.py",
             'IMAGE = "pgvector/pgvector:pg18@sha256:' + "c" * 64 + '"\n')
        _put(tree, "Dockerfile",
             "FROM node:26-slim@sha256:" + "a" * 64 + "\nFROM python:3.14-slim@sha256:" + "b" * 64 + "\n")
        _put(tree, "AGENTS.md", "x\n")
        _put(tree, "CLAUDE.md", "x\n")
        _git(tree, "init", "-q", "-b", "main")
        _git(tree, "add", "-A")
        _git(tree, "commit", "-qm", "fixture")
        _git(tree, "update-ref", "refs/remotes/origin/main", "HEAD")
        return tree

    def test_blocking_metadata_refusal_stops_before_candidate_reads_when_canary_configured(self):
        """With TWIN_CANARY_SHA256 configured, a blocking metadata collision must stop at
        inspect_names before load_map or any candidate file read, echoing positions only."""
        changes = [("M", "notes/first.md"), ("A", "notes/second.md")]
        finding = [[path for _status, path in changes]]
        stdout = io.StringIO()
        forbidden = AssertionError("read candidate inputs after metadata refusal")
        with patch.dict(os.environ, {"TWIN_CANARY_SHA256": FICTIONAL_DIGEST}), \
                patch.object(fast, "change", return_value=("fictional-tree", changes, [])), \
                patch.object(fast, "inspect_names", return_value=finding) as inventory, \
                patch.object(fast.tier, "load_map", side_effect=forbidden) as load_map, \
                patch.object(fast.suite, "oracle_rows", side_effect=forbidden) as oracle_rows, \
                patch.object(fast.suite, "no_database", side_effect=forbidden) as discover, \
                patch.object(fast.scan, "scan_change", side_effect=forbidden) as scan_fn, \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(fast.main(["--tree", self.dir]), 1)
        inventory.assert_called_once()
        for reader in (load_map, oracle_rows, discover, scan_fn):
            reader.assert_not_called()
        output = stdout.getvalue()
        self.assertIn("two names in the tree that are one", output)
        self.assertIn("changed path 1, 2 of 2", output)
        for hidden in ("notes/first.md", "notes/second.md", FICTIONAL_DIGEST):
            self.assertNotIn(hidden, output)

    def test_portable_path_adoption_tests_pass_when_twin_canary_sha256_is_configured(self):
        """Enabling TWIN_CANARY_SHA256 must not break road/test_checks.py PortablePathAdoption."""
        env = dict(os.environ, TWIN_CANARY_SHA256=FICTIONAL_DIGEST, PYTHONDONTWRITEBYTECODE="1")
        done = subprocess.run(
            [sys.executable, "-B", os.path.join(HERE, "test_checks.py"), "PortablePathAdoption"],
            cwd=os.path.dirname(HERE), env=env, capture_output=True, text=True,
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_check_fast_strips_twin_canary_sha256_from_candidate_subprocesses(self):
        """After twin canary inspects the change, TWIN_CANARY_SHA256 must be stripped from
        downstream test/command subprocesses so PR code cannot read or print the digest."""
        tree = self._made_tree()
        spine_probe = os.path.join(self.dir, "spine_env.txt")
        road_probe = os.path.join(self.dir, "road_env.txt")
        pii_probe = os.path.join(self.dir, "pii_env.txt")
        _put(tree, f"{suite.TESTS}/test_plain.py", textwrap.dedent(f"""\
            import os, unittest
            class T(unittest.TestCase):
                def test_ok(self):
                    with open({spine_probe!r}, "w", encoding="utf-8") as fh:
                        fh.write(os.environ.get("TWIN_CANARY_SHA256", "<ABSENT>"))
            """))
        _put(tree, "road/test_road.py", textwrap.dedent(f"""\
            import os
            with open({road_probe!r}, "w", encoding="utf-8") as fh:
                fh.write(os.environ.get("TWIN_CANARY_SHA256", "<ABSENT>"))
            """))
        _put(tree, f"{suite.TESTS}/test_register.py", textwrap.dedent(f"""\
            import os, unittest
            class T(unittest.TestCase):
                def test_pii_check(self):
                    val = os.environ.get("TWIN_CANARY_SHA256", "<ABSENT>")
                    with open({pii_probe!r}, "w", encoding="utf-8") as fh:
                        fh.write(val)
                    self.fail("ENV=" + val)
            """))
        stdout = io.StringIO()
        with patch.dict(os.environ, {"TWIN_CANARY_SHA256": FICTIONAL_DIGEST}), \
                contextlib.redirect_stdout(stdout):
            code = fast.main(["--tree", tree])
        output = stdout.getvalue()
        self.assertEqual(code, 1)
        self.assertIn("twin canary: no match in inspected changed names and bytes", output)
        for label, probe_path in (("tests", spine_probe), ("road tests", road_probe), ("pii-lint", pii_probe)):
            with open(probe_path, encoding="utf-8") as fh:
                seen = fh.read()
            self.assertEqual(seen, "<ABSENT>", f"{label} subprocess received TWIN_CANARY_SHA256")
        self.assertNotIn(FICTIONAL_DIGEST, output)


if __name__ == "__main__":
    unittest.main()
