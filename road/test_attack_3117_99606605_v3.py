#!/usr/bin/env python3
"""Adversarial witness for PR #3117 (head 99606605): twin canary bypass on public crucible/** and exchange/** paths."""
import hashlib
import importlib.machinery
import importlib.util
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import codeowners  # noqa: E402
import suite  # noqa: E402
import tier  # noqa: E402

_loader = importlib.machinery.SourceFileLoader("check_fast_attack_3117", os.path.join(HERE, "check-fast"))
fast = importlib.util.module_from_spec(importlib.util.spec_from_loader("check_fast_attack_3117", _loader))
_loader.exec_module(fast)

CHECK_FAST = os.path.join(HERE, "check-fast")
CANARY = "01234567-4567-4000-8abc-0123456789ab"
FINGERPRINT = hashlib.sha256(CANARY.encode()).hexdigest()
KEY_SHAPE = "AK" + "IA" + "ABCDEFGHIJKLMNOP"


def _clean_env(extra=None):
    env = {k: v for k, v in os.environ.items() if k not in ("GIT_NO_LAZY_FETCH", "TWIN_CANARY_SHA256")}
    if extra:
        env.update(extra)
    return env


def _git(repo, *args):
    return subprocess.run(
        ["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.edu",
         "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *args],
        capture_output=True, text=True, check=True, env=_clean_env(),
    ).stdout.strip()


def _put(root, rel, text=""):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


class TwinCanaryPublicFolderBypassWitness(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = os.path.realpath(self._tmp.name)

    def _make_tree(self, name="tree"):
        tree = os.path.join(self.dir, name)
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
             "--require-hashes\n--only-binary=:all:\nexample==1.0 --hash=sha256:" + "a" * 64 + "\n")
        _put(tree, f"{suite.TESTS}/db_util.py",
             'IMAGE = "pgvector/pgvector:pg18@sha256:' + "c" * 64 + '"\n')
        _put(tree, "Dockerfile",
             "FROM node:26-slim@sha256:" + "a" * 64 + "\nFROM python:3.14-slim@sha256:" + "b" * 64 + "\n")
        _put(tree, "AGENTS.md", "x\n")
        _put(tree, "CLAUDE.md", "x\n")
        _put(tree, "crucible/boot.sh", "#!/bin/sh\necho ok\n")
        _put(tree, "exchange/GOVERNED_HANDOFF_CONTRACT_4650.md", "# fictional baseline\n")
        _git(tree, "init", "-q", "-b", "main")
        _git(tree, "add", "-A")
        _git(tree, "commit", "-qm", "fictional baseline")
        _git(tree, "update-ref", "refs/remotes/origin/main", "HEAD")
        return tree

    def _run_cli(self, tree, extra_args=()):
        return subprocess.run(
            [sys.executable, "-B", CHECK_FAST, "--tree", tree, *extra_args],
            capture_output=True, text=True, env=_clean_env({"TWIN_CANARY_SHA256": FINGERPRINT}),
        )

    def test_negative_control_canary_in_docs_is_refused_without_echo(self):
        """Negative control: canary GUID in a public docs/ file fails fast without echoing secret or filename."""
        tree = self._make_tree("ctrl")
        _put(tree, "docs/fictional_leaked.md", f"fictional payload {CANARY.upper()}\n")
        done = self._run_cli(tree)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("twin canary: configured canary found in a changed file", done.stdout)
        for hidden in (CANARY, CANARY.upper(), FINGERPRINT, "fictional_leaked.md"):
            self.assertNotIn(hidden, done.stdout + done.stderr)

    def test_twin_canary_refuses_leaks_under_public_crucible_and_exchange_paths(self):
        """Public non-walled paths under crucible/** and exchange/** (PROSE/TOOL FREE tier) must be inspected."""
        mapping = tier.load_map()
        cases = (
            ("crucible_prose_content", "crucible/fictional_note.md", "content", "PROSE", "found in a changed file"),
            ("crucible_prose_filename", f"crucible/{CANARY}.md", "name", "PROSE", "found in a changed file name"),
            ("crucible_tool_modified", "crucible/boot.sh", "modify", "TOOL", "found in a changed file"),
            ("crucible_symlink_target", "crucible/canary_link", "symlink", "PROSE", "found in a changed file"),
            ("exchange_prose_content", "exchange/fictional_note.md", "content", "PROSE", "found in a changed file"),
            ("exchange_prose_filename", f"exchange/{CANARY}.md", "name", "PROSE", "found in a changed file name"),
            ("exchange_nested_prose", "exchange/notes/deep/fictional.txt", "content", "PROSE", "found in a changed file"),
            ("exchange_existing_modified", "exchange/GOVERNED_HANDOFF_CONTRACT_4650.md", "modify", "PROSE", "found in a changed file"),
        )
        for label, rel, kind, expected_class, expected_phrase in cases:
            with self.subTest(case=label):
                self.assertEqual(tier.classify(rel, mapping)[0], expected_class)
                tree = self._make_tree(label)
                full = os.path.join(tree, rel)
                if kind == "modify":
                    with open(full, encoding="utf-8") as fh:
                        orig = fh.read()
                    _put(tree, rel, orig + f"\n{CANARY}\n")
                elif kind == "content":
                    _put(tree, rel, f"fictional payload {CANARY}\n")
                elif kind == "name":
                    _put(tree, rel, "clean content\n")
                elif kind == "symlink":
                    os.makedirs(os.path.dirname(full), exist_ok=True)
                    os.symlink(CANARY, full)
                done = self._run_cli(tree)
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assertIn(f"twin canary: configured canary {expected_phrase}", done.stdout)
                for hidden in (CANARY, CANARY.upper(), FINGERPRINT):
                    self.assertNotIn(hidden, done.stdout + done.stderr)

    def test_twin_canary_refuses_committed_crucible_leak_in_ci_history_mode(self):
        """CI --history mode must also refuse a committed canary leak under crucible/**."""
        tree = self._make_tree("ci_history")
        base_sha = _git(tree, "rev-parse", "HEAD")
        _put(tree, "crucible/fictional_committed.md", f"fictional {CANARY}\n")
        _git(tree, "add", "crucible/fictional_committed.md")
        _git(tree, "commit", "-qm", "fictional prose update")
        done = self._run_cli(tree, ("--history", tree, "--base", base_sha))
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("twin canary: configured canary found in a changed file", done.stdout)
        for hidden in (CANARY, FINGERPRINT, "fictional_committed.md"):
            self.assertNotIn(hidden, done.stdout + done.stderr)

    def test_twin_canary_stops_before_scan_can_echo_canary_filename_under_crucible(self):
        """A canary filename under crucible/** must stop at twin canary before scan can print the filename."""
        tree = self._make_tree("no_echo")
        _put(tree, f"crucible/{CANARY}.md", f"token = {KEY_SHAPE}\n")
        done = self._run_cli(tree)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("twin canary: configured canary found in a changed file name", done.stdout)
        self.assertNotIn("scan:", done.stdout)
        for hidden in (CANARY, CANARY.upper(), FINGERPRINT):
            self.assertNotIn(hidden, done.stdout + done.stderr)

    def test_clean_public_crucible_and_exchange_paths_report_ok_not_unavailable(self):
        """Clean changes under public crucible/** and exchange/** must report ok, not unavailable founder paths."""
        tree = self._make_tree("clean_public")
        _put(tree, "crucible/fictional_clean.md", "clean fictional prose\n")
        _put(tree, "exchange/fictional_clean.md", "clean fictional prose\n")
        verdict, words = fast.check_twin_canary(
            tree,
            ("base", [("A", "crucible/fictional_clean.md"), ("A", "exchange/fictional_clean.md")], []),
            FINGERPRINT,
        )
        self.assertEqual((verdict, words), ("ok", "no match in inspected changed names, bytes, and commit messages"))


if __name__ == "__main__":
    unittest.main()
