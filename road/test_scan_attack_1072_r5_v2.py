#!/usr/bin/env python3
"""road/test_scan_attack_1072_r5_v2.py: independent adversarial witnesses for PR #1072 Round 5 (head 12da6de).

Five deterministic failing witnesses targeting road/scan.py on head 12da6deebedf4c3592af15d179a5594042099567:
  1. `_NON_FILE_URL` host and path character classes (`road/scan.py:54-60`) swallow quotes, HTML tags,
     backticks, shell pipes/redirects/separators, JSON/CSV delimiters, and embedded Windows drives,
     letting personal home paths pass `has_home_path`/`scan_text`/`check_scan` and leak unredacted
     through `shown()`, `road/decide.py`, and `road/approval_status.py`.
  2. The macOS runner exemption (`road/scan.py:64, 549-568`) treats `"`, `'`, and `\` as unconditional
     username terminators without checking segment continuation, admitting personal lookalike macOS
     accounts concatenated via POSIX quotes or backslash escapes.
  3. `_QuoteScanner`, `_inner_opposite_quote()`, and `_has_parent_traversal()` (`road/scan.py:126-240,
     284-291, 307-345, 368-424`) fail on cross-quote prefixed paths, odd JSON `\\"` inside single quotes,
     JSON `\\\\` shell escapes in `_Q_JSON_UNQUOTED`, bash `$"..."` locale quotes, ANSI-C hex/octal
     dot escapes, and embedded CR (`\\r`), bypassing traversal checks on both macOS runner and Ubuntu CI
     workspace paths.
  4. RFC 8259 JSON escaped slashes (`\\/`) and POSIX backslash-escaped slashes bypass `PATH_START`
     (`road/scan.py:28, 31, 63`).
  5. RFC 8089 4-slash UNC `file:////` URIs, `\\\\.\\UNC\\wsl.localhost`, UNC `home` shares, IPv6 UNC
     hosts, Windows NT Volume/GLOBALROOT device paths, repeating-dot backslash `file://` drive URIs,
     and percent-encoded `file://` home URIs bypass `PATH_START` (`road/scan.py:38-47, 68`).

Fictional data only; no network, no database, standard library only (Python 3.12+).
    python3 road/test_scan_attack_1072_r5_v2.py"""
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

ACCOUNT = "fictional-alice-1072r5"
RUNNER = "/".join(("", "Users", "libration-ci"))
CI_WORK = "/".join(("", "home", "runner", "work", ""))
USERS_PATH = "/".join(("", "Users", ACCOUNT, "secret.txt"))
HOME_PATH = "/".join(("", "home", ACCOUNT, "secret.txt"))
BS = chr(92)
REDACTED = "[redacted home-directory path]"
SHA = "0123456789abcdef0123456789abcdef01234567"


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


