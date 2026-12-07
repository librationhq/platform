#!/usr/bin/env python3
r"""road/test_scan_attack_1072_r10_v1.py: independent adversarial witnesses for PR #1072 Round 10 (head 27f43f0).

Four deterministic failing witnesses targeting road/scan.py on head 27f43f0fa86751456931123a984ad688be5e2c77:
  1. `_ScanCtx.has_dot_risk_from`, `_has_parent_traversal` Allow Cases 1/2, `_SAFE_DQ_ATOM_RE`,
     `_ESCAPED_DOT_RE`, and `_mask_ci_workspace` admit parent-traversal escapes on both the
     exempted macOS runner prefix and the Ubuntu CI workspace root (road/scan.py:243-253,
     276-277, 350-396, 466-535, 538-589):
     `has_dot_risk_from` short-circuits when `text[pos] == '`'` without checking that an
     opening backtick immediately precedes `idx` or checking `last_dquote > pos`, while
     `_RISKY_BACKTICK_RE` permits space-/`(`-preceded and `;`/`)/`-delimited backtick command
     substitutions; Allow Case 1 admits Python/C implicit string-literal concatenation and
     `+` concatenation; Allow Case 2 admits YAML/INI/properties unquoted spaced-directory
     traversals; `_SAFE_DQ_ATOM_RE` allows `.` inside `"a."` so Ruby `%q. "a." ..."` flips
     quote parity; and `_ESCAPED_DOT_RE` omits double-percent-encoded dots (`%25%32%65`,
     `%25%32e`).
  2. Real POSIX `/bin/sh`, `/bin/bash`, `/bin/zsh`, macOS volume, WSL2, and Windows
     shell-path bypasses defeat `_TILDE_USER`, `_VOLUMES_PREFIX`, `_WSL2_DISTRO`,
     `_expand_shell_braces`, `_unquote_shell_word`, and `_expand_root_globs`
     (road/scan.py:42, 65, 104-124, 285-287, 776-905, 968-1020, 1078-1249, 1325-1402):
     quoted slash-spanning tilde paths with spaces, single-file / digit-ext / underscore /
     spaced tilde-user paths, POSIX `*` root globs, bash extglobs with `*` / >15 alts /
     >64 chars / depth 4, macOS `/bin/zsh` bare alternations, globs past 5 leading segments,
     empty POSIX command/parameter expansions, multi-brace / decoy-slash expansions exceeding
     `max_cands=32`, macOS volume & WSL2 backslash-escaped spaces and >4-space quoted volume
     names, Windows mixed-slash quoted paths, Windows brace paths whose backslashes
     `_unquote_shell_word` strips, and Windows `cmd` caret / PowerShell backtick escapes.
  3. RFC 8259 JSON / JavaScript UTF-16 surrogate pairs, Python `\N{...}` named escapes,
     missing Unicode Default-Ignorable characters (`U+180F`, `U+17B4`, `U+17B5`), and
     `_ANSI_PATH_BOUNDARY` omissions bypass `road/scan.py`
     (road/scan.py:172-191, 254-264, 614-665):
     `_decode_esc_match` rejects UTF-16 surrogate halves (`\udb40\udc01` = `U+E0001`) instead
     of combining pairs in JS and log-prefixed JSON; `_ESC_DECODE_RE` omits Python `\N{...}`
     and Perl/Ruby `\x{2f}`/`\o{57}`; `_INVIS_CTRL_CLS` omits Unicode 14.0 `U+180F` and
     Khmer `U+17B4`/`U+17B5` (including CI workspace leaks in `shown()`); and
     `_ANSI_PATH_BOUNDARY` omits ANSI-C/locale quotes, extglob `@`/`?`, `?` wildcards, and
     quoted Windows drive prefixes when ANSI prefixes and splits a path.
  4. RFC 8089 `file:` URI UTF-8 / ANSI / spaced / backslash percent-encoding bypasses,
     Windows/Samba SMB `home$`/`homes` shares, and `_NON_FILE_URL` trailing-underscore
     false positives break `PATH_START`, `_NON_FILE_URL`, and `_has_home_path_in_file_uri_pct`
     (road/scan.py:71-89, 125-132, 273-274, 1295-1322).

Fictional data only; no network, no database, standard library only (Python 3.12+).
    python3 road/test_scan_attack_1072_r10_v1.py"""
