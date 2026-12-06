#!/usr/bin/env python3
"""road/test_scan_attack_1072_r6_v1.py: independent adversarial witnesses for PR #1072 Round 6 (head b12183a).

Four deterministic failing witnesses targeting road/scan.py on head b12183ae35a1e95f54a9b5a77351f6befba77a3b:
  1. Quadratic O(N^2) thrashing in `_inner_opposite_quote` (road/scan.py:312-362): single-slot
     `cache[1] == outer_state` invalidates on alternating JSON `\"` states (`_Q_ESC_DQUOTE` /
     `_Q_DQUOTE`) while `j -= 2` rescans backward to index 0 across both `has_home_path()` and
     `_mask_ci_workspace()` / `shown()`.
  2. `safe_seen` 1-bit `in_brace` memoization poisoning and dropped `brace_stack` on quoted
     line-break exits in `_has_parent_traversal` (road/scan.py:392-405, 602-603, 684-685),
     suppressing genuine `,./` and `{..,...}` parent traversals across `has_home_path()` and
     `shown()`.
  3. Quote/escape/JSON/Python context desynchronization in `_QuoteScanner` and
     `_has_parent_traversal` (road/scan.py:137-157, 194-255, 601-751): unquoted runner/CI
     paths in JSON strings, pretty-printed/typed JSON arrays, embedded `bash -c` commands,
     POSIX shell single-quoted trailing backslashes, and valid Python 4-quote triple-quoted
     strings bypass traversal detection in `has_home_path`, `scan_text`, `shown`,
     `check-fast`, and `decide.attack`.
  4. Remaining `_NON_FILE_URL` delimiter and colon-triple-slash (`:///`) blind spots plus
     standard ANSI ITU-T T.416 colon-SGR / CSI erase-cursor sequences, RFC 8259 JSON
     `\\f`/`\\b`/`\\/` escapes, forward/mixed-slash SMB UNC shares, backslash `file://` UNC
     hosts, Java `file:/C%3A/`, percent-encoded UTF-8 `file://` usernames, Windows NT
     `\\Device\\HarddiskVolume...`, and POSIX backslash-escaped usernames/dots bypass
     `PATH_START` (road/scan.py:30-83).

Fictional data only; no network, no database, standard library only (Python 3.12+).
    python3 road/test_scan_attack_1072_r6_v1.py"""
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
import decide  # noqa: E402
import scan  # noqa: E402

_loader = importlib.machinery.SourceFileLoader("check_fast", os.path.join(HERE, "check-fast"))
fast = importlib.util.module_from_spec(importlib.util.spec_from_loader("check_fast", _loader))
_loader.exec_module(fast)

ACCOUNT = "fictional-alice-1072r6"
RUNNER = "/".join(("", "Users", "libration-ci"))
CI_WORK = "/".join(("", "home", "runner", "work", ""))
USERS_PATH = "/".join(("", "Users", ACCOUNT, "secret.txt"))
HOME_PATH = "/".join(("", "home", ACCOUNT, "secret.txt"))
BS = chr(92)
WIN_PATH = BS.join(("C:", "Users", ACCOUNT, "secret.txt"))
SHA = "b" * 40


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


def _count_inner_opposite_quote_steps(fn, payload):
    """Deterministically count Python line events inside scan._inner_opposite_quote."""
    orig = scan._inner_opposite_quote
    steps = [0]

    def tracer(frame, event, arg):
        if event == "line":
            steps[0] += 1
        return tracer

    def wrapped(*args, **kwargs):
        old = sys.gettrace()
        sys.settrace(tracer)
        try:
            return orig(*args, **kwargs)
        finally:
            sys.settrace(old)

    with patch.object(scan, "_inner_opposite_quote", wrapped):
        res = fn(payload)
    return steps[0], res


