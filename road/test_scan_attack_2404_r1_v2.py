#!/usr/bin/env python3
"""road/test_scan_attack_2404_r1_v2.py: independent adversarial witness tests for PR #2404
(`road/scan.py` clean-slate O(N) home-path scanner, Founder Ruling E2).

Fictional data only; standard library only; runs on Python 3.12+."""
import os
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decide  # noqa: E402
import scan  # noqa: E402

ACCT = "fictional-alice-v2"
U = "Us" + "ers"
H = "ho" + "me"
F = "fi" + "le:"
BS = chr(92)
TILDE = "~"
GHA_MAC = "/".join(("", "Users", "runner"))
CI_WORK = "/".join(("", "home", "runner", "work", ""))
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


class ScanAttack2404R1V2(unittest.TestCase):
    def test_finding1_backslash_run_scales_linearly_not_quadratically(self):
        """PATH_START omits backslash from its negative lookbehind, causing O(N^2) runtime on backslash runs."""
        probes = (
            ("backslashes_tilde", scan.has_home_path, lambda n: BS * n + TILDE),
            ("backslashes_home", scan.has_home_path, lambda n: BS * n + H),
            ("backslashes_users", scan.has_home_path, lambda n: BS * n + U),
            ("shown_backslashes", lambda s: scan.shown(s, ""), lambda n: BS * n + H),
        )
        for name, fn, gen in probes:
            with self.subTest(probe=name):
                dt2k = _cpu_time_min(fn, gen(2_000))
                dt16k = _cpu_time_min(fn, gen(16_000))
                self.assertLess(
                    dt16k, 0.25,
                    f"{name} 16KB took {dt16k:.3f}s (2KB={dt2k:.4f}s; expected O(N) << 0.25s)",
                )
                if dt16k > 0.02:
                    self.assertLess(
                        dt16k / max(dt2k, 0.0005), 20.0,
                        f"{name} quadratic scaling: 2KB={dt2k:.4f}s, 16KB={dt16k:.4f}s "
                        f"(ratio={dt16k / max(dt2k, 0.0005):.1f}x for 8x input)",
                    )

    def test_finding2_colon_delimited_home_paths_and_shown_and_decide(self):
        """Single-slash POSIX/macOS/WSL home paths preceded by `:` bypass has_home_path, scan_change, shown, decide."""
        cases = (
            ("PATH env", f"PATH=/usr/bin:/{U}/{ACCT}/.local/bin"),
            ("PYTHONPATH env", f"PYTHONPATH=/usr/lib:/{H}/{ACCT}/repo"),
            ("docker volume", f"docker run -v /app:/{U}/{ACCT}/data img"),
            ("scp host:/home", f"scp server:/{H}/{ACCT}/secret.txt ."),
            ("rsync user@host:/Users", f"rsync ops@box:/{U}/{ACCT}/secret ."),
            ("grep output", f"src/app.py:42:/{U}/{ACCT}/secret"),
            ("yaml key:val", f"home:/{H}/{ACCT}/secret"),
            ("CI work + colon personal", f"{CI_WORK}repo:/{U}/{ACCT}/secret"),
            ("GHA runner + colon personal", f"{GHA_MAC}/bin:/{U}/{ACCT}/bin"),
            ("colon + ANSI split", f"err:\x1b[31m/U\x1b[0msers/{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Reach through scan_change() (file contents + commit message) and decide.attack() (outside the guard).
        sample = f"PATH=/usr/bin:/{U}/{ACCT}/.local/bin"
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "env.sh"), "w", encoding="utf-8") as fh:
                fh.write(f"export {sample}\n")
            found = scan.scan_change(tmp, [("A", "env.sh")], [f"fix {sample}"])
            self.assertEqual(len(found), 2, found)
            self.assertNotIn(ACCT, "\n".join(found))

        st = [{
            "context": "attack",
            "state": "failure",
            "description": f"{CI_WORK}repo:/{U}/{ACCT}/secret",
            "creator": {"login": "reviewer-bot"},
            "url": f"https://api.github.com/repos/o/r/statuses/{SHA}",
        }]
        _ok, summary = decide.attack(True, False, st, ("", True), SHA, "maker")
        self.assertNotIn(ACCT, summary)
        self.assertIn("[redacted home-directory path]", summary)

        # Negative controls: regular web URLs remain allowed.
        self.assertFalse(scan.has_home_path(f"https://example.com/{U.lower()}/{ACCT}/profile"))
        self.assertFalse(scan.has_home_path(f"http://example.com/{H}/{ACCT}/dashboard"))

    def test_finding3_url_embedded_windows_drive_and_four_slash_wsl_file_uri(self):
        """_NON_FILE_URL consumes trailing `/` before C:/Users, and _FILE_URI_BODY misses 4-slash WSL2 UNC file URIs."""
        cases = (
            ("URL /C:/Users", f"https://example.com/C:/{U}/{ACCT}/secret"),
            ("URL /a/b/C:/Users", f"https://example.com/a/b/C:/{U}/{ACCT}/secret"),
            ("URL /c:/Users", f"https://example.com/c:/{U}/{ACCT}/secret"),
            ("4-slash file:////wsl.localhost", f"{F}////wsl.localhost/Ubuntu/{H}/{ACCT}/secret"),
            ("4-slash file:////wsl$", f"{F}////wsl$/Ubuntu/{H}/{ACCT}/secret"),
            ("4-slash file:////wsl.localhost/mnt/c", f"{F}////wsl.localhost/Ubuntu/mnt/c/{U}/{ACCT}/secret"),
            ("URL /foofile://localhost", f"https://example.com/foo{F}//localhost/{U}/{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

    def test_finding4_stage1_bare_esc_and_stage1_to_stage2_normalization(self):
        """Bare ESC is omitted from _INVIS_CTRL_CLS, Stage 1 strips do not feed Stage 2, and pct->esc is skipped."""
        cases = (
            ("bare ESC + NUL", f"/U\x1b\x00sers/{ACCT}/secret"),
            ("bare ESC + BEL", f"/U\x1b\x07sers/{ACCT}/secret"),
            ("bare ESC + ZWSP", f"/U\x1b\u200bsers/{ACCT}/secret"),
            ("bare ESC + CSI", f"/U\x1b\x1b[31msers/{ACCT}/secret"),
            ("escaped bare ESC + NUL", f"/U{BS}x1b{BS}x00sers/{ACCT}/secret"),
            ("ZWSP inside %2f", f"%2\u200bf{U}%2\u200bf{ACCT}%2\u200bfsecret"),
            ("BOM inside %55", f"/%5\ufeff5sers/{ACCT}/secret"),
            ("ANSI inside %2f", f"%2\x1b[31mf{U}%2\x1b[0mf{ACCT}"),
            ("ZWSP inside \\u002f", f"{BS}u00\u200b2f{U}{BS}u00\u200b2f{ACCT}"),
            ("NUL inside \\x2f", f"{BS}x2\x00f{U}{BS}x2\x00f{ACCT}"),
            ("pct-encoded \\u002f", f"%5Cu002f{U}%5Cu002f{ACCT}%5Cu002fsecret"),
            ("URL query JSON-escaped", f"https://example.com/api?p=%7B%22d%22%3A%22%5Cu002f{U}%5Cu002f{ACCT}%22%7D"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

    def test_finding5_tilde_unicode_underscore_and_markdown_delimiters(self):
        """_TILDE_HOME misses Unicode/underscore accounts and Markdown _/~~ lookbehinds miss ~user, C:/Users, ../Users."""
        cases = (
            ("tilde underscore user", f"{TILDE}_{ACCT}/.ssh/id_rsa"),
            ("tilde Latin-ext user", f"{TILDE}\u00e9toile/notes.txt"),
            ("tilde CJK user", f"{TILDE}\u5f20\u4e09/notes.txt"),
            ("Markdown _~user_", f"_{TILDE}{ACCT}/secret.txt_"),
            ("Markdown _C:/Users_", f"_C:/{U}/{ACCT}/secret_"),
            ("Markdown ~~C:/Users~~", f"~~C:/{U}/{ACCT}/secret~~"),
            ("Markdown ~~../Users~~", f"~~../{U}/{ACCT}/secret~~"),
            ("Markdown _../Users_", f"_../{U}/{ACCT}/secret_"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")

        # Negative controls: Markdown strikethrough non-home and prose remain allowed.
        self.assertFalse(scan.has_home_path("~~notify/confession.py"))
        self.assertFalse(scan.has_home_path("(~prompt/4 tokens)"))
        self.assertFalse(scan.has_home_path(f"https://example.edu/{TILDE}{ACCT}/notes.txt"))


if __name__ == "__main__":
    unittest.main()
