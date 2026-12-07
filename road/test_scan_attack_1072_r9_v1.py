#!/usr/bin/env python3
r"""road/test_scan_attack_1072_r9_v1.py: independent adversarial witnesses for PR #1072 Round 9 (head 6a27b9b).

Four deterministic failing witnesses targeting road/scan.py on head 6a27b9b4025fedb1e0eff48be9e08646b8c3082d:
  1. `_ScanCtx`, `_scan_js_regex_slash`, and `_mask_ci_workspace` desynchronizations
     (road/scan.py:269-279, 303-354, 463-513, 585-610, 650-699, 811-861, 864-908):
     `_scan_js_regex_slash` returns `(False, j)` (re-entering on the closing slash), ignores
     backticks so JS `/` or regexes skip template-literal opening backticks to `first_q`, and
     omits ECMAScript regex-prefix keywords `instanceof` (10 chars, truncated by `pos - 7`) and
     `default`; `_P_IN_TRIPLE_DQUOTE` ignores POSIX `$(...)` / `${...}` expansions containing
     triple quotes; `_P_OUTSIDE` ignores HTML/Markdown `<!-- ... -->` comments and skips ES2022
     `#field` opening backticks; `quad_dq_closed` admits 2-line POSIX scripts; and JSON
     `in_json_str` inside `_mask_ci_workspace()` fails to poison on RFC 8259 `\/` slashes and
     odd-quote triple-quoted strings, leaking traversals across both exempted prefixes.
  2. Everyday shell quoting across separators, empty-quote+backslash roots, brace expansions,
     POSIX globs/extglobs, and tilde quoting/braces bypass `_unwrap_shell_tokens` and
     `PATH_START` (road/scan.py:34-40, 89-123, 260-268, 979-1071): spanning quotes across
     slashes/drive prefixes (including `$'...'`, `$"..."`, and Windows `cmd`), `/""\Users/...`,
     slash-spanning / multi-brace / `{a..z}` sequence / backslash-bearing / 2-level nested
     brace expansions, root-directory globs/extglobs, and quoted/brace-prefixed tilde paths.
  3. Escaped invisible/format characters, missing Unicode `Cf`/`Mn` characters, double-encoded
     log-prefixed JSON, and combined ANSI+shell splitting bypass `road/scan.py`
     (road/scan.py:171-185, 247-259, 877, 943-959, 962-977, 1084-1136): `_decode_esc_match`
     turns `\u200b`/`\ufeff` into ASCII spaces instead of stripping, `_ESC_DECODE_RE` omits
     `\u00ad`/`\u200c`/`\u200d`/`\u2060`/`\u034f`/`\u061c`/`\ufe00`/`\x8e`/`\u008e`/
     `\u{...}`/`\U0000200b`/`\0`/`\7`/`\a`, `_INVIS_CTRL_CLS` omits Unicode Tag (`U+E0001..`),
     VS Supplement (`U+E0100..`), Hangul Filler (`U+3164`), and Mongolian FVS (`U+180B`)
     (including CI workspace leaks in `shown()`), single-pass decode misses double-encoded
     log-prefixed JSON, and `_ANSI_PATH_BOUNDARY` misses ANSI-prefixed+split shell roots.
  4. RFC 8089 percent-encoded `file:` home URIs, IPv6 bracketed Windows shares, and Windows
     drive-relative / macOS `/Volumes/` home roots bypass `PATH_START`
     (road/scan.py:32-44, 70-88, 201-220).

Fictional data only; no network, no database, standard library only (Python 3.12+).
    python3 road/test_scan_attack_1072_r9_v1.py"""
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

ACCOUNT = "fictional-alice-1072r9"
RUNNER = "/".join(("", "Users", "libration-ci"))
CI_WORK = "/".join(("", "home", "runner", "work", ""))
USERS_DIR = "Us" + "ers"
HOME_DIR = "ho" + "me"
FILE_SCH = "fi" + "le:"
TILDE = "~"
BS = chr(92)
SHA = "e" * 40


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


