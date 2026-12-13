#!/usr/bin/env python3
"""road/test_scan_attack_2404_r2_v2.py: independent adversarial witness tests for PR #2404 Round 2
(`road/scan.py` clean-slate O(N) home-path scanner, Founder Ruling E2).

Covers 5 blocking defects strictly inside Founder Ruling E2's documented threat-model boundary:
  1. Combinatorial Stage 1 x Stage 2 amplification DoS (~17,700x redundant full-line scans;
     a single 4KB line takes >4s instead of <0.05s in has_home_path() and shown()).
  2. Stage 1 _ANSI_TOKEN_RE greedy line-blinding, _ANSI_BOUNDARY root omissions, and C0/C1
     control gaps (NEL split and CR/TAB inside CSI sequences).
  3. Stage 2 -> Stage 1 -> Stage 2 blind spot: encoded invisibles/ANSI (%E2%80%8B, %00,
     \\u200b, \\x00, \\x1b[31m) inside percent-escapes, string escapes, or UTF-16 surrogates.
  4. Stage 3 cross-platform root & URI bypasses: mixed forward/backslash roots, Windows
     backslash tilde paths, file-URI tilde roots, multi-segment NT Device / Mup-WSL / WebDAV
     UNC paths, colon-delimited WSL UNC, and URL-embedded UNC paths.
  5. Stage 4 raw_safe_tokens set-lookup poisoning: pairing a clean runner root with an
     obfuscated (percent- or escape-encoded) copy on the same line silently exempts the
     obfuscated path in both has_home_path() and shown().

Fictional data only; standard library only; runs on Python 3.12+ and 3.14+."""
import os
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decide  # noqa: E402
import scan  # noqa: E402

ACCT = "fictional-nora-r2v2"
U = "Us" + "ers"
H = "ho" + "me"
PCT_U = "%55" + "sers"
PCT_H = "%68" + "ome"
F = "fi" + "le:"
BS = chr(92)
TILDE = "~"
GHA_MAC = "/".join(("", "Users", "runner"))
LIB_MAC = "/".join(("", "Users", "libration-ci"))
CI_WORK = "/".join(("", "home", "runner", "work", ""))
SHA = "d" * 40


def _cpu_time_min(fn, arg, trials=2):
    best = float("inf")
    for _ in range(trials):
        t0 = time.process_time()
        fn(arg)
        dt = time.process_time() - t0
        if dt < best:
            best = dt
    return best


