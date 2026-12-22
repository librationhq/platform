#!/usr/bin/env python3
"""Adversarial witness for PR #3850 Round 5 (de85cf20, Independent Reviewer V1).

Covers three blocking bypass defects in road/scan.py across Wall 4 (#767 credential
scanning), #762 (personal home-directory path scanning), and #959 (shown() redaction):

  F1. road/scan.py (_strip_ansi, _strip_variants, _normalize_views):
      Terminal string controls (OSC \\x1b]...\\x07 / \\x1b]...\x1b\\\\, DCS \\x1bP,
      SOS \\x1bX, PM \\x1b^, APC \\x1b_, and 8-bit C1 string introducers \\x9d/\\x90/\\x9f)
      are unconditionally discarded by skip_str(). In _normalize_views(), after
      percent/hex/unicode decoding, _NEED_STRIP triggers _strip_variants(nxt) which
      deletes the decoded payload before scanning; ZWSP/CSI-split payloads inside
      string controls are likewise erased. Wrapping any obfuscated Wall-4 key or
      personal home path (including real terminal OSC-8 file:// hyperlinks) in an
      OSC/DCS/SOS/PM/APC sequence bypasses scan_text(), scan_change(), has_home_path(),
      and shown() (leaking unredacted secrets into road/decide.py summaries).

  F2. road/scan.py (_MIXED_HOME, PATH_START, _match_home):
      (a) Round 5 replaced (?![\\\\]) in _URL_SKIP with _MIXED_HOME requiring '/' after
          the user-root segment inside m.group(0), regressing mixed-slash URLs where
          '\\\\' directly follows that segment and missing Windows-case mount/drive
          mixed-slash URLs (mnt/cygdrive/drive-letter forms with backslashes).
      (b) _URL_SKIP rejects [^A-Za-z0-9]file:// (hyphen/dot-prefixed schemes), yet
          PATH_START still guards _FILE_URI with (?<![\\w./\\\\~-]) which rejects '-'
          and '.', allowing hyphen- and dot-prefixed file-URI mount paths to bypass
          both branches.

  F3. road/scan.py (_needs_sep, _strip_variants, _normalize_views):
      (a) _needs_sep omits file: URIs, Windows drive prefixes, and Unicode homoglyph
          slashes (U+2044/U+2215/U+FF0F/U+29F8); combined with _strip_ansi running
          before _clean() and line 170 skipping post-_norm stripping without '%' or
          '\\\\', ANSI/Cf prefixes (including 0-param SGR \\x1b[m and \\x9bm) bypass
          has_home_path(), scan_text(), scan_change(), and shown().
      (b) Compound ANSI/Cf boundaries on mount paths (prefix + ANSI/ZWSP + mnt/cygdrive
          prefix + ANSI/ZWSP + lowercase user segment) defeat both sep=True (which
          splits the mount prefix from the user segment) and sep=False (which fuses
          the leading word onto the mount prefix).
      (c) _strip_variants omits (nested=True, bare_csi=True), so combining nested CSI
          (or OSC-inside-CSI) with a 0-param 8-bit CSI (\\x9bm) on one line bypasses
          both Wall-4 key scanning and home-path scanning.

All fixture keys and personal paths are assembled dynamically so this file stays
scan-clean under both unmodified and cured road/scan.py.
Standard library only; zero database; runs on Python 3.12 and Python 3.14.
"""
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import decide  # noqa: E402
import scan  # noqa: E402

_U = "Us" + "ers"
_SERS = "se" + "rs"
_H = "ho" + "me"
_ESC = chr(0x1B)
_CSI8 = chr(0x9B)
_TAIL16 = "ABCDEFGH" + "IJKLMNOP"
_AK_PFX = "AK" + "IA"
_GH_PFX = "gh" + "p_"
_OAI_MID = "T3Bl" + "bkFJ"
_ANT_PFX = "sk-" + "ant-"
_PEM_HEAD = "-----BE" + "GIN"
_PEM_TAIL = "PRIVATE%20KEY-----"
_SHA40 = "a" * 40


