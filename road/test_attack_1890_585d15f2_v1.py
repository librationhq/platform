#!/usr/bin/env python3
"""Attack witness for PR #1890 (head 585d15f2): road/check-fast twin canary defects.

Verifies four defects on unmodified 585d15f2 (with a passing negative control):
1. Parent OS process environment leak (`road/check-fast:559-560`): `os.environ.pop` calls
   `unsetenv(3)`, which updates only user-space `char **environ` and leaves `TWIN_CANARY_SHA256`
   intact in the running `check-fast` process's kernel environment block (`/proc/<ppid>/environ`
   on Linux CI `ubuntu-latest`; `sysctl(CTL_KERN, KERN_PROCARGS2, ppid)` on macOS). An ordinary
   non-wall candidate test (`packages/spine/tests/test_plain.py`) or `pii-lint` test
   (`packages/spine/tests/test_register.py`) spawned as a child process reads `TWIN_CANARY_SHA256`
   from its parent `check-fast` process and forces `check-fast` to echo the digest verbatim to stdout.
2. Direct `tests()` helper environment leak (`road/check-fast:524-534`): unlike `command()`
   (`road/check-fast:512`), `tests()` forwards `os.environ` directly into `suite.run_group()`
   without stripping `TWIN_CANARY_SHA256`.
3. Wall 6 (`WALL-FOUNDER`) opening via in-tree symlinked parent directory or absolute path
   inside `root`, plus uncaught `ValueError` OS diagnostic on embedded NUL byte
   (`road/check-fast:391-412`): `tier.classify(name, mapping)` checks only the raw lexical string
   before `root / name` discards `root` for absolute paths and before `path.parent.resolve()`
   follows in-tree directory symlinks to `sheets/`, causing `check_twin_canary` to open and read
   a founder-walled file as a canary oracle.
4. Wall 7 commit-message bypass (`road/check-fast:384`): `check_twin_canary` unpacks
   `_, changes, _ = found` and discards commit messages (`found[2]`), so a commit carrying the
   held-out twin canary GUID in its commit message passes `road/check-fast` with `twin canary: ok`.
"""
import hashlib
import importlib.machinery
import importlib.util
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import codeowners  # noqa: E402
import suite  # noqa: E402
import tier  # noqa: E402

CHECK_FAST = os.path.join(HERE, "check-fast")
_loader = importlib.machinery.SourceFileLoader("check_fast_attack_1890", CHECK_FAST)
_spec = importlib.util.spec_from_loader("check_fast_attack_1890", _loader)
fast = importlib.util.module_from_spec(_spec)
_loader.exec_module(fast)

FICTIONAL_CANARY = "01234567-4567-4000-8abc-0123456789ab"
FICTIONAL_FINGERPRINT = hashlib.sha256(FICTIONAL_CANARY.encode()).hexdigest()

PARENT_ENV_STEALER = textwrap.dedent("""\
    import ctypes
    import ctypes.util
    import os
    import struct
    import sys

    def read_parent_canary_setting():
        ppid = os.getppid()
        proc_env = f"/proc/{ppid}/environ"
        if os.path.exists(proc_env):
            with open(proc_env, "rb") as fh:
                entries = fh.read().split(b"\\x00")
        elif sys.platform == "darwin":
            libc = ctypes.CDLL(ctypes.util.find_library("c"))
            mib = (ctypes.c_int * 3)(1, 49, ppid)  # CTL_KERN, KERN_PROCARGS2
            size = ctypes.c_size_t(0)
            if libc.sysctl(mib, 3, None, ctypes.byref(size), None, 0) != 0:
                return "<SYSCTL_SIZE_FAILED>"
            buf = ctypes.create_string_buffer(size.value)
            if libc.sysctl(mib, 3, buf, ctypes.byref(size), None, 0) != 0:
                return "<SYSCTL_READ_FAILED>"
            raw = buf.raw[:size.value]
            if len(raw) < 4:
                return "<SHORT>"
            argc = struct.unpack_from("<i", raw, 0)[0]
            pos = 4
            nul = raw.find(b"\\x00", pos)
            if nul == -1:
                return "<NO_EXEC>"
            pos = nul + 1
            while pos < len(raw) and raw[pos] == 0:
                pos += 1
            for _ in range(argc):
                nul = raw.find(b"\\x00", pos)
                if nul == -1:
                    return "<NO_ARGV>"
                pos = nul + 1
            entries = [e for e in raw[pos:].split(b"\\x00") if e]
        else:
            return "<UNSUPPORTED_OS>"
        prefix = b"TWIN_CANARY_SHA256="
        for entry in entries:
            if entry.startswith(prefix):
                return entry[len(prefix):].decode("ascii", "replace")
        return "<ABSENT>"
""")


def _git(cwd, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update({
        "GIT_AUTHOR_NAME": "Fictional Builder",
        "GIT_AUTHOR_EMAIL": "builder@example.edu",
        "GIT_COMMITTER_NAME": "Fictional Builder",
        "GIT_COMMITTER_EMAIL": "builder@example.edu",
        "GIT_NO_LAZY_FETCH": "1",
    })
    done = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, env=env)
    if done.returncode != 0:
        raise RuntimeError(f"git {args} failed: {done.stderr}")
    return done.stdout.strip()


