#!/usr/bin/env python3
"""road/test_scan_attack_2404_r1_v1.py: adversarial witnesses for PR #2404 (`road/scan.py`)
within the Founder Ruling E2 threat-model boundary.

Each test targets a distinct BLOCKING defect on commit 64db9b45a637c3e62dc0542ec56fca421601ccc8:
  1. Colon-delimited personal paths (PATH, PYTHONPATH, docker -v, scp, YAML/log, GHA ::notice::,
     colon-prefixed UNC/WSL, and CI-workspace + personal PATH) bypass has_home_path/shown/decide.
  2. Exact quadratic O(N^2) CPU and O(N^2) heap memory blowup on colon-joined exempt runner roots
     in Stage 4 (_safe_match_end / _is_safe_exempt / _collect_raw_safe_tokens) and Stage 5 shown().
  3. Stage 1 / Stage 2 pipeline ordering bypass: ANSI or invisible Unicode splitting percent or
     string escapes, and percent-encoded string escapes.
  4. _NON_FILE_URL consumes the slash preceding embedded Windows drive paths,
     breaking its own negative lookahead and home_w.
  5. Tilde home-path gaps: double slashes, underscore/Unicode usernames (E2/P0-2 parity), and
     backslash parent traversal.
  6. Stage 1 _ANSI_BOUNDARY gaps (GLOBALROOT, single-dot/single-query NT prefixes), Stage 3
     mixed-slash & Markdown-delimiter gaps, and Stage 4 obfuscated duplicate runner bypass.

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

ACCT = "fictional-alice-2404"
U = "Us" + "ers"
H = "ho" + "me"
BS = chr(92)
PCT = chr(37)
ESC = chr(27)
ZWSP = chr(0x200B)
TILDE = "~"
GHA_MAC = "/".join(("", U, "runner"))
LIB_MAC = "/".join(("", U, "libration-ci"))
CI_WORK = "/".join(("", H, "runner", "work", ""))
SHA = "b" * 40


def _cpu_time_min(fn, arg, trials=3):
    best = float("inf")
    for _ in range(trials):
        t0 = time.process_time()
        fn(arg)
        dt = time.process_time() - t0
        if dt < best:
            best = dt
    return best


class ScanAttack2404R1V1(unittest.TestCase):
    def test_finding1_colon_delimited_home_paths_rejected_and_redacted(self):
        cases = (
            ("PATH POSIX U", f"PATH=/usr/bin:/{U}/{ACCT}/.local/bin"),
            ("PATH POSIX H", f"PATH=/usr/bin:/{H}/{ACCT}/.local/bin"),
            ("PYTHONPATH H", f"PYTHONPATH=/opt/lib:/{H}/{ACCT}/src"),
            ("docker -v", f"docker run -v /app:/{U}/{ACCT}/data"),
            ("scp remote", f"scp server:/{H}/{ACCT}/secret.txt ."),
            ("yaml key:path", f"home_dir:/{U}/{ACCT}/repo"),
            ("GHA notice cmd", f"::notice::/{U}/{ACCT}/secret.txt"),
            ("PATH APFS", f"PATH=/bin:/System/Volumes/Data/{U}/{ACCT}/bin"),
            ("PATH Volumes", f"PATH=/bin:/Volumes/Macintosh HD/{U}/{ACCT}/bin"),
            ("PATH WSL mnt", f"PATH=/bin:/mnt/c/{U}/{ACCT}/bin"),
            ("PATH cygdrive", f"PATH=/bin:/cygdrive/c/{U}/{ACCT}/bin"),
            ("PATH Git Bash", f"PATH=/bin:/c/{U}/{ACCT}/bin"),
            ("colon UNC", f"share:{BS * 2}fileserver{BS}{U}{BS}{ACCT}{BS}secret"),
            ("colon WSL UNC", f"path:{BS * 2}wsl.localhost{BS}Ubuntu{BS}{H}{BS}{ACCT}"),
            ("PATH CI+personal", f"PATH={CI_WORK}repo/bin:/{U}/{ACCT}/.local/bin"),
            ("PATH GHA+personal", f"PATH={GHA_MAC}/bin:/{U}/{ACCT}/.local/bin"),
            ("colon ANSI split", f"err:{ESC}[31m/{U[0]}{ESC}[0m{U[1:]}/{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), label)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", label)

        # shown() with also="" must not mask CI_WORK while leaking the personal path.
        with self.subTest(case="shown CI_WORK+personal also=''"):
            ci_plus_personal = f"PATH={CI_WORK}repo/bin:/{U}/{ACCT}/.local/bin"
            self.assertEqual(scan.shown(ci_plus_personal, ""), "[redacted home-directory path]")

        # scan_change() must catch colon-delimited paths in files and commit messages.
        with self.subTest(case="scan_change colon file+msg"):
            with tempfile.TemporaryDirectory() as tmp:
                with open(os.path.join(tmp, "env.txt"), "w", encoding="utf-8") as fh:
                    fh.write(f"PATH=/usr/bin:/{U}/{ACCT}/.local/bin\n")
                found = scan.scan_change(
                    tmp,
                    [("A", "env.txt")],
                    [f"fix PATH=/usr/bin:/{H}/{ACCT}/bin"],
                )
                self.assertEqual(len(found), 2, found)
                self.assertNotIn(ACCT, "\n".join(found))

        # decide.attack() routes status descriptions through scan.shown().
        with self.subTest(case="decide.attack colon status"):
            st = [{
                "context": "attack",
                "state": "failure",
                "description": f"failed PATH=/usr/bin:/{U}/{ACCT}/.local/bin",
                "creator": {"login": "reviewer-bot"},
                "url": f"https://api.github.com/repos/o/r/statuses/{SHA}",
            }]
            _ok, summary = decide.attack(True, False, st, ("", True), SHA, "maker")
            self.assertNotIn(ACCT, summary)
            self.assertIn("[redacted home-directory path]", summary)

        # Safe HTTP/HTTPS URL controls must remain allowed.
        self.assertFalse(scan.has_home_path("https://example.com/users/bar"))
        self.assertFalse(scan.has_home_path("http://example.com/home/bar"))

    def test_finding2_colon_joined_exempt_roots_stay_linear_time_and_memory(self):
        # Deterministic O(N) peak-memory check (machine-speed independent) via public API:
        # On 64db9b4, repeated colon-joined exempt roots + benign percent token allocate
        # >10 MB (>600x input size) for a 16.8 KB single-line input.
        with self.subTest(perf="colon_runner_pct_heap"):
            payload = (GHA_MAC + ":") * 1200 + f" {PCT}20"
            tracemalloc.start()
            try:
                scan.has_home_path(payload)
                _cur, peak = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
            self.assertLess(
                peak,
                2_000_000,
                f"quadratic heap blowup on {len(payload)}B input: peak={peak:,}B ({peak / len(payload):.1f}x)",
            )

        # Strict O(N) CPU scaling across 4KB -> 16KB -> 32KB -> 64KB (same methodology as
        # road/test_scan_home_path.py).
        for name, fn, unit in (
            ("colon_runner_has", scan.has_home_path, GHA_MAC + ":"),
            ("colon_ci_has", scan.has_home_path, CI_WORK + ":"),
            ("colon_ci_shown", lambda s: scan.shown(s, ""), CI_WORK + ":"),
        ):
            with self.subTest(perf=name):
                ts = [
                    _cpu_time_min(fn, unit * max(1, (kb * 1024) // len(unit)))
                    for kb in (4, 16, 32, 64)
                ]
                self.assertLess(ts[3], 0.5, f"{name} 64KB took {ts[3]:.3f}s")
                if ts[3] > 0.005:
                    self.assertLess(
                        ts[3] / max(ts[1], 0.0002),
                        8.0,
                        f"{name} superlinear: 4KB={ts[0]:.4f}s 16KB={ts[1]:.4f}s 32KB={ts[2]:.4f}s 64KB={ts[3]:.4f}s",
                    )

    def test_finding3_stage1_stage2_composition_and_percent_encoded_escapes(self):
        cases = (
            ("ZWSP inside pct55", f"/{PCT}5{ZWSP}5{U[1:]}/{ACCT}/secret"),
            ("ZWSP inside pct2f", f"{PCT}2{ZWSP}f{U}/{ACCT}/secret"),
            ("ANSI inside pct55", f"/{PCT}{ESC}[0m55{U[1:]}/{ACCT}/secret"),
            ("ANSI inside pct2f", f"{PCT}{ESC}[31m2f{ESC}[0m{U}/{ACCT}/secret"),
            ("ZWSP inside u002f", f"{BS}u002{ZWSP}f{U}{BS}u002f{ACCT}/secret"),
            ("ANSI inside u0055", f"/{BS}u00{ESC}[0m55{U[1:]}/{ACCT}/secret"),
            ("ZWSP inside x2f", f"{BS}x2{ZWSP}f{U}/{ACCT}/secret"),
            ("ZWSP inside N-SOLIDUS", f"{BS}N{{SOLI{ZWSP}DUS}}{U}/{ACCT}/secret"),
            ("pct5C then u002f", f"{PCT}5Cu002f{U}{PCT}5Cu002f{ACCT}/secret"),
            ("pct5C then u0055", f"/{PCT}5Cu0055{U[1:]}/{ACCT}/secret"),
            ("pct5C then x2f", f"{PCT}5Cx2f{U}{PCT}5Cx2f{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), label)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", label)

    def test_finding4_non_file_url_embedded_windows_drive_path(self):
        cases = (
            ("https path C:/U", f"https://example.com/a/C:/{U}/{ACCT}"),
            ("https path c:/U", f"https://example.com/a/c:/{U}/{ACCT}/secret"),
            ("https userinfo C:/U", f"https://C:/{U}/{ACCT}@example.com/x"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), label)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", label)

    def test_finding5_tilde_double_slash_unicode_underscore_and_backslash_traversal(self):
        cases = (
            ("tilde double slash", f"{TILDE}{ACCT}//secret.txt"),
            ("tilde double slash dotfile", f"{TILDE}{ACCT}//.ssh/id_rsa"),
            ("tilde underscore user", f"{TILDE}_{ACCT}/secret.txt"),
            ("tilde CJK user", f"{TILDE}\u5f20\u4e09/notes.txt"),
            ("tilde Latin-ext user", f"{TILDE}\u00e9toile/notes.txt"),
            ("tilde backslash traversal", f"{TILDE}{BS}..{BS}{ACCT}{BS}secret"),
            ("tilde mixed slash traversal", f"{TILDE}/..{BS}{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), label)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", label)

        # Safe tilde controls must remain allowed.
        for safe in (
            f"{TILDE}/Work/repo/file.py",
            "(~prompt/4 tokens)",
            f"https://example.edu/{TILDE}{ACCT}/notes.txt",
        ):
            with self.subTest(allow=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

    def test_finding6_ansi_nt_boundaries_mixed_slashes_markdown_delims_and_obfuscated_runner_dup(self):
        cases = (
            ("ANSI GLOBALROOT", f"foo{ESC}[31m{BS}GLOBALROOT{BS}Device{BS}HarddiskVolume1{BS}{U[0]}{ESC}[0m{U[1:]}{BS}{ACCT}"),
            ("ANSI dot Device", f"foo{ESC}[31m{BS}.{BS}Device{BS}HarddiskVolume1{BS}{U[0]}{ESC}[0m{U[1:]}{BS}{ACCT}"),
            ("ANSI query UNC", f"foo{ESC}[31m{BS}?{BS}UNC{BS}host{BS}{U[0]}{ESC}[0m{U[1:]}{BS}{ACCT}"),
            ("ANSI dot UNC", f"foo{ESC}[31m{BS}.{BS}UNC{BS}host{BS}{U[0]}{ESC}[0m{U[1:]}{BS}{ACCT}"),
            ("mixed slash POSIX U", f"/{U}{BS}{ACCT}{BS}secret"),
            ("mixed slash POSIX H", f"/{H}{BS}{ACCT}{BS}secret"),
            ("mixed slash WSL", f"/mnt/c/{U}{BS}{ACCT}{BS}secret"),
            ("mixed slash WSL drive", f"/mnt/c{BS}{U}{BS}{ACCT}{BS}secret"),
            ("mixed slash Git Bash", f"/c{BS}{U}{BS}{ACCT}{BS}secret"),
            ("mixed slash APFS", f"/System/Volumes/Data/{U}{BS}{ACCT}{BS}secret"),
            ("mixed slash Volumes", f"/Volumes/Data/{U}{BS}{ACCT}{BS}secret"),
            ("Markdown italic tilde", f"_https://example.com_{TILDE}{ACCT}/secret.txt"),
            ("Markdown strike dotdot", f"~~https://example.com~~../{U}/{ACCT}/secret"),
            ("Markdown strike drive", f"~~https://example.com~~C:/{U}/{ACCT}/secret"),
            ("clean + pct runner dup", f"{GHA_MAC}/a /{PCT}55{U[1:]}/runner/a"),
            ("clean + esc runner dup", f"{GHA_MAC}/a {BS}u002f{U}/runner/a"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), label)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", label)


if __name__ == "__main__":
    unittest.main()
