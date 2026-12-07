#!/usr/bin/env python3
"""Adversarial witness tests for PR #2404 (`road/scan.py`, E2 clean-slate home-path scanner).

Every test here targets a concrete defect inside Founder Ruling E2's documented threat-model
boundary:
  1. O(N^2) quadratic ReDoS blowup on consecutive backslashes (`PATH_START` lookbehind omits `\\`).
  2. Complete bypass of colon-delimited POSIX/macOS/APFS/Volumes/WSL/Git-Bash home paths
     (`PATH=`, `PYTHONPATH=`, `scp`, `rsync`, `docker -v`, `key:/...`, and CI-workspace +
     `:/...` unredacted leak through `shown()`).
  3. Complete bypass via single-dot segment (`/./` or `\\.\\`) immediately after any home root
     across POSIX, APFS/Volumes, WSL2, Windows, `file:` URIs, UNC, and parent/tilde traversals.
  4. Stage 1 / Stage 2 normalization bugs: Stage 1 does not feed Stage 2 (invisibles/ANSI inside
     `%XX` or `\\u`/`\\x` escapes), Stage 2a->2b asymmetry (`%5cu002f`), broken possessive `0*+`
     on JS ES6 `\\u{0}` NUL escapes, unstripped bare `\\x1b` / single-pass CSI stripping, and
     dual-ANSI `_ANSI_BOUNDARY` over-splitting UNC/WSL/Device `\\home` paths.
  5. Incomplete P0-2 / P0-4 coverage in `_TILDE_HOME` (underscore & Unicode usernames, `//`,
     `/./`, Unicode filenames), Markdown `_`/`~~` delimiters around Windows/tilde paths, and
     `_NON_FILE_URL` + `home_f` gap (`https://example.com/foofile://localhost/...`).

Fictional data only; standard library only; runs on Python 3.12+ and 3.14+."""
import os
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scan  # noqa: E402

ACCT = "fictional-charlie-v3"
U = "Us" + "ers"
H = "ho" + "me"
F = "fi" + "le:"
BS = chr(92)
TILDE = "~"
GHA_MAC = "/".join(("", "Users", "runner"))
CI_WORK = "/".join(("", "home", "runner", "work", ""))


def _cpu_time_min(fn, arg, trials=3):
    """Best-of-N process CPU time for deterministic O(N) vs O(N^2) verification."""
    best = float("inf")
    for _ in range(trials):
        t0 = time.process_time()
        fn(arg)
        dt = time.process_time() - t0
        if dt < best:
            best = dt
    return best


