#!/usr/bin/env python3
"""Adversarial witness for PR #3850 Round 18 / local Round 14 (b45aee08).

Covers five BLOCKING defects strictly within the ratified Founder Ruling F1 threat model
(#1277, #3876: 0, 1, or 2 encoding layers; 0, 1, or 2 VT500 string-control families;
zero >=3 simultaneous VT500 families + nested C1 CSI restarts; everyday benign URLs/JSON;
bounded O(N) CPU; Wall 4 #767 credentials; #762 home paths; #959 shown() / road/decide.py):

  F1. road/scan.py (_has_obfuscated_key lines 1882-1891, shown lines 1894-1925):
      1-layer, zero-ANSI, zero-VT500 Wall 4 / #959 credential leak across 8 of 9 #767
      vendor key shapes: shown() never checks _has_key(sub) after KEYS.sub("[redacted]", t),
      and both shown() and _has_obfuscated_key() rely solely on
      [m.group(0) for m in KEYS.finditer(v)] != raw_ln_keys. When a normalized view drops
      the raw key (via %41/\\x41/\\u0041 invalidating the trailing negative lookahead on an
      exact-length OpenAI/Anthropic key, or via _FILE_USERINFO stripping file://{raw_key}@)
      while decoding an obfuscated copy of the same key on the same line, the two lists
      match ([K] == [K]) and shown() / road/decide.py leak the full obfuscated credential
      verbatim.

  F2. road/scan.py (_URL_CONT_ESC line 204, _NEXT_SCHEME lines 207-210, _path_hit lines 1766-1797):
      Pure-ASCII, zero-VT500 defects in the rewritten _path_hit() / _NEXT_SCHEME parser:
      (a) Home-path bypasses: _TOKEN_TAIL excludes '|', and the win_end extension past '|'
          only runs when t[bs_end] in "nrtfv", so all 21 other Windows drive letters with
          '|' (https://example.com\\C|<U>/alice, \\D|<u_low>/alice) and \\a\\f|<u_low>/alice
          bypass; and hard_break=False (lines 1791-1797) skips PATH_START.finditer before
          jumping cur to tail_end, bypassing https://example.com\\file:////server/<u_low>/alice,
          \\file:///server/<u_low>/alice, \\a=C:\\<u_low>\\alice, \\a=C:<U>\\alice,
          \\a=C:\\<U>\\libration-ci, \\a=file:C:/<u_low>/alice, and \\a=file:///GLOBALROOT/...
      (b) Everyday benign JSON/Go/Python/ANSI URL false positives and destructive redaction:
          _NEXT_SCHEME requires (?<![A-Za-z0-9+.-]) (unlike _URL_PREFIX), so two benign URLs
          separated by \\n where the second carries a diff/list/ANSI prefix (-https://,
          +https://, 1.https://, \\x1b[31mhttps://, -ftp://, 1.http://) scan straight through
          the second URL and redact the whole string; and _URL_CONT_ESC omits ES6/Python
          \\u{26}/\\U00000026 and benign URL punctuation escapes (\\u002d, \\u002e, \\u0040).

  F3. road/scan.py (_CSI_LONG_PARAM / _collapse_key_buf lines 483-506, _compact_one_key_buf
      lines 509-522, _dk_update lines 529-574, key_tail lines 1141-1225, _kt_hit lines 635-667):
      1-layer, 0-to-1-family (OSC-only) key_tail() CPU DoS and Wall 4 exact-length key
      bypasses:
      (a) 1-layer, 1-family (OSC-only) cache-busting CPU DoS: repeating
          sk-proj-T3BlbkFJ<ch>%1b]0;x%07\\u200ba\\u200bb prevents _KEY_SENTINEL formation,
          keeps 4 active dk_bufs, busts dk_last_checked and _kt_hit lru_cache(512), and burns
          ~0.80-0.96s CPU on a single 6.2 KB benign line across scan_text() and shown().
      (b) 1-layer, 0-VT500-family _CSI_LONG_PARAM C1 CSI synthesis bypass: replacing 16
          spaces after \\x9b with "0" converts literal spaces (bare_csi=False) into a CSI
          parameter byte (\\x9b0s) that eats the 's' of sk-ant- / sk-proj-.
      (c) 1-layer, 1-family (OSC-only) _compact_one_key_buf() truncation: a ~550-byte closed
          OSC containing 12 SGRs or 55 tiny closed OSCs keeps segments <171 chars so
          compacted[-384:] chops off sk-ant-api03- / sk-proj-.
      (d) 1-layer, 1-family (OSC-only) _dk_update() 4-anchor cap ([ms[0]] + ms[-3:]) drops
          the real middle key when 1 decoy precedes it and 3 short decoys sit inside a
          closed OSC.

  F4. road/scan.py (_normalize_views lines 1630-1647, 1670-1695):
      Cross-pass Round-2 mode-gating bypasses strictly within 2 encoding layers and 1-2
      VT500 families (zero >=3 families, zero nested C1 CSI restarts): tag[4] (not is_std)
      suppresses bare_csi=True, skip_strs=False, and all str_ab modes in Round 2 whenever
      Pass 0/1 ran any non-standard mode (0-family raw C1 CSI or 1-family raw unclosed OSC),
      and Pass 1's short-circuit d1_modes omits str_ab.

  F5. road/scan.py (_cur_line_tail lines 950-953, _check_vol_tail lines 955-964, needs_sep
      lines 1067-1068):
      0-to-1-layer, single-SGR, 0-VT500-family home-path continuation & fusion bypasses:
      (a) _check_vol_tail() hardcodes "olumes" in lt_l (missing any 1-layer encoded letter
          of "olumes" such as /V%6flumes/, /Vo%6cumes/, /Vol\\x75mes/) and _cur_line_tail()
          truncates at 256 chars (missing zero-encoding macOS volume names >256 chars).
      (b) needs_sep() treats leading '\\' of 1-layer \\xHH/\\uHHHH escapes as a path
          separator and calls _is_cont(buf, "\\\\", pos) without decoding first, fusing
          /Volumes, //wsl.localhost, or \\\\?\\UNC onto split \\x63:/<u_low>/alice,
          \\u0063:/<u_low>/alice, \\x43:\\<U>\\libration-ci, \\x43:<U>/alice, or
          \\x66ile:////server/<u_low>/alice.

All fixture keys and personal paths are assembled dynamically so this file stays scan-clean.
Standard library only; zero database; runs on Python 3.12 and Python 3.14.
"""
import json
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
_UL = _U.lower()
_H = "ho" + "me"
_ESC = chr(0x1B)
_CSI8 = chr(0x9B)
_ZWSP = chr(0x200B)
_AK = "AK" + "IA"
_TAIL16 = "ABCDEFGH" + "IJKLMNOP"
_AWS = _AK + _TAIL16
_OAI_MID = "T3Bl" + "bkFJ"
_ANT = "sk-" + "ant-"
_K_OAI = f"sk-proj-{'a' * 74}{_OAI_MID}{'b' * 74}"
_K_ANT = f"{_ANT}api03-{'c' * 93}AA"
_SHA40 = "a" * 40


