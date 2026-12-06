#!/usr/bin/env python3
"""road/test_scan_attack_1072_r5.py: independent adversarial witnesses for PR #1072 Round 5 (head 12da6de).

Four deterministic failing witnesses targeting road/scan.py on head 12da6deebedf4c3592af15d179a5594042099567:
  1. `_NON_FILE_URL` (road/scan.py:54-60, 74) swallows personal home-directory paths across compact JSON
     arrays, Markdown tables, HTML tags, CSV/semicolon/parenthesis lists, and shell commands.
  2. ANSI SGR escape sequences (CSI `...m`) immediately preceding or inside home-directory paths defeat
     `PATH_START`'s negative lookbehind and `_USER` (road/scan.py:36, 63), bypassing `has_home_path`,
     `scan_text`, and `check_scan`, and leaking account names through `shown()` / `printable()`.
  3. `_QuoteScanner` and `_has_parent_traversal` (road/scan.py:97, 99, 113-477) desynchronize on valid
     POSIX shell nested quotes (`$(...)`, `${VAR:-"..."}`), backticks, brace-split parent segments,
     JSON-encoded single-quote/backslash shell escapes, Python triple-quoted strings, English contractions
     in error messages, and bare CR/newline in quoted paths, letting macOS CI runner and Ubuntu CI
     workspace parent traversals pass and leak via `shown()`.
  4. RFC 8089 4-/5-slash and mixed UNC `file` URIs, Windows device-namespace WSL2 UNC paths, VS Code
     percent-encoded drive `file` URIs, Samba/mixed UNC shares, and RFC 8259 JSON / POSIX escaped forward
     slashes bypass `PATH_START` (road/scan.py:28-47, 63-71).

Fictional data only; no network, no database, standard library only (Python 3.12+).
    python3 road/test_scan_attack_1072_r5.py"""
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
import scan  # noqa: E402

_loader = importlib.machinery.SourceFileLoader("check_fast", os.path.join(HERE, "check-fast"))
fast = importlib.util.module_from_spec(importlib.util.spec_from_loader("check_fast", _loader))
_loader.exec_module(fast)

ACCOUNT = "fictional-alice-1072r5"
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


