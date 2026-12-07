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
                self.assertLess(dt200, 1.0, f"{name} 200KB took {dt200:.3f}s")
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
                self.assertLess(ts[3], 0.5, f"{name} 64KB took {ts[3]:.3f}s")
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
                self.assertLess(t64, 0.5, f"{name} 64KB took {t64:.3f}s")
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
                self.assertLess(t64, 1.5, f"{name} 64KB took {t64:.3f}s")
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
                self.assertLess(t64, 1.5, f"{name} 64KB took {t64:.3f}s")
                if t64 > 0.005:
                    self.assertLess(
                        t64 / max(t4, 0.0002), 40.0,
                        f"{name} superlinear: 4KB={t4:.4f}s 64KB={t64:.4f}s",
                    )


if __name__ == "__main__":
    unittest.main()