class ScanAttack1072Round9V1(unittest.TestCase):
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

    def test_scan_ctx_js_regex_sh_triple_quote_html_comment_and_json_ci_desyncs(self):
        """Finding 1 (road/scan.py:269-279, 303-354, 463-513, 585-610, 650-699, 811-861, 864-908):
        `_scan_js_regex_slash` closing-slash re-entry, ignored backticks, and missing ECMAScript
        `instanceof`/`default` keywords; POSIX triple-dquote expansions; HTML/Markdown `<!--`
        comments; ES2022 `#field` multiline templates; 2-line `quad_dq_closed` scripts; and JSON
        `\\/` / triple-quote desyncs inside `_mask_ci_workspace()` admit parent traversals."""
        base = self._repo()
        runner_bypasses = (
            ("JS div + template squote",
             f"const x = a / b; const s = `'${{' {RUNNER}/my dir/../{ACCOUNT}/secret'}}`;", False),
            ("JS regex /-/ + template squote",
             f"const r = /-/; const s = `'${{' {RUNNER}/my dir/../{ACCOUNT}/secret'}}`;", False),
            ("JS regex /do/ + template squote",
             f"const r = /do/; const s = `'${{' {RUNNER}/my dir/../{ACCOUNT}/secret'}}`;", False),
            ("JS instanceof regex quote parity",
             f'const x = a instanceof/"/; const p = " {RUNNER}/my dir/../{ACCOUNT}/secret";', False),
            ("JS export default regex quote parity",
             f'export default/"/; const p = " {RUNNER}/my dir/../{ACCOUNT}/secret";', False),
            ("JSON JS instanceof regex",
             json.dumps({"cmd": f'const x = a instanceof/"/; const p = "a \'{RUNNER}/a\' /../{ACCOUNT}/secret";'}), False),
            ("JSON JS export default regex",
             json.dumps({"cmd": f'export default/"/; const p = "a \'{RUNNER}/a\' /../{ACCOUNT}/secret";'}), False),
            ("JS ES2022 private #field template multiline",
             f"class C {{ #x = `\n`; y = `a'${{' {RUNNER}/my dir/../{ACCOUNT}/secret'}}`; }}", True),
            ("POSIX sh triple-dq cmdsub bypass",
             f'echo """$(echo \'"""\')\' {RUNNER}/my dir/../{ACCOUNT}/secret"', False),
            ("POSIX sh triple-dq param-exp bypass",
             f'echo """${{X:-\'"""\'}}\' {RUNNER}/my dir/../{ACCOUNT}/secret"', False),
            ("HTML/MD block comment dquote",
             f'<!-- " --> <a href=" {RUNNER}/my dir/../{ACCOUNT}/secret">', False),
            ("HTML/MD block comment squote",
             f"<!-- ' --> <a href=' {RUNNER}/my dir/../{ACCOUNT}/secret'>", False),
        )
        for label, sample, is_ml in runner_bypasses:
            self._assert_rejected_everywhere(
                base, sample, label=label, multiline=is_ml,
                check_decide=(label in (
                    "JS div + template squote",
                    "JS instanceof regex quote parity",
                    "POSIX sh triple-dq cmdsub bypass",
                    "HTML/MD block comment dquote",
                )),
            )

        # Valid 2-line POSIX sh script exploiting quad_dq_closed via ` = ` + ` #...`.
        with self.subTest(case="POSIX sh quad_dq_closed 2-line script"):
            two_line = f'cat """hello"""" = "{RUNNER}/a" #/../{ACCOUNT}/secret\n"\n'
            self.assertNotEqual(scan.scan_text("script.sh", two_line), [])
            _put(self.dir, "notes.txt", two_line)
            verdict, words = fast.check_scan(self.dir, (base, [("M", "notes.txt")], []))
            self.assertEqual(verdict, "FAIL", words)
            self.assertNotIn(ACCOUNT, words)

        # Valid RFC 8259 JSON payloads exploiting `\/` and triple-quote runs inside _mask_ci_workspace.
        json_rfc_regex = (
            '{"cmd": "const r = ' + BS + '/' + BS + '"' + BS + '/; const p = '
            + BS + '"a \'' + CI_WORK + 'a\' /../../' + ACCOUNT + '/secret' + BS + '";"}'
        )
        json_rfc_comment = (
            '{"cmd": "' + BS + '/* ' + BS + '" *' + BS + '/ cat '
            + BS + '"a \'' + CI_WORK + 'a\' /../../' + ACCOUNT + '/secret' + BS + '""}'
        )
        json.loads(json_rfc_regex)
        json.loads(json_rfc_comment)

        ci_bypasses = (
            ("CI JS div + template squote",
             f"const x = a / b; const s = `'${{' {CI_WORK}my dir/../../{ACCOUNT}/secret'}}`;", False),
            ("CI JS regex /-/ + template squote",
             f"const r = /-/; const s = `'${{' {CI_WORK}my dir/../../{ACCOUNT}/secret'}}`;", False),
            ("CI JS instanceof regex",
             f'const x = a instanceof/"/; const p = " {CI_WORK}my dir/../../{ACCOUNT}/secret";', False),
            ("CI JS export default regex",
             f'export default/"/; const p = " {CI_WORK}my dir/../../{ACCOUNT}/secret";', False),
            ("CI JSON JS instanceof regex",
             json.dumps({"cmd": f'const x = a instanceof/"/; const p = "a \'{CI_WORK}a\' /../../{ACCOUNT}/secret";'}), False),
            ("CI JSON RFC8259 \\/\\\"\\/ JS regex", json_rfc_regex, False),
            ("CI JSON RFC8259 \\/* \\\" *\\/ comment", json_rfc_comment, False),
            ("CI JSON Python triple-dq odd quote",
             json.dumps({"cmd": f's = """a"b"""; p = "a \'{CI_WORK}a\' /../../{ACCOUNT}/secret"'}), False),
            ("CI JSON Python triple-sq odd quote",
             json.dumps({"cmd": f"s = '''a'b'''; p = 'a \"{CI_WORK}a\" /../../{ACCOUNT}/secret'"}), False),
            ("CI POSIX sh triple-dq cmdsub",
             f'echo """$(echo \'"""\')\' {CI_WORK}my dir/../../{ACCOUNT}/secret"', False),
            ("CI POSIX sh triple-dq param-exp",
             f'echo """${{X:-\'"""\'}}\' {CI_WORK}my dir/../../{ACCOUNT}/secret"', False),
            ("CI HTML/MD block comment dquote",
             f'<!-- " --> <a href=" {CI_WORK}my dir/../../{ACCOUNT}/secret">', False),
            ("CI JS ES2022 private #field multiline",
             f"class C {{ #x = `\n`; y = `a'${{' {CI_WORK}my dir/../../{ACCOUNT}/secret'}}`; }}", True),
        )
        for label, sample, is_ml in ci_bypasses:
            self._assert_ci_redacted(
                sample, label=label, multiline=is_ml,
                check_decide=(label in (
                    "CI JS div + template squote",
                    "CI JSON RFC8259 \\/\\\"\\/ JS regex",
                    "CI JSON Python triple-dq odd quote",
                    "CI POSIX sh triple-dq cmdsub",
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

    def test_shell_spanning_quotes_braces_globs_and_tilde_quoting_bypass_scan(self):
        """Finding 2 (road/scan.py:34-40, 89-123, 260-268, 979-1071): everyday shell quoting
        spanning path separators, empty-quote+backslash roots, slash-spanning/multi-brace/
        sequence/backslash-bearing/nested brace expansions, root-dir globs/extglobs, and
        quoted/brace-prefixed tilde paths bypass `_unwrap_shell_tokens` and `PATH_START`."""
        base = self._repo()
        bypasses = (
            # Spanning quotes across slashes & drive prefixes
            ("sh dquoted /Users + slash", f'"/{USERS_DIR}"/{ACCOUNT}/secret'),
            ("sh squoted /Users + slash", f"'/{USERS_DIR}'/{ACCOUNT}/secret"),
            ("sh dquoted /home + slash", f'"/{HOME_DIR}"/{ACCOUNT}/secret'),
            ("sh squoted /home + slash", f"'/{HOME_DIR}'/{ACCOUNT}/secret"),
            ("sh partial dquoted /Us+ers", f'"/Us"ers/{ACCOUNT}/secret'),
            ("sh partial squoted /Us+ers", f"'/Us'ers/{ACCOUNT}/secret"),
            ("sh partial dquoted /ho+me", f'"/ho"me/{ACCOUNT}/secret'),
            ("sh dquoted leading slash + Users", f'"/"{USERS_DIR}/{ACCOUNT}/secret'),
            ("sh squoted leading slash + Users", f"'/'{USERS_DIR}/{ACCOUNT}/secret"),
            ("sh dquoted leading slash + home", f'"/"{HOME_DIR}/{ACCOUNT}/secret'),
            ("bash ANSI-C $'/Users' + slash", f"$'/{USERS_DIR}'/{ACCOUNT}/secret"),
            ("bash locale $\"/Users\" + slash", f'$"/{USERS_DIR}"/{ACCOUNT}/secret'),
            ("bash ANSI-C $'\\x2f'Users", f"$'{BS}x2f'{USERS_DIR}/{ACCOUNT}/secret"),
            ("bash ANSI-C $'\\57'Users", f"$'{BS}57'{USERS_DIR}/{ACCOUNT}/secret"),
            ("sh dquoted /Users + runner traversal", f'"/{USERS_DIR}"/libration-ci/../{ACCOUNT}/secret'),
            ("sh dquoted APFS root", f'"/System/Volumes/Data/{USERS_DIR}"/{ACCOUNT}/secret'),
            ("sh dquoted Git Bash root", f'"/c/{USERS_DIR}"/{ACCOUNT}/secret'),
            ("sh dquoted WSL root", f'"/mnt/c/{USERS_DIR}"/{ACCOUNT}/secret'),
            ("Windows cmd dquoted C:\\Users", f'"C:{BS}{USERS_DIR}"{BS}{ACCOUNT}{BS}secret'),
            ("Windows cmd dquoted C: drive", f'"C:"{BS}{USERS_DIR}{BS}{ACCOUNT}{BS}secret'),
            ("Windows cmd C:\"\\Users\"", f'C:"{BS}{USERS_DIR}"{BS}{ACCOUNT}{BS}secret'),
            # Empty-quote + backslash root
            ("sh empty dquote + bs Users", f'/""{BS}{USERS_DIR}/{ACCOUNT}/secret'),
            ("sh empty squote + bs Users", f"/''{BS}{USERS_DIR}/{ACCOUNT}/secret"),
            # Bash brace expansions (slash-spanning, multi-brace, sequence, backslash, 2-level nested)
            ("bash brace {/Users,/tmp}", f'{{/{USERS_DIR},/tmp}}/{ACCOUNT}/secret'),
            ("bash brace {/home,/tmp}", f'{{/{HOME_DIR},/tmp}}/{ACCOUNT}/secret'),
            ("bash brace /{Users/,tmp/}", f'/{{{USERS_DIR}/,tmp/}}{ACCOUNT}/secret'),
            (f"bash brace /{{{USERS_DIR}/user,tmp}}", f'/{{{USERS_DIR}/{ACCOUNT},tmp}}/secret'),
            (f"bash brace /{{{HOME_DIR}/user,tmp}}", f'/{{{HOME_DIR}/{ACCOUNT},tmp}}/secret'),
            ("bash multi-brace /{U,u}ser{s,z}", f'/{{U,u}}ser{{s,z}}/{ACCOUNT}/secret'),
            ("bash multi-brace /U{s,x}er{s,z}", f'/U{{s,x}}er{{s,z}}/{ACCOUNT}/secret'),
            ("bash multi-brace /{h,H}om{e,E}", f'/{{h,H}}om{{e,E}}/{ACCOUNT}/secret'),
            ("bash seq-brace /{T..V}sers", f'/{{T..V}}sers/{ACCOUNT}/secret'),
            ("bash seq-brace /U{r..t}ers", f'/U{{r..t}}ers/{ACCOUNT}/secret'),
            ("bash seq-brace /h{n..p}me", f'/h{{n..p}}me/{ACCOUNT}/secret'),
            ("bash bs-prefix brace /\\U{s,x}ers", f'/{BS}U{{s,x}}ers/{ACCOUNT}/secret'),
            ("bash bs-inner brace /{U\\sers,tmp}", f'/{{U{BS}sers,tmp}}/{ACCOUNT}/secret'),
            ("bash bs-inner brace /{\\Users,tmp}", f'/{{{BS}{USERS_DIR},tmp}}/{ACCOUNT}/secret'),
            ("log-JSON quoted brace /{\\\"Users\\\",tmp}",
             f'INFO: {{"cmd": "/{{{BS}"{USERS_DIR}{BS}",tmp}}/{ACCOUNT}/secret"}}'),
            ("bash 2-level nested brace Users", f'/{{{{{{{USERS_DIR},a}},b}},c}}/{ACCOUNT}/secret'),
            # POSIX globs & bash extglobs in root directory
            ("sh glob /[U]sers", f'/[U]sers/{ACCOUNT}/secret'),
            ("sh glob /U[s]ers", f'/U[s]ers/{ACCOUNT}/secret'),
            ("sh glob /[h]ome", f'/[h]ome/{ACCOUNT}/secret'),
            ("bash extglob /@(Users|tmp)", f'/@({USERS_DIR}|tmp)/{ACCOUNT}/secret'),
            ("bash extglob /@(home|tmp)", f'/@({HOME_DIR}|tmp)/{ACCOUNT}/secret'),
            # Tilde quoting & brace-prefixed traversal
            ("sh tilde quoted sub traversal", f'{TILDE}/"sub/../../{ACCOUNT}/secret"'),
            ("sh tilde user dquoted file", f'{TILDE}{ACCOUNT}/"secret.txt"'),
            ("sh tilde user squoted file", f"{TILDE}{ACCOUNT}/'secret.txt'"),
            ("sh tilde user bs-escaped file", f'{TILDE}{ACCOUNT}/{BS}secret.txt'),
            ("bash tilde sub brace traversal", f'{TILDE}/sub{{1,2}}/../../{ACCOUNT}/secret'),
            ("bash tilde dotdot brace traversal", f'{TILDE}/..{{,/{ACCOUNT}/secret}}'),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(
                base, sample, label=label,
                check_decide=(label in (
                    "sh dquoted /Users + slash",
                    "bash brace {/Users,/tmp}",
                    "bash bs-inner brace /{U\\sers,tmp}",
                    "sh tilde quoted sub traversal",
                )),
            )

        # Symlink target using spanning-quoted /Users must be caught by scan_change.
        with self.subTest(symlink="spanning-quoted Users target"):
            link_rel = "links/quoted_users.link"
            os.makedirs(os.path.join(self.dir, "links"), exist_ok=True)
            os.symlink(f'"/{USERS_DIR}"/{ACCOUNT}/secret', os.path.join(self.dir, link_rel))
            found = scan.scan_change(self.dir, [("A", link_rel)])
            self.assertNotEqual(found, [], "spanning-quoted symlink target bypassed scan_change")
            self.assertNotIn(ACCOUNT, " ".join(found))

        # Safe controls remain accepted.
        for safe in (
            "/".join((TILDE, "Work", "repo", "file.py")),
            "/".join(("", USERS_DIR, "$USER", "repo")),
            RUNNER + "/stage-macos.sh",
            "/".join((".", USERS_DIR, ACCOUNT, "notes.txt")),
            "/".join(("docs", USERS_DIR, ACCOUNT, "notes.txt")),
            f'"!{TILDE}a/"',
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

    def test_escaped_invisible_chars_unicode_tags_double_log_json_and_ansi_shell_split(self):
        r"""Finding 3 (road/scan.py:171-185, 247-259, 877, 943-959, 962-977, 1084-1136):
        `_decode_esc_match` maps `\u200b`/`\ufeff` to `" "`; `_ESC_DECODE_RE` omits `\u00ad`,
        `\u200c`, `\u200d`, `\u2060`, `\u034f`, `\u061c`, `\ufe00`, `\x8e`, `\u008e`, `\u{...}`,
        `\U0000200b`, `\0`/`\7`/`\a`; `_INVIS_CTRL_CLS` omits Unicode Tag (`U+E0001..`), VS
        Supplement (`U+E0100..`), Hangul Filler (`U+3164`), and Mongolian FVS (`U+180B`)
        (including CI workspace leaks in `shown()`); single-pass decode misses double-encoded
        log-prefixed JSON; and `_ANSI_PATH_BOUNDARY` misses ANSI-prefixed+split shell roots."""
        base = self._repo()
        bypasses = (
            # Escaped invisible/format chars in Python/JS/log-JSON strings
            ("Py/JS escaped \\u200b split Users", f'p = "/U{BS}u200bsers/{ACCOUNT}/secret"'),
            ("Py/JS escaped \\ufeff split Users", f'p = "/U{BS}ufeffsers/{ACCOUNT}/secret"'),
            ("Py/JS escaped \\u00ad split Users", f'p = "/U{BS}u00adsers/{ACCOUNT}/secret"'),
            ("Py/JS escaped \\u200c split Users", f'p = "/U{BS}u200csers/{ACCOUNT}/secret"'),
            ("Py/JS escaped \\u200d split Users", f'p = "/U{BS}u200dsers/{ACCOUNT}/secret"'),
            ("Py/JS escaped \\u2060 split Users", f'p = "/U{BS}u2060sers/{ACCOUNT}/secret"'),
            ("Py/JS escaped \\u034f split Users", f'p = "/U{BS}u034fsers/{ACCOUNT}/secret"'),
            ("Py/JS escaped \\u061c split Users", f'p = "/U{BS}u061csers/{ACCOUNT}/secret"'),
            ("Py/JS escaped \\ufe00 split Users", f'p = "/U{BS}ufe00sers/{ACCOUNT}/secret"'),
            ("Py/JS escaped \\x8e split Users", f'p = "/U{BS}x8esers/{ACCOUNT}/secret"'),
            ("Py/JS escaped \\u008e split Users", f'p = "/U{BS}u008esers/{ACCOUNT}/secret"'),
            ("JS escaped \\u{200b} split Users", f'const p = "/U{BS}u{{200b}}sers/{ACCOUNT}/secret";'),
            ("JS escaped \\u{ad} split Users", f'const p = "/U{BS}u{{ad}}sers/{ACCOUNT}/secret";'),
            ("Py escaped \\U0000200b split Users", f'p = "/U{BS}U0000200bsers/{ACCOUNT}/secret"'),
            ("Py escaped \\0 split Users", f'p = "/U{BS}0sers/{ACCOUNT}/secret"'),
            ("Py escaped \\000 split Users", f'p = "/U{BS}000sers/{ACCOUNT}/secret"'),
            ("Py escaped \\7 split Users", f'p = "/U{BS}7sers/{ACCOUNT}/secret"'),
            ("Py escaped \\a split Users", f'p = "/U{BS}asers/{ACCOUNT}/secret"'),
            ("Py escaped \\7 prefix Users", f'p = "err{BS}7/{USERS_DIR}/{ACCOUNT}/secret"'),
            ("Py escaped \\a prefix Users", f'p = "err{BS}a/{USERS_DIR}/{ACCOUNT}/secret"'),
            ("log-JSON escaped \\u200b split Users", f'INFO: {{"p": "/U{BS}u200bsers/{ACCOUNT}/secret"}}'),
            ("log-JSON escaped \\u00ad split Users", f'INFO: {{"p": "/U{BS}u00adsers/{ACCOUNT}/secret"}}'),
            # Raw Unicode Cf/Mn invisible chars missing from _INVIS_CTRL_CLS
            ("Raw Unicode Tag U+E0001 split Users", f"/U\U000e0001sers/{ACCOUNT}/secret"),
            ("Raw Unicode Tag U+E0020 split Users", f"/U\U000e0020sers/{ACCOUNT}/secret"),
            ("Raw Unicode VS17 U+E0100 split Users", f"/U\U000e0100sers/{ACCOUNT}/secret"),
            ("Raw Hangul Filler U+3164 split Users", f"/U\u3164sers/{ACCOUNT}/secret"),
            ("Raw Mongolian FVS1 U+180B split Users", f"/U\u180bsers/{ACCOUNT}/secret"),
            # Double-encoded log-prefixed JSON
            ("log-JSON double-encoded \\\\\\\\u002f",
             f'INFO: {{"msg": "{BS}"p{BS}": {BS}"{BS}{BS}{BS}{BS}u002f{USERS_DIR}'
             f'{BS}{BS}{BS}{BS}u002f{ACCOUNT}{BS}{BS}{BS}{BS}u002fsecret{BS}""}}'),
            # Combined ANSI prefix + split on quoted/backslash/brace shell roots
            ("ANSI prefix + split quoted Users",
             f'foo\x1b[31m/"U\x1b[0msers"/{ACCOUNT}/secret'),
            ("ANSI prefix + split bs Users",
             f'foo\x1b[31m/U{BS}s\x1b[0mers/{ACCOUNT}/secret'),
            ("ANSI prefix + split brace Users",
             f'foo\x1b[31m/{{U\x1b[0msers,tmp}}/{ACCOUNT}/secret'),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(
                base, sample, label=label,
                check_decide=(label in (
                    "Py/JS escaped \\u200b split Users",
                    "Py/JS escaped \\u00ad split Users",
                    "Raw Unicode Tag U+E0001 split Users",
                    "ANSI prefix + split quoted Users",
                )),
            )

        # Ubuntu CI_WORK dotdot split by Unicode Tag / VS Supplement must redact in shown().
        for label, ci_sample in (
            ("CI Raw Unicode Tag U+E0001 dotdot",
             f"{CI_WORK}.\U000e0001./.\U000e0001./{ACCOUNT}/secret"),
            ("CI Raw Unicode VS17 U+E0100 dotdot",
             f"{CI_WORK}.\U000e0100./.\U000e0100./{ACCOUNT}/secret"),
        ):
            self._assert_ci_redacted(ci_sample, label=label, check_decide=True)

        # Safe controls remain accepted.
        for safe in (
            "/".join(("docs", USERS_DIR, ACCOUNT, "notes.txt")),
            RUNNER + "/stage-macos.sh",
            f'r"{BS}1{BS}2{BS}3 {RUNNER}/a"',
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

    def test_percent_encoded_file_uris_ipv6_shares_and_windows_macos_roots_bypass_scan(self):
        """Finding 4 (road/scan.py:32-44, 70-88, 201-220): RFC 8089 percent-encoded `file:`
        home URIs, IPv6 bracketed Windows shares, and Windows drive-relative / macOS mounted
        `/Volumes/` home roots bypass `PATH_START`."""
        base = self._repo()
        bypasses = (
            # RFC 8089 percent-encoded file:// URIs
            ("file URI pct-encoded %55sers", f"{FILE_SCH}///%55sers/{ACCOUNT}/secret"),
            ("file URI pct-encoded U%73ers", f"{FILE_SCH}///U%73ers/{ACCOUNT}/secret"),
            ("file URI pct-encoded %68ome", f"{FILE_SCH}///%68ome/{ACCOUNT}/secret"),
            ("file URI pct-encoded %2F slash", f"{FILE_SCH}///{USERS_DIR}%2F{ACCOUNT}/secret"),
            ("file URI pct-encoded C%3A%5CUsers%5C", f"{FILE_SCH}///C%3A%5C{USERS_DIR}%5C{ACCOUNT}%5Csecret"),
            ("file URI pct-encoded c%24 share", f"{FILE_SCH}//fileserver/c%24/{USERS_DIR}/{ACCOUNT}/secret"),
            ("file URI pct-encoded Users%24 share", f"{FILE_SCH}//fileserver/{USERS_DIR}%24/{ACCOUNT}/secret"),
            # IPv6 bracketed Windows shares
            ("file URI IPv6 [::1] Users$ share", f"{FILE_SCH}//[::1]/{USERS_DIR}$/{ACCOUNT}/secret"),
            ("file URI IPv6 [::1] c%24 share", f"{FILE_SCH}//[::1]/c%24/{USERS_DIR}/{ACCOUNT}/secret"),
            ("Windows UNC IPv6 [::1] Users", (BS * 2) + BS.join(("[::1]", USERS_DIR, ACCOUNT, "secret"))),
            # Windows drive-relative and macOS /Volumes/ mounted home roots
            (f"Windows drive-relative {BS}{USERS_DIR}{BS}acct", BS + BS.join((USERS_DIR, ACCOUNT, "secret"))),
            (f"Windows drive-relative quoted {BS}{USERS_DIR}{BS}acct", f'"{BS}{USERS_DIR}{BS}{ACCOUNT}{BS}secret"'),
            (f"macOS /Volumes/Data/{USERS_DIR}/acct", "/".join(("", "Volumes", "Data", USERS_DIR, ACCOUNT, "secret"))),
            (f"macOS /Volumes/Macintosh HD/{USERS_DIR}/acct",
             "/".join(("", "Volumes", "Macintosh HD", USERS_DIR, ACCOUNT, "secret"))),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(
                base, sample, label=label,
                check_decide=(label in (
                    "file URI pct-encoded %55sers",
                    "file URI IPv6 [::1] Users$ share",
                    f"Windows drive-relative {BS}{USERS_DIR}{BS}acct",
                    f"macOS /Volumes/Data/{USERS_DIR}/acct",
                )),
            )

        # Symlink target using percent-encoded file URI must be caught by scan_change.
        with self.subTest(symlink="percent-encoded file URI target"):
            link_rel = "links/pct_file_uri.link"
            os.makedirs(os.path.join(self.dir, "links"), exist_ok=True)
            os.symlink(f"{FILE_SCH}///%55sers/{ACCOUNT}/secret", os.path.join(self.dir, link_rel))
            found = scan.scan_change(self.dir, [("A", link_rel)])
            self.assertNotEqual(found, [], "percent-encoded file URI symlink target bypassed scan_change")
            self.assertNotIn(ACCOUNT, " ".join(found))

        # Safe controls remain accepted.
        for safe in (
            "https://example.edu" + "/".join(("", HOME_DIR, ACCOUNT, "secret.txt")),
            "https://[2001:db8::1]" + "/".join(("", HOME_DIR, ACCOUNT, "secret.txt")),
            "https://example.edu/" + TILDE + ACCOUNT + "/notes.txt",
            RUNNER + "/stage-macos.sh",
            "/".join(("docs", USERS_DIR, ACCOUNT, "notes.txt")),
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)


if __name__ == "__main__":
    unittest.main()
