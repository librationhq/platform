#!/usr/bin/env python3
"""road/test_scan_attack_1072.py: independent adversarial witnesses for PR #1072 (head 42c491c).

Five failing witnesses targeting road/scan.py on head 42c491ca959516dbdb7cf1a5ca010c7ef52d782e:
  1. Quadratic O(N^2) rescanning in _mask_ci_workspace() / shown() (road/scan.py:67-90).
  2. checked_runner_until skipping a second quoted macOS CI runner traversal (road/scan.py:94-124).
  3. Quoted/escaped traversal bypasses on the exempted macOS CI runner and Ubuntu CI workspace
     prefixes in has_home_path() and _mask_ci_workspace() / shown() (road/scan.py:74-89, 103-123).
  4. Missing path-start boundary and trailing-bracket PATH_START collision in _mask_ci_workspace()
     (road/scan.py:68-89, 136-138).
  5. Dot-prefixed relative parent traversals and host-qualified file:// URIs bypassing PATH_START
     (road/scan.py:30, 41, 46).

Fictional data only; no network, no database, standard library only (Python 3.12+).
    python3 road/test_scan_attack_1072.py"""
import importlib.machinery
import importlib.util
import os
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scan  # noqa: E402

_loader = importlib.machinery.SourceFileLoader("check_fast", os.path.join(HERE, "check-fast"))
fast = importlib.util.module_from_spec(importlib.util.spec_from_loader("check_fast", _loader))
_loader.exec_module(fast)

ACCOUNT = "fictional-alice-1072"
RUNNER = "/".join(("", "Users", "libration-ci"))
CI_WORK = "/".join(("", "home", "runner", "work", ""))
BS = chr(92)


def _own_env():
    return {k: v for k, v in os.environ.items() if k != "GIT_NO_LAZY_FETCH"}


