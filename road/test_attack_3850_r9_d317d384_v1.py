#!/usr/bin/env python3
"""Adversarial witness for PR #3850 Round 9 (d317d384, Independent Adversarial Verifier).

Covers six blocking defects in road/scan.py across O(N) DoS resistance, zero-FP terminal/code
scanning, Wall 4 (#767 credential scanning), #762 (personal home-directory path scanning), and
#959 (shown() redaction / road/decide.py):

  F1. road/scan.py (_normalize_views lines 189-214):
      (a) Residual view-explosion DoS: with R8's str_ab=1 expanding _strip_modes() to 24 modes,
          when a subset of modes collapses in Pass 0 so `lost` sets all five expansion flags
          (lc1/ln0/lks/lsa/lsp) while >=10 modes stay distinct in `smap`, lines 195-214 expand
          frontier x outs x ms x emit with no global cap -> ~13,971 distinct views on a single
          1.2 KB benign line (~0.5s CPU at 1.2 KB, ~1.0-1.3s CPU at 2.2 KB across scan_text()
          and shown()).
      (b) Cross-pass mode-pruning bypasses (introduced by R9's `seen_sigs`/`lost` pruning):
          pre-populating `seen_sigs = {(False, sig0)}` when `lost` is empty and restricting
          line 210 to one-way mode flips (never flipping nested False->True, bare_csi
          True->False, or skip_strs True->False when lks=False) plus `mode=None` u1->u2
          signature poisoning allow two-layer raw+encoded ANSI/C1/OSC obfuscation to bypass
          Wall-4 (#767) and #762 scanning and shown() / decide.py redaction.

  F2. road/scan.py (skip_str lines 41-46, _ansi_sig line 175):
      (a) str_ab=1 treats a string control as closed whenever `sc[0][1] >= ep[0]`. An unclosed
          VT500 APC/DCS/OSC aborted by CSI (e.g. \\x1b_u\\x1b[0m) followed by secret prefix +
          ground-state ST/BEL (\\x1b\\\\ or \\x07 or \\x9c) + a closed decoy string control
          containing CSI or C1 bytes (\\x1b]0;decoy\\x1b[31mb\\x07) satisfies ep[0] < sc[0][1],
          so str_ab=1 swallows the secret prefix while nested=False leaks `b` and
          skip_strs=False leaks decoy text.
      (b) _ansi_sig requires two string introducers for sa=True; a single unclosed string
          aborted by CSI combined with a nested CSI (\\x1b[3\\x1b[1mm) before trailing ST/BEL
          defeats every variant in _strip_modes().

  F3. road/scan.py (_URL_SKIP line 23, PATH_START line 30, has_home_path line 221):
      Parameterized ANSI SGR color codes immediately preceding benign http(s):// URLs
      (\\x1b[32mhttps://example.com/<U>/alice\\x1b[0m, \\x1b[0mhttps://..., \\x9b32mhttps://...)
      end in digits + 'm', blocking _URL_SKIP's (?<![/\\w.+-])[A-Za-z] scheme anchor on the
      raw pre-strip match so PATH_START falls through to {_S}{2}{_UNC_BODY} on `//host/...`,
      causing false positives in has_home_path(), scan_text(), scan_change(), and destructive
      redaction in shown() / road/decide.py.

  F4. road/scan.py (_FILE_USERINFO line 12, _normalize_views line 200):
      (a) _FILE_USERINFO's case-insensitive backslash lookahead blocks valid Windows backslash
          `file:\\\\` URIs whose userinfo starts with hex/unicode-shaped text (`file:\\\\x75@...`,
          `file:\\\\X75@...`, `file:\\\\u0075@...`, `file:\\\\N{a}@...`), and rejecting `/` and
          `\\` in userinfo allows encoded userinfo separators paired with encoded `@`
          (`file://user%2fpass%40localhost/...`, `file://user%5cpass%40localhost/...`,
          `file://user\\x2fpass\\x40localhost/...`) to decode before userinfo stripping and
          bypass #762 detection and shown() redaction.
      (b) When a UNC or WSL home path contains a double-backslash hex/unicode escape
          (`\\\\server/\\\\x75<tail>/alice`, `\\\\wsl.localhost/Ubuntu/\\\\x68<tail>/alice`), u1
          (_HEX_U1) skips `\\\\x..` while u2 collapses all `\\\\` to `\\`, destroying the
          leading `\\\\` of the UNC/WSL path.

  F5. road/scan.py (_CONT_DONE line 20, _CONT_PART line 21, peek_vis line 74, _is_cont 89-95):
      (a) _CONT_DONE unconditionally suppresses space insertion after `/private`, `/var`,
          `/mnt/c`, `/cygdrive/c`, `/System/Volumes/Data`, `/Volumes/<vol>` without inspecting
          what follows, and _CONT_PART (`vol`, `ntd`, `wsl`) permits mount/UNC chains, so a
          single plain ANSI SGR code (e.g. `/private\\x1b[31m/mnt/c/<u-root>/alice`,
          `/Volumes\\x1b[31m/mnt/c/<u-root>/alice`, `\\\\?\\UNC\\x1b[31m/mnt/c/<u-root>/alice`)
          bypasses #762 detection and shown() redaction.
      (b) peek_vis() breaks on `\\` inside hex/unicode escapes in path segments
          (`prefix\\u200b//server\\u200b/u\\x7\\u200b3<tail>/alice`,
          `prefix\\u200bfile://localhost\\u200b/u\\x7\\u200b3<tail>/alice`), truncating the segment
          and causing _is_cont() to split the UNC/file:// host from its user-root segment.

  F6. road/scan.py (_tail_pending line 166, _dk_push lines 150-155):
      (a) _tail_pending() looks back 131 chars for unclosed `\\N{` even though the longest
          Unicode character name is 88 chars while Anthropic keys are 108-110 chars; a benign
          unclosed `\\N{` before an Anthropic key with a split hex/unicode escape suppresses
          key_tail() permanently, gluing trailing word text onto `AA` and defeating Wall 4.
      (b) When decoded buffer length exceeds 384 bytes in _dk_push(), requiring `sl == s0` and
          falling back only to `(nested=False, bare_csi=False, skip_strs=True)` drops keys
          preceded by a decoy `sk-proj-` with split 0-param 8-bit CSI (`%c\\u200b2%9bm`) or
          containing a >350-byte closed decoy OSC inside an unclosed OSC, bypassing Wall 4.

All fixture keys and personal paths are assembled dynamically so this file stays scan-clean
under both unmodified and cured road/scan.py.
Standard library only; zero database; runs on Python 3.12 and Python 3.14.
"""
from pathlib import Path
import sys
import tempfile
import time
import unittest

