#!/usr/bin/env python3
r"""road/test_scan_attack_1072_r8_v1.py: independent adversarial witnesses for PR #1072 Round 8 (head a22373f).

Four deterministic failing witnesses targeting road/scan.py on head a22373f88c401d1191363068eace59c263a7baa2:
  1. `_ScanCtx` quote/expansion/comment desynchronization and `quad_dq_closed` hole
     (road/scan.py:369-387, 401-433, 485-560, 669-687, 705-710, 714-758): POSIX shell
     `"${X:-"..."}"` parameter expansions, Python 3.12+ PEP 701 nested same-quote f-strings,
     `quad_dq_closed` `last_dquote < close_end` (including valid 2-line bash scripts),
     JavaScript/TypeScript `/"/` regex literals, and JSON-encoded comments (`# "`, `/* " */`,
     `// "`) inside `_mask_ci_workspace()` admit parent traversals on both the exempted macOS
     runner prefix and the Ubuntu CI workspace root across `has_home_path`, `scan_text`,
     `shown`, `check-fast`, and `decide.attack`.
  2. `has_dot_risk_from` single-quote contraction heuristic (`first_shell_squote` /
     `last_close_squote`, road/scan.py:277-284, 301-313, 631): valid POSIX shell
     word-concatenated single quotes (`a'...'b`) wrapping zero-dot backtick command
     substitutions short-circuit past `_ScanCtx` on both the runner prefix and `CI_WORK`.
  3. Real POSIX `/bin/sh` & `/bin/bash` path-splitting and wildcard/cmdsub home paths bypass
     `PATH_START`, `_USER`, and `_TILDE_USER` (road/scan.py:49-57, 81-109, 175-194): empty-quote
     separator splitting, quoted-dot username prefixes, quote/backslash/brace-split `Users`/
     `home` directory segments, and POSIX globs/extglobs/command-substitutions in tilde
     traversals and `_USER`.
  4. Cross-platform toolchain home roots (Git Bash MSYS2 drive prefix, Cygwin cygdrive prefix,
     Electron `vscode-file` host URI, WSL2 distro-with-space UNC, NT Device Mup/LanmanRedirector,
     SMB `Users$` share), `_NON_FILE_URL` swallowing bare-drive `file:` percent-encoded colons/
     pipes, nested double-encoded JSON, non-ASCII JSON whitespace escapes (`\u3000`, `\u202f`),
     Python octal slash escapes (`\057`), and mixed ANSI+C1 / C0 / zero-width splitting bypass
     `road/scan.py` (road/scan.py:40, 58-72, 110-116, 165-174, 221-230, 727-728, 821-875).

Fictional data only; no network, no database, standard library only (Python 3.12+).
    python3 road/test_scan_attack_1072_r8_v1.py"""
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

ACCOUNT = "fictional-alice-1072r8"
RUNNER = "/".join(("", "Users", "libration-ci"))
CI_WORK = "/".join(("", "home", "runner", "work", ""))
USERS_DIR = "Us" + "ers"
HOME_DIR = "ho" + "me"
USERS_PATH = "/".join(("", USERS_DIR, ACCOUNT, "secret.txt"))
HOME_PATH = "/".join(("", HOME_DIR, ACCOUNT, "secret.txt"))
TILDE = "~"
BS = chr(92)
SHA = "d" * 40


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