import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decide  # noqa: E402
import scan  # noqa: E402

_loader = importlib.machinery.SourceFileLoader("check_fast", os.path.join(HERE, "check-fast"))
fast = importlib.util.module_from_spec(importlib.util.spec_from_loader("check_fast", _loader))
_loader.exec_module(fast)

ACCOUNT = "fictional-alice-1072r10"
RUNNER = "/".join(("", "Users", "libration-ci"))
CI_WORK = "/".join(("", "home", "runner", "work", ""))
USERS_DIR = "Us" + "ers"
HOME_DIR = "ho" + "me"
FILE_SCH = "fi" + "le:"
TILDE = "~"
BS = chr(92)
SHA = "f" * 40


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


class ScanAttack1072Round10V1(unittest.TestCase):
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
            self.assertEqual(scan.shown(sample), "[redacted home-directory path]", sample)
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

    def test_scan_ctx_backtick_concat_yaml_ruby_and_double_pct_dot_bypasses(self):
        """Finding 1 (road/scan.py:243-253, 276-277, 350-396, 466-535, 538-589):
        `has_dot_risk_from` backtick short-circuit, Allow Case 1 Python/C string
        concatenation, Allow Case 2 YAML/INI spaced-directory traversals, `_SAFE_DQ_ATOM_RE`
        Ruby `%q.` quote-parity flip, and `_ESCAPED_DOT_RE` missing `%25%32%65`/`%25%32e`
        admit parent traversals on both the exempted macOS runner prefix and `CI_WORK`."""
        base = self._repo()

        # Runtime sanity proofs: Python implicit concat & double-percent decode resolve to `..`.
        py_concat = f'"{RUNNER}/a" "/../{ACCOUNT}/secret"'
        self.assertEqual(eval(py_concat), f"{RUNNER}/a/../{ACCOUNT}/secret")
        self.assertEqual(urllib.parse.unquote(urllib.parse.unquote("%25%32%65")), ".")
        if os.path.exists("/bin/sh"):
            with tempfile.TemporaryDirectory() as sh_td:
                os.makedirs(os.path.join(sh_td, USERS_DIR, "libration-ci"))
                os.makedirs(os.path.join(sh_td, USERS_DIR, ACCOUNT))
                _put(sh_td, f"{USERS_DIR}/{ACCOUNT}/secret", "SECRET_OK")
                cmd = f"cd `echo {sh_td}/{USERS_DIR}/libration-ci` && cd `echo Li4= | base64 -d` && cat {ACCOUNT}/secret"
                done = subprocess.run(["/bin/sh", "-c", cmd], capture_output=True, text=True)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stdout, "SECRET_OK")

        runner_bypasses = (
            ("sh backtick base64 cd traversal",
             f"cd `echo {RUNNER}` && cd `echo Li4= | base64 -d` && cat {ACCOUNT}/secret"),
            ("sh subshell semi backtick traversal",
             f"(cd `echo {RUNNER}`; cd `echo Li4= | base64 -d`; cat {ACCOUNT}/secret)"),
            ("sh backtick + spaced dquote backtick",
             f'sh -c `echo {RUNNER}/a` " `echo Li4= | base64 -d` " {ACCOUNT}/secret'),
            ("sh standalone backtick + second backtick",
             f"echo `{RUNNER}/a` `echo Li4= | base64 -d` /{ACCOUNT}/secret"),
            ("Py/C implicit dquote string concat",
             f'p = "{RUNNER}/a" "/../{ACCOUNT}/secret"'),
            ("Py/C implicit squote string concat",
             f"p = '{RUNNER}/a' '/../{ACCOUNT}/secret'"),
            ("Py/JS plus string concat",
             f'p = "{RUNNER}/a" + "/../{ACCOUNT}/secret"'),
            ("YAML unquoted spaced traversal",
             f"path: {RUNNER}/my dir/../{ACCOUNT}/secret"),
            ("INI unquoted spaced traversal",
             f"path={RUNNER}/my dir/../{ACCOUNT}/secret"),
            ("Ruby percent-q quote-parity flip via _SAFE_DQ_ATOM_RE",
             f'x = %q. "a." {RUNNER}/my dir/../{ACCOUNT}/secret"'),
            ("double-percent-encoded dot 25-32-65",
             f"{RUNNER}/%25%32%65%25%32%65/{ACCOUNT}/secret"),
            ("double-percent-encoded dot 25-32-e",
             f"{RUNNER}/%25%32e%25%32e/{ACCOUNT}/secret"),
        )
        for label, sample in runner_bypasses:
            self._assert_rejected_everywhere(
                base, sample, label=label,
                check_decide=(label in (
                    "sh backtick base64 cd traversal",
                    "Py/C implicit dquote string concat",
                    "YAML unquoted spaced traversal",
                    "Ruby percent-q quote-parity flip via _SAFE_DQ_ATOM_RE",
                    "double-percent-encoded dot 25-32-65",
                )),
            )

        ci_bypasses = (
            ("CI sh backtick base64 traversal",
             f"cd `echo {CI_WORK}a` && cd `echo Li4vLi4vLi4= | base64 -d` && cat {ACCOUNT}/secret"),
            ("CI sh subshell semi backtick traversal",
             f"(cd `echo {CI_WORK}a`; cd `echo Li4vLi4vLi4= | base64 -d`; cat {ACCOUNT}/secret)"),
            ("CI sh backtick + spaced dquote backtick",
             f'sh -c `echo {CI_WORK}a` " `echo Li4vLi4vLi4= | base64 -d` " {ACCOUNT}/secret'),
            ("CI Py/C implicit dquote string concat",
             f'p = "{CI_WORK}a" "/../../{ACCOUNT}/secret"'),
            ("CI Py/JS plus string concat",
             f'p = "{CI_WORK}a" + "/../../{ACCOUNT}/secret"'),
            ("CI YAML unquoted spaced traversal",
             f"path: {CI_WORK}my dir/../../{ACCOUNT}/secret"),
            ("CI Ruby percent-q quote-parity flip",
             f'x = %q. "a." {CI_WORK}my dir/../../{ACCOUNT}/secret"'),
            ("CI double-percent-encoded dot 25-32-65",
             f"{CI_WORK}%25%32%65%25%32%65/%25%32%65%25%32%65/{ACCOUNT}/secret"),
        )
        for label, sample in ci_bypasses:
            self._assert_ci_redacted(
                sample, label=label,
                check_decide=(label in (
                    "CI sh backtick base64 traversal",
                    "CI Py/C implicit dquote string concat",
                    "CI YAML unquoted spaced traversal",
                    "CI double-percent-encoded dot 25-32-65",
                )),
            )

        # Safe controls remain accepted.
        for safe in (
            f'cp "{RUNNER}/a" ../other',
            f's = """hello""""; p = "{RUNNER}/a"  # ../other',
            f"(`{RUNNER}`, note `.github/workflows/x.yml`)",
            json.dumps({"cmd": f'cp "{RUNNER}/a" ../other'}),
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)
        self.assertEqual(
            scan.shown(f'File "{CI_WORK}repo/a.py", line 1', ""),
            'File "[ci-workspace]/repo/a.py", line 1',
        )

    def test_shell_tilde_space_star_glob_extglob_brace_volumes_and_windows_bypasses(self):
        """Finding 2 (road/scan.py:42, 65, 104-124, 285-287, 776-905, 968-1020, 1078-1249,
        1325-1402): quoted slash-spanning tilde paths with spaces, single-file/underscore/
        spaced tilde-user paths, POSIX `*` root globs, bash extglob/brace caps, macOS
        `/bin/zsh` bare alternations, empty POSIX expansions, macOS volume & WSL2
        backslash-spaces, Windows mixed-slash quoted & brace paths, and Windows cmd/PS
        escapes bypass `road/scan.py`."""
        base = self._repo()

        # Live shell sanity proofs confirming real POSIX/bash path resolution.
        if os.path.exists("/bin/sh") and os.path.exists("/bin/bash"):
            with tempfile.TemporaryDirectory() as sh_td:
                os.makedirs(os.path.join(sh_td, USERS_DIR, "libration-ci", "Application Support"))
                os.makedirs(os.path.join(sh_td, USERS_DIR, ACCOUNT))
                _put(sh_td, f"{USERS_DIR}/{ACCOUNT}/secret", "SECRET_OK")
                for shell_cmd in (
                    ["/bin/sh", "-c", f"cat {sh_td}/" + USERS_DIR[:4] + f"*/{ACCOUNT}/secret"],
                    ["/bin/sh", "-c", f"cat {sh_td}/U$()sers/{ACCOUNT}/secret"],
                    ["/bin/sh", "-c", f"cat {sh_td}/U``sers/{ACCOUNT}/secret"],
                    ["/bin/sh", "-c",
                     f'HOME="{sh_td}/{USERS_DIR}/libration-ci" /bin/sh -c \'cat {TILDE}/"Application Support/../../{ACCOUNT}/secret"\''],
                    ["/bin/bash", "-c",
                     f'for p in {sh_td}/{{a,b,c,d,e,U}}{{a,b,c,d,e,s}}ers/{ACCOUNT}/secret; do [ -f "$p" ] && cat "$p"; done'],
                ):
                    done = subprocess.run(shell_cmd, capture_output=True, text=True)
                    self.assertEqual(done.returncode, 0, done.stderr)
                    self.assertEqual(done.stdout, "SECRET_OK")

        bypasses = (
            # Quoted slash-spanning tilde paths with spaces
            ("sh tilde dquoted space+slash", f'{TILDE}/"Application Support/../../{ACCOUNT}/secret"'),
            ("sh tilde squoted space+slash", f"{TILDE}/'Application Support/../../{ACCOUNT}/secret'"),
            ("bash tilde ansi-c space+slash", f"{TILDE}/$'Application Support/../../{ACCOUNT}/secret'"),
            ("bash tilde locale-dq space+slash", f'{TILDE}/$"Application Support/../../{ACCOUNT}/secret"'),
            ("sh tilde sub quoted space+slash", f'{TILDE}/sub/"my dir/../../../{ACCOUNT}/secret"'),
            # Tilde-user edge cases
            ("tilde user no-ext file", f"{TILDE}{ACCOUNT}/id_rsa"),
            ("tilde user digit-ext file", f"{TILDE}{ACCOUNT}/backup.0"),
            ("tilde user underscore account", f"{TILDE}_{ACCOUNT}/secret.txt"),
            ("tilde user quoted spaced file", f'{TILDE}{ACCOUNT}/"my secret"'),
            ("tilde user bs-space file", f"{TILDE}{ACCOUNT}/my{BS} secret"),
            # POSIX * root globs
            ("sh star glob users prefix", f"/{USERS_DIR[:4]}*/{ACCOUNT}/secret"),
            ("sh star glob users mid", f"/{USERS_DIR[:2]}*{USERS_DIR[3:]}/{ACCOUNT}/secret"),
            ("sh star glob users tail", f"/{USERS_DIR[:3]}*s/{ACCOUNT}/secret"),
            ("sh star glob home prefix", f"/{HOME_DIR[:3]}*/{ACCOUNT}/secret"),
            ("sh star glob home mid", f"/{HOME_DIR[:2]}*e/{ACCOUNT}/secret"),
            ("sh star glob users suffix", f"/*{USERS_DIR[1:]}/{ACCOUNT}/secret"),
            # Bash extglob caps & macOS zsh bare alternations & >5 leading segments
            ("bash extglob with star", f"/@({USERS_DIR[:4]}*)/{ACCOUNT}/secret"),
            ("bash extglob 17 alts (>15 cap)", f"/@(a|b|c|d|e|f|g|h|i|j|k|l|m|n|o|p|{USERS_DIR})/{ACCOUNT}/secret"),
            ("bash extglob >64 chars seg", f"/@({'a' * 58}|{USERS_DIR})/{ACCOUNT}/secret"),
            ("bash extglob depth 4", f"/@(@(@(@({USERS_DIR}))))/{ACCOUNT}/secret"),
            ("sh >5 leading segs + bracket glob", f"/a/b/c/d/e/../../../../../[U]{USERS_DIR[1:]}/{ACCOUNT}/secret"),
            ("zsh bare alternation users", f"/({USERS_DIR}|tmp)/{ACCOUNT}/secret"),
            ("zsh partial alternation users", f"/U(s|x){USERS_DIR[2:]}/{ACCOUNT}/secret"),
            # Empty POSIX command/parameter expansions
            ("sh empty cmdsub split users", f"/U$(){USERS_DIR[1:]}/{ACCOUNT}/secret"),
            ("sh empty colon cmdsub split users", f"/U$(:){USERS_DIR[1:]}/{ACCOUNT}/secret"),
            ("sh empty backtick split users", f"/U``{USERS_DIR[1:]}/{ACCOUNT}/secret"),
            ("sh empty at-param split users", f"/U$@{USERS_DIR[1:]}/{ACCOUNT}/secret"),
            ("sh empty star-param split users", f"/U$*{USERS_DIR[1:]}/{ACCOUNT}/secret"),
            ("sh default param expansion users", f"/${{X:-{USERS_DIR}}}/{ACCOUNT}/secret"),
            # Bash brace expansions exceeding max_cands=32 / b0 decoy saturation
            ("bash 6x6 brace cartesian", f"/{{a,b,c,d,e,U}}{{a,b,c,d,e,s}}{USERS_DIR[2:]}/{ACCOUNT}/secret"),
            ("bash seq 6x6 users brace", f"/{{P..U}}{{n..s}}{USERS_DIR[2:]}/{ACCOUNT}/secret"),
            ("bash seq 8x5 home brace", f"/{{a..h}}{{k..o}}{HOME_DIR[2:]}/{ACCOUNT}/secret"),
            ("bash 32 decoy-slash brace + users",
             "/{" + ",".join(f"x/{i}" for i in range(1, 33)) + f",/{USERS_DIR}}}/{ACCOUNT}/secret"),
            # macOS Volumes & WSL2 backslash-spaces and >4-space quoted volume
            ("macOS Volumes bs-space", f"/Volumes/Macintosh{BS} HD/{USERS_DIR}/{ACCOUNT}/secret"),
            ("macOS Volumes 6-space quoted",
             f'"/Volumes/My Big External Backup Drive One/{USERS_DIR}"/{ACCOUNT}/secret'),
            ("WSL2 UNC bs-space", f"//wsl.localhost/Ubuntu{BS} 24.04/{HOME_DIR}/{ACCOUNT}/secret"),
            # Windows mixed-slash quoted, unquoted brace paths, and cmd/PowerShell escapes
            ("Win quoted fwd-slash drive + bs", f'"C:/{USERS_DIR}"{BS}{ACCOUNT}{BS}secret'),
            ("Win quoted drive + fwd/bs mix", f'"C:"/{USERS_DIR}{BS}{ACCOUNT}{BS}secret'),
            ("Win quoted fwd UNC + bs", f'"//server/{USERS_DIR}"{BS}{ACCOUNT}{BS}secret'),
            ("Win quoted fwd WSL2 + bs",
             f'"//wsl.localhost/Ubuntu/{HOME_DIR}"{BS}{ACCOUNT}{BS}secret'),
            ("Win unquoted drive brace users", f"C:{BS}{{{USERS_DIR},Temp}}{BS}{ACCOUNT}{BS}secret"),
            ("Win unquoted UNC brace users", f"{BS}{BS}server{BS}{{{USERS_DIR},tmp}}{BS}{ACCOUNT}{BS}secret"),
            ("Win cmd caret escape users", f"C:{BS}U^{USERS_DIR[1:]}{BS}{ACCOUNT}{BS}secret"),
            ("Win PowerShell backtick escape users", f"C:{BS}U`{USERS_DIR[1:]}{BS}{ACCOUNT}{BS}secret"),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(
                base, sample, label=label,
                check_decide=(label in (
                    "sh tilde dquoted space+slash",
                    "sh star glob users prefix",
                    "sh empty cmdsub split users",
                    "bash 6x6 brace cartesian",
                    "macOS Volumes bs-space",
                    "Win quoted fwd-slash drive + bs",
                    "Win unquoted drive brace users",
                )),
            )

        # Symlink target using POSIX * root glob must be caught by scan_change.
        with self.subTest(symlink="POSIX star root glob symlink target"):
            link_rel = "links/glob_users.link"
            os.makedirs(os.path.join(self.dir, "links"), exist_ok=True)
            os.symlink(f"/{USERS_DIR[:4]}*/{ACCOUNT}/secret", os.path.join(self.dir, link_rel))
            found = scan.scan_change(self.dir, [("A", link_rel)])
            self.assertNotEqual(found, [], "POSIX star root glob symlink target bypassed scan_change")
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

    def test_utf16_surrogates_python_named_escapes_default_ignorables_and_ansi_boundaries(self):
        r"""Finding 3 (road/scan.py:172-191, 254-264, 614-665): RFC 8259 JSON / JS UTF-16
        surrogate pairs (`\udb40\udc01`), Python `\N{...}` named escapes, Perl/Ruby
        `\x{2f}`/`\o{57}`, missing Unicode Default-Ignorable characters (`U+180F`, `U+17B4`,
        `U+17B5` — including CI workspace leaks in `shown()`), and missing `_ANSI_PATH_BOUNDARY`
        shell roots on combined ANSI prefix+split bypass `road/scan.py`."""
        base = self._repo()

        # Runtime sanity proofs: Python eval & json.loads decode these directly to home paths.
        py_zwsp = f'"/U{BS}N{{ZERO WIDTH SPACE}}{USERS_DIR[1:]}/{ACCOUNT}/secret"'
        py_solidus = f'"{BS}N{{SOLIDUS}}{USERS_DIR}{BS}N{{SOLIDUS}}{ACCOUNT}{BS}N{{SOLIDUS}}secret"'
        self.assertTrue(scan.has_home_path(eval(py_zwsp)))
        self.assertTrue(scan.has_home_path(eval(py_solidus)))
        raw_log_surr = f'INFO: {{"p": "/U{BS}udb40{BS}udc01{USERS_DIR[1:]}/{ACCOUNT}/secret"}}'
        self.assertTrue(scan.has_home_path(json.loads(raw_log_surr.split("INFO: ", 1)[1])["p"]))

        bypasses = (
            # RFC 8259 JSON & JavaScript UTF-16 surrogate pairs for invisible Cf/Mn chars
            ("JS UTF-16 surrogate U+E0001", f'const p = "/U{BS}udb40{BS}udc01{USERS_DIR[1:]}/{ACCOUNT}/secret";'),
            ("JS UTF-16 surrogate U+E0020", f'const p = "/U{BS}udb40{BS}udc20{USERS_DIR[1:]}/{ACCOUNT}/secret";'),
            ("JS UTF-16 surrogate U+E0100", f'const p = "/U{BS}udb40{BS}udd00{USERS_DIR[1:]}/{ACCOUNT}/secret";'),
            ("JS UTF-16 surrogate U+1BCA0", f'const p = "/U{BS}ud82f{BS}udca0{USERS_DIR[1:]}/{ACCOUNT}/secret";'),
            ("log-JSON UTF-16 surrogate U+E0001", raw_log_surr),
            # Python \N{...} named Unicode escapes & Perl/Ruby braced hex/octal escapes
            ("Python named ZWSP escape split", f"p = {py_zwsp}"),
            ("Python named SOLIDUS escape root", f"p = {py_solidus}"),
            ("Perl/Ruby braced hex slash", f'p = "{BS}x{{2f}}{USERS_DIR}{BS}x{{2f}}{ACCOUNT}{BS}x{{2f}}secret"'),
            ("Perl/Ruby braced octal slash", f'p = "{BS}o{{57}}{USERS_DIR}{BS}o{{57}}{ACCOUNT}{BS}o{{57}}secret"'),
            # Unicode Default-Ignorable characters missing from _INVIS_CTRL_CLS
            ("Raw U+180F Mongolian FVS4", f"/U\u180f{USERS_DIR[1:]}/{ACCOUNT}/secret"),
            ("Raw U+17B4 Khmer Aq", f"/U\u17b4{USERS_DIR[1:]}/{ACCOUNT}/secret"),
            ("Raw U+17B5 Khmer Aa", f"/U\u17b5{USERS_DIR[1:]}/{ACCOUNT}/secret"),
            ("Escaped u180f Mongolian FVS4", f'p = "/U{BS}u180f{USERS_DIR[1:]}/{ACCOUNT}/secret"'),
            ("log-JSON braced u180f Mongolian FVS4", f'INFO: {{"p": "/U{BS}u{{180f}}{USERS_DIR[1:]}/{ACCOUNT}/secret"}}'),
            # Combined ANSI prefix + split with forms omitted from _ANSI_PATH_BOUNDARY
            ("ANSI prefix+split ansi-c users", f"foo\x1b[31m$'/U\x1b[0m{USERS_DIR[1:]}'/{ACCOUNT}/secret"),
            ("ANSI prefix+split locale-dq users", f'foo\x1b[31m$"/U\x1b[0m{USERS_DIR[1:]}"/{ACCOUNT}/secret'),
            ("ANSI prefix+split extglob at-users", f"foo\x1b[31m/@(U\x1b[0m{USERS_DIR[1:]}|tmp)/{ACCOUNT}/secret"),
            ("ANSI prefix+split extglob q-users", f"foo\x1b[31m/?(U\x1b[0m){USERS_DIR[1:]}/{ACCOUNT}/secret"),
            ("ANSI prefix+split qmark users", f"foo\x1b[31m/U\x1b[0m?{USERS_DIR[2:]}/{ACCOUNT}/secret"),
            ("ANSI prefix+split qmark home", f"foo\x1b[31m/h\x1b[0m?{HOME_DIR[2:]}/{ACCOUNT}/secret"),
            ("ANSI prefix+split quoted Win drive", f'foo\x1b[31m"C:{BS}\x1b[0m{USERS_DIR}"{BS}{ACCOUNT}{BS}secret'),
            ("ANSI prefix+split Win drive quoted bs", f'foo\x1b[31mC:"{BS}\x1b[0m{USERS_DIR}"{BS}{ACCOUNT}{BS}secret'),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(
                base, sample, label=label,
                check_decide=(label in (
                    "JS UTF-16 surrogate U+E0001",
                    "Python named ZWSP escape split",
                    "Raw U+180F Mongolian FVS4",
                    "ANSI prefix+split ansi-c users",
                    "ANSI prefix+split extglob at-users",
                )),
            )

        # CI workspace dotdot split by U+180F / U+17B4 leaks unredacted in shown().
        for label, ci_sample in (
            ("CI U+180F split dotdot", f"{CI_WORK}.\u180f./.\u180f./{ACCOUNT}/secret"),
            ("CI U+17B4 split dotdot", f"{CI_WORK}.\u17b4./.\u17b4./{ACCOUNT}/secret"),
        ):
            self._assert_ci_redacted(ci_sample, label=label, check_decide=True)

        # Safe controls remain accepted.
        for safe in (
            "/".join(("docs", USERS_DIR, ACCOUNT, "notes.txt")),
            RUNNER + "/stage-macos.sh",
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

    def test_file_uri_utf8_ansi_spaced_backslash_pct_smb_home_dollar_and_url_underscore_fp(self):
        """Finding 4 (road/scan.py:71-89, 125-132, 273-274, 1295-1322): RFC 8089 `file:` URI
        UTF-8 percent-encoded invisible chars, percent-encoded ANSI escapes, spaced & backslash
        `file:` URIs, preceding-underscore `file:` spans, Windows/Samba `home$`/`homes` shares,
        and `_NON_FILE_URL` false positives on trailing-underscore HTTPS segments."""
        base = self._repo()

        # Runtime sanity proof: stdlib urllib.parse.unquote decodes UTF-8 ZWSP in file: URI.
        utf8_zwsp_uri = f"{FILE_SCH}///U%E2%80%8B{USERS_DIR[1:]}/{ACCOUNT}/secret"
        self.assertTrue(scan.has_home_path(urllib.parse.unquote(utf8_zwsp_uri)))

        bypasses = (
            # UTF-8 multi-byte percent-encoded invisible chars in file: URIs
            ("file URI UTF-8 pct ZWSP", utf8_zwsp_uri),
            ("file URI UTF-8 pct BOM", f"{FILE_SCH}///U%EF%BB%BF{USERS_DIR[1:]}/{ACCOUNT}/secret"),
            ("file URI UTF-8 pct SHY", f"{FILE_SCH}///U%C2%AD{USERS_DIR[1:]}/{ACCOUNT}/secret"),
            ("file URI UTF-8 pct Tag", f"{FILE_SCH}///U%F3%A0%80%81{USERS_DIR[1:]}/{ACCOUNT}/secret"),
            ("JSON file URI UTF-8 pct ZWSP", json.dumps({"u": utf8_zwsp_uri})),
            # Percent-encoded ANSI CSI escape inside file: URI
            ("file URI pct ANSI CSI", f"{FILE_SCH}///U%1b%5b0m{USERS_DIR[1:]}/{ACCOUNT}/secret"),
            # Spaced file: URIs with percent-encoding, backslash file URIs, _file:, 4x pct
            ("file URI space before pct users", f"{FILE_SCH}///Volumes/Macintosh HD/%55{USERS_DIR[1:]}/{ACCOUNT}/secret"),
            ("file URI WSL space before pct home", f"{FILE_SCH}//wsl.localhost/Ubuntu 24.04/%68{HOME_DIR[1:]}/{ACCOUNT}/secret"),
            ("file URI backslash triple-bs users", f"{FILE_SCH}{BS}{BS}{BS}{USERS_DIR}{BS}{ACCOUNT}{BS}secret"),
            ("file URI backslash pct users", f"{FILE_SCH}{BS}{BS}{BS}%55{USERS_DIR[1:]}{BS}{ACCOUNT}{BS}secret"),
            ("file URI underscore prefix pct users", f"foo_{FILE_SCH}///%55{USERS_DIR[1:]}/{ACCOUNT}/secret"),
            ("file URI 4x pct-encoded users", f"{FILE_SCH}///%25252555{USERS_DIR[1:]}/{ACCOUNT}/secret"),
            # Windows/Samba SMB hidden home$ and Samba homes shares
            ("Win SMB hidden home-dollar share", f"{BS}{BS}server{BS}{HOME_DIR}${BS}{ACCOUNT}{BS}secret"),
            ("Win UNC extended home-dollar share", f"{BS}{BS}?{BS}UNC{BS}server{BS}{HOME_DIR}${BS}{ACCOUNT}{BS}secret"),
            ("Win NT Device Mup home-dollar share", f"{BS}Device{BS}Mup{BS}server{BS}{HOME_DIR}${BS}{ACCOUNT}{BS}secret"),
            ("Win NT HarddiskVolume home-dollar share",
             f"{BS}Device{BS}HarddiskVolume3{BS}{HOME_DIR}${BS}{ACCOUNT}{BS}secret"),
            ("Win file URI home-dollar share", f"{FILE_SCH}//server/{HOME_DIR}$/{ACCOUNT}/secret"),
            ("Samba homes share", f"{BS}{BS}server{BS}{HOME_DIR}s{BS}{ACCOUNT}{BS}secret"),
        )
        for label, sample in bypasses:
            self._assert_rejected_everywhere(
                base, sample, label=label,
                check_decide=(label in (
                    "file URI UTF-8 pct ZWSP",
                    "file URI pct ANSI CSI",
                    "file URI space before pct users",
                    "file URI backslash triple-bs users",
                    "Win SMB hidden home-dollar share",
                )),
            )

        # Symlink target with UTF-8 percent-encoded ZWSP file: URI must be caught by scan_change.
        with self.subTest(symlink="UTF-8 pct ZWSP file URI symlink target"):
            link_rel = "links/utf8_pct_file_uri.link"
            os.makedirs(os.path.join(self.dir, "links"), exist_ok=True)
            os.symlink(utf8_zwsp_uri, os.path.join(self.dir, link_rel))
            found = scan.scan_change(self.dir, [("A", link_rel)])
            self.assertNotEqual(found, [], "UTF-8 pct file URI symlink target bypassed scan_change")
            self.assertNotIn(ACCOUNT, " ".join(found))

        # False positive regression: legitimate HTTPS URL whose segment ends in `_` before home/users.
        for safe_url in (
            "https://example.edu/foo_" + "/".join(("", HOME_DIR, ACCOUNT, "page")),
            "https://example.edu/foo_" + "/".join(("", USERS_DIR.lower(), ACCOUNT, "page")),
            "https://example.edu" + "/".join(("", HOME_DIR, ACCOUNT, "page")),
            "https://[2001:db8::1]" + "/".join(("", HOME_DIR, ACCOUNT, "page")),
            "https://example.edu/" + TILDE + ACCOUNT + "/notes.txt",
        ):
            with self.subTest(safe_url=safe_url):
                self.assertFalse(scan.has_home_path(safe_url), safe_url)


if __name__ == "__main__":
    unittest.main()