HERE = Path(__file__).resolve().parent
if (HERE / "scan.py").is_file() and str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import decide  # noqa: E402
import scan  # noqa: E402

_U = "Us" + "ers"
_U_LOW = _U.lower()
_SERS = "se" + "rs"
_H = "ho" + "me"
_H_UP = _H.upper()
_BS = "\\"
_BS2 = _BS * 2
_ESC = chr(0x1B)
_CSI8 = chr(0x9B)
_TAIL16 = "ABCDEFGH" + "IJKLMNOP"
_AK = "AK" + "IA"
_OAI_MID = "T3Bl" + "bkFJ"
_ANT = "sk-" + "ant-"
_SHA40 = "e" * 40


def _oai(kind="proj", left=74, right=74):
    return f"sk-{kind}-{'a' * left}{_OAI_MID}{'b' * right}"


def _ant_api(kind="api03", body=93, tail="AA"):
    return f"{_ANT}{kind}-{'c' * body}{tail}"


class Attack3850R9Scan(unittest.TestCase):
    def _assert_decide_redacts(self, payload, secret_fragment, want_marker):
        status = {
            "context": "attack",
            "state": "success",
            "description": payload,
            "creator": {"login": "reviewer-bot"},
            "url": f"https://api.github.com/repos/o/r/statuses/{_SHA40}",
        }
        _ok, words = decide.attack(True, False, [status], ("reviewer-bot", False), _SHA40, author="maker-bot")
        self.assertIn(want_marker, words)
        self.assertNotIn(secret_fragment, words)

    def test_f1_normalize_views_dos_and_cross_pass_mode_pruning_bypasses(self):
        # (a) Residual multi-variant view-explosion DoS (str_ab + collapsed bare_csi + \/ and \n/)
        raw = f"{_ESC}_a{_ESC}[0m{_ESC}]0;d{_ESC}[31mb\x07{_ESC}{_BS} {_CSI8}3{_CSI8}1mmX a\u200b/b "
        r1 = f"%1b_a%1b[0m%1b]0;d%1b[31mb%07%1b{_BS} %c2%9b3%c2%9b1mmX %c2%9bY a%e2%80%8b/b "
        r2 = f"%251b_a%251b[0m%251b]0;d%251b[31mb%2507%251b{_BS} %25c2%259b3%25c2%259b1mmX %25c2%259bY a%25e2%2580%258b/b "
        bs_decoy = (_BS * 6) + "x41 " + (_BS * 4) + "x2541 " + _BS + "/ " + _BS + "n/ "
        payload = raw + r1 + r2 + bs_decoy + ("x" * 1000) + " " + _U_LOW

        scan._strip_ansi.cache_clear()
        t0 = time.process_time()
        findings = scan.scan_text("dos.txt", payload)
        dt_scan = time.process_time() - t0
        with self.subTest("f1a_scan_dos"):
            self.assertEqual(findings, [])
            self.assertLess(
                dt_scan,
                0.15,
                f"scan_text on {len(payload)}-byte str_ab multi-variant line took {dt_scan:.4f}s CPU (view explosion DoS)",
            )

        scan._strip_ansi.cache_clear()
        t1 = time.process_time()
        redacted = scan.shown(payload)
        dt_shown = time.process_time() - t1
        with self.subTest("f1a_shown_dos"):
            self.assertNotIn("[redacted", redacted)
            self.assertLess(
                dt_shown,
                0.15,
                f"shown() on {len(payload)}-byte str_ab multi-variant line took {dt_shown:.4f}s CPU (view explosion DoS)",
            )

        # Positive control: real secret appended after the heavy multi-variant decoys is STILL caught.
        secret_key = f"{_AK[:2]}{_BS2}x2549A{_TAIL16}"
        self.assertEqual(scan.scan_text("dos.txt", f"{payload} {secret_key}"), ["key shape at dos.txt:1"])

        # (b) Cross-pass mode-pruning bypasses (nested False->True, bare_csi True->False, skip_strs True->False)
        key_bypasses = [
            f"a\u200b/b {_AK[:2]}{_ESC}[31{_ESC}[0mI%1b[3%1b[1mmA{_TAIL16}",
            f"%1b[31%1b[0mx {_AK[:2]}{_ESC}[31{_ESC}[0mI{_BS2}x1b[3{_BS2}x1b[1mmA{_TAIL16}",
            f"a\u200b/b {_AK[:2]}{_CSI8}mI%c2%9bA{_TAIL16}",
            f"%c2%9bm {_AK[:2]}{_CSI8}mI{_BS2}x9bA{_TAIL16}",
            f"{_ESC}]0;r\x07 a\u200b/b {_ESC}]0;d{_ESC}[31mb\x07 %1b]0;z%07 {_AK[:2]}{_ESC}]0;decoy\x07{_BS2}x1b_{_AK[2:]}{_TAIL16}{_BS2}x1b{_BS2}",
        ]
        for sample in key_bypasses:
            with self.subTest(key_bypass=repr(sample[:56])):
                self.assertEqual(scan.scan_text("cross.log", sample), ["key shape at cross.log:1"], repr(sample))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample))

        home_bypasses = [
            f"a\u200b/b /U{_ESC}[31{_ESC}[0ms%1b[3%1b[1mmers/alice",
            f"a\u200b/b /U{_CSI8}ms%c2%9bers/alice",
            f"{_ESC}]0;r\x07 a\u200b/b {_ESC}]0;d{_ESC}[31mb\x07 %1b]0;z%07 /U{_ESC}]0;decoy\x07{_BS2}x1b_{_SERS}/alice{_BS2}x1b{_BS2}",
        ]
        for sample in home_bypasses:
            with self.subTest(home_bypass=repr(sample[:56])):
                self.assertTrue(scan.has_home_path(sample), repr(sample))
                got = scan.scan_text("cross.log", sample)
                self.assertEqual(len(got), 1, got)
                self.assertIn("home-directory path at cross.log:1", got[0])
                self.assertNotIn("alice", " ".join(got))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", repr(sample))

        self._assert_decide_redacts(key_bypasses[0], _TAIL16, "[redacted]")
        self._assert_decide_redacts(home_bypasses[0], "alice", "[redacted home-directory path]")

    def test_f2_vt500_str_ab_st_before_decoy_and_single_introducer_nested_csi(self):
        key_payloads = [
            # (a) Ground-state ST/BEL before closed decoy string defeats str_ab=1 `sc[0][1] >= ep[0]`
            f"{_ESC}_u{_ESC}[0m{_AK[:2]}{_ESC}{_BS}{_ESC}]0;decoy{_ESC}[31mb\x07{_AK[2:]}{_TAIL16}",
            f"{_ESC}]0;u{_ESC}[0m{_AK[:2]}\x07{_ESC}_decoy{_ESC}[31mb{_ESC}{_BS}{_AK[2:]}{_TAIL16}",
            f"{_ESC}]0;u{_ESC}[0m{_AK[:2]}\x07{_ESC}Pdecoy{_ESC}[31mb{_ESC}{_BS}{_AK[2:]}{_TAIL16}",
            f"{_ESC}_u{_ESC}[0m{_AK[:2]}{_ESC}{_BS}{_ESC}]0;decoy\x80b\x07{_AK[2:]}{_TAIL16}",
            f"\x9fu{_ESC}[0m{_AK[:2]}\x9c{_ESC}]0;decoy{_ESC}[31mb\x07{_AK[2:]}{_TAIL16}",
            f"{_ESC}_u{_ESC}[0m{_ANT}ap{_ESC}{_BS}{_ESC}]0;decoy{_ESC}[31mb\x07i03-" + ("c" * 93) + "AA",
            f"{_ESC}_u{_ESC}[0msk-pr{_ESC}{_BS}{_ESC}]0;decoy{_ESC}[31mb\x07oj-" + ("a" * 74) + _OAI_MID + ("b" * 74),
            # (b) Single string introducer (sa=False) aborted by CSI + nested CSI before trailing ST/BEL
            f"{_AK[:2]}{_ESC}_decoy{_ESC}[0mI{_ESC}[3{_ESC}[1mmA{_TAIL16}{_ESC}{_BS}",
            f"{_AK[:2]}{_ESC}Pdecoy{_ESC}[0mI{_ESC}[3{_ESC}[1mmA{_TAIL16}{_ESC}{_BS}",
            f"{_AK[:2]}{_ESC}]0;decoy{_ESC}[0mI{_ESC}[3{_ESC}[1mmA{_TAIL16}\x07",
        ]
        for sample in key_payloads:
            with self.subTest(key_sample=repr(sample[:48])):
                self.assertEqual(scan.scan_text("term.log", sample), ["key shape at term.log:1"], repr(sample))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample))

        home_payloads = [
            f"{_ESC}_u{_ESC}[0m/U{_ESC}{_BS}{_ESC}]0;decoy{_ESC}[31mb\x07{_SERS}/alice",
            f"{_ESC}]0;u{_ESC}[0m/U\x07{_ESC}_decoy{_ESC}[31mb{_ESC}{_BS}{_SERS}/alice",
            f"/U{_ESC}_decoy{_ESC}[0ms{_ESC}[3{_ESC}[1mmers/alice{_ESC}{_BS}",
        ]
        for sample in home_payloads:
            with self.subTest(home_sample=repr(sample[:48])):
                self.assertTrue(scan.has_home_path(sample), repr(sample))
                got = scan.scan_text("term.log", sample)
                self.assertEqual(len(got), 1, got)
                self.assertIn("home-directory path at term.log:1", got[0])
                self.assertNotIn("alice", " ".join(got))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", repr(sample))

        self._assert_decide_redacts(key_payloads[0], _TAIL16, "[redacted]")
        self._assert_decide_redacts(home_payloads[0], "alice", "[redacted home-directory path]")

        # Negative & O(N) controls
        self.assertEqual(scan.scan_text("term.log", f"{_ESC}_u{_ESC}[0mhi{_ESC}{_BS}{_ESC}]0;d{_ESC}[31mb\x07ok"), [])
        stress = (f"{_ESC}_a{_ESC}[0m{_ESC}{_BS}" * 1500) + f"{_ESC}]0;d{_ESC}[31mb\x07 " + _U_LOW
        t0 = time.process_time()
        self.assertEqual(scan.scan_text("stress.txt", stress), [])
        self.assertLess(time.process_time() - t0, 0.12)

    def test_f3_ansi_colored_http_https_urls_do_not_false_positive(self):
        benign_colored_urls = [
            f"{_ESC}[32mhttps://example.com/{_U}/alice{_ESC}[0m",
            f"{_ESC}[32mhttp://example.com/{_H}/bob{_ESC}[0m",
            f"{_ESC}[1;34mhttps://docs.example.com/{_H}/getting-started{_ESC}[0m",
            f"{_ESC}[0mhttps://example.com/{_U}/alice",
            f"{_CSI8}32mhttps://example.com/{_U}/alice{_CSI8}0m",
            f"({_ESC}[32mhttps://example.com/{_U}/alice{_ESC}[0m)",
            f"// note {_ESC}[32mhttps://example.com/{_U_LOW}/profile{_ESC}[0m",
        ]
        for sample in benign_colored_urls:
            with self.subTest(url=repr(sample)):
                self.assertFalse(scan.has_home_path(sample), f"false positive on colored URL: {sample!r}")
                self.assertEqual(scan.scan_text("term.log", sample), [], repr(sample))
                self.assertNotIn("[redacted", scan.shown(sample), repr(sample))

        # Positive controls: colored file://, mixed-slash URLs, non-scheme colons, and ANSI-prefixed home paths stay caught.
        for real_home in (
            f"{_ESC}[32mfile:///{_U}/alice{_ESC}[0m",
            f"{_ESC}[32mhttps://example.com/{_U}/alice{_BS}sub{_ESC}[0m",
            f"{_ESC}[32m/{_U}/alice{_ESC}[0m",
            f"foo:42://{_U}/alice",
            f"/usr/bin://{_U}/alice",
        ):
            with self.subTest(real_home=repr(real_home)):
                self.assertTrue(scan.has_home_path(real_home), repr(real_home))
                self.assertEqual(scan.shown(real_home), "[redacted home-directory path]", repr(real_home))

        # Linear-time control for CSI-prefixed URL lookalike
        stress = (f"{_ESC}[3" * 4000) + " " + _U_LOW
        t0 = time.process_time()
        self.assertEqual(scan.scan_text("stress.txt", stress), [])
        self.assertLess(time.process_time() - t0, 0.08)

    def test_f4_file_userinfo_backslash_encoded_at_and_unc_wsl_double_backslash_escapes(self):
        samples = [
            # (a) Backslash file:\\ URIs with hex/unicode-shaped userinfo & encoded slash + encoded '@'
            f"file:{_BS2}x75@localhost/private/{_U}/alice",
            f"file:{_BS2}X75@localhost/private/{_U}/alice",
            f"file:{_BS2}u0075@localhost/private/{_U}/alice",
            f"file:{_BS2}N{{a}}@localhost/private/{_U}/alice",
            f"file://user%2fpass%40localhost/private/{_U}/alice",
            f"file://user%5cpass%40localhost/private/{_U}/alice",
            f"file://user%2fpass%40localhost/mnt/c/{_U_LOW}/alice",
            f"file://user{_BS}x2fpass{_BS}x40localhost/{_U}/alice",
            f"file://user{_BS}x5cpass{_BS}x40localhost/{_U}/alice",
            # (b) UNC / WSL paths carrying double-backslash hex/unicode escapes
            f"{_BS2}server/{_BS2}x75{_SERS}/alice",
            f"{_BS2}server/{_BS2}u0075{_SERS}/alice",
            f"{_BS2}serve{_BS2}x72/{_U_LOW}/alice",
            f"{_BS2}wsl.localhost/Ubuntu/{_BS2}x68ome/alice",
            f"{_BS2}wsl$/Debian/{_BS2}x48OME/alice",
        ]
        for sample in samples:
            with self.subTest(sample=repr(sample)):
                self.assertTrue(scan.has_home_path(sample), f"bypassed has_home_path: {sample!r}")
                got = scan.scan_text("uri.txt", sample)
                self.assertEqual(len(got), 1, got)
                self.assertIn("home-directory path at uri.txt:1", got[0])
                self.assertNotIn("alice", " ".join(got))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", repr(sample))

        self._assert_decide_redacts(samples[0], "alice", "[redacted home-directory path]")
        self._assert_decide_redacts(samples[4], "alice", "[redacted home-directory path]")
        self._assert_decide_redacts(samples[9], "alice", "[redacted home-directory path]")

        # Negative controls: benign file:// URI with email in path and benign UNC share stay clean.
        for benign in (
            "file://localhost/etc/mail/alice@example.com",
            f"file://user%2fpass%40localhost/etc/hosts",
            f"{_BS2}server/{_BS2}x70ublic/readme.txt",
        ):
            with self.subTest(benign=benign):
                self.assertFalse(scan.has_home_path(benign), benign)
                self.assertEqual(scan.scan_text("uri.txt", benign), [])

    def test_f5_cont_done_cont_part_and_peek_vis_hex_escape_bypasses(self):
        samples = [
            # (a) Unchecked _CONT_DONE & overly permissive _CONT_PART (vol/ntd/wsl)
            f"/private{_ESC}[31m/mnt/c/{_U_LOW}/alice",
            f"/var{_ESC}[31m/mnt/c/{_U_LOW}/alice",
            f"/private{_ESC}[31m/private/{_U}/alice",
            f"/var{_ESC}[31m/var/{_H}/alice",
            f"/Volumes/disk{_ESC}[31m/mnt/c/{_U_LOW}/alice",
            f"/mnt/c{_ESC}[31m/private/{_U}/alice",
            f"/System/Volumes/Data{_ESC}[31m/mnt/c/{_U_LOW}/alice",
            f"/private{_ESC}[31m{_BS2}server/{_U_LOW}/alice",
            f"/Volumes{_ESC}[31m/mnt/c/{_U_LOW}/alice",
            f"/Volumes{_ESC}[31m{_BS2}server/{_U_LOW}/alice",
            f"{_BS2}?{_BS}UNC{_ESC}[31m/mnt/c/{_U_LOW}/alice",
            f"//wsl.localhost{_ESC}[31m{_BS2}server/{_U_LOW}/alice",
            # (b) peek_vis() breaks prematurely on backslash of hex/unicode escape inside a segment
            f"prefix\u200b//server\u200b/u{_BS}x7\u200b3ers/alice",
            f"prefix\u200bfile://localhost\u200b/u{_BS}x7\u200b3ers/alice",
            f"prefix\u200bfile://localhost\u200b/u{_BS}u007\u200b3ers/alice",
            f"prefix\u200b//server\u200b/u{_BS}u007\u200b3ers/alice",
        ]
        for sample in samples:
            with self.subTest(sample=repr(sample[:56])):
                self.assertTrue(scan.has_home_path(sample), f"bypassed has_home_path: {sample!r}")
                got = scan.scan_text("paths.txt", sample)
                self.assertEqual(len(got), 1, got)
                self.assertIn("home-directory path at paths.txt:1", got[0])
                self.assertNotIn("alice", " ".join(got))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", repr(sample))

        self._assert_decide_redacts(samples[0], "alice", "[redacted home-directory path]")
        self._assert_decide_redacts(samples[12], "alice", "[redacted home-directory path]")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "homes.log"
            p.write_text(samples[0] + "\n" + samples[12] + "\n", encoding="utf-8")
            got = scan.scan_change(td, [("A", "homes.log")])
            self.assertEqual(len(got), 2, got)
            self.assertNotIn("alice", " ".join(got))

        # Negative controls: genuine non-home mount/prefix paths stay clean.
        for benign in (
            f"/private/mnt/c/{_U_LOW}/alice",
            f"/var/var/{_H}/alice",
            f"/Volumes/mnt/c/{_U_LOW}/alice",
            f"prefix/{_U}/alice",
        ):
            with self.subTest(benign=benign):
                self.assertFalse(scan.has_home_path(benign), benign)
                self.assertEqual(scan.scan_text("paths.txt", benign), [])

    def test_f6_key_tail_tail_pending_bsn_and_dk_push_over_384_bypasses(self):
        payloads = [
            # (a) Benign unclosed \N{ before 108-110 char Anthropic key poisons _tail_pending()
            f"{_BS}N{{ {_ANT}api03-" + ("c" * 93) + f"A{_BS}x4\u200b1{_ESC}[0mnext",
            f"{_BS}N{{ {_ANT}api03-" + ("c" * 93) + f"A{_BS}u004\u200b1{_ESC}[0mnext",
            f"{_BS}N{{ {_ANT}admin01-" + ("c" * 93) + f"A{_BS}x4\u200b1{_ESC}[0mnext",
            # (b) >384-byte decoded buffer in _dk_push() with decoy sk-proj- + bare 8-bit CSI or large closed decoy OSC
            "%1\u200bb]0;sk-proj-" + ("x" * 300) + f"{_ANT}api03-" + ("c" * 40) + "%c\u200b2%9bm" + ("c" * 53) + f"AA{_ESC}[0mnext%07",
            "%1\u200bb]0;sk-proj-" + ("x" * 300) + f"sk-proj-" + ("a" * 74) + _OAI_MID + ("b" * 30) + f"{_BS}x9\u200bbm" + ("b" * 44) + f"{_ESC}[0mnext%07",
            "%1\u200bb_u%1b[0m" + f"{_ANT}api03-" + ("c" * 40) + "%1\u200bb]0;" + ("x" * 350) + "%07" + ("c" * 53) + f"AA{_ESC}[0mnext%1b{_BS}",
            "%1\u200bb]0;u%1b[0m" + f"{_ANT}api03-" + ("c" * 40) + "%1\u200bb]0;d%1b[31mb%07" + ("c" * 53) + f"AA{_ESC}[0mnext%07",
        ]
        for sample in payloads:
            with self.subTest(sample=repr(sample[:52])):
                self.assertEqual(scan.scan_text("keys.log", sample), ["key shape at keys.log:1"], repr(sample[:80]))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample[:80]))

        self._assert_decide_redacts(payloads[0], "cccccccccc", "[redacted]")
        self._assert_decide_redacts(payloads[3], "cccccccccc", "[redacted]")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "keys.log"
            p.write_text(payloads[0] + "\n" + payloads[3] + "\n", encoding="utf-8")
            got = scan.scan_change(td, [("A", "keys.log")])
            self.assertEqual(got, ["key shape at keys.log:1", "key shape at keys.log:2"])

        # Negative controls: plain oversized lookalikes stay rejected by (?![A-Za-z0-9_-]).
        for benign in (_oai("proj", 74, 75), _ant_api("api03", 93, "AAA")):
            with self.subTest(benign=benign[:24]):
                self.assertIsNone(scan.KEYS.search(benign))
                self.assertEqual(scan.scan_text("keys.log", benign), [])


if __name__ == "__main__":
    unittest.main()