class ScanAttack1072Round8V1(unittest.TestCase):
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

    def _assert_ci_redacted(self, sample, *, label, token=ACCOUNT, check_decide=False):
        with self.subTest(ci_shown_bypass=label):
            out_shown = scan.shown(sample, "")
            self.assertEqual(out_shown, "[redacted home-directory path]", out_shown)
            self.assertNotIn(token, out_shown)
            out_print = fast.printable(sample)
            self.assertEqual(out_print, "[redacted home-directory path]", out_print)
            if check_decide:
                self._assert_decide_redacts(sample, token)

    def test_scan_ctx_param_expansion_pep701_quad_quote_js_regex_and_json_comments(self):
        """Finding 1 (road/scan.py:369-387, 401-433, 485-560, 669-687, 705-710, 714-758):
        POSIX `${X:-"..."}` expansions, Python 3.12+ PEP 701 nested same-quote f-strings,
        `quad_dq_closed` `last_dquote < close_end`, JS/TS `/"/` regex literals, and JSON-encoded
        comments inside `_mask_ci_workspace()` desynchronize `_ScanCtx` and admit traversals."""
        base = self._repo()
        pep701_dq = f'f"{{d["p={RUNNER}/a /../{ACCOUNT}/secret"]}}"'
        pep701_sq = f"f'{{d['p={RUNNER}/a /../{ACCOUNT}/secret']}}'"
        pep701_quoted = f'f"{{d["a \'{RUNNER}/a\' /../{ACCOUNT}/secret"]}}"'
        for expr in (pep701_dq, pep701_sq, pep701_quoted):
            compile(expr, "<pep701>", "eval")  # verify valid Python 3.12+ syntax

        runner_bypasses = (
            ("POSIX ${X:-...} dquote sh -c",
             f'sh -c "${{X:-"cat {RUNNER}/my dir/../{ACCOUNT}/secret"}}"'),
            ("POSIX ${X:-...} dquote env HOME=",
             f'env "${{X:-"HOME={RUNNER}/my dir/../{ACCOUNT}/secret"}}"'),
            ("POSIX ${X:-...} dquote squoted token",
             f'echo "${{X:-"a \'{RUNNER}/a\' /../{ACCOUNT}/secret"}}"'),
            ("POSIX ${X:+...} dquote nested",
             f'echo "${{X:+" {RUNNER}/my dir/../{ACCOUNT}/secret"}}"'),
            ("JSON ${X:-...} dquote nested",
             json.dumps({"cmd": f'echo "${{X:-"a \'{RUNNER}/a\' /../{ACCOUNT}/secret"}}"'})),
            ("PEP701 f-string nested dquote p=", pep701_dq),
            ("PEP701 f-string nested squote p=", pep701_sq),
            ("PEP701 f-string nested dquote quoted", pep701_quoted),
            ("quad_dq_closed last_dquote < close_end",
             f'cat """hello"""" "{RUNNER}/a" /../{ACCOUNT}/secret'),
            ("JS regex literal quote parity",
             f'const r = /"/; const p = " {RUNNER}/my dir/../{ACCOUNT}/secret";'),
        )
        for label, sample in runner_bypasses:
            self._assert_rejected_everywhere(
                base, sample, label=label,
                check_decide=(label in (
                    "POSIX ${X:-...} dquote sh -c",
                    "PEP701 f-string nested dquote p=",
                    "quad_dq_closed last_dquote < close_end",
                    "JS regex literal quote parity",
                )),
            )

        # Valid 2-line bash script exploiting quad_dq_closed across line-by-line scan_text / check_scan.
        with self.subTest(case="quad_dq_closed 2-line bash script"):
            two_line = f'cat """hello"""" "{RUNNER}/a" /../{ACCOUNT}/secret\n"\n'
            self.assertNotEqual(scan.scan_text("script.sh", two_line), [])
            _put(self.dir, "notes.txt", two_line)
            verdict, words = fast.check_scan(self.dir, (base, [("M", "notes.txt")], []))
            self.assertEqual(verdict, "FAIL", words)
            self.assertNotIn(ACCOUNT, words)

        ci_bypasses = (
            ("CI POSIX ${X:-...} dquote sh -c",
             f'sh -c "${{X:-"cat {CI_WORK}my dir/../../{ACCOUNT}/secret"}}"'),
            ("CI JSON ${X:-...} dquote nested",
             json.dumps({"cmd": f'echo "${{X:-"a \'{CI_WORK}a\' /../../{ACCOUNT}/secret"}}"'})),
            ("CI PEP701 f-string nested dquote",
             f'f"{{d["p={CI_WORK}a /../../{ACCOUNT}/secret"]}}"'),
            ("CI quad_dq_closed last_dquote < close_end",
             f'cat """hello"""" "{CI_WORK}a" /../../{ACCOUNT}/secret'),
            ("CI JS regex literal quote parity",
             f'const r = /"/; const p = " {CI_WORK}my dir/../../{ACCOUNT}/secret";'),
            ("CI JSON # comment escaped dquote + nl",
             json.dumps({"cmd": f'# "\ncat "a \'{CI_WORK}a\' /../../{ACCOUNT}/secret"'})),
            ("CI JSON /* \" */ block comment",
             json.dumps({"cmd": f'/* " */ cat "a \'{CI_WORK}a\' /../../{ACCOUNT}/secret"'})),
            ("CI JSON // \" line comment + nl",
             json.dumps({"cmd": f'// "\ncat "a \'{CI_WORK}a\' /../../{ACCOUNT}/secret"'})),
        )
        for label, sample in ci_bypasses:
            self._assert_ci_redacted(
                sample, label=label,
                check_decide=(label in (
                    "CI POSIX ${X:-...} dquote sh -c",
                    "CI JSON # comment escaped dquote + nl",
                    "CI PEP701 f-string nested dquote",
                )),
            )

        # Safe controls remain accepted.
        for safe in (
            f'cp "{RUNNER}/a" ../other',
            f's = """hello""""; p = "{RUNNER}/a"  # ../other',
            json.dumps({"cmd": f'cp "{RUNNER}/a" ../other'}),
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)
        self.assertEqual(
            scan.shown(f'File "{CI_WORK}repo/a.py", line 1', ""),
            'File "[ci-workspace]/repo/a.py", line 1',
        )

    def test_backtick_squote_concat_heuristic_bypass(self):
        """Finding 2 (road/scan.py:277-284, 301-313, 631): `first_shell_squote` and
        `last_close_squote` skip quotes adjacent to letters, allowing POSIX shell word-concatenated
        single quotes (`a'...'b`) wrapping zero-dot backtick command substitutions to bypass
        `has_dot_risk_from` without ever invoking `_ScanCtx`."""
        base = self._repo()
        runner_bypasses = (
            ("POSIX a'...'b zero-dot backtick runner",
             f"cat a'`{RUNNER}/a` `printf %c%c 46 46` /{ACCOUNT}/x'b"),
            ("POSIX sh -c x'...'y zero-dot backtick runner",
             f"sh -c x'`{RUNNER}/a` `printf %c%c 46 46` /{ACCOUNT}/x'y"),
        )
        for label, sample in runner_bypasses:
            self._assert_rejected_everywhere(base, sample, label=label, check_decide=True)

        ci_bypasses = (
            ("CI POSIX a'...'b zero-dot backtick",
             f"cat a'`{CI_WORK}a` `printf %c%c 46 46` /{ACCOUNT}/x'b"),
            ("CI POSIX sh -c x'...'y zero-dot backtick",
             f"sh -c x'`{CI_WORK}a` `printf %c%c 46 46` /{ACCOUNT}/x'y"),
        )
        for label, sample in ci_bypasses:
            self._assert_ci_redacted(sample, label=label, check_decide=True)

        # Safe Markdown/prose controls remain accepted.
        for safe in (
            f"(`{RUNNER}`, note `.github/workflows/x.yml`)",
            f"don't touch `{RUNNER}/a`",
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

    def test_posix_shell_path_splitting_and_tilde_user_glob_cmdsub_bypasses(self):
        """Finding 3 (road/scan.py:49-57, 81-109, 175-194): real POSIX `/bin/sh` and `/bin/bash`
        empty-quote path splitting, quoted-dot usernames, quote/backslash/brace-split `Users`/
        `home` segments, and POSIX globs/extglobs/command-substitutions in `~/` and `_USER`
        bypass `PATH_START`."""
        base = self._repo()
        bypasses = (
            # Empty-quote path separator splitting
            ("POSIX empty dquotes Users", "/".join(("", USERS_DIR, '""', ACCOUNT, "secret.txt"))),
            ("POSIX empty squotes Users", "/".join(("", USERS_DIR, "''", ACCOUNT, "secret.txt"))),
            ("POSIX empty dquotes home", "/".join(("", HOME_DIR, '""', ACCOUNT, "secret.txt"))),
            ("POSIX empty squotes home", "/".join(("", HOME_DIR, "''", ACCOUNT, "secret.txt"))),
            ("POSIX dot + empty dquotes Users", "/".join(("", USERS_DIR, ".", '""', ACCOUNT, "secret.txt"))),
            ("POSIX tilde parent empty dquotes", "/".join((TILDE, "..", '""', ACCOUNT, "secret.txt"))),
            # Quoted-dot username prefixes
            ("POSIX dquoted dot username", "/".join(("", USERS_DIR, '"."' + ACCOUNT, "secret.txt"))),
            ("POSIX squoted dot username", "/".join(("", USERS_DIR, "'.'" + ACCOUNT, "secret.txt"))),
            ("POSIX ANSI-C dot username", "/".join(("", USERS_DIR, "$'.'" + ACCOUNT, "secret.txt"))),
            # Quote/backslash/brace-split Users and home segments
            ("POSIX dquoted Users dir", "/".join(("", f'"{USERS_DIR}"', ACCOUNT, "secret.txt"))),
            ("POSIX squoted Users dir", "/".join(("", f"'{USERS_DIR}'", ACCOUNT, "secret.txt"))),
            ("POSIX mid-dquote Users dir", "/".join(("", 'U"s"ers', ACCOUNT, "secret.txt"))),
            ("POSIX mid-squote Users dir", "/".join(("", "U's'ers", ACCOUNT, "secret.txt"))),
            ("POSIX bs-escaped Users dir", "/".join(("", "U" + BS + "sers", ACCOUNT, "secret.txt"))),
            ("POSIX bs-escaped home dir", "/".join(("", "h" + BS + "ome", ACCOUNT, "secret.txt"))),
            ("Bash brace-split Users dir", "/".join(("", "{" + USERS_DIR + ",tmp}", ACCOUNT, "secret.txt"))),
            ("Bash brace-split home dir", "/".join(("", "{" + HOME_DIR + ",tmp}", ACCOUNT, "secret.txt"))),
            ("Windows cmd quoted Users dir", BS.join(("C:", f'"{USERS_DIR}"', ACCOUNT, "secret.txt"))),
            # POSIX globs, extglobs, and command substitutions in ~/ and _USER
            ("POSIX tilde .? glob", "/".join((TILDE, ".?", ACCOUNT, "secret.txt"))),
            ("POSIX tilde .[.] glob", "/".join((TILDE, ".[.]", ACCOUNT, "secret.txt"))),
            ("POSIX tilde .[!a] glob", "/".join((TILDE, ".[!a]", ACCOUNT, "secret.txt"))),
            ("Bash tilde .@(.) extglob", "/".join((TILDE, ".@(.)", ACCOUNT, "secret.txt"))),
            ("POSIX tilde $(printf ..)", "/".join((TILDE, "$(printf ..)", ACCOUNT, "secret.txt"))),
            ("POSIX tilde `echo ..`", "/".join((TILDE, "`echo ..`", ACCOUNT, "secret.txt"))),
            ("POSIX Users ? glob user", "/".join(("", USERS_DIR, "?" + ACCOUNT[1:], "secret.txt"))),
            ("POSIX Users * glob user", "/".join(("", USERS_DIR, "*" + ACCOUNT[1:], "secret.txt"))),
            ("POSIX home ? glob user", "/".join(("", HOME_DIR, "?" + ACCOUNT[1:], "secret.txt"))),
            ("Bash Users @(a|b) extglob user", "/".join(("", USERS_DIR, f"@({ACCOUNT}|bob)", "secret.txt"))),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(
                base, sample, label=label,
                check_decide=(label in (
                    "POSIX empty dquotes Users",
                    "POSIX dquoted Users dir",
                    "POSIX tilde .? glob",
                    "POSIX Users ? glob user",
                )),
            )

        # Symlink target with empty-quote split Users path must be caught by scan_change.
        with self.subTest(symlink="POSIX empty dquotes Users target"):
            link_rel = "links/empty_quote.link"
            os.makedirs(os.path.join(self.dir, "links"), exist_ok=True)
            os.symlink("/".join(("", USERS_DIR, '""', ACCOUNT, "secret.txt")), os.path.join(self.dir, link_rel))
            found = scan.scan_change(self.dir, [("A", link_rel)])
            self.assertNotEqual(found, [], "empty-quote symlink target bypassed scan_change")
            self.assertNotIn(ACCOUNT, " ".join(found))

        # Safe controls remain accepted.
        for safe in (
            "/".join((TILDE, "Work", "repo", "file.py")),
            "/".join(("", USERS_DIR, "$USER", "repo")),
            RUNNER + "/stage-macos.sh",
            "/".join((".", USERS_DIR, ACCOUNT, "notes.txt")),
            "/".join(("docs", USERS_DIR, ACCOUNT, "notes.txt")),
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

    def test_cross_platform_roots_url_file_drive_nested_json_and_control_splitting(self):
        r"""Finding 4 (road/scan.py:40, 58-72, 110-116, 165-174, 221-230, 727-728, 821-875):
        `_NON_FILE_URL` swallows bare-drive percent-encoded `file:` URIs and Electron
        `vscode-file` host URIs; Git Bash MSYS2 and Cygwin drive roots, WSL2 spaced distros,
        NT Device Mup/LanmanRedirector, SMB `Users$`, nested double-encoded JSON, non-ASCII
        JSON whitespace (`\u3000`, `\u202f`), Python octal `\057`, and mixed ANSI+C1 / C0 /
        zero-width splitting bypass `road/scan.py`."""
        base = self._repo()
        bypasses = (
            # _NON_FILE_URL bare-drive file: swallowing and Electron vscode-file host
            ("https path file:C%3A user",
             "https://example.edu/" + "fi" + "le:C%3A" + USERS_PATH),
            ("https path api-file:C%3A user",
             "https://example.edu/api-" + "fi" + "le:C%3A" + USERS_PATH),
            ("https path file:C%7C user",
             "https://example.edu/" + "fi" + "le:C%7C" + USERS_PATH),
            ("Electron vscode-file host user",
             "vscode-" + "fi" + "le://vscode-app" + USERS_PATH),
            # Cross-platform Windows developer toolchain roots
            ("Git Bash MSYS2 drive root", "/".join(("", "c", USERS_DIR, ACCOUNT, "secret.txt"))),
            ("Cygwin cygdrive root", "/".join(("", "cygdrive", "c", USERS_DIR, ACCOUNT, "secret.txt"))),
            ("WSL2 UNC distro with space",
             (BS * 2) + BS.join(("wsl.localhost", "Ubuntu 24.04", HOME_DIR, ACCOUNT, "secret.txt"))),
            ("Windows NT Device Mup Users",
             BS + BS.join(("Device", "Mup", "server", USERS_DIR, ACCOUNT, "secret.txt"))),
            ("Windows NT LanmanRedirector Users",
             BS + BS.join(("Device", "LanmanRedirector", "server", USERS_DIR, ACCOUNT, "secret.txt"))),
            ("Windows SMB hidden Users$ share",
             (BS * 2) + BS.join(("server", USERS_DIR + "$", ACCOUNT, "secret.txt"))),
            # Nested JSON, non-ASCII JSON whitespace escapes, and Python octal escapes
            ("nested double-encoded JSON u0055",
             json.dumps({"msg": '{"p": "/' + BS + "u0055sers/" + ACCOUNT + '/secret"}'})),
            ("log-prefixed JSON u3000 CJK space",
             'INFO: {"log": "err' + BS + "u3000" + USERS_PATH + '"}'),
            ("log-prefixed JSON u202f NNBSP",
             'INFO: {"log": "err' + BS + "u202f" + USERS_PATH + '"}'),
            ("Python octal slash-escaped user path",
             'p = "' + BS + "057" + USERS_DIR + BS + "057" + ACCOUNT + BS + '057secret"'),
            # Mixed ANSI + lone C1, C0 control, and zero-width splitting
            ("mixed ANSI prefix + lone C1 split",
             "foo" + chr(0x1B) + "[31m" + "/".join(("", "U" + chr(0x8E) + "sers", ACCOUNT, "secret"))),
            ("C1 NEL prefix + lone C1 split",
             "foo" + chr(0x85) + "/".join(("", "U" + chr(0x8E) + "sers", ACCOUNT, "secret"))),
            ("C0 NUL split Users",
             "/".join(("", "U" + chr(0) + "sers", ACCOUNT, "secret"))),
            ("C0 BEL split Users",
             "/".join(("", "U" + chr(7) + "sers", ACCOUNT, "secret"))),
            ("Unicode ZWSP split Users",
             "/".join(("", "U" + chr(0x200B) + "sers", ACCOUNT, "secret"))),
            ("Unicode BOM split Users",
             "/".join(("", "U" + chr(0xFEFF) + "sers", ACCOUNT, "secret"))),
            ("Unicode ZWSP split runner dotdot",
             "/".join((RUNNER, "." + chr(0x200B) + ".", ACCOUNT, "secret"))),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(
                base, sample, label=label,
                check_decide=(label in (
                    "https path file:C%3A user",
                    "Git Bash MSYS2 drive root",
                    "nested double-encoded JSON u0055",
                    "mixed ANSI prefix + lone C1 split",
                    "Unicode ZWSP split Users",
                )),
            )

        # CI_WORK zero-width split dotdot must redact in shown() / printable() / decide.attack().
        self._assert_ci_redacted(
            CI_WORK + "/".join(("." + chr(0x200B) + ".", "." + chr(0x200B) + ".", ACCOUNT, "secret")),
            label="CI Unicode ZWSP split dotdot",
            check_decide=True,
        )

        # Symlink target using Git Bash MSYS2 drive root must be caught by scan_change.
        with self.subTest(symlink="Git Bash drive root symlink target"):
            link_rel = "links/git_bash.link"
            os.makedirs(os.path.join(self.dir, "links"), exist_ok=True)
            os.symlink("/".join(("", "c", USERS_DIR, ACCOUNT, "secret.txt")), os.path.join(self.dir, link_rel))
            found = scan.scan_change(self.dir, [("A", link_rel)])
            self.assertNotEqual(found, [], "Git Bash symlink target bypassed scan_change")
            self.assertNotIn(ACCOUNT, " ".join(found))

        # Safe controls remain accepted.
        for safe in (
            "https://example.edu" + HOME_PATH,
            "https://[2001:db8::1]" + HOME_PATH,
            "https://example.edu/" + TILDE + ACCOUNT + "/notes.txt",
            RUNNER + "/stage-macos.sh",
            "/".join(("docs", USERS_DIR, ACCOUNT, "notes.txt")),
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)


if __name__ == "__main__":
    unittest.main()
