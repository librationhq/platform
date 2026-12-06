#!/usr/bin/env python3
"""road/test_scan_attack_1072_r4.py: independent adversarial witnesses for PR #1072 Round 4 (head b26026b).

Five deterministic failing witnesses targeting road/scan.py on head b26026b2c7d7dcf3588f58e69318b381d6ca527b:
  1. Unescaped `]` in `_UNQUOTED_PLAIN` / `_UNQUOTED_PLAIN_FAST` breaks unquoted span-skipping
     (road/scan.py:67-68, 136-138, 178-186), degrading scans to 1-char steps and breaking
     road/test_checks.py:470's 0.1s budget on both Python 3.14 and 3.12.
  2. Local backward quote guessing in `_opening_quote()` and escaped-quote closing in
     `_has_parent_traversal()` (`q_state == 3`) misparse valid POSIX shell and JSON quote contexts
     (road/scan.py:75-96, 229-269), admitting traversals/leaks and falsely rejecting safe commands.
  3. Absolute, drive-rooted, `file://`, and tilde parent-traversal paths normalizing directly to
     personal home directories bypass `PATH_START` (road/scan.py:31, 41, 44-48).
  4. `-` in `PATH_START`'s negative lookbehind (`road/scan.py:41`) admits personal home paths on
     removed lines of unified diffs and patches (leading hyphen before POSIX, drive, or tilde roots).
  5. Windows WSL2/UNC home paths, backslash-bearing bracketed URLs (`road/scan.py:51`), permissive
     runner lookahead (`road/scan.py:42`), bash brace expansion (`road/scan.py:170-175`), and
     ANSI-C `$'...'` escapes (`road/scan.py:207-212`) bypass `PATH_START` / `_has_parent_traversal`.

Fictional data only; no network, no database, standard library only (Python 3.12+).
    python3 road/test_scan_attack_1072_r4.py"""
import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scan  # noqa: E402

_loader = importlib.machinery.SourceFileLoader("check_fast", os.path.join(HERE, "check-fast"))
fast = importlib.util.module_from_spec(importlib.util.spec_from_loader("check_fast", _loader))
_loader.exec_module(fast)

ACCOUNT = "fictional-alice-1072r4"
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


class _CallCounterRegex:
    """Deterministic wrapper counting regex match calls and non-matching calls."""

    def __init__(self, compiled):
        self._compiled = compiled
        self.calls = 0
        self.misses = 0

    def match(self, string, pos=0, endpos=None):
        self.calls += 1
        m = self._compiled.match(string, pos) if endpos is None else self._compiled.match(string, pos, endpos)
        if m is None:
            self.misses += 1
        return m