class ScanAttack1072Round5(unittest.TestCase):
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

    def _assert_rejected_everywhere(self, base, sample, *, label, check_file=True):
        with self.subTest(case=label):
            self.assertTrue(scan.has_home_path(sample), sample)
            self.assertNotEqual(scan.scan_text("notes.txt", sample), [], sample)
            self.assertEqual(scan.shown(sample), "[redacted home-directory path]", sample)
            self.assertEqual(fast.printable(sample), "[redacted home-directory path]", sample)
            self.assertNotIn(ACCOUNT, scan.shown(sample))
            if check_file:
                _put(self.dir, "notes.txt", sample + "\n")
                verdict, words = fast.check_scan(self.dir, (base, [("M", "notes.txt")], [sample]))
            else:
                verdict, words = fast.check_scan(self.dir, (base, [], [sample]))
            self.assertEqual(verdict, "FAIL", words)
            self.assertNotIn(ACCOUNT, words)

    def test_non_file_url_does_not_swallow_adjacent_personal_home_paths(self):
        """Finding 1 (road/scan.py:54-60, 74): `_NON_FILE_URL` omits quoting/structural delimiters
        in its authority and allows `,`, `;`, `)` in its path, swallowing adjacent personal home
        paths in compact JSON arrays, Markdown tables, HTML tags, CSVs, and shell commands."""
        base = self._repo()
        mac = "/".join(("", "Users", ACCOUNT, "notes.txt"))
        lin = "/".join(("", "home", ACCOUNT, "notes.txt"))
        wsl = "/".join(("", "mnt", "c", "Users", ACCOUNT, "notes.txt"))
        apfs = "/".join(("", "System", "Volumes", "Data", "Users", ACCOUNT, "notes.txt"))
        win = "/".join(("C:", "Users", ACCOUNT, "notes.txt"))
        tilde = "~" + ACCOUNT + "/notes.txt"
        bypasses = (
            ("compact JSON array macOS", json.dumps(["https://example.edu", mac], separators=(",", ":"))),
            ("compact JSON array Linux", json.dumps(["https://example.edu", lin], separators=(",", ":"))),
            ("compact JSON array tilde", json.dumps(["https://example.edu", tilde], separators=(",", ":"))),
            ("compact JSON array WSL", json.dumps(["https://example.edu", wsl], separators=(",", ":"))),
            ("compact JSON array APFS", json.dumps(["https://example.edu", apfs], separators=(",", ":"))),
            ("Markdown table pipe macOS", f"|https://example.edu|{mac}|"),
            ("Markdown table pipe Linux", f"|https://example.edu|{lin}|"),
            ("HTML anchor macOS", f'<a href="https://example.edu">{mac}</a>'),
            ("CSV comma macOS", f"https://example.edu,{mac}"),
            ("semicolon macOS", f"https://example.edu;{mac}"),
            ("parenthesized URL macOS", f"(https://example.edu){mac}"),
            ("backtick after URL macOS", f"https://example.edu`{mac}`"),
            ("shell redirect after URL", f"curl https://example.edu&&cat<{mac}"),
            ("URL path comma macOS", f"https://example.edu/docs,{mac}"),
            ("URL path semicolon macOS", f"https://example.edu/docs;{mac}"),
            ("URL path comma Win drive", f"https://example.edu/docs,{win}"),
            ("URL path semicolon tilde", f"https://example.edu/docs;{tilde}"),
            ("URL path semicolon parent", f"https://example.edu/docs;..{mac}"),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(base, sample, label=label)

        # Safe non-file URLs must remain accepted.
        for safe in (
            "https://example.edu" + lin,
            "https://[2001:db8::1]" + lin,
            "https://example.edu/" + tilde,
            "https://example.edu/foo/.." + lin,
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)
                self.assertEqual(scan.shown(safe), safe)

    def test_ansi_escape_sequences_do_not_bypass_home_path_scan_or_shown_redaction(self):
        """Finding 2 (road/scan.py:36, 63, 480-590): ANSI SGR sequences end in `m` (matching `\\w`),
        defeating `PATH_START`'s negative lookbehind so ANSI-colored paths pass `check_scan` and
        leak personal usernames through `shown()` and `fast.printable()`."""
        base = self._repo()
        bypasses = (
            ("ANSI SGR macOS", "\x1b[31m" + "/".join(("", "Users", ACCOUNT, "notes.txt")) + "\x1b[0m"),
            ("ANSI SGR bold Linux", "\x1b[1;33m" + "/".join(("", "home", ACCOUNT, "notes.txt")) + "\x1b[0m"),
            ("ANSI SGR Win drive", "\x1b[31m" + BS.join(("C:", "Users", ACCOUNT, "notes.txt")) + "\x1b[0m"),
            ("ANSI SGR tilde", "\x1b[31m~" + ACCOUNT + "/notes.txt\x1b[0m"),
            ("ANSI SGR APFS", "\x1b[31m" + "/".join(("", "System", "Volumes", "Data", "Users", ACCOUNT, "notes.txt")) + "\x1b[0m"),
            ("ANSI SGR WSL mount", "\x1b[31m" + "/".join(("", "mnt", "c", "Users", ACCOUNT, "notes.txt")) + "\x1b[0m"),
            ("ANSI SGR WSL2 UNC", "\x1b[31m" + (BS * 2) + BS.join(("wsl.localhost", "Ubuntu", "home", ACCOUNT, "notes.txt")) + "\x1b[0m"),
            ("ANSI SGR file URI", "\x1b[31mfile://" + "/".join(("", "Users", ACCOUNT, "notes.txt")) + "\x1b[0m"),
            ("ANSI SGR embedded in user", "/".join(("", "Users", "")) + f"\x1b[31m{ACCOUNT}/notes.txt\x1b[0m"),
            ("ANSI SGR CI_WORK traversal", f"\x1b[31m{CI_WORK}repo/../../{ACCOUNT}/secret\x1b[0m"),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(base, sample, label=label)

        # Safe ANSI-colored non-home text and non-traversing public runner path stay allowed.
        self.assertFalse(scan.has_home_path("\x1b[31mplain failure\x1b[0m"))
        self.assertFalse(scan.has_home_path(f"\x1b[32m{RUNNER}/stage-macos.sh\x1b[0m"))

    def test_shell_expansions_json_escapes_triple_quotes_contractions_and_cr_do_not_bypass_traversal(self):
        """Finding 3 (road/scan.py:97, 99, 113-477): `_QuoteScanner` and `_has_parent_traversal`
        desynchronize on nested POSIX shell quotes, backticks, brace-split parent segments,
        JSON-encoded single-quote/backslash shell escapes, Python triple quotes, English
        contractions, and bare CR/newline in quoted paths."""
        base = self._repo()
        runner_bypasses = (
            ("bash dquote cmdsub inner dquote",
             f'echo "$(printf "%s" "{RUNNER}/my folder/../{ACCOUNT}/secret")"', True),
            ("bash dquote paramexp inner dquote",
             f'cat "${{DIR:-"{RUNNER}/my folder/../{ACCOUNT}/secret"}}"', True),
            ("bash runner + cmdsub dquote",
             f'cat "{RUNNER}/$(echo "my folder")/../{ACCOUNT}/secret"', True),
            ("bash runner + paramexp dquote",
             f'cat "{RUNNER}/${{DIR:-"my folder"}}/../{ACCOUNT}/secret"', True),
            ("bash unquoted backtick",
             f'cat {RUNNER}/`echo sub`/../../{ACCOUNT}/secret', True),
            ("bash brace split dot-brace",
             f'{RUNNER}/.{{.,}}/{ACCOUNT}/secret', True),
            ("bash brace split brace-dot",
             f'{RUNNER}/{{.,}}./{ACCOUNT}/secret', True),
            ("JSON squote quote-parity flip",
             json.dumps({"cmd": f'cat \'a"={RUNNER}/b" /../{ACCOUNT}/secret\''}), True),
            ("JSON unquoted escaped space",
             json.dumps({"cmd": f'cat "{RUNNER}"/my{BS} folder/../{ACCOUNT}/secret'}), True),
            ("JSON unquoted escaped dotdot",
             json.dumps({"cmd": f'cat "{RUNNER}"/.{BS}./{ACCOUNT}/secret'}), True),
            ("Python triple dquote",
             f'p = """see "{RUNNER}/my folder/../{ACCOUNT}/secret" """', True),
            ("Python triple squote",
             f"p = '''see '{RUNNER}/my folder/../{ACCOUNT}/secret' '''", True),
            ("Contraction before squote runner",
             f"FileNotFoundError: can't open '{RUNNER}/my folder/../{ACCOUNT}/secret'", True),
            ("Bare CR in dquote runner commit message",
             f'"{RUNNER}/a\r/../../{ACCOUNT}/secret"', False),
        )
        for label, sample, check_file in runner_bypasses:
            self._assert_rejected_everywhere(base, sample, label=label, check_file=check_file)

        ci_shown_bypasses = (
            ("CI_WORK bash cmdsub dquote", f'cat "{CI_WORK}$(echo "my repo")/../../{ACCOUNT}/secret"'),
            ("CI_WORK bash paramexp dquote", f'cat "{CI_WORK}${{DIR:-"my repo"}}/../../{ACCOUNT}/secret"'),
            ("CI_WORK bash unquoted backtick", f'cat {CI_WORK}`echo sub`/../../../{ACCOUNT}/secret'),
            ("CI_WORK bash brace split", f'{CI_WORK}repo/.{{.,}}/.{{.,}}/{ACCOUNT}/secret'),
            ("CI_WORK JSON squote parity flip", json.dumps({"cmd": f'cat \'a"={CI_WORK}b" /../../{ACCOUNT}/secret\''})),
            ("CI_WORK JSON escaped space", json.dumps({"cmd": f'cat "{CI_WORK}a"/my{BS} repo/../../{ACCOUNT}/secret'})),
            ("CI_WORK JSON escaped dotdot", json.dumps({"cmd": f'cat "{CI_WORK}a"/.{BS}./.{BS}./{ACCOUNT}/secret'})),
            ("CI_WORK contraction before squote", f"FileNotFoundError: can't open '{CI_WORK}my repo/../../{ACCOUNT}/secret'"),
            ("CI_WORK bare CR in dquote", f'"{CI_WORK}a\r/../../{ACCOUNT}/secret"'),
            ("CI_WORK newline in dquote", f'"{CI_WORK}a\n/../../{ACCOUNT}/secret"'),
        )
        for label, sample in ci_shown_bypasses:
            with self.subTest(ci_shown_bypass=label):
                out_shown = scan.shown(sample, "")
                self.assertEqual(out_shown, "[redacted home-directory path]", out_shown)
                self.assertNotIn(ACCOUNT, out_shown)
                if "\n" not in sample:
                    self.assertEqual(fast.printable(sample), "[redacted home-directory path]")

        # Safe controls must remain accepted.
        for safe in (
            f'cp "{RUNNER}/a" ../other',
            f'PATH="$HOME":{RUNNER}/bin ./../other',
            json.dumps({"cmd": f'cp "{RUNNER}/a" ../other'}),
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

    def test_rfc8089_unc_uris_device_wsl2_vscode_uri_and_json_escaped_slashes_are_rejected(self):
        """Finding 4 (road/scan.py:28-47, 63-71): RFC 8089 4-/5-slash and mixed UNC `file` URIs,
        Windows device-namespace WSL2 UNC paths, VS Code percent-encoded drive URIs, Samba/mixed
        UNC shares, and RFC 8259 JSON / POSIX escaped forward slashes bypass `PATH_START`."""
        base = self._repo()
        bypasses = (
            ("RFC8089 4-slash wsl.localhost",
             "file:////" + "/".join(("wsl.localhost", "Ubuntu", "home", ACCOUNT, "notes.txt"))),
            ("RFC8089 4-slash wsl dollar",
             "file:////" + "/".join(("wsl$", "Ubuntu", "home", ACCOUNT, "notes.txt"))),
            ("RFC8089 5-slash wsl.localhost",
             "file://///" + "/".join(("wsl.localhost", "Ubuntu", "home", ACCOUNT, "notes.txt"))),
            ("RFC8089 4-slash localhost Users",
             "file:////" + "/".join(("localhost", "Users", ACCOUNT, "notes.txt"))),
            ("file URI mixed backslash admin UNC",
             "file:///" + (BS * 2) + BS.join(("localhost", "c$", "Users", ACCOUNT, "notes.txt"))),
            ("file URI mixed backslash wsl.localhost",
             "file:///" + (BS * 2) + BS.join(("wsl.localhost", "Ubuntu", "home", ACCOUNT, "notes.txt"))),
            ("Win device UNC wsl.localhost",
             (BS * 2) + "." + BS + BS.join(("UNC", "wsl.localhost", "Ubuntu", "home", ACCOUNT, "notes.txt"))),
            ("Win device UNC wsl dollar",
             (BS * 2) + "." + BS + BS.join(("UNC", "wsl$", "Ubuntu", "home", ACCOUNT, "notes.txt"))),
            ("VS Code percent-encoded drive URI",
             "file:///" + "/".join(("c%3A", "Users", ACCOUNT, "notes.txt"))),
            ("Samba UNC home share",
             (BS * 2) + BS.join(("fileserver", "home", ACCOUNT, "notes.txt"))),
            ("Mixed-slash UNC Users share",
             (BS * 2) + "fileserver/" + "/".join(("Users", ACCOUNT, "notes.txt"))),
            ("RFC8259 JSON escaped slash macOS",
             '{"path": "' + (BS + "/").join(("", "Users", ACCOUNT, "notes.txt")) + '"}'),
            ("RFC8259 JSON escaped slash Linux",
             '{"path": "' + (BS + "/").join(("", "home", ACCOUNT, "notes.txt")) + '"}'),
            ("POSIX bash escaped slash macOS",
             "cat " + (BS + "/").join(("", "Users", ACCOUNT, "notes.txt"))),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(base, sample, label=label)

        # Safe controls must remain accepted.
        for safe in (
            "file:///etc/hosts",
            (BS * 2) + BS.join(("fileserver", "public", "readme.txt")),
            "/".join(("docs", "Users", ACCOUNT, "notes.txt")),
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)


if __name__ == "__main__":
    unittest.main()
