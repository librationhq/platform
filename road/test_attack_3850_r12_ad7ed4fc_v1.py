#!/usr/bin/env python3
"""Adversarial witness for PR #3850 Round 12 (ad7ed4fc, Independent Adversarial Verifier).

Covers six blocking defects strictly within the ratified Founder Ruling F1 threat model
(0, 1, and 2 encoding layers; <=2 VT500 string-control families; everyday benign URLs;
O(N) CPU bounds; Wall 4 #767 credentials; #762 home paths; #959 shown() / road/decide.py):

  F1. road/scan.py (key_tail lines 908-964, _dk_update lines 378-424, _match_home lines 1298-1316):
      (a) key_tail() cache-busting CPU DoS on 1-family (OSC only) and 2-family (OSC + APC)
          1-layer encoded lines: including "sk-ant-AA" or "sk-proj-T3BlbkFJ" satisfies
          _key_chars_possible(cs), and alternating raw invisibles ("\\u200ba\\u200bb") produce
          a distinct 384-byte dk_bufs tail per invisible — busting both dk_last_checked and
          _strip_ansi's lru_cache(512) and burning >0.24s-0.35s CPU on a single 6-8 KB benign
          line across scan_text() and shown() (>5x-7x over the 50ms budget).
      (b) _match_home() chk() quadratic O(N^2) re-slicing & re-hashing on space-bearing CSI
          (_CSI_SP): a single benign token repeating "p/<U>/a" K times after "\\x1b[ m "
          slices and hashes the full O(N) token K times inside chk(_HOME_HINT).

  F2. road/scan.py (_compact_one_key_buf lines 356-376, _dk_update lines 378-424):
      Single-layer, single-family key-tail truncation and middle-prefix drop:
      (a) _compact_one_key_buf() shrinks >384-byte buffers only via _LONG_KEY_RUN
          ([A-Za-z0-9_-]{171,}) and falls back to compacted[-384:] on closed string controls.
          A real exact-length Anthropic or OpenAI key containing a single-layer closed OSC/APC
          title >280 bytes with ordinary words/spaces or punctuation loses its sk- prefix,
          so key_tail() returns False, gluing trailing word chars onto AA/tail and defeating
          Wall 4, shown(), and road/decide.py.
      (b) With three _SK_PFX prefixes (space-padded decoy + real middle key + decoy inside
          closed OSC inside the real key), _dk_update() retains only ms[0] and ms[-1],
          discarding the real middle key.

  F3. road/scan.py (skip_str lines 544-588, _ansi_sig lines 430-447, _strip_modes lines 450-485):
      Zero-encoding, single-family (1 VT500 family only) terminal control bypasses:
      (a) Reversed 2x same-kind (2xOSC, 2xAPC, 2xDCS, 2xPM, 2xSOS, 2xC1-OSC): a closed decoy
          string containing CSI followed by an unclosed string of the SAME kind aborted by CSI
          before trailing BEL/ST (zero CSI restart) defeats every strip mode (str_ab="" either
          swallows the secret or leaks decoy text; str_ab="3" treats the final string as closed;
          str_ab="L" does the exact inverse).
      (b) str_ab="L" + VT500 CSI restart (nested=False) on 1 family (2xOSC / 2xAPC):
          _strip_modes() line 472 hardcodes ns=(True,) for sa=="L", never running nested=False,
          so unclosed #1 + BEL/ST + closed #2 with CSI + "\\x1b[31\\x1b[0m" defeats all modes.

  F4. road/scan.py (_normalize_views lines 1157, 1166-1186, 1229-1240):
      Cross-pass mode-pruning bypasses strictly within 1-2 encoding layers & 0-1 VT500 families:
      (a) Round-2 nested=False omission (2 layers, 0-1 VT500 families): base_ms (lines 1232-1240)
          never adds nested=False when Pass 1 ran nested=True, so pure-ASCII
          `AK%1%1b[31mb[31%251b[0mIA...` (0 raw ANSI, 0 VT500 families) and `\\u200b`
          (only_invis0=True, line 1157 suppresses (c, None)) + 2-layer CSI restart or unclosed
          OSC bypass Wall 4, #762, shown(), and road/decide.py.
      (b) Pass-1 Hamming-distance-1 pruning when std_m=False (line 1175, 1 layer, 1 family):
          raw OSC title + 1-layer encoded OSC decoy + CSI restart (needs nested=False,
          skip_strs=True) is pruned because it differs from Pass 0's mode in 2 bits, and
          Pass 1 line 1195 short-circuits 2-layer encoded CSI restart inside a raw OSC
          title without trying nested=False.

  F5. road/scan.py (_URL_BOUNDARY_CHARS line 191, _path_hit lines 1249-1273):
      Everyday benign URL false positives and destructive redaction:
      _path_hit() treats any backslash after a benign http(s):// URL whose next char is not in
      frozenset('nrt"') as a Windows mixed-slash path and feeds the URL's own /<U>/ or /<h>/
      segment into _MIXED_HOME, false-positiving and redacting in shown() / road/decide.py on
      standard Go/JSON HTML-safe escapes (\\u0026, \\u003c, \\u0022, \\u0020, \\u000a), Python
      escaped single-quoted URLs (\\'...\\'), \\f/\\v/\\x0a escapes, escaped trailing slash \\/,
      and trailing \\\\ before punctuation (\\\\, / \\\\) / \\\\').

  F6. road/scan.py (_FILE_SCHEME_SLASH lines 76-83, _WSL_BAD line 133, _CONT_DONE lines 135-148,
      _is_vol_cont lines 488-505, _is_cont lines 752-823):
      Zero-encoding home-path continuation & 1-2 layer file: URI scheme/userinfo bypasses:
      (a) Zero-encoding single-SGR file:/// / file://// / file://localhost/ UNC/NT/WSL splits:
          _CONT_DONE omits 3-4 slash file: UNC/NT/WSL prefixes and file://localhost/Device|UNC|??,
          splitting /alice in sep=True while sep=False fuses prefix onto file:.
      (b) Zero-encoding single-SGR _is_cont() / _is_vol_cont() / _WSL_BAD fusion bypasses:
          _WSL_BAD omits "device"/"unc"/"globalroot"/"??", _is_vol_cont() inverts its
          Users/home check, and g=="sys" accepts any /Volumes/... without verifying Data,
          fusing /System, /Volumes, /Volumes/Macintosh HD, //wsl.localhost, or \\\\?\\UNC onto
          a following real home path in both sep=True and sep=False.
      (c) 1-layer mixed & 2-layer file: scheme slashes + encoded userinfo separators
          (file:/%2f, file:%2f/, file:\\x2f/, file:%2f\\x2f, file:%252f%252f, file:%255c%255c)
          fail _FILE_SCHEME_SLASH before Pass 1 decodes %2f/%20 inside userinfo.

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
_ZWSP = chr(0x200B)
_TAIL16 = "ABCDEFGH" + "IJKLMNOP"
_AK = "AK" + "IA"
_OAI_MID = "T3Bl" + "bkFJ"
_ANT = "sk-" + "ant-"
_SHA40 = "b" * 40


def _oai(kind="proj", left=74, right=74):
    return f"sk-{kind}-{'a' * left}{_OAI_MID}{'b' * right}"


def _ant_api(kind="api03", body=93, tail="AA"):
    return f"{_ANT}{kind}-{'c' * body}{tail}"


class Attack3850R12Scan(unittest.TestCase):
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

    def test_f1_key_tail_1fam_2fam_dos_and_csi_sp_quadratic_scaling(self):
        # (a) 1-family (OSC only, 1 encoding layer) cache-busting key_tail() DoS (~7.8 KB benign line)
        hdr_1fam = (
            f"%1b]0;a%1b[0m%07%1b]0;b%1b[31mc%07 "
            f"sk-proj-{_OAI_MID}" + ("x" * 100) + "%1b]0;"
        )
        dos_1fam = hdr_1fam + (("\u200ba\u200bb" * 160 + "%41") * 12)

        # 2-family (OSC + APC, 1 encoding layer) cache-busting key_tail() DoS (~6.0 KB benign line)
        hdr_2fam = (
            f"%1b]0;a%1b[0m%07%1b_a%1b[0m%1b{_BS} %1b]0;b%1b[31mc%07 %1b_b%1b[31mc%1b{_BS} "
            "sk-ant-AA" + ("x" * 100) + "%1b]0;"
        )
        dos_2fam = hdr_2fam + (("\u200ba\u200bb" * 140 + "%41") * 10)

        for label, payload in (("1fam_osc", dos_1fam), ("2fam_osc_apc", dos_2fam)):
            scan._strip_ansi.cache_clear()
            scan._match_chunk.cache_clear()
            t0 = time.process_time()
            findings = scan.scan_text("dos.txt", payload)
            dt_scan = time.process_time() - t0
            with self.subTest(f"f1a_scan_{label}"):
                self.assertEqual(findings, [])
                self.assertLess(
                    dt_scan,
                    0.12,
                    f"scan_text on {len(payload)}-byte {label} line took {dt_scan:.4f}s CPU",
                )

            scan._strip_ansi.cache_clear()
            scan._match_chunk.cache_clear()
            t1 = time.process_time()
            redacted = scan.shown(payload)
            dt_shown = time.process_time() - t1
            with self.subTest(f"f1a_shown_{label}"):
                self.assertNotIn("[redacted", redacted)
                self.assertLess(
                    dt_shown,
                    0.12,
                    f"shown() on {len(payload)}-byte {label} line took {dt_shown:.4f}s CPU",
                )

        # Positive control: real exact-length key after the heavy prefix is still caught.
        tail_key = f"{_ANT}api03-" + ("c" * 93) + f"A%4\u200b1{_ESC}[0mnext"
        self.assertEqual(scan.scan_text("dos.txt", f"{dos_1fam} {tail_key}"), ["key shape at dos.txt:1"])

        # (b) _match_home() chk() quadratic O(N^2) re-slicing on _CSI_SP (zero encoding, 0 VT500 families)
        csi_sp_line = f"{_ESC}[ m %25 " + (f"p/{_U}/a" * 6000)
        scan._strip_ansi.cache_clear()
        scan._match_chunk.cache_clear()
        t2 = time.process_time()
        got_sp = scan.scan_text("dos.txt", csi_sp_line)
        dt_sp = time.process_time() - t2
        with self.subTest("f1b_csi_sp_quadratic"):
            self.assertEqual(got_sp, [])
            self.assertLess(
                dt_sp,
                0.08,
                f"scan_text on {len(csi_sp_line)}-byte _CSI_SP line took {dt_sp:.4f}s CPU (quadratic chk())",
            )

        # Positive control: real home path after _CSI_SP is still caught.
        self.assertTrue(scan.has_home_path(f"{_ESC}[ m /{_U}/alice"))

    def test_f2_key_tail_closed_osc_with_spaces_and_three_sk_prefixes(self):
        # Single-layer, single-family closed OSC/APC titles >280B with spaces/punctuation
        # and 3 _SK_PFX prefixes (decoy + real middle key + decoy inside OSC).
        key_payloads = [
            f"{_ANT}api03-" + ("c" * 40) + "%1\u200bb]0;" + ("title word " * 32) + "%07" + ("c" * 53) + f"A%4\u200b1{_ESC}[0mnext",
            "sk-proj-" + ("a" * 74) + _OAI_MID + ("b" * 30) + "%1\u200bb_" + ("x " * 180) + f"%1b{_BS}" + ("b" * 43) + f"%6\u200b2{_ESC}[0mnext",
            f"{_ANT}admin01-" + ("c" * 40) + "%1\u200bb]0;" + ("a." * 170) + "%07" + ("c" * 53) + f"A%4\u200b1{_ESC}[0mnext",
            "sk-svcacct-" + ("a" * 58) + _OAI_MID + ("b" * 20) + "%1\u200bbP" + ("hdr; " * 70) + f"%1b{_BS}" + ("b" * 37) + f"%6\u200b2{_ESC}[0mnext",
            "sk-proj-" + ("z " * 140) + f"{_ANT}api03-" + ("c" * 40) + "%1\u200bb]0;sk-proj-" + ("w " * 100) + "%07" + ("c" * 53) + f"A%4\u200b1{_ESC}[0mnext",
            f"{_ANT}api03-" + ("c" * 40) + "%1\u200bb]0;" + ("a:b " * 90) + "%07" + ("c" * 53) + f"AA{_ESC}[0mnext",
        ]
        for sample in key_payloads:
            with self.subTest(sample=repr(sample[:52])):
                self.assertEqual(scan.scan_text("keys.log", sample), ["key shape at keys.log:1"], repr(sample[:80]))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample[:80]))

        self._assert_decide_redacts(key_payloads[0], "cccccccccc", "[redacted]")
        self._assert_decide_redacts(key_payloads[4], "cccccccccc", "[redacted]")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "keys.log"
            p.write_text(key_payloads[0] + "\n" + key_payloads[4] + "\n", encoding="utf-8")
            self.assertEqual(scan.scan_change(td, [("A", "keys.log")]), ["key shape at keys.log:1", "key shape at keys.log:2"])

        # Negative controls: plain oversized lookalikes remain rejected by (?![A-Za-z0-9_-]).
        for benign in (_oai("proj", 74, 75), _ant_api("api03", 93, "AAA")):
            with self.subTest(benign=benign[:24]):
                self.assertIsNone(scan.KEYS.search(benign))
                self.assertEqual(scan.scan_text("keys.log", benign), [])

    def test_f3_zero_encoding_single_family_vt500_bypasses(self):
        # Strictly zero encoding and strictly ONE VT500 string-control family per sample.
        key_payloads = [
            # (a) Reversed 2x same-kind (closed decoy with CSI, then unclosed string aborted by CSI)
            f"{_AK[:2]}{_ESC}]0;decoy{_ESC}[31mb\x07I{_ESC}]0;u{_ESC}[0mA{_TAIL16}\x07",
            f"{_AK[:2]}{_ESC}_decoy{_ESC}[31mb{_ESC}{_BS}I{_ESC}_u{_ESC}[0mA{_TAIL16}{_ESC}{_BS}",
            f"{_AK[:2]}{_ESC}Pdecoy{_ESC}[31mb{_ESC}{_BS}I{_ESC}Pu{_ESC}[0mA{_TAIL16}{_ESC}{_BS}",
            f"{_AK[:2]}{_ESC}^decoy{_ESC}[31mb{_ESC}{_BS}I{_ESC}^u{_ESC}[0mA{_TAIL16}{_ESC}{_BS}",
            f"{_AK[:2]}{_ESC}Xdecoy{_ESC}[31mb{_ESC}{_BS}I{_ESC}Xu{_ESC}[0mA{_TAIL16}{_ESC}{_BS}",
            f"{_AK[:2]}\x9d0;decoy{_ESC}[31mb\x9cI\x9d0;u{_ESC}[0mA{_TAIL16}\x9c",
            f"{_ANT}ap{_ESC}]0;decoy{_ESC}[31mb\x07i03-" + ("c" * 40) + f"{_ESC}]0;u{_ESC}[0m" + ("c" * 53) + "AA\x07",
            f"sk-pr{_ESC}]0;decoy{_ESC}[31mb\x07oj-" + ("a" * 74) + _OAI_MID + ("b" * 30) + f"{_ESC}]0;u{_ESC}[0m" + ("b" * 44) + "\x07",
            # (b) str_ab="L" + VT500 CSI restart (nested=False) on 1 family (2xOSC / 2xAPC)
            f"{_ESC}]0;u{_ESC}[0m{_AK[:2]}\x07{_ESC}]0;decoy{_ESC}[31mb\x07I{_ESC}[31{_ESC}[0mA{_TAIL16}",
            f"{_ESC}_u{_ESC}[0m{_AK[:2]}{_ESC}{_BS}{_ESC}_decoy{_ESC}[31mb{_ESC}{_BS}I{_ESC}[31{_ESC}[0mA{_TAIL16}",
        ]
        for sample in key_payloads:
            with self.subTest(key_sample=repr(sample[:48])):
                self.assertEqual(scan.scan_text("term.log", sample), ["key shape at term.log:1"], repr(sample))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample))

        home_payloads = [
            f"/{_U[:1]}{_ESC}]0;decoy{_ESC}[31mb\x07{_SERS[:1]}{_ESC}]0;u{_ESC}[0m{_SERS[1:]}/alice\x07",
            f"/{_U[:1]}{_ESC}_decoy{_ESC}[31mb{_ESC}{_BS}{_SERS[:1]}{_ESC}_u{_ESC}[0m{_SERS[1:]}/alice{_ESC}{_BS}",
            f"{_ESC}]0;u{_ESC}[0m/{_U[:1]}\x07{_ESC}]0;decoy{_ESC}[31mb\x07{_SERS[:1]}{_ESC}[31{_ESC}[0m{_SERS[1:]}/alice",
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
        self._assert_decide_redacts(key_payloads[8], _TAIL16, "[redacted]")
        self._assert_decide_redacts(home_payloads[0], "alice", "[redacted home-directory path]")

        # Negative & O(N) controls
        self.assertEqual(scan.scan_text("term.log", f"hi{_ESC}]0;d{_ESC}[31mb\x07ok{_ESC}]0;u{_ESC}[0m!"), [])
        stress = (f"{_ESC}]0;d{_ESC}[31mb\x07{_ESC}]0;u{_ESC}[0m\x07" * 1000) + " " + _U_LOW
        t0 = time.process_time()
        self.assertEqual(scan.scan_text("stress.txt", stress), [])
        self.assertLess(time.process_time() - t0, 0.12)

    def test_f4_cross_pass_pruning_1_and_2_layers_0_to_1_family(self):
        # Strictly <=2 encoding layers and <=1 VT500 string-control family per sample.
        key_payloads = [
            # (a) Round-2 nested=False omission (2 layers, 0-1 VT500 families)
            f"{_AK[:2]}%1%1b[31mb[31%251b[0mIA{_TAIL16}",
            f"{_ZWSP}{_AK[:2]}%1b[31mI%251b[31%251b[0mA{_TAIL16}",
            f"{_ZWSP}{_AK[:2]}%1b[31mI%251b]0;u%251b[0mA{_TAIL16}%2507",
            # (b) Pass-1 Hamming-distance-1 pruning & line 1195 short-circuit (1-2 layers, 1 VT500 family)
            f"{_ESC}]0;{_AK[:2]}%1b]0;decoy%07I%1b[31%1b[0mA{_TAIL16}\x07",
            f"{_ESC}]0;{_AK[:2]}%1b]0;decoy%07I%251b[31%251b[0mA{_TAIL16}\x07",
            f"{_ESC}_{_AK[:2]}%1b_decoy%1b{_BS}I%1b[31%1b[0mA{_TAIL16}{_ESC}{_BS}",
        ]
        for sample in key_payloads:
            with self.subTest(key_sample=repr(sample[:52])):
                self.assertEqual(scan.scan_text("cross.log", sample), ["key shape at cross.log:1"], repr(sample))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample))

        home_payloads = [
            f"/{_U[:1]}%1%1b[31mb[31%251b[0m{_SERS}/alice",
            f"{_ZWSP}/{_U[:1]}%1b[31m{_SERS[:1]}%251b[31%251b[0m{_SERS[1:]}/alice",
            f"{_ZWSP}/{_U[:1]}%1b[31m{_SERS[:1]}%251b]0;u%251b[0m{_SERS[1:]}/alice%2507",
            f"{_ESC}]0;/{_U[:1]}%1b]0;decoy%07{_SERS[:1]}%1b[31%1b[0m{_SERS[1:]}/alice\x07",
            f"{_ESC}_/{_U[:1]}%1b_decoy%1b{_BS}{_SERS[:1]}%1b[31%1b[0m{_SERS[1:]}/alice{_ESC}{_BS}",
        ]
        for sample in home_payloads:
            with self.subTest(home_sample=repr(sample[:52])):
                self.assertTrue(scan.has_home_path(sample), repr(sample))
                got = scan.scan_text("cross.log", sample)
                self.assertEqual(len(got), 1, got)
                self.assertIn("home-directory path at cross.log:1", got[0])
                self.assertNotIn("alice", " ".join(got))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", repr(sample))

        self._assert_decide_redacts(key_payloads[0], _TAIL16, "[redacted]")
        self._assert_decide_redacts(key_payloads[3], _TAIL16, "[redacted]")
        self._assert_decide_redacts(home_payloads[0], "alice", "[redacted home-directory path]")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "cross.log"
            p.write_text(key_payloads[0] + "\n" + home_payloads[3] + "\n", encoding="utf-8")
            got = scan.scan_change(td, [("A", "cross.log")])
            self.assertEqual(len(got), 2, got)
            self.assertIn("key shape at cross.log:1", got[0])
            self.assertIn("home-directory path at cross.log:2", got[1])

    def test_f5_benign_json_go_python_escaped_urls_do_not_false_positive(self):
        # Standard Go json.Marshal HTML-safe escapes, Python single-quoted strings,
        # \f/\v/\x0a escapes, escaped trailing slash, and trailing \\ before punctuation.
        benign_urls = [
            rf'{{"url": "https://example.com/{_U}/alice{_BS}u0026b=2"}}',
            rf'{{"html": "https://example.com/{_U}/alice{_BS}u003c/a{_BS}u003e"}}',
            rf'{{"url": "https://example.com/{_U}/alice{_BS}u0022"}}',
            rf'{{"msg": "https://example.com/{_U}/alice{_BS}u0020next"}}',
            rf"https://example.com/{_U}/alice{_BS}u000a",
            rf"https://example.com/{_U}/alice{_BS}u000d{_BS}u000a",
            rf'{{"url":"https:{_BS}/{_BS}/example.com{_BS}/{_U}{_BS}/alice{_BS}u0026x=1"}}',
            rf"{_BS}'https://example.com/{_U}/alice{_BS}'",
            rf"https://example.com/{_U}/alice{_BS}fnext",
            rf"https://example.com/{_U}/alice{_BS}vnext",
            rf"https://example.com/{_U}/alice{_BS}x0anext",
            rf"https://example.com/{_U}/alice{_BS}/",
            rf"https://example.com/{_U}/alice{_BS2},",
            rf"(https://example.com/{_U}/alice{_BS2})",
            rf"'https://example.com/{_U}/alice{_BS2}'",
        ]
        for sample in benign_urls:
            with self.subTest(url=repr(sample)):
                self.assertFalse(scan.has_home_path(sample), f"false positive on benign URL: {sample!r}")
                self.assertEqual(scan.scan_text("payload.json", sample), [], repr(sample))
                self.assertNotIn("[redacted", scan.shown(sample), repr(sample))

        self._assert_decide_preserves(benign_urls[0], "example.com")
        self._assert_decide_preserves(benign_urls[7], "example.com")

        # Positive controls: genuine mixed-slash paths and home paths after URL escapes stay caught.
        for real_home in (
            f"https://example.com/{_U}/alice{_BS}sub",
            f"https://example.com/{_U}/alice{_BS}x5csub",
            f"https://example.com/{_U}/alice{_BS}u0026{_BS}{_U}{_BS}bob",
            rf"https://example.com/{_U}/alice{_BS}nC:{_BS}{_U}{_BS}bob",
            rf"https://example.com/{_U}/alice{_BS}'/{_U}/bob",
            rf"https://example.com/{_U}/alice{_BS}f/{_U}/bob",
            f"file:///{_U}/alice{_BS}u0026x=1",
        ):
            with self.subTest(real_home=repr(real_home)):
                self.assertTrue(scan.has_home_path(real_home), repr(real_home))
                self.assertEqual(scan.shown(real_home), "[redacted home-directory path]", repr(real_home))

    def test_f6_file_uri_unc_nt_cont_fusion_and_mixed_scheme_slash_bypasses(self):
        samples = [
            # (a) Zero-encoding single-SGR file:/// / file://// / file://localhost/ UNC/NT/WSL splits
            f"prefix{_ESC}[31mfile:////server/{_U_LOW}{_ESC}[31m/alice",
            f"prefix{_ESC}[31mfile:////server/{_H}{_ESC}[31m/alice",
            f"prefix{_ESC}[31mfile:///server/{_U_LOW}{_ESC}[31m/alice",
            f"prefix{_ESC}[31mfile:////wsl.localhost/Ubuntu/{_H_UP}{_ESC}[31m/alice",
            f"prefix{_ESC}[31mfile:////?/C:/{_U_LOW}{_ESC}[31m/alice",
            f"prefix{_ESC}[31mfile:///??/UNC/server/{_U_LOW}{_ESC}[31m/alice",
            f"prefix{_ESC}[31mfile://localhost/Device/HarddiskVolume1/{_U_LOW}{_ESC}[31m/alice",
            f"prefix{_ESC}[31mfile:///UNC/server/{_U_LOW}{_ESC}[31m/alice",
            # (b) Zero-encoding single-SGR _is_cont / _is_vol_cont / _WSL_BAD fusion bypasses
            f"/System{_ESC}[31m/Volumes/Macintosh HD/{_U}/alice",
            f"/System{_ESC}[31m/Volumes/Disk/{_U}/alice",
            f"/Volumes{_ESC}[31m/Device/HarddiskVolume1/{_U_LOW}/alice",
            f"/Volumes/Macintosh HD{_ESC}[31m/Device/HarddiskVolume1/{_U_LOW}/alice",
            f"/Volumes{_ESC}[31m/UNC/server/{_U_LOW}/alice",
            f"/Volumes{_ESC}[31m/GLOBALROOT/Device/HarddiskVolume1/{_U_LOW}/alice",
            f"//wsl.localhost{_ESC}[31m/Device/HarddiskVolume1/{_U_LOW}/alice",
            f"{_BS2}?{_BS}UNC{_ESC}[31m/Device/HarddiskVolume1/{_U_LOW}/alice",
            # (c) 1-layer mixed & 2-layer file: scheme slashes + encoded userinfo separators
            f"file:/%2fuser%2fpass@localhost/private/{_U}/alice",
            f"file:%2f/user%2fpass@localhost/private/{_U}/alice",
            f"file:{_BS}x2f/user{_BS}x2fpass@localhost/private/{_U}/alice",
            f"file:%2f{_BS}x2fuser%2fpass@localhost/private/{_U}/alice",
            f"file:%252f%252fuser%2fpass@localhost/private/{_U}/alice",
            f"file:%255c%255cuser%2fpass@localhost/private/{_U}/alice",
            f"file:%252f%252fuser%20pass@localhost/private/{_U}/alice",
        ]
        for sample in samples:
            with self.subTest(sample=repr(sample[:60])):
                self.assertTrue(scan.has_home_path(sample), f"bypassed has_home_path: {sample!r}")
                got = scan.scan_text("paths.txt", sample)
                self.assertEqual(len(got), 1, got)
                self.assertIn("home-directory path at paths.txt:1", got[0])
                self.assertNotIn("alice", " ".join(got))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", repr(sample))

        self._assert_decide_redacts(samples[0], "alice", "[redacted home-directory path]")
        self._assert_decide_redacts(samples[8], "alice", "[redacted home-directory path]")
        self._assert_decide_redacts(samples[16], "alice", "[redacted home-directory path]")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "homes.log"
            p.write_text(samples[0] + "\n" + samples[8] + "\n" + samples[16] + "\n", encoding="utf-8")
            got = scan.scan_change(td, [("A", "homes.log")])
            self.assertEqual(len(got), 3, got)
            self.assertNotIn("alice", " ".join(got))

        # Negative controls: benign file:// URIs and genuine non-home relative paths stay clean.
        for benign in (
            "file:/%2fuser%2fpass@localhost/etc/hosts",
            "file:%252f%252fuser%2fpass@localhost/etc/hosts",
            f"/System/Volumes/Macintosh HD/{_U}/alice",
            f"/Volumes/Device/HarddiskVolume1/{_U_LOW}/alice",
            f"prefix/Volumes/Macintosh HD/{_U}/alice",
        ):
            with self.subTest(benign=benign):
                self.assertFalse(scan.has_home_path(benign), benign)
                self.assertEqual(scan.scan_text("paths.txt", benign), [])


if __name__ == "__main__":
    unittest.main()