class ScanAttack1072Round4(unittest.TestCase):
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

    def _assert_rejected_everywhere(self, base, sample, *, label):
        with self.subTest(case=label):
            self.assertTrue(scan.has_home_path(sample), sample)
            self.assertNotEqual(scan.scan_text("notes.txt", sample), [], sample)
            self.assertEqual(scan.shown(sample), "[redacted home-directory path]", sample)
            self.assertEqual(fast.printable(sample), "[redacted home-directory path]", sample)
            _put(self.dir, "notes.txt", sample + "\n")
            verdict, words = fast.check_scan(self.dir, (base, [("M", "notes.txt")], [sample]))
            self.assertEqual(verdict, "FAIL", words)
            self.assertNotIn(ACCOUNT, words)

    def test_unquoted_plain_regex_matches_plain_spans_without_single_char_degradation(self):
        """Finding 1 (road/scan.py:67-68, 136-138, 178-186): unescaped `]` inside negated char
        classes terminates `_UNQUOTED_PLAIN` and `_UNQUOTED_PLAIN_FAST` early, turning both into
        broken patterns ending in literal `},:]++` that return None on ordinary text."""
        m_plain = scan._UNQUOTED_PLAIN.match("Users")
        self.assertIsNotNone(m_plain, "_UNQUOTED_PLAIN failed to match plain text 'Users'")
        self.assertEqual(m_plain.group(0), "Users")

        span_sample = RUNNER + "/alpha/beta"
        m_fast = scan._UNQUOTED_PLAIN_FAST.match(span_sample)
        self.assertIsNotNone(m_fast, "_UNQUOTED_PLAIN_FAST failed to match plain path span")
        self.assertEqual(m_fast.group(0), span_sample)

        # Deterministic step-count proof: scanning 2,000 plain chars after RUNNER must skip in O(1)
        # regex calls, not 2,001 failing single-character calls.
        c_fast = _CallCounterRegex(scan._UNQUOTED_PLAIN_FAST)
        c_plain = _CallCounterRegex(scan._UNQUOTED_PLAIN)
        with patch.object(scan, "_UNQUOTED_PLAIN_FAST", c_fast), patch.object(scan, "_UNQUOTED_PLAIN", c_plain):
            self.assertFalse(scan.has_home_path(RUNNER + "/" + "a" * 2_000))
        self.assertLessEqual(
            c_fast.calls + c_plain.calls,
            4,
            f"unquoted scan degraded to single-char steps: fast_calls={c_fast.calls} (misses={c_fast.misses})",
        )

        # Repeated runner tokens must skip multi-character words instead of stepping per byte.
        c_fast2 = _CallCounterRegex(scan._UNQUOTED_PLAIN_FAST)
        c_plain2 = _CallCounterRegex(scan._UNQUOTED_PLAIN)
        repeated = ("!" + RUNNER + "/!") * 200  # 4,400 chars
        with patch.object(scan, "_UNQUOTED_PLAIN_FAST", c_fast2), patch.object(scan, "_UNQUOTED_PLAIN", c_plain2):
            self.assertFalse(scan.has_home_path(repeated))
        self.assertEqual(
            c_fast2.misses + c_plain2.misses,
            0,
            f"unquoted plain regex missed on plain chars: fast_misses={c_fast2.misses}, plain_misses={c_plain2.misses}",
        )

    def test_shell_and_json_quote_contexts_do_not_bypass_traversal_or_falsely_reject_safe_paths(self):
        """Finding 2 (road/scan.py:75-96, 229-269): `_opening_quote()` backward guessing and
        `q_state == 3` escaped-quote handling misparse nested opposite quotes, stop characters
        inside quoted strings, JSON-encoded escaped quotes, and closing quotes before runner paths."""
        base = self._repo()
        runner_bypasses = (
            ("dquote with apostrophes", f"\"a'b={RUNNER}/c'd folder/../{ACCOUNT}/secret\""),
            ("squote with inner dquotes", f"'X=\"{RUNNER}/a\" folder/../{ACCOUNT}/secret'"),
            ("dquote comma-separated flag", f'"--paths=/tmp,{RUNNER}/my folder/../{ACCOUNT}/secret"'),
            ("dquote semicolon-separated PATH", f'"PATH=/tmp;{RUNNER}/my folder/../{ACCOUNT}/secret"'),
            ("dquote with inner escaped quotes", f'"foo{BS}"{RUNNER}/a{BS}" /../{ACCOUNT}/secret"'),
            ("JSON-encoded dquote with escaped quote",
             json.dumps({"cmd": f'cat "{RUNNER}/a{BS}" /../{ACCOUNT}/secret"'})),
        )
        for label, sample in runner_bypasses:
            self._assert_rejected_everywhere(base, sample, label=label)

        ci_shown_bypasses = (
            ("CI_WORK dquote apostrophes", f"\"a'b={CI_WORK}c'd repo/../../{ACCOUNT}/secret\""),
            ("CI_WORK squote inner dquotes", f"'X=\"{CI_WORK}a\" repo/../../{ACCOUNT}/secret'"),
            ("CI_WORK dquote comma flag", f'"--paths=/tmp,{CI_WORK}my repo/../../{ACCOUNT}/secret"'),
            ("CI_WORK dquote semicolon PATH", f'"PATH=/tmp;{CI_WORK}my repo/../../{ACCOUNT}/secret"'),
            ("CI_WORK JSON error message with spaces",
             f'{{"error": "failed at {CI_WORK}my repo/../../{ACCOUNT}/secret"}}'),
            ("CI_WORK dquote inner escaped quotes", f'"foo{BS}"{CI_WORK}a{BS}" /../../{ACCOUNT}/secret"'),
            ("CI_WORK JSON-encoded escaped quote",
             json.dumps({"cmd": f'cat "{CI_WORK}a{BS}" /../../{ACCOUNT}/secret"'})),
        )
        for label, sample in ci_shown_bypasses:
            with self.subTest(ci_shown_bypass=label):
                out_shown = scan.shown(sample, "")
                out_print = fast.printable(sample)
                self.assertEqual(out_shown, "[redacted home-directory path]", out_shown)
                self.assertEqual(out_print, "[redacted home-directory path]", out_print)
                self.assertNotIn(ACCOUNT, out_shown)

        # Safe shell commands with a closing quote immediately before `:RUNNER` or `=RUNNER` must pass.
        safe_commands = (
            ("closing dquote colon PATH", f'PATH="$HOME":{RUNNER}/bin ./../other'),
            ("closing dquote eq arg", f'cp "foo"={RUNNER}/a ./../other'),
        )
        for label, safe in safe_commands:
            with self.subTest(safe_command=label):
                self.assertFalse(scan.has_home_path(safe), safe)
                self.assertEqual(scan.scan_text("notes.txt", safe), [], safe)
                _put(self.dir, "notes.txt", safe + "\n")
                verdict, words = fast.check_scan(self.dir, (base, [("M", "notes.txt")], []))
                self.assertEqual(verdict, "ok", words)

    def test_absolute_drive_file_uri_and_tilde_parent_traversals_are_rejected(self):
        """Finding 3 (road/scan.py:31, 41, 44-48): absolute, drive-rooted, `file://`, and tilde
        paths traversing via parent segments into personal home directories bypass PATH_START."""
        base = self._repo()
        bypasses = (
            ("root parent Users", "/".join(("", "..", "Users", ACCOUNT, "notes.txt"))),
            ("root parent home", "/".join(("", "..", "home", ACCOUNT, "notes.txt"))),
            ("abs Users parent Users", "/".join(("", "Users", "..", "Users", ACCOUNT, "notes.txt"))),
            ("abs home parent home", "/".join(("", "home", "..", "home", ACCOUNT, "notes.txt"))),
            ("abs tmp parent Users", "/".join(("", "tmp", "..", "Users", ACCOUNT, "notes.txt"))),
            ("abs var parent home", "/".join(("", "var", "..", "home", ACCOUNT, "notes.txt"))),
            ("Win drive parent Users", BS.join(("C:", "..", "Users", ACCOUNT, "notes.txt"))),
            ("Win Users parent Users", BS.join(("C:", "Users", "..", "Users", ACCOUNT, "notes.txt"))),
            ("Win Temp parent Users", BS.join(("C:", "Temp", "..", "Users", ACCOUNT, "notes.txt"))),
            ("WSL Users parent Users", "/".join(("", "mnt", "c", "Users", "..", "Users", ACCOUNT, "notes.txt"))),
            ("APFS Users parent Users",
             "/".join(("", "System", "Volumes", "Data", "Users", "..", "Users", ACCOUNT, "notes.txt"))),
            ("file URI root parent Users", "file://" + "/".join(("", "..", "Users", ACCOUNT, "notes.txt"))),
            ("file URI localhost parent Users", "file://localhost" + "/".join(("", "..", "Users", ACCOUNT, "notes.txt"))),
            ("tilde double parent Users", "/".join(("~", "..", "..", "Users", ACCOUNT, "notes.txt"))),
            ("tilde double parent home", "/".join(("~", "..", "..", "home", ACCOUNT, "notes.txt"))),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(base, sample, label=label)

        # Also verify a symlink whose target uses absolute parent traversal is caught by scan_change.
        link_rel = "links/traversal.link"
        os.makedirs(os.path.join(self.dir, "links"), exist_ok=True)
        os.symlink("/".join(("", "Users", "..", "Users", ACCOUNT, "notes.txt")), os.path.join(self.dir, link_rel))
        found = scan.scan_change(self.dir, [("A", link_rel)])
        self.assertNotEqual(found, [], "symlink target with absolute parent traversal bypassed scan_change")
        self.assertNotIn(ACCOUNT, " ".join(found))

        # Safe controls must remain accepted.
        for safe in (
            "https://example.edu/foo/../" + "/".join(("home", ACCOUNT)),
            "/".join(("", "home", "..", "etc")),
            BS.join(("C:", "Users", "..", "Windows")),
            "~/Work/repo/file.py",
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

    def test_unified_diff_removed_lines_with_leading_hyphen_are_rejected(self):
        """Finding 4 (road/scan.py:41): `-` in `(?<![\\w./\\\\~-])` causes removed lines of
        unified diffs and patches to pass scan_text, has_home_path, shown, and check_scan."""
        base = self._repo()
        bypasses = (
            ("diff leading hyphen Users", "-" + "/".join(("", "Users", ACCOUNT, "notes.txt"))),
            ("diff leading hyphen home", "-" + "/".join(("", "home", ACCOUNT, "notes.txt"))),
            ("diff leading hyphen Win drive", "-" + BS.join(("C:", "Users", ACCOUNT, "notes.txt"))),
            ("diff leading hyphen tilde user", "-~" + ACCOUNT + "/notes.txt"),
            ("diff leading hyphen parent Users", "-" + "/".join(("..", "Users", ACCOUNT, "notes.txt"))),
            ("double hyphen Users", "--" + "/".join(("", "Users", ACCOUNT, "notes.txt"))),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(base, sample, label=label)

        # Relative hyphenated folder names must remain accepted.
        safe_rel = "/".join(("my-docs", "Users", ACCOUNT, "notes.txt"))
        self.assertFalse(scan.has_home_path(safe_rel), safe_rel)

    def test_wsl2_unc_bracketed_url_runner_suffix_brace_and_ansi_c_bypasses_are_rejected(self):
        """Finding 5 (road/scan.py:42, 48, 51, 170-175, 207-212): WSL2/UNC home paths,
        backslash-bearing bracketed URLs, permissive runner lookahead, bash brace expansion,
        and ANSI-C `$'...'` escapes bypass PATH_START / `_has_parent_traversal`."""
        base = self._repo()
        bypasses = (
            ("WSL2 wsl.localhost UNC", (BS * 2) + BS.join(("wsl.localhost", "Ubuntu", "home", ACCOUNT, "notes.txt"))),
            ("WSL2 wsl$ UNC", (BS * 2) + BS.join(("wsl$", "Ubuntu", "home", ACCOUNT, "notes.txt"))),
            ("WSL2 wsl.localhost forward", "//" + "/".join(("wsl.localhost", "Ubuntu", "home", ACCOUNT, "notes.txt"))),
            ("WSL2 wsl$ forward", "//" + "/".join(("wsl$", "Ubuntu", "home", ACCOUNT, "notes.txt"))),
            ("Win admin share UNC", (BS * 2) + BS.join(("localhost", "c$", "Users", ACCOUNT, "notes.txt"))),
            ("Win extended UNC", (BS * 2) + "?" + BS + BS.join(("UNC", "localhost", "c$", "Users", ACCOUNT, "notes.txt"))),
            ("bracketed URL swallowing Win path", "http://[" + BS.join(("C:", "Users", ACCOUNT)) + "]/x"),
            ("URL userinfo swallowing Win path", "http://" + BS.join(("C:", "Users", ACCOUNT)) + "@[::1]/x"),
            ("runner + suffix lookalike", f"{RUNNER}+personal/notes.txt"),
            ("runner @ suffix lookalike", f"{RUNNER}@work/notes.txt"),
            ("bash brace expansion runner", f"{RUNNER}/{{a,../{ACCOUNT}/secret}}"),
            ("ANSI-C $'...' escaped squote runner", f"$'{RUNNER}/a{BS}' /../{ACCOUNT}/secret'"),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(base, sample, label=label)

        for label, sample in (
            ("bash brace expansion CI_WORK to runner ssh", f"{CI_WORK}{{a,../.ssh/id}}"),
            ("ANSI-C $'...' escaped squote CI_WORK", f"$'{CI_WORK}a{BS}' /../../{ACCOUNT}/secret'"),
        ):
            with self.subTest(ci_shown_bypass=label):
                out = scan.shown(sample, "")
                self.assertEqual(out, "[redacted home-directory path]", out)
                self.assertEqual(fast.printable(sample), "[redacted home-directory path]")
                self.assertNotIn(ACCOUNT, out)

        # Safe IPv6 bracket URL and valid CI runner path must remain accepted.
        self.assertFalse(scan.has_home_path("https://[2001:db8::1]/" + "/".join(("home", ACCOUNT))))
        self.assertFalse(scan.has_home_path(RUNNER + "/stage-macos.sh"))


if __name__ == "__main__":
    unittest.main()