class ScanAttack2404R2V2(unittest.TestCase):
    def test_finding1_stage1_stage2_combinatorial_amplification_dos(self):
        """FINDING 1 (road/scan.py:230-289, 412-459): has_home_path() runs _check_stage2()
        independently on every un-deduplicated _strip_variants() output and re-invokes
        _strip_variants() on every decoded step, causing ~17,700x amplification (~4.4s on a
        single 4KB line instead of <0.05s)."""
        prefix = f"\x85\u200b\x07\x9ca\x1b[3\x1b[3\x1b[3\x1b[31m1m1m1m/{U}\x1b[0mx\x1b"
        unit = f"{BS * 4}x1b[31m{BS * 4}u200b%25255cx1b%25255b0m%252507%252585"
        s4k = (prefix + unit * (4096 // len(unit) + 1))[:4096]
        dt_scan = _cpu_time_min(scan.has_home_path, s4k, trials=2)
        self.assertLess(
            dt_scan, 0.5,
            f"has_home_path(4KB) took {dt_scan:.3f}s (expected <0.5s; combinatorial amplification DoS)",
        )
        s2k = s4k[:2048]
        dt_shown = _cpu_time_min(lambda s: scan.shown(s, ""), s2k, trials=1)
        self.assertLess(
            dt_shown, 0.5,
            f"shown(2KB) took {dt_shown:.3f}s (expected <0.5s; combinatorial amplification DoS)",
        )

    def test_finding2_stage1_ansi_line_blinding_boundary_gaps_and_c0_c1_controls(self):
        """FINDING 2 (road/scan.py:61-72, 212-235): _ANSI_TOKEN_RE blinds _ANSI_BOUNDARY for
        the rest of the line after any ANSI-colored Volumes or WSL token; _ANSI_BOUNDARY omits
        dot-prefixed, Windows drive-relative, and GLOBALROOT roots; NEL splits bypass because
        NEL is replaced with space; and VT100 CR/TAB inside CSI sequences bypass."""
        cases = (
            ("ANSI Volumes blinds rest of line", f"a\x1b[31m/Volumes/Safe/doc b\x1b[31m/{U}\x1b[0m/{ACCT}/secret"),
            ("ANSI WSL blinds rest of line", f"a\x1b[31m//wsl.localhost/Ubuntu/opt b\x1b[31m/{H}\x1b[0m/{ACCT}/secret"),
            ("ANSI NT UNC WSL spaced over-split", f"foo\x1b[31m{BS * 2}?{BS}UNC{BS}wsl.localhost{BS}Ubuntu 24.04\x1b[0m{BS}{H}{BS}{ACCT}"),
            ("ANSI dual dot Users", f"foo\x1b[31m/./{U}\x1b[0m/{ACCT}/secret"),
            ("ANSI dual dot home", f"foo\x1b[31m/./{H}\x1b[0m/{ACCT}/secret"),
            ("ANSI dual mixed dot Users", f"foo\x1b[31m/.{BS}{U}\x1b[0m{BS}{ACCT}{BS}secret"),
            ("ANSI dual drive-relative Users", f"foo\x1b[31mC:{U}\x1b[0m/{ACCT}/secret"),
            ("ANSI dual drive-relative dot Users", f"foo\x1b[31mC:.{BS}{U}\x1b[0m{BS}{ACCT}{BS}secret"),
            ("ANSI dual GLOBALROOT Device", f"foo\x1b[31m{BS}GLOBALROOT{BS}Device{BS}HarddiskVolume3{BS}{U}\x1b[0m{BS}{ACCT}"),
            ("C1 NEL split Users", f"/{U[0]}\x85{U[1:]}/{ACCT}/secret"),
            ("C1 NEL inside CSI", f"foo\x1b[\x8531m/{U}/{ACCT}/secret"),
            ("VT100 CR inside CSI prefix", f"foo\x1b[31\rm/{U}/{ACCT}/secret"),
            ("VT100 CR inside CSI split", f"/{U[0]}\x1b[31\rm{U[1:]}/{ACCT}/secret"),
            ("VT100 TAB inside CSI prefix", f"foo\x1b[31\tm/{U}/{ACCT}/secret"),
            ("VT100 TAB inside CSI split", f"/{U[0]}\x1b[31\tm{U[1:]}/{ACCT}/secret"),
            ("C1 CSI with TAB inside", f"foo\x9b31\tm/{U}/{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Reach outside the guard through scan_change() and decide.attack().
        payload = f"a\x1b[31m/Volumes/Safe/doc b\x1b[31m/{U}\x1b[0m/{ACCT}/secret"
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "log.txt"), "w", encoding="utf-8") as fh:
                fh.write(payload + "\n")
            found = scan.scan_change(tmp, [("A", "log.txt")], [payload])
            self.assertEqual(len(found), 2, found)
            self.assertNotIn(ACCT, "\n".join(found))

        st = [{
            "context": "attack",
            "state": "failure",
            "description": payload,
            "creator": {"login": "reviewer-bot"},
            "url": f"https://api.github.com/repos/o/r/statuses/{SHA}",
        }]
        _ok, summary = decide.attack(True, False, st, ("", True), SHA, "maker")
        self.assertNotIn(ACCT, summary)
        self.assertIn("[redacted home-directory path]", summary)

    def test_finding3_stage2_to_stage1_to_stage2_encoded_invisibles_inside_encodings(self):
        """FINDING 3 (road/scan.py:406-459): Stage 2 decoding strips invisibles via
        _check_with_strips() but never re-runs Stage 2 decoding on the stripped output, so
        encoded ZWSP/NUL/ANSI inside %XX, string escapes, or UTF-16 surrogates bypass."""
        cases = (
            ("pct ZWSP inside %2f", f"%2%E2%80%8Bf{U}%2%E2%80%8Bf{ACCT}%2%E2%80%8Bfsecret"),
            ("pct ZWSP inside %55", f"/%5%E2%80%8B5sers/{ACCT}/secret"),
            ("pct NUL inside %2f", f"%2%00f{U}%2%00f{ACCT}%2%00fsecret"),
            ("pct ANSI inside %2f", f"%2%1b%5b31mf{U}%2%1b%5b0mf{ACCT}"),
            ("esc ZWSP inside %2f", f"%2{BS}u200bf{U}%2{BS}u200bf{ACCT}"),
            ("esc NUL inside %2f", f"%2{BS}x00f{U}%2{BS}x00f{ACCT}"),
            ("esc ANSI inside %2f", f"%2{BS}x1b[31mf{U}%2{BS}x1b[0mf{ACCT}"),
            ("esc ZWSP inside \\u002f", f"{BS}u00{BS}u200b2f{U}{BS}u00{BS}u200b2f{ACCT}"),
            ("esc NUL inside \\x2f", f"{BS}x2{BS}x00f{U}{BS}x2{BS}x00f{ACCT}"),
            ("pct ZWSP inside \\u002f", f"{BS}u00%E2%80%8B2f{U}{BS}u00%E2%80%8B2f{ACCT}"),
            ("esc ZWSP between surrogates", f"/{U[0]}{BS}udb40{BS}u200b{BS}udc01{U[1:]}/{ACCT}/secret"),
            ("pct ZWSP between surrogates", f"/{U[0]}{BS}udb40%E2%80%8B{BS}udc01{U[1:]}/{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        payload = f"%2%E2%80%8Bf{U}%2%E2%80%8Bf{ACCT}%2%E2%80%8Bfsecret"
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "uri.txt"), "w", encoding="utf-8") as fh:
                fh.write(payload + "\n")
            found = scan.scan_change(tmp, [("A", "uri.txt")], [payload])
            self.assertEqual(len(found), 2, found)
            self.assertNotIn(ACCT, "\n".join(found))

    def test_finding4_stage3_mixed_slashes_win_tilde_file_tilde_and_nt_unc_bypasses(self):
        """FINDING 4 (road/scan.py:88-150): PATH_START misses mixed forward/backslash roots
        without dot segments, Windows backslash tilde paths, file-URI tilde roots, multi-segment
        NT Device / Mup-WSL / WebDAV UNC roots, colon-delimited WSL UNC, and URL-embedded UNC."""
        cases = (
            ("mixed slash-Users-bs", f"/{U}{BS}{ACCT}{BS}secret"),
            ("mixed slash-Users-dot-bs", f"/{U}{BS}.{BS}{ACCT}{BS}secret"),
            ("mixed slash-home-bs", f"/{H}{BS}{ACCT}{BS}secret"),
            ("mixed bs-home-bs", f"{BS}{H}{BS}{ACCT}{BS}secret"),
            ("mixed dot-home-bs", f"/.{BS}{H}{BS}{ACCT}{BS}secret"),
            ("mixed bs-dot-home-slash", f"{BS}./{H}/{ACCT}/secret"),
            ("mixed WSL mnt Users-bs", f"/mnt/c/{U}{BS}{ACCT}{BS}secret"),
            ("mixed GitBash c-Users-bs", f"/c/{U}{BS}{ACCT}{BS}secret"),
            ("mixed Cygdrive Users-bs", f"/cygdrive/c/{U}{BS}{ACCT}{BS}secret"),
            ("Windows tilde parent", f"{TILDE}{BS}..{BS}{ACCT}{BS}secret"),
            ("mixed tilde parent slash-bs", f"{TILDE}/..{BS}{ACCT}{BS}secret"),
            ("mixed tilde parent bs-slash", f"{TILDE}{BS}../{ACCT}/secret"),
            ("Windows tilde dotfile", f"{TILDE}{ACCT}{BS}.ssh{BS}id_rsa"),
            ("Windows tilde file", f"{TILDE}{ACCT}{BS}secret.txt"),
            ("Markdown escaped tilde", f"{BS}{TILDE}{ACCT}/secret.txt"),
            ("file URI tilde user", f"{F}///{TILDE}{ACCT}/secret.txt"),
            ("file URI tilde parent", f"{F}///{TILDE}/../{ACCT}/secret"),
            ("NT Device Harddisk0 Partition1", f"{BS}Device{BS}Harddisk0{BS}Partition1{BS}{U}{BS}{ACCT}{BS}secret"),
            ("NT GLOBALROOT Harddisk0 Partition1", f"{BS * 2}?{BS}GLOBALROOT{BS}Device{BS}Harddisk0{BS}Partition1{BS}{U}{BS}{ACCT}"),
            ("NT Device Mup WSL", f"{BS}Device{BS}Mup{BS}wsl.localhost{BS}Ubuntu{BS}{H}{BS}{ACCT}"),
            ("UNC WebDAV @SSL host", f"{BS * 2}fileserver@SSL{BS}{U}{BS}{ACCT}{BS}secret"),
            ("colon WSL UNC", f"PATH=/bin://wsl.localhost/Ubuntu/{H}/{ACCT}/bin"),
            ("URL-embedded UNC", f"https://example.com/a/{BS * 2}server{BS}{U}{BS}{ACCT}"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Negative controls must stay allowed.
        for ok_sample in (
            f"https://example.edu/{TILDE}{ACCT}/notes.txt",
            f"https://example.com/{U.lower()}/{ACCT}/profile",
            "/".join(("docs", U, ACCT, "notes.txt")),
            f"{TILDE}/Work/repo/file.py",
        ):
            with self.subTest(allow=ok_sample):
                self.assertFalse(scan.has_home_path(ok_sample), ok_sample)

    def test_finding5_stage4_raw_safe_tokens_poisoning_exempts_obfuscated_runner(self):
        """FINDING 5 (road/scan.py:355-356, 396-404, 412-434, 453-455): _collect_raw_safe_tokens()
        tracks only a set of literal strings, not positions or counts, so placing a clean runner
        root on the same line silently exempts obfuscated copies of that runner root."""
        cases = (
            ("GHA runner + pct obfuscated copy", f"{GHA_MAC}/a /{PCT_U}/runner/a"),
            ("GHA runner + hex-escaped copy", f"{GHA_MAC}/a {BS}x2f{U}{BS}x2frunner{BS}x2fa"),
            ("lib-ci + unicode-escaped copy", f"{LIB_MAC}/a {BS}u002f{U}{BS}u002flibration-ci{BS}u002fa"),
            ("CI work + pct obfuscated copy", f"{CI_WORK}a /{PCT_H}/runner/work/a"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Negative controls: benign trailing escape or unrelated https %20 on clean runner line.
        for ok_sample in (
            f'{{"p": "{LIB_MAC}/stage-macos.sh{BS}n"}}',
            f"See `{LIB_MAC}/a` and https://example.com/a%20b",
        ):
            with self.subTest(allow=ok_sample):
                self.assertFalse(scan.has_home_path(ok_sample), ok_sample)


if __name__ == "__main__":
    unittest.main()
