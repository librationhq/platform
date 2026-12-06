#!/usr/bin/env python3
"""road/test_scan_attack_1072_r5_v1.py: independent adversarial witnesses for PR #1072 Round 5 (head 12da6de).

Four deterministic failing witnesses targeting road/scan.py on head 12da6deebedf4c3592af15d179a5594042099567:
  1. `_NON_FILE_URL` (road/scan.py:54-60) leaves host/userinfo/path syntax delimiters unexcluded,
     causing ordinary `https://` URLs followed by JSON, HTML, CSV, Markdown, or shell delimiters
     to swallow adjacent personal home paths across `has_home_path`, `scan_text`, `shown`,
     `check-fast.check_scan`, and `decide.attack`.
  2. `_QuoteScanner`, `_inner_opposite_quote`, and `_has_parent_traversal` (road/scan.py:98-99,
     148-240, 307-357, 367-420) bypass parent-traversal detection on JSON-encoded shell escapes
     and single-quoted commands, prefixed cross-quote nesting, Python/JS escaped single quotes
     and triple-quoted strings, and bash brace-expansion split `..` segments.
  3. `PATH_START`'s negative lookbehind `(?<![\\w./\\\\~])` (road/scan.py:63) admits personal
     home paths immediately following JSON/Python/JS escaped whitespace (`\\n`, `\\r`, `\\t`),
     RFC 8259 JSON escaped slashes (`\\/`), and ANSI SGR terminal color codes (`\\x1b[...m`).
  4. Standard RFC 8089 4/5-slash UNC and WSL2 `file://` URIs, VS Code/LSP percent-encoded
     drive-colon `file://` URIs (`%3A`), Windows NT object namespace (`\\??\\C:\\...`),
     `\\\\.\\UNC\\wsl.localhost\\...`, SMB `\\\\host\\home\\...`, leading-backslash drive paths,
     and bash brace-expanded / quoted username segments bypass `PATH_START` (road/scan.py:30-47,
     65-77).

Fictional data only; no network, no database, standard library only (Python 3.12+).
    python3 road/test_scan_attack_1072_r5_v1.py"""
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
WIN_PATH = BS.join(("C:", "Users", ACCOUNT, "secret.txt"))
WIN_FWD_PATH = "/".join(("C:", "Users", ACCOUNT, "secret.txt"))
FILE_URI_PATH = "file://" + USERS_PATH
TILDE_PATH = "~" + ACCOUNT + "/notes.txt"
SHA = "a" * 40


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


