#!/usr/bin/env python3
"""Adversarial witness for PR #3850 Round 17 / local Round 13 (5f4bcd71).

Covers six BLOCKING defects strictly within the ratified Founder Ruling F1 threat model
(#1277, #3876: 0, 1, or 2 encoding layers; 0, 1, or 2 VT500 string-control families;
zero >=3 simultaneous VT500 families + nested C1 CSI restarts; everyday benign URLs/JSON;
bounded O(N) CPU; Wall 4 #767 credentials; #762 home paths; #959 shown() / decide.py):

  F1. road/scan.py (_is_cont -> chk line 953):
      Unhandled IndexError crash on 1-layer encoded invisible/control token before a raw
      control and slash/backslash (e.g. "%07\\u200b/", "\\u200b\\x1b[0m/", "%1b[31m\\x1b[0m/",
      "a %07\\x1b[0m/<U>/alice"): chk() reduces tl to "" and evaluates tl[0] without
      checking len(tl) >= 2, crashing scan_text(), has_home_path(), shown(), scan_change(),
      and road/decide.py.

  F2. road/scan.py (_URL_BOUNDARY_CHARS line 195, _URL_CONT_ESC line 196, _path_hit lines 1648-1701):
      (a) Pure-ASCII, zero-ANSI O(N^2) quadratic CPU DoS: a single token repeating
          "https://a.com\\n" K times before "x<U>/a" re-scans the entire remaining O(N) tail
          in both _MIXED_HOME.search() and PATH_START.finditer() for every URL (>500ms at
          22.5 KB, >2.0s at 45 KB; ~4x scaling for 2x input).
      (b) Everyday benign JSON/Python/Go URL false positives and destructive shown()/decide.py
          redaction: hard_break runs _MIXED_HOME.search(t, pos, full_tail_end) without
          skipping subsequent https:// URLs, false-positiving on json.dumps() / repr() of
          two benign URLs separated by \\n/\\r/\\t/\\u000a/\\u0020/\\u0022/\\u003c/\\u003e;
          and _URL_BOUNDARY_CHARS/_URL_CONT_ESC omit `, <, >, |, \\u0025, \\u002b, \\u003a,
          \\u003b, and double-escaped \\\\/ / \\\\u0026.
      (c) Pure-ASCII, zero-ANSI Windows drive-letter consumption bypass: line 1676-1677
          unconditionally consumes f/r/n/t/v after \\ or \\\\ even when followed by : or |,
          stripping the drive letter from https://example.com\\f:/<u_low>/alice (and r/n/t/v,
          \\\\f:/, \\f:<u_low>/, \\r|<u_low>/).

  F3. road/scan.py (_collapse_segment_runs lines 394-418, _collapse_key_buf lines 421-435,
      _dk_update lines 463-470, _kt_hit lines 586-601, key_tail lines 1138-1141 & 1364-1398):
      1-layer, 0-VT500-family (and 1-family OSC) Wall 4 exact-length Anthropic/OpenAI key
      bypasses:
      (a) >=171 plain chars before a key whose sk- prefix contains 1-layer encoded ZWSP
          (%e2%80%8b or \\u200b) or NFKC fullwidth s (\\uff53) causes _collapse_segment_runs()
          to vaporize the key into "\\ufffc".
      (b) A 1-layer encoded CSI with >=171 parameter bytes (%1\\u200bb[ + "0"*180 + \\u200bm)
          inside an Anthropic or OpenAI key gets replaced by "\\ufffc" (breaking CSI parsing),
          and then triggers both line 1364-1398 and _dk_update() lines 463-470 sentinel fast
          paths to drop "m" and the remaining key body.
      (c) A 4,100-byte 1-layer encoded OSC or CSI inside an Anthropic key triggers
          ch = ch[-4096:] at line 1139, truncating the sk- prefix.
      (d) _kt_hit() lines 586-601 omit 4-byte ISO-2022 escapes (\\x1b$(B, \\x1b%/G).

  F4. road/scan.py (_normalize_views lines 1460-1497, 1520-1553, 1583-1630):
      Cross-pass mode-gating bypasses strictly within 1-2 encoding layers and 1-2 VT500
      families (zero >=3 families, zero nested C1 CSI restarts):
      (a) len(sig0[3]) > 4 (lines 1460/1463) and len(sg_d[3]) > 2 (line 1473) fire on
          1-family (2xOSC + CSI-restart, len=5) and 2-family (2xOSC + 1xAPC, len=5, zero
          CSI restarts) inputs, dropping smap / Round-2 re-decoding on 1-layer %4%1b[31m9
          and dropping all str_ab modes on 1-layer decoded 1-family 2xOSC(F) (len=3).
      (b) small_sg = len(sg[3]) <= 4 (lines 1531/1546-1551) drops all str_ab modes in
          Pass 1 when std_m=False (0-family raw CSI restart, 0-family raw C1 CSI \\x9bm,
          or 1-family raw unclosed OSC) for 1-layer decoded 1-family (len=5) and 2-family
          (len=5, zero CSI restarts) payloads.
      (c) Round-2 base_ms (lines 1612-1630) + only_invis0 suppression (line 1520) drops
          all str_ab modes for raw \\u200b + 1-layer %1b[0m or %e2%80%8b + 2-layer 1-family
          (2xOSC(F)) or 2-layer 2-family (1xOSC + 1xAPC, zero CSI restarts) keys and homes.

  F5. road/scan.py (_WSL_BAD lines 134-137, _is_vol_cont line 635, _is_cont lines 910 &
      1011-1014 & 1026-1028, line_has_v lines 1231-1239):
      Zero-encoding single-SGR and 1-layer home-path continuation bypasses:
      (a) _WSL_BAD omits "." and _is_vol_cont() line 635 still has an inverted check
          (accepting non-users/home segments after /Volumes/<name>), fusing /Volumes,
          /Volumes/My Disk, file://localhost/Volumes/My Disk, //wsl.localhost, \\\\?\\UNC,
          and \\\\?\\Device onto a following /./UNC/... or /./Device/... real home path.
      (b) line_has_v and raw "volumes/" check skip _is_vol_cont() when V in /Volumes/ is
          1-layer encoded (%56, \\x56, \\u0056), breaking foo\\x1b[31m/%5\\x1b[31m6olumes/
          My Disk/<U>\\x1b[31m/alice.

  F6. road/scan.py (shown lines 1800-1808, scan_change lines 1853-1856):
      KEYS.sub("[redacted]", t) runs before full obfuscated-key detection, so an obfuscated
      Anthropic/OpenAI key whose body contains an incidental plain key shape (AKIA/xoxb)
      has only the inner substring replaced, breaking _scan_line(sub)/_has_key(safe) and
      leaking 80+ characters of the outer key unredacted in shown(), decide.py, and
      scan_change() finding labels.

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
_U_LOW = _U.lower()
_H = "ho" + "me"
_ESC = chr(0x1B)
_CSI8 = chr(0x9B)
_ZWSP = chr(0x200B)
_AK = "AK" + "IA"
_TAIL16 = "ABCDEFGH" + "IJKLMNOP"
_AWS = _AK + _TAIL16
_OAI_MID = "T3Bl" + "bkFJ"
_ANT = "sk-" + "ant-"
_XOX = "xo" + "xb-" + "12345" + "67890"


def _true_osc2_F(pre, suf):
    return f"{pre}{_ESC}]0;{_ESC}[31mdecoy{_ESC}\\{_ESC}]0;{_ESC}[31m{suf}\x07"


def _true_osc2_F_e(pre, suf):
    return f"{pre}{_ESC}]0;{_ESC}[31{_ESC}[0mdecoy{_ESC}\\{_ESC}]0;{_ESC}[31m{suf}\x07"


def _true_osc2_apc1(pre, suf):
    return f"{_ESC}_t{_ESC}\\{pre}{_ESC}]0;{_ESC}[31mdecoy{_ESC}\\{_ESC}]0;{_ESC}[31m{suf}\x07"


def _true_osc1_apc1(pre, suf):
    return f"{pre}{_ESC}]0;{_ESC}[31mdecoy{_ESC}\\{_ESC}_{_ESC}[31m{suf}{_ESC}\\"


def _pct1_split(s, sep_tok):
    out = []
    for c in s:
        if c == _ESC:
            out.append(f"%1{sep_tok}b")
        elif c == "\x07":
            out.append("%07")
        elif c == "\\":
            out.append("%5c")
        else:
            out.append(c)
    return "".join(out)


def _pct2_ctrl(s):
    return "".join(f"%25{ord(c):02x}" if c in (_ESC, "\x07", "\\") else c for c in s)


class Attack3850R13Scan(unittest.TestCase):
    def test_f1_is_cont_empty_decoded_token_must_not_crash_with_index_error(self):
        # Positive controls: clean token before SGR+/ and real home path after SGR
        self.assertEqual(scan.scan_text("ok.txt", f"foo{_ESC}[0m/bar"), [])
        self.assertTrue(scan.has_home_path(f"foo{_ESC}[0m/{_U}/alice"))

        samples = [
            f"%07{_ZWSP}/",
            f"\\u200b{_ESC}[0m/",
            f"%1b[31m{_ESC}[0m/",
            f"a %00{_ZWSP}\\",
            f"a %07{_ESC}[0m/{_U}/alice",
        ]
        for sample in samples:
            with self.subTest(sample=repr(sample)):
                try:
                    hits = scan.scan_text("f.txt", sample)
                    hh = scan.has_home_path(sample)
                    sh = scan.shown(sample)
                    dsh = decide.shown(sample)
                except IndexError as exc:
                    self.fail(f"Unhandled IndexError on {sample!r}: {exc}")
                self.assertEqual(sh, dsh)
                if _U in sample:
                    self.assertTrue(hh, sample)
                    self.assertEqual(len(hits), 1, hits)
                    self.assertEqual(sh, "[redacted home-directory path]")
                else:
                    self.assertFalse(hh, sample)
                    self.assertEqual(hits, [], hits)

        # Also verify scan_change() on file content and commit message does not crash
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "a.txt").write_text(f"%07{_ZWSP}/\n", encoding="utf-8")
            try:
                got_f = scan.scan_change(td, [("A", "a.txt")])
                got_m = scan.scan_change(td, [], messages=[f"\\u200b{_ESC}[0m/"])
            except IndexError as exc:
                self.fail(f"scan_change() raised IndexError: {exc}")
            self.assertEqual(got_f, [])
            self.assertEqual(got_m, [])

    def test_f2_path_hit_quadratic_dos_benign_url_fps_and_drive_letter_bypass(self):
        # (a) Pure-ASCII, zero-ANSI O(N^2) CPU DoS in _path_hit() hard_break loop
        # Positive control: small benign multi-URL line is clean
        self.assertEqual(scan.scan_text("u.txt", "https://a.example/x\\nhttps://b.example/y"), [])

        p_small = ("https://a.com\\n" * 1500) + f"x{_U}/a"
        p_large = ("https://a.com\\n" * 3000) + f"x{_U}/a"
        with self.subTest(case="dos_path_hit"):
            t0 = time.process_time()
            self.assertEqual(scan.scan_text("dos.txt", p_small), [])
            dt_small = time.process_time() - t0
            t1 = time.process_time()
            self.assertEqual(scan.scan_text("dos.txt", p_large), [])
            dt_large = time.process_time() - t1
            self.assertLess(
                dt_large,
                0.12,
                f"O(N^2) CPU blowup in _path_hit(): 1500x={dt_small*1000:.1f}ms, 3000x={dt_large*1000:.1f}ms",
            )

        # (b) Everyday benign JSON/Python/Go URL strings must NOT false-positive or redact
        benign_urls = [
            json.dumps(f"https://a.example/x\nhttps://b.example/{_H}/docs"),
            json.dumps(f"https://a.example/1\nhttps://b.example/{_U}/guide"),
            json.dumps({"msg": f"https://a.example/1\nhttps://b.example/{_H}/docs"}),
            repr(f"https://a.example/1\nhttps://b.example/{_H}/docs"),
            f"https://a.example/x\\thttps://b.example/{_H}/docs",
            f"https://a.example/x\\rhttps://b.example/{_H}/docs",
            f"https://a.example/x\\u000ahttps://b.example/{_H}/docs",
            f"https://a.example/x\\u0020https://b.example/{_H}/docs",
            f"https://a.example/x\\u0022https://b.example/{_H}/docs",
            f"https://a.example/x\\u003chttps://b.example/{_H}/docs",
            f"https://a.example/x\\u003ehttps://b.example/{_H}/docs",
            f"`https://example.com/{_U}/alice\\\\`",
            f"<https://example.com/{_U}/alice\\\\>",
            f"https://example.com/{_U}/alice\\\\|other",
            f"https://example.com/{_U}/alice\\u003a80",
            f"https://example.com/{_U}/alice\\u002b1",
            f"https://example.com/{_U}/alice\\u002520sub",
            f"https://example.com/{_U}/alice\\u003b1",
            f"https://example.com/{_U}/alice\\\\/sub",
            f"https://example.com/{_U}/alice\\\\u0026a=1",
        ]
        for sample in benign_urls:
            with self.subTest(benign=sample):
                self.assertFalse(scan.has_home_path(sample), sample)
                self.assertEqual(scan.scan_text("b.json", sample), [], sample)
                self.assertNotEqual(scan.shown(sample), "[redacted home-directory path]", sample)
                self.assertNotEqual(decide.shown(sample), "[redacted home-directory path]", sample)

        # (c) Pure-ASCII Windows drive-letter consumption bypass (f/r/n/t/v followed by : or |)
        # Positive controls: standalone Windows drive paths with lowercase users are caught
        self.assertTrue(scan.has_home_path(f"f:/{_U_LOW}/alice"))
        self.assertTrue(scan.has_home_path(f"r|{_U_LOW}/alice"))

        drive_bypasses = [
            f"https://example.com\\f:/{_U_LOW}/alice",
            f"https://example.com\\r:/{_U_LOW}/alice",
            f"https://example.com\\n:/{_U_LOW}/alice",
            f"https://example.com\\t:/{_U_LOW}/alice",
            f"https://example.com\\v:/{_U_LOW}/alice",
            f"https://example.com\\\\f:/{_U_LOW}/alice",
            f"https://example.com\\f:{_U_LOW}/alice",
            f"https://example.com\\r|{_U_LOW}/alice",
        ]
        for sample in drive_bypasses:
            with self.subTest(drive_bypass=sample):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(len(scan.scan_text("u.txt", sample)), 1, sample)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", sample)

    def test_f3_key_tail_collapse_sentinel_truncation_and_iso2022_bypasses(self):
        # Positive control: unpadded exact-length Anthropic key with SGR+extra caught and redacted
        plain_ant = f"{_ANT}api03-" + ("c" * 93) + f"AA{_ESC}[0mextra"
        self.assertEqual(scan.scan_text("k.txt", plain_ant), ["key shape at k.txt:1"])
        self.assertIn("[redacted]", scan.shown(plain_ant))
        self.assertNotIn("cccc", scan.shown(plain_ant))

        # (a) >=171-char prefix before key with 1-layer encoded ZWSP or fullwidth s in sk- prefix
        # (b) 1-layer encoded CSI with >=171 param bytes inside Anthropic/OpenAI key
        # (c) 4,100-byte 1-layer encoded OSC or CSI inside Anthropic key (ch[-4096:] truncation)
        bypasses = [
            ("pad180 + split \\uff53 + ant",
             ("a" * 180) + f"%20{_ESC}[0m\\u{_ZWSP}ff53k-ant-api03-" + ("c" * 93) + f"AA{_ESC}[0mextra"),
            ("pad180 + split %e2%80%8b in sk-ant-",
             ("a" * 180) + f"s%e2{_ZWSP}%80%8bk-ant-api03-" + ("c" * 93) + f"AA{_ESC}[0mextra"),
            ("pad180 + split \\u200b in sk-ant-",
             ("a" * 180) + f"s\\u{_ZWSP}200bk-ant-api03-" + ("c" * 93) + f"AA{_ESC}[0mextra"),
            ("pad180 + split %e2%80%8b in sk-proj-",
             ("a" * 180) + f"s%e2{_ZWSP}%80%8bk-proj-" + ("a" * 74) + _OAI_MID + ("b" * 74) + f"{_ESC}[0mextra"),
            ("ant + 1-layer CSI 180 params",
             f"{_ANT}api03-" + ("c" * 45) + f"%1{_ZWSP}b[" + ("0" * 180) + f"{_ZWSP}m" + ("c" * 48) + f"AA{_ESC}[0mextra"),
            ("oai + 1-layer CSI 180 params",
             "sk-proj-" + ("a" * 74) + f"%1{_ZWSP}b[" + ("0" * 180) + f"{_ZWSP}m" + _OAI_MID + ("b" * 74) + f"{_ESC}[0mextra"),
            ("ant + 1-layer OSC 4100 bytes",
             f"{_ANT}api03-" + ("c" * 45) + f"%1{_ZWSP}b]0;" + ("a" * 4100) + "%07" + ("c" * 48) + f"AA{_ESC}[0mextra"),
            ("ant + 1-layer CSI 4100 bytes",
             f"{_ANT}api03-" + ("c" * 45) + f"%1{_ZWSP}b[" + ("0" * 4100) + "m" + ("c" * 48) + f"AA{_ESC}[0mextra"),
        ]
        for label, sample in bypasses:
            with self.subTest(case=label):
                self.assertEqual(scan.scan_text("k.log", sample), ["key shape at k.log:1"], label)
                self.assertEqual(scan.shown(sample), "[redacted]", label)

        # (d) _kt_hit() fast-reject must not falsely reject 4-byte ISO-2022 (\x1b$(B, \x1b%/G)
        for esc4 in (f"{_ESC}$(B", f"{_ESC}%/G"):
            cs_iso = f"{_ANT}api03-" + ("c" * 45) + f"{_ESC}_" + ("c" * 48) + "AA" + esc4
            with self.subTest(esc4=repr(esc4)):
                self.assertTrue(scan._kt_hit(cs_iso), f"_kt_hit wrongly returned False for {esc4!r}")

    def test_f4_cross_pass_mode_gating_bypasses_within_1_to_2_layers_and_1_to_2_families(self):
        # Positive controls: 0-layer 1-family and 2-family gadgets are caught
        self.assertEqual(scan.scan_text("ok.txt", _true_osc2_F("AK", "IA" + _TAIL16)), ["key shape at ok.txt:1"])
        self.assertEqual(scan.scan_text("ok.txt", _true_osc2_apc1("AK", "IA" + _TAIL16)), ["key shape at ok.txt:1"])

        key_cases = [
            # (a) Pass 0 len(sig0[3]) > 4 (1-fam 2xOSC+e or 2-fam 2xOSC+1xAPC) + 1-layer %4%1b[31m9
            ("G1 1-fam(2xOSC+e) + 1-layer %4%1b[31m9",
             _true_osc2_F_e("AK", f"%4%1{_ESC}[0mb[31m9A{_TAIL16}")),
            ("G1 2-fam(2xOSC+1xAPC, no e) + 1-layer plain %4%1b[31m9",
             _true_osc2_apc1("AK", f"%4%1b[31m9A{_TAIL16}")),
            # (a2) Pass 0 len(sg_d[3]) > 2: raw 2-fam + 1-layer decoded 1-fam 2xOSC(F)
            ("G2 2-fam raw + 1-layer 1-fam 2xOSC(F)",
             _true_osc2_apc1("AK", _pct1_split(_true_osc2_F("", "IA" + _TAIL16), f"{_ESC}[0m"))),
            ("G2 1-fam raw(2xOSC+e) + 1-layer 1-fam 2xOSC(F)",
             _true_osc2_F_e("AK", _pct1_split(_true_osc2_F("", "IA" + _TAIL16), f"{_ESC}[0m"))),
            # (b) Pass 1 small_sg = len(sg[3]) <= 4 with std_m=False
            ("G3 0-fam raw CSI-restart + 1-layer 2-fam(2xOSC+1xAPC)",
             f"A{_ESC}[31{_ESC}[0mK" + _pct1_split(_true_osc2_apc1("", "IA" + _TAIL16), f"{_ESC}[31{_ESC}[0m")),
            ("G3 0-fam raw CSI-restart + 1-layer 1-fam(2xOSC+e)",
             f"A{_ESC}[31{_ESC}[0mK" + _pct1_split(_true_osc2_F_e("", "IA" + _TAIL16), f"{_ESC}[31{_ESC}[0m")),
            ("G3 1-fam raw unclosed OSC + 1-layer 2-fam(2xOSC+1xAPC)",
             f"{_ESC}]0;AK" + _pct1_split(_true_osc2_apc1("", "IA" + _TAIL16), f"{_ESC}[0m") + "\x07"),
            ("G3 0-fam raw C1-CSI + 1-layer 2-fam(2xOSC+1xAPC)",
             f"A{_CSI8}mK" + _pct1_split(_true_osc2_apc1("", "IA" + _TAIL16), f"{_CSI8}m")),
            # (c) Round-2 base_ms omitting str_ab + only_invis0 suppression (2 layers, 1-2 families)
            ("G4 ZWSP + 1-layer SGR + 2-layer 1-fam 2xOSC(F)",
             _ZWSP + "%1b[0m" + _pct2_ctrl(_true_osc2_F("AK", "IA" + _TAIL16))),
            ("G4 ZWSP + 1-layer SGR + 2-layer 2-fam(1xOSC+1xAPC)",
             _ZWSP + "%1b[0m" + _pct2_ctrl(_true_osc1_apc1("AK", "IA" + _TAIL16))),
            ("G4 ZWSP + 1-layer %e2%80%8b + 2-layer 1-fam 2xOSC(F)",
             _ZWSP + "%e2%80%8b" + _pct2_ctrl(_true_osc2_F("AK", "IA" + _TAIL16))),
        ]
        for label, sample in key_cases:
            with self.subTest(key_case=label):
                self.assertEqual(scan.scan_text("k.txt", sample), ["key shape at k.txt:1"], label)
                self.assertEqual(scan.shown(sample), "[redacted]", label)

        home_cases = [
            ("G1 2-fam(2xOSC+1xAPC) + 1-layer home",
             _true_osc2_apc1("/%", f"5%1{_ESC}[0mb[31m5sers/alice")),
            ("G4 ZWSP + 1-layer %e2%80%8b + 2-layer 2-fam(1xOSC+1xAPC) home",
             _ZWSP + "%e2%80%8b" + _pct2_ctrl(_true_osc1_apc1(f"/{_U[:2]}", f"{_U[2:]}/alice"))),
        ]
        for label, sample in home_cases:
            with self.subTest(home_case=label):
                self.assertTrue(scan.has_home_path(sample), label)
                self.assertEqual(len(scan.scan_text("h.txt", sample)), 1, label)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", label)

    def test_f5_wsl_bad_dot_vol_cont_and_line_has_v_encoded_volumes_bypasses(self):
        # Positive controls: standalone /./UNC and plain /Volumes/My Disk/<U>/alice are caught
        self.assertTrue(scan.has_home_path(f"/./UNC/srv/{_U}/alice"))
        self.assertTrue(scan.has_home_path(f"/Volumes/My Disk/{_U}/alice"))

        # (a) Zero-encoding, single-SGR, 0-VT500-family fusion bypasses via missing "." in _WSL_BAD
        #     and inverted _is_vol_cont()
        # (b) 1-layer encoded V in /Volumes/ bypassing line_has_v + raw "volumes/" check
        cases = [
            f"/Volumes{_ESC}[31m/./UNC/srv/{_U}/alice",
            f"/Volumes/My Disk{_ESC}[31m/./UNC/srv/{_U}/alice",
            f"file://localhost/Volumes/My Disk{_ESC}[31m/./UNC/srv/{_U}/alice",
            f"//wsl.localhost{_ESC}[31m/./UNC/srv/{_U}/alice",
            f"//wsl.localhost{_ESC}[31m/./Device/Lanman/{_U}/alice",
            f"\\\\?\\UNC{_ESC}[31m/./UNC/srv/{_U}/alice",
            f"\\\\?\\Device{_ESC}[31m/./Device/Lanman/{_U}/alice",
            f"foo{_ESC}[31m/%5{_ESC}[31m6olumes/My Disk/{_U}{_ESC}[31m/alice",
            f"foo{_ESC}[31m/\\x{_ESC}[31m56olumes/My Disk/{_U}{_ESC}[31m/alice",
            f"foo{_ESC}[31m/\\u{_ESC}[31m0056olumes/My Disk/{_U}{_ESC}[31m/alice",
        ]
        for sample in cases:
            with self.subTest(sample=repr(sample)):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(len(scan.scan_text("h.txt", sample)), 1, sample)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", sample)

    def test_f6_shown_and_scan_change_must_not_leak_obfuscated_key_containing_plain_key(self):
        # Positive control: obfuscated Anthropic key without inner AKIA is fully redacted
        obf_plain = f"{_ANT}{_ZWSP}api03-" + ("c" * 93) + "AA"
        self.assertEqual(scan.shown(obf_plain), "[redacted]")

        # Obfuscated Anthropic key whose body contains an incidental AKIA or xoxb shape
        obf_with_akia = f"{_ANT}{_ZWSP}api03-" + ("c" * 30) + _AWS + ("c" * 43) + "AA"
        obf_with_xoxb = f"{_ANT}{_ZWSP}api03-" + ("c" * 20) + _XOX + ("c" * 58) + "AA"
        for sample in (obf_with_akia, obf_with_xoxb):
            with self.subTest(sample=sample[:24]):
                self.assertEqual(scan.scan_text("k.txt", sample), ["key shape at k.txt:1"])
                self.assertEqual(scan.shown(sample), "[redacted]")
                self.assertEqual(decide.shown(sample), "[redacted]")

        # scan_change() must not echo the outer obfuscated key in the finding label
        with tempfile.TemporaryDirectory() as td:
            fname = obf_with_akia + ".txt"
            (Path(td) / fname).write_text("clean\n", encoding="utf-8")
            got = scan.scan_change(td, [("A", fname)])
            self.assertEqual(got, ["key shape at changed path 1 of 1:1"])
            self.assertNotIn("api03", " ".join(got))
            self.assertNotIn("cccc", " ".join(got))


if __name__ == "__main__":
    unittest.main()
