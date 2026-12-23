#!/usr/bin/env python3
"""Adversarial witness for PR #3850 Round 8 (47e3fafb, Independent Adversarial Verifier).

Covers six blocking defects in road/scan.py across O(N) DoS resistance, zero-FP code scanning,
Wall 4 (#767 credential scanning), #762 (personal home-directory path scanning), and #959
(shown() redaction / road/decide.py):

  F1. road/scan.py (_normalize_views lines 184-207):
      Iterating up to 17 distinct bases (cleaned + 16 _strip_variants) while resetting
      `added = 0` per `nxt` in `outs` with no global frontier cap in line 206 causes a
      multiplicative view explosion (~18,584 distinct views on a single 1-2 KB benign line),
      burning >3s CPU at 1.2 KB and >6s CPU at 2.2 KB (>100x over the O(N) 50ms budget)
      across scan_text(), scan_change(), has_home_path(), and shown() (road/decide.py).

  F2. road/scan.py (_UNC_BODY line 25, PATH_START line 29):
      _UNC_BODY omits whitespace (\\s) from its host negated character class while PATH_START
      pairs _UNC_BODY with {_S}{2} (matching '//'), causing ordinary single-line '//' code
      comments mentioning '/users/...' or '/home/...' (and spaced 'file://host ... /users/...')
      to false-positive in has_home_path(), scan_text(), scan_change(), and shown().

  F3. road/scan.py (_FILE_USERINFO line 12, _norm line 143, _normalize_views line 188):
      (a) _FILE_USERINFO runs inside _norm() before _HEX_ESC decoding and matches `\\` in
          `file:[\\\\/]{2,}+`, consuming the leading backslash of a hex/unicode-escaped
          userinfo character (e.g. `file://\\x75ser@localhost/private/...`) and rewriting the
          URI to `file://\\localhost/...`, bypassing #762 detection and shown() redaction.
      (b) _FILE_USERINFO requires 1+ non-'@' characters before '@', so RFC 3986 empty userinfo
          (`file://@localhost/...`, `file://%40localhost/...`, JSON `file:\\/\\/@localhost\\/...`)
          and repeated-'@' userinfo (`file://a@@localhost/...`) bypass detection and redaction.

  F4. road/scan.py (_CONT_PATH line 20, _is_cont lines 84-91, needs_sep lines 92-106):
      (a) _CONT_PATH suppresses required space insertion on incomplete mount/WSL/drive prefixes
          (/mnt, /cygdrive, /System, /System/Volumes, /Volumes, /wsl.localhost, C:., C:home)
          and '//' before '\\\\', so a single plain ANSI SGR code bypasses #762 detection.
      (b) _is_cont() calls _dec(..., flat=False), collapsing UNC/WSL leading '\\\\' to '\\',
          omits `file:///C:/users`, `file://host`, and NT/UNC prefixes in _CONT_PATH, and caps
          backward scanning at 256 chars (breaking long file:// userinfo).
      (c) needs_sep() splits `file://host:port` at `<letter>:<port>` and fails to strip
          decoded invisibles/ANSI from peek_vis() output before checking drive/`file:` prefixes.

  F5. road/scan.py (kt_win line 36, key_tail lines 107-123, _dk_push lines 148-154):
      (a) _dk_push() strips decoded text only with (nested=True, bare_csi=False, skip_strs=True)
          when _esc_open() is False and forces nested=False when len(raw) > 384; split encoded
          0-param 8-bit CSI (%c\\u200b2%9bm, \\x9\\u200bbm) or >384-byte unclosed encoded OSC +
          nested CSI inside OpenAI/Anthropic exact-length keys defeat key_tail() and glue
          trailing word text onto the key, bypassing Wall 4 (#767) and shown() redaction.
      (b) kt_win detects \\N{, \\U, \\u, %25 on raw unstripped text; splitting the escape
          introducer with an invisible drops kt_win to 700, truncating the key prefix before
          key_tail() can match and bypassing Wall 4 (#767) and shown() redaction.

  F6. road/scan.py (_OSC_AB/_STR_AB line 17, skip_str lines 37-43, _strip_variants line 174):
      Coupling unclosed-string CSI abort and closed-string CSI preservation onto the single
      `nested` flag causes VT500 unclosed APC/DCS/OSC aborted by CSI (\\x1b[0m) followed by
      a closed decoy OSC/DCS containing CSI (\\x1b]0;decoy\\x1b[31mb\\x07) to defeat every
      variant in _strip_variants(), bypassing Wall 4 (#767), #762, and shown() redaction.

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
_GH = "gh" + "p_"
_OAI_MID = "T3Bl" + "bkFJ"
_ANT = "sk-" + "ant-"
_SHA40 = "d" * 40


def _oai(kind="proj", left=74, right=74):
    return f"sk-{kind}-{'a' * left}{_OAI_MID}{'b' * right}"


def _ant_api(kind="api03", body=93, tail="AA"):
    return f"{_ANT}{kind}-{'c' * body}{tail}"


class Attack3850R8Scan(unittest.TestCase):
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

    def test_f1_normalize_views_multi_variant_line_avoids_view_explosion_dos(self):
        decoy_raw = f"{_ESC}]0;d\x07 {_CSI8}3{_CSI8}1mmX {_CSI8}Y a\u200b/b"
        decoy_r1 = "%1b]0;d%07 %c2%9b3%c2%9b1mmX %c2%9bY a%e2%80%8b/b"
        decoy_r2 = "%251b]0;d%2507 %25c2%259b3%25c2%259b1mmX %25c2%259bY a%25e2%2580%258b/b"
        bs_decoy = (_BS * 6) + "x41 " + (_BS * 4) + "x2541"
        payload = f"{decoy_raw} {decoy_r1} {decoy_r2} {bs_decoy} " + ("x" * 1000) + " " + _U_LOW

        scan._strip_ansi.cache_clear()
        t0 = time.process_time()
        findings = scan.scan_text("dos.txt", payload)
        dt_scan = time.process_time() - t0
        self.assertEqual(findings, [])
        self.assertLess(
            dt_scan,
            0.12,
            f"scan_text on {len(payload)}-byte multi-variant line took {dt_scan:.4f}s CPU (view explosion DoS)",
        )

        scan._strip_ansi.cache_clear()
        t1 = time.process_time()
        redacted = scan.shown(payload)
        dt_shown = time.process_time() - t1
        self.assertNotIn("[redacted", redacted)
        self.assertLess(
            dt_shown,
            0.12,
            f"shown() on {len(payload)}-byte multi-variant line took {dt_shown:.4f}s CPU (view explosion DoS)",
        )

        # Positive control: a real double-escaped secret appended after the multi-variant decoys is STILL caught.
        secret_key = f"{_AK[:2]}{_BS2}x2549A{_TAIL16}"
        secret_home = f"/{_U[0]}{_BS2}x2573{_SERS[1:]}/alice"
        self.assertEqual(scan.scan_text("dos.txt", f"{payload} {secret_key}"), ["key shape at dos.txt:1"])
        self.assertTrue(scan.has_home_path(f"{payload} {secret_home}"))

    def test_f2_unc_body_disallows_whitespace_so_double_slash_comments_stay_clean(self):
        benign_comments = [
            f"// fetch /{_U_LOW}/profile from API",
            f"// redirect to /{_H_UP}/dashboard",
            f"// GET /{_U_LOW}/settings",
            f"/* note */ // see /{_U_LOW}/me",
            f"const x = 1; // route /{_U_LOW}/landing",
            f"file://localhost see /{_U_LOW}/profile",
        ]
        for sample in benign_comments:
            with self.subTest(comment=sample):
                self.assertFalse(scan.has_home_path(sample), f"false positive on benign comment: {sample!r}")
                self.assertEqual(scan.scan_text("app.ts", sample), [], sample)
                self.assertEqual(scan.shown(sample), sample, sample)

        # Positive controls: real UNC and file:// host paths without whitespace stay caught.
        for real_home in (
            f"{_BS2}server{_BS}{_U_LOW}{_BS}alice",
            f"{_BS2}server/{_U_LOW}/alice",
            f"//server/{_U_LOW}/alice",
            f"file://localhost/{_U_LOW}/alice",
            f"file://host.local/{_H}/alice",
        ):
            with self.subTest(real_home=real_home):
                self.assertTrue(scan.has_home_path(real_home), real_home)
                self.assertEqual(scan.shown(real_home), "[redacted home-directory path]", real_home)

    def test_f3_file_uri_hex_userinfo_and_empty_or_repeated_at_userinfo_are_caught(self):
        samples = [
            f"file://{_BS}x75ser@localhost/private/{_U}/alice",
            f"file://{_BS}x75ser@localhost/mnt/c/{_U_LOW}/alice",
            f"file://{_BS}u0075ser@localhost/private/{_U}/alice",
            f"prefix{_ESC}[31mfile://{_BS}x75ser@localhost/private/{_U}/alice",
            f"file://@localhost/private/{_U}/alice",
            f"file://@localhost/mnt/c/{_U_LOW}/alice",
            f"file://a@@localhost/private/{_U}/alice",
            f"file://%40localhost/private/{_U}/alice",
            f"file:{_BS}/{_BS}/@localhost{_BS}/private{_BS}/{_U}{_BS}/alice",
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

        # Negative controls: benign file:// URIs with userinfo and ReDoS stress stay clean and fast.
        self.assertFalse(scan.has_home_path("file://@localhost/etc/hosts"))
        self.assertFalse(scan.has_home_path(f"file://{_BS}x75ser@localhost/etc/hosts"))
        stress = "file://" + ("@" * 16000) + "localhost/etc " + _U_LOW
        t0 = time.process_time()
        self.assertEqual(scan.scan_text("stress.txt", stress), [])
        self.assertLess(time.process_time() - t0, 0.05)

    def test_f4_cont_path_and_needs_sep_home_path_bypasses_are_caught(self):
        samples = [
            # (a) False continuation suppression on incomplete mount/WSL/drive prefixes & '//' before '\\'
            f"/mnt{_ESC}[31m/{_U}/alice",
            f"/mnt{_ESC}[31m/{_H}/alice",
            f"/cygdrive{_ESC}[31m/{_U}/alice",
            f"/System{_ESC}[31m/{_U}/alice",
            f"/System/Volumes{_ESC}[31m/{_U}/alice",
            f"/Volumes{_ESC}[31m/{_U}/alice",
            f"/wsl.localhost{_ESC}[31m/{_U}/alice",
            f"/wsl.localhost/Ubuntu{_ESC}[31m/{_U}/alice",
            f"C:.{_ESC}[31m/{_H}/alice",
            f"C:{_H}{_ESC}[31m/{_U}/alice",
            f"//{_ESC}[31m{_BS2}server/{_U_LOW}/alice",
            # (b) _is_cont destroys UNC/WSL leading \\, omits file:///C:/users & file://host, caps at 256
            f"prefix{_ESC}[31m{_BS2}server/{_U_LOW}{_ESC}[31m/alice",
            f"-{_ESC}[31m{_BS2}server/{_H_UP}{_ESC}[31m/alice",
            f"prefix{_ESC}[31m{_BS2}wsl.localhost/Ubuntu/{_H_UP}{_ESC}[31m/alice",
            f"prefix{_ESC}[31m{_BS2}server{_ESC}[31m/{_U_LOW}/alice",
            f"prefix{_ESC}[31mfile://localhost{_ESC}[31m/{_U_LOW}/alice",
            f"prefix{_ESC}[31mfile:///C:/{_U_LOW}{_ESC}[31m/alice",
            f"prefix\u200bfile:///C:/{_U_LOW}\u200b/alice",
            f"prefix{_ESC}[31mfile://" + ("a" * 260) + f"@localhost/{_U}{_ESC}[31m/alice",
            f"prefix{_ESC}[31mfile://" + ("a" * 260) + f"@localhost/mnt/c{_ESC}[31m/{_U_LOW}/alice",
            # (c) needs_sep splits file://host:port and fails on decoded invisibles inside drive/file prefixes
            f"prefix{_ESC}[31mfile://localhos{_ESC}[31mt:80/mnt/c/{_U_LOW}/alice",
            f"prefix\u200bfile://localhos\u200bt:80/private/{_U}/alice",
            f"prefix\u200bC%e\u200b2%80%8b:/{_U_LOW}/alice",
            f"prefix\u200bC%1\u200bb[31m:/{_U_LOW}/alice",
            f"prefix\u200bC{_BS}u20\u200b0b:/{_U_LOW}/alice",
            f"prefix\u200bf%e\u200b2%80%8bile://localhost/private/{_U}/alice",
            f"prefix\u200bf%1\u200bb[31mile://localhost/private/{_U}/alice",
            f"prefix\u200bfil%e\u200b2%80%8b\u200be://localhost/private/{_U}/alice",
            f"prefix\u200b%43%e\u200b2%80%8b:/{_U_LOW}/alice",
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
        self._assert_decide_redacts(samples[11], "alice", "[redacted home-directory path]")
        self._assert_decide_redacts(samples[20], "alice", "[redacted home-directory path]")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "homes.log"
            p.write_text(samples[0] + "\n" + samples[16] + "\n" + samples[22] + "\n", encoding="utf-8")
            got = scan.scan_change(td, [("A", "homes.log")])
            self.assertEqual(len(got), 3, got)
            self.assertNotIn("alice", " ".join(got))

        # Negative controls: plain prefixed/non-home paths stay clean.
        for benign in (
            f"prefix/{_U}/alice",
            f"/mnt/{_U}/alice",
            f"/Volumes/{_U}/alice",
            f"/{_U}/libration-ci/work",
            "file://localhost:80/etc/hosts",
        ):
            with self.subTest(benign=benign):
                self.assertFalse(scan.has_home_path(benign), benign)
                self.assertEqual(scan.scan_text("paths.txt", benign), [])

    def test_f5_key_tail_bare_csi8_long_osc_and_split_escape_kt_win_bypasses(self):
        payloads = [
            # (a) Split encoded 0-param 8-bit CSI (\x9bm) and >384-byte unclosed OSC + nested CSI
            f"{_ANT}api03-" + ("c" * 40) + "%c\u200b2%9bm" + ("c" * 53) + f"AA{_ESC}[0mnext",
            f"sk-proj-" + ("a" * 74) + _OAI_MID + ("b" * 30) + f"{_BS}x9\u200bbm" + ("b" * 44) + f"{_ESC}[0mnext",
            f"sk-proj-" + ("a" * 58) + _OAI_MID + ("b" * 20) + "%c\u200b2%9bm" + ("b" * 38) + f"{_ESC}[0mnext",
            "%1\u200bb]0;" + ("x" * 300) + f"{_ANT}api03-" + ("c" * 40) + "%1\u200bb[3%1b[1mm" + ("c" * 53) + f"AA{_ESC}[0mnext%07",
            # (b) Split \U / \u / \N{} escape introducers defeating raw-text kt_win detection
            f"{_ANT}api03-" + (f"{_BS}\u200bU00000063" * 80) + ("c" * 13) + f"AA{_ESC}[0mnext",
            f"sk-proj-" + (f"{_BS}\u200bu0061" * 74) + _OAI_MID + (f"{_BS}\u200bu0062" * 74) + f"{_ESC}[0mnext",
            f"{_ANT}api03-" + (f"{_BS}\u200bN{{LATIN SMALL LETTER C}}" * 40) + ("c" * 53) + f"AA{_ESC}[0mnext",
        ]
        for sample in payloads:
            with self.subTest(sample=repr(sample[:52])):
                self.assertEqual(scan.scan_text("keys.log", sample), ["key shape at keys.log:1"], repr(sample[:80]))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample[:80]))

        self._assert_decide_redacts(payloads[0], "cccccccccc", "[redacted]")
        self._assert_decide_redacts(payloads[4], "U00000063", "[redacted]")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "keys.log"
            p.write_text(payloads[0] + "\n" + payloads[5] + "\n", encoding="utf-8")
            got = scan.scan_change(td, [("A", "keys.log")])
            self.assertEqual(got, ["key shape at keys.log:1", "key shape at keys.log:2"])

        # Negative controls: plain oversized lookalikes stay rejected by (?![A-Za-z0-9_-]).
        for benign in (_oai("proj", 74, 75), _ant_api("api03", 93, "AAA")):
            with self.subTest(benign=benign[:24]):
                self.assertIsNone(scan.KEYS.search(benign))
                self.assertEqual(scan.scan_text("keys.log", benign), [])

    def test_f6_vt500_unclosed_string_abort_with_closed_csi_decoy_string_caught(self):
        key_payloads = [
            f"{_ESC}_u{_ESC}[0m{_AK[:2]}{_ESC}]0;decoy{_ESC}[31mb\x07{_AK[2:]}{_TAIL16}{_ESC}{_BS}",
            f"{_ESC}Pu{_ESC}[0m{_GH[:2]}{_ESC}]0;decoy{_ESC}[31mb\x07{_GH[2:]}" + ("A" * 30) + f"{_ESC}{_BS}",
            f"{_ESC}_u{_ESC}[0m{_ANT}ap{_ESC}]0;decoy{_ESC}[31mb\x07i03-" + ("c" * 93) + f"AA{_ESC}{_BS}",
            f"{_ESC}_u{_ESC}[0msk-pr{_ESC}]0;decoy{_ESC}[31mb\x07oj-" + ("a" * 74) + _OAI_MID + ("b" * 74) + f"{_ESC}{_BS}",
            f"{_ESC}]0;u{_ESC}[0m{_AK[:2]}{_ESC}Pdecoy{_ESC}[31mb{_ESC}{_BS}{_AK[2:]}{_TAIL16}\x07",
            f"\x9fu{_ESC}[0m{_AK[:2]}{_ESC}]0;decoy{_ESC}[31mb\x07{_AK[2:]}{_TAIL16}\x9c",
        ]
        for sample in key_payloads:
            with self.subTest(key_sample=repr(sample[:48])):
                self.assertEqual(scan.scan_text("term.log", sample), ["key shape at term.log:1"], repr(sample))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample))

        home_payloads = [
            f"{_ESC}_u{_ESC}[0m/U{_ESC}]0;decoy{_ESC}[31mb\x07{_SERS}/alice{_ESC}{_BS}",
            f"{_ESC}Pu{_ESC}[0m/U{_ESC}]0;decoy{_ESC}[31mb\x07{_SERS}/alice{_ESC}{_BS}",
            f"{_ESC}]0;u{_ESC}[0m/U{_ESC}Pdecoy{_ESC}[31mb{_ESC}{_BS}{_SERS}/alice\x07",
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

        # Negative & linear-time controls: benign sequence stays clean; repeated unclosed APC + trailing ST stays O(N).
        self.assertEqual(scan.scan_text("term.log", f"{_ESC}_u{_ESC}[0mhello{_ESC}]0;d{_ESC}[31mb\x07world{_ESC}{_BS}"), [])
        stress = f"{_ESC}_a{_ESC}[0m" * 2000 + f"{_ESC}{_BS} " + _U_LOW
        t0 = time.process_time()
        self.assertEqual(scan.scan_text("stress.txt", stress), [])
        self.assertLess(time.process_time() - t0, 0.08)


if __name__ == "__main__":
    unittest.main()