class ScanAttack2404R1V3(unittest.TestCase):
    def test_f1_quadratic_redos_consecutive_backslashes(self):
        """FINDING 1 (road/scan.py:117,121,123,126): `PATH_START` negative lookbehind omits `\\`,
        causing pure O(N^2) blowup on consecutive backslashes followed by a `_RAW_HINT` token."""
        probes = (
            ("backslashes_tilde", lambda n: BS * n + TILDE),
            ("backslashes_home", lambda n: BS * n + H),
            ("backslashes_Users", lambda n: BS * n + U),
        )
        for name, gen in probes:
            with self.subTest(probe=name):
                s2k = gen(2_000)
                s16k = gen(16_000)
                dt2k = _cpu_time_min(scan.has_home_path, s2k)
                dt16k = _cpu_time_min(scan.has_home_path, s16k)
                self.assertLess(
                    dt16k, 0.15,
                    f"{name} 16KB took {dt16k:.4f}s (2KB={dt2k:.4f}s; quadratic blowup)",
                )
                if dt16k > 0.01:
                    self.assertLess(
                        dt16k / max(dt2k, 0.001), 16.0,
                        f"{name} superlinear: 2KB={dt2k:.4f}s 16KB={dt16k:.4f}s "
                        f"(ratio={dt16k / max(dt2k, 0.001):.1f}x for 8x size)",
                    )

    def test_f2_colon_delimited_posix_and_ci_workspace_shown_leak(self):
        """FINDING 2 (road/scan.py:120,123,137): forbidding single `/` after `:` causes every
        colon-delimited POSIX/APFS/Volumes/WSL/Git-Bash home path (`PATH=`, `PYTHONPATH=`, `scp`,
        `rsync`, `docker -v`, `key:/...`, and CI-workspace + `:/...`) to bypass `has_home_path`,
        `shown`, and `scan_change`."""
        cases = (
            ("PATH Users", f"PATH=/usr/bin:/{U}/{ACCT}/bin"),
            ("PYTHONPATH home", f"PYTHONPATH=/opt/lib:/{H}/{ACCT}/src"),
            ("scp Users", f"scp myhost:/{U}/{ACCT}/secret.txt ."),
            ("rsync home", f"rsync -az host:/{H}/{ACCT}/backup /dst"),
            ("docker -v home", f"docker run -v /var/data:/{H}/{ACCT}/work img"),
            ("yaml colon Users", f"path:/{U}/{ACCT}/secret.txt"),
            ("colon APFS", f"PATH=/bin:/System/Volumes/Data/{U}/{ACCT}/bin"),
            ("colon Volumes", f"PATH=/bin:/Volumes/Macintosh HD/{U}/{ACCT}/bin"),
            ("colon WSL /mnt/c", f"PATH=/bin:/mnt/c/{U}/{ACCT}/bin"),
            ("colon GitBash /c", f"PATH=/bin:/c/{U}/{ACCT}/bin"),
            ("CI_WORK + :/Users", f"{CI_WORK}repo/a.py:/{U}/{ACCT}/secret"),
            ("PATH CI_WORK + :/home", f"PATH={CI_WORK}bin:/{H}/{ACCT}/bin"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample, ""), "[redacted home-directory path]")
                self.assertNotIn(ACCT, scan.shown(sample, ""))

        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "env.sh"), "w", encoding="utf-8") as fh:
                fh.write(f"export PATH=/usr/bin:/{U}/{ACCT}/bin\n")
            os.symlink(f"host:/{H}/{ACCT}/target", os.path.join(tmp, "colon.link"))
            found = scan.scan_change(
                tmp,
                [("A", "env.sh"), ("A", "colon.link")],
                [f"fix PATH=/usr/bin:/{U}/{ACCT}/bin"],
            )
            self.assertEqual(len(found), 3, found)
            self.assertNotIn(ACCT, "\n".join(found))

    def test_f3_dot_segment_after_home_root_all_platforms(self):
        """FINDING 3 (road/scan.py:79,95-111,120-133): single-dot segment `/./` or `\\.\\` right
        after a home root fails `_USER`, bypassing every OS family, `shown()`, `scan_change()`,
        and Stage 4 exemption checks."""
        cases = (
            ("POSIX Users/./", f"/{U}/./{ACCT}/secret"),
            ("POSIX home/./", f"/{H}/./{ACCT}/.ssh/id_rsa"),
            ("POSIX Users/././", f"/{U}/././{ACCT}/secret"),
            ("APFS Users/./", f"/System/Volumes/Data/{U}/./{ACCT}/secret"),
            ("Volumes Users/./", f"/Volumes/Data/{U}/./{ACCT}/secret"),
            ("WSL2 /mnt/c/Users/./", f"/mnt/c/{U}/./{ACCT}/secret"),
            ("Windows C:/Users/./", f"C:/{U}/./{ACCT}/secret"),
            ("Windows C:\\Users\\.\\", BS.join(("C:", U, ".", ACCT, "secret"))),
            ("file:///Users/./", f"{F}///{U}/./{ACCT}/secret"),
            ("file:///C:/Users/./", f"{F}///C:/{U}/./{ACCT}/secret"),
            ("UNC Users\\.\\", BS * 2 + BS.join(("fileserver", U, ".", ACCT, "secret"))),
            ("WSL2 UNC home\\.\\", BS * 2 + BS.join(("wsl.localhost", "Ubuntu", H, ".", ACCT))),
            ("parent ../Users/./", f"../{U}/./{ACCT}/secret"),
            ("parent .././Users/", f".././{U}/{ACCT}/secret"),
            ("tilde ~/.././", f"{TILDE}/.././{ACCT}/secret"),
            ("runner + Users/./", f"{GHA_MAC}/a /{U}/./{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]")

        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "cfg.txt"), "w", encoding="utf-8") as fh:
                fh.write(f"dir = /{H}/./{ACCT}/work\n")
            os.symlink(f"/{U}/./{ACCT}/link", os.path.join(tmp, "dot.link"))
            found = scan.scan_change(tmp, [("A", "cfg.txt"), ("A", "dot.link")])
            self.assertEqual(len(found), 2, found)
            self.assertNotIn(ACCT, "\n".join(found))

    def test_f4_stage1_stage2_pipeline_and_escape_bugs(self):
        """FINDING 4 (road/scan.py:49,69,187-215,335-357):
        - Stage 1 does not feed Stage 2 (ZWSP/ANSI inside `%XX` or `\\u`/`\\x` or surrogate pair).
        - Stage 2a->2b asymmetry (`%5cu002f` / `%5cx2f` never escape-decoded after percent-decode).
        - Broken possessive `0*+` fails on JS ES6 `\\u{0}` / `\\u{0000}` NUL escapes.
        - Bare `\\x1b` + control/ZWSP, ZWSP inside CSI, and dual-ANSI `_ANSI_BOUNDARY` over-split
          on UNC/WSL/Device `\\home` paths bypass Stage 1."""
        cases = (
            ("ZWSP inside %2f", f"%\u200b2f{U}/{ACCT}/secret"),
            ("ZWSP inside %55", f"/%5\u200b5sers/{ACCT}/secret"),
            ("ANSI inside %2f", f"%\x1b[31m2f{U}/{ACCT}/secret"),
            ("ZWSP inside \\u002f", f"{BS}u\u200b002f{U}{BS}u\u200b002f{ACCT}"),
            ("ANSI inside \\u002f", f"{BS}u00\x1b[0m2f{U}/{ACCT}/secret"),
            ("ZWSP between UTF-16 surrogates", f"/U{BS}udb40\u200b{BS}udc01sers/{ACCT}/secret"),
            ("pct then esc %5cu002f", f"%5cu002f{U}%5cu002f{ACCT}"),
            ("pct then esc %5cx2f", f"%5cx2f{U}%5cx2f{ACCT}"),
            ("JS ES6 \\u{0} NUL split", f"/U{BS}u{{0}}sers/{ACCT}/secret"),
            ("JS ES6 \\u{0000} NUL split", f"/U{BS}u{{0000}}sers/{ACCT}/secret"),
            ("ESC + NUL split", f"/U\x1b\x00sers/{ACCT}/secret"),
            ("ESC + ZWSP split", f"/U\x1b\u200bsers/{ACCT}/secret"),
            ("ZWSP inside ANSI CSI", f"/U\x1b[31\u200bmsers/{ACCT}/secret"),
            ("dual ANSI UNC home$", f"foo\x1b[31m{BS * 2}fileserver\x1b[0m{BS}{H}${BS}{ACCT}"),
            ("dual ANSI WSL home", f"foo\x1b[31m{BS * 2}wsl.localhost{BS}Ubuntu\x1b[0m{BS}{H}{BS}{ACCT}"),
            ("dual ANSI Device home", f"foo\x1b[31m{BS}Device{BS}HarddiskVolume3\x1b[0m{BS}{H}{BS}{ACCT}"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]")

    def test_f5_tilde_unicode_underscore_slashes_and_markdown_delimiters(self):
        """FINDING 5 (road/scan.py:92,107-111,117,131): `_TILDE_HOME` omits underscore/Unicode
        usernames, repeated slashes, dot-segments, and Unicode filenames; `PATH_START` omits
        Markdown `_`/`~~` before Windows drive / tilde paths; `_NON_FILE_URL` + `home_f` leaves
        a gap on `https://example.com/foofile://localhost/...`."""
        cases = (
            ("tilde underscore user", f"{TILDE}_{ACCT}/secret.txt"),
            ("tilde CJK user", f"{TILDE}\u5f20\u4e09/notes.txt"),
            ("tilde Latin-ext user", f"{TILDE}\u00e9toile/notes.txt"),
            ("tilde double slash", f"{TILDE}{ACCT}//secret.txt"),
            ("tilde dot-segment", f"{TILDE}{ACCT}/./secret.txt"),
            ("tilde Unicode file", f"{TILDE}{ACCT}/\u79d8\u5bc6"),
            ("Markdown italic Windows C:/", f"_C:/{U}/{ACCT}/secret_"),
            ("Markdown strike Windows C:/", f"~~C:/{U}/{ACCT}/secret~~"),
            ("Markdown italic tilde", f"_{TILDE}{ACCT}/secret.txt_"),
            ("URL + foofile://localhost", f"https://example.com/foo{F}//localhost/{U}/{ACCT}/secret"),
        )
        for label, sample in cases:
            with self.subTest(case=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]")


if __name__ == "__main__":
    unittest.main()