class Attack3850R5Scan(unittest.TestCase):
    def test_f1_terminal_string_controls_cannot_conceal_obfuscated_keys_or_home_paths(self):
        key_payloads = [
            f"{_ESC}]0;AK%49A{_TAIL16}\x07",
            f"{_ESC}]0;AK%49A{_TAIL16}{_ESC}\\",
            f"{_ESC}]0;AK\\x49A{_TAIL16}\x07",
            f"{_ESC}]0;AK\\u0049A{_TAIL16}\x07",
            f"{_ESC}]0;AK\u200bIA{_TAIL16}\x07",
            f"{_ESC}]0;AK{_ESC}[31mIA{_TAIL16}\x07",
            f"{_ESC}]0;{_ANT_PFX}api03-{'c' * 93}%41%41\x07",
            f"{_ESC}]0;sk-pr%6fj-{'a' * 74}{_OAI_MID}{'b' * 74}\x07",
            f"{_ESC}]0;{_PEM_HEAD}%20RSA%20{_PEM_TAIL}\x07",
            f"{_ESC}P1;2AK%49A{_TAIL16}{_ESC}\\",
            f"{_ESC}XAK%49A{_TAIL16}{_ESC}\\",
            f"{_ESC}^AK%49A{_TAIL16}{_ESC}\\",
            f"{_ESC}_AK%49A{_TAIL16}{_ESC}\\",
            f"\x9d0;AK%49A{_TAIL16}\x07",
            f"\x9d0;AK%49A{_TAIL16}\x9c",
            f"\x90AK%49A{_TAIL16}\x9c",
            f"\x9fAK%49A{_TAIL16}\x9c",
            f"\x9d0;AK\u200bIA{_TAIL16}\x9c",
            f"{_ESC}]0;title AK%49A{_TAIL16} {_ESC}]0;end\x07",
            f"%1b]0;AK%2549A{_TAIL16}%07",
            f"\\x1b]0;AK\\\\x49A{_TAIL16}\\x07",
        ]
        for sample in key_payloads:
            with self.subTest(key_payload=repr(sample[:48])):
                self.assertEqual(scan.scan_text("term.log", sample), ["key shape at term.log:1"], repr(sample))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample))

        home_payloads = [
            f"{_ESC}]8;;file:///{_U}%2falice\x07link{_ESC}]8;;\x07",
            f"{_ESC}]8;;file:///{_U}%2falice{_ESC}\\link{_ESC}]8;;{_ESC}\\",
            f"{_ESC}]8;;file:///%55{_SERS}/alice\x07link{_ESC}]8;;\x07",
            f"{_ESC}]8;;file:///{_U}\u200b/alice\x07link{_ESC}]8;;\x07",
            f"{_ESC}]8;;file:///\\x55{_SERS}/alice\x07",
            f"{_ESC}]0;/{_U[0]}%73{_SERS[1:]}/alice\x07",
            f"{_ESC}]0;/U\u200b{_SERS}/alice\x07",
            f"{_ESC}P%2f{_U}%2falice{_ESC}\\",
            f"{_ESC}_%2f{_U}%2falice{_ESC}\\",
            f"\x9d8;;file:///{_U}%2falice\x07",
            f"{_ESC}]0;title /{_U}%2falice {_ESC}]0;end\x07",
        ]
        for sample in home_payloads:
            with self.subTest(home_payload=repr(sample[:48])):
                self.assertTrue(scan.has_home_path(sample), repr(sample))
                got = scan.scan_text("term.log", sample)
                self.assertEqual(len(got), 1, got)
                self.assertIn("home-directory path at term.log:1", got[0])
                self.assertNotIn("alice", " ".join(got))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", repr(sample))

        # Downstream caller door: road/decide.py renders status descriptions through scan.shown().
        status = {
            "context": "attack",
            "state": "success",
            "description": key_payloads[0],
            "creator": {"login": "reviewer-bot"},
            "url": f"https://api.github.com/repos/o/r/statuses/{_SHA40}",
        }
        _ok, words = decide.attack(True, False, [status], ("reviewer-bot", False), _SHA40, author="maker-bot")
        self.assertIn("[redacted]", words)
        self.assertNotIn(_TAIL16, words)

        # End-to-end scan_change check on file, symlink target, and commit message.
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "leak.log").write_text(key_payloads[0] + "\n" + home_payloads[0] + "\n", encoding="utf-8")
            os.symlink(home_payloads[0].replace("\x1b", "").replace("\x07", ""), root / "clean_link")
            got = scan.scan_change(td, [("A", "leak.log")], messages=[key_payloads[4], home_payloads[3]])
            self.assertEqual(
                got,
                [
                    "key shape at leak.log:1",
                    "home-directory path at leak.log:2 (use a relative path or an environment variable)",
                    "key shape at commit message 1:1",
                    "home-directory path at commit message 2:1 (use a relative path or an environment variable)",
                ],
            )
            joined = " ".join(got)
            self.assertNotIn(_TAIL16, joined)
            self.assertNotIn("alice", joined)

        # Control: decoy OSC splitting a token remains caught (skip_strs=True preserved).
        self.assertTrue(scan.has_home_path(f"/U{_ESC}]0;decoy\x07{_SERS}/alice"))
        self.assertEqual(scan.scan_text("f.txt", f"AK{_ESC}]0;decoy\x07IA{_TAIL16}"), ["key shape at f.txt:1"])

    def test_f2_mixed_slash_urls_and_hyphen_dot_file_schemes_are_caught(self):
        samples = [
            f"https://example.com/{_U}\\alice",
            f"https://example.com/{_H}\\alice",
            f"https://example.com/private/{_U}\\alice",
            f"https://example.com/mnt/c/{_U.lower()}\\alice",
            f"https://example.com/mnt/c/{_U.lower()}/alice\\sub",
            f"https://example.com/C:/{_U.lower()}/alice\\sub",
            f"https://example.com/foo\\C:/{_U.lower()}/alice",
            f"foo-file://localhost/private/{_U}/alice",
            f"foo.file://localhost/private/{_U}/alice",
        ]
        for sample in samples:
            with self.subTest(sample=sample):
                self.assertTrue(scan.has_home_path(sample), f"bypassed has_home_path: {sample}")
                findings = scan.scan_text("doc.md", sample)
                self.assertEqual(len(findings), 1, findings)
                self.assertIn("home-directory path at doc.md:1", findings[0])
                self.assertNotIn("alice", " ".join(findings))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]")

        # Negative controls: clean URLs, libration-ci, profile://, and escaped newline after /home stay clean.
        for benign in (
            f"https://example.com/{_U}/alice",
            f"https://example.com/{_H}/bob",
            f"https://example.com/{_U}\\libration-ci",
            f"https://example.com/{_H}\\n",
            f"profile://example.com/{_U}/alice",
            f"https://example.com/{_U}/libration-ci\\sub",
        ):
            with self.subTest(benign=benign):
                self.assertFalse(scan.has_home_path(benign), benign)
                self.assertEqual(scan.scan_text("doc.md", benign), [])

    def test_f3_ansi_cf_boundaries_compound_mounts_homoglyphs_and_combined_csi(self):
        home_samples = [
            f"prefix{_ESC}[mfile:///{_U}/alice",
            f"prefix{_ESC}[mfile:///{_H}/alice",
            f"prefix{_CSI8}mfile:///{_U}/alice",
            f"prefix{_ESC}[31mfile:///{_U}%2falice",
            f"prefix\u200bfile:///{_U}%2falice",
            f"prefix{_ESC}[31mfile://localhost/private/{_U}/alice",
            f"prefix{_ESC}[31mC:/{_U.lower()}/alice",
            f"prefix\u200bC:/{_U.lower()}%2falice",
            f"prefix{_ESC}[31m\uff0f{_U}\uff0falice",
            f"prefix{_ESC}[31m\u2044{_U}\u2044alice",
            f"prefix{_ESC}[31m\u2215{_U}\u2215alice",
            f"prefix{_ESC}[31m\u29f8{_U}\u29f8alice",
            f"prefix{_ESC}[31mC\uff1a\uff0f{_U.lower()}\uff0falice",
            f"prefix{_ESC}[31m/mnt/c{_ESC}[31m/{_U.lower()}/alice",
            f"prefix\u200b/mnt/c\u200b/{_U.lower()}/alice",
            f"prefix{_ESC}[31m/cygdrive/c{_ESC}[31m/{_U.lower()}/alice",
            f"/U{_ESC}[3{_ESC}[1mmse{_CSI8}mrs/alice",
            f"{_ESC}[1{_ESC}]0;x\x07m/U{_CSI8}m{_SERS}/alice",
        ]
        for sample in home_samples:
            with self.subTest(home_sample=repr(sample)):
                self.assertTrue(scan.has_home_path(sample), f"bypassed has_home_path: {sample!r}")
                findings = scan.scan_text("paths.txt", sample)
                self.assertEqual(len(findings), 1, findings)
                self.assertIn("home-directory path at paths.txt:1", findings[0])
                self.assertNotIn("alice", " ".join(findings))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", repr(sample))

        combined_key = f"AK{_ESC}[3{_ESC}[1mmI{_CSI8}mA{_TAIL16}"
        self.assertEqual(scan.scan_text("keys.txt", combined_key), ["key shape at keys.txt:1"])
        self.assertEqual(scan.shown(combined_key), "[redacted]")

        # Linear-time scaling check on OSC and mixed-slash stress payloads.
        for idx, payload in enumerate((
            f"{_ESC}]0;a\x07" * 4000 + " " + _U.lower(),
            f"{_ESC}]" * 12000 + " " + _U.lower(),
            f"https://example.com/{_U}" + "\\" * 12000 + "!",
            (f":a://x/{_U}\\" * 2000),
        )):
            with self.subTest(redos_payload=idx, length=len(payload)):
                t0 = time.process_time()
                findings = scan.scan_text("stress.txt", payload)
                dt = time.process_time() - t0
                self.assertEqual(findings, [])
                self.assertLess(dt, 0.08, f"payload {idx} took {dt:.4f}s CPU")


if __name__ == "__main__":
    unittest.main()
