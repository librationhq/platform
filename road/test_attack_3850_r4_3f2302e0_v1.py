#!/usr/bin/env python3
"""Adversarial witness for PR #3850 Round 4 (3f2302e0, Independent Reviewer V1).

Covers four blocking defects across road/scan.py and road/suite.py:
  F1. road/scan.py (_URL_SKIP in PATH_START): two independent O(N^2) quadratic
      backtracking ReDoS traps when _HOME_HINT matches:
        (a) '+' allowed in scheme [A-Za-z0-9+.-]*+ but omitted from lookbehind
            (?<![/\\w.-]) -> "+a" * K + " users" scales quadratically;
        (b) (?![\\\\]) after greedy [^\\s\"'`<>\\\\]++ causes failed-match rescanning
            at every delimited scheme token -> ":a://" * K + "\\\\ users" scales
            quadratically in both scan_text() and shown() (imported by decide.py).
  F2. road/suite.py (run_group): math.isfinite(entry[1]) / float(entry[1]) sits
      outside the try/except around timing_fd JSON parsing; a valid JSON line
      containing a 400-digit integer duration raises uncaught OverflowError,
      crashing run_group() before verify_and_finish() appends the receipt exit
      event and leaving suite_annotations.collect() with state="interrupted".
  F3. road/scan.py (_URL_SKIP): greedy [^\\s\"'`<>\\\\]++ swallows adjacent
      personal home paths and file:// URIs in Markdown links, CSV rows, and
      pipe/semicolon/parenthesis-delimited lists (e.g. [https://example.com](/U.../alice)).
  F4. road/scan.py (_needs_sep & _normalize_views): destructive space injection
      on "%2"/"%5" and mount prefixes (/mnt/c, /cygdrive/c) plus omission of
      nested=False (VT500 CSI-restart) and bare_csi=True (0-param 8-bit CSI)
      during post-decode stripping bypass both Wall-4 credential scanning (#767)
      and personal home-path scanning (#762) across scan_text(), scan_change(),
      and shown().

All fixture keys and personal paths are assembled dynamically so this file stays
scan-clean under both unmodified and cured road/scan.py.
Standard library only; zero database; runs on Python 3.12 and Python 3.14.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import scan  # noqa: E402
import suite  # noqa: E402
import suite_annotations  # noqa: E402
import unittest_receipt  # noqa: E402

_U = "Us" + "ers"
_SERS = "se" + "rs"
_H = "ho" + "me"
_ESC = chr(0x1B)
_TAIL16 = "ABCDEFGH" + "IJKLMNOP"
_AK_PFX = "AK" + "IA"
_GH_PFX = "gh" + "p_"
_SL_PFX = "xo" + "xb"


def _make_git_tree(root: Path, modules: dict[str, str]) -> tuple[Path, str]:
    tree = root / "tree"
    tdir = tree / "packages" / "spine" / "tests"
    tdir.mkdir(parents=True)
    (tree / "packages" / "__init__.py").write_text("", encoding="ascii")
    (tree / "packages" / "spine" / "__init__.py").write_text("", encoding="ascii")
    (tdir / "__init__.py").write_text("", encoding="ascii")
    for name, body in modules.items():
        (tdir / f"{name}.py").write_text(textwrap.dedent(body), encoding="ascii")
    git = ["git", "-C", str(tree)]
    subprocess.run([*git, "init", "-q"], check=True)
    subprocess.run([*git, "add", "."], check=True)
    subprocess.run(
        [*git, "-c", "user.name=Example", "-c", "user.email=example@example.edu",
         "commit", "-q", "-m", "fictional witness tree"],
        check=True,
    )
    sha = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()
    return tree, sha


class Attack3850R4Scan(unittest.TestCase):
    def test_f1_url_skip_plus_and_delimited_scheme_stay_linear_time(self):
        payloads = [
            "+a" * 16000 + " " + _U.lower(),
            "+a" * 16000 + " " + _H,
            ":a://" * 6400 + "\\ " + _U.lower(),
            "=a://" * 6400 + "\\ " + _H,
        ]
        for idx, payload in enumerate(payloads):
            with self.subTest(payload=idx, length=len(payload)):
                t0 = time.process_time()
                findings = scan.scan_text("f.txt", payload)
                elapsed_scan = time.process_time() - t0
                self.assertEqual(findings, [])
                self.assertLess(
                    elapsed_scan, 0.05,
                    f"scan_text payload {idx} took {elapsed_scan:.4f}s CPU (O(N^2) in _URL_SKIP)",
                )
                t1 = time.process_time()
                out = scan.shown(payload)
                elapsed_shown = time.process_time() - t1
                expected = payload.replace("\\", "\\x5c")
                self.assertEqual(out, expected)
                self.assertLess(
                    elapsed_shown, 0.05,
                    f"shown payload {idx} took {elapsed_shown:.4f}s CPU (O(N^2) in _URL_SKIP)",
                )

    def test_f1_controls_mixed_slash_urls_and_plain_urls(self):
        self.assertFalse(scan.has_home_path(f"https://example.com/{_U}/alice"))
        self.assertFalse(scan.has_home_path(f"http://example.com/{_H}/bob"))
        self.assertTrue(scan.has_home_path(f"https://example.com/{_U}/alice\\sub"))
        self.assertTrue(scan.has_home_path(f"https://example.com/foo\\{_U}\\alice"))

    def test_f3_url_skip_does_not_swallow_adjacent_markdown_csv_or_delimited_home_paths(self):
        samples = [
            f"[https://example.com](/{_U}/alice)",
            f"[https://example.com](file:///{_U}/alice)",
            f"https://example.com,/{_U}/alice",
            f"https://example.com,C:/{_U}/alice",
            f"https://example.com|/{_U}/alice",
            f"https://example.com;file:///{_U}/alice",
            f"(https://example.com)(/{_U}/alice)",
        ]
        for sample in samples:
            with self.subTest(sample=sample):
                self.assertTrue(scan.has_home_path(sample), f"URL_SKIP swallowed home path: {sample}")
                findings = scan.scan_text("doc.md", sample)
                self.assertEqual(len(findings), 1, findings)
                self.assertIn("home-directory path at doc.md:1", findings[0])
                self.assertNotIn("alice", " ".join(findings))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]")
        # Negative control: ordinary URL inside parentheses with no adjacent home path stays clean.
        benign = "(https://docs.kernel.org/driver-api/early-userspace/buffer-format.html)"
        self.assertFalse(scan.has_home_path(benign))
        self.assertEqual(scan.scan_text("doc.md", benign), [])

    def test_f4_obfuscated_keys_and_home_paths_resist_needs_sep_and_encoded_ansi_bypasses(self):
        key_bypasses = [
            _AK_PFX + "ABCDEFGH\u200b%2550JKLMNOP",
            _AK_PFX + f"ABCDEFGH{_ESC}[31m%2550JKLMNOP",
            _GH_PFX + "AAAAAAAA\u200b%2550" + "A" * 21,
            _SL_PFX + "\u200b%252d1234567890-abc",
            "AK%1b[31%1b[0mIA" + _TAIL16,
            "AK\\x1b[31\\x1b[0mIA" + _TAIL16,
            "AK%c2%9bmIA" + _TAIL16,
            "AK\\x9bmIA" + _TAIL16,
        ]
        for sample in key_bypasses:
            with self.subTest(key_sample=repr(sample)):
                self.assertEqual(scan.scan_text("keys.txt", sample), ["key shape at keys.txt:1"], repr(sample))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample))

        home_bypasses = [
            f"/mnt/c\u200b/{_U.lower()}/alice",
            f"/mnt/c{_ESC}[31m/{_U.lower()}/alice",
            f"/cygdrive/c\u200b/{_U.lower()}/alice",
            f"/U%1b[31%1b[0m{_SERS}/alice",
            f"/U\\x1b[31\\x1b[0m{_SERS}/alice",
            f"/U%c2%9bm{_SERS}/alice",
            f"/U\\x9bm{_SERS}/alice",
        ]
        for sample in home_bypasses:
            with self.subTest(home_sample=repr(sample)):
                self.assertTrue(scan.has_home_path(sample), f"bypassed has_home_path: {sample!r}")
                findings = scan.scan_text("paths.txt", sample)
                self.assertEqual(len(findings), 1, findings)
                self.assertIn("home-directory path at paths.txt:1", findings[0])
                self.assertNotIn("alice", " ".join(findings))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", repr(sample))

        # End-to-end scan_change check on a changed file containing both bypass classes.
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "leak.txt"
            p.write_text(key_bypasses[0] + "\n" + home_bypasses[0] + "\n", encoding="utf-8")
            got = scan.scan_change(td, [("A", "leak.txt")])
            self.assertEqual(
                got,
                [
                    "key shape at leak.txt:1",
                    "home-directory path at leak.txt:2 (use a relative path or an environment variable)",
                ],
            )
            self.assertNotIn("alice", " ".join(got))
            self.assertNotIn("JKLMNOP", " ".join(got))

        # Controls: space-boundary stripping stays intact and ordinary prefixed paths stay allowed.
        self.assertTrue(scan.has_home_path(f"prefix\u200b/{_U}/alice"))
        self.assertTrue(scan.has_home_path(f"prefix{_ESC}[31m%2f{_U}%2falice"))
        self.assertFalse(scan.has_home_path(f"prefix/{_U}/alice"))


class Attack3850R4SuiteTiming(unittest.TestCase):
    def test_f2_huge_integer_duration_on_timing_fd_does_not_crash_supervisor_or_skip_receipt_finish(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            tree, sha = _make_git_tree(
                root,
                {
                    "test_overflow_timing": """\
                        import os, stat, unittest
                        class OverflowTiming(unittest.TestCase):
                            def test_writes_400_digit_duration_to_timing_fd(self):
                                payload = (
                                    '["packages.spine.tests.test_overflow_timing", '
                                    + "9" * 400
                                    + ", 1]\\n"
                                ).encode("ascii")
                                for fd in range(3, 32):
                                    try:
                                        st = os.fstat(fd)
                                    except OSError:
                                        continue
                                    if stat.S_ISREG(st.st_mode) and st.st_nlink == 0:
                                        try:
                                            os.write(fd, payload)
                                        except OSError:
                                            pass
                    """,
                    "test_normal_control": """\
                        import unittest
                        class NormalControl(unittest.TestCase):
                            def test_ok(self):
                                self.assertTrue(True)
                    """,
                },
            )
            # Positive control: normal timing entry succeeds cleanly.
            code_c, ran_c, per_c, _ = suite.run_group(str(tree), ["test_normal_control"], worker=1, echo=None)
            self.assertEqual((code_c, ran_c), (0, 1))
            self.assertEqual(per_c["test_normal_control"][1], 1)

            # Without receipt_dir: supervisor must ignore overflowing integer duration instead of raising OverflowError.
            code, ran, per, _kept = suite.run_group(str(tree), ["test_overflow_timing"], worker=1, echo=None)
            self.assertEqual((code, ran), (0, 1))
            self.assertEqual(per["test_overflow_timing"][1], 1)

            # With receipt_dir: supervisor must complete verify_and_finish and append exit(code=0).
            rdir = root / "r_overflow_timing"
            mod = f"{suite.PKG}.test_overflow_timing"
            with unittest_receipt.prepare(rdir, [(1, [mod])], 1003) as pinned:
                code_r, ran_r, per_r, _kept = suite.run_group(
                    str(tree), ["test_overflow_timing"], worker=1, echo=None, receipt_dir=pinned
                )
            self.assertEqual((code_r, ran_r), (0, 1))
            self.assertEqual(per_r["test_overflow_timing"][1], 1)
            rows = [json.loads(line) for line in (rdir / "worker-1.jsonl").read_text(encoding="ascii").splitlines()]
            self.assertEqual(rows[-1], {"event": "exit", "code": 0})
            receipt, _ = suite_annotations.collect(tree, rdir, sha, None)
            self.assertEqual(receipt["lanes"][0]["state"], "completed")
            self.assertEqual(receipt["lanes"][0]["exit"], 0)


if __name__ == "__main__":
    unittest.main()
