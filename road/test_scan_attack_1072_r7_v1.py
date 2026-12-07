#!/usr/bin/env python3
"""road/test_scan_attack_1072_r7_v1.py: independent adversarial witnesses for PR #1072 Round 7 (head f6bf949).

Four deterministic failing witnesses targeting road/scan.py on head f6bf949b44cb02d9e9f7c910a9cef42c6fcd5690:
  1. `_has_parent_traversal` and `has_dot_risk_from` (road/scan.py:148-153, 205-216, 457-475):
     `seg == _SEG_DOT` short-circuits past `_DOT_SPLIT_RE` when `end > ctx.last_dot1`, admitting
     POSIX shell bracket globs (`/.[[:punct:]]/`, `/.[!a]/`) and variable/command substitutions
     (`/.$DOT/`, `/.$(printf %c 46)/`); `?` is missing from `_NON_PLAIN`/`_UNQUOTED_PLAIN_FAST`
     (admitting POSIX `/.?/` which expands to `..` in `/bin/sh` and `/bin/bash`); `symmetric_bt`
     short-circuits past `ctx.advance_to` while `_DOT_SPLIT_RE` omits `;`/`|`/`>`/`&` after `.`;
     dot-free command substitutions (`$(printf %c%c 46 46)`) and HTML5 `&period;` bypass traversal
     checks on both the exempted macOS runner prefix and the Ubuntu CI workspace root (`shown()`).
  2. `_ScanCtx` quote/JSON prefix cursor (road/scan.py:250-295, 308-357, 385-400, 510-550):
     POSIX shell `\"\"\"a\"b\"\"\"` and `'''a'b'''` odd-quote parity inversions, JSON-encoded
     shell-escaped quotes (`\\\\\"`) toggling `json_esc_dq_open` off, valid RFC 8259 JSON
     `\\u0022`/`\\u0027` escaped quotes, and multiline `# comment \"unclosed\\n` lines desynchronize
     `_ScanCtx` and admit quoted parent traversals across `has_home_path`, `scan_text`, `shown`,
     `check-fast`, and `decide.attack`.
  3. `_mask_ci_workspace`, `_ANSI_ESC_PAT`, `_ANSI_PATH_BOUNDARY`, and `_build_ansi_clean_and_spaced`
     (road/scan.py:93-113, 148-153, 439, 555-597, 616-660): C1 CSI (`\\x9b`) and C1 OSC (`\\x9d`)
     pass `_UNQUOTED_PLAIN_FAST` in `_mask_ci_workspace` so `shown()` masks the CI workspace root
     and leaks `../` traversals unredacted; `\\?\\?\\b` in `_ANSI_PATH_BOUNDARY` is dead regex
     syntax; `_build_ansi_clean_and_spaced` omits `\\`/`/` predecessors, bare APFS, and escaped
     parent dots; `_ANSI_ESC_OSC_TERM`/`_ANSI_ESC_PAT` omit `\\e\\\\`, `\\033\\\\`, `\\u{1b}\\\\`,
     `\\u{9c}`, raw C1 OSC (`\\x9d...\\x9c`), and ESC DCS/APC (`\\x1bP`/`\\x1b_`).
  4. `_NON_FILE_URL` and `PATH_START` (road/scan.py:49-56, 72-92, 115-136): `_NON_FILE_URL`
     host/path classes omit Markdown (`*`, `~`), Unicode punctuation (`\\u201d`, `\\u2014`,
     `\\u2192`, `\\u200b`), and shell (`!`, `^`, `$`) delimiters, swallowing adjacent personal home
     paths; JSON-encoded R5/R6 quoted/escaped usernames and parent dots (`json.dumps` producing
     `\\\"user\\\"`, `\\\\user`, `\\\\.user`, `.\\\\.`), bracket-glob usernames, `file://wsl%24`,
     `file:C%3A/`, JSON `\\u00a0`/`\\u2028`/`\\u0000` & Python `\\U00000020` lookbehinds, and
     tilde escaped/quoted/multi-level parent traversals bypass `PATH_START`.

Fictional data only; no network, no database, standard library only (Python 3.12+).
    python3 road/test_scan_attack_1072_r7_v1.py"""