def _git(repo, *args):
    return subprocess.run(
        ["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.edu",
         "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *args],
        capture_output=True, text=True, check=True, env=_own_env(),
    ).stdout.strip()


def _put(root, rel, text=""):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


class _CountingRegex:
    """Deterministic wrapper measuring total character span scanned across regex calls."""

    def __init__(self, compiled):
        self._compiled = compiled
        self.total_span = 0

    def match(self, string, pos=0, endpos=None):
        end = len(string) if endpos is None else endpos
        m = self._compiled.match(string, pos, end)
        self.total_span += (m.end() - pos) if m is not None else max(0, end - pos)
        return m

    def search(self, string, pos=0, endpos=None):
        end = len(string) if endpos is None else endpos
        m = self._compiled.search(string, pos, end)
        self.total_span += (m.end() - pos) if m is not None else max(0, end - pos)
        return m


class ScanAttack1072(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = os.path.realpath(self._tmp.name)

    def _repo(self):
        _git(self.dir, "init", "-q")
        _put(self.dir, "notes.txt", "fictional baseline\n")
        _git(self.dir, "add", "-A")
        _git(self.dir, "commit", "-qm", "base")
        return _git(self.dir, "rev-parse", "HEAD")

    def test_shown_ci_workspace_masking_is_linear_not_quadratic(self):
        """Finding 1 (road/scan.py:67-90): _mask_ci_workspace advances pos by len(_CI_WORK_PREFIX)
        without a checked_until guard, rescanning to end-of-token on every repetition in O(N^2)."""
        small = CI_WORK * 500  # 9,000 chars
        c_sub = _CountingRegex(scan.RUNNER_SUBPATH)
        c_par = _CountingRegex(scan.PARENT_SEG)
        with patch.object(scan, "RUNNER_SUBPATH", c_sub), patch.object(scan, "PARENT_SEG", c_par):
            masked = scan.shown(small, "")
        self.assertEqual(masked, "[ci-workspace]/" * 500)
        # Linear scanning inspects O(N) characters total; O(N^2) inspects ~4.5M chars (> 500 * len).
        self.assertLessEqual(
            c_sub.total_span + c_par.total_span,
            4 * len(small),
            f"quadratic scan in _mask_ci_workspace: scanned {c_sub.total_span + c_par.total_span} chars for len={len(small)}",
        )
        # Also verify direct unpatched shown() stays well under 0.5s on a 90k-char repeated payload.
        large = CI_WORK * 5_000
        t0 = time.perf_counter()
        out = scan.shown(large, "")
        elapsed = time.perf_counter() - t0
        self.assertEqual(out, "[ci-workspace]/" * 5_000)
        self.assertLess(elapsed, 0.5, f"shown() took {elapsed:.3f}s on 90k repeated CI workspace prefix")

    def test_checked_runner_until_does_not_skip_second_quoted_traversal(self):
        """Finding 2 (road/scan.py:94-124): a single scalar checked_runner_until skips a second
        runner match opened by a different quote whose closing quote lies past the first quote."""
        base = self._repo()
        samples = (
            ("double then single", f'"{RUNNER}/a \'{RUNNER}/b" /../{ACCOUNT}/secret\''),
            ("single then double", f"'{RUNNER}/a \"{RUNNER}/b' /../{ACCOUNT}/secret\""),
        )
        for label, sample in samples:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertNotEqual(scan.scan_text("notes.txt", sample), [])
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]")
                self.assertEqual(fast.printable(sample), "[redacted home-directory path]")
                _put(self.dir, "notes.txt", sample + "\n")
                verdict, words = fast.check_scan(self.dir, (base, [("M", "notes.txt")], [sample]))
                self.assertEqual(verdict, "FAIL", words)
                self.assertNotIn(ACCOUNT, words)

    def test_quoted_and_escaped_runner_and_ci_workspace_traversals_are_rejected(self):
        """Finding 3 (road/scan.py:74-89, 103-123): quoted assignments/flags, POSIX backslash-escaped
        spaces, adjacent-quote concatenation, and quoted dotdot segments bypass traversal checks."""
        base = self._repo()
        runner_bypasses = (
            ("quoted env assignment", f'"HOME={RUNNER}/my folder/../{ACCOUNT}/secret"'),
            ("quoted cli flag", f'"--dir={RUNNER}/my folder/../{ACCOUNT}/secret"'),
            ("quoted PATH entry", f'"/usr/bin:{RUNNER}/my folder/../{ACCOUNT}/secret"'),
            ("backslash-escaped space", f"{RUNNER}/my{BS} folder/../{ACCOUNT}/secret"),
            ("adjacent double quotes", f'"{RUNNER}""/../{ACCOUNT}/secret"'),
            ("adjacent double+single quotes", f'"{RUNNER}"\'/../{ACCOUNT}/secret\''),
            ("quoted dotdot segment", f'{RUNNER}/".."' + f"/{ACCOUNT}/secret"),
            ("empty quotes before dotdot", f'{RUNNER}/""/../{ACCOUNT}/secret'),
        )
        for label, sample in runner_bypasses:
            with self.subTest(runner_bypass=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertNotEqual(scan.scan_text("notes.txt", sample), [])
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]")
                _put(self.dir, "notes.txt", sample + "\n")
                verdict, words = fast.check_scan(self.dir, (base, [("M", "notes.txt")], []))
                self.assertEqual(verdict, "FAIL", words)
                self.assertNotIn(ACCOUNT, words)

        ci_shown_bypasses = (
            ("quoted cli flag ci_work", f'"--dir={CI_WORK}my repo/../../{ACCOUNT}/secret"'),
            ("backslash-escaped space ci_work", f"{CI_WORK}my{BS} repo/../../{ACCOUNT}/secret"),
            ("adjacent double quotes ci_work", f'"{CI_WORK}repo""/../../{ACCOUNT}/secret"'),
            ("adjacent double+single ci_work", f'"{CI_WORK}repo"\'/../../{ACCOUNT}/secret\''),
            ("quoted dotdot ci_work", f'{CI_WORK}repo/".."/../{ACCOUNT}/secret'),
        )
        for label, sample in ci_shown_bypasses:
            with self.subTest(ci_shown_bypass=label):
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]")
                self.assertEqual(fast.printable(sample), "[redacted home-directory path]")

        # Safe controls must remain accepted.
        for safe in (f'cp "{RUNNER}/a" ../other', f'cp "HOME={RUNNER}/a" ../other'):
            self.assertFalse(scan.has_home_path(safe), safe)

    def test_ci_workspace_masking_respects_boundaries_and_preserves_benign_urls_and_tracebacks(self):
        """Finding 4 (road/scan.py:68-89, 136-138): _mask_ci_workspace rewrites non-root URLs and
        relative paths, fails to redact file:// and ../ forms, and emits a trailing ']' that
        falsely triggers PATH_START on CI workspaces whose top folder is 'home' or 'users'."""
        benign_url = "https://example.edu" + CI_WORK + "guide"
        benign_rel = "docs" + CI_WORK + "README.md"
        with self.subTest(case="benign_https_url"):
            self.assertEqual(scan.shown(benign_url), benign_url)
            self.assertEqual(fast.printable(benign_url), benign_url)
        with self.subTest(case="benign_relative_path"):
            self.assertEqual(scan.shown(benign_rel), benign_rel)
            self.assertEqual(fast.printable(benign_rel), benign_rel)

        # Non-canonical file:// and relative ../ forms must stay redacted by shown().
        with self.subTest(case="noncanonical_file_uri"):
            self.assertEqual(scan.shown("file://" + CI_WORK + "repo/x.py"), "[redacted home-directory path]")
        with self.subTest(case="noncanonical_relative_parent"):
            self.assertEqual(scan.shown(".." + CI_WORK + "repo/x.py"), "[redacted home-directory path]")

        # Valid Ubuntu CI tracebacks whose checkout folder starts with 'home' or 'users' must stay readable.
        for org in ("home", "users"):
            with self.subTest(case=f"valid_ci_traceback_{org}"):
                frame = f'File "{CI_WORK}{org}/app/test.py", line 1'
                out = scan.shown(frame, "")
                self.assertNotEqual(out, "[redacted home-directory path]", frame)
                self.assertIn(f"{org}/app/test.py", out)

    def test_dot_prefixed_parent_traversal_and_file_uri_hosts_are_rejected(self):
        """Finding 5 (road/scan.py:30, 41, 46): dot-prefixed relative parent traversals and
        host-qualified file:// URIs (127.0.1.1 or RFC 8089 hostnames) bypass PATH_START."""
        base = self._repo()
        bypasses = (
            ("dot-slash parent Users", "/".join((".", "..", "Users", ACCOUNT, "notes.txt"))),
            ("dot-slash double parent home", "/".join((".", "..", "..", "home", ACCOUNT, "notes.txt"))),
            ("Windows dot-backslash parent Users", BS.join((".", "..", "Users", ACCOUNT, "notes.txt"))),
            ("file:// 127.0.1.1 loopback", "file://127.0.1.1" + "/".join(("", "Users", ACCOUNT, "notes.txt"))),
            ("file:// hostname Users", "file://workstation.local" + "/".join(("", "Users", ACCOUNT, "notes.txt"))),
            ("file:// hostname home", "file://workstation.local" + "/".join(("", "home", ACCOUNT, "notes.txt"))),
        )
        for label, sample in bypasses:
            with self.subTest(bypass=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertNotEqual(scan.scan_text("notes.txt", sample), [])
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]")
                _put(self.dir, "notes.txt", sample + "\n")
                verdict, words = fast.check_scan(self.dir, (base, [("M", "notes.txt")], []))
                self.assertEqual(verdict, "FAIL", words)
                self.assertNotIn(ACCOUNT, words)

        # Existing safe control (dot-slash Users without parent traversal) must still pass.
        safe_dot_rel = "/".join((".", "Users", ACCOUNT, "notes.txt"))
        self.assertFalse(scan.has_home_path(safe_dot_rel))


if __name__ == "__main__":
    unittest.main()
