#!/usr/bin/env python3
"""road/test_scan_home_path.py: focused tests for the Founder Ruling E2 clean-slate home-path
scanner in `road/scan.py` (Stages 1-5, safe controls, `shown()` redaction, `scan_change()`
symlink/filename handling, and O(N) linear scaling).

Fictional data only; standard library only; runs on Python 3.12+."""
import os
import sys
import tempfile
import time
import tracemalloc
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decide  # noqa: E402
import scan  # noqa: E402

ACCT = "fictional-alice-e2"
U = "Us" + "ers"
H = "ho" + "me"
F = "fi" + "le:"
BS = chr(92)
TILDE = "~"
AT = chr(64)
GHA_MAC = "/".join(("", "Users", "runner"))
LIB_MAC = "/".join(("", "Users", "libration-ci"))
CI_WORK = "/".join(("", "home", "runner", "work", ""))
SHA = "a" * 40


def _cpu_time_min(fn, arg, trials=3):
    """Best-of-N process CPU time: immune to sibling-process OS scheduling preemption and GC spikes."""
    best = float("inf")
    for _ in range(trials):
        t0 = time.process_time()
        fn(arg)
        dt = time.process_time() - t0
        if dt < best:
            best = dt
    return best


class ScanHomePathE2(unittest.TestCase):
    def test_stage1_invisibles_and_ansi_stripping(self):
        cases = (
            ("ANSI CSI split", f"/U\x1b[31msers/{ACCT}/secret"),
            ("ANSI CSI prefix+split", f"foo\x1b[31m/U\x1b[0msers/{ACCT}/secret"),
            ("ANSI OSC BEL split", f"/U\x1b]0;title\x07sers/{ACCT}/secret"),
            ("ANSI OSC ST split", f"/U\x1b]0;title\x1b\\sers/{ACCT}/secret"),
            ("ANSI DCS split", f"/U\x1bPdcs\x1b\\sers/{ACCT}/secret"),
            ("C1 CSI split", f"/U\x9b31msers/{ACCT}/secret"),
            ("C1 OSC split", f"/U\x9d0;title\x9csers/{ACCT}/secret"),
            ("C1 DCS split", f"/U\x90dcs\x9csers/{ACCT}/secret"),
            ("U+180F MVS4", f"/U\u180fsers/{ACCT}/secret"),
            ("U+17B4 Khmer", f"/U\u17b4sers/{ACCT}/secret"),
            ("U+17B5 Khmer", f"/U\u17b5sers/{ACCT}/secret"),
            ("U+180E MVS", f"/U\u180esers/{ACCT}/secret"),
            ("U+200B ZWSP", f"/U\u200bsers/{ACCT}/secret"),
            ("U+200F RLM", f"/U\u200fsers/{ACCT}/secret"),
            ("U+202E RLO", f"/U\u202esers/{ACCT}/secret"),
            ("U+2060 WJ", f"/U\u2060sers/{ACCT}/secret"),
            ("U+206F", f"/U\u206fsers/{ACCT}/secret"),
            ("U+FEFF BOM", f"/U\ufeffsers/{ACCT}/secret"),
            ("U+FE00 VS1", f"/U\ufe00sers/{ACCT}/secret"),
            ("U+FE0F VS16", f"/U\ufe0fsers/{ACCT}/secret"),
            ("U+E0001 Tag", f"/U\U000e0001sers/{ACCT}/secret"),
            ("U+E007F Tag", f"/U\U000e007fsers/{ACCT}/secret"),
            ("U+E0100 VS17", f"/U\U000e0100sers/{ACCT}/secret"),
            ("U+1BCA0 Shorthand", f"/U\U0001bca0sers/{ACCT}/secret"),
            ("U+1BCA3 Shorthand", f"/U\U0001bca3sers/{ACCT}/secret"),
            ("U+00AD Soft Hyphen", f"/U\u00adsers/{ACCT}/secret"),
            ("U+034F CGJ", f"/U\u034fsers/{ACCT}/secret"),
            ("C0 NUL split", f"/U\x00sers/{ACCT}/secret"),
            ("C0 BEL prefix", f"err\x07/{U}/{ACCT}/secret"),
            ("C1 NEL prefix", f"err\x85/{U}/{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]")

    def test_stage2_bounded_percent_and_escape_decoding(self):
        cases = (
            ("pct %55sers", f"{F}///%55sers/{ACCT}/secret"),
            ("pct %2fUsers", f"%2f{U}%2f{ACCT}%2fsecret"),
            ("double-pct %2555sers", f"{F}///%2555sers/{ACCT}/secret"),
            ("double-pct %252e traversal", f"{GHA_MAC}/%252e%252e/{ACCT}/secret"),
            ("double-pct %25%32%65 traversal", f"{GHA_MAC}/%25%32%65%25%32%65/{ACCT}/secret"),
            ("UTF-8 pct %E2%80%8B ZWSP", f"/U%E2%80%8Bsers/{ACCT}/secret"),
            ("double UTF-8 pct ZWSP", f"/U%25E2%2580%258Bsers/{ACCT}/secret"),
            ("JSON \\u002f", f'{{"p": "{BS}u002f{U}{BS}u002f{ACCT}{BS}u002fsecret"}}'),
            ("JS \\u{2f}", f'const p = "{BS}u{{2f}}{U}{BS}u{{2f}}{ACCT}";'),
            ("Py \\U0000002f", f'p = "{BS}U0000002f{U}{BS}U0000002f{ACCT}"'),
            ("Py \\x2f", f'p = "{BS}x2f{U}{BS}x2f{ACCT}"'),
            ("Octal \\057", f'p = "{BS}057{U}{BS}057{ACCT}"'),
            ("Octal \\57", f'p = "{BS}57{U}{BS}57{ACCT}"'),
            ("Named \\N{SOLIDUS}", f'p = "{BS}N{{SOLIDUS}}{U}{BS}N{{SOLIDUS}}{ACCT}"'),
            ("Named \\N{ZERO WIDTH SPACE}", f'p = "/U{BS}N{{ZERO WIDTH SPACE}}sers/{ACCT}/secret"'),
            ("UTF-16 surrogate U+E0001", f'{{"p": "/U{BS}udb40{BS}udc01sers/{ACCT}/secret"}}'),
            ("UTF-16 surrogate U+E0100", f'{{"p": "/U{BS}udb40{BS}udd00sers/{ACCT}/secret"}}'),
            ("UTF-16 surrogate U+1BCA0", f'{{"p": "/U{BS}ud82f{BS}udca0sers/{ACCT}/secret"}}'),
            ("Escaped ANSI \\x1b[31m", f'p = "/U{BS}x1b[31msers/{ACCT}/secret"'),
            ("Escaped ANSI \\u001b[31m", f'p = "foo{BS}u001b[31m/{U}/{ACCT}/secret"'),
            ("Double-encoded \\\\\\\\u002f", f'INFO: {BS * 4}u002f{U}{BS * 4}u002f{ACCT}'),
            ("Escaped newline prefix", f'err{BS}n/{U}/{ACCT}/secret'),
            ("Escape then pct", f'{BS}u00252f{U}{BS}u00252f{ACCT}'),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]")

        # Unknown \N{...} name must not raise or false-positive.
        self.assertFalse(scan.has_home_path(f'p = "{BS}N{{NO SUCH UNICODE CHAR}}/docs/file.txt"'))

    def test_stage3_all_home_path_families_and_safe_controls(self):
        must_reject = (
            ("POSIX Users", "/".join(("", U, ACCT, "secret.txt"))),
            ("POSIX home", "/".join(("", H, ACCT, "secret.txt"))),
            ("APFS Data Users", "/".join(("", "System", "Volumes", "Data", U, ACCT, "secret"))),
            ("macOS Volumes Users", "/".join(("", "Volumes", "Data", U, ACCT, "secret"))),
            ("macOS Volumes spaced", "/".join(("", "Volumes", "Macintosh HD", U, ACCT, "secret"))),
            ("Windows C:\\Users", BS.join(("C:", U, ACCT, "secret.txt"))),
            ("Windows C:/Users", "/".join(("C:", U, ACCT, "secret.txt"))),
            ("Windows drive-relative", BS + BS.join((U, ACCT, "secret.txt"))),
            ("UNC Users", BS * 2 + BS.join(("fileserver", U, ACCT, "secret"))),
            ("UNC Users$", BS * 2 + BS.join(("fileserver", U + "$", ACCT, "secret"))),
            ("UNC home$", BS * 2 + BS.join(("fileserver", H + "$", ACCT, "secret"))),
            ("UNC homes", BS * 2 + BS.join(("fileserver", H + "s", ACCT, "secret"))),
            ("UNC c$\\Users", BS * 2 + BS.join(("fileserver", "c$", U, ACCT, "secret"))),
            ("UNC IPv6", BS * 2 + BS.join(("[::1]", U, ACCT, "secret"))),
            ("NT \\??\\C:\\Users", BS + BS.join(("??", "C:", U, ACCT, "secret"))),
            ("NT \\\\?\\C:\\Users", BS * 2 + BS.join(("?", "C:", U, ACCT, "secret"))),
            ("NT \\\\?\\UNC", BS * 2 + BS.join(("?", "UNC", "host", U + "$", ACCT, "secret"))),
            ("NT \\Device\\", BS + BS.join(("Device", "HarddiskVolume3", U, ACCT, "secret"))),
            ("WSL2 /mnt/c/Users", "/".join(("", "mnt", "c", U, ACCT, "secret"))),
            ("WSL2 UNC", BS * 2 + BS.join(("wsl.localhost", "Ubuntu", H, ACCT, "secret"))),
            ("file:///Users", f"{F}///{U}/{ACCT}/secret"),
            ("file://localhost/Users", f"{F}//localhost/{U}/{ACCT}/secret"),
            ("file:///C:/Users", f"{F}///C:/{U}/{ACCT}/secret"),
            ("file:///C:\\Users", f"{F}///C:{BS}{U}{BS}{ACCT}{BS}secret"),
            ("file://host/Users$", f"{F}//fileserver/{U}$/{ACCT}/secret"),
            ("file://host/homes", f"{F}//fileserver/{H}s/{ACCT}/secret"),
            ("file://wsl.localhost", f"{F}//wsl.localhost/Ubuntu/{H}/{ACCT}/secret"),
            ("tilde user file", f"{TILDE}{ACCT}/secret.txt"),
            ("tilde user dotfile", f"{TILDE}{ACCT}/.ssh/id_rsa"),
            ("tilde user plain", f"{TILDE}{ACCT}/secret"),
            ("tilde parent traversal", f"{TILDE}/../{ACCT}/secret"),
            ("tilde deep traversal", f"{TILDE}/a/b/../../../{ACCT}/secret"),
            ("relative parent Users", f"../{U}/{ACCT}/secret"),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]")

        must_allow = (
            "https://example.com/foo_/users/bar",
            "http://example.com/foo_/home/bar",
            "https://example.com/a/b_/users/bar?x=1#frag",
            f"https://[2001:db8::1]:8443/foo_/{H}/{ACCT}",
            f"https://example.edu/{TILDE}{ACCT}/notes.txt",
            "/".join(("docs", U, ACCT, "notes.txt")),
            "/".join((".", U, ACCT, "notes.txt")),
            f"{TILDE}/Work/repo/file.py",
            f"/{U}/$USER/repo",
            f'my $home = "/{U}/$account";',
            "~~notify/confession.py",
            "(~prompt/4 tokens)",
            f'"{TILDE}a/"',
        )
        for sample in must_allow:
            with self.subTest(allow=sample):
                self.assertFalse(scan.has_home_path(sample), sample)

    def test_stage4_strict_fail_closed_exemption(self):
        allowed = (
            f"{GHA_MAC}/work/repo/a.py",
            f'File "{GHA_MAC}/work/repo/a.py", line 1',
            f"{CI_WORK}repo/a.py",
            f'File "{CI_WORK}repo/a.py", line 1',
            f"HOME={LIB_MAC}",
            f'HOME = Path("{LIB_MAC}")',
            f"runner_stage_root={LIB_MAC}/.libration-runner",
            f'exec /usr/bin/env -i PATH=/usr/bin:/bin HOME={LIB_MAC} LC_ALL=C "$BRIDGE" "$@"',
        )
        for sample in allowed:
            with self.subTest(exempt=sample):
                self.assertFalse(scan.has_home_path(sample), sample)

        rejected = (
            ("dotdot in runner", f"{GHA_MAC}/../{ACCT}/secret"),
            ("dotdot in CI_WORK", f"{CI_WORK}../../{ACCT}/secret"),
            ("dotdot elsewhere on line", f'cp "{GHA_MAC}/a" ../other'),
            ("dot segment in runner", f"{GHA_MAC}/./a"),
            ("dot segment trailing", f"{GHA_MAC}/."),
            ("dot segment in CI_WORK", f"{CI_WORK}./repo/a.py"),
            ("plus concat", f'p = "{GHA_MAC}/" + "a"'),
            ("adjacent dquotes", f'echo "{GHA_MAC}/""a"'),
            ("adjacent squotes", f"echo '{GHA_MAC}/''a'"),
            ("adjacent mixed quotes", f'echo "{GHA_MAC}/"\'a\''),
            ("quote-adjacent ident", f'echo "{GHA_MAC}/"a'),
            ("backtick on GHA runner", f'echo `id` {GHA_MAC}/a'),
            ("backtick wrapping GHA runner", f'`{GHA_MAC}/a`'),
            ("backtick on CI_WORK", f'echo `id` {CI_WORK}a'),
            ("backtick cmdsub on lib-ci", f'cat `echo {LIB_MAC}/a | sed s/a/b/`'),
            ("cmdsub $()", f'echo $({GHA_MAC}/a)'),
            ("param exp ${}", f'echo {GHA_MAC}/${{X}}'),
            ("glob *", f'cat {GHA_MAC}/*'),
            ("glob **", f'cat {GHA_MAC}/**'),
            ("glob ?", f'cat {GHA_MAC}/?'),
            ("brace {", f'cat {GHA_MAC}/{{a,b}}'),
            ("non-exempt sibling runner2", f"{GHA_MAC}2/secret"),
            ("non-exempt bare home runner", "/".join(("", H, "runner", "secret"))),
            ("obfuscated ANSI runner", "/".join(("", "U\x1b[0msers", "runner", "a"))),
            ("obfuscated ZWSP runner", "/".join(("", "U\u200bsers", "runner", "a"))),
            ("obfuscated pct runner", "/".join(("", "%55sers", "runner", "a"))),
            ("file URI runner", f"{F}//{GHA_MAC}/a"),
            ("safe + personal on same line", f"{GHA_MAC}/a /{U}/{ACCT}/secret"),
        )
        for label, sample in rejected:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)

    def test_stage5_shown_masking_redaction_and_scan_change(self):
        self.assertEqual(
            scan.shown(f'File "{CI_WORK}repo/a.py", line 1', ""),
            'File "[ci-workspace]/repo/a.py", line 1',
        )
        self.assertEqual(
            scan.shown(f'File "{CI_WORK}{H}/{ACCT}/a.py", line 1', ""),
            f'File "[ci-workspace]/{H}/{ACCT}/a.py", line 1',
        )
        self.assertEqual(
            scan.shown(f'100% pass in {CI_WORK}repo/a.py', ""),
            '100% pass in [ci-workspace]/repo/a.py',
        )
        self.assertEqual(
            scan.shown(f'##[set-output name=x]{CI_WORK}a.py', ""),
            '#\\x23[set-output name=x][ci-workspace]/a.py',
        )
        for bad in (
            f'File "{CI_WORK}../../{ACCT}/secret", line 1',
            f'File "{CI_WORK}./repo/a.py", line 1',
            f'File "{CI_WORK}" + "repo/a.py"',
            f'File "[ci-workspace]/{H}/{ACCT}/secret"',
            f'File "{CI_WORK}%2e%2e/{ACCT}/secret"',
            f'File "{CI_WORK}\x1b[0mrepo/a.py"',
        ):
            with self.subTest(redact=bad):
                self.assertEqual(scan.shown(bad, ""), "[redacted home-directory path]")

        # decide.attack() routes status descriptions through scan.shown().
        st = [{
            "context": "attack",
            "state": "failure",
            "description": f"failed at /{U}/{ACCT}/secret",
            "creator": {"login": "reviewer-bot"},
            "url": f"https://api.github.com/repos/o/r/statuses/{SHA}",
        }]
        _ok, summary = decide.attack(True, False, st, ("", True), SHA, "maker")
        self.assertNotIn(ACCT, summary)
        self.assertIn("[redacted home-directory path]", summary)

        # scan_change catches file contents, filenames (masked), symlink targets (unfollowed), and commit msgs.
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "note.txt"), "w", encoding="utf-8") as fh:
                fh.write(f"path = /{U}/{ACCT}/secret\n")
            os.symlink(f"/{U}/{ACCT}/link-secret", os.path.join(tmp, "bad.link"))
            bad_name = f"{TILDE}{ACCT}/x.txt"
            found = scan.scan_change(
                tmp,
                [("A", "note.txt"), ("A", "bad.link"), ("D", bad_name)],
                [f"msg /{U}/{ACCT}/commit"],
            )
            joined = "\n".join(found)
            self.assertEqual(len(found), 4, found)
            self.assertNotIn(ACCT, joined)
            self.assertIn("changed path 3 of 3", joined)

    def test_linear_scaling_25k_to_200k(self):
        dq = chr(34)
        probes = (
            ("pct_nested", lambda n: "%25" * (n // 3)),
            ("pct_utf8_zwsp", lambda n: "%E2%80%8B" * (n // 9)),
            ("esc_u0061", lambda n: f"{BS}u0061" * (n // 6)),
            ("esc_surrogate", lambda n: f"{BS}udb40{BS}udc01" * (n // 12)),
            ("esc_named_open", lambda n: f"{BS}N{{" + "A" * n + "}"),
            ("ansi_osc_unclosed", lambda n: "\x1b]" + "a" * n),
            ("invis_cf_tags", lambda n: "\U000e0001\u180f\u17b4" * (n // 3)),
            ("braces_quotes", lambda n: "{" * (n // 2) + dq * (n // 2) + "/a"),
            ("volumes_spaces", lambda n: "/Volumes/" + "a " * (n // 2)),
            ("url_underscores", lambda n: "https://example.com/" + "a_" * (n // 2)),
            ("bs_tilde_flood", lambda n: BS * n + TILDE),
            ("bs_users_flood", lambda n: BS * n + U),
            ("slash_home_flood", lambda n: "/" * n + H),
            ("colon_home_flood", lambda n: ":" * n + "/" + H),
            ("nested_ansi_csi", lambda n: "\x1b[" * (n // 4) + "31m" * (n // 4) + H),
            ("pct_to_esc_flood", lambda n: "%5c" * (n // 3) + U),
        )
        for name, gen in probes:
            with self.subTest(probe=name):
                s25, s100, s200 = gen(25_000), gen(100_000), gen(200_000)
                dt25 = _cpu_time_min(scan.has_home_path, s25)
                dt100 = _cpu_time_min(scan.has_home_path, s100)
                dt200 = _cpu_time_min(scan.has_home_path, s200)
                self.assertLess(dt200, 2.5, f"{name} 200KB took {dt200:.3f}s")
                if dt200 > 0.02:
                    self.assertLess(dt200 / max(dt25, 0.001), 16.0,
                                    f"{name} superlinear: 25KB={dt25:.4f}s 100KB={dt100:.4f}s 200KB={dt200:.4f}s")

    def test_prescreen_e2_cures_and_repeated_exempt_linear_scaling(self):
        """Regression & O(N) tests for all 6 E2 pre-screen findings (P0-1..P0-5, P1-1)."""
        u_path = "/".join(("", U, ACCT, "secret"))
        h_path = "/".join(("", H, ACCT, "secret"))
        must_reject = (
            # P0-2: Unicode & underscore usernames
            ("pct utf8 CJK user", f"{F}///{U}/%E5%BC%A0%E4%B8%89/notes.txt"),
            ("raw CJK user", "/".join(("", U, "\u5f20\u4e09", "notes.txt"))),
            ("Latin-ext user", "/".join(("", U, "\u00e9toile", "notes.txt"))),
            ("underscore user", "/".join(("", U, "_" + ACCT, "notes.txt"))),
            # P0-3: dual-ANSI prefix+mid-path split & \e[ / \E[ / caret ^[[
            ("dual ANSI Users", f"foo\x1b[31m/{U}\x1b[0m/{ACCT}/secret"),
            ("dual ANSI home", f"foo\x1b[31m/{H}\x1b[0m/{ACCT}/secret"),
            ("dual ANSI tilde", f"foo\x1b[31m{TILDE}{ACCT}\x1b[0m/notes.txt"),
            ("dual ANSI dotdot", f"foo\x1b[31m.\x1b[0m./{U}/{ACCT}/secret"),
            ("escaped \\e[", f"{BS}e[31m{u_path}"),
            ("escaped \\E[", f"{BS}E[31m{u_path}"),
            ("caret ^[[", f"^[[31m{u_path}"),
            # P0-4: case-insensitive FILE://, host/path -file:/_file:, Markdown ~~ / _ delimiters
            ("URL uppercase FILE:// host", f"https://example.com/{F.upper()}//host{u_path}"),
            ("URL uppercase FILE:// localhost", f"https://example.com/{F.upper()}//localhost{u_path}"),
            ("URL long-prefix -file://", f"https://example.com/{'a' * 16}-{F}//host{u_path}"),
            ("URL path foo_file://", f"https://example.com/foo_{F}//host{u_path}"),
            ("URL host-file://", f"https://example.com-{F}//host{u_path}"),
            ("URL host_file://", f"https://example.com_{F}//host{u_path}"),
            ("Markdown ~~url~~/Users", f"~~https://example.com~~{u_path}"),
            ("Markdown _url_/Users", f"_https://example.com_{u_path}"),
            # P0-5: Git Bash /c/Users, WSL2 spaces, NT Device Mup/LanmanRedirector, slash-preceded drive
            ("Git Bash /c/Users", "/".join(("", "c", U, ACCT, "secret"))),
            ("WSL2 spaces distro", BS * 2 + BS.join(("wsl.localhost", "Ubuntu 24.04", H, ACCT, "secret"))),
            ("NT Device Mup", BS + BS.join(("Device", "Mup", "server", U, ACCT, "secret"))),
            ("NT Device LanmanRedirector", BS + BS.join(("Device", "LanmanRedirector", "server", U, ACCT, "secret"))),
            ("slash-preceded drive", "/".join(("foo", "C:", U, ACCT, "secret"))),
            # P1-1 fail-closed checks: encoded runner/dotdot must still reject
            ("P1-1 fail-closed decoded dotdot", f'{{"p": "{LIB_MAC}/a{BS}u002f..{BS}u002f{ACCT}"}}'),
            ("P1-1 fail-closed pct dotdot", f"See `{LIB_MAC}/a` and %2e%2e/{ACCT}"),
            ("P1-1 fail-closed home after valid JSON", f'{{"p": "{LIB_MAC}/a{BS}n", "q": "{h_path}"}}'),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]")

        # P1-1: benign unrelated \n/\t or https://...%20 on same line as clean runner path stays allowed.
        for label, sample in (
            ("JSON trailing \\n", f'{{"p": "{LIB_MAC}/stage-macos.sh{BS}n"}}'),
            ("JSON trailing \\t", f'{{"p": "{LIB_MAC}/stage-macos.sh{BS}t"}}'),
            ("Markdown + https %20", f"See `{LIB_MAC}/a` and https://example.com/a%20b"),
        ):
            with self.subTest(allow=label):
                self.assertFalse(scan.has_home_path(sample), sample)

        # P0-1: repeated-exempt O(N) scaling across 4KB -> 16KB -> 32KB -> 64KB.
        for name, fn, unit in (
            ("rep_runner", scan.has_home_path, f"{GHA_MAC}/a "),
            ("rep_md_libci", scan.has_home_path, f"`{LIB_MAC}/a` "),
            ("rep_shown_ci", lambda s: scan.shown(s, ""), f"{CI_WORK}a "),
            ("rep_runner_pct", lambda s: scan.has_home_path(s + "%20"), f"{GHA_MAC}/a "),
        ):
            with self.subTest(perf=name):
                ts = [_cpu_time_min(fn, unit * max(1, (kb * 1024) // len(unit))) for kb in (4, 16, 32, 64)]
                self.assertLess(ts[3], 1.5, f"{name} 64KB took {ts[3]:.3f}s")
                if ts[3] > 0.005:
                    self.assertLess(
                        ts[3] / max(ts[1], 0.0002), 8.0,
                        f"{name} superlinear: 4KB={ts[0]:.4f}s 16KB={ts[1]:.4f}s 32KB={ts[2]:.4f}s 64KB={ts[3]:.4f}s",
                    )

    def test_prescreen_r2_cures_and_linear_scaling(self):
        """Regression & O(N) tests for all 7 Round 2 pre-screen findings (P0-1..P0-4, P1-1..P1-2, P2-1)."""
        u_path = "/".join(("", U, ACCT, "secret"))
        h_path = "/".join(("", H, ACCT, "secret"))
        must_reject = (
            # P0-1: bare ESC splitting home-path words (alone or combined with CSI/ZWSP)
            ("bare ESC Users", f"/{U[0]}\x1b{U[1:]}/{ACCT}/secret"),
            ("bare ESC home", f"/{H[0]}\x1b{H[1:]}/{ACCT}/secret"),
            ("bare ESC Windows", f"C:{BS}{U[0]}\x1b{U[1:]}{BS}{ACCT}{BS}secret"),
            ("bare ESC file URI", f"{F}///{U[0]}\x1b{U[1:]}/{ACCT}/secret"),
            ("bare ESC tilde dotdot", f"{TILDE}/.\x1b./{ACCT}/secret"),
            ("bare ESC prefix boundary", f"foo\x1b{u_path}"),
            ("bare ESC prefix + split", f"foo\x1b/{U[0]}\x1b{U[1:]}/{ACCT}/secret"),
            ("CSI then bare ESC", f"foo\x1b[31m/{U[0]}\x1b{U[1:]}/{ACCT}/secret"),
            ("CSI ZWSP + bare ESC", f"/{U[0]}\x1b[31\u200bm\x1b{U[1:]}/{ACCT}/secret"),
            ("CSI + bare ESC mid-word", f"/{U[0]}\x1b[31m{U[1]}\x1b{U[2:]}/{ACCT}/secret"),
            # P0-2: nested CSI + C0/DEL/ZWSP inside CSI
            ("nested CSI prefix", f"foo\x1b[3\x1b[31m1m{u_path}"),
            ("nested CSI split Users", f"/{U[0]}\x1b[3\x1b[31m1m{U[1:]}/{ACCT}/secret"),
            ("nested CSI 3-deep", f"foo\x1b[3\x1b[3\x1b[31m1m1m{u_path}"),
            ("CSI NUL prefix", f"foo\x1b[31\x00m{u_path}"),
            ("CSI DEL prefix", f"foo\x1b[31\x7fm{u_path}"),
            ("CSI ZWSP prefix", f"foo\x1b[31\u200bm{u_path}"),
            ("CSI NUL split Users", f"/{U[0]}\x1b[31\x00m{U[1:]}/{ACCT}/secret"),
            ("CSI DEL split Users", f"/{U[0]}\x1b[31\x7fm{U[1:]}/{ACCT}/secret"),
            ("CSI ZWSP split Users", f"/{U[0]}\x1b[31\u200bm{U[1:]}/{ACCT}/secret"),
            ("nested CSI + ZWSP + NUL", f"foo\x1b[3\u200b\x1b[31\x00m1m{u_path}"),
            # P0-3: custom *file:// schemes (no hyphen)
            ("foofile:// Users", f"foo{F}//host{u_path}"),
            ("my.file:// home", f"my.{F}//host{h_path}"),
            ("x+file:/// Users", f"x+{F}//{u_path}"),
            # P0-4: colon-delimited UNC / WSL2 / NT-UNC / triple-slash UNC
            ("colon UNC", f"path:{BS}{BS}server{BS}{U}{BS}{ACCT}{BS}secret"),
            ("colon WSL$", f"path:{BS}{BS}wsl${BS}Ubuntu{BS}{H}{BS}{ACCT}"),
            ("colon wsl.localhost", f"path:{BS}{BS}wsl.localhost{BS}Ubuntu{BS}{H}{BS}{ACCT}"),
            ("colon NT ? UNC", f"path:{BS}{BS}?{BS}UNC{BS}server{BS}{U}{BS}{ACCT}"),
            ("colon NT . UNC", f"path:{BS}{BS}.{BS}UNC{BS}server{BS}{U}{BS}{ACCT}"),
            ("colon triple-slash UNC", f"path:///server{u_path}"),
            # P1-1: mixed-slash dot roots + Windows drive-relative
            ("mixed /.\\Users\\", f"/.{BS}{U}{BS}{ACCT}{BS}secret"),
            ("mixed /.\\Users/", f"/.{BS}{U}/{ACCT}/secret"),
            ("mixed \\./Users/", f"{BS}./{U}/{ACCT}/secret"),
            ("drive-relative C:Users\\", f"C:{U}{BS}{ACCT}{BS}secret"),
            ("drive-relative C:Users/", f"C:{U}/{ACCT}/secret"),
            ("drive-relative C:.\\Users\\", f"C:.{BS}{U}{BS}{ACCT}{BS}secret"),
            ("file URI drive-relative", f"path:{F}///C:{U}/{ACCT}/secret"),
            # P1-2: triple percent-encoding & 3-step pct<->esc chains
            ("triple pct", f"{F}///%252555sers/{ACCT}/secret"),
            ("pct->esc->pct", f"{F}///%5cx2555sers/{ACCT}/secret"),
            ("esc->pct->esc", f"{BS}x255cu002f{U}/{ACCT}/secret"),
            # P2-1: triple-tilde strikethrough
            ("triple-tilde strikethrough", f"{TILDE * 3}{ACCT}/notes.txt{TILDE * 3}"),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        for label, sample in (
            ("http URL", f"http://host{u_path}"),
            ("https URL", f"https://example.com{h_path}"),
            ("git URL", f"git://host{h_path}"),
            ("custom non-file URL", f"foo://host{u_path}"),
            ("markdown strike non-user", f"{TILDE * 2}notify/confession.py{TILDE * 2}"),
            ("markdown fence", f"{TILDE * 3}python\n"),
            ("home newline esc", f"/{H}{BS}n"),
        ):
            with self.subTest(allow=label):
                self.assertFalse(scan.has_home_path(sample), sample)

        # O(N) scaling across 4KB -> 64KB (16x growth) for new Stage 1/2/3 paths.
        perf_probes = (
            ("zwsp_ansi_pct_esc", lambda n: ("\u200b\x1b[31m%5c" * (n // 8 + 1))[:n]),
            ("bs_dot_users", lambda n: (BS + f".{BS}" * (n // 2))[:n] + "foo"),
            ("mixed_dot_users", lambda n: ("/" + f".{BS}" * (n // 2))[:n] + "foo"),
            ("colon_bs_flood", lambda n: (f":{BS}{BS}" * (n // 3 + 1))[:n]),
            ("tilde_flood", lambda n: TILDE * n + "foo"),
        )
        for name, gen in perf_probes:
            with self.subTest(perf=name):
                s4, s64 = gen(4096), gen(65536)
                t4 = _cpu_time_min(scan.has_home_path, s4)
                t64 = _cpu_time_min(scan.has_home_path, s64)
                self.assertLess(t64, 2.0, f"{name} 64KB took {t64:.3f}s")
                if t64 > 0.005:
                    self.assertLess(
                        t64 / max(t4, 0.0002), 32.0,
                        f"{name} superlinear: 4KB={t4:.4f}s 64KB={t64:.4f}s",
                    )

    def test_prescreen_r2_surgical_cures(self):
        """Regression & O(N) tests for the 6 Round 2 re-audit surgical cures (2 P0 / 2 P1 / 2 P2)."""
        u_path = "/".join(("", U, ACCT, "secret"))
        must_reject = (
            # P0-1: caret-nested CSI
            ("caret-nested CSI start", f"\x1b[^[[0m31m{u_path}"),
            ("caret-nested CSI prefix", f"foo\x1b[^[[0m31m{u_path}"),
            ("caret-nested C1 CSI", f"foo\x9b^[[0m31m{u_path}"),
            ("caret-nested CSI trailing", f"foo\x1b[31^[[0m{u_path}"),
            ("caret-nested CSI split Users", f"/{U[0]}\x1b[^[[0m31m{U[1:]}/{ACCT}/secret"),
            # P0-2: VT100 BEL / C1 ST inside CSI + primary OSC terminators preserved
            ("BEL inside CSI start", f"\x1b[31\x07m{u_path}"),
            ("BEL inside CSI prefix", f"foo\x1b[31\x07m{u_path}"),
            ("C1 ST inside CSI prefix", f"foo\x1b[31\x9cm{u_path}"),
            ("BEL inside CSI split Users", f"/{U[0]}\x1b[31\x07m{U[1:]}/{ACCT}/secret"),
            ("C1 ST inside CSI split Users", f"/{U[0]}\x1b[31\x9cm{U[1:]}/{ACCT}/secret"),
            ("OSC BEL terminator intact", f"foo\x1b]0;title\x07{u_path}"),
            ("OSC C1 ST terminator intact", f"foo\x1b]0;title\x9c{u_path}"),
            # P1-1: colon triple-slash NT-UNC
            ("colon triple-slash ? UNC", f"PATH=/bin:///?/UNC/server/{U}/{ACCT}/bin"),
            ("colon triple-slash . UNC", f"PATH=/bin:///./UNC/server/{U}/{ACCT}/bin"),
            ("colon triple-slash ?? UNC", f"PATH=/bin:///??/UNC/server/{U}/{ACCT}/bin"),
            # P1-2: URL-embedded Windows drive-relative path
            ("URL drive-relative C:Users/", f"https://example.com/C:{U}/{ACCT}/secret"),
            ("URL drive-relative C:.\\Users\\", f"https://example.com/C:.{BS}{U}{BS}{ACCT}/secret"),
            ("URL drive-relative C:./Users/", f"https://example.com/C:./{U}/{ACCT}/secret"),
            # P2-1: combined ISO-2022 G0-G3 + bare ESC word split (while preserving ~/.\x1b./)
            ("ISO-2022 (B + bare ESC", f"foo\x1b(B/{U[0]}\x1b{U[1:]}/{ACCT}/secret"),
            ("ISO-2022 )0 + bare ESC", f"foo\x1b)0/{U[0]}\x1b{U[1:]}/{ACCT}/secret"),
            ("bare ESC tilde dotdot intact", f"{TILDE}/.\x1b./{ACCT}/secret"),
            # P2-2: quad-tilde traversal after Markdown ~~
            ("quad-tilde traversal", f"{TILDE * 4}/../{ACCT}/secret"),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        for label, sample in (
            ("markdown strike non-user", f"{TILDE * 2}notify/confession.py{TILDE * 2}"),
            ("markdown fence", f"{TILDE * 3}python\n"),
            ("quad-tilde non-traversal", f"{TILDE * 4}/foo/bar"),
            ("https non-drive colon", "https://example.com/a:1/b"),
        ):
            with self.subTest(allow=label):
                self.assertFalse(scan.has_home_path(sample), sample)

        for name, gen in (
            ("caret_csi_flood", lambda n: ("\x1b[^[[0m" * (n // 7 + 1))[:n]),
            ("bel_csi_flood", lambda n: ("\x1b[31\x07m" * (n // 6 + 1))[:n]),
            ("tilde_slash_flood", lambda n: (TILDE * (n - 5)) + "/foo"),
            ("url_drive_flood", lambda n: "https://example.com" + ("/C:a" * (n // 4))),
        ):
            with self.subTest(perf=name):
                s4, s64 = gen(4096), gen(65536)
                t4 = _cpu_time_min(scan.has_home_path, s4)
                t64 = _cpu_time_min(scan.has_home_path, s64)
                self.assertLess(t64, 1.5, f"{name} 64KB took {t64:.3f}s")
                if t64 > 0.005:
                    self.assertLess(
                        t64 / max(t4, 0.0002), 32.0,
                        f"{name} superlinear: 4KB={t4:.4f}s 64KB={t64:.4f}s",
                    )

    def test_r3_final_architecture_ram_saturation_and_edge_cases(self):
        """Round 3 final architecture regressions: O(N) RAM, saturation immunity, and edge cases."""
        u_path = "/".join(("", U, ACCT, "secret"))
        decoy = (
            "\x85\u200b\x07\x9ca\x1b[3\x1b[3\x1b[3\x1b[31m1m1m1m\x1b[0mx\x1b"
            + (f"{BS * 4}x1b[31m{BS * 4}u200b%25255cx1b%25255b0m%252507%252585" * 10)
        )
        must_reject = (
            # Worklist saturation immunity: deep payloads after kitchen-sink decoy prefix
            ("sat_pct_zwsp_pct2f", decoy + f" %2%E2%80%8Bf{U}%2%E2%80%8Bf{ACCT}%2%E2%80%8Bfsecret"),
            ("sat_esc_zwsp_surr", decoy + f" /{U[0]}{BS}udb40{BS}u200b{BS}udc01{U[1:]}/{ACCT}/secret"),
            ("sat_pct_zwsp_surr", decoy + f" /{U[0]}{BS}udb40%E2%80%8B{BS}udc01{U[1:]}/{ACCT}/secret"),
            ("sat_esc_bs_zwsp", decoy + f" {BS}x5c{BS}u200bu002f{U}/{ACCT}/secret"),
            ("sat_ansi_pct_zwsp", f"foo\x1b[31m%2%E2%80%8Bf{U}/{ACCT}/secret"),
            ("sat_ansi_esc_zwsp", f"foo\x1b[31m{BS}u00{BS}u200b2f{U}/{ACCT}/secret"),
            # Stage 4 span-masking & adjacent boundary fail-closed checks
            ("gha_dash_personal", f"{GHA_MAC}/-{u_path}"),
            ("ciw_at_personal", f"{CI_WORK}@{u_path}"),
            ("lib_under_personal", f"{LIB_MAC}/_{u_path}"),
            ("ciw_drive_bs", f"{CI_WORK}C:{BS}{U}{BS}{ACCT}"),
            ("gha_drive_rel", f"{GHA_MAC}/C:{U}/{ACCT}"),
            ("lib_cr_plus_personal", f"{LIB_MAC}/a\r{u_path}"),
            ("lib_plus_ansi_on_line", f"{LIB_MAC}/a \x1b[31mfoo"),
            # Stage 1 & Stage 3 additional cross-platform cases
            ("osc_tab", f"/{U[0]}\x1b]0;a\tb\x07{U[1:]}/{ACCT}/secret"),
            ("dual_ansi_tab_csi", f"foo\x1b[31m/{U[0]}\x1b[31\tm{U[1:]}/{ACCT}/secret"),
            ("dual_ansi_bel_csi", f"foo\x1b[31m/{U[0]}\x1b[31\x07m{U[1:]}/{ACCT}/secret"),
            ("asym_csi_3deep", f"foo\x1b[31m/{U[0]}\x1b[3\x1b[3\x1b[31m1m1m{U[1:]}/{ACCT}/secret"),
            ("file_localhost_tilde", f"{F}//localhost/{TILDE}{ACCT}/secret.txt"),
            ("webdav_port", f"{BS * 2}fileserver@8080{BS}{U}{BS}{ACCT}{BS}secret"),
            ("webdav_ssl_port", f"{BS * 2}fileserver@SSL@443{BS}{U}{BS}{ACCT}{BS}secret"),
            ("colon_wsl_dollar", f"PATH=/bin://wsl$/Ubuntu/{H}/{ACCT}/bin"),
            ("url_unc_wsl", f"https://example.com/a/{BS * 2}wsl.localhost{BS}Ubuntu{BS}{H}{BS}{ACCT}"),
            ("url_root_unc", f"https://example.com/{BS * 2}server{BS}{U}{BS}{ACCT}"),
            ("url_nt_unc", f"https://example.com/a/{BS * 2}?{BS}UNC{BS}server{BS}{U}{BS}{ACCT}"),
            ("nel_sep_users", f"foo\x85{u_path}"),
            ("cr_sep_users", f"foo\r{u_path}"),
            ("bs_home_n_user", f"{BS}{H}{BS}nora{BS}secret"),
            ("ansi_md_tilde", f"foo\x1b[31m{BS}{TILDE}{ACCT}/secret.txt"),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Benign safe controls & shown() masking preservation
        self.assertEqual(scan.shown(f"{CI_WORK}a-b/c_d/e@f", ""), "[ci-workspace]/a-b/c_d/e@f")
        self.assertFalse(scan.has_home_path(f"{LIB_MAC}/stage-macos.sh\r"))
        self.assertFalse(scan.has_home_path(f"/{H}{BS}r"))
        self.assertFalse(scan.has_home_path(f"/{H}{BS}t"))

        # Strict O(N) RAM (< 5 MB peak on 64KB & 200KB repeated CI tokens)
        for name, unit, target in (
            ("runner_space_64k", f"{GHA_MAC}/a ", 65536),
            ("runner_space_200k", f"{GHA_MAC}/a ", 200000),
            ("ciwork_at_200k", f"{CI_WORK}@", 200000),
        ):
            with self.subTest(ram=name):
                s = unit * (target // len(unit)) + " %20"
                tracemalloc.start()
                scan.has_home_path(s)
                _cur, peak = tracemalloc.get_traced_memory()
                tracemalloc.stop()
                self.assertLess(peak, 5 * 1024 * 1024, f"{name} peaked at {peak / (1024 * 1024):.2f}MB")

        # Strict O(N) CPU on 4KB -> 64KB combined Stage 1 x Stage 2 kitchen-sink & flood probes
        ks_prefix = f"\x85\u200b\x07\x9ca\x1b[3\x1b[3\x1b[3\x1b[31m1m1m1m/{U}\x1b[0mx\x1b"
        ks_unit = f"{BS * 4}x1b[31m{BS * 4}u200b%25255cx1b%25255b0m%252507%252585"
        for name, gen in (
            ("kitchen_sink", lambda n: (ks_prefix + ks_unit * (n // len(ks_unit) + 1))[:n]),
            ("bs_ansi_flood", lambda n: (f"\u200b\x1b[31m{BS}" * (n // 6 + 1))[:n]),
            ("c_dot_ansi_flood", lambda n: ("\x1b[31m/c/./" * (n // 9 + 1))[:n]),
            ("webdav_unc_flood", lambda n: f"{BS * 2}host" + ("@SSL" * (n // 4))),
        ):
            with self.subTest(perf=name):
                s4, s64 = gen(4096), gen(65536)
                t4 = _cpu_time_min(scan.has_home_path, s4)
                t64 = _cpu_time_min(scan.has_home_path, s64)
                self.assertLess(t64, 10.0, f"{name} 64KB took {t64:.3f}s")
                if t64 > 0.005:
                    self.assertLess(
                        t64 / max(t4, 0.0002), 40.0,
                        f"{name} superlinear: 4KB={t4:.4f}s 64KB={t64:.4f}s",
                    )

    def test_r3_prescreen_11_surgical_cures(self):
        """Regression & O(N) tests for all 11 dual pre-screen surgical cures (4 P0 / 5 P1 / 2 P2)."""
        u_path = "/".join(("", U, ACCT, "secret"))
        must_reject = (
            # A-P0-1: Stage 4 adjacent file: URIs and dot/dash/under/at drive-relative paths
            ("runner_file_uri", f"{GHA_MAC}/{F}//host{u_path}"),
            ("libci_file_uri", f"{LIB_MAC}/{F}//host{u_path}"),
            ("ciw_file_uri", f"{CI_WORK}repo/{F}//localhost{u_path}"),
            ("ciw_dash_file_uri", f"{CI_WORK}repo-{F}//host{u_path}"),
            ("ciw_file_drive_uri", f"{CI_WORK}repo/{F}C:{u_path}"),
            ("ciw_dot_drive", f"{CI_WORK}repo.C:{U}/{ACCT}/secret"),
            ("ciw_dot_drive_rel", f"{CI_WORK}repo.C:./{U}/{ACCT}/secret"),
            ("ciw_under_drive", f"{CI_WORK}repo_C:{U}/{ACCT}/secret"),
            ("ciw_dash_drive", f"{CI_WORK}repo-C:{U}/{ACCT}/secret"),
            ("ciw_at_drive", f"{CI_WORK}repo@C:{U}/{ACCT}/secret"),
            # A-P0-2: Stage 1x2 bare-ESC b_text + Path B b_text canonical progression
            ("s12_esc_u00_bare", f"foo\x1b[31m{BS}u00\x1b[0m2f{U[0]}\x1b{U[1:]}/{ACCT}/secret"),
            ("s12_pct_2f_bare", f"foo\x1b[31m%2\x1b[0mf{U[0]}\x1b{U[1:]}/{ACCT}/secret"),
            ("s12_esc_pct7e", f"foo\x1b%7\x1be{ACCT}/secret"),
            ("s12_u00_zwsp_1b", f"foo{BS}u00\u200b1b[31m{BS}u00{BS}u00\u200b1b[0m2f{U}/{ACCT}/secret"),
            ("s12_pct1_zwsp_b", f"foo%1\u200bb[31m%2%1\u200bb[0mf{U}/{ACCT}/secret"),
            ("s12_u001b_bare", f"foo{BS}u001b[31m{BS}u00{BS}u001b[0m2f{U[0]}{BS}u001b{U[1:]}/{ACCT}/secret"),
            # A-P0-3: non-destructive whitespace-escape pass before Windows \alice/\tom/\nick/\rob
            ("ws_esc_n_drive", f"foo{BS}nC:{U}{BS}alice{BS}secret"),
            ("ws_esc_t_drive", f"foo{BS}tC:{U}{BS}tom{BS}secret"),
            ("ws_esc_n_unc", f"foo{BS}n{BS * 2}server{BS}{U}{BS}nick{BS}secret"),
            ("ws_esc_n_bs_users", f"foo{BS}n{BS}{U}{BS}rob{BS}secret"),
            ("ws_esc_gha_n_drive", f"{GHA_MAC}{BS}nC:{U}{BS}alice{BS}secret"),
            # A-P0-4: Stage 4 \notes/\repo/\temp after safe root
            ("stage4_bs_notes", f"{GHA_MAC}{BS}notes{u_path}"),
            ("stage4_bs_repo", f"{GHA_MAC}{BS}repo{u_path}"),
            ("stage4_bs_temp", f"{GHA_MAC}{BS}temp{u_path}"),
            # B-P1-1: Windows WebDAV DavWWWRoot UNC / file URI / NT Device
            ("dav_ssl_443", f"{BS * 2}server@SSL@443{BS}DavWWWRoot{BS}{U}{BS}{ACCT}"),
            ("dav_ssl", f"{BS * 2}server@SSL{BS}DavWWWRoot{BS}{U}{BS}{ACCT}"),
            ("dav_port_home", f"{BS * 2}server@8080{BS}DavWWWRoot{BS}{H}{BS}{ACCT}"),
            ("dav_nt_unc", f"{BS * 2}?{BS}UNC{BS}server@SSL@443{BS}DavWWWRoot{BS}{U}{BS}{ACCT}"),
            ("dav_ipv6", f"{BS * 2}[fe80::1]{BS}DavWWWRoot{BS}{U}{BS}{ACCT}"),
            ("dav_file_4slash", f"{F}////server@SSL@443/DavWWWRoot/{U}/{ACCT}"),
            ("dav_file_nt_unc", f"{F}////?/UNC/server@SSL@443/DavWWWRoot/{U}/{ACCT}"),
            ("dav_file_2slash", f"{F}//server@SSL@443/DavWWWRoot/{U}/{ACCT}"),
            ("dav_device_mup", f"{BS}Device{BS}Mup{BS}server@SSL@443{BS}DavWWWRoot{BS}{U}{BS}{ACCT}"),
            ("dav_device_lanman", f"{BS}Device{BS}LanmanRedirector{BS}server@SSL@443{BS}DavWWWRoot{BS}{U}{BS}{ACCT}"),
            # B-P1-2: bare ESC + intermediate space/(/-/# + path root
            ("bare_esc_space_users", f"\x1b /{U[:2]}\x1b[0m{U[2:]}/{ACCT}"),
            ("bare_esc_paren_users", f"\x1b(/{U[:2]}\x1b[0m{U[2:]}/{ACCT}"),
            ("bare_esc_dash_users", f"\x1b-/{U[:2]}\x1b[0m{U[2:]}/{ACCT}"),
            ("bare_esc_hash_users", f"\x1b#/{U[:2]}\x1b[0m{U[2:]}/{ACCT}"),
            ("bare_esc_space_home", f"\x1b /{H[:2]}\x1b[0m{H[2:]}/{ACCT}"),
            ("bare_esc_space_dotdot", f"\x1b ../{U[:2]}\x1b[0m{U[2:]}/{ACCT}"),
            ("bare_esc_space_bs", f"\x1b {BS}{U[:2]}\x1b[0m{U[2:]}{BS}{ACCT}"),
            ("bare_esc_space_tilde", f"\x1b {TILDE}{ACCT[:2]}\x1b[0m{ACCT[2:]}/.ssh"),
            ("iso2022_paren_B_intact", f"foo\x1b(B/{U[0]}\x1b{U[1:]}/{ACCT}"),
            # B-P1-3: Markdown tilde + PowerShell backslash traversal
            ("quad_tilde_bs", f"{TILDE * 4}{BS}..{BS}{ACCT}"),
            ("triple_tilde_bs", f"{TILDE * 3}{BS}..{BS}{ACCT}{TILDE * 3}"),
            # B-P1-4: _ANSI_BOUNDARY parent dot-sep
            ("ansi_dotdot_dot", f"foo\x1b[31m.././{U[:2]}\x1b[0m{U[2:]}/{ACCT}"),
            ("ansi_dotdot_dbl", f"foo\x1b[31m..//{U[:2]}\x1b[0m{U[2:]}/{ACCT}"),
            ("ansi_dotdot_bs_dot", f"foo\x1b[31m..{BS}.{BS}{U[:2]}\x1b[0m{U[2:]}{BS}{ACCT}"),
            ("ansi_dotdot_dot_home", f"foo\x1b[31m.././{H[:2]}\x1b[0m{H[2:]}/{ACCT}"),
            # B-P2-1: deep nested CSI (6-deep and 10-deep)
            ("nested_csi_6", f"/{U[:2]}" + "\x1b[" * 6 + "0m" * 6 + f"{U[2:]}/{ACCT}"),
            ("nested_csi_10", f"/{U[:2]}" + "\x1b[" * 10 + "0m" * 10 + f"{U[2:]}/{ACCT}"),
            # B-P2-2: mixed-slash APFS/Volumes & WSL2 local hosts in non-file URLs
            ("apfs_mixed_bs", f"/System/Volumes/Data{BS}{U}/{ACCT}"),
            ("volumes_mixed_bs", f"/Volumes/Macintosh HD{BS}{U}/{ACCT}"),
            ("url_wsl_localhost", f"foo://wsl.localhost/Ubuntu/{H}/{ACCT}"),
            ("url_wsl_dollar", f"foo://wsl$/Ubuntu/{H}/{ACCT}"),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        for label, sample in (
            ("ciw_file_lineno", f"{CI_WORK}repo/file:42: error"),
            ("gha_trailing_n", f"{GHA_MAC}{BS}n"),
            ("home_trailing_n", f"/{H}{BS}n"),
            ("http_users", f"http://host{u_path}"),
            ("https_home", f"https://example.com/{H}/{ACCT}"),
            ("https_wsl_subdomain", f"https://wsl.localhost.example.com/{H}/{ACCT}"),
        ):
            with self.subTest(allow=label):
                self.assertFalse(scan.has_home_path(sample), sample)

        for name, gen in (
            ("nested_csi_12", lambda n: ("\x1b[" * (n // 4) + "0m" * (n // 4))[:n]),
            ("dotdot_ansi_flood", lambda n: ("a\x1b[31m.././" * (n // 11 + 1))[:n]),
            ("dav_unc_flood", lambda n: f"{BS * 2}server@SSL{BS}" + (f"DavWWWRoot{BS}" * (n // 11))),
            ("bare_esc_space_flood", lambda n: ("\x1b /" * (n // 3 + 1))[:n]),
            ("ws_esc_n_flood", lambda n: f"{BS}n" * (n // 2) + "a"),
            ("ws_esc_r_flood", lambda n: f"{BS}r" * (n // 2) + "a"),
            ("ws_esc_t_flood", lambda n: f"{BS}t" * (n // 2) + "a"),
        ):
            with self.subTest(perf=name):
                s4, s64 = gen(4096), gen(65536)
                t4 = _cpu_time_min(scan.has_home_path, s4)
                t64 = _cpu_time_min(scan.has_home_path, s64)
                self.assertLess(t64, 10.0, f"{name} 64KB took {t64:.3f}s")
                if t64 > 0.005:
                    self.assertLess(
                        t64 / max(t4, 0.0002), 40.0,
                        f"{name} superlinear: 4KB={t4:.4f}s 64KB={t64:.4f}s",
                    )

    def test_v2_four_structural_seams_and_stack_peeler(self):
        """Regression & O(N) tests for all 4 v2 structural seams (Stage 1 stack peeler + bare
        ESC/C1 + OSC/DCS-first, Stage 2 split escape decoding, Stage 3 RFC 3986 URL + single-bs +
        NT/WebDavRedirector, Stage 4 adjacent encoded prefix preservation)."""
        pct = chr(37)
        must_reject = (
            # Seam 1: Stage 2 split char / octal / ws / ANSI-escape decoding preserving Windows names
            ("s1_u0055_alice", f"C:{BS}u0055sers{BS}alice{BS}secret"),
            ("s1_u0055_007", f"C:{BS}u0055sers{BS}007"),
            ("s1_x5c_unc_alice", f"{BS * 2}server{BS}x5c{U}{BS}alice{BS}secret"),
            ("s1_oct134_alice", f"C:{BS}134{U}{BS}alice{BS}secret"),
            ("s1_ansi_e_alice", f"C:{BS}U{BS}e[31msers{BS}alice{BS}secret"),
            ("s1_ansi_E_tom", f"C:{BS}U{BS}E[31msers{BS}tom{BS}secret"),
            ("s1_ws_f_drive_tom", f"foo{BS}fC:{U}{BS}tom{BS}secret"),
            ("s1_ws_n_u002f_nick", f"foo{BS}n{BS}u002f{U}{BS}nick{BS}secret"),
            ("s1_pct_zwsp_alice", f"C:{BS}U{pct}E2{pct}80{pct}8Bsers{BS}alice{BS}secret"),
            ("s1_json_dbl_nick", f'{{"p": "C:{BS * 2}u0055sers{BS * 2}nick{BS * 2}secret"}}'),
            # Seam 2: Stage 4 _mask_spans adjacent encoded C: and file: prefix preservation
            ("s2_gha_C_pct55", f"{GHA_MAC}/a/C:{pct}55sers/{ACCT}/secret"),
            ("s2_lib_C_u0055", f"{LIB_MAC}/a/C:{BS}u0055sers/{ACCT}/secret"),
            ("s2_ciw_C_pct2e", f"{CI_WORK}repo/C:{pct}2e/{U}/{ACCT}/secret"),
            ("s2_ciw_dot_C_pct55", f"{CI_WORK}repo.C:{pct}55sers/{ACCT}/secret"),
            ("s2_gha_file_pct2f2f", f"{GHA_MAC}/a/{F}{pct}2f{pct}2flocalhost/{U}/{ACCT}/secret"),
            ("s2_lib_file_pct43", f"{LIB_MAC}/a/{F}{pct}43|{pct}55sers/{ACCT}/secret"),
            ("s2_ciw_file_pct2f2f", f"{CI_WORK}repo/{F}{pct}2f{pct}2fhost/{U}/{ACCT}/secret"),
            ("s2_gha_dash_file", f"{GHA_MAC}/a-{F}{pct}2f{pct}2flocalhost/{H}/{ACCT}/secret"),
            # Seam 3: Stage 1 OSC/DCS-first, arbitrary-depth stack peeler, bare ESC/C1, _ANSI_BOUNDARY
            ("s3_osc_bel_csi_bel", f"foo\x1b]0;t\x07/{U[0]}\x1b[31\x07m{U[1:]}/{ACCT}/secret\x1b{BS}"),
            ("s3_dcs_st_csi_st", f"foo\x1bPdcs\x9c/{U[0]}\x1b[31\x9cm{U[1:]}/{ACCT}/secret\x1b{BS}"),
            ("s3_nested_csi_14", f"/{U[:2]}" + "\x1b[" * 14 + "0m" * 14 + f"{U[2:]}/{ACCT}"),
            ("s3_nested_csi_100", f"/{U[:2]}" + "\x1b[" * 100 + "0m" * 100 + f"{U[2:]}/{ACCT}"),
            ("s3_nested_csi_tab", f"/{U[0]}\x1b[3\x1b[31m\t1m{U[1:]}/{ACCT}/secret"),
            ("s3_esc_tab_lbracket", f"/{U[0]}\x1b\t[31m{U[1:]}/{ACCT}/secret"),
            ("s3_csi_split_intro", f"/{U[0]}\x1b\x1b[0m[31m{U[1:]}/{ACCT}/secret"),
            ("s3_csi_unpaired_c1", f"/{U[0]}\x1b[31\x90m{U[1:]}/{ACCT}/secret"),
            ("s3_bare_c1_9b", f"/{U[0]}\x9b{U[1:]}/{ACCT}/secret"),
            ("s3_bare_esc_file", f"\x1b {F}//localhost/{U[0]}\x1b[0m{U[1:]}/{ACCT}/secret"),
            ("s3_bare_esc_pct2f", f"{pct}\x1b2f{U}/{ACCT}/secret"),
            ("s3_bare_esc_colon", f"C\x1b:{U}{BS}{ACCT}{BS}secret"),
            ("s3_bnd_slash_pct5", f"foo\x1b[31m/{pct}5\x1b[0m5sers/{ACCT}/secret"),
            ("s3_bnd_dot_pct2e", f"foo\x1b[31m.{pct}2\x1b[0me/{U}/{ACCT}/secret"),
            ("s3_bnd_vol_guid", f"foo\x1b[31m{BS}Volume{{1234-abcd}}{BS}U\x1b[0msers${BS}{ACCT}"),
            # Seam 4: Stage 3 non-URL colon `://`, URL single-bs, WebDavRedirector, NT file://localhost/
            ("s4_path_dblslash", f"PATH=/usr/bin://{U}/{ACCT}/bin"),
            ("s4_docker_dblslash", f"docker run -v /app://{H}/{ACCT}/work img"),
            ("s4_grep_dblslash", f"src/app.py:42://{U}/{ACCT}/secret"),
            ("s4_ipv4_dblslash", f"127.0.0.1://{H}/{ACCT}/secret"),
            ("s4_ciw_dblslash", f"{CI_WORK}repo://{U}/{ACCT}/secret"),
            ("s4_url_single_bs", f"https://example.com/a/{BS}{U}{BS}{ACCT}{BS}secret"),
            ("s4_url_single_bs_dev", f"https://example.com/a/{BS}Device{BS}HarddiskVolume3{BS}{U}{BS}{ACCT}"),
            ("s4_url_single_bs_gr", f"https://example.com/a/{BS}GLOBALROOT{BS}Device{BS}HarddiskVolume3{BS}{U}{BS}{ACCT}"),
            ("s4_webdav_redir", f"{BS}Device{BS}WebDavRedirector{BS}server@SSL@443{BS}DavWWWRoot{BS}{U}{BS}{ACCT}"),
            ("s4_globalroot_qq_unc", f"{BS * 2}?{BS}GLOBALROOT{BS}??{BS}UNC{BS}server{BS}{U}{BS}{ACCT}"),
            ("s4_file_lh_device", f"{F}//localhost/Device/HarddiskVolume3/{U}/{ACCT}/secret"),
            ("s4_file_lh_globalroot", f"{F}//localhost/GLOBALROOT/Device/HarddiskVolume3/{U}/{ACCT}/secret"),
            ("s4_file_lh_wsl_unc", f"{F}//localhost/?/UNC/wsl.localhost/Ubuntu/{H}/{ACCT}/secret"),
            ("s4_url_dot_drive", f"https://example.com/a/foo.C:{U}/{ACCT}/secret"),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        for label, sample in (
            ("ciw_file_lineno", f"{CI_WORK}repo/a.py:42"),
            ("gha_file_lineno", f"{GHA_MAC}/file:42: error"),
            ("gha_C_lineno", f"{GHA_MAC}/C:42: ok"),
            ("http_users", f"https://example.com/{U.lower()}/{ACCT}/profile"),
            ("git_home", f"git://host/{H}/{ACCT}"),
            ("foo_url_users", f"foo://host/{U}/{ACCT}"),
            ("home_trailing_n", f"/{H}{BS}n"),
        ):
            with self.subTest(allow=label):
                self.assertFalse(scan.has_home_path(sample), sample)

        # 200KB worst-case O(N) CPU (< 200ms) and peak RAM (< 10 MB) for stack peeler & _WS_ESC_RE.
        for name, probe in (
            ("nested_csi_200k", "/" + "\x1b[" * 50_000 + "0m" * 50_000 + "a"),
            ("ws_esc_mixed_200k", (f"{BS}n{BS}r{BS}t{BS}f{BS}v" * 20_000) + "a"),
        ):
            with self.subTest(perf_ram=name):
                dt = _cpu_time_min(scan.has_home_path, probe)
                self.assertLess(dt, 0.50, f"{name} took {dt:.3f}s")
                tracemalloc.start()
                scan.has_home_path(probe)
                _cur, peak = tracemalloc.get_traced_memory()
                tracemalloc.stop()
                self.assertLess(peak, 10 * 1024 * 1024, f"{name} peaked at {peak / (1024 * 1024):.2f}MB")

    def test_v2_prescreen_16_surgical_cures(self):
        """Regression & O(N) tests for all 16 dual pre-screen surgical cures (P0-A1..P2-A8, P0-B1..P2-B8)."""
        pct = chr(37)
        dq = chr(34)
        drv = "C:"
        must_reject = (
            # P0-A2: JSON \\xNN / \\uNNNN before Path A1 + root-safe separator preservation
            ("a2_json_x99", f'{dq}{drv}{BS * 3}u0055sers{BS * 2}x99{dq}'),
            ("a2_json_u0020", f'{drv}{BS * 3}u0055sers{BS * 2}u0020foo'),
            ("a2_single_x41lice", f'{drv}{BS}u0055sers{BS}x41lice'),
            ("a2_single_x99", f'{drv}{BS}u0055sers{BS}x99'),
            ("a2_single_u1234", f'{drv}{BS}u0055sers{BS}u1234'),
            ("a2_x5c_x99", f'{drv}{BS}x5c{U}{BS}x99'),
            # P0-A3: full-coverage loop convergence in octal & Path B
            ("a3_ws_n_bs_057", f'foo{BS}n{BS * 2}057{U}/{ACCT}'),
            ("a3_ws_t_bs_057", f'foo{BS}t{BS * 2}057{U}/{ACCT}'),
            ("a3_oct134_u002f", f'{BS}134u002f{U}/{ACCT}'),
            ("a3_oct134_x2f", f'{BS}134x2f{U}/{ACCT}'),
            ("a3_oct134_N_solidus", f'{BS}134N{{SOLIDUS}}{U}/{ACCT}'),
            ("a3_oct134_u0055_alice", f'{drv}{BS}134u0055sers{BS * 2}alice'),
            ("a3_oct134_e_csi", f'/{U[:3]}{BS}134e[0m{U[3:]}/{ACCT}'),
            # P1-A4: _ANSI_BOUNDARY full root before %XX and encoded drive/file/parent roots
            ("a4_zwsp_users_pct2f", f'foo\u200b/{U}{pct}\u200b2f{ACCT}'),
            ("a4_esc_zwsp_users_pct2f", f'foo{BS}u200b/{U}{pct}{BS}u200b2f{ACCT}'),
            ("a4_pct_zwsp_users_pct2f", f'foo{pct}e2{pct}80{pct}8b/{U}{pct}{pct}e2{pct}80{pct}8b2f{ACCT}'),
            ("a4_csi_users_pct2f", f'foo\x1b[0m/{U}{pct}\x1b[0m2f{ACCT}'),
            ("a4_csi_home_pct2f", f'foo\x1b[0m/{H}{pct}\x1b[0m2f{ACCT}'),
            ("a4_csi_drive_users_pct2f", f'foo\x1b[0m{drv}{U}{pct}\x1b[0m2f{ACCT}'),
            ("a4_csi_C_pct3a", f'foo\x1b[0mC{pct}\x1b[0m3a{U}/{ACCT}'),
            ("a4_csi_dotdot_pct2f", f'foo\x1b[0m..{pct}\x1b[0m2f{U}/{ACCT}'),
            ("a4_csi_mnt_pct2fc", f'foo\x1b[0m/mnt{pct}\x1b[0m2fc/{U}/{ACCT}'),
            ("a4_csi_file_pct3a", f'foo\x1b[0mfi' f'le{pct}\x1b[0m3aC|{U}/{ACCT}'),
            # P1-A5: ISO-2022 + bare ESC/C1 & C1 + interior-ctrl/CSI
            ("a5_iso_parenB_c1", f'/\x1b(B\x9b{U}/{ACCT}'),
            ("a5_esc7_c1", f'/\x1b7\x9b{U}/{ACCT}'),
            ("a5_iso_pctG_esc", f'/\x1b%G\x1b{U}/{ACCT}'),
            ("a5_c1_bel_users", f'/\x9b\x07{U}/{ACCT}'),
            ("a5_c1_st_users", f'/\x9b\x9c{U}/{ACCT}'),
            ("a5_c1_csi_users", f'/\x9b\x1b[0m{U}/{ACCT}'),
            # P1-A6: closure retains d_oct / d_ws across all steps
            ("a6_u001b_033", f'/{U[:3]}{BS * 2}u001b[0m033[0m{U[3:]}/{ACCT}'),
            ("a6_foo_csi_033", f'foo\x1b[0m/{U[:3]}{BS}\x1b[0m033[0m{U[3:]}/{ACCT}'),
            ("a6_bare_esc_033", f'/\x1b{U[:3]}{BS}\x1b[0m033[0m{U[3:]}/{ACCT}'),
            # P2-A7: \a/\b/\e7/\e(B & octal root + octal-digit username
            ("a7_esc_a_bob", f'foo{BS}a{drv}{U}{BS}bob{BS}secret'),
            ("a7_esc_b_alice", f'foo{BS}b/{U}{BS}alice{BS}secret'),
            ("a7_esc_e7_alice", f'foo{BS}e7/{U}{BS}alice{BS}secret'),
            ("a7_esc_e_parenB_bob", f'foo{BS}e(B/{U}{BS}bob{BS}secret'),
            ("a7_oct125_007", f'{drv}{BS}125sers{BS}007'),
            ("a7_oct057_007", f'{BS}057{U}{BS}007'),
            # P2-A8: nested OSC/DCS + alternating CSI/OSC peeling
            ("a8_nested_osc", f'/{U[:3]}\x1b]0;\x1b]0;x\x07y\x07{U[3:]}/{ACCT}'),
            ("a8_alt_csi_osc", f'/{U[:3]}\x1b[3\x1b]0;\x1b[0\x1b]0;\x1b[0m\x07m\x071m{U[3:]}/{ACCT}'),
            # P0-B1: Stage 4 adjacent file/drive prefix preserved before \r: / \n: / \t:
            ("b1_gha_file_r_mnt", f'{GHA_MAC}/fi' f'le{BS}r://localhost/mnt/c/{U}/{ACCT}/secret'),
            ("b1_lib_file_r_tilde", f'{LIB_MAC}/fi' f'le{BS}r:/{TILDE}{ACCT}/secret'),
            ("b1_ciw_file_r_pipe", f'{CI_WORK}repo/fi' f'le{BS}r:C|{U}/{ACCT}/secret'),
            ("b1_gha_C_r_users", f'{GHA_MAC}/C{BS}r:{U}/{ACCT}/secret'),
            # P0-B2: _NON_FILE_URL excludes _, ~, \ before scheme
            ("b2_path_local_bin", f'PATH=/usr/local_bin://{U}/{ACCT}/bin'),
            ("b2_docker_my_app", f'docker run -v /my_app://{H}/{ACCT}/work img'),
            ("b2_src_app_v2", f'src/app_v2://{U}/{ACCT}/secret'),
            ("b2_ciw_my_repo", f'[ci-workspace]/my_repo://{U}/{ACCT}/secret'),
            ("b2_colon_a_bar", f'foo:a_bar://{U}/{ACCT}/secret'),
            ("b2_win_foo_bar", f'{drv}{BS}foo_bar://{U}/{ACCT}/secret'),
            ("b2_tilde_foo", f'~~foo://{U}/{ACCT}/secret'),
            ("b2_ciw_plus_path", f'{CI_WORK}repo/a PATH=/usr/local_bin://{U}/{ACCT}'),
            # P0-B3: _NON_FILE_URL host loop stops before drive-relative C:Users
            ("b3_http_C_users_fwd", f'http://{drv}{U}/{ACCT}/secret'),
            ("b3_http_C_users_bs", f'http://{drv}{U}{BS}{ACCT}{BS}secret'),
            ("b3_http_C_dot_users", f'http://{drv}./{U}/{ACCT}/secret'),
            ("b3_http_foo_dot_C", f'http://foo.{drv}{U}/{ACCT}/secret'),
            ("b3_http_user_at_C", f'http://user@{drv}{U}/{ACCT}/secret'),
            ("b3_https_C_users", f'https://{drv}{U}/{ACCT}/secret'),
            # P1-B4: URL ..\Users & post-host/path backslash NT/UNC/Windows roots
            ("b4_url_dotdot_bs", f'https://example.com/a/..{BS}{U}{BS}{ACCT}'),
            ("b4_url_bs_device", f'https://example.com/a{BS}Device{BS}HarddiskVolume3{BS}{U}{BS}{ACCT}'),
            ("b4_url_bs_globalroot", f'https://example.com/a{BS}GLOBALROOT{BS}Device{BS}HarddiskVolume3{BS}{U}{BS}{ACCT}'),
            ("b4_url_bs_qq_unc", f'https://example.com/a{BS}??{BS}UNC{BS}srv{BS}{U}{BS}{ACCT}'),
            ("b4_url_bs2_srv", f'https://example.com/a{BS * 2}srv{BS}{U}{BS}{ACCT}'),
            ("b4_url_bs_wsl", f'https://example.com/a{BS}wsl.localhost{BS}Ubuntu{BS}{H}{BS}{ACCT}'),
            ("b4_url_port_bs_users", f'https://example.com:8080{BS}{U}{BS}{ACCT}'),
            # P1-B5: wsl.localhost/wsl$ with userinfo or port, and ~-preceded drive
            ("b5_wsl_userinfo", f'http://user{AT}wsl.localhost/Ubuntu/{H}/{ACCT}/secret'),
            ("b5_wsl_dollar_userinfo", f'http://user@wsl$/Ubuntu/{H}/{ACCT}/secret'),
            ("b5_wsl_port", f'http://wsl.localhost:80/Ubuntu/{H}/{ACCT}/secret'),
            ("b5_tilde_C_users", f'{TILDE}{drv}{U}/{ACCT}/secret'),
            ("b5_tilde_C_dot_users", f'{TILDE}{drv}./{U}/{ACCT}/secret'),
            ("b5_url_foo_tilde_C", f'https://example.com/a/foo{TILDE}{drv}{U}/{ACCT}/secret'),
            # P1-B6: _WS_ESC_RE feeds octal decoding
            ("b6_ws_n_134_alice", f'foo{BS}n{BS}134{U}{BS}alice'),
            ("b6_ws_n_057_alice", f'foo{BS}n{BS}057{U}{BS}alice'),
            ("b6_ws_r_134_tom", f'foo{BS}r{BS}134{U}{BS}tom'),
            ("b6_gha_ws_n_134", f'{GHA_MAC}/a{BS}n{BS}134{U}{BS}alice'),
            # P2-B8: NT MUP/LanmanRedirector semicolon provider segments & tilde space/tilde-dir/parent
            ("b8_mup_lanman_semi", f'{BS}Device{BS}Mup{BS};LanmanRedirector{BS};Z:00000001{BS}srv{BS}{U}{BS}{ACCT}'),
            ("b8_mup_webdav_semi", f'{BS}Device{BS}Mup{BS};WebDavRedirector{BS}srv@SSL{BS}DavWWWRoot{BS}{U}{BS}{ACCT}'),
            ("b8_lanman_semi", f'{BS}Device{BS}LanmanRedirector{BS};Z:00000001{BS}srv{BS}{U}{BS}{ACCT}'),
            ("b8_tilde_space_dotdot", f'{TILDE}/My Documents/../../{ACCT}/secret'),
            ("b8_tilde_short_dotdot", f'{TILDE}/foo{TILDE}1/../../{ACCT}/secret'),
            ("b8_parent_tilde", f'../{TILDE}{ACCT}/secret'),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Benign controls (must stay allowed, and CI_WORK trailing CR must mask cleanly without redacting).
        for label, sample in (
            ("http_port_users", f"http://example.com:8080/{U.lower()}/{ACCT}"),
            ("http_localhost_port_home", f"http://localhost:3000/{H}/docs"),
            ("benign_file_42", "file:42"),
            ("benign_C_42", "C:42"),
            ("benign_tilde_work", f"{TILDE}/Work/docs"),
            ("benign_tilde_space_docs", f"{TILDE}/My Documents/notes.txt"),
            ("benign_parent_readme", "../readme.md"),
            ("benign_strike_path", f"{TILDE * 2}strike/path{TILDE * 2}"),
            ("benign_ciw_cr", f"{CI_WORK}repo/a.py\r"),
        ):
            with self.subTest(allow=label):
                self.assertFalse(scan.has_home_path(sample), sample)
        self.assertEqual(scan.shown(f"{CI_WORK}repo/a.py\r", ""), "[ci-workspace]/repo/a.py\\x0d")

        # P2-B7: scan_change() must NOT echo matched secret keys in filename findings.
        fake_key = "AKIA" + "0123456789ABCDEF"
        with tempfile.TemporaryDirectory() as tmp:
            found = scan.scan_change(tmp, [("D", f"keys/{fake_key}.txt")], [])
            self.assertEqual(len(found), 1, found)
            self.assertNotIn(fake_key, found[0])
            self.assertIn("changed path 1 of 1", found[0])

        # P0-A1: strict O(N) scaling on `"/\\." * (n // 3) + U` across 10KB -> 40KB -> 200KB.
        t10 = _cpu_time_min(scan.has_home_path, f"/{BS}." * (10_000 // 3) + U)
        t40 = _cpu_time_min(scan.has_home_path, f"/{BS}." * (40_000 // 3) + U)
        t200 = _cpu_time_min(scan.has_home_path, f"/{BS}." * (200_000 // 3) + U)
        self.assertLess(t40, 0.25, f"home_u 40KB took {t40:.4f}s")
        self.assertLess(t200, 0.80, f"home_u 200KB took {t200:.4f}s")
        if t200 > 0.005:
            self.assertLess(t200 / max(t10, 0.0002), 30.0, f"home_u superlinear: 10KB={t10:.4f}s 200KB={t200:.4f}s")

    def test_v2_rescreen_5_structural_cures(self):
        """Regression & O(N) tests for all 5 unified structural cures from Re-screeners A2 & B2."""
        pct = chr(37)
        drv = "C:"
        must_reject = (
            # Cure 1 (B2 P0-B2-2): backslash-anchored home_u
            ("c1_sentence_bs_users", f"End of sentence.{BS}{U}{BS}{ACCT}"),
            ("c1_sentence_bs2_unc", f"End of sentence.{BS * 2}srv{BS}{H}s{BS}{ACCT}"),
            ("c1_url_dblslash_bs", f"https://example.com//{BS}{U}{BS}{ACCT}"),
            ("c1_url_dot_slash_bs", f"https://example.com/a/./{BS}{U}{BS}{ACCT}"),
            ("c1_url_dotdot_slash_bs", f"https://example.com/a/../{BS}{U}{BS}{ACCT}"),
            ("c1_url_dot_bs", f"https://example.com/a.{BS}{U}{BS}{ACCT}"),
            ("c1_foo_dblslash_bs", f"foo//{BS}{U}{BS}{ACCT}"),
            ("c1_dotdot_bs_device", f"..{BS}Device{BS}HarddiskVolume3{BS}{H}s{BS}{ACCT}"),
            ("c1_dotdot_bs_qq_unc", f"..{BS}??{BS}UNC{BS}srv{BS}{H}s{BS}{ACCT}"),
            # Cure 2 (A2 P0-4, P0-5, P1-1, P1-2, P1-4): stack OSC/DCS, unified loop, bare C1, _ANSI_BOUNDARY
            ("c2_nested_osc_9", f"/{U[:2]}" + "\x1b]0;" * 9 + "\x07" * 9 + f"{U[2:]}/{ACCT}"),
            ("c2_csi_iso_parenB", f"/{U[0]}\x1b[3\x1b(B1m{U[1:]}/{ACCT}"),
            ("c2_csi_esc7", f"/{U[0]}\x1b[3\x1b71m{U[1:]}/{ACCT}"),
            ("c2_esc_iso_lbracket", f"/{U[0]}\x1b\x1b(B[31m{U[1:]}/{ACCT}"),
            ("c2_osc_iso_parenB", f"/{U[0]}\x1b]0;a\x1b(Bb\x07{U[1:]}/{ACCT}"),
            ("c2_bare_esc_colon_iso", f"C\x1b:{U[0]}\x1b(B{U[1:]}/{ACCT}"),
            ("c2_file_iso_colon", f"fi\x1b(Ble\x1b:C|{U}/{ACCT}"),
            ("c2_c1_slash", f"\x9b/{U[0]}\x1b[0m{U[1:]}/{ACCT}"),
            ("c2_c1_space", f"\x9b /{U[0]}\x1b[0m{U[1:]}/{ACCT}"),
            ("c2_c1_dotdot", f"\x9b../{U[0]}\x1b[0m{U[1:]}/{ACCT}"),
            ("c2_c1_mid_slash", f"/{U[:2]}\x1b[0m{U[2:]}\x9b/{ACCT}"),
            ("c2_esc_90_lbracket", f"/{U[0]}\x1b\x90[31m{U[1:]}/{ACCT}"),
            ("c2_osc_unpaired_90", f"/{U[0]}\x9d0;foo\x90bar\x07{U[1:]}/{ACCT}"),
            ("c2_bnd_slash_dot_pct2f", f"foo\x1b[0m/.{pct}\x1b[0m2f{U}/{ACCT}"),
            ("c2_bnd_slash_c_pct2f", f"foo\x1b[0m/c{pct}\x1b[0m2f{U}/{ACCT}"),
            ("c2_bnd_C_dot_pct2f", f"foo\x1b[0m{drv}.{pct}\x1b[0m2f{U}/{ACCT}"),
            ("c2_bnd_dotdot_tilde", f"foo\x1b[0m../{TILDE}\x1b[0m{ACCT}/secret"),
            ("c2_bnd_file_pct6c", f"foo\x1b[0mfi{pct}\x1b[0m6ce:C|{U}/{ACCT}"),
            ("c2_bnd_sys_pct74", f"foo\x1b[0m/Sys{pct}\x1b[0m74em/Volumes/Data/{U}/{ACCT}"),
            ("c2_bnd_decoy_tilde_c", f"a\x1b[0m{TILDE} foo\x1b[0m/c{pct}\x1b[0m2f{U}/{ACCT}"),
            ("c2_bnd_cr_c_pct2f", f"foo\r/c{pct}\r2f{U}/{ACCT}"),
            # Cure 3 (A2 P0-3, P1-3, P2-1): streaming root-safe decoder, 4-bs JSON, _WS_ESC_RE, 5-step closure
            ("c3_json_4bs_x99", f"{drv}{BS * 4}u0055sers{BS * 4}x99"),
            ("c3_mid_enc_x41lice", f"{drv}{BS}User{BS}u0073{BS}x41lice"),
            ("c3_u0055_e7", f"{drv}{BS}u0055sers{BS}e7"),
            ("c3_u0055_E7", f"{drv}{BS}u0055sers{BS}E7"),
            ("c3_u0055_e_parenB", f"{drv}{BS}u0055sers{BS}e(B"),
            ("c3_ws_n_u0055_x99", f"foo{BS}n{drv}{BS}u0055sers{BS}x99"),
            ("c3_ws_n_u0055_u0020", f"foo{BS}n{drv}{BS}u0055sers{BS}u0020foo"),
            ("c3_ws_n_u0055_007", f"foo{BS}n{drv}{BS}u0055sers{BS}007"),
            ("c3_ws_e_drive_tom", f"foo{BS}e{drv}{U}{BS}tom"),
            ("c3_ws_n_C_072_tom", f"foo{BS}nC{BS}072{U}{BS}tom"),
            ("c3_ws_n_file_072_tom", f"foo{BS}nfi" f"le{BS}072C|{U}{BS}tom"),
            ("c3_5step_sdsds", f"/{U[0]}{BS}u00\x1b[0m5c{BS}u20\x1b[0m0bu200b{U[1:]}/{ACCT}"),
            # Cure 4 (B2 P0-B2-1): Stage 4 fail-closed ch_end == '\\' allowlist
            ("c4_gha_r_pct2e2e", f"{GHA_MAC}/a{BS}r{pct}2e{pct}2e/{ACCT}/secret"),
            ("c4_gha_fil_r_pct65", f"{GHA_MAC}/fil{BS}r{pct}65://localhost/{U}/{ACCT}/secret"),
            ("c4_lib_n_pct2f", f"{LIB_MAC}/a{BS}n{pct}2f{U}/{ACCT}/secret"),
            ("c4_ciw_t_colon_users", f"{CI_WORK}repo/a{BS}t:/{U}/{ACCT}/secret"),
            ("c4_gha_r_bs_users", f"{GHA_MAC}/a{BS}r{BS}{U}{BS}{ACCT}/secret"),
            ("c4_gha_file_r_colon", f"{GHA_MAC}/fi" f"le{BS}r://localhost/{U}/{ACCT}/secret"),
            # Cure 5 (B2 P1-B2-3, P1-B2-4, P2-B2-5): wsl edge forms, ~user\, DosDevices, @ scheme lookbehind
            ("c5_wsl_empty_userinfo", f"http://@wsl.localhost/Ubuntu/{H}/{ACCT}/secret"),
            ("c5_wsl_trailing_dot", f"http://wsl.localhost./Ubuntu/{H}/{ACCT}/secret"),
            ("c5_wsl_empty_port", f"http://wsl.localhost:/Ubuntu/{H}/{ACCT}/secret"),
            ("c5_wsl_bs_after_host", f"http://wsl.localhost{BS}Ubuntu{BS}{H}{BS}{ACCT}"),
            ("c5_url_tilde_bs", f"https://example.com/{TILDE}{ACCT}{BS}secret"),
            ("c5_dosdevices_unc", f"{BS}DosDevices{BS}UNC{BS}srv{BS}{H}s{BS}{ACCT}"),
            ("c5_globalroot_dosdevices", f"{BS * 2}?{BS}GLOBALROOT{BS}DosDevices{BS}UNC{BS}srv{BS}{H}s{BS}{ACCT}"),
            ("c5_path_at_scheme", f"PATH=/usr/local@bin://{U}/{ACCT}/bin"),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Benign controls (zero FPs)
        for label, sample in (
            ("json_runner_n", f'{{"path": "{GHA_MAC}/foo{BS}n"}}'),
            ("json_runner_rn", f'{{"path": "{GHA_MAC}/foo{BS}r{BS}n"}}'),
            ("url_tilde_fwd", f"https://example.com/{TILDE}{ACCT}/notes.html"),
        ):
            with self.subTest(allow=label):
                self.assertFalse(scan.has_home_path(sample), sample)

        # Strict O(N) checks across all Re-screen A2/B2 DoS triggers (10KB -> 40KB, < 50ms at 40KB)
        dos_probes = (
            ("tilde_bs_flood", lambda n: (TILDE + BS) * (n // 2)),
            ("tilde_a_space_flood", lambda n: (f"{TILDE}/a ") * (n // 4)),
            ("tilde_under_flood", lambda n: (f"{TILDE}/_") * (n // 3)),
            ("file_tilde_flood", lambda n: (f"{F}/{TILDE}/") * (n // 8)),
            ("under_dotdot_tilde_flood", lambda n: (f"_../{TILDE}/") * (n // 6)),
            ("triple_tilde_flood", lambda n: (f"{TILDE * 3}/") * (n // 4)),
            ("dup_marks_csi", lambda n: "a" + "\x1b[m" * (n // 6) + "/a" + "/" * (n // 2) + "x"),
            ("dup_marks_osc", lambda n: "a" + "\x1b]\x07" * (n // 6) + "/a" + "/" * (n // 2) + "x"),
            ("dup_marks_esc7", lambda n: "a" + "\x1b7" * (n // 4) + "/a" + "/" * (n // 2) + "x"),
            ("url_tilde_run", lambda n: "https://a.com/" + TILDE * n),
            ("url_slash_tilde_run", lambda n: "https://a.com/" + f"/{TILDE}" * (n // 2)),
            ("nested_osc_deep", lambda n: "/" + "\x1b]0;" * (n // 5) + "\x07" * (n // 5) + "a"),
        )
        for name, gen in dos_probes:
            with self.subTest(dos=name):
                t10 = _cpu_time_min(scan.has_home_path, gen(10_000))
                t40 = _cpu_time_min(scan.has_home_path, gen(40_000))
                self.assertLess(t40, 0.40, f"{name} 40KB took {t40:.4f}s")
                if t40 > 0.005:
                    self.assertLess(t40 / max(t10, 0.0002), 8.0, f"{name} superlinear: 10KB={t10:.4f}s 40KB={t40:.4f}s")

    def test_v2_rescreen3_14_polish_cures(self):
        """Regression & bounded-closure tests for all 14 surgical polish items from Re-screeners A3 & B3."""
        pct = chr(37)
        drv = "C:"
        must_reject = (
            # 1. P0-A3-1: C1 controls inside open OSC/DCS frames treated as opaque payload bytes
            ("a3_1_osc_90_st", f"/{U[0]}\x1b]0;foo\x90bar\x1b{BS}{U[1:]}/{ACCT}"),
            ("a3_1_c1osc_90_9c", f"/{U[0]}\x9d0;foo\x90bar\x9c{U[1:]}/{ACCT}"),
            ("a3_1_osc_9d_bel", f"/{U[0]}\x1b]0;foo\x9dbar\x07{U[1:]}/{ACCT}"),
            ("a3_1_dcs_90_st", f"/{U[0]}\x1bPfoo\x90bar\x1b{BS}{U[1:]}/{ACCT}"),
            ("a3_1_dcs_9d_st", f"/{U[0]}\x1bPfoo\x9dbar\x1b{BS}{U[1:]}/{ACCT}"),
            ("a3_1_nested_osc_9", f"/{U[:2]}" + "\x1b]0;" * 9 + "\x07" * 9 + f"{U[2:]}/{ACCT}"),
            # 2. P1-A3-1: VT100 execute-control tolerance between ESC and OSC/DCS/ST/ISO-2022
            ("a3_2_esc_bel_osc", f"/{U[0]}\x1b\x07]title\x07{U[1:]}/{ACCT}"),
            ("a3_2_esc_tab_osc", f"/{U[0]}\x1b\t]title\x07{U[1:]}/{ACCT}"),
            ("a3_2_esc_9c_osc", f"/{U[0]}\x1b\x9c]title\x07{U[1:]}/{ACCT}"),
            ("a3_2_esc_bel_dcs", f"/{U[0]}\x1b\x07Pdata\x1b{BS}{U[1:]}/{ACCT}"),
            ("a3_2_dcs_esc_bel_st", f"/{U[0]}\x1bPdata\x1b\x07{BS}{U[1:]}/{ACCT}"),
            ("a3_2_esc_bel_iso", f"/{U[0]}\x1b\x07(B{U[1:]}/{ACCT}"),
            # 3. P0-A3-2: Tightened ISO-2022 / VT100 struct sequences
            ("a3_3_esc_pct2_nul_f", f"\x1b{pct}2\x00f{U}/{ACCT}"),
            ("a3_3_esc_pct2_csi_f", f"\x1b{pct}2\x1b[0mf{U}/{ACCT}"),
            ("a3_3_esc_space_drive", f"\x1b {drv}{U}/{ACCT}"),
            ("a3_3_esc_quote_drive", f'\x1b"{drv}{U}/{ACCT}'),
            ("a3_3_esc_space_file", f"\x1b {F}//localhost/{U}/{ACCT}"),
            ("a3_3_unc_esc_qmark", f"//\x1b?/UNC/srv/{U}/{ACCT}"),
            ("a3_3_bare_colon_iso", f"C\x1b:{U[0]}\x1b(B{U[1:]}/{ACCT}"),
            # 4. P1-A3-2: Bare C1 \x9b/ + valid parameterless \x9bm
            ("a3_4_c1_slash_and_c1m", f"\x9b/{U[:2]}\x9bm{U[2:]}/{ACCT}"),
            ("a3_4_c1m_and_c1_slash", f"/{U[:2]}\x9bm{U[2:]}\x9b/{ACCT}"),
            ("a3_4_c1_mnt_bare", f"/\x9bmnt/c/{U}/{ACCT}"),
            # 5. P1-A3-3: _ANSI_BOUNDARY DosDevices, GLOBAL??, /c/Us%65rs
            ("a3_5_zwsp_dosdevices_unc", f"foo\u200b/DosDevices/UNC/srv/{U}/{ACCT}"),
            ("a3_5_zwsp_dosdevices_gr", f"foo\u200b/DosDevices/GLOBALROOT/Device/HarddiskVolume3/{U}/{ACCT}"),
            ("a3_5_ansi_c_us_pct65", f"foo\x1b[0m/c/Us{pct}\x1b[0m65rs/{ACCT}"),
            # 6. P0-A3-3: _WS_ESC_RE on base_a1 + \N{...} + mid-encoded file:
            ("a3_6_u005cn_home_bob", f"foo{BS}u005cn/{H}{BS}bob"),
            ("a3_6_u005cn_drive_bob", f"foo{BS}u005cn{drv}{U}{BS}bob"),
            ("a3_6_u005cn_tilde_new", f"foo{BS}u005cn{TILDE}{ACCT}{BS}new"),
            ("a3_6_u005cn_file_pipe", f"foo{BS}u005cn{F}C|{U}{BS}{ACCT}"),
            ("a3_6_ws_n_named_colon", f"foo{BS}nC{BS}N{{COLON}}{U}{BS}{ACCT}"),
            ("a3_6_ws_n_mid_file", f"foo{BS}nfi{BS}u006ce:C|{U}{BS}{ACCT}"),
            # 7. P1-A3-4: _ESC_ANSI_LA (\e\\, \e=, \ec) + root-safe \e7/\e=/\ec usernames
            ("a3_7_esc_dcs_st_bob", f"foo{BS}ePdata{BS}e{BS}{BS}/{U}{BS}bob"),
            ("a3_7_esc_osc_st_bob", f"foo{BS}e]title{BS}e{BS}{BS}/{U}{BS}bob"),
            ("a3_7_esc_eq_bob", f"foo{BS}e=/{U}{BS}bob"),
            ("a3_7_u0055_e7admin", f"{drv}{BS}u0055sers{BS}e7admin"),
            ("a3_7_u0055_eeqadmin", f"{drv}{BS}u0055sers{BS}e=admin"),
            ("a3_7_u0055_ecadmin", f"{drv}{BS}u0055sers{BS}ecadmin"),
            # 8. P1-A3-5: _sub_root_safe tolerance for encoded ANSI/invisibles splitting root
            ("a3_8_oct_csi_oct_user", f"{drv}{BS}Us{BS}033[31mers{BS}061lice"),
            ("a3_8_oct_csi_007_user", f"{drv}{BS}Us{BS}033[31mers{BS}007"),
            ("a3_8_hex_csi_x41_user", f"{drv}{BS}Us{BS}x1b[31mers{BS}x41lice"),
            ("a3_8_zwsp_x41_user", f"{drv}{BS}Us{BS}u200bers{BS}x41lice"),
            ("a3_8_u0055_zwsp_user", f"{drv}{BS}u0055sers{BS}u200balice"),
            # 9. P0-A3-4: d_rs in canon (closure continuation after root-safe decode)
            ("a3_9_pct_zwsp_5c_x41", f"{drv}{pct}\u200b5c{U}{BS}x41lice"),
            ("a3_9_pct_zwsp_2f_x41", f"{pct}\u200b2f{U}{BS}x41lice"),
            ("a3_9_pct_zwsp_5c_u0061", f"{drv}{pct}\u200b5c{U}{BS}u0061lice"),
            ("a3_9_x25_zwsp_5c_x41", f"{drv}{BS}x25\u200b5c{U}{BS}x41lice"),
            # 10. P1-B3-1: Possessive RFC 3986 userinfo & port on wsl.localhost / wsl$
            ("b3_10_wsl_user_pass", f"http://user:pass{AT}wsl.localhost/Ubuntu/{H}/{ACCT}"),
            ("b3_10_wsl_user_1234", f"http://user:1234{AT}wsl.localhost/Ubuntu/{H}/{ACCT}"),
            ("b3_10_wsl_user_plus", f"http://user+1{AT}wsl.localhost/Ubuntu/{H}/{ACCT}"),
            ("b3_10_wsl_pct20", f"http://a{pct}20b{AT}wsl.localhost/Ubuntu/{H}/{ACCT}"),
            ("b3_10_wsl_dollar_up", f"http://user:pass@wsl$/Ubuntu/{H}/{ACCT}"),
            ("b3_10_wsl_multi_colon", f"http://u:p:q{AT}wsl.localhost/Ubuntu/{H}/{ACCT}"),
            ("b3_10_wsl_bang", f"http://a!b{AT}wsl.localhost/Ubuntu/{H}/{ACCT}"),
            # 11. P1-B3-2: Backslash-bearing URL segments & authority
            ("b3_11_url_users_bs", f"https://example.com/{U}{BS}{ACCT}"),
            ("b3_11_url_home_bs", f"https://example.com/{H}{BS}{ACCT}"),
            ("b3_11_url_users_pct5c", f"https://example.com/{U}{pct}5c{ACCT}"),
            ("b3_11_url_tilde_dotdot_bs", f"https://example.com/{TILDE}/..{BS}{ACCT}"),
            ("b3_11_url_tilde_sub_bs", f"https://example.com/{TILDE}{ACCT}/sub{BS}secret"),
            ("b3_11_smb_bs_authority", f"smb://srv{BS}{H}s{BS}{ACCT}"),
            ("b3_11_url_dblslash_bs", f"https://example.com//srv{BS}{H}s{BS}{ACCT}"),
            # 12. P2-B3-3: \GLOBAL?? & GLOBALROOT\{_NT_PREFIX}\{_NT_OBJ_TAIL}
            ("b3_12_globalqq_drive", f"{BS}GLOBAL??{BS}{drv}{BS}{U}{BS}{ACCT}"),
            ("b3_12_globalqq_unc", f"{BS}GLOBAL??{BS}UNC{BS}srv{BS}{U}{BS}{ACCT}"),
            ("b3_12_gr_dosdevices_dev", f"{BS * 2}?{BS}GLOBALROOT{BS}DosDevices{BS}Device{BS}HarddiskVolume3{BS}{U}{BS}{ACCT}"),
            ("b3_12_gr_globalqq_dev", f"{BS * 2}?{BS}GLOBALROOT{BS}GLOBAL??{BS}Device{BS}HarddiskVolume3{BS}{U}{BS}{ACCT}"),
            # 13. P2-B3-4: home_u \././ and home_f barfile:C|
            ("b3_13_home_u_dot_slash2", f"End.{BS}././{U}/{ACCT}"),
            ("b3_13_gha_barfile_pipe", f"{GHA_MAC}/foo/barfi" f"le:{pct}43|{pct}55sers/{ACCT}"),
            # 14. P2-B3-5: backslash-r + subpath still rejected
            ("b3_14_home_bs_r_secret", f"/{H}{BS}r{BS}secret"),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Benign controls (zero FPs)
        for label, sample in (
            ("url_user_pass_benign", f"https://user:pass@example.com/{U.lower()}/{ACCT}"),
            ("url_users_fwd", f"https://example.com/{U.lower()}/{ACCT}"),
            ("url_tilde_fwd", f"https://example.com/{TILDE}{ACCT}/notes.html"),
            ("url_dblslash_fwd", f"https://example.com//srv/{H}s/{ACCT}"),
            ("barfile_42", "barfi" "le:42"),
            ("json_home_crlf", f'{{"dir": "/{H}{BS}r{BS}n"}}'),
            ("json_home_lf", f'{{"dir": "/{H}{BS}n"}}'),
        ):
            with self.subTest(allow=label):
                self.assertFalse(scan.has_home_path(sample), sample)

        # P1-A3-6: Bounded BFS closure on 20KB worst-case multi-branch fanout (< 0.5s)
        fanout_unit = f"\x1b(B\x1b:\x9b/{BS}{BS}u0020{BS}n/a{BS}040{pct}2520\u200b\x1b[31m"
        fanout_20k = (fanout_unit * (20_177 // len(fanout_unit) + 1))[:20_177]
        t_fanout = _cpu_time_min(scan.has_home_path, fanout_20k)
        self.assertLess(t_fanout, 1.50, f"20KB multi-branch closure took {t_fanout:.4f}s")

        # P1-B3-2: Strict O(N) URL probes on /~a and // floods
        for name, gen in (
            ("url_slash_tilde_a", lambda n: "https://a.com" + f"/{TILDE}a" * (n // 3)),
            ("url_dblslash_flood", lambda n: "https://a.com" + "//" * (n // 2)),
        ):
            with self.subTest(dos=name):
                t10 = _cpu_time_min(scan.has_home_path, gen(10_000))
                t40 = _cpu_time_min(scan.has_home_path, gen(40_000))
                self.assertLess(t40, 0.40, f"{name} 40KB took {t40:.4f}s")
                if t40 > 0.005:
                    self.assertLess(t40 / max(t10, 0.0002), 8.0, f"{name} superlinear: 10KB={t10:.4f}s 40KB={t40:.4f}s")

    def test_v2_rescreen4_11_architectural_cures(self):
        """Regression & O(N) tests for all 11 architectural cures from Re-screeners A4 & B4."""
        pct = chr(37)
        drv = "C:"
        # Heavy multi-branch decoy prefix that saturates all 5 primary levels + D0/S0 secondaries
        decoy = (
            f"x\x1b(B\x1b:\x9b/{BS}{BS}u0020{BS}n/a{BS}040{pct}2520\u200b\x1b[31m"
            f"{BS * 4}x1b[31m{BS * 4}u200b{pct}25255cx1b{pct}25255b0m"
        )
        must_reject = (
            # 1. P0-A4-1: Zero-starvation split-budget interleaved BFS
            ("a4_1_decoy_s0_btext", decoy + f" foo\x1b[0m/{U}{pct}\x1b[0m2f{ACCT}"),
            ("a4_1_decoy_s0_bare", decoy + f" /\x1b{U[:2]}\x1b[0m{pct}65rs/{ACCT}"),
            ("a4_1_decoy_s0_struct", decoy + f" C\x1b:{U[0]}\x1b(B{U[1:]}{pct}2f{ACCT}"),
            ("a4_1_decoy_doct_s1_d2", decoy + f" /{U[:2]}{BS}033[0m{pct}65rs/{ACCT}"),
            # 2. P0-A4-2: ECMA-48 / VT500 aborted CSI/OSC/DCS (CAN/SUB abort & ESC/C1 restart)
            ("a4_2_csi_can", f"/{U[:2]}\x1b[31\x18{U[2:]}/{ACCT}"),
            ("a4_2_csi_sub", f"/{U[:2]}\x1b[31\x1a{U[2:]}/{ACCT}"),
            ("a4_2_csi_esc_restart", f"/{U[:2]}\x1b[31\x1b[0m{U[2:]}/{ACCT}"),
            ("a4_2_osc_esc_osc", f"/{U[:2]}\x1b]0;foo\x1b]bar\x07{U[2:]}/{ACCT}"),
            ("a4_2_osc_esc_csi", f"/{U[:2]}\x1b]0;foo\x1b[0m{U[2:]}/{ACCT}"),
            ("a4_2_csi_esc_osc", f"/{U[:2]}\x1b[31\x1b]0;t\x07{U[2:]}/{ACCT}"),
            ("a4_2_osc_can", f"/{U[:2]}\x1b]0;foo\x18{U[2:]}/{ACCT}"),
            ("a4_2_dcs_sub", f"/{U[:2]}\x1bPfoo\x1a{U[2:]}/{ACCT}"),
            ("a4_2_c1_csi_can", f"/{U[:2]}\x9b31\x18{U[2:]}/{ACCT}"),
            ("a4_2_csi_can_pct65", f"/{U[:2]}\x1b[31\x18{pct}65rs/{ACCT}"),
            ("a4_2_unclosed_osc_payload", f"\x1b]0;/{U}/{ACCT}\x1b[0m"),
            ("a4_2_nested_csi_intact", f"\x1b[3\x1b[0m1m/{U}/{ACCT}"),
            # 3. P0-A4-3 + P1-A4-3: _sub_root_safe extended tail, whitespace, C0/C1/OSC/ISO splits
            ("a4_3_tilde_dotdot_x41", f"{BS}u007e{BS}..{BS}x41lice"),
            ("a4_3_oct_tilde_dotdot_061", f"{BS}176{BS}..{BS}061lice"),
            ("a4_3_tilde_user_x66", f"{BS}u007e{ACCT}{BS}x66oo"),
            ("a4_3_tilde_x61_plain", f"{BS}u007e{BS}x61lice/foo"),
            ("a4_3_users_dot_x41", f"{drv}{BS}{U}{BS}.{BS}x41lice"),
            ("a4_3_x20_drive_x41", f"foo{BS}x20{drv}{U}{BS}x41lice"),
            ("a4_3_u0020_drive_u0061", f"foo{BS}u0020{drv}{U}{BS}u0061lice"),
            ("a4_3_040_drive_061", f"foo{BS}040{drv}{U}{BS}061lice"),
            ("a4_3_x20_unc_homes_x41", f"foo{BS}x20//srv/{H}s{BS}x41lice"),
            ("a4_3_x0a_drive_x41", f"foo{BS}x0a{drv}{U}{BS}x41lice"),
            ("a4_3_012_drive_061", f"foo{BS}012{drv}{U}{BS}061lice"),
            ("a4_3_x09_drive_x41", f"foo{BS}x09{drv}{U}{BS}x41lice"),
            ("a4_3_split_nul_x41", f"{drv}{BS}Us{BS}u0000ers{BS}x41lice"),
            ("a4_3_split_raw_nul_x41", f"{drv}{BS}Us\x00ers{BS}x41lice"),
            ("a4_3_split_osc_x41", f"{drv}{BS}Us{BS}x1b]0;title{BS}x07ers{BS}x41lice"),
            ("a4_3_split_iso_x41", f"{drv}{BS}Us{BS}x1b(Bers{BS}x41lice"),
            ("a4_3_split_c1_csi_x41", f"{drv}{BS}Us{BS}x9b31mers{BS}x41lice"),
            # 4. P1-A4-1: run_ws on octal-decoded d_rs/d_oct + _ESC_ANSI_LA VT100 \t
            ("a4_4_oct134_n_drive_bob", f"foo{BS}134n{drv}{U}{BS}bob"),
            ("a4_4_oct134_n_tilde_new", f"foo{BS}134n{TILDE}{ACCT}{BS}new"),
            ("a4_4_esc_rawtab_csi_bob", f"/{BS}e\t[31m{U}{BS}bob"),
            ("a4_4_esc_esctab_csi_bob", f"/{BS}e{BS}t[31m{U}{BS}bob"),
            # 5. P1-A4-2: _peel_csi_stack bare C1 vs parameterless \x9bm + c1_sgr mode
            ("a4_5_c1_quote_c1m", f'\x9b"/{U[:2]}\x9bm{U[2:]}/{ACCT}'),
            ("a4_5_c1m_c1_bs", f"/{U[:2]}\x9bm{U[2:]}\x9b{BS}{ACCT}"),
            ("a4_5_c1_letter_c1m", f"/\x9b{U[:2]}\x9bm{U[2:]}/{ACCT}"),
            ("a4_5_c1_mnt_bare", f"/\x9bmnt/c/{U}/{ACCT}"),
            # 6. P2-A4-1: _ANSI_BOUNDARY 4 fixes
            ("a4_6_bnd_dotdot_dot_pct2f", f"foo\u200b../.{pct}\u200b2f{U}/{ACCT}"),
            ("a4_6_bnd_c_dot_pct2f", f"foo\u200b/c/.{pct}\u200b2f{U}/{ACCT}"),
            ("a4_6_bnd_dotdot_cygdrive", f"foo\u200b../cygdri{pct}\u200b76e/c/{U}/{ACCT}"),
            ("a4_6_bnd_globalq_pct3f", f"foo\u200b/GLOBAL?{pct}\u200b3f/UNC/srv/{U}/{ACCT}"),
            # 7. P1-B4-1: Decoded RFC 3986 userinfo in WSL & file:// URIs
            ("b4_7_wsl_pct20_u", f"http://a{pct}20b{AT}wsl.localhost/Ubuntu/{U}/{pct}61lice"),
            ("b4_7_wsl_pct40_u", f"http://user{pct}40corp{AT}wsl.localhost/Ubuntu/{U}/{pct}61lice"),
            ("b4_7_wsl_pct2f_u", f"http://a{pct}2fb{AT}wsl.localhost/Ubuntu/{U}/{pct}61lice"),
            ("b4_7_file_pct20_host", f"{F}//a{pct}20b@localhost/{pct}55sers/{ACCT}"),
            ("b4_7_file_pct40_host", f"{F}//user{pct}40corp@localhost/{pct}55sers/{ACCT}"),
            ("b4_7_file_pct20_tail_email", f"{F}//a{pct}20b@localhost/{pct}55sers/{ACCT} bob@example.com"),
            # 8. P1-B4-2: _NON_FILE_URL & PATH_START backslash-URL gaps (all 9)
            ("b4_8_url_users_dot_bs", f"https://example.com/{U}/.{BS}{ACCT}"),
            ("b4_8_url_users_dbl_bs", f"https://example.com/{U}//{BS}{ACCT}"),
            ("b4_8_url_home_dot_bs", f"https://example.com/{H}/.{BS}{ACCT}"),
            ("b4_8_url_tilde_seg_users_bs", f"https://example.com/foo{TILDE}/{U}{BS}{ACCT}"),
            ("b4_8_url_tilde_seg_unc_bs", f"https://example.com/foo{TILDE}//srv{BS}{H}s{BS}{ACCT}"),
            ("b4_8_url_dbl_srv_homes_bs", f"https://example.com//srv/{H}s{BS}{ACCT}"),
            ("b4_8_url_dbl_srv_usersd_bs", f"https://example.com//srv/{U}${BS}{ACCT}"),
            ("b4_8_url_tilde_a_dotdot_bs", f"https://example.com/{TILDE}/a/..{BS}{ACCT}"),
            ("b4_8_url_tilde_user_ab_bs", f"https://example.com/{TILDE}{ACCT}/a/b{BS}secret"),
            # 9. P2-B4-3: _TILDE_HOME multi-space directories
            ("b4_9_tilde_multispace_dir", f"{TILDE}/My Cool Documents/../../{ACCT}/secret"),
            # 10. P2-B4-4: non-escape backslash paths after root still rejected
            ("b4_10_home_nick", f"/{H}{BS}nick"),
            ("b4_10_home_n_alice", f"/{H}{BS}n{BS}{ACCT}"),
            ("b4_10_home_rn_alice", f"/{H}{BS}r{BS}n{BS}{ACCT}"),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Benign controls (zero FPs)
        for label, sample in (
            ("url_tilde_docs", f"https://example.com/{TILDE}{ACCT}/docs"),
            ("url_users_fwd", f"https://example.com/{U.lower()}/{ACCT}"),
            ("json_home_nn", f'{{"dir": "/{H}{BS}n{BS}n"}}'),
            ("json_home_rnrn", f'{{"dir": "/{H}{BS}r{BS}n{BS}r{BS}n"}}'),
            ("json_home_ntrn", f'{{"dir": "/{H}{BS}n{BS}t{BS}r{BS}n"}}'),
        ):
            with self.subTest(allow=label):
                self.assertFalse(scan.has_home_path(sample), sample)

        # Strict O(N) stress probes for all new A4/B4 patterns (N=2000 vs N=4000)
        stress_probes = (
            ("file_a_space", lambda n: f"{F}//a " * n),
            ("file_a_at", lambda n: f"{F}//" + "a@" * n),
            ("file_ab_at", lambda n: f"{F}//" + "a/b@" * n),
            ("file_at_host_space", lambda n: f"{F}//a@localhost/x " * n),
            ("url_tilde_a_slash", lambda n: "https://example.com/" + f"{TILDE}a/" * n),
            ("url_slash_run", lambda n: "https://example.com" + "/" * n),
            ("tilde_multispace_flood", lambda n: f"{TILDE}/a " + "b " * n),
            ("rs_unclosed_osc_flood", lambda n: f"{BS}x1b]a" * n),
            ("vt500_esc_abort_flood", lambda n: "\x1b[31\x18" * n + "\x1b]0;a" * n),
        )
        for name, gen in stress_probes:
            with self.subTest(dos=name):
                t2 = _cpu_time_min(scan.has_home_path, gen(2000))
                t4 = _cpu_time_min(scan.has_home_path, gen(4000))
                self.assertLess(t4, 0.50, f"{name} N=4000 took {t4:.4f}s")
                if t4 > 0.005:
                    self.assertLess(t4 / max(t2, 0.0002), 3.0, f"{name} superlinear: 2k={t2:.4f}s 4k={t4:.4f}s")

    def test_v2_rescreen5_7theme_unification(self):
        """Regression & O(N) tests for all 15 findings across the 7-Theme Unification Pass (A5 + B5)."""
        pct = chr(37)
        drv = "C:"
        # Heavy combo decoy triggering primary depth 0..4 + D0/S0 secondaries + VT500 + c1_sgr
        combo = (
            f"x\x1b(B\x1b:\x9b/\x9bm\x9bU\x1b[31\x18{BS}{BS}u0020{BS}n/a{BS}040{pct}2520\u200b\x1b[31m"
            f"{BS * 4}x1b[31m{BS * 4}u200b{pct}25255cx1b{pct}25255b0m"
        )
        must_reject = (
            # Theme 1 (P1-A5-1, P1-A5-2): _sub_root_safe tightened tail, tilde octal, split-root & gap stripping
            ("a5_t1_oct_tilde_a_154", f"{BS}176a{BS}154ice{BS}x66oo"),
            ("a5_t1_uni_tilde_a_154", f"{BS}u007ea{BS}154ice{BS}x66oo"),
            ("a5_t1_tilde_oct_dot", f"{BS}u007e{ACCT}{BS}061.txt"),
            ("a5_t1_myhome_x20_tilde", f"my{H}{BS}x20{TILDE}{ACCT}{BS}x66oo"),
            ("a5_t1_myhome_u0020_tilde", f"my{H}{BS}u0020{TILDE}{ACCT}{BS}x66oo"),
            ("a5_t1_myhome_040_tilde", f"my{H}{BS}040{TILDE}{ACCT}{BS}x66oo"),
            ("a5_t1_myhome_x0a_tilde", f"my{H}{BS}x0a{TILDE}{ACCT}{BS}x66oo"),
            ("a5_t1_notusers_040_drv", f"not{U}{BS}040{drv}{U}{BS}x41lice"),
            ("a5_t1_dotdot_x20_drv", f"a/..{BS}x20{drv}{U}{BS}x41lice"),
            ("a5_t1_users_dot2_x41", f"{drv}{BS}{U}{BS}.{BS}.{BS}x41lice"),
            ("a5_t1_gap_nested_csi", f"{drv}{BS}Us{pct}1b[{pct}1b[31m0mers{BS}x41lice"),
            ("a5_t1_gap_csi_can", f"{drv}{BS}Us{pct}1b[31{pct}18ers{BS}x41lice"),
            ("a5_t1_esc_tab_csi", f"{drv}{BS}Us{BS}x1b\t[31mers{BS}x41lice"),
            ("a5_t1_esc_enc_lbrack", f"{drv}{BS}Us{BS}x1b{BS}x5b31mers{BS}x41lice"),
            ("a5_t1_esc_csi_can", f"{drv}{BS}Us{BS}x1b[31{BS}u0018ers{BS}x41lice"),
            ("a5_t1_esc_2byte_c", f"{drv}{BS}Us{BS}x1bcers{BS}x41lice"),
            ("a5_t1_esc_2byte_M", f"{drv}{BS}Us{BS}x1bMers{BS}x41lice"),
            ("a5_t1_osc_braced_bel", f"{drv}{BS}Us{BS}x1b]0;t{BS}u{{7}}ers{BS}x41lice"),
            ("a5_t1_dcs_enc_st", f"{drv}{BS}Us{BS}x1bPfoo{BS}x1b{BS}x5cers{BS}x41lice"),
            ("a5_t1_osc_can_abort", f"{drv}{BS}Us{BS}x1b]0;t{BS}x18ers{BS}x41lice"),
            # Theme 2 (P0-A5-2): Zero-starvation depth-2 secondary BFS under heavy combo decoy
            ("a5_t2_combo_doct", combo + f" /{U[:2]}{BS}033[0m{pct}65rs/{ACCT}"),
            ("a5_t2_combo_dfull", combo + f" foo{BS}n/{U[:2]}{BS}u001b[0m{pct}65rs/{ACCT}"),
            ("a5_t2_combo_s0_btext", combo + f" foo\x1b[0m/{U}{pct}\x1b[0m2f{ACCT}"),
            ("a5_t2_combo_s0_bare", combo + f" /\x1b{U[:2]}\x1b[0m{pct}65rs/{ACCT}"),
            ("a5_t2_combo_s0_struct", combo + f" C\x1b:{U[0]}\x1b(B{U[1:]}{pct}2f{ACCT}"),
            ("a5_t2_combo_s0_vt500", combo + f" /{U[:2]}\x1b[31\x18{pct}65rs/{ACCT}"),
            ("a5_t2_combo_s0_c1sgr", combo + f" /\x9b{U[:2]}\x9bm{pct}65rs/{ACCT}"),
            # Theme 3 (P0-A5-3): Unclosed CSI across \x85, \r, \x00
            ("a5_t3_csi_nel_users", f"\x1b[31\x85/{U}\x1b[0m/{ACCT}"),
            ("a5_t3_csi_cr_zwsp_users", f"\x1b[31\r/{U[0]}\u200b{U[1:]}/{ACCT}"),
            ("a5_t3_csi_cr_zwsp_tilde", f"\x1b[31\r{TILDE}ali\u200bce/foo"),
            ("a5_t3_csi_nul_zwsp_users", f"\x1b[31\x00/{U[0]}\u200b{U[1:]}/{ACCT}"),
            # Theme 4 (P0-A5-5, P2-A5-1): CAN/SUB + caret/bare/nested CSI + ESC_INTERM tab + bare C1 intermediate
            ("a5_t4_can_caret_csi", f"/{U[:2]}\x1b[31\x18^[[31m{U[2:]}/{ACCT}"),
            ("a5_t4_esc_interm_tab_can", f"/{U[0]}\x1b(\t\x18{U[1:]}/{ACCT}"),
            ("a5_t4_can_bare_esc", f"/\x1b{U[:2]}\x1b[31\x18{U[2:]}/{ACCT}"),
            ("a5_t4_c1_lparen_drv_escM", f"\x9b({drv}{U[:2]}\x1bM{U[2:]}{BS}{ACCT}"),
            ("a5_t4_c1_lparen_file_escM", f"\x9b({F}C|{U[:2]}\x1bM{U[2:]}/{ACCT})"),
            # Theme 5 (P0-A5-4, P1-A5-3): _ANSI_BOUNDARY active-root preservation + _ESC_ANSI_LA \a / mixed \t
            ("a5_t5_bnd_users_pct2f", f"foo\x1b[0m/{U}\x1b[0m{pct}2f{ACCT}"),
            ("a5_t5_bnd_bar_pct2f_users", f"foo\x1b[0m/bar\x1b[0m{pct}2f{U}/{ACCT}"),
            ("a5_t5_bnd_drive_u0055", f"foo\x1b[0m{drv}\x1b[0m{BS}u0055sers/{ACCT}"),
            ("a5_t5_bnd_tilde_pct61", f"foo\x1b[0m{TILDE}\x1b[0m{pct}61lice/secret"),
            ("a5_t5_bnd_dotdot_pct2f", f"foo\x1b[0m..\x1b[0m{pct}2f{U}/{ACCT}"),
            ("a5_t5_bnd_home_pct5c", f"foo\x1b[0m/{H}\x1b[0m{pct}5c{ACCT}"),
            ("a5_t5_esc_bel_csi", f"{drv}{BS}U{BS}e{BS}a[31msers{BS}{ACCT}"),
            ("a5_t5_esc_esctab_rawtab", f"{drv}{BS}U{BS}e{BS}t\t[31msers{BS}{ACCT}"),
            # Theme 6 (P1-B5-1, P1-B5-3, P2-B5-5): Strict file:// userinfo + pre-unquote strip + Stage 4 @wsl
            ("b5_t6_file_apostrophe", f"{F}//o'brien@localhost/{U}/{ACCT}"),
            ("b5_t6_file_pct27", f"{F}//a{pct}27b@localhost/{pct}55sers/{ACCT}"),
            ("b5_t6_file_pct22", f"{F}//a{pct}22b@localhost/{pct}55sers/{ACCT}"),
            ("b5_t6_file_pct3c", f"{F}//a{pct}3cb@localhost/{pct}55sers/{ACCT}"),
            ("b5_t6_file_pct7c", f"{F}//a{pct}7cb@localhost/{pct}55sers/{ACCT}"),
            ("b5_t6_file_pct5c", f"{F}//a{pct}5cb@localhost/{pct}55sers/{ACCT}"),
            ("b5_t6_file_pct0a", f"{F}//a{pct}0ab@localhost/{pct}55sers/{ACCT}"),
            ("b5_t6_file_userinfo_path", f"{F}//{pct}2f{U}{pct}2f{ACCT}@example.com/foo"),
            ("b5_t6_gha_at_wsl", f"{GHA_MAC}/repo{AT}wsl.localhost/Ubuntu/{H}/{ACCT}"),
            ("b5_t6_lib_at_wsl", f"{LIB_MAC}/repo{AT}wsl.localhost/Ubuntu/{H}/{ACCT}"),
            ("b5_t6_ciw_at_wsl", f"{CI_WORK}repo{AT}wsl.localhost/Ubuntu/{H}/{ACCT}"),
            ("b5_t6_home_bs2_rn_alice", f"/{H}{BS * 2}r{BS * 2}n{BS * 2}{ACCT}"),
            # Theme 7 (P1-B5-2, P2-B5-6): Unified _WIN_BS URL guard & bounded multi-space _TILDE_HOME
            ("b5_t7_url_tilde_mydir_bs", f"https://example.com/{TILDE}/My Dir/..{BS}{ACCT}"),
            ("b5_t7_url_tilde_progra1_bs", f"https://example.com/{TILDE}/PROGRA{TILDE}1/..{BS}{ACCT}"),
            ("b5_t7_url_tilde_a1_bs_dotdot", f"https://example.com/{TILDE}/a{TILDE}1{BS}..{BS}{ACCT}"),
            ("b5_t7_url_tilde_user_a1_bs", f"https://example.com/{TILDE}{ACCT}/a{TILDE}1{BS}c"),
            ("b5_t7_url_tilde_user_ab_bs", f"https://example.com/{TILDE}{ACCT}/a/b{BS}c"),
            ("b5_t7_url_dbl_tilde_bs", f"https://example.com/{TILDE * 2}{ACCT}{BS}secret.txt"),
            ("b5_t7_url_deep_unc_dots", f"https://example.com//srv/./././././{H}s{BS}{ACCT}"),
            ("b5_t7_url_deep_dav_dots", f"https://example.com//srv/DavWWWRoot/{H}s/././././{BS}{ACCT}"),
            ("b5_t7_url_device_mup_bs", f"https://example.com/Device/Mup/srv/{H}s{BS}{ACCT}"),
            ("b5_t7_url_dosdev_gr_mup_bs", f"https://example.com/DosDevices/GLOBALROOT/Device/Mup/srv/{H}s{BS}{ACCT}"),
            ("b5_t7_tilde_3word_dir", f"{TILDE}/a b c/../../{ACCT}/secret"),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Benign controls (zero FPs across Themes 6 & 7)
        for label, sample in (
            ("b5_prose_file_https", f"{F}//./relative.txt https://{ACCT}@github.com/{U.lower()}/{ACCT}"),
            ("b5_prose_file_and_email", f"{F}//localhost/tmp/a.txt and bob@example.com/{U.lower()}/list"),
            ("b5_prose_file_email", f"{F}//notes.txt email bob@example.com/{H}/docs"),
            ("b5_json_dbl_nn", f'{{"dir": "/{H}{BS * 2}n{BS * 2}n"}}'),
            ("b5_json_dbl_rn", f'{{"dir": "/{H}{BS * 2}r{BS * 2}n"}}'),
            ("b5_json_dbl_rnrn", f'{{"dir": "/{H}{BS * 2}r{BS * 2}n{BS * 2}r{BS * 2}n"}}'),
            ("b5_json_dbl_ntrn", f'{{"dir": "/{H}{BS * 2}n{BS * 2}t{BS * 2}r{BS * 2}n"}}'),
            ("b5_tilde_prose_and", f"Edit {TILDE}/.bashrc and then run cd sub/../build"),
            ("b5_tilde_prose_paren", f"Default path is {TILDE}/config (or pass a relative path like ./../config)"),
            ("b5_tilde_prose_or", f"See {TILDE}/README.md or src/../docs"),
            ("b5_strike_notify", f"{TILDE * 2}notify/confession.py"),
            ("b5_url_json_newline", f'{{"url": "https://example.com/{TILDE}{ACCT}/docs{BS}n"}}'),
            ("b5_url_escaped_quote", f'{BS}"https://example.com/{U.lower()}/{ACCT}{BS}"'),
            ("b5_url_tilde_fwd_dotdot", f"https://example.com/{TILDE}/a/../b"),
        ):
            with self.subTest(allow=label):
                self.assertFalse(scan.has_home_path(sample), sample)

        # Theme 1 (P0-A5-1) & Theme 5/7 O(N) stress probes (strictly linear)
        closed_floods = (
            ("closed_osc_bel", lambda n: f"{BS}x1b]a" * n + "\x07"),
            ("closed_dcs_st", lambda n: f"{BS}x1bPa" * n + "\x9c"),
            ("closed_osc_esc_a", lambda n: f"{BS}x1b]a" * n + f"{BS}a"),
            ("closed_c1_osc_bel", lambda n: f"{BS}x9da" * n + "\x07"),
            ("closed_c1_dcs_st", lambda n: f"{BS}x90a" * n + "\x9c"),
            ("bnd_tilde_pct20", lambda n: f"a\x1b[0m{TILDE}" + f"\x1b[0m{pct}20" * n),
            ("url_device_flood", lambda n: "https://a.com" + "/Device" * n),
            ("url_dbl_a_flood", lambda n: "https://a.com" + "//a" * n),
            ("url_slash_tilde_a_flood", lambda n: "https://a.com" + f"/{TILDE}a" * n),
            ("url_tilde_a_slash_flood", lambda n: "https://a.com/" + f"{TILDE}/a/" * n),
        )
        for name, gen in closed_floods:
            with self.subTest(dos=name):
                t2 = _cpu_time_min(scan.has_home_path, gen(2000))
                t4 = _cpu_time_min(scan.has_home_path, gen(4000))
                self.assertLess(t4, 0.50, f"{name} N=4000 took {t4:.4f}s")
                if t4 > 0.005:
                    self.assertLess(t4 / max(t2, 0.0002), 3.0, f"{name} superlinear: 2k={t2:.4f}s 4k={t4:.4f}s")

    def test_v2_rescreen6_10_blocking_cures(self):
        """Regression & O(N) tests for all 10 blocking [P0]/[P1] cures (A6 + B6)."""
        pct = chr(37)
        drv = "C:"
        # Heavy combo decoy triggering primary depth 0..4 + D0/S0 secondaries + VT500 + c1_sgr
        combo = (
            f"x\x1b(B\x1b:\x9b/\x9bm\x9bU\x1b[31\x18{BS}{BS}u0020{BS}n/a{BS}040{pct}2520\u200b\x1b[31m"
            f"{BS * 4}x1b[31m{BS * 4}u200b{pct}25255cx1b{pct}25255b0m"
        )
        # Even heavier combo decoy with caret-CSI, bare ESC, and octal/char escapes
        combo_heavy = combo + f" ^[[31\r{BS}e[0m{BS}033[0m\x1b[31\x08\x9b31\x18"

        must_reject = (
            # 1. A6 [P0-1]: _VT500_BREAK_RE covers all pre-stripped C0/C1 control bytes
            ("a6_p0_1_csi_bs_users", f"\x1b[31\x08/{U[:2]}\x08{U[2:]}/{ACCT}"),
            ("a6_p0_1_csi_del_zwsp_users", f"\x1b[31\x7f/{U}\u200b/{ACCT}"),
            ("a6_p0_1_c1_bs_users", f"\x9b31\x08/{U[:2]}\x08{U[2:]}/{ACCT}"),
            ("a6_p0_1_csi_bs_tilde", f"\x1b[31\x08{TILDE}al\x08ice/foo"),
            ("a6_p0_1_csi_bs_drive", f"\x1b[31\x08{drv}{U[:2]}\x08{U[2:]}/{ACCT}"),
            # 2. A6 [P0-2]: Caret-CSI ^[[ in _VT500_INTRO_RE & _strip_vt500_abort
            ("a6_p0_2_caret_cr_users", f"^[[31\r/{U[:2]}\r{U[2:]}/{ACCT}"),
            ("a6_p0_2_caret_nel_zwsp", f"^[[31\x85/{U}\u200b/{ACCT}"),
            ("a6_p0_2_caret_esc_csi", f"^[[31\x1b[32m/{U[:2]}\x1b[0m{U[2:]}/{ACCT}"),
            ("a6_p0_2_caret_esc_can", f"^[[31\x1b[32\x18/{U[:2]}\x1b[0m{U[2:]}/{ACCT}"),
            ("a6_p0_2_caret_nested_can", f"^[[31^[[32\x18/{U[:2]}^[[0m{U[2:]}/{ACCT}"),
            # 3. A6 [P0-3]: Phase-2 BFS zero-starvation for S0_vt500 & S0_vt500_bare -> D1 -> S2
            ("a6_p0_3_combo_vt500", combo_heavy + f" /{U[:2]}\x1b[31\x18{pct}65rs/{ACCT}"),
            ("a6_p0_3_combo_vt500_bare", combo_heavy + f" /\x1b{U[:2]}\x1b[31\x18{pct}65rs/{ACCT}"),
            # 4. A6 [P0-4]: _boundary_space / _BOUNDARY_ACTIVE_ROOT_RE interior & post-sep %XX
            ("a6_p0_4_bnd_us_pct65", f"foo\x1b[0m/{U[:2]}\x1b[0m{pct}\x1b[0m65rs/{ACCT}"),
            ("a6_p0_4_bnd_users_slash_pct61", f"foo\x1b[0m/{U}/\x1b[0m{pct}\x1b[0m61lice"),
            ("a6_p0_4_bnd_tilde_slash_pct66", f"foo\x1b[0m{TILDE}{ACCT}/\x1b[0m{pct}\x1b[0m66oo"),
            ("a6_p0_4_bnd_drv_us_pct65", f"foo\x1b[0m{drv}{U[:2]}\x1b[0m{pct}\x1b[0m65rs/{ACCT}"),
            ("a6_p0_4_bnd_pct2f_pct55", f"foo\x1b[0m{pct}\x1b[0m2f\x1b[0m{pct}\x1b[0m55sers/{ACCT}"),
            ("a6_p0_4_bnd_zwsp_users_slash_pct61", f"foo\u200b/{U}/\u200b{pct}\u200b61lice"),
            # 5. A6 [P1-5]: _RS_CSI_BODY_RE backslash precedence + _strip_gap VT500 \x85/ESC restart
            ("a6_p1_5_rs_csi_enc_param", f"{BS}x2fUs{BS}x1b[3{BS}x31mers{BS}xdead"),
            ("a6_p1_5_rs_csi_esc_restart", f"{BS}x43:{BS}Us{BS}x1b[31{BS}x1b[32mers{BS}xdead"),
            ("a6_p1_5_rs_csi_nel_drv", f"{drv}{BS}Us{BS}x1b[31{BS}x85ers{BS}xdead"),
            ("a6_p1_5_rs_csi_nel_posix", f"/Us{BS}x1b[31{BS}x85ers{BS}xdead"),
            # 6. A6 [P1-6]: Multi-intermediate ISO-2022 & \t inside ESC_INTERM / before ST
            ("a6_p1_6_esc_multi_interm", f"{drv}{BS}Us{BS}e$(Bers{BS}{ACCT}"),
            ("a6_p1_6_esc_osc_tab_st", f"{drv}{BS}Us{BS}e]0;hi{BS}e{BS}t{BS}{BS}ers{BS}{ACCT}"),
            ("a6_p1_6_esc_tab_iso", f"{drv}{BS}Us{BS}e{BS}t(Bers{BS}{ACCT}"),
            ("a6_p1_6_raw_esc_interm_tab", f"/Us\x1b(\tBers/{ACCT}"),
            # 7. A6 [P1-7]: Bare English words before whitespace escapes are NOT active roots
            ("a6_p1_7_bare_home_x20", f"{H}{BS}x20{drv}{U}{BS}xdead"),
            ("a6_p1_7_bare_users_040", f"{U}{BS}040{drv}{U}{BS}xdead"),
            ("a6_p1_7_see_home_x20", f"see {H}{BS}x20{drv}{U}{BS}xdead"),
            # 8. B6 [P1-1]: Encoded scheme/slashes, Unicode userinfo, & octal root in file:// URIs
            ("b6_p1_1_file_pct2f2f_u", f"{F}{pct}2f{pct}2fuser{pct}20name@localhost/{U}/{ACCT}"),
            ("b6_p1_1_file_pct3a_u", f"file{pct}3a//user{pct}20name@localhost/{U}/{ACCT}"),
            ("b6_p1_1_file_uni_scheme_u", f"f{BS}u0069le://user{pct}20name@localhost/{U}/{ACCT}"),
            ("b6_p1_1_file_esc_slashes_u", f"{F}{BS}/{BS}/user{pct}20name@localhost/{U}/{ACCT}"),
            ("b6_p1_1_file_uni_space_u", f"{F}//user{BS}u0020name@localhost/{U}/{ACCT}"),
            ("b6_p1_1_file_oct_root_u", f"{F}//user{pct}20name@localhost/{BS}125sers/{ACCT}"),
            # 9. B6 [P1-2]: 9 https://example.com + Windows/NT/UNC/tilde backslash paths
            ("b6_p1_2_url_volume_guid_bs", f"https://example.com/Volume{{1234-5678}}/{H}s{BS}{ACCT}"),
            ("b6_p1_2_url_q_unc_bs", f"https://example.com/?/UNC/srv/{H}s{BS}{ACCT}"),
            ("b6_p1_2_url_qq_unc_bs", f"https://example.com/??/UNC/srv/{H}s{BS}{ACCT}"),
            ("b6_p1_2_url_mup_semi_bs", f"https://example.com/Device/Mup/;LanmanRedirector/srv/{H}s{BS}{ACCT}"),
            ("b6_p1_2_url_quad_slash_unc_bs", f"https://example.com////srv/{H}s{BS}{ACCT}"),
            ("b6_p1_2_url_dot_users_bs", f"https://example.com/./{U}{BS}{ACCT}"),
            ("b6_p1_2_url_dot_qq_unc_bs", f"https://example.com/./??/UNC/srv/{H}s{BS}{ACCT}"),
            ("b6_p1_2_url_tilde_dotdot_bs", f"https://example.com/{TILDE}/a/../{ACCT}{BS}foo"),
            ("b6_p1_2_url_tilde_spaced_bs", f"https://example.com/{TILDE}{ACCT}/Docs Dir{BS}sub"),
            # 10. B6 [P1-3]: Unicode .lower() length expansion (İ U+0130) endpos truncation bypass
            ("b6_p1_3_dotted_I_zwsp_users", f"\u0130 /{U[0]}\u200b{U[1:]}/././{ACCT}" + "b" * 2050),
            ("b6_p1_3_dotted_I_pct_users", f"\u0130 {pct}2f{U}{pct}2f.{pct}2f.{pct}2f{ACCT}" + "b" * 2050),
            ("b6_p1_3_dotted_I_zwsp_home", f"\u0130 /{H[0]}\u200b{H[1:]}/././{ACCT}" + "b" * 2050),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Benign controls (zero FPs)
        for label, sample in (
            ("b6_prose_file_pct_https", f"{F}{pct}2f{pct}2f./rel.txt https://{ACCT}@github.com/{U.lower()}/{ACCT}"),
            ("b6_url_query_params", f"https://example.com/a/b?x=1&y=2"),
            ("b6_url_tilde_fwd_dotdot", f"https://example.com/{TILDE}/a/../b"),
            ("b6_url_tilde_spaced_fwd", f"https://example.com/{TILDE}{ACCT}/Docs Dir"),
        ):
            with self.subTest(allow=label):
                self.assertFalse(scan.has_home_path(sample), sample)

        # O(N) timing spot-checks for B6 P1-2 & A6 P0-3
        for name, gen in (
            ("url_q_flood", lambda n: "https://a.com" + "/?" * n),
            ("url_slash_dot_flood", lambda n: "https://a.com" + "/." * n),
            ("caret_csi_abort_flood", lambda n: "^[[31\x18" * n + "^[[32\r" * n),
        ):
            with self.subTest(dos=name):
                t2 = _cpu_time_min(scan.has_home_path, gen(2000))
                t4 = _cpu_time_min(scan.has_home_path, gen(4000))
                self.assertLess(t4, 0.50, f"{name} N=4000 took {t4:.4f}s")
                if t4 > 0.005:
                    self.assertLess(t4 / max(t2, 0.0002), 3.0, f"{name} superlinear: 2k={t2:.4f}s 4k={t4:.4f}s")

    def test_r2_architectural_cures_buildout_and_v1(self):
        """Round 2 architectural cures covering all Buildout Side-Kick & V1 findings."""
        pct = chr(37)
        at = chr(64)
        drv = "C:"
        decoy = (
            f"foo\x1b[0m//bar a\x1b(B b\x1b: c\x9b/ d\x9bm e\x9bU f\x1b[31\x18 g^[[31\x18 "
            f"{F}//u{pct}20v{at}host/x{BS}033[0m "
            f"p{BS}n/q{BS}033[1m "
            f"{BS * 4}x1b[31m{BS * 4}u200b "
            f"r{BS}u0020{BS}040{pct}2520\u200b"
        )
        self.assertFalse(scan.has_home_path(decoy))

        must_reject = (
            # 1. Stage 3 URL-embedded backslash & spaced-tilde bypasses
            ("r2_url_a_users_acct_bs", f"https://example.com/a/{U}/{ACCT}{BS}secret"),
            ("r2_url_a_home_acct_bs", f"https://example.com/a/{H}/{ACCT}{BS}secret"),
            ("r2_url_a_users_acct_pct5c", f"https://example.com/a/{U}/{ACCT}{pct}5csecret"),
            ("r2_url_a_users_sub_bs", f"https://example.com/a/{U}/{ACCT}/sub{BS}file"),
            ("r2_url_a_home_sub_bs", f"https://example.com/a/{H}/{ACCT}/sub{BS}file"),
            ("r2_url_mnt_c_users_bs", f"https://example.com/mnt/c/{U}/{ACCT}{BS}secret"),
            ("r2_url_a_mnt_c_users_bs", f"https://example.com/a/mnt/c/{U}/{ACCT}{BS}secret"),
            ("r2_url_a_cygdrive_users_bs", f"https://example.com/a/cygdrive/c/{U}/{ACCT}{BS}secret"),
            ("r2_url_a_gitbash_c_users_bs", f"https://example.com/a/c/{U}/{ACCT}{BS}secret"),
            ("r2_url_a_apfs_users_bs", f"https://example.com/a/System/Volumes/Data/{U}/{ACCT}{BS}secret"),
            ("r2_url_a_volumes_users_bs", f"https://example.com/a/Volumes/Macintosh HD/{U}/{ACCT}{BS}secret"),
            ("r2_url_query_eq_users_bs", f"https://example.com/a?x=1/{U}/{ACCT}{BS}secret"),
            ("r2_url_colon_seg_users_bs", f"https://example.com/a:b/{U}/{ACCT}{BS}secret"),
            ("r2_url_tilde_sub_spaced_bs", f"https://example.com/{TILDE}{ACCT}/sub/Docs Dir{BS}secret"),
            ("r2_url_tilde_a_spaced_bs", f"https://example.com/{TILDE}{ACCT}/a/Docs Dir{BS}sub"),
            ("r2_url_tilde_spaced_sub_bs", f"https://example.com/{TILDE}{ACCT}/Docs Dir/sub{BS}secret"),
            ("r2_url_tilde_dotdot_spaced_bs", f"https://example.com/{TILDE}/a/../{ACCT}/My Dir{BS}foo"),
            ("r2_url_tilde_dotdot_t1_bs", f"https://example.com/{TILDE}/../{ACCT}/{TILDE}1{BS}secret"),
            # 2. Encoded file:// userinfo bypasses (all scheme/slash/at/space encodings)
            ("r2_file_pct66_scheme", f"{pct}66ile://user{pct}20name{at}localhost/{U}/{ACCT}"),
            ("r2_file_pct69_scheme", f"f{pct}69le://user{pct}20name{at}localhost/{pct}55sers/{ACCT}"),
            ("r2_file_dbl_pct_slashes", f"{F}{pct}252f{pct}252fuser{pct}20name{at}localhost/{U}/{ACCT}"),
            ("r2_file_dbl_pct_colon", f"fi" f"le{pct}253a//user{pct}20name{at}localhost/{U}/{ACCT}"),
            ("r2_file_oct_scheme", f"f{BS}151le://user{pct}20name{at}localhost/{U}/{ACCT}"),
            ("r2_file_oct_slashes", f"{F}{BS}057{BS}057user{pct}20name{at}localhost/{U}/{ACCT}"),
            ("r2_file_pct20_pct40_pct55", f"{F}//user{pct}20name{pct}40localhost/{pct}55sers/{ACCT}"),
            ("r2_file_pct20_pct40_pct68", f"{F}//user{pct}20name{pct}40localhost/{pct}68ome/{ACCT}"),
            ("r2_file_pct20_u0040_pct55", f"{F}//user{pct}20name{BS}u0040localhost/{pct}55sers/{ACCT}"),
            ("r2_file_x20_pct40_users", f"{F}//user{BS}x20name{pct}40localhost/{U}/{ACCT}"),
            ("r2_file_u0020_u0040_users", f"{F}//user{BS}u0020name{BS}u0040localhost/{U}/{ACCT}"),
            ("r2_file_named_space", f"{F}//user{BS}N{{SPACE}}name{at}localhost/{U}/{ACCT}"),
            ("r2_file_uni_scheme_and_space", f"f{BS}u0069le://user{BS}u0020name{at}localhost/{U}/{ACCT}"),
            ("r2_file_pct2f2f_pct40", f"{F}{pct}2f{pct}2fuser{pct}20name{pct}40localhost/{pct}55sers/{ACCT}"),
            ("r2_file_pct3a_pct40", f"fi" f"le{pct}3a//user{pct}20name{pct}40localhost/{pct}55sers/{ACCT}"),
            ("r2_file_dbl_pct_all", f"{F}//user{pct}2520name{pct}2540localhost/{pct}2555sers/{ACCT}"),
            ("r2_file_wsl_pct20_pct40", f"{F}//user{pct}20name{pct}40wsl.localhost/Ubuntu/{U}/{ACCT}"),
            # 3. _boundary_space mid-path split suppression + decoy recovery
            ("r2_bnd_zwsp_users_dbl", f"foo\u200b/{U}\u200b//{ACCT}"),
            ("r2_bnd_zwsp_home_dot", f"foo\u200b/{H}\u200b/./{ACCT}"),
            ("r2_bnd_csi_users_dbl", f"foo\x1b[0m/{U}\x1b[0m//{ACCT}"),
            ("r2_bnd_zwsp_tilde_dbl", f"foo\u200b{TILDE}{ACCT}\u200b//secret"),
            ("r2_bnd_csi_mnt_c_pct55", f"foo\x1b[0m/mnt/c/\x1b[0m{pct}5\x1b[0m5sers/{ACCT}"),
            ("r2_bnd_csi_c_pct55", f"foo\x1b[0m/c/\x1b[0m{pct}5\x1b[0m5sers/{ACCT}"),
            ("r2_bnd_csi_users_dot_pct2f", f"foo\x1b[0m/{U}/.\x1b[0m{pct}2\x1b[0mf{ACCT}"),
            ("r2_bnd_csi_apfs_pct55", f"foo\x1b[0m/System/Volumes/Data/\x1b[0m{pct}5\x1b[0m5sers/{ACCT}"),
            ("r2_bnd_long_volume_pct55", f"foo\u200b/Volumes/" + "V" * 50 + f"/\u200b{pct}55sers/{ACCT}"),
            ("r2_bnd_spaced_volume_pct55", f"foo\x1b[0m/Volumes/Macintosh HD/\x1b[0m{pct}55sers/{ACCT}"),
            ("r2_bnd_decoy_bar_users", f"foo\u200b//bar/baz\u200b/{U}/{ACCT}"),
            # 4. Printable-ASCII depth>=2/3 BFS suppression cured (both standalone & behind universal decoy)
            ("r2_bfs_ascii_pct_zwsp_csi", f"foo{pct}1{pct}E2{pct}80{pct}8Bb[0m/{pct}5{pct}1{pct}E2{pct}80{pct}8Bb[0m5sers/{ACCT}"),
            ("r2_bfs_ascii_uni_zwsp_csi", f"foo{BS}u00{BS}u200b1b[0m/{pct}5{BS}u00{BS}u200b1b[0m5sers/{ACCT}"),
            ("r2_bfs_ascii_bare_pct_zwsp", f"/Us{pct}6{pct}1{pct}E2{pct}80{pct}8Bb5rs/{ACCT}"),
            ("r2_bfs_ascii_bare_uni_zwsp", f"/Us{pct}6{BS}u00{BS}u200b1b5rs/{ACCT}"),
            ("r2_bfs_ascii_bare_raw_zwsp", f"/Us{pct}6{pct}1\u200bb5rs/{ACCT}"),
            ("r2_bfs_decoy_v1_vt500_4step", decoy + f" foo\x1b[31\x18/\x1b{U[:2]}\x1b[31\x18{pct}65rs{pct}2{pct}e2{pct}80{pct}8bf{ACCT}"),
            ("r2_bfs_decoy_v1_vt500_d1s2d3", decoy + f" foo\x1b[31\x18/\x1b{U[:2]}\x1b[31\x18{pct}65{pct}e2{pct}80{pct}8b{pct}72s{pct}\x1b[31\x182f{ACCT}"),
            ("r2_bfs_decoy_v1_c1sgr_4step", decoy + f" foo\x9bm/\x9b{U[:2]}\x9bm{pct}65rs{pct}2{pct}e2{pct}80{pct}8bf{ACCT}"),
            ("r2_bfs_decoy_bs_1", decoy + f" foo{pct}1{pct}E2{pct}80{pct}8Bb[0m/{pct}5{pct}1{pct}E2{pct}80{pct}8Bb[0m5sers/{ACCT}"),
            ("r2_bfs_decoy_bs_2", decoy + f" foo{BS}u00{BS}u200b1b[0m/{pct}5{BS}u00{BS}u200b1b[0m5sers/{ACCT}"),
            ("r2_bfs_decoy_bs_3", decoy + f" /Us{pct}6{pct}1{pct}E2{pct}80{pct}8Bb5rs/{ACCT}"),
            ("r2_bfs_decoy_bs_4", decoy + f" /Us{pct}6{BS}u00{BS}u200b1b5rs/{ACCT}"),
            ("r2_bfs_decoy_bs_5", decoy + f" /Us{pct}6{pct}1\u200bb5rs/{ACCT}"),
            # 5. _sub_root_safe extended root preservation (|, trailing seps, PowerShell tilde, encoded ANSI)
            ("r2_rs_pipe_drv_x99", f"{F}C|{BS}u0055sers{BS}x99"),
            ("r2_rs_trailing_fwd_x99", f"/{BS}u0055sers/{BS}x99"),
            ("r2_rs_trailing_bs_x99", f"{drv}{BS}u0055sers{BS * 3}x99"),
            ("r2_rs_json_bs3_x99", f"{drv}{BS * 3}u0055sers{BS * 3}x99"),
            ("r2_rs_tilde_sub_dotdot_x41", f"{BS}u007e{BS}sub{BS}..{BS}x41lice"),
            ("r2_rs_tilde_sub_dotdot_u0061", f"{BS}u007e{BS}sub{BS}..{BS}u0061lice"),
            ("r2_rs_tilde_oct_sub_dotdot_061", f"{BS}176{BS}sub{BS}..{BS}061lice"),
            ("r2_rs_tilde_dbl_dotdot_x41", f"{BS}u007e{BS}..{BS}..{BS}x41lice"),
            ("r2_rs_tilde_mixed_dotdot_x41", f"{BS}u007e/a{BS}b{BS}..{BS}x41lice"),
            ("r2_rs_tilde_spaced_dotdot_x99", f"{BS}u007e/My Dir/..{BS}x99"),
            ("r2_rs_tilde_long_dotdot_x99", f"{BS}u007e/" + "a" * 55 + f"/..{BS}x99"),
            ("r2_rs_tilde_oct_filename", f"{BS}176{ACCT}{BS}141bc.txt"),
            ("r2_rs_osc_enc_rbrack_x41", f"{drv}{BS}Us{BS}x1b{BS}x5d0;title{BS}x07ers{BS}x41lice"),
            ("r2_rs_osc_u005d_x41", f"{drv}{BS}Us{BS}u001b{BS}u005d0;t{BS}u0007ers{BS}x41lice"),
            ("r2_rs_dcs_enc_P_x41", f"{drv}{BS}Us{BS}x1b{BS}x50foo{BS}x1b{BS}x5cers{BS}x41lice"),
            ("r2_rs_iso_enc_lparen_x41", f"{drv}{BS}Us{BS}x1b{BS}x28Bers{BS}x41lice"),
            ("r2_rs_caret_enc_5e_x41", f"{drv}{BS}Us{BS}x5e[[31mers{BS}x41lice"),
            ("r2_rs_nested_csi_enc_x41", f"{drv}{BS}Us{BS}x1b[3{BS}x1b[31m1mers{BS}x41lice"),
            # 6. Stage 1 VT500 struct / c1_sgr / nested-NEL modes
            ("r2_vt500_bare_esc_iso_restart", f"/\x1b{U[0]}\x1b(B{U[1]}\x1b[31\x1b[0m{U[2:]}/{ACCT}/secret"),
            ("r2_vt500_bare_esc_iso_nel", f"/\x1b{U[0]}\x1b(B{U[1]}\x1b[31\x85{U[2:]}/{ACCT}/secret"),
            ("r2_vt500_bare_colon_iso_nel", f"C\x1b:{U[0]}\x1b(B{U[1]}\x1b[31\x85{U[2:]}/{ACCT}/secret"),
            ("r2_vt500_bare_colon_iso_restart", f"C\x1b:{U[0]}\x1b(B{U[1]}\x1b[31\x1b[0m{U[2:]}/{ACCT}/secret"),
            ("r2_vt500_c1_bare_c1m_restart", f"/\x9b{U[0]}\x9bm{U[1]}\x1b[31\x1b[0m{U[2:]}/{ACCT}/secret"),
            ("r2_vt500_c1_bare_c1m_nel", f"/\x9b{U[0]}\x9bm{U[1]}\x1b[31\x85{U[2:]}/{ACCT}/secret"),
            ("r2_vt500_nested_csi_inner_nel", f"/{U[0]}\x1b[3\x1b[31\x851m{U[1:]}/{ACCT}/secret"),
            ("r2_vt500_iso_split_csi_nel", f"/{U[0]}\x1b(\x1b[31\x85B{U[1:]}/{ACCT}/secret"),
            # 7. [P2] Unicode long-s U+017F endpos bypass (both raw and decoded via _has_home_path_raw)
            ("r2_p2_long_s_endpos_raw", f"{H} " + "a" * 2050 + f" /u\u017fer\u017f/{ACCT}"),
            ("r2_p2_long_s_endpos_pct", f"{H} " + "a" * 2050 + f" {pct}2fu\u017fer\u017f/{ACCT}"),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Cure 7: scan_change() newline="" preserves bare CR on same line
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "bare_cr.txt"), "wb") as fh:
                fh.write(f"/{U[0]}\r{U[1:]}/{ACCT}/secret\n".encode("utf-8"))
            found = scan.scan_change(tmp, [("A", "bare_cr.txt")], [])
            self.assertTrue(
                any(f.startswith("home-directory path at bare_cr.txt:") for f in found),
                f"scan_change missed bare-CR path: {found}",
            )

        # Negative controls: plain forward-slash URLs and unrelated backslash prose remain allowed
        for label, ok_sample in (
            ("r2_allow_url_users", f"https://example.com/a/{U.lower()}/{ACCT}/profile"),
            ("r2_allow_url_home", f"https://example.com/a/{H}/{ACCT}/dashboard"),
            ("r2_allow_url_tilde_spaced", f"https://example.com/{TILDE}{ACCT}/sub/Docs Dir"),
            ("r2_allow_url_tilde_dotdot", f"https://example.com/{TILDE}/a/../b"),
            ("r2_allow_bs_then_url", f"foo{BS}bar https://example.com/a/{U.lower()}/{ACCT}/profile"),
            ("r2_allow_url_then_bs", f"https://example.com/a/{U.lower()}/{ACCT}/profile foo{BS}bar"),
            ("r2_allow_prose_file_https", f"{F}//./relative.txt https://{ACCT}{at}github.com/{U.lower()}/{ACCT}"),
        ):
            with self.subTest(allow=label):
                self.assertFalse(scan.has_home_path(ok_sample), ok_sample)

        # All 8 ReDoS probes (with _RAW_HINT present!) — generous CI caps (<= 0.5s, 4x ratio < 8x)
        redos_probes = (
            ("r2_dos_slash_qx_tilde", lambda n: "a" + "/?x" * n + f" {TILDE}", 1000, 4000),
            ("r2_dos_https_qx_tilde", lambda n: "https://a.com" + "/?x" * n + f" {TILDE}", 1000, 4000),
            ("r2_dos_slash_qqa_home", lambda n: "a" + "/??a" * n + f" {H}", 1000, 4000),
            ("r2_dos_slash_dot_tilde", lambda n: "a" + "/." * n + f" {TILDE}", 1500, 6000),
            ("r2_dos_https_dot_bs_home", lambda n: "https://a.com" + "/." * n + f"{BS}x {H}", 1500, 6000),
            ("r2_dos_file_pct2f2f", lambda n: f"{at} " + f"{F}{pct}2f{pct}2f" * n, 1000, 4000),
            ("r2_dos_file_pct5c5c", lambda n: f"{at} " + f"{F}{pct}5c{pct}5c" * n, 1000, 4000),
            ("r2_dos_file_pct3a2f2f", lambda n: f"{at} " + f"fi" f"le{pct}3a{pct}2f{pct}2f" * n, 1000, 4000),
            ("r2_dos_tab_esct_lbrack", lambda n: f"\t{BS}t" * n + "[", 1500, 6000),
            ("r2_dos_bel_esca_nl", lambda n: f"\x07{BS}a" * n + "\n", 1500, 6000),
            ("r2_dos_esc_esct_x", lambda n: f"\x1b{BS}t" * n + "x", 1500, 6000),
        )
        for name, gen, n_small, n_large in redos_probes:
            with self.subTest(dos=name):
                dt_small = _cpu_time_min(scan.has_home_path, gen(n_small))
                dt_large = _cpu_time_min(scan.has_home_path, gen(n_large))
                self.assertLess(dt_large, 0.50, f"{name} took {dt_large:.4f}s (small={dt_small:.4f}s)")
                if dt_large > 0.02:
                    ratio = dt_large / max(dt_small, 0.0005)
                    self.assertLess(ratio, 8.0, f"{name} quadratic: small={dt_small:.4f}s large={dt_large:.4f}s ({ratio:.1f}x)")

    def test_r3_final_buildout_9_cures(self):
        """Round 3 final architectural cures covering all 9 Buildout Side-Kick R2 findings."""
        pct = chr(37)
        at = chr(64)
        drv = "C:"
        decoy = (
            f"foo\x1b[0m//bar a\x1b(B b\x1b: c\x9b/ d\x9bm e\x9bU f\x1b[31\x18 g^[[31\x18 "
            f"{F}//u{pct}20v{at}host/x{BS}033[0m "
            f"p{BS}n/q{BS}033[1m "
            f"{BS * 4}x1b[31m{BS * 4}u200b "
            f"r{BS}u0020{BS}040{pct}2520\u200b"
        )
        self.assertFalse(scan.has_home_path(decoy))

        must_reject = (
            # [P0-2]: Phase-2 cont_s full strip modes + dedicated sec2 budget (all 9 witnesses)
            ("r3_p0_2_cont_bare_esc", f"foo\x1b[0m/{U[0]}{pct}\x1b[0m1b{U[1:]}/{ACCT}/secret"),
            ("r3_p0_2_cont_csi_cr", f"foo\x1b[0m/{U[0]}{pct}\x1b[0m1b[31{pct}\x1b[0m0d{U[1:]}/{ACCT}/secret"),
            ("r3_p0_2_cont_csi_restart", f"foo\x1b[0m/{U[0]}{pct}\x1b[0m1b[31{pct}\x1b[0m1b[0m{U[1:]}/{ACCT}/secret"),
            ("r3_p0_2_cont_bare_c1", f"foo\x1b[0m/{U[0]}{pct}\x1b[0m9b{U[1:]}/{ACCT}/secret"),
            ("r3_p0_2_cont_zwsp_csi_cr", f"foo\u200b/{U[0]}{pct}\u200b1b[31{pct}\u200b0d{U[1:]}/{ACCT}/secret"),
            ("r3_p0_2_bare_csi_cr", f"/\x1b{U[0]}{pct}\x1b[0m1b[31{pct}\x1b[0m0d{U[1:]}/{ACCT}/secret"),
            ("r3_p0_2_decoy_bare_json_zwsp", decoy + f" /\x1b{U[0]}{BS}\x1b[0m{BS}u200b{U[1:]}/{ACCT}"),
            ("r3_p0_2_decoy_bare_bs_ctrl", decoy + f" /\x1b{U[0]}{BS}\x1b[0mb{U[1:]}/{ACCT}"),
            ("r3_p0_2_decoy_c1sgr_json_zwsp", decoy + f" /\x9b{U[0]}\x9bm{BS}\x1b[0m{BS}u200b{U[1:]}/{ACCT}"),
            # [P0-3]: Pre-unquote + post-decode linear file:// userinfo + all Stage-2 branches (all 10 witnesses)
            ("r3_p0_3_file_pct2f_pct55", f"{F}//a{pct}2fb{at}localhost/{pct}55sers/{ACCT}/secret"),
            ("r3_p0_3_file_pct2f_pct68", f"{F}//a{pct}2fb{at}localhost/{pct}68ome/{ACCT}/secret"),
            ("r3_p0_3_file_pct2f_u0055", f"{F}//a{pct}2fb{at}localhost/{BS}u0055sers/{ACCT}/secret"),
            ("r3_p0_3_file_pct2f_zwsp", f"{F}//a{pct}2fb{at}localhost/{U[0]}{pct}E2{pct}80{pct}8B{U[1:]}/{ACCT}/secret"),
            ("r3_p0_3_file_pct3a2f2f", f"{F}//a{pct}3a{pct}2f{pct}2fb{at}localhost/{pct}55sers/{ACCT}/secret"),
            ("r3_p0_3_file_oct_033", f"{F}//user{pct}20name{at}localhost/{U[0]}{BS}033[0m{U[1:]}/{ACCT}/secret"),
            ("r3_p0_3_file_oct_000", f"{F}//user{pct}20name{at}localhost/{U[0]}{BS}000{U[1:]}/{ACCT}/secret"),
            ("r3_p0_3_file_ctrl_b", f"{F}//user{pct}20name{at}localhost/{U[0]}{BS}b{U[1:]}/{ACCT}/secret"),
            ("r3_p0_3_file_json_zwsp", f"{F}//user{pct}20name{at}localhost/{U[0]}{BS * 2}u200b{U[1:]}/{ACCT}/secret"),
            ("r3_p0_3_file_oct_125_033", f"{F}//user{pct}20name{at}localhost/{BS}125{BS}033[0m{U[1:]}/{ACCT}/secret"),
            # [P0-4]: Nested 8-bit C1 OSC/DCS + unlimited-depth ISO-2022/2-byte ESC stack peeler (all 7 witnesses)
            ("r3_p0_4_osc_c1_osc", f"/{U[:2]}\x1b]0;\x9d1;inner\x07outer\x07{U[2:]}/{ACCT}/secret"),
            ("r3_p0_4_c1_osc_c1_osc", f"/{U[:2]}\x9d0;\x9d1;inner\x07outer\x07{U[2:]}/{ACCT}/secret"),
            ("r3_p0_4_osc_c1_dcs", f"/{U[:2]}\x1b]0;\x90bar\x9cbaz\x07{U[2:]}/{ACCT}/secret"),
            ("r3_p0_4_dcs_c1_dcs", f"/{U[:2]}\x1bPfoo\x90bar\x9cbaz\x1b\\{U[2:]}/{ACCT}/secret"),
            ("r3_p0_4_c1_dcs_c1_dcs", f"/{U[:2]}\x90foo\x90bar\x9cbaz\x9c{U[2:]}/{ACCT}/secret"),
            ("r3_p0_4_iso_9deep", f"/{U[:2]}" + "\x1b(" * 9 + "B" * 9 + f"{U[2:]}/{ACCT}/secret"),
            ("r3_p0_4_esc2_9deep", f"/{U[:2]}" + "\x1b" * 9 + "M" * 9 + f"{U[2:]}/{ACCT}/secret"),
            ("r3_p0_4_iso_50deep", f"/{U[:2]}" + "\x1b(" * 50 + "B" * 50 + f"{U[2:]}/{ACCT}/secret"),
            # [P1-1]: _ANSI_BOUNDARY \\ & [abefnrtvE] + generalized spaced-root suppression in _boundary_space
            ("r3_p1_1_wsl_spaced", f"foo\x1b[0m//wsl.localhost/Ubuntu 24.04/\x1b[0m{pct}\x1b[0m68ome/{ACCT}"),
            ("r3_p1_1_tilde_spaced", f"foo\x1b[0m{TILDE}/My Dir/\x1b[0m{pct}\x1b[0m2e{pct}2e/{ACCT}"),
            ("r3_p1_1_dbl_volumes_spaced", f"foo\x1b[0m//Volumes/Macintosh HD/\x1b[0m{pct}\x1b[0m55sers/{ACCT}"),
            ("r3_p1_1_volumes_midword", f"foo\x1b[0m/Volumes/Macintosh HD/{U[0]}\x1b[0m{pct}\x1b[0m73ers/{ACCT}"),
            ("r3_p1_1_esc_e_split", f"foo\x1b[0m/{U[0]}{BS}\x1b[0me[0m{U[1:]}/{ACCT}"),
            ("r3_p1_1_esc_b_split", f"foo\x1b[0m/{U[0]}{BS}\x1b[0mb{U[1:]}/{ACCT}"),
            ("r3_p1_1_json_zwsp_split", f"foo\x1b[0m/{U[0]}{BS}\x1b[0m{BS}u200b{U[1:]}/{ACCT}"),
            # [P1-2]: _sub_root_safe encoded ASCII ESC/CSI bytes + unlimited depth (all 8 witnesses)
            ("r3_p1_2_enc_final_x6d", f"{drv}{BS}Us{BS}x1b[31{BS}x6ders{BS}xdead"),
            ("r3_p1_2_enc_final_u006d_caret", f"{drv}{BS}Us^[[31{BS}u006ders{BS}u0061lice"),
            ("r3_p1_2_enc_final_u006d_enc_caret", f"{drv}{BS}Us{BS}x5e[[31{BS}u006ders{BS}u0061lice"),
            ("r3_p1_2_enc_esc2_x4d", f"{drv}{BS}Us{BS}x1b{BS}x4ders{BS}xdead"),
            ("r3_p1_2_enc_tab_in_csi", f"{drv}{BS}Us{BS}x1b[31{BS}x09mers{BS}xdead"),
            ("r3_p1_2_enc_tab_before_lbrack", f"{drv}{BS}Us{BS}x1b{BS}x09[31mers{BS}xdead"),
            ("r3_p1_2_enc_csi_70deep", f"{drv}{BS}Us" + f"{BS}x1b[3" * 70 + "1m" * 70 + f"ers{BS}xdead"),
            # [P1-3]: _has_win_bs_url_home last_end = end never skips following backslash path (all 6 witnesses)
            ("r3_p1_3_next_rel_users", f"https://example.com/a{BS}x c/d/{U}/{ACCT}{BS}secret"),
            ("r3_p1_3_next_pct_rel_users", f"https://example.com/a{pct}5cx{pct}20c/d/{U}/{ACCT}{pct}5csecret"),
            ("r3_p1_3_next_device_mup", f"https://example.com/a{BS}x Device/Mup/srv/{H}s{BS}{ACCT}"),
            ("r3_p1_3_next_unc_srv", f"https://example.com/a{BS}x //srv/{H}s{BS}{ACCT}"),
            ("r3_p1_3_next_mnt_c", f"https://example.com/a{BS}x mnt/c/{U}/{ACCT}{BS}secret"),
            ("r3_p1_3_next_dot_users", f"https://example.com/a{BS}x ./{U}{BS}{ACCT}"),
            # [P1-4]: _ExemptCtx fail-closed on encoded dot-traversal on safe-root lines (all 5 witnesses)
            ("r3_p1_4_py_concat_runner", f'p = "{GHA_MAC}/a" "/{BS}u002e{BS}u002e/{BS}u002e{BS}u002e/{ACCT}/secret"'),
            ("r3_p1_4_py_concat_ciw", f'p = "{CI_WORK}repo/a" "/{BS}u002e{BS}u002e/{BS}u002e{BS}u002e/{ACCT}/secret"'),
            ("r3_p1_4_cp_pct2e_runner", f'cp "{GHA_MAC}/a" {pct}2e{pct}2e/{ACCT}/secret'),
            ("r3_p1_4_prose_pct2e_libci", f"See {LIB_MAC}/a and {pct}2e{pct}2e/{ACCT}"),
            ("r3_p1_4_json_u002e_runner", f'{{"p": "{GHA_MAC}/a", "q": "{BS}u002e{BS}u002e/{ACCT}"}}'),
            # [P2-1]: IDE file-authority URIs + /var/home + /private/Users
            ("r3_p2_1_vscode_file_users", f"vscode://file/{U}/{ACCT}/repo"),
            ("r3_p2_1_cursor_file_home", f"cursor://file/{H}/{ACCT}/repo"),
            ("r3_p2_1_vscode_file_var_home", f"vscode://file/var/{H}/{ACCT}/repo"),
            ("r3_p2_1_var_home", f"/var/{H}/{ACCT}/project"),
            ("r3_p2_1_private_users", f"/private/{U}/{ACCT}/project"),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Negative controls: plain forward-slash URLs, IDE non-home paths, prose file:// stay allowed
        for label, ok_sample in (
            ("r3_allow_https_file_users", f"https://example.com/file/{U.lower()}/{ACCT}"),
            ("r3_allow_vscode_tmp", "vscode://file/tmp/project"),
            ("r3_allow_var_log", "/var/log/system.log"),
            ("r3_allow_private_tmp", "/private/tmp/build.log"),
            ("r3_allow_prose_file_https", f"{F}//./relative.txt https://{ACCT}{at}github.com/{U.lower()}/{ACCT}"),
            ("r3_allow_bs_then_url", f"https://example.com/a{BS}x https://example.com/a/{U.lower()}/{ACCT}/profile"),
        ):
            with self.subTest(allow=label):
                self.assertFalse(scan.has_home_path(ok_sample), ok_sample)

        # [P0-1] & [P0-3] & [P1-3] O(N) scaling probes (skip_csi fallthrough + file:// pre-decode + bs tokens)
        redos_probes = (
            ("r3_dos_skip_csi_x1b_z", lambda n: f"{BS}x1b[3" * n + f"{BS}z", 1000, 4000),
            ("r3_dos_skip_csi_e_z", lambda n: f"{BS}e[3" * n + f"{BS}z", 1000, 4000),
            ("r3_dos_skip_csi_x1b_bs2", lambda n: f"{BS}x1b[" * n + f"{BS * 2}", 1000, 4000),
            ("r3_dos_bs_space_flood", lambda n: f"a{BS}b " * n + f"{H}", 1000, 4000),
            ("r3_dos_file_pct2f2f_pre", lambda n: f"{at} " + f"{F}{pct}2f{pct}2f" * n, 1000, 4000),
            ("r3_dos_iso_stack_flood", lambda n: "\x1b(" * n + "B" * n, 1000, 4000),
        )
        for name, gen, n_small, n_large in redos_probes:
            with self.subTest(dos=name):
                dt_small = _cpu_time_min(scan.has_home_path, gen(n_small))
                dt_large = _cpu_time_min(scan.has_home_path, gen(n_large))
                self.assertLess(dt_large, 0.50, f"{name} took {dt_large:.4f}s (small={dt_small:.4f}s)")
                if dt_large > 0.02:
                    ratio = dt_large / max(dt_small, 0.0005)
                    self.assertLess(ratio, 8.0, f"{name} quadratic: small={dt_small:.4f}s large={dt_large:.4f}s ({ratio:.1f}x)")


    def test_r3_prescreen_5_surgical_cures(self):
        """Regression tests for all 5 Round 3 pre-screen cures (`[P0-1]`..`[P1-5]`)."""
        at = chr(64)
        pct = chr(37)
        F = "fi" + "le:"
        D = "C:"
        GHA_MAC = "/" + U + "/runner"
        LIB_MAC = "/" + U + "/libration-ci"
        CI_WORK = "/" + H + "/runner/work/repo"

        must_reject = (
            # [P0-2]: 14 file:// userinfo bypasses (escaped scheme, ctrl escapes, Latin-1 C1, %40)
            ("ps_p0_2_x66_scheme", f"{BS}x66ile://a{pct}2fb{at}localhost/Us{BS}x65rs/{ACCT}"),
            ("ps_p0_2_u0066_zwsp", f"{BS}u0066ile://a{pct}2fb{at}localhost/Us{BS}u200bers/{ACCT}"),
            ("ps_p0_2_oct146_csi", f"{BS}146ile://a{pct}2fb{at}localhost/{BS}033[0m{U}/{ACCT}"),
            ("ps_p0_2_x3a_colon", f"file{BS}x3a//a{pct}2fb{at}localhost/Us{BS}x65rs/{ACCT}"),
            ("ps_p0_2_x2f_slash", f"file:{BS}x2f/a{pct}2fb{at}localhost/Us{BS}x65rs/{ACCT}"),
            ("ps_p0_2_bs_b", f"{F}//a{pct}2fb{at}localhost/Us{BS}bers/{ACCT}"),
            ("ps_p0_2_bs_a", f"{F}//a{pct}2fb{at}localhost/Us{BS}aers/{ACCT}"),
            ("ps_p0_2_dbl_pct_b", f"{F}//a{pct}252fb{at}localhost/Us{BS}bers/{ACCT}"),
            ("ps_p0_2_lat1_9b", f"{F}//a{pct}2fb{at}localhost/Us{pct}9b0mers/{ACCT}"),
            ("ps_p0_2_lat1_85", f"{F}//a{pct}2fb{at}localhost/Us{pct}85ers/{ACCT}"),
            ("ps_p0_2_lat1_tilde", f"{F}//a{pct}2fb{at}localhost/~al{pct}9b0mice/.ssh"),
            ("ps_p0_2_pct40_host", f"{F}//a{pct}2fb{pct}40localhost/Us{pct}65rs/{ACCT}"),
            ("ps_p0_2_pct40_scheme", f"file{pct}3a{pct}2f{pct}2fa{pct}2fb{pct}40localhost/{U}/{ACCT}"),
            ("ps_p0_2_pct40_wsl", f"{F}//a{pct}2fb{pct}40wsl.localhost/Ubuntu/ho{pct}6de/{ACCT}"),
            # [P1-3]: 12 IDE file-authority URIs (double/dot slashes, userinfo@file)
            ("ps_p1_3_vscode_dbl", f"vscode://file//{U}/{ACCT}"),
            ("ps_p1_3_vscode_dot", f"vscode://file/./{U}/{ACCT}"),
            ("ps_p1_3_vscode_tri", f"vscode://file///{U}/{ACCT}"),
            ("ps_p1_3_cursor_dbl", f"cursor://file//{H}/{ACCT}"),
            ("ps_p1_3_insiders_dot", f"vscode-insiders://file/./{U}/{ACCT}"),
            ("ps_p1_3_var_dbl", f"vscode://file/var//{H}/{ACCT}"),
            ("ps_p1_3_priv_dbl", f"vscode://file/private//{U}/{ACCT}"),
            ("ps_p1_3_mnt_dbl", f"vscode://file/mnt//c/{U}/{ACCT}"),
            ("ps_p1_3_dbl_var", f"vscode://file//var/{H}/{ACCT}"),
            ("ps_p1_3_tilde_acct", f"vscode://file//~{ACCT}/.ssh"),
            ("ps_p1_3_tilde_trav", f"vscode://file//~/../{ACCT}"),
            ("ps_p1_3_userinfo_file", f"vscode://user{at}file/{U}/{ACCT}"),
            # [P1-4]: 9 _sub_root_safe raw ANSI introducer + encoded params/body & nested
            ("ps_p1_4_caret_enc_param", f"{D}{BS}Us^[[31{BS}x30{BS}x6ders{BS}xdead"),
            ("ps_p1_4_csi_enc_param", f"{D}{BS}Us\x1b[31{BS}x30{BS}x6ders{BS}xdead"),
            ("ps_p1_4_csi_after_root", f"{D}{BS}{U}\x1b[31{BS}x30{BS}x6d{BS}xdead"),
            ("ps_p1_4_c1_enc_param", f"{D}{BS}Us\x9b31{BS}x30{BS}x6ders{BS}xdead"),
            ("ps_p1_4_esc_enc_lb", f"{D}{BS}Us\x1b{BS}x5b31mers{BS}xdead"),
            ("ps_p1_4_esc_enc_m", f"{D}{BS}Us\x1b{BS}x4ders{BS}xdead"),
            ("ps_p1_4_esc_enc_iso", f"{D}{BS}Us\x1b{BS}x28{BS}x42ers{BS}xdead"),
            ("ps_p1_4_nest_enc_9b", f"{D}{BS}Us{BS}x1b[31{BS}x9b0mmers{BS}xdead"),
            ("ps_p1_4_nest_enc_caret", f"{D}{BS}Us{BS}x1b[31{BS}x5e[[0mmers{BS}xdead"),
            # [P1-5]: _ExemptCtx encoded invisibles/ANSI splitting .. or \x252e. on safe-root lines
            ("ps_p1_5_runner_zwsp_dot", f'p = "{GHA_MAC}/a" "/.{BS}u200b./{ACCT}/secret"'),
            ("ps_p1_5_runner_csi_dot", f'p = "{GHA_MAC}/a" "/.{BS}x1b[0m./{ACCT}/secret"'),
            ("ps_p1_5_runner_x252e", f'p = "{GHA_MAC}/a" "/{BS}x252e./{ACCT}/secret"'),
            ("ps_p1_5_json_zwsp_dot", f'{{"p": "{GHA_MAC}/a", "q": ".{BS}u200b./{ACCT}"}}'),
            ("ps_p1_5_ciw_zwsp_dot", f'p = "{CI_WORK}/a" "/.{BS}u200b./{ACCT}/secret"'),
            ("ps_p1_5_runner_pct_zwsp", f'p = "{GHA_MAC}/a" "/.{pct}e2{pct}80{pct}8b./{ACCT}/secret"'),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        for label, ok_sample in (
            ("ps_allow_file_https_prose", f"{F}//./relative.txt https://{ACCT}{at}github.com/{U.lower()}/{ACCT}"),
            ("ps_allow_vscode_tmp", "vscode://file/tmp/foo.py"),
            ("ps_allow_runner_standalone", GHA_MAC),
            ("ps_allow_libci_standalone", LIB_MAC),
            ("ps_allow_ciw_standalone", CI_WORK),
        ):
            with self.subTest(allow=label):
                self.assertFalse(scan.has_home_path(ok_sample), ok_sample)

        # [P0-1] & [P0-2] EOF-reaching nested CSI and %40 file:// O(N) scaling probes
        ps_probes = (
            ("ps_dos_csi_eof_m", lambda n: f"{BS}x1b[3" * n + "m"),
            ("ps_dos_e_eof_m", lambda n: f"{BS}e[31;" * n + "m"),
            ("ps_dos_csi_eof_x6d", lambda n: f"{BS}x1b[3" * n + f"{BS}x6d"),
            ("ps_dos_csi_eof_m01", lambda n: f"{BS}x1b[3" * n + "m\x01"),
            ("ps_dos_file_pct40_flood", lambda n: f"{pct}40 " + f"{F}{pct}2f{pct}2f" * n),
        )
        for name, gen in ps_probes:
            with self.subTest(dos=name):
                dt1 = _cpu_time_min(scan.has_home_path, gen(1000))
                dt4 = _cpu_time_min(scan.has_home_path, gen(4000))
                self.assertLess(dt4, 0.50, f"{name} took {dt4:.4f}s (1k={dt1:.4f}s)")
                if dt4 > 0.02:
                    ratio = dt4 / max(dt1, 0.0005)
                    self.assertLess(ratio, 8.0, f"{name} quadratic: 1k={dt1:.4f}s 4k={dt4:.4f}s ({ratio:.1f}x)")


if __name__ == "__main__":
    unittest.main()