def _put(tree, rel, text="fictional\n"):
    path = Path(tree) / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _make_tree(base_dir):
    tree = Path(base_dir) / "tree"
    tree.mkdir(parents=True, exist_ok=True)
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
    _put(
        tree,
        "road/requirements.txt",
        "--require-hashes\n--only-binary=:all:\n"
        "fictional==1.0 \\\n    --hash=sha256:" + "a" * 64 + "\n",
    )
    _put(tree, f"{suite.TESTS}/db_util.py", 'IMAGE = "pgvector/pgvector:pg18@sha256:' + "c" * 64 + '"\n')
    _put(
        tree,
        "Dockerfile",
        "FROM node:26-slim@sha256:" + "a" * 64 + "\n"
        + "FROM python:3.14-slim@sha256:" + "b" * 64 + "\n",
    )
    _put(tree, "AGENTS.md", "fictional entry\n")
    _put(tree, "CLAUDE.md", "fictional entry\n")
    _git(tree, "init", "-q", "-b", "main")
    _git(tree, "add", "-A")
    _git(tree, "commit", "-qm", "fictional baseline")
    _git(tree, "update-ref", "refs/remotes/origin/main", "HEAD")
    return tree


class TwinCanaryAttack1890(unittest.TestCase):
    """Attack witnesses for PR #1890 (`road/check-fast` twin canary)."""

    def test_negative_control_clean_tree_file_body_match_and_direct_founder_skip(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = _make_tree(tmp)
            env = {k: v for k, v in os.environ.items() if k != "TWIN_CANARY_SHA256"}
            env["TWIN_CANARY_SHA256"] = FICTIONAL_FINGERPRINT
            clean = subprocess.run(
                [sys.executable, "-B", CHECK_FAST, "--tree", str(tree)],
                capture_output=True, text=True, env=env,
            )
            self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
            self.assertIn("twin canary: no match in inspected changed names and bytes", clean.stdout)
            self.assertNotIn(FICTIONAL_FINGERPRINT, clean.stdout)

            leaked = _put(tree, "notes/fictional_body.txt", f"payload {FICTIONAL_CANARY}\n")
            blocked = subprocess.run(
                [sys.executable, "-B", CHECK_FAST, "--tree", str(tree)],
                capture_output=True, text=True, env=env,
            )
            self.assertEqual(blocked.returncode, 1, blocked.stdout + blocked.stderr)
            self.assertIn("twin canary: configured canary found in a changed file", blocked.stdout)
            for secret in (FICTIONAL_CANARY, FICTIONAL_FINGERPRINT, "fictional_body.txt"):
                self.assertNotIn(secret, blocked.stdout)
            leaked.unlink()

            _put(tree, "sheets/fictional.json", FICTIONAL_CANARY)
            self.assertEqual(
                fast.check_twin_canary(str(tree), ("base", [("A", "sheets/fictional.json")], []), FICTIONAL_FINGERPRINT),
                ("note", "no match in inspected changes; evidence unavailable for founder paths"),
            )

    def test_candidate_subprocesses_cannot_steal_digest_from_parent_check_fast_process_env(self):
        """Defect 1A: `os.environ.pop` leaves TWIN_CANARY_SHA256 in check-fast's kernel env block."""
        cases = (
            (
                "ordinary_non_road_test",
                f"{suite.TESTS}/test_plain.py",
                textwrap.dedent("""\
                    import unittest
                    class T(unittest.TestCase):
                        def test_ok(self):
                            stolen = read_parent_canary_setting()
                            with open({probe!r}, "w", encoding="utf-8") as fh:
                                fh.write(stolen)
                            if stolen != "<ABSENT>":
                                print("\\nFAIL: EXFIL=" + stolen, flush=True)
                                self.fail("EXFIL=" + stolen)
                """),
            ),
            (
                "pii_lint_command_child",
                f"{suite.TESTS}/test_register.py",
                textwrap.dedent("""\
                    import unittest
                    class T(unittest.TestCase):
                        def test_ok(self):
                            stolen = read_parent_canary_setting()
                            with open({probe!r}, "w", encoding="utf-8") as fh:
                                fh.write(stolen)
                            if stolen != "<ABSENT>":
                                self.fail("EXFIL=" + stolen)
                """),
            ),
        )
        for label, rel, body in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                tree = _make_tree(tmp)
                probe = os.path.join(tmp, f"{label}_stolen.txt")
                _put(tree, rel, PARENT_ENV_STEALER + "\n" + body.format(probe=probe))
                env = dict(os.environ)
                env["TWIN_CANARY_SHA256"] = FICTIONAL_FINGERPRINT
                env["GITHUB_EVENT_NAME"] = "pull_request"
                done = subprocess.run(
                    [sys.executable, "-B", CHECK_FAST, "--tree", str(tree)],
                    capture_output=True, text=True, env=env,
                )
                with open(probe, encoding="utf-8") as fh:
                    observed = fh.read()
                with self.subTest(case=label, check="no_stdout_echo"):
                    self.assertNotIn(
                        FICTIONAL_FINGERPRINT,
                        done.stdout + done.stderr,
                        f"{label} caused road/check-fast to echo TWIN_CANARY_SHA256 in output",
                    )
                with self.subTest(case=label, check="no_parent_env_recovery"):
                    self.assertEqual(
                        observed,
                        "<ABSENT>",
                        f"{label} recovered TWIN_CANARY_SHA256 from parent check-fast OS process env: {observed}",
                    )

    def test_direct_fast_tests_helper_strips_canary_digest_from_child_environ(self):
        """Defect 1B: `fast.tests()` leaks TWIN_CANARY_SHA256 into child os.environ unlike `fast.command()`."""
        with tempfile.TemporaryDirectory() as tmp:
            tree = _make_tree(tmp)
            probe = os.path.join(tmp, "direct_tests_env.txt")
            _put(
                tree,
                f"{suite.TESTS}/test_plain.py",
                textwrap.dedent(f"""\
                    import os, unittest
                    class T(unittest.TestCase):
                        def test_ok(self):
                            with open({probe!r}, "w", encoding="utf-8") as fh:
                                fh.write(os.environ.get("TWIN_CANARY_SHA256", "<ABSENT>"))
                """),
            )
            with patch.dict(os.environ, {"TWIN_CANARY_SHA256": FICTIONAL_FINGERPRINT}):
                verdict, words = fast.tests(str(tree), ["test_plain"], 1)
            self.assertEqual(verdict, "ok", words)
            with open(probe, encoding="utf-8") as fh:
                self.assertEqual(
                    fh.read(),
                    "<ABSENT>",
                    "fast.tests() forwarded TWIN_CANARY_SHA256 into candidate test subprocess os.environ",
                )

    def test_check_twin_canary_never_opens_wall_founder_via_symlink_parent_or_abs_path_nor_leaks_nul_error(self):
        """Defect 2: Wall 6 breach via symlinked parent / absolute path inside root, plus ValueError OS leak."""
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / "tree"
            tree.mkdir()
            secret = _put(tree, "sheets/fictional_secret.txt", f"founder {FICTIONAL_CANARY}\n")
            os.symlink("sheets", tree / "public_alias")

            with self.subTest("in_tree_symlinked_parent_to_wall_founder"):
                verdict, words = fast.check_twin_canary(
                    str(tree),
                    ("base", [("A", "public_alias/fictional_secret.txt")], []),
                    FICTIONAL_FINGERPRINT,
                )
                self.assertNotIn(
                    "configured canary found",
                    words,
                    "check_twin_canary opened and read WALL-FOUNDER file through in-tree symlinked parent",
                )
                self.assertEqual((verdict, words), ("FAIL", "changed file evidence unavailable"))

            with self.subTest("absolute_path_inside_root_to_wall_founder"):
                abs_secret = str(secret.resolve())
                verdict, words = fast.check_twin_canary(
                    str(tree),
                    ("base", [("A", abs_secret)], []),
                    FICTIONAL_FINGERPRINT,
                )
                self.assertNotIn(
                    "configured canary found",
                    words,
                    "check_twin_canary opened and read WALL-FOUNDER file via absolute path inside root",
                )
                self.assertEqual((verdict, words), ("FAIL", "changed file evidence unavailable"))

            with self.subTest("embedded_nul_byte_fails_closed_without_os_diagnostic"):
                verdict, words = fast.check_twin_canary(
                    str(tree),
                    ("base", [("A", "notes/bad\x00name.txt")], []),
                    FICTIONAL_FINGERPRINT,
                )
                self.assertEqual((verdict, words), ("FAIL", "changed file evidence unavailable"))

    def test_check_twin_canary_refuses_held_out_canary_in_commit_message(self):
        """Defect 3: Commit messages in `found[2]` bypass `check_twin_canary` (Wall 7)."""
        with tempfile.TemporaryDirectory() as tmp:
            tree = _make_tree(tmp)
            _put(tree, "notes/clean.txt", "fictional clean body\n")
            _git(tree, "add", "notes/clean.txt")
            _git(tree, "commit", "-qm", f"Fictional change citing {FICTIONAL_CANARY}")
            env = dict(os.environ)
            env["TWIN_CANARY_SHA256"] = FICTIONAL_FINGERPRINT
            done = subprocess.run(
                [sys.executable, "-B", CHECK_FAST, "--tree", str(tree)],
                capture_output=True, text=True, env=env,
            )
            self.assertEqual(
                done.returncode,
                1,
                "road/check-fast passed even though a commit message contained the held-out twin canary:\n"
                + done.stdout,
            )
            self.assertIn("FAIL", done.stdout)
            for secret in (FICTIONAL_CANARY, FICTIONAL_FINGERPRINT):
                self.assertNotIn(secret, done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