class ScanAttack1072Round5V2(unittest.TestCase):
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
            self.assertEqual(scan.shown(sample), REDACTED, sample)
            self.assertEqual(scan.shown(sample, ""), REDACTED, sample)
            self.assertEqual(fast.printable(sample), REDACTED, sample)
            _put(self.dir, "notes.txt", sample + "\n")
            verdict, words = fast.check_scan(self.dir, (base, [("M", "notes.txt")], [sample]))
            self.assertEqual(verdict, "FAIL", words)
            self.assertNotIn(ACCOUNT, words)

    def test_non_file_url_host_and_path_do_not_swallow_following_home_paths(self):
        """Finding 1 (road/scan.py:54-60): `_NON_FILE_URL` unbracketed host and path classes swallow
        delimiters (quotes, HTML tags, backticks, shell pipes/redirects/separators, commas, braces)
        and adjacent local home paths, leaking them through check-fast, decide.py, and approval_status.py."""
        base = self._repo()
        win_fwd = "/".join(("C:", "Users", ACCOUNT, "secret.txt"))
        bypasses = (
            ("minified JSON array Users",
             json.dumps(["https://example.edu", USERS_PATH], separators=(",", ":"))),
            ("minified JSON array home",
             json.dumps(["https://example.edu", HOME_PATH], separators=(",", ":"))),
            ("minified JSON dict key",
             '{"u":"https://example.edu","' + USERS_PATH + '":1}'),
            ("HTML anchor tag", f'<a href="https://example.edu">{USERS_PATH}</a>'),
            ("Markdown backtick code span", f"`https://example.edu`{USERS_PATH}"),
            ("Markdown link host only", f"[x](https://example.edu){USERS_PATH}"),
            ("CSV quoted host and path", f'"https://example.edu","{USERS_PATH}"'),
            ("Python tuple no space", f'("https://example.edu","{USERS_PATH}")'),
            ("shell pipe after URL host", f"curl https://example.edu|{USERS_PATH}"),
            ("shell redirect after URL host", f"curl https://example.edu<{USERS_PATH}"),
            ("shell semicolon after URL host", f"curl https://example.edu;{USERS_PATH}"),
            ("shell && after URL host", f"curl https://example.edu&&{USERS_PATH}"),
            ("shell brace expansion host", f"{{https://example.edu,{USERS_PATH}}}"),
            ("shell semicolon after URL path", f"curl https://example.edu/a;{USERS_PATH}"),
            ("shell && after URL path", f"curl https://example.edu/a&&{USERS_PATH}"),
            ("brace expansion URL path", f"{{https://example.edu/a,{USERS_PATH}}}"),
            ("bracketed list URL path", f"[https://example.edu/a],{USERS_PATH}"),
            ("URL path semicolon Win drive", f"https://example.edu/a;{win_fwd}"),
            ("URL path comma Win drive", f"https://example.edu/a,{win_fwd}"),
            ("URL path paren Win drive", f"(https://example.edu/a){win_fwd}"),
            ("URL path semicolon tilde user", f"https://example.edu/a;~{ACCOUNT}/notes.txt"),
            ("URL path semicolon parent Users", "https://example.edu/a;" + "/".join(("..", "Users", ACCOUNT, "secret.txt"))),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(base, sample, label=label)

        # End-to-end reach through road/decide.py:96 (`shown`) and road/approval_status.py:44 (`shown`).
        payload = json.dumps(["https://example.edu", USERS_PATH], separators=(",", ":"))
        with self.subTest(end_to_end="decide_attack_shown"):
            status_entry = {
                "context": "attack", "state": "failure", "description": payload,
                "creator": {"login": "reviewer-bot"},
                "url": f"https://api.github.com/repos/o/r/statuses/{SHA}",
            }
            _ok, words = decide.attack(True, False, [status_entry], ("reviewer-bot", False), SHA, "maker")
            self.assertNotIn(ACCOUNT, words, f"decide.attack leaked home path: {words}")
            self.assertIn(REDACTED, words)

        with self.subTest(end_to_end="approval_status_shown"):
            rec_path = _put(
                self.dir,
                "approval_record.md",
                f"APPROVAL: GRANTED\nCommit approved: {SHA}\nApproved by: {payload}\n"
                f"Made by: maker\nAttacked by: attacker\nOrchestrated by: orch\n"
                f"Integration: main {'1' * 40} with head {SHA}, tree {'2' * 40}\n",
            )
            proc = subprocess.run(
                [sys.executable, "-B", os.path.join(HERE, "approval_status.py"),
                 "--repo", "o/r", "--commit", SHA, "--record", rec_path],
                capture_output=True, text=True, check=True,
            )
            self.assertNotIn(ACCOUNT, proc.stdout, f"approval_status.py leaked home path: {proc.stdout}")
            self.assertIn(REDACTED, proc.stdout)

        # Safe URL controls must stay accepted.
        for safe in (
            "https://example.edu" + HOME_PATH,
            "https://[2001:db8::1]" + HOME_PATH,
            "https://example.edu" + HOME_PATH + "?a=1",
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

    def test_macos_runner_exemption_rejects_quoted_and_escaped_lookalike_accounts(self):
        """Finding 2 (road/scan.py:64, 549-568): `PATH_START` accepts quotes and backslashes as
        unconditional boundaries after `/Users/libration-ci` without verifying segment termination,
        exempting distinct personal macOS accounts formed by POSIX quote or escape concatenation."""
        base = self._repo()
        bypasses = (
            ("dquote adjacent dquote suffix", f'"{RUNNER}""-{ACCOUNT}/secret.txt"'),
            ("dquote adjacent squote suffix", f'"{RUNNER}"\'-{ACCOUNT}/secret.txt\''),
            ("dquote adjacent bare suffix", f'"{RUNNER}"-{ACCOUNT}/secret.txt'),
            ("bare adjacent empty dquote suffix", f'{RUNNER}""-{ACCOUNT}/secret.txt'),
            ("bare adjacent empty squote suffix", f"{RUNNER}''-{ACCOUNT}/secret.txt"),
            ("bare adjacent dquoted suffix", f'{RUNNER}"-{ACCOUNT}"/secret.txt'),
            ("bare adjacent squoted suffix", f"{RUNNER}'-{ACCOUNT}'/secret.txt"),
            ("bare backslash-hyphen suffix", f"{RUNNER}{BS}-{ACCOUNT}/secret.txt"),
            ("bare backslash-space suffix", f"{RUNNER}{BS} {ACCOUNT}/secret.txt"),
            ("dquote dotdot-account suffix", f'"{RUNNER}"".."/secret.txt'),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(base, sample, label=label)

        # Safe controls for the exact dedicated macOS runner account must remain accepted.
        for safe in (
            f'"{RUNNER}"',
            f'"{RUNNER}/stage-macos.sh"',
            f'HOME="{RUNNER}"',
            json.dumps({"home": RUNNER}),
            json.dumps({"cmd": f'ls "{RUNNER}"'}),
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

    def test_quote_scanner_and_traversal_reject_cross_quote_json_locale_ansi_c_and_cr_bypasses(self):
        """Finding 3 (road/scan.py:126-240, 284-291, 307-345, 368-424): `_inner_opposite_quote()`
        misses non-adjacent prefixes, `_QuoteScanner` lets odd JSON `\\"` inside single quotes invert
        `_Q_ESC_DQUOTE` parity, `_Q_JSON_UNQUOTED` misparses JSON `\\\\` shell escapes, and
        `_has_parent_traversal` misses bash `$"..."`, ANSI-C hex/octal dot escapes, and embedded CR."""
        base = self._repo()
        runner_bypasses = (
            ("cross-quote dquote->squote HOME=", f'"{RUNNER}/a \'HOME={RUNNER}/b" /../{ACCOUNT}/secret\''),
            ("cross-quote squote->dquote HOME=", f"'{RUNNER}/a \"HOME={RUNNER}/b' /../{ACCOUNT}/secret\""),
            ("apostrophe before dquote HOME= inner apostrophe",
             f"Alice's command: \"HOME={RUNNER}/it's here/../{ACCOUNT}/secret\""),
            ("JSON odd escaped dquote in squote HOME=",
             json.dumps({"cmd": f'echo \'"\' \'HOME={RUNNER}/a" /../{ACCOUNT}/secret\''})),
            ("JSON double-backslash space escape",
             json.dumps({"cmd": f'cat "{RUNNER}"/my{BS} folder/../{ACCOUNT}/secret'})),
            ("JSON double-backslash dotdot escape",
             json.dumps({"cmd": f'cat "{RUNNER}"/.{BS}./{ACCOUNT}/secret'})),
            ("bash locale quote $\"..\" dotdot", f'{RUNNER}/$".."' + f"/{ACCOUNT}/secret"),
            ("bash locale quote $\"\".. dotdot", f'{RUNNER}/$""../{ACCOUNT}/secret'),
            ("bash locale quote .$\".\" dotdot", f'{RUNNER}/.$"."/{ACCOUNT}/secret'),
            ("ANSI-C hex \\x2e\\x2e dotdot", f"$'{RUNNER}/{BS}x2e{BS}x2e/{ACCOUNT}/secret'"),
            ("ANSI-C octal \\056\\056 dotdot", f"$'{RUNNER}/{BS}056{BS}056/{ACCOUNT}/secret'"),
            ("embedded CR inside dquoted runner path", f'"{RUNNER}/a\r/../{ACCOUNT}/secret"'),
        )
        for label, sample in runner_bypasses:
            self._assert_rejected_everywhere(base, sample, label=label)

        ci_shown_bypasses = (
            ("CI cross-quote dquote->squote HOME=", f'"{CI_WORK}a \'HOME={CI_WORK}b" /../../{ACCOUNT}/secret\''),
            ("CI cross-quote squote->dquote HOME=", f"'{CI_WORK}a \"HOME={CI_WORK}b' /../../{ACCOUNT}/secret\""),
            ("CI apostrophe before dquote HOME=",
             f"Alice's log: \"HOME={CI_WORK}it's repo/../../{ACCOUNT}/secret\""),
            ("CI JSON odd escaped dquote in squote HOME=",
             json.dumps({"cmd": f'echo \'"\' \'HOME={CI_WORK}a" /../../{ACCOUNT}/secret\''})),
            ("CI JSON double-backslash space escape",
             json.dumps({"cmd": f'cat "{CI_WORK}"my{BS} repo/../../{ACCOUNT}/secret'})),
            ("CI embedded CR inside dquoted path", f'"{CI_WORK}a\r/../../{ACCOUNT}/secret"'),
        )
        for label, sample in ci_shown_bypasses:
            with self.subTest(ci_shown_bypass=label):
                out_shown = scan.shown(sample, "")
                out_print = fast.printable(sample)
                self.assertEqual(out_shown, REDACTED, out_shown)
                self.assertEqual(out_print, REDACTED, out_print)
                self.assertNotIn(ACCOUNT, out_shown)

        # Safe controls must stay accepted.
        for safe in (
            f'cp "{RUNNER}/a" ../other',
            json.dumps({"cmd": f'cp "{RUNNER}/a" /../other'}),
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

    def test_json_and_posix_escaped_slashes_are_rejected(self):
        """Finding 4 (road/scan.py:28, 31, 63): `PATH_START`'s negative lookbehind and `_PSEP` reject
        backslash-escaped forward slashes, letting RFC 8259 JSON `\\/` paths and POSIX shell `\\/`
        escaped home paths pass undetected."""
        base = self._repo()
        bypasses = (
            ("RFC 8259 JSON escaped slashes Users", f'"{BS}/Users{BS}/{ACCOUNT}{BS}/secret.txt"'),
            ("RFC 8259 JSON escaped slashes home", f'"{BS}/home{BS}/{ACCOUNT}{BS}/secret.txt"'),
            ("RFC 8259 JSON escaped leading slash Users", f'"{BS}' + USERS_PATH + '"'),
            ("POSIX shell escaped leading slash Users", f"cat {BS}{USERS_PATH}"),
            ("POSIX shell escaped leading slash home", f"cat {BS}{HOME_PATH}"),
            ("POSIX shell escaped interior slash Users", f"cat /Users{BS}/{ACCOUNT}/secret.txt"),
            ("POSIX shell escaped interior slash home", f"cat /home{BS}/{ACCOUNT}/secret.txt"),
            ("POSIX shell escaped leading slash WSL",
             f"cat {BS}" + "/".join(("", "mnt", "c", "Users", ACCOUNT, "secret.txt"))),
            ("POSIX shell escaped leading slash APFS",
             f"cat {BS}" + "/".join(("", "System", "Volumes", "Data", "Users", ACCOUNT, "secret.txt"))),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(base, sample, label=label)

        for safe in (
            "/".join(("docs", "Users", ACCOUNT, "notes.txt")),
            "/".join((".", "Users", ACCOUNT, "notes.txt")),
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

    def test_unc_wsl2_volume_and_rfc8089_file_uri_variants_are_rejected(self):
        """Finding 5 (road/scan.py:38-47, 68): RFC 8089 4-slash UNC `file:////` URIs, device-namespace
        WSL2 UNC (`\\\\.\\UNC\\wsl.localhost`), UNC `home` shares, IPv6 UNC hosts, Windows NT
        Volume/GLOBALROOT paths, repeating-dot backslash `file://` drive URIs, and percent-encoded
        `file://` home URIs bypass `PATH_START`."""
        base = self._repo()
        bypasses = (
            ("RFC 8089 4-slash WSL2 wsl.localhost",
             "file:////" + "/".join(("wsl.localhost", "Ubuntu", "home", ACCOUNT, "secret.txt"))),
            ("RFC 8089 4-slash WSL2 wsl$",
             "file:////" + "/".join(("wsl$", "Ubuntu", "home", ACCOUNT, "secret.txt"))),
            ("RFC 8089 4-slash UNC Users",
             "file:////" + "/".join(("workstation.local", "Users", ACCOUNT, "secret.txt"))),
            ("Win device namespace WSL2 UNC",
             (BS * 2) + "." + BS + BS.join(("UNC", "wsl.localhost", "Ubuntu", "home", ACCOUNT, "secret.txt"))),
            ("Win/Samba UNC home share",
             (BS * 2) + BS.join(("fileserver", "home", ACCOUNT, "secret.txt"))),
            ("Win IPv6 UNC Users",
             (BS * 2) + BS.join(("[::1]", "Users", ACCOUNT, "secret.txt"))),
            ("Win NT Volume GUID Users",
             (BS * 2) + "?" + BS + BS.join(("Volume{01234567-89ab-cdef-0123-456789abcdef}", "Users", ACCOUNT, "secret.txt"))),
            ("Win NT GLOBALROOT Users",
             (BS * 2) + "?" + BS + BS.join(("GLOBALROOT", "Device", "HarddiskVolume3", "Users", ACCOUNT, "secret.txt"))),
            ("file URI repeating-dot backslash drive",
             "file:///" + BS.join((".", ".", "C:", "Users", ACCOUNT, "secret.txt"))),
            ("file URI percent-encoded slash",
             "file:///Users%2F" + ACCOUNT + "/secret.txt"),
            ("file URI percent-encoded drive colon",
             "file:///C%3A/" + "/".join(("Users", ACCOUNT, "secret.txt"))),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(base, sample, label=label)

        for safe in (
            (BS * 2) + "?" + BS + BS.join(("C:", "Windows", "System32")),
            "https://example.edu" + HOME_PATH,
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)


if __name__ == "__main__":
    unittest.main()