class ScanAttack1072Round6V1(unittest.TestCase):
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

    def _assert_decide_redacts(self, sample, token):
        st = [{
            "context": "attack",
            "state": "failure",
            "description": sample,
            "creator": {"login": "reviewer-bot"},
            "url": f"https://api.github.com/repos/o/r/statuses/{SHA}",
        }]
        _ok, summary = decide.attack(True, False, st, ("", True), SHA, "maker")
        self.assertNotIn(token, summary)
        self.assertIn("[redacted home-directory path]", summary)

    def _assert_rejected_everywhere(self, base, sample, *, label, check_decide=False, token=ACCOUNT):
        with self.subTest(case=label):
            self.assertTrue(scan.has_home_path(sample), sample)
            self.assertNotEqual(scan.scan_text("notes.txt", sample), [], sample)
            self.assertEqual(scan.shown(sample), "[redacted home-directory path]", sample)
            self.assertEqual(fast.printable(sample), "[redacted home-directory path]", sample)
            _put(self.dir, "notes.txt", sample + "\n")
            verdict, words = fast.check_scan(self.dir, (base, [("M", "notes.txt")], [sample]))
            self.assertEqual(verdict, "FAIL", words)
            self.assertNotIn(token, words)
            if check_decide:
                self._assert_decide_redacts(sample, token)

    def test_inner_opposite_quote_is_linear_not_quadratic_on_alternating_json_quotes(self):
        """Finding 1 (road/scan.py:312-362): single-slot `cache[1] == outer_state` in
        `_inner_opposite_quote` thrashes when JSON `\"` toggles `_Q_ESC_DQUOTE` / `_Q_DQUOTE`,
        causing `j -= 2` to walk back to index 0 on every alternating match in O(N^2) steps."""
        # Alternating escaped quotes inside a single JSON string token (no spaces) for RUNNER.
        p100 = '{"x":"' + (BS + '"' + RUNNER + "/a") * 100 + '"}'
        p200 = '{"x":"' + (BS + '"' + RUNNER + "/a") * 200 + '"}'
        s100, r100 = _count_inner_opposite_quote_steps(scan.has_home_path, p100)
        s200, r200 = _count_inner_opposite_quote_steps(scan.has_home_path, p200)
        self.assertFalse(r100)
        self.assertFalse(r200)
        # Strictly O(N) backward scan executes O(len) line events with ~2x doubling ratio;
        # O(N^2) thrashing executes ~1.77M line events on 4,608 chars (ratio ~4.03x).
        self.assertLessEqual(
            s200,
            40 * len(p200),
            f"quadratic scan in _inner_opposite_quote (has_home_path): {s200} events for len={len(p200)} "
            f"(2x ratio={s200 / max(s100, 1):.2f}x)",
        )
        self.assertLess(
            s200 / max(s100, 1),
            2.6,
            f"superlinear growth in _inner_opposite_quote (has_home_path): {s100} -> {s200} "
            f"(ratio={s200 / max(s100, 1):.2f}x)",
        )

        # Identical O(N^2) blowup through _mask_ci_workspace() / shown() on CI_WORK.
        ci100 = '{"x":"' + (BS + '"' + CI_WORK + "a") * 100 + '"}'
        ci200 = '{"x":"' + (BS + '"' + CI_WORK + "a") * 200 + '"}'
        cs100, _ = _count_inner_opposite_quote_steps(lambda s: scan.shown(s, ""), ci100)
        cs200, _ = _count_inner_opposite_quote_steps(lambda s: scan.shown(s, ""), ci200)
        self.assertLessEqual(
            cs200,
            40 * len(ci200),
            f"quadratic scan in _inner_opposite_quote (shown): {cs200} events for len={len(ci200)} "
            f"(2x ratio={cs200 / max(cs100, 1):.2f}x)",
        )
        self.assertLess(
            cs200 / max(cs100, 1),
            2.6,
            f"superlinear growth in _inner_opposite_quote (shown): {cs100} -> {cs200} "
            f"(ratio={cs200 / max(cs100, 1):.2f}x)",
        )

    def test_brace_automaton_safe_seen_poisoning_and_quoted_break_do_not_drop_dotdot(self):
        """Finding 2 (road/scan.py:392-405, 602-603, 684-685): `safe_seen` compresses `brace_stack`
        into a single `in_brace` bit, letting an earlier match with `frame[0] == _SEG_OTHER`
        poison a later match with `frame[0] == _SEG_DOT` at the same offset; and quoted `\\r`/`\\n`
        returns omit checking `brace_stack` for previously accumulated `_SEG_DOTDOT` branches."""
        base = self._repo()
        # Control proves the suffix itself is already detected as a traversal without Match 1.
        ctrl_runner = f'{RUNNER}/ok \'{RUNNER}/1"a{{"""\'/.{{c"e"""d,./{ACCOUNT}/secret}}'
        poisoned_runner = f'{RUNNER}/ok "{RUNNER}/0 \'{RUNNER}/1"a{{"""\'/.{{c"e"""d,./{ACCOUNT}/secret}}'
        self.assertTrue(scan.has_home_path(ctrl_runner), "control must be detected")
        self._assert_rejected_everywhere(
            base, poisoned_runner, label="safe_seen 1-bit in_brace poisoning (runner)", check_decide=True,
        )

        # Identical safe_seen memoization poisoning in _mask_ci_workspace() / shown().
        ctrl_ci = f'{CI_WORK}ok \'{CI_WORK}1"a{{"""\'/.{{c"e"""d,./.ssh/id_rsa}}'
        poisoned_ci = f'{CI_WORK}ok "{CI_WORK}0 \'{CI_WORK}1"a{{"""\'/.{{c"e"""d,./.ssh/id_rsa}}'
        self.assertEqual(scan.shown(ctrl_ci, ""), "[redacted home-directory path]")
        with self.subTest(case="safe_seen 1-bit in_brace poisoning (CI_WORK shown)"):
            self.assertEqual(scan.shown(poisoned_ci, ""), "[redacted home-directory path]")
            self.assertEqual(fast.printable(poisoned_ci), "[redacted home-directory path]")
            self._assert_decide_redacts(poisoned_ci, ".ssh/id_rsa")

        # Quoted CR/LF early exits drop `_SEG_DOTDOT` accumulated in `brace_stack`.
        cr_runner = f'{RUNNER}/{{..,"a\r"}}/{ACCOUNT}/secret'
        self._assert_rejected_everywhere(
            base, cr_runner, label="brace_stack dropped on quoted CR (runner)", check_decide=True,
        )
        lf_runner = f'{RUNNER}/{{..,"a\n"}}/{ACCOUNT}/secret'
        with self.subTest(case="brace_stack dropped on quoted LF (runner has_home_path/shown)"):
            self.assertTrue(scan.has_home_path(lf_runner), lf_runner)
            self.assertEqual(scan.shown(lf_runner), "[redacted home-directory path]")

        for label, sample in (
            ("brace_stack dropped on quoted CR (CI_WORK)", f'{CI_WORK}{{..,"a\r"}}/.ssh/id_rsa'),
            ("brace_stack dropped on quoted LF (CI_WORK)", f'{CI_WORK}{{..,"a\n"}}/.ssh/id_rsa'),
        ):
            with self.subTest(case=label):
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")
                self._assert_decide_redacts(sample, ".ssh/id_rsa")

    def test_json_shell_posix_squote_and_python_quad_quote_traversals_are_rejected(self):
        """Finding 3 (road/scan.py:137-157, 194-255, 601-751): unquoted paths in JSON strings,
        pretty-printed/typed JSON arrays, embedded `bash -c` strings, POSIX shell single-quoted
        trailing backslashes, and valid Python 4-quote triple-quoted strings bypass traversal
        detection in both `has_home_path` and `shown`."""
        base = self._repo()
        runner_bypasses = (
            ("JSON unquoted runner + escaped dot", json.dumps({"cmd": f"cat {RUNNER}/a/.{BS}./{ACCOUNT}/secret"})),
            ("JSON unquoted runner + dquoted dotdot", json.dumps({"cmd": f'cat {RUNNER}/a/".."/{ACCOUNT}/secret'})),
            ("JSON unquoted runner + squoted dotdot", json.dumps({"cmd": f"cat {RUNNER}/a/'..'/{ACCOUNT}/secret"})),
            ("JSON unquoted runner + brace dotdot", json.dumps({"cmd": f"cat {RUNNER}/{{a,../{ACCOUNT}/secret}}"})),
            ("JSON unquoted runner + split brace pre", json.dumps({"cmd": f"cat {RUNNER}/.{{a,.}}/{ACCOUNT}/secret"})),
            ("JSON unquoted runner + split brace post", json.dumps({"cmd": f"cat {RUNNER}/{{a,.}}./{ACCOUNT}/secret"})),
            ("JSON unquoted runner + empty quotes dotdot", json.dumps({"cmd": f'cat {RUNNER}/a/""../{ACCOUNT}/secret'})),
            ("JSON pretty-printed array line2 escaped dot",
             json.dumps([f'cat "{RUNNER}/a"/.{BS}./{ACCOUNT}/secret'], indent=2).splitlines()[1]),
            ("JSON array after int + escaped dot", json.dumps([1, f'cat "{RUNNER}/a"/.{BS}./{ACCOUNT}/secret'])),
            ("JSON array after bool + escaped dot", json.dumps([True, f'cat "{RUNNER}/a"/.{BS}./{ACCOUNT}/secret'])),
            ("JSON array after null + escaped dot", json.dumps([None, f'cat "{RUNNER}/a"/.{BS}./{ACCOUNT}/secret'])),
            ("bash -c dquote with squoted dotdot", f'bash -c "cat {RUNNER}/a/\'..\'/{ACCOUNT}/secret"'),
            ("bash -c dquote with brace dotdot", f'bash -c "cat {RUNNER}/{{a,../{ACCOUNT}/secret}}"'),
            ("bash -c squote with dquoted dotdot", f"bash -c 'cat {RUNNER}/a/\"..\"/{ACCOUNT}/secret'"),
            ("bash -c squote with brace dotdot", f"bash -c 'cat {RUNNER}/{{a,../{ACCOUNT}/secret}}'"),
            ("bash -c squote with escaped dot", f"bash -c 'cat {RUNNER}/a/.{BS}./{ACCOUNT}/secret'"),
            ("POSIX squote trailing bs before quoted runner",
             f"tr '{BS}' '/' '{RUNNER}/my dir/../{ACCOUNT}/secret'"),
            ("POSIX squote C:\\ before quoted runner",
             f"echo 'C:{BS}' '{RUNNER}/my dir/../{ACCOUNT}/secret'"),
            ("POSIX squote trailing bs + dquoted dotdot",
             f"""cat '{RUNNER}/a{BS}'/".."/".."/{ACCOUNT}/secret"""),
            ("Python 4-quote triple dquote before runner",
             f's = """hello""""; p = "{RUNNER}/my dir/../{ACCOUNT}/secret"'),
            ("Python 4-quote triple squote before runner",
             f"s = '''hello''''; p = '{RUNNER}/my dir/../{ACCOUNT}/secret'"),
        )
        for label, sample in runner_bypasses:
            self._assert_rejected_everywhere(
                base, sample, label=label,
                check_decide=(label in (
                    "JSON unquoted runner + escaped dot",
                    "POSIX squote trailing bs before quoted runner",
                    "Python 4-quote triple dquote before runner",
                )),
            )

        ci_bypasses = (
            ("CI JSON unquoted + escaped dot",
             json.dumps({"cmd": f"cat {CI_WORK}a/.{BS}./.{BS}./{ACCOUNT}/secret"})),
            ("CI JSON unquoted + dquoted dotdot",
             json.dumps({"cmd": f'cat {CI_WORK}a/".."/".."/{ACCOUNT}/secret'})),
            ("CI JSON unquoted + brace dotdot",
             json.dumps({"cmd": f"cat {CI_WORK}{{a,../{ACCOUNT}/id_rsa}}"})),
            ("CI JSON pretty-printed array line2",
             json.dumps([f'cat "{CI_WORK}a"/.{BS}./.{BS}./{ACCOUNT}/secret'], indent=2).splitlines()[1]),
            ("CI JSON array after int",
             json.dumps([1, f'cat "{CI_WORK}a"/.{BS}./.{BS}./{ACCOUNT}/secret'])),
            ("CI bash -c dquote with brace dotdot",
             f'bash -c "cat {CI_WORK}{{a,../{ACCOUNT}/id_rsa}}"'),
            ("CI bash -c squote with dquoted dotdot",
             f"bash -c 'cat {CI_WORK}a/\"..\"/\"..\"/{ACCOUNT}/secret'"),
            ("CI POSIX squote trailing bs",
             f"tr '{BS}' '/' '{CI_WORK}my repo/../../{ACCOUNT}/secret'"),
            ("CI Python 4-quote triple dquote",
             f's = """hello""""; p = "{CI_WORK}my repo/../../{ACCOUNT}/secret"'),
            ("CI Python 4-quote triple squote",
             f"s = '''hello''''; p = '{CI_WORK}my repo/../../{ACCOUNT}/secret'"),
        )
        for label, sample in ci_bypasses:
            with self.subTest(ci_shown_bypass=label):
                out_shown = scan.shown(sample, "")
                out_print = fast.printable(sample)
                self.assertEqual(out_shown, "[redacted home-directory path]", out_shown)
                self.assertEqual(out_print, "[redacted home-directory path]", out_print)
                self.assertNotIn(ACCOUNT, out_shown)
                if label in ("CI JSON unquoted + brace dotdot", "CI Python 4-quote triple dquote"):
                    self._assert_decide_redacts(sample, ACCOUNT)

        # Safe controls must remain accepted.
        for safe in (
            f'cp "{RUNNER}/a" ../other',
            json.dumps({"cmd": f'cp "{RUNNER}/a" ../other'}),
            json.dumps({"cmd": f"cp '{RUNNER}/a' ../other"}),
            f's = """hello""""; p = "{RUNNER}/a"  # ../other',
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

    def test_non_file_url_ansi_csi_json_unc_file_uri_and_shell_home_paths_are_rejected(self):
        """Finding 4 (road/scan.py:30-83): `_NON_FILE_URL` host omits `=`, path consumes drive
        letter before `:\\Users\\...`, `_POSIX_ROOT` blocks `:///Users/...`, `_ANSI_SGR` misses
        ITU-T T.416 colon-SGR / CSI erase-cursor / `\\033[` / `\\e[` / mid-path SGR, JSON
        `\\f`/`\\b`/`\\/` tilde escapes, forward/mixed SMB UNC, backslash `file://` UNC, Java
        `file:/C%3A/`, percent-encoded UTF-8 `file://` usernames, Windows `\\Device\\HarddiskVolume`,
        and POSIX backslash-escaped usernames/dots bypass `PATH_START`."""
        base = self._repo()
        bypasses = (
            # _NON_FILE_URL and colon-triple-slash blind spots
            ("https host = POSIX", f"https://example.edu={USERS_PATH}"),
            ("https path - Win drive bs", f"https://example.edu/api-{WIN_PATH}"),
            ("https path / file URI", f"https://example.edu/file://{USERS_PATH}"),
            ("https path - file URI", f"https://example.edu/api-file://{USERS_PATH}"),
            ("vscode-file:///Users", f"vscode-file://{USERS_PATH}"),
            ("colon triple-slash ///Users", f"://{USERS_PATH}"),
            # ANSI ITU-T T.416 colon-SGR, CSI erase/cursor, escaped ANSI, mid-path color
            ("ANSI ITU colon RGB SGR Users", f"\x1b[38:2::255:0:0m{USERS_PATH}\x1b[0m"),
            ("ANSI ITU colon 256 SGR home", f"\x1b[38:5:196m{HOME_PATH}\x1b[0m"),
            ("ANSI curly underline SGR Users", f"\x1b[4:3m{USERS_PATH}\x1b[0m"),
            ("JSON \\u001b colon RGB SGR Users", json.dumps({"log": f"\x1b[38:2:255:0:0m{USERS_PATH}"})),
            ("ANSI CSI erase-line 2K Users", f"\x1b[2K{USERS_PATH}"),
            ("ANSI CSI erase-line K home", f"\x1b[K{HOME_PATH}"),
            ("ANSI CSI cursor-col 1G Users", f"\x1b[1G{USERS_PATH}"),
            ("ANSI CSI show-cursor ?25h Users", f"\x1b[?25h{USERS_PATH}"),
            ("ANSI CSI 2K before ../Users", f"\x1b[2K" + "/".join(("..", "Users", ACCOUNT, "x.txt"))),
            ("ANSI colon SGR before ../Users", "\x1b[38:2:255:0:0m" + "/".join(("..", "Users", ACCOUNT, "x.txt"))),
            ("escaped octal \\033[31m Users", f"{BS}033[31m{USERS_PATH}{BS}033[0m"),
            ("escaped \\e[31m Users", f"{BS}e[31m{USERS_PATH}{BS}e[0m"),
            ("ANSI SGR mid-path colored username",
             "/".join(("", "Users", f"\x1b[01;31m{ACCOUNT}\x1b[0m", "secret.txt"))),
            # RFC 8259 JSON \f / \b / tilde \/ escapes
            ("JSON escaped form-feed \\f Users", json.dumps({"log": "page\f" + USERS_PATH})),
            ("JSON escaped backspace \\b Users", json.dumps({"log": "err\b" + USERS_PATH})),
            ("JSON escaped form-feed \\f parent Users",
             json.dumps({"log": "err\f" + "/".join(("..", "Users", ACCOUNT, "x.txt"))})),
            ("JSON RFC 8259 escaped slashes tilde",
             '{"path": "~' + ACCOUNT + BS + "/work" + BS + '/repo"}'),
            # SMB/UNC, file://, Windows NT Device, and POSIX shell forms
            ("forward-slash SMB UNC Users", "//" + "/".join(("fileserver", "Users", ACCOUNT, "notes.txt"))),
            ("forward-slash SMB UNC home", "//" + "/".join(("fileserver", "home", ACCOUNT, "notes.txt"))),
            ("mixed-slash SMB UNC Users", (BS * 2) + "/".join(("fileserver", "Users", ACCOUNT, "notes.txt"))),
            ("mixed-slash SMB UNC home", (BS * 2) + "/".join(("fileserver", "home", ACCOUNT, "notes.txt"))),
            ("file:// host backslash Users", "file://" + BS.join(("fileserver", "Users", ACCOUNT, "notes.txt"))),
            ("file:// host backslash home", "file://" + BS.join(("fileserver", "home", ACCOUNT, "notes.txt"))),
            ("Java single-slash file:/C%3A/Users", "file:/" + "/".join(("C%3A", "Users", ACCOUNT, "notes.txt"))),
            ("Windows NT Device HarddiskVolume",
             BS + BS.join(("Device", "HarddiskVolume3", "Users", ACCOUNT, "x.txt"))),
            ("POSIX bs-escaped username Users", "/".join(("", "Users", BS + ACCOUNT, "secret.txt"))),
            ("POSIX bs-escaped username home", "/".join(("", "home", BS + ACCOUNT, "secret.txt"))),
            ("POSIX quotes+brace username", "/".join(("", "Users", '""{libration-ci,' + ACCOUNT + "}", "secret.txt"))),
            ("POSIX brace with escaped space",
             "/".join(("", "Users", "{my" + BS + " user," + ACCOUNT + "}", "secret.txt"))),
            ("POSIX relative parent bs-escaped dot", "/".join(("." + BS + ".", "Users", ACCOUNT, "secret.txt"))),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(
                base, sample, label=label,
                check_decide=(label in (
                    "https host = POSIX",
                    "ANSI ITU colon RGB SGR Users",
                    "forward-slash SMB UNC Users",
                    "POSIX bs-escaped username Users",
                )),
            )

        # Percent-encoded UTF-8 / ASCII usernames in file:// URIs.
        for label, sample, token in (
            ("file:// UTF-8 pct-encoded user", "file://" + "/".join(("", "Users", "%E5%BC%A0%E4%B8%89", "notes.txt")), "%E5%BC%A0"),
            ("file:// ASCII pct-encoded user", "file://" + "/".join(("", "Users", "%61lice", "notes.txt")), "%61lice"),
        ):
            self._assert_rejected_everywhere(base, sample, label=label, check_decide=True, token=token)

        # Verify symlink target bypasses scan_change too.
        with self.subTest(symlink="mixed-slash SMB UNC symlink target"):
            link_rel = "links/smb_mixed.link"
            os.makedirs(os.path.join(self.dir, "links"), exist_ok=True)
            os.symlink((BS * 2) + "/".join(("fileserver", "Users", ACCOUNT, "notes.txt")), os.path.join(self.dir, link_rel))
            found = scan.scan_change(self.dir, [("A", link_rel)])
            self.assertNotEqual(found, [], "mixed-slash SMB UNC symlink target bypassed scan_change")
            self.assertNotIn(ACCOUNT, " ".join(found))

        # Safe controls must remain accepted.
        for safe in (
            "https://example.edu" + HOME_PATH,
            "https://[2001:db8::1]" + HOME_PATH,
            "https://example.edu/~" + ACCOUNT + "/notes.txt",
            "/".join((".", "Users", ACCOUNT, "notes.txt")),
            "/".join(("docs", "Users", ACCOUNT, "notes.txt")),
            RUNNER + "/stage-macos.sh",
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)


if __name__ == "__main__":
    unittest.main()