class Attack3850R14Scan(unittest.TestCase):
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

    def _assert_decide_preserves(self, payload, want_fragment):
        status = {
            "context": "attack",
            "state": "success",
            "description": payload,
            "creator": {"login": "reviewer-bot"},
            "url": f"https://api.github.com/repos/o/r/statuses/{_SHA40}",
        }
        _ok, words = decide.attack(True, False, [status], ("reviewer-bot", False), _SHA40, author="maker-bot")
        self.assertNotIn("[redacted", words)
        self.assertIn(want_fragment, words)

    def test_f1_shown_key_swap_leaks_obfuscated_credentials_across_vendor_shapes(self):
        # Positive controls: standalone obfuscated keys redact cleanly; plain key + %20 preserves context.
        self.assertEqual(scan.shown(f"sk-an%74-{_K_ANT[7:]}"), "[redacted]")
        self.assertEqual(scan.shown(f"ok %20 {_AWS}"), "ok %20 [redacted]")

        # Exact-length OpenAI & Anthropic key-swap via 1-layer trailing word char (0 ANSI, 0 VT500)
        exact_swaps = [
            ("OAI %41+%6f", f"{_K_OAI}%41 sk-pr%6fj-{_K_OAI[8:]}", "aaaaaaaaaa"),
            ("OAI \\x41+\\x6f", f"{_K_OAI}\\x41 sk-pr\\x6fj-{_K_OAI[8:]}", "aaaaaaaaaa"),
            ("ANT %41+%74", f"{_K_ANT}%41 sk-an%74-{_K_ANT[7:]}", "cccccccccc"),
            ("ANT \\u0041+\\u0074", f"{_K_ANT}\\u0041 sk-an\\u0074-{_K_ANT[7:]}", "cccccccccc"),
        ]
        for label, sample, frag in exact_swaps:
            with self.subTest(exact_swap=label):
                self.assertEqual(scan.scan_text("k.txt", sample), ["key shape at k.txt:1"])
                self.assertTrue(scan._has_obfuscated_key(sample), f"_has_obfuscated_key returned False on {label}")
                self.assertEqual(scan.shown(sample), "[redacted]", f"shown() leaked credential on {label}")
                self._assert_decide_redacts(sample, frag, "[redacted]")

        # file://{raw_key}@localhost/etc/hosts {obf_key} swap across 8 of 9 #767 vendor key shapes
        vendor_swaps = [
            ("AWS", _AWS, f"AK%49A{_TAIL16}", _TAIL16),
            ("AWS_hex", _AWS, f"AK\\x49A{_TAIL16}", _TAIL16),
            ("GitHub", "gh" + "p_" + "A" * 36, "gh%70_" + "A" * 36, "AAAAAAAAAA"),
            ("Slack", "xo" + "xb-" + "12345" + "67890-abc", "xo%78b-" + "12345" + "67890-abc", "12345" + "67890"),
            ("LegacySK", "sk-" + "a" * 34, "s%6b-" + "a" * 34, "aaaaaaaaaa"),
            ("Google", "AI" + "za" + "B" * 35, "AI%7aa" + "B" * 35, "BBBBBBBBBB"),
            ("OpenAI", _K_OAI, f"sk-pr%6fj-{_K_OAI[8:]}", "aaaaaaaaaa"),
            ("AntAPI", _K_ANT, f"sk-an%74-{_K_ANT[7:]}", "cccccccccc"),
            ("AntOAT", f"{_ANT}oat01-" + "d" * 67, "sk-an%74-oat01-" + "d" * 67, "dddddddddd"),
        ]
        for name, raw_k, obf_k, frag in vendor_swaps:
            sample = f"file://{raw_k}@localhost/etc/hosts {obf_k}"
            with self.subTest(vendor_swap=name):
                self.assertEqual(scan.scan_text("k.txt", sample), ["key shape at k.txt:1"])
                self.assertTrue(scan._has_obfuscated_key(sample), f"_has_obfuscated_key returned False on {name}")
                self.assertEqual(scan.shown(sample), "[redacted]", f"shown() leaked {name} credential")
                self._assert_decide_redacts(sample, frag, "[redacted]")

    def test_f2_path_hit_drive_pipe_file_uri_bypasses_and_benign_url_false_positives(self):
        # Positive controls
        self.assertTrue(scan.has_home_path(f"C|{_U}/alice"))
        self.assertTrue(scan.has_home_path(f"file:////server/{_UL}/alice"))
        self.assertTrue(scan.has_home_path(f"https://example.com\\f:/{_UL}/alice"))
        self.assertTrue(scan.has_home_path(f"https://example.com\\r|{_UL}/alice"))
        self.assertFalse(scan.has_home_path(f"-https://b.example/{_H}/docs"))
        self.assertFalse(scan.has_home_path(f"+https://b.example/{_H}/docs"))
        self.assertFalse(scan.has_home_path(f"1.https://b.example/{_H}/docs"))
        self.assertFalse(scan.has_home_path(f"https://example.com/a?p=C:/{_UL}/alice"))

        # (a) Pure-ASCII, zero-ANSI home-path bypasses after URL backslash breakout
        bypasses = [
            f"https://example.com\\C|{_U}/alice",
            f"https://example.com\\C|{_UL}/alice",
            f"https://example.com\\D|{_UL}/alice",
            f"https://example.com\\a\\f|{_UL}/alice",
            f"https://example.com\\file:////server/{_UL}/alice",
            f"https://example.com\\file:///server/{_UL}/alice",
            f"https://example.com\\a=C:\\{_UL}\\alice",
            f"https://example.com\\a=C:/{_UL}/alice",
            f"https://example.com\\a=C:{_U}\\alice",
            f"https://example.com\\a=C:{_U}/alice",
            f"https://example.com\\a=C:\\{_U}\\libration-ci",
            f"https://example.com\\a=file:C:/{_UL}/alice",
            f"https://example.com\\a=file:////server/{_UL}/alice",
            f"https://example.com\\a=file:///GLOBALROOT/Device/Vol/{_UL}/alice",
        ]
        for sample in bypasses:
            with self.subTest(bypass=sample):
                self.assertTrue(scan.has_home_path(sample), f"bypassed has_home_path: {sample!r}")
                got = scan.scan_text("u.txt", sample)
                self.assertEqual(len(got), 1, got)
                self.assertIn("home-directory path at u.txt:1", got[0])
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", sample)

        self._assert_decide_redacts(bypasses[0], "alice", "[redacted home-directory path]")
        self._assert_decide_redacts(bypasses[4], "alice", "[redacted home-directory path]")
        self._assert_decide_redacts(bypasses[6], "alice", "[redacted home-directory path]")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "u.txt"
            p.write_text(bypasses[0] + "\n" + bypasses[4] + "\n" + bypasses[6] + "\n", encoding="utf-8")
            got = scan.scan_change(td, [("A", "u.txt")])
            self.assertEqual(len(got), 3, got)

        # (b) Everyday benign JSON/Go/Python/ANSI URLs must NOT false-positive or redact
        benign_urls = [
            json.dumps(f"https://a.example/x\n-https://b.example/{_H}/docs"),
            json.dumps(f"https://a.example/x\n+https://b.example/{_H}/docs"),
            json.dumps(f"https://a.example/x\n1.https://b.example/{_H}/docs"),
            f"https://a.example/x\\n{_ESC}[31mhttps://b.example/{_H}/docs{_ESC}[0m",
            f"https://a.example/x\\n-ftp://files.example/{_U}/pub",
            f"https://a.example/x\\n1.http://b.example/{_U}/guide",
            f"https://a.example/{_U}/alice\\u{{26}}a=1",
            f"https://a.example/{_U}/alice\\U00000026a=1",
            f"https://a.example/{_U}/alice\\u002d1",
            f"https://a.example/{_U}/alice\\u002ehtml",
            f"https://a.example/{_U}/alice\\u0040v2",
        ]
        for sample in benign_urls:
            with self.subTest(benign=sample):
                self.assertFalse(scan.has_home_path(sample), f"false positive on benign URL: {sample!r}")
                self.assertEqual(scan.scan_text("b.json", sample), [], sample)
                self.assertNotIn("[redacted", scan.shown(sample), sample)

        self._assert_decide_preserves(benign_urls[0], "b.example")
        self._assert_decide_preserves(benign_urls[6], "a.example")

    def test_f3_key_tail_1fam_dos_c1_space_synthesis_closed_osc_truncation_and_5_anchors(self):
        # Positive & negative controls
        self.assertEqual(scan.scan_text("k.txt", f"{_K_ANT}{_ESC}[0mextra"), ["key shape at k.txt:1"])
        self.assertEqual(scan.scan_text("k.txt", f"{_K_ANT}A"), [])

        # (a) 1-layer, 1-family (OSC-only) cache-busting CPU DoS on a 6.2 KB benign line
        raw_1fam = f"{_ESC}]0;a{_ESC}[0m\x07{_ESC}]0;b{_ESC}[31mc\x07"
        dos_1fam = (
            raw_1fam
            + "%1b]0;a%1b[31%1b[0m%07%1b]0;b%1b[31mc%07 "
            + "".join(f"sk-proj-{_OAI_MID}{chr(65 + (i % 26))}%1b]0;x%07{_ZWSP}a{_ZWSP}b" for i in range(200))
        )
        scan._strip_ansi.cache_clear()
        scan._match_chunk.cache_clear()
        scan._kt_hit.cache_clear()
        t0 = time.process_time()
        got_dos = scan.scan_text("dos.txt", dos_1fam)
        dt_scan = time.process_time() - t0
        with self.subTest("f3a_scan_1fam_dos"):
            self.assertEqual(got_dos, [])
            self.assertLess(
                dt_scan,
                0.12,
                f"scan_text() on {len(dos_1fam)}-byte 1-layer 1-family OSC line took {dt_scan:.4f}s CPU",
            )

        scan._strip_ansi.cache_clear()
        scan._match_chunk.cache_clear()
        scan._kt_hit.cache_clear()
        t1 = time.process_time()
        sh_dos = scan.shown(dos_1fam)
        dt_shown = time.process_time() - t1
        with self.subTest("f3a_shown_1fam_dos"):
            self.assertNotIn("[redacted", sh_dos)
            self.assertLess(
                dt_shown,
                0.12,
                f"shown() on {len(dos_1fam)}-byte 1-layer 1-family OSC line took {dt_shown:.4f}s CPU",
            )

        # (b) 1-layer, 0-VT500-family _CSI_LONG_PARAM C1 CSI synthesis bypass (\x9b + 16 spaces -> \x9b0)
        # (c) 1-layer, 1-family (OSC-only) _compact_one_key_buf() truncation via SGRs or tiny OSCs
        # (d) 1-layer, 1-family (OSC-only) _dk_update() 5-prefix anchor drop
        key_bypasses = [
            ("c1_16sp_hex_ant",
             "s" + ("a" * 100) + f"\\x{_ZWSP}9b" + (" " * 16) + f"{_ANT}api03-" + ("c" * 93) + f"A%4{_ZWSP}1{_ESC}[0mextra"),
            ("c1_16sp_uni_ant",
             "s" + ("a" * 100) + f"\\u00{_ZWSP}9b" + (" " * 16) + f"{_ANT}api03-" + ("c" * 93) + f"A%4{_ZWSP}1{_ESC}[0mextra"),
            ("c1_16sp_hex_oai",
             "s" + ("a" * 100) + f"\\x{_ZWSP}9b" + (" " * 16) + "sk-proj-" + ("a" * 74) + _OAI_MID + ("b" * 73) + f"%6{_ZWSP}2{_ESC}[0mextra"),
            ("osc_12_sgrs_ant",
             f"{_ANT}api03-" + ("c" * 45) + f"%1{_ZWSP}b]0;" + ("a" * 30 + "%1b[0m") * 12 + "%07" + ("c" * 48) + f"AA{_ESC}[0mextra"),
            ("osc_12_sgrs_oai",
             "sk-proj-" + ("a" * 74) + _OAI_MID + ("b" * 30) + f"%1{_ZWSP}b]0;" + ("a" * 30 + "%1b[0m") * 12 + "%07" + ("b" * 44) + f"{_ESC}[0mextra"),
            ("55_tiny_oscs_ant",
             f"{_ANT}api03-" + ("c" * 45) + (f"%1{_ZWSP}b]0;a%07" * 55) + ("c" * 48) + f"AA{_ESC}[0mextra"),
            ("5_sk_prefixes_ant",
             "%20sk-proj-" + ("z " * 140) + f"{_ANT}api03-" + ("c" * 40) + f"%1{_ZWSP}b]0;" + ("w " * 40)
             + "sk-proj-1 " + ("q " * 30) + "sk-proj-2 " + ("q " * 30) + "sk-proj-3 " + ("q " * 30)
             + "%07" + ("c" * 53) + f"A%4{_ZWSP}1{_ESC}[0mnext"),
        ]
        for label, sample in key_bypasses:
            with self.subTest(bypass=label):
                self.assertEqual(scan.scan_text("k.log", sample), ["key shape at k.log:1"], label)
                self.assertEqual(scan.shown(sample), "[redacted]", label)

        self._assert_decide_redacts(key_bypasses[0][1], "cccccccccc", "[redacted]")
        self._assert_decide_redacts(key_bypasses[3][1], "cccccccccc", "[redacted]")
        self._assert_decide_redacts(key_bypasses[6][1], "cccccccccc", "[redacted]")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "keys.log"
            p.write_text(key_bypasses[0][1] + "\n" + key_bypasses[3][1] + "\n" + key_bypasses[6][1] + "\n", encoding="utf-8")
            self.assertEqual(
                scan.scan_change(td, [("A", "keys.log")]),
                ["key shape at keys.log:1", "key shape at keys.log:2", "key shape at keys.log:3"],
            )

    def test_f4_normalize_views_round2_nonstd_mode_gating_within_2_layers_and_0_to_2_families(self):
        # Positive controls: 0-layer non-standard modes are caught cleanly
        self.assertEqual(scan.scan_text("ok.txt", f"A{_ESC}[31{_ESC}[0mKIA{_TAIL16}"), ["key shape at ok.txt:1"])
        self.assertEqual(scan.scan_text("ok.txt", f"A{_CSI8}mKIA{_TAIL16}"), ["key shape at ok.txt:1"])
        self.assertEqual(scan.scan_text("ok.txt", f"{_ESC}]0;AKIA{_TAIL16}\x07"), ["key shape at ok.txt:1"])

        def osc2f_2l(pre, suf):
            return f"{pre}%251b]0;d%251b[31mb%2507%251b]0;u%251b[0m{suf}%2507"

        # Strictly 2 encoding layers and 1 or 2 VT500 families (zero >=3 families, zero nested C1 CSI restarts)
        key_cases = [
            ("1fam_c1_split1L_sgr_2L_2xoscF",
             f"A{_CSI8}mK%1{_CSI8}mb[0m" + osc2f_2l("I", f"A{_TAIL16}")),
            ("1fam_osc_1L_sgr_2L_2xoscF",
             f"{_ESC}]0;AK%1b[0m" + osc2f_2l("I", f"A{_TAIL16}") + "\x07"),
            ("2fam_osc_1L_sgr_2L_osc_apc",
             f"{_ESC}]0;AK%1b[0mI%251b]0;d%251b[31mb%2507%251b_u%251b[0mA{_TAIL16}%251b%255c\x07"),
            ("2fam_osc_1L_apc_2L_2xoscF",
             f"{_ESC}]0;AK%1b_d%1b\\" + osc2f_2l("I", f"A{_TAIL16}") + "\x07"),
        ]
        for label, sample in key_cases:
            with self.subTest(key_case=label):
                self.assertEqual(scan.scan_text("c.log", sample), ["key shape at c.log:1"], label)
                self.assertEqual(scan.shown(sample), "[redacted]", label)

        home_cases = [
            ("1fam_c1_split1L_sgr_2L_2xoscF_home",
             f"/{_U[0]}{_CSI8}m{_U[1]}%1{_CSI8}mb[0m" + osc2f_2l(_U[2], f"{_U[3:]}/alice")),
            ("1fam_osc_1L_sgr_2L_2xoscF_home",
             f"{_ESC}]0;/{_U[:2]}%1b[0m" + osc2f_2l(_U[2], f"{_U[3:]}/alice") + "\x07"),
            ("2fam_osc_1L_sgr_2L_osc_apc_home",
             f"{_ESC}]0;/{_U[:2]}%1b[0m{_U[2]}%251b]0;d%251b[31mb%2507%251b_u%251b[0m{_U[3:]}/alice%251b%255c\x07"),
        ]
        for label, sample in home_cases:
            with self.subTest(home_case=label):
                self.assertTrue(scan.has_home_path(sample), label)
                got = scan.scan_text("c.log", sample)
                self.assertEqual(len(got), 1, got)
                self.assertIn("home-directory path at c.log:1", got[0])
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", label)

        self._assert_decide_redacts(key_cases[0][1], _TAIL16, "[redacted]")
        self._assert_decide_redacts(key_cases[1][1], _TAIL16, "[redacted]")
        self._assert_decide_redacts(home_cases[1][1], "alice", "[redacted home-directory path]")

    def test_f5_check_vol_tail_encoded_olumes_long_volume_and_needs_sep_backslash_escape_fusion(self):
        # Positive & negative controls
        self.assertTrue(scan.has_home_path(f"/Volumes/My Disk/{_U}/alice"))
        self.assertTrue(scan.has_home_path(f"/Volumes/My {'Disk' * 65}/{_U}/alice"))
        self.assertTrue(scan.has_home_path(f"c:/{_UL}/alice"))
        self.assertTrue(scan.has_home_path(f"C:{_U}/alice"))
        self.assertFalse(scan.has_home_path(f"foo/Volumes/My Disk/{_U}/alice"))

        # (a) _check_vol_tail() hardcoded "olumes" check & 256-char _cur_line_tail() truncation
        # (b) needs_sep() calling _is_cont() on leading '\' of split \xHH/\uHHHH escapes
        bypasses = [
            ("vol_enc_o", f"foo{_ESC}[31m/V%6{_ESC}[31mflumes/My Disk/{_U}{_ESC}[31m/alice"),
            ("vol_enc_l", f"foo{_ESC}[31m/Vo%6{_ESC}[31mcumes/My Disk/{_U}{_ESC}[31m/alice"),
            ("vol_enc_u_hex", f"foo{_ESC}[31m/Vol\\x{_ESC}[31m75mes/My Disk/{_U}{_ESC}[31m/alice"),
            ("vol_file_enc_o", f"foo{_ESC}[31mfile:///V%6{_ESC}[31mflumes/My Disk/{_U}{_ESC}[31m/alice"),
            ("vol_long_260_zero_enc", f"foo{_ESC}[31m/Volumes/My {'Disk' * 65}/{_U}{_ESC}[31m/alice"),
            ("vol_fuse_hex_drive", f"/Volumes{_ESC}[31m\\x{_ESC}[31m63:/{_UL}/alice"),
            ("vol_fuse_uni_drive", f"/Volumes{_ESC}[31m\\u00{_ESC}[31m63:/{_UL}/alice"),
            ("vol_fuse_hex_ci_drive", f"/Volumes{_ESC}[31m\\x{_ESC}[31m43:\\{_U}\\libration-ci"),
            ("vol_fuse_hex_file_unc", f"/Volumes{_ESC}[31m\\x{_ESC}[31m66ile:////server/{_UL}/alice"),
            ("wsl_fuse_hex_drive", f"//wsl.localhost{_ESC}[31m\\x{_ESC}[31m43:{_U}/alice"),
            ("unc_fuse_hex_drive", f"\\\\?\\UNC{_ESC}[31m\\x{_ESC}[31m43:{_U}/alice"),
        ]
        for label, sample in bypasses:
            with self.subTest(bypass=label):
                self.assertTrue(scan.has_home_path(sample), label)
                got = scan.scan_text("h.log", sample)
                self.assertEqual(len(got), 1, got)
                self.assertIn("home-directory path at h.log:1", got[0])
                self.assertNotIn("alice", " ".join(got))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", label)

        self._assert_decide_redacts(bypasses[0][1], "alice", "[redacted home-directory path]")
        self._assert_decide_redacts(bypasses[5][1], "alice", "[redacted home-directory path]")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "homes.log"
            p.write_text(bypasses[0][1] + "\n" + bypasses[5][1] + "\n", encoding="utf-8")
            got = scan.scan_change(td, [("A", "homes.log")])
            self.assertEqual(len(got), 2, got)


if __name__ == "__main__":
    unittest.main()