import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decide  # noqa: E402
import scan  # noqa: E402

_loader = importlib.machinery.SourceFileLoader("check_fast", os.path.join(HERE, "check-fast"))
fast = importlib.util.module_from_spec(importlib.util.spec_from_loader("check_fast", _loader))
_loader.exec_module(fast)

ACCOUNT = "fictional-alice-1072r7"
RUNNER = "/".join(("", "Users", "libration-ci"))
CI_WORK = "/".join(("", "home", "runner", "work", ""))
USERS_PATH = "/".join(("", "Users", ACCOUNT, "secret.txt"))
HOME_PATH = "/".join(("", "home", ACCOUNT, "secret.txt"))
BS = chr(92)
SHA = "c" * 40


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


class ScanAttack1072Round7V1(unittest.TestCase):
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

    def _assert_rejected_everywhere(self, base, sample, *, label, check_decide=False, token=ACCOUNT, multiline=False):
        with self.subTest(case=label):
            self.assertTrue(scan.has_home_path(sample), sample)
            self.assertEqual(scan.shown(sample), "[redacted home-directory path]", sample)
            if not multiline:
                self.assertNotEqual(scan.scan_text("notes.txt", sample), [], sample)
                self.assertEqual(fast.printable(sample), "[redacted home-directory path]", sample)
                _put(self.dir, "notes.txt", sample + "\n")
                verdict, words = fast.check_scan(self.dir, (base, [("M", "notes.txt")], [sample]))
                self.assertEqual(verdict, "FAIL", words)
                self.assertNotIn(token, words)
            if check_decide:
                self._assert_decide_redacts(sample, token)

    def _assert_ci_redacted(self, sample, *, label, token=ACCOUNT, check_decide=False, multiline=False):
        with self.subTest(ci_shown_bypass=label):
            out_shown = scan.shown(sample, "")
            self.assertEqual(out_shown, "[redacted home-directory path]", out_shown)
            self.assertNotIn(token, out_shown)
            if not multiline:
                out_print = fast.printable(sample)
                self.assertEqual(out_print, "[redacted home-directory path]", out_print)
            if check_decide:
                self._assert_decide_redacts(sample, token)

    def test_parent_traversal_dot_short_circuit_qmark_glob_and_backtick_bypass(self):
        """Finding 1 (road/scan.py:148-153, 205-216, 457-475): `seg == _SEG_DOT` short-circuits
        past `_DOT_SPLIT_RE` when `end > ctx.last_dot1`, `?` is missing from `_NON_PLAIN`,
        `symmetric_bt` skips `ctx.advance_to` when `_DOT_SPLIT_RE` misses `;`/`|`/`>`/`&`, and
        dot-free command substitutions & HTML5 `&period;` bypass parent-traversal checks."""
        base = self._repo()
        runner_bypasses = (
            ("dot + POSIX punct glob", f"{RUNNER}/.[[:punct:]]/{ACCOUNT}/secret"),
            ("dot + POSIX negated glob", f"{RUNNER}/.[!a]/{ACCOUNT}/secret"),
            ("dot + POSIX qmark glob", f"{RUNNER}/.?/{ACCOUNT}/secret"),
            ("dot + shell var", f"{RUNNER}/.$DOT/{ACCOUNT}/secret"),
            ("dot + braced shell var", f"{RUNNER}/.${{DOT}}/{ACCOUNT}/secret"),
            ("dot + dollar cmdsub", f"{RUNNER}/.$(printf %c 46)/{ACCOUNT}/secret"),
            ("dot + backtick cmdsub", f"{RUNNER}/.`printf %c 46`/{ACCOUNT}/secret"),
            ("zero-dot dollar cmdsub", f"{RUNNER}/$(printf %c%c 46 46)/{ACCOUNT}/secret"),
            ("zero-dot backtick cmdsub", f"{RUNNER}/`printf %c%c 46 46`/{ACCOUNT}/secret"),
            ("HTML5 named period entity", f"{RUNNER}/&period;&period;/{ACCOUNT}/secret"),
            ("symbt squote + semi cmdsub", f"'x `{RUNNER}/a` /`printf .;``printf .;`/{ACCOUNT}/secret'"),
            ("symbt squote + pipe cmdsub", f"'x `{RUNNER}/a` /`echo .|cat``echo .|cat`/{ACCOUNT}/secret'"),
            ("symbt dquote + semi cmdsub", f'"x `{RUNNER}/a` /`printf .;``printf .;`/{ACCOUNT}/secret"'),
            ("symbt dquote + redir cmdsub", f'"x `{RUNNER}/a` /`echo .>/dev/stdout`/{ACCOUNT}/secret"'),
        )
        for label, sample in runner_bypasses:
            self._assert_rejected_everywhere(
                base, sample, label=label,
                check_decide=(label in (
                    "dot + POSIX punct glob",
                    "dot + POSIX qmark glob",
                    "symbt squote + semi cmdsub",
                )),
            )

        ci_bypasses = (
            ("CI dot + POSIX punct glob", f"{CI_WORK}.[[:punct:]]/id_rsa", "id_rsa"),
            ("CI dot + POSIX qmark glob", f"{CI_WORK}.?/.?/{ACCOUNT}/secret", ACCOUNT),
            ("CI dot + shell var", f"{CI_WORK}.$DOT/id_rsa", "id_rsa"),
            ("CI dot + dollar cmdsub", f"{CI_WORK}.$(printf %c 46)/id_rsa", "id_rsa"),
            ("CI zero-dot dollar cmdsub", f"{CI_WORK}$(printf %c%c 46 46)/id_rsa", "id_rsa"),
            ("CI symbt squote + semi", f"'x `{CI_WORK}a` /`printf .;``printf .;`/{ACCOUNT}/secret'", ACCOUNT),
        )
        for label, sample, token in ci_bypasses:
            self._assert_ci_redacted(
                sample, label=label, token=token,
                check_decide=(label in ("CI dot + POSIX qmark glob", "CI symbt squote + semi")),
            )

        # Safe controls remain accepted.
        for safe in (
            RUNNER + "/stage-macos.sh",
            f"(`{RUNNER}`, note `.github/workflows/x.yml`)",
            f"{RUNNER}/foo.bar",
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)
        self.assertEqual(
            scan.shown(f'File "{CI_WORK}repo/a.py", line 1', ""),
            'File "[ci-workspace]/repo/a.py", line 1',
        )

    def test_prefix_cursor_triple_quote_and_json_escape_desync_bypasses(self):
        """Finding 2 (road/scan.py:250-295, 308-357, 385-400, 510-550): POSIX shell odd-quote
        triple-quote sequences, JSON-encoded shell-escaped quotes (`\\\\\"`), RFC 8259 JSON
        `\\u0022`/`\\u0027` quotes, and multiline `#` comments desynchronize `_ScanCtx`."""
        base = self._repo()
        runner_bypasses = (
            ("bash triple dquote parity", f'cat """a"b""" x" "--dir={RUNNER}/my dir/../{ACCOUNT}/secret"', False),
            ("bash triple squote parity", f"cat '''a'b''' x' '--dir={RUNNER}/my dir/../{ACCOUNT}/secret'", False),
            ("JSON escaped dquote + squote", json.dumps({"cmd": f'cat "a{BS}" \'{RUNNER}/a\' /../{ACCOUNT}/secret"'}), False),
            ("JSON escaped dquote + dquote", json.dumps({"cmd": f'cat "a{BS}" "{RUNNER}/a" /../{ACCOUNT}/secret"'}), False),
            ("JSON u0022 + squote", f'{{"cmd": "cat {BS}u0022a \'{RUNNER}/a\' /../{ACCOUNT}/secret{BS}u0022"}}', False),
            ("JSON u0022 + dquote", f'{{"cmd": "cat {BS}u0022a {BS}"{RUNNER}/a{BS}" /../{ACCOUNT}/secret{BS}u0022"}}', False),
            ("JSON u0027 + dquote", f'{{"cmd": "cat {BS}u0027a {BS}"{RUNNER}/a{BS}" /../{ACCOUNT}/secret{BS}u0027"}}', False),
            ("multiline comment unclosed dq", f'# comment "unclosed\ncat "--dir={RUNNER}/my dir/../{ACCOUNT}/secret"', True),
        )
        for label, sample, is_ml in runner_bypasses:
            self._assert_rejected_everywhere(
                base, sample, label=label, multiline=is_ml,
                check_decide=(label in (
                    "bash triple dquote parity",
                    "JSON escaped dquote + dquote",
                    "JSON u0022 + squote",
                    "multiline comment unclosed dq",
                )),
            )

        ci_bypasses = (
            ("CI bash triple dquote", f'cat """a"b""" x" "--dir={CI_WORK}my dir/../../{ACCOUNT}/secret"', False),
            ("CI bash triple squote", f"cat '''a'b''' x' '--dir={CI_WORK}my dir/../../{ACCOUNT}/secret'", False),
            ("CI JSON escaped dq + sq", json.dumps({"cmd": f'cat "a{BS}" \'{CI_WORK}a\' /../../{ACCOUNT}/secret"'}), False),
            ("CI JSON escaped dq + dq", json.dumps({"cmd": f'cat "a{BS}" "{CI_WORK}a" /../../{ACCOUNT}/secret"'}), False),
            ("CI JSON u0022 + squote", f'{{"cmd": "cat {BS}u0022a \'{CI_WORK}a\' /../../{ACCOUNT}/secret{BS}u0022"}}', False),
            ("CI multiline comment dq", f'# comment "unclosed\ncat "--dir={CI_WORK}my dir/../../{ACCOUNT}/secret"', True),
        )
        for label, sample, is_ml in ci_bypasses:
            self._assert_ci_redacted(
                sample, label=label, multiline=is_ml,
                check_decide=(label in ("CI bash triple dquote", "CI JSON escaped dq + dq", "CI multiline comment dq")),
            )

        # Safe controls remain accepted.
        for safe in (
            f's = """hello""""; p = "{RUNNER}/a"  # ../other',
            f'cp "{RUNNER}/a" ../other',
            json.dumps({"cmd": f'cp "{RUNNER}/a" ../other'}),
            json.dumps({"cmd": f"cp '{RUNNER}/a' ../other"}),
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

    def test_c1_csi_ci_workspace_leak_and_ansi_strip_boundary_bypasses(self):
        """Finding 3 (road/scan.py:93-113, 148-153, 439, 555-597, 616-660): C1 CSI `\\x9b` and
        C1 OSC `\\x9d` split/wrap `..` past `_mask_ci_workspace` in `shown()`; dead `\\?\\?\\b` and
        missing `\\`/`/`/APFS/dotdot rules break `_build_ansi_clean_and_spaced`; escaped OSC ST
        (`\\e\\\\`, `\\033\\\\`, `\\u{1b}\\\\`, `\\u{9c}`) and C1 OSC / ESC DCS-APC miss `_ANSI_ESC_PAT`."""
        base = self._repo()
        ci_ansi_leaks = (
            ("CI C1 CSI split dots", f"{CI_WORK}.\x9b0m./.\x9b0m./{ACCOUNT}/secret", ACCOUNT),
            ("CI C1 CSI wrap dotdot", f"{CI_WORK}\x9b31m..\x9b0m/.ssh/id_rsa", ".ssh/id_rsa"),
            ("CI C1 CSI wrap 2-level", f"{CI_WORK}repo/\x9b31m..\x9b0m/\x9b31m..\x9b0m/{ACCOUNT}/secret", ACCOUNT),
            ("CI C1 OSC split dots", f"{CI_WORK}.\x9d0;t\x9c./.\x9d0;t\x9c./{ACCOUNT}/secret", ACCOUNT),
        )
        for label, sample, token in ci_ansi_leaks:
            self._assert_ci_redacted(sample, label=label, token=token, check_decide=True)

        ansi_bypasses = (
            ("ANSI NT \\??\\UNC dead \\b",
             "foo\x1b[31m" + BS + "?\x1b[0m?" + BS.join(("", "UNC", "server", "Users", ACCOUNT, "secret"))),
            ("ANSI after single bs", f"foo{BS}\x1b[31m/U\x1b[0m" + "/".join(("sers", ACCOUNT, "secret"))),
            ("ANSI after double bs", f"foo{BS}{BS}\x1b[31m/U\x1b[0m" + "/".join(("sers", ACCOUNT, "secret"))),
            ("ANSI after slash tilde", f"x/\x1b[31m~\x1b[0m{ACCOUNT}/notes.txt"),
            ("ANSI bare APFS split", "foo\x1b[31mSys\x1b[0m" + "/".join(("tem", "Volumes", "Data", "Users", ACCOUNT, "secret"))),
            ("ANSI bs-escaped dotdot", f"foo\x1b[31m.\x1b[0m{BS}./" + "/".join(("Users", ACCOUNT, "secret"))),
            ("escaped OSC \\e\\\\ split", f"/U{BS}e]8;;https://example.edu{BS}e{BS}{BS}" + "/".join(("sers", ACCOUNT, "secret"))),
            ("escaped OSC \\033\\\\ split", f"/U{BS}033]8;;{BS}033{BS}{BS}" + "/".join(("sers", ACCOUNT, "secret"))),
            ("escaped OSC \\u{1b}\\\\ split", f"/U{BS}u{{1b}}]0;t{BS}u{{1b}}{BS}{BS}" + "/".join(("sers", ACCOUNT, "secret"))),
            ("escaped OSC \\u{9c} split", f"/U{BS}x1b]0;t{BS}u{{9c}}" + "/".join(("sers", ACCOUNT, "secret"))),
            ("raw C1 OSC split", "/U\x9d0;title\x9c" + "/".join(("sers", ACCOUNT, "secret"))),
            ("raw C1 OSC prefix", f"foo\x9d8;;https://example.edu\x9c{USERS_PATH}"),
            ("raw ESC DCS split", f"/U\x1bP1$r\x1b{BS}" + "/".join(("sers", ACCOUNT, "secret"))),
            ("raw ESC APC split", f"/U\x1b_Gi=1\x1b{BS}" + "/".join(("sers", ACCOUNT, "secret"))),
        )
        for label, sample in ansi_bypasses:
            self._assert_rejected_everywhere(
                base, sample, label=label,
                check_decide=(label in (
                    "ANSI NT \\??\\UNC dead \\b",
                    "ANSI after single bs",
                    "escaped OSC \\e\\\\ split",
                    "raw C1 OSC prefix",
                )),
            )

        # Safe controls remain accepted.
        self.assertFalse(scan.has_home_path("docs" + USERS_PATH))
        self.assertFalse(scan.has_home_path(RUNNER + "/stage-macos.sh"))

    def test_non_file_url_markdown_unicode_delimiters_and_json_encoded_path_start_bypasses(self):
        """Finding 4 (road/scan.py:49-56, 72-92, 115-136): `_NON_FILE_URL` omits Markdown,
        Unicode punctuation, and shell delimiters; JSON-encoded R5/R6 usernames/dots, bracket-glob
        usernames, `file://wsl%24`, `file:C%3A/`, JSON `\\u00a0`/`\\u2028`/`\\u0000`, and tilde
        escaped/quoted/multi-level parent traversals bypass `PATH_START`."""
        base = self._repo()
        bypasses = (
            # _NON_FILE_URL Markdown, Unicode, and shell delimiters
            ("Markdown bold URL + Users", f"**https://example.edu**{USERS_PATH}"),
            ("Markdown italic URL + Users", f"*https://example.edu*{USERS_PATH}"),
            ("Markdown strike URL + Users", f"~~https://example.edu~~{USERS_PATH}"),
            ("Markdown bold path + Users", f"**https://example.edu/api**{USERS_PATH}"),
            ("Unicode smart quotes URL", f"\u201chttps://example.edu\u201d{USERS_PATH}"),
            ("Unicode em-dash URL", f"https://example.edu\u2014{USERS_PATH}"),
            ("Unicode arrow URL", f"https://example.edu\u2192{USERS_PATH}"),
            ("Unicode ZWSP URL", f"https://example.edu\u200b{USERS_PATH}"),
            ("shell bang URL + tilde", f"https://example.edu!~{ACCOUNT}/notes.txt"),
            ("shell caret URL + Users", f"https://example.edu^{USERS_PATH}"),
            ("shell dollar URL + Users", f"https://example.edu${USERS_PATH}"),
            # JSON-encoded R5/R6 shell usernames & parent dots
            ("JSON dquoted Users user", json.dumps({"cmd": "ls " + "/".join(("", "Users", f'"{ACCOUNT}"', "secret"))})),
            ("JSON dquoted home user", json.dumps({"cmd": "ls " + "/".join(("", "home", f'"{ACCOUNT}"', "secret"))})),
            ("JSON bs-escaped Users user", json.dumps({"cmd": "ls " + "/".join(("", "Users", BS + ACCOUNT, "secret"))})),
            ("JSON bs-escaped home user", json.dumps({"cmd": "ls " + "/".join(("", "home", BS + ACCOUNT, "secret"))})),
            ("JSON bs-dot Users user", json.dumps({"cmd": "ls " + "/".join(("", "Users", BS + "." + ACCOUNT, "secret"))})),
            ("JSON bs-escaped parent dotdot", json.dumps({"cmd": "ls " + "/".join(("." + BS + ".", "Users", ACCOUNT, "secret"))})),
            # Additional PATH_START forms: glob user, file://wsl%24, file:C%3A/, JSON Unicode ws, tilde
            ("POSIX bracket-glob user", "/".join(("", "Users", "[f]" + ACCOUNT[1:], "secret"))),
            ("file:// wsl%24 UNC home", "file://wsl%24/" + "/".join(("Ubuntu", "home", ACCOUNT, "notes.txt"))),
            ("file: bare C%3A Users", "file:C%3A/" + "/".join(("Users", ACCOUNT, "notes.txt"))),
            ("JSON \\u00a0 NBSP Users", json.dumps({"log": f"err\u00a0{USERS_PATH}"})),
            ("JSON \\u2028 LSEP Users", json.dumps({"log": f"err\u2028{USERS_PATH}"})),
            ("JSON \\u0000 NUL Users", json.dumps({"log": f"err\x00{USERS_PATH}"})),
            ("Python \\U00000020 Users", f"msg{BS}U00000020{USERS_PATH}"),
            ("tilde bs-escaped dotdot", "/".join(("~", "." + BS + ".", ACCOUNT, "secret"))),
            ("tilde quoted dotdot", "/".join(("~", '".."', ACCOUNT, "secret"))),
            ("tilde sub double dotdot", "/".join(("~", "sub", "..", "..", ACCOUNT, "secret"))),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(
                base, sample, label=label,
                check_decide=(label in (
                    "Markdown bold URL + Users",
                    "JSON dquoted Users user",
                    "JSON bs-escaped Users user",
                    "file:// wsl%24 UNC home",
                )),
            )

        # Verify symlink target bypasses scan_change too.
        with self.subTest(symlink="file://wsl%24 symlink target"):
            link_rel = "links/wsl_pct24.link"
            os.makedirs(os.path.join(self.dir, "links"), exist_ok=True)
            os.symlink("file://wsl%24/" + "/".join(("Ubuntu", "home", ACCOUNT, "notes.txt")), os.path.join(self.dir, link_rel))
            found = scan.scan_change(self.dir, [("A", link_rel)])
            self.assertNotEqual(found, [], "file://wsl%24 symlink target bypassed scan_change")
            self.assertNotIn(ACCOUNT, " ".join(found))

        # Safe controls remain accepted.
        for safe in (
            "https://example.edu" + HOME_PATH,
            "https://[2001:db8::1]" + HOME_PATH,
            "https://example.edu/~" + ACCOUNT + "/notes.txt",
            "~/Work/repo/file.py",
            "/".join((".", "Users", ACCOUNT, "notes.txt")),
            "/".join(("docs", "Users", ACCOUNT, "notes.txt")),
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)


if __name__ == "__main__":
    unittest.main()