class ScanAttack1072Round5V1(unittest.TestCase):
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

    def _assert_rejected_everywhere(self, base, sample, *, label, check_decide=False):
        with self.subTest(case=label):
            self.assertTrue(scan.has_home_path(sample), sample)
            self.assertNotEqual(scan.scan_text("notes.txt", sample), [], sample)
            self.assertEqual(scan.shown(sample), "[redacted home-directory path]", sample)
            self.assertEqual(fast.printable(sample), "[redacted home-directory path]", sample)
            _put(self.dir, "notes.txt", sample + "\n")
            verdict, words = fast.check_scan(self.dir, (base, [("M", "notes.txt")], [sample]))
            self.assertEqual(verdict, "FAIL", words)
            self.assertNotIn(ACCOUNT, words)
            if check_decide:
                st = [{
                    "context": "attack",
                    "state": "failure",
                    "description": sample,
                    "creator": {"login": "reviewer-bot"},
                    "url": f"https://api.github.com/repos/o/r/statuses/{SHA}",
                }]
                _ok, summary = decide.attack(True, False, st, ("", True), SHA, "maker")
                self.assertNotIn(ACCOUNT, summary)
                self.assertIn("[redacted home-directory path]", summary)

    def test_non_file_url_delimiters_do_not_swallow_adjacent_home_paths(self):
        """Finding 1 (road/scan.py:54-60): `_NON_FILE_URL` host/userinfo/path classes omit syntax
        delimiters (`"`, `'`, `<`, `>`, `|`, `` ` ``, `,`, `;`, `)`, `]`, `}`, `&`, `:`), causing
        normal non-file URLs to swallow following personal home paths in JSON, HTML, CSV, Markdown,
        and shell commands."""
        base = self._repo()
        bypasses = (
            ("compact JSON array POSIX", json.dumps(["https://example.edu", USERS_PATH], separators=(",", ":"))),
            ("compact JSON array home", json.dumps(["https://example.edu", HOME_PATH], separators=(",", ":"))),
            ("Python single-quoted list", f"['https://example.edu','{USERS_PATH}']"),
            ("compact JSON array tilde", json.dumps(["https://example.edu", TILDE_PATH], separators=(",", ":"))),
            ("compact JSON array parent", json.dumps(["https://example.edu", "/".join(("..", "Users", ACCOUNT, "x.txt"))], separators=(",", ":"))),
            ("HTML anchor followed by path", f'<a href="https://example.edu">{USERS_PATH}</a>'),
            ("shell redirect after host", f"curl https://example.edu>{USERS_PATH}"),
            ("shell pipe after host", f"curl https://example.edu|tee>{USERS_PATH}"),
            ("shell semicolon after host", f"curl https://example.edu;{USERS_PATH}"),
            ("backtick code span then path", f"`https://example.edu`{USERS_PATH}"),
            ("CSV host then POSIX", f"https://example.edu,{USERS_PATH}"),
            ("CSV path then POSIX", f"https://example.edu/api,{USERS_PATH}"),
            ("CSV path then Win drive", f"https://example.edu/api,{WIN_FWD_PATH}"),
            ("CSV path then file URI", f"https://example.edu/api,{FILE_URI_PATH}"),
            ("CSV path then tilde", f"https://example.edu/api,{TILDE_PATH}"),
            ("shell semicolon after path", f"curl https://example.edu/api;{USERS_PATH}"),
            ("shell && after path", f"curl https://example.edu/api&&{USERS_PATH}"),
            ("colon-delimited path after URL", f"https://example.edu/api:{USERS_PATH}"),
            ("Markdown link paren then path", f"[link](https://example.edu/api){USERS_PATH}"),
            ("bracketed URL then path", f"[https://example.edu/api]{USERS_PATH}"),
            ("braced URL then path", f"{{https://example.edu/api}}{USERS_PATH}"),
            ("IPv6 URL path CSV then POSIX", f"https://[2001:db8::1]/a,{USERS_PATH}"),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(base, sample, label=label, check_decide=(label in (
                "compact JSON array POSIX", "shell semicolon after host", "CSV path then POSIX",
            )))

        # Also verify CI_WORK parent traversal after a URL in compact JSON stays redacted by shown().
        with self.subTest(ci_shown_bypass="compact JSON array CI_WORK traversal"):
            ci_traversal = json.dumps(["https://example.edu", f"{CI_WORK}../.ssh/id_rsa"], separators=(",", ":"))
            self.assertEqual(scan.shown(ci_traversal, ""), "[redacted home-directory path]")
            self.assertEqual(fast.printable(ci_traversal), "[redacted home-directory path]")

        # Safe URL controls must remain accepted.
        for safe in (
            "https://example.edu" + HOME_PATH,
            "https://[2001:db8::1]" + HOME_PATH,
            json.dumps(["https://example.edu", "https://example.org" + HOME_PATH], separators=(",", ":")),
            json.dumps({"url": "https://example.edu", "bin": RUNNER + "/bin"}, separators=(",", ":")),
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

    def test_quote_scanner_json_escapes_cross_quotes_python_strings_and_split_braces(self):
        """Finding 2 (road/scan.py:98-99, 148-240, 307-357, 367-420): JSON-encoded shell escapes
        and single-quoted commands, prefixed cross-quote nesting, Python/JS escaped single quotes
        and triple-quoted strings, and bash brace-expansion split `..` bypass traversal detection."""
        base = self._repo()
        runner_bypasses = (
            ("JSON unquoted escaped space", json.dumps({"cmd": f'cat "{RUNNER}/a"{BS} /../{ACCOUNT}/secret'})),
            ("JSON unquoted escaped dot", json.dumps({"cmd": f'cat "{RUNNER}/a"/.{BS}./{ACCOUNT}/secret'})),
            ("JSON squote with inner dquotes", json.dumps({"cmd": f"""cat 'X="{RUNNER}/a" /../{ACCOUNT}/secret'"""})),
            ("cross-quote dquote inner assign", f'"{RUNNER}/a \'HOME={RUNNER}/b" /../{ACCOUNT}/secret\''),
            ("cross-quote squote inner assign", f"'{RUNNER}/a \"HOME={RUNNER}/b' /../{ACCOUNT}/secret\""),
            ("comment apostrophe before dquote assign",
             f"# don't run: cp \"HOME={RUNNER}/bob's dir/../{ACCOUNT}/secret\" ."),
            ("Python escaped squote apostrophe", f"p = '{RUNNER}/bob{BS}'s dir/../{ACCOUNT}/secret'"),
            ("Python raw squote escaped", f"p = r'{RUNNER}/a{BS}' /../{ACCOUNT}/secret'"),
            ("Python triple dquote inner dquote", f's = """{RUNNER}/a"b dir/../{ACCOUNT}/secret"""'),
            ("Python triple squote inner squote", f"s = '''\"HOME={RUNNER}/bob's dir/../{ACCOUNT}/secret\"'''"),
            ("bash brace split dotdot prefix", f"{RUNNER}/." + "{a,.}/" + f"{ACCOUNT}/secret"),
            ("bash brace split dotdot suffix", f"{RUNNER}/" + "{a,.}./" + f"{ACCOUNT}/secret"),
            ("bash brace split dotdot first", f"{RUNNER}/" + "{.,a}./" + f"{ACCOUNT}/secret"),
        )
        for label, sample in runner_bypasses:
            self._assert_rejected_everywhere(base, sample, label=label, check_decide=(label in (
                "JSON squote with inner dquotes", "Python escaped squote apostrophe",
            )))

        ci_bypasses = (
            ("CI JSON unquoted escaped space", json.dumps({"cmd": f'cat "{CI_WORK}a"{BS} /../../{ACCOUNT}/secret'})),
            ("CI JSON squote inner dquotes", json.dumps({"cmd": f"""cat 'X="{CI_WORK}a" /../../{ACCOUNT}/secret'"""})),
            ("CI cross-quote inner assign", f'"{RUNNER}/a \'HOME={CI_WORK}b" /../../{ACCOUNT}/secret\''),
            ("CI Python escaped squote", f"p = '{CI_WORK}bob{BS}'s repo/../../{ACCOUNT}/secret'"),
            ("CI Python triple dquote", f's = """{CI_WORK}a"b repo/../../{ACCOUNT}/secret"""'),
            ("CI bash brace split pre", f"{CI_WORK}." + "{a,.}/.ssh/id_rsa"),
            ("CI bash brace split post", f"{CI_WORK}" + "{a,.}./.ssh/id_rsa"),
        )
        for label, sample in ci_bypasses:
            with self.subTest(ci_shown_bypass=label):
                out_shown = scan.shown(sample, "")
                out_print = fast.printable(sample)
                self.assertEqual(out_shown, "[redacted home-directory path]", out_shown)
                self.assertEqual(out_print, "[redacted home-directory path]", out_print)
                self.assertNotIn(ACCOUNT, out_shown)

        # Safe controls must remain accepted.
        for safe in (
            f'cp "{RUNNER}/a" ../other',
            f'PATH="$HOME":{RUNNER}/bin ../other',
            json.dumps({"cmd": f'cp "{RUNNER}/a" ../other'}),
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

    def test_escaped_whitespace_json_slashes_and_ansi_sgr_codes_do_not_bypass_path_start(self):
        """Finding 3 (road/scan.py:63): `(?<![\\w./\\\\~])` rejects home paths immediately after
        JSON/Python/JS escaped whitespace (`\\n`, `\\r`, `\\t`), RFC 8259 JSON escaped slashes (`\\/`),
        and ANSI SGR color sequences (`\\x1b[...m`)."""
        base = self._repo()
        esc_slash_users = "".join((BS, "/", "Users", BS, "/", ACCOUNT, BS, "/", "notes.txt"))
        bypasses = (
            ("JSON escaped newline Users", json.dumps({"log": "Error:\n" + USERS_PATH})),
            ("JSON escaped newline home", json.dumps({"log": "Error:\n" + HOME_PATH})),
            ("JSON escaped tab Users", json.dumps({"log": "path:\t" + USERS_PATH})),
            ("JSON escaped CRLF Users", json.dumps({"log": "Error:\r\n" + USERS_PATH})),
            ("JSON escaped newline Win drive", json.dumps({"log": "Error:\n" + WIN_PATH})),
            ("JSON escaped newline tilde", json.dumps({"log": "Error:\n" + TILDE_PATH})),
            ("JSON escaped newline file URI", json.dumps({"log": "Error:\n" + FILE_URI_PATH})),
            ("RFC 8259 JSON escaped slashes", '{"path": "' + esc_slash_users + '"}'),
            ("ANSI SGR red Users", f"\x1b[31m{USERS_PATH}\x1b[0m"),
            ("ANSI SGR bold blue home", f"\x1b[1;34m{HOME_PATH}\x1b[0m"),
            ("ANSI SGR red Win drive", f"\x1b[31m{WIN_PATH}\x1b[0m"),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(base, sample, label=label, check_decide=(label in (
                "JSON escaped newline Users", "ANSI SGR red Users",
            )))

        # ANSI SGR before a traversing CI workspace traceback must redact in shown() / printable().
        with self.subTest(ci_shown_bypass="ANSI SGR CI_WORK traversal"):
            ansi_ci = f"\x1b[31m{CI_WORK}repo/../../{ACCOUNT}/secret\x1b[0m"
            self.assertEqual(scan.shown(ansi_ci, ""), "[redacted home-directory path]")
            self.assertEqual(fast.printable(ansi_ci), "[redacted home-directory path]")

        # Safe relative path controls must remain accepted.
        for safe in (
            "docs" + USERS_PATH,
            "bin" + HOME_PATH,
            "main" + USERS_PATH,
            "." + USERS_PATH,
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

    def test_rfc8089_vscode_nt_unc_and_shell_brace_quoted_home_paths_are_rejected(self):
        """Finding 4 (road/scan.py:30-47, 65-77): RFC 8089 4/5-slash UNC and WSL2 `file://` URIs,
        VS Code/LSP `%3A` drive-colon `file://` URIs, Windows NT `\\??\\` object paths,
        `\\\\.\\UNC\\wsl...`, SMB `\\\\host\\home\\...`, leading-backslash drive paths, and bash
        brace-expanded / quoted username segments bypass `PATH_START`."""
        base = self._repo()
        bypasses = (
            ("RFC 8089 4-slash UNC file URI", "file:////" + "/".join(("workstation", "Users", ACCOUNT, "notes.txt"))),
            ("RFC 8089 4-slash WSL2 file URI", "file:////" + "/".join(("wsl.localhost", "Ubuntu", "home", ACCOUNT, "notes.txt"))),
            ("RFC 8089 5-slash WSL2 file URI", "file://///" + "/".join(("wsl.localhost", "Ubuntu", "home", ACCOUNT, "notes.txt"))),
            ("RFC 8089 4-slash wsl$ file URI", "file:////" + "/".join(("wsl$", "Ubuntu", "home", ACCOUNT, "notes.txt"))),
            ("VS Code LSP lower %3a file URI", "file:///" + "/".join(("c%3a", "Users", ACCOUNT, "project", "x.py"))),
            ("VS Code LSP upper %3A file URI", "file:///" + "/".join(("C%3A", "Users", ACCOUNT, "project", "x.py"))),
            ("Windows NT object single-bs", BS + "??" + BS + WIN_PATH),
            ("Windows NT object double-bs", (BS * 2) + "??" + BS + WIN_PATH),
            ("Windows dot-UNC wsl.localhost", (BS * 2) + "." + BS + BS.join(("UNC", "wsl.localhost", "Ubuntu", "home", ACCOUNT, "notes.txt"))),
            ("Windows dot-UNC wsl$", (BS * 2) + "." + BS + BS.join(("UNC", "wsl$", "Ubuntu", "home", ACCOUNT, "notes.txt"))),
            ("Windows SMB home share UNC", (BS * 2) + BS.join(("fileserver", "home", ACCOUNT, "notes.txt"))),
            ("Windows leading-bs drive path", BS + WIN_PATH),
            ("bash brace username under Users", "/".join(("", "Users", "{libration-ci," + ACCOUNT + "}", "secret.txt"))),
            ("bash brace username under home", "/".join(("", "home", "{other," + ACCOUNT + "}", "secret.txt"))),
            ("shell double-quoted username", "/".join(("", "Users", f'"{ACCOUNT}"', "secret.txt"))),
            ("shell single-quoted username", "/".join(("", "Users", f"'{ACCOUNT}'", "secret.txt"))),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(base, sample, label=label, check_decide=(label in (
                "VS Code LSP upper %3A file URI", "Windows NT object single-bs",
            )))

        # Verify a Windows NT object namespace symlink target is caught by scan_change.
        with self.subTest(symlink="Windows NT object namespace target"):
            link_rel = "links/nt_obj.link"
            os.makedirs(os.path.join(self.dir, "links"), exist_ok=True)
            os.symlink(BS + "??" + BS + WIN_PATH, os.path.join(self.dir, link_rel))
            found = scan.scan_change(self.dir, [("A", link_rel)])
            self.assertNotEqual(found, [], "NT object namespace symlink target bypassed scan_change")
            self.assertNotIn(ACCOUNT, " ".join(found))

        # Safe controls must remain accepted.
        for safe in (
            RUNNER + "/stage-macos.sh",
            "/".join((".", "Users", ACCOUNT, "notes.txt")),
            "/".join(("docs", "Users", ACCOUNT, "notes.txt")),
            "https://example.edu" + HOME_PATH,
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)


if __name__ == "__main__":
    unittest.main()
