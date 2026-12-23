#!/usr/bin/env python3
"""Adversarial witness for PR #3850 Round 11 (ffa1e216, Independent Adversarial Verifier).

Covers six blocking defects in road/scan.py across O(N) DoS resistance, Wall 4 (#767
credential scanning), #762 (personal home-directory path scanning), zero-FP JSON/log/OSC-8
URL scanning, and #959 (shown() redaction / road/decide.py):

  F1. road/scan.py (_N_BAD line 6, key_tail lines 106-119, _dk_push lines 144-158,
      _tail_pending line 166, _normalize_views lines 201 & 216):
      (a) key_tail() + v0 multi-mode high-constant CPU DoS: when a benign 5.9 KB line
          carries encoded 5-kind VT500/C1 controls + an unclosed OSC decoy + 2,800
          raw invisibles (`\\u200ba` with periodic `%41`), key_tail() re-runs `_dec`,
          `_tail_pending`, `_dk_push`, and up to 40 `_strip_modes(cs)` per invisible
          while Pass 1/Round 2 also re-strip raw unstripped `v0` across 5-kind `m[4]`
          modes (because `hi0` is False when Pass 0 had no raw ANSI) — burning >0.6s
          CPU on a single benign 5.9 KB line across scan_text() and shown() (>12x over
          the 50ms O(N) budget).
      (b) _dk_push() lines 152-156 truncate/discard real exact-length keys whenever
          len(raw) > 384 and either (i) an unclosed encoded string introducer sits inside
          the real key (`op > sl`, even with no decoy sk- prefix) so line 152 returns
          `raw[s0:op]` and drops the key's second half, or (ii) an aborted encoded string
          precedes `sl` (`_esc_open(raw[s0:sl])` is True) so line 154 is skipped and line
          156's `min(..., key=len)` selects a stripped candidate that swallowed `sl`. In
          both cases key_tail() returns False, gluing trailing word chars onto the key
          and defeating Wall 4, shown(), and road/decide.py.
      (c) _N_BAD (line 6) rejects lowercase ASCII letters (`[^A-Z0-9 -]`) even though
          unicodedata.lookup() in _decode_hex() is case-insensitive. A split invisible
          after a letter inside lowercase/mixed-case `\\N{latin capital letter a}` at the
          tail of an Anthropic or OpenAI key causes _tail_pending() to return False and
          flush the prefix before the closing `}`, preventing key_tail() from decoding it
          and gluing trailing word text onto the key.

  F2. road/scan.py (skip_str lines 33-45, _ansi_sig line 176, _strip_modes line 179):
      Zero-encoding single-layer VT500 terminal control bypasses:
      (a) Same-kind VT500 string controls (`2xOSC`, `2xAPC`, `2xDCS`, `2xC1-OSC`): an
          unclosed string aborted by CSI followed by secret prefix + ground-state BEL/ST
          + closed decoy string of the same kind containing CSI satisfies `sc[0][1] >= ep[0]`
          in `str_ab == "3"` (line 40), swallowing the secret prefix while nested=False
          leaks decoy text and skip_strs=False leaks headers/decoys.
      (b) Multi-kind all-aborted strings + nested CSI (`len(ks) >= 2`, `e=True`):
          _ansi_sig (line 176) emits no all-aborted `use_end=False` mode under
          `nested=True` once `len(ks) >= 2`, so 2 or 3 aborted string kinds combined with
          a nested CSI before trailing terminators defeat every strip mode.
      (c) `bare_csi=True` drop (line 179): when `c1=True`, `e=True`, and `len(sas) > 7`
          (4 kinds or 3 kinds + dup), _strip_modes restricts `bare_csi=True` to
          `sa in ("*", "3")`, so combining an unclosed APC + closed OSC decoy + nested CSI
          + 0-param 8-bit CSI (`\\x9bm`) defeats every strip mode.

  F3. road/scan.py (_normalize_views line 188, step_ctrl line 60):
      (a) Cross-pass pruning bypass on 3+ string kinds (line 188): when `len(sig0[3]) > 4`,
          Pass-0 `m[4]` views are excluded from `smap` and only passed to default
          `_strip_ansi(d0, nested=True, skip_strs=True)` — and when `hi0` (`len(sig0[3]) > 7`,
          4+ kinds), `_strip_ansi` is skipped entirely unless `\\x9b in d0`! Pass-0 3-kind
          sequences paired with encoded CSI restart or OSC title, or 4-kind sequences paired
          with a single encoded ZWSP or plain SGR, bypass Wall 4, #762, shown(), and decide.py.
      (b) `step_ctrl` `ESC / <char>` (line 60) consumes Wall-4 key prefixes (`AKIA`, `AIza`
          — `'A'` not in `"USVPMCGDH"`), drive letters before split percent-encoded colons
          (`ESC / E%3<zwsp>a/...`), and protected path roots (`U`, `H`, `M`, `P`, `V`, `S`,
          `D`, `G`) whenever followed by `\\` of a hex/unicode escape (`text[pos+3] in "/\\\\"`).

  F4. road/scan.py (_URL_SKIP line 19, _path_hit line 217):
      Zero-ANSI JSON/Python/log and standard OSC-8 ST hyperlink URL false positives:
      (a) Leading `\\n`, `\\t`, `\\r\\n`, or OSC ST (`\\x1b\\\\`) before benign `http(s)://` /
          `ftp://` URLs blocks `_URL_SKIP` (`\\` is excluded by both lookbehinds), falling
          through to `_UNC_BODY` (`//host/...`).
      (b) Trailing `\\n`, `\\r\\n`, `\\t`, `\\"`, `\\`, or OSC-8 ST (`\\x1b\\\\`) after benign
          `http(s)://` URLs triggers `_path_hit`'s `t[m.end()] == "\\\\"` check and feeds
          `/<U>/alice\\...` into `_MIXED_HOME`, false-positiving in has_home_path(),
          scan_text(), scan_change(), and destructively redacting in shown() / decide.py.

  F5. road/scan.py (peek_vis line 76, _cur_tok line 80, _is_cont line 86, line 128):
      (a) Zero-encoding macOS default volume with space (`/Volumes/Macintosh HD/<U>/...`,
          `/Volumes/My Disk/<h>/...`, `file:///Volumes/Macintosh HD/<U>/...`) + ANSI:
          `tok_s` resets on the space in `"Macintosh HD"` so `_is_cont()` sees only
          `"HD/<U>"` and splits the path (`sep=True`) while `sep=False` fuses `prefix`.
      (b) Zero-encoding single-leading-backslash NT paths (`\\Device\\...`, `\\GLOBALROOT\\...`,
          `\\UNC\\...`) + ANSI before `/alice`: line 86 calls `tl.lstrip("/")` instead of
          `tl.lstrip("/\\\\")`, splitting the path (`sep=True`) while `sep=False` fuses `prefix`.
      (c) `peek_vis()` line 76 breaks on `%2f` / `%5c` at `lv == 3`, returning empty segment
          `sr == ""` when a split percent-encoded slash (`%2<zwsp>f`) follows any `_CONT_PART`
          prefix (`/mnt/c`, `//server`, `//wsl.localhost/Ubuntu`, `/System/Volumes`,
          `file://localhost`, `/Device`, `/UNC`).

  F6. road/scan.py (_FILE_USERINFO / _AT_P line 8, needs_sep line 104, dec_outs line 190):
      (a) Single-layer encoded `file://` scheme slashes (`file:%2f%2f`, `file:\\x2f\\x2f`,
          `file:\\u002f\\u002f`) paired with encoded userinfo `/` decode simultaneously in
          Pass 1 so `/` permanently blocks `_FILE_USERINFO`.
      (b) JSON-escaped `file:\\/\\/` with encoded userinfo `%2f` / `%20` + split escape fails
          `_FILE_USERINFO` in Pass 0 before `unquote` introduces `/` or space in Pass 1.
      (c) `needs_sep()` line 104 calls `_dclean(_cur_tok(buf))`, decoding `%2f` to `/` inside
          `file://` userinfo and wrongly inserting a space before `a:ss` / `a|ss`.
      (d) `_AT_P` omits double-percent-encoded `4`/`0` (`%254%2530` / `%25%2534%2530`),
          leaving `%2f` to decode before `@` and bypass `_FILE_USERINFO`.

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
_GAPI = "AI" + "za"
_OAI_MID = "T3Bl" + "bkFJ"
_ANT = "sk-" + "ant-"
_SHA40 = "a" * 40


def _oai(kind="proj", left=74, right=74):
    return f"sk-{kind}-{'a' * left}{_OAI_MID}{'b' * right}"


def _ant_api(kind="api03", body=93, tail="AA"):
    return f"{_ANT}{kind}-{'c' * body}{tail}"


class Attack3850R11Scan(unittest.TestCase):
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

    def test_f1_key_tail_dos_dk_push_truncation_and_lowercase_unicode_name(self):
        # (a) key_tail() high-constant CPU DoS on benign 5.9 KB line
        hdr = (
            f"%1b]0;a%1b[0m%07%1bPa%1b[0m%1b{_BS} %1bXa%1b[0m%1b{_BS} "
            f"%1b^a%1b[0m%1b{_BS} %1b_a%1b[0m%1b{_BS} %c2%9b3%c2%9b1mm "
            "sk-proj-" + ("x" * 160) + "%1b]0;"
        )
        dos_line = hdr + (("\u200ba" * 200 + "%41") * 14)

        scan._strip_ansi.cache_clear()
        scan._match_chunk.cache_clear()
        t0 = time.process_time()
        findings = scan.scan_text("dos.txt", dos_line)
        dt_scan = time.process_time() - t0
        with self.subTest("f1a_scan_dos"):
            self.assertEqual(findings, [])
            self.assertLess(
                dt_scan,
                0.15,
                f"scan_text on {len(dos_line)}-byte key_tail line took {dt_scan:.4f}s CPU",
            )

        scan._strip_ansi.cache_clear()
        scan._match_chunk.cache_clear()
        t1 = time.process_time()
        redacted = scan.shown(dos_line)
        dt_shown = time.process_time() - t1
        with self.subTest("f1a_shown_dos"):
            self.assertNotIn("[redacted", redacted)
            self.assertLess(
                dt_shown,
                0.15,
                f"shown() on {len(dos_line)}-byte key_tail line took {dt_shown:.4f}s CPU",
            )

        # Positive control: real exact-length key after the heavy prefix is still caught.
        tail_key = f"{_ANT}api03-" + ("c" * 93) + f"A%4\u200b1{_ESC}[0mnext"
        self.assertEqual(scan.scan_text("dos.txt", f"{dos_line} {tail_key}"), ["key shape at dos.txt:1"])

        # (b) _dk_push() truncates/discards real exact-length key when len(raw) > 384 (op > sl and op <= sl)
        # (c) _N_BAD case-sensitivity splits lowercase/mixed-case \N{...} in _tail_pending()
        key_payloads = [
            "x" * 300 + f"{_ANT}api03-" + ("c" * 40) + "%1\u200bb_" + ("c" * 53) + f"A%4\u200b1{_ESC}[0mnext%1b{_BS}",
            "x" * 300 + "sk-proj-" + ("a" * 74) + _OAI_MID + ("b" * 30) + "%1\u200bb_" + ("b" * 43) + f"%6\u200b2{_ESC}[0mnext%1b{_BS}",
            "x" * 300 + f"{_ANT}api03-" + ("c" * 40) + "%1\u200bbP" + ("c" * 53) + f"A%4\u200b1{_ESC}[0mnext%1b{_BS}",
            "x" * 300 + f"{_ANT}api03-" + ("c" * 40) + "%1\u200bb^" + ("c" * 53) + f"A%4\u200b1{_ESC}[0mnext%1b{_BS}",
            "x" * 300 + f"{_ANT}api03-" + ("c" * 40) + "%1\u200bbX" + ("c" * 53) + f"A%4\u200b1{_ESC}[0mnext%1b{_BS}",
            "sk-proj-" + ("x" * 200) + "%1\u200bb]0;decoy%1b[0m" + f"{_ANT}api03-" + ("c" * 40) + "%1\u200bb_" + ("z" * 10) + "%1b[31m" + ("z" * 180) + f"%1b{_BS}" + ("c" * 53) + f"A%4\u200b1{_ESC}[0mnext",
            f"{_ANT}api03-" + ("c" * 93) + f"A{_BS}N{{latin capital let\u200bter a}}{_ESC}[0mnext",
            f"{_ANT}admin01-" + ("c" * 93) + f"A{_BS}N{{Latin Capital Let\u200bter A}}{_ESC}[0mnext",
            "sk-proj-" + ("a" * 74) + _OAI_MID + ("b" * 73) + f"{_BS}N{{latin small let\u200bter b}}{_ESC}[0mnext",
        ]
        for sample in key_payloads:
            with self.subTest(sample=repr(sample[:48])):
                self.assertEqual(scan.scan_text("keys.log", sample), ["key shape at keys.log:1"], repr(sample[:80]))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample[:80]))

        self._assert_decide_redacts(key_payloads[0], "cccccccccc", "[redacted]")
        self._assert_decide_redacts(key_payloads[6], "cccccccccc", "[redacted]")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "keys.log"
            p.write_text(key_payloads[0] + "\n" + key_payloads[6] + "\n", encoding="utf-8")
            self.assertEqual(scan.scan_change(td, [("A", "keys.log")]), ["key shape at keys.log:1", "key shape at keys.log:2"])

        # Negative controls: plain oversized lookalikes remain rejected by (?![A-Za-z0-9_-]).
        for benign in (_oai("proj", 74, 75), _ant_api("api03", 93, "AAA")):
            with self.subTest(benign=benign[:24]):
                self.assertIsNone(scan.KEYS.search(benign))
                self.assertEqual(scan.scan_text("keys.log", benign), [])

    def test_f2_vt500_same_kind_multi_aborted_and_hi0_bare_csi_bypasses(self):
        # Zero-encoding single-layer terminal escape sequences
        key_payloads = [
            # (a) Same-kind unclosed string + ground-state BEL/ST + closed same-kind decoy with CSI
            f"{_ESC}]0;u{_ESC}[0m{_AK[:2]}\x07{_ESC}]0;decoy{_ESC}[31mb\x07{_AK[2:]}{_TAIL16}",
            f"{_ESC}_u{_ESC}[0m{_AK[:2]}{_ESC}{_BS}{_ESC}_decoy{_ESC}[31mb{_ESC}{_BS}{_AK[2:]}{_TAIL16}",
            f"{_ESC}Pu{_ESC}[0m{_AK[:2]}{_ESC}{_BS}{_ESC}Pdecoy{_ESC}[31mb{_ESC}{_BS}{_AK[2:]}{_TAIL16}",
            f"\x9d0;u{_ESC}[0m{_AK[:2]}\x9c\x9d0;decoy{_ESC}[31mb\x9c{_AK[2:]}{_TAIL16}",
            f"{_ESC}]0;u{_ESC}[0m{_ANT}ap\x07{_ESC}]0;decoy{_ESC}[31mb\x07i03-" + ("c" * 93) + "AA",
            f"{_ESC}]0;u{_ESC}[0msk-pr\x07{_ESC}]0;decoy{_ESC}[31mb\x07oj-" + ("a" * 74) + _OAI_MID + ("b" * 74),
            f"{_ESC}]0;u{_ESC}[0m{_AK[:2]}\x07{_ESC}]0;d{_ESC}[31mb\x07{_ESC}[3{_ESC}[1mm{_AK[2:]}{_TAIL16}",
            # (b) Multi-kind all-aborted strings + nested CSI before trailing terminators (len(ks) >= 2)
            f"{_ESC}]0;a{_ESC}[0m{_AK[:2]}{_ESC}_b{_ESC}[0mI{_ESC}[3{_ESC}[1mmA{_TAIL16}\x07{_ESC}{_BS}",
            f"{_ESC}]0;a{_ESC}[0m{_AK[:2]}{_ESC}_b{_ESC}[0mI{_ESC}Pc{_ESC}[0m{_ESC}[3{_ESC}[1mmA{_TAIL16}\x07{_ESC}{_BS}",
            # (c) 4-kind / 3-kind+dup with c1=True & e=True drops bare_csi=True for per-kind sa
            f"{_ESC}_u{_ESC}[0m{_AK[:2]}{_ESC}{_BS}{_ESC}]0;d{_ESC}[31mb\x07{_ESC}Px{_ESC}{_BS}{_ESC}Xy{_ESC}{_BS}{_ESC}[3{_ESC}[1mmI{_CSI8}mA{_TAIL16}",
        ]
        for sample in key_payloads:
            with self.subTest(key_sample=repr(sample[:48])):
                self.assertEqual(scan.scan_text("term.log", sample), ["key shape at term.log:1"], repr(sample))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample))

        home_payloads = [
            f"{_ESC}]0;u{_ESC}[0m/U\x07{_ESC}]0;decoy{_ESC}[31mb\x07{_SERS}/alice",
            f"{_ESC}]0;a{_ESC}[0m/U{_ESC}_b{_ESC}[0ms{_ESC}[3{_ESC}[1mmers/alice\x07{_ESC}{_BS}",
            f"{_ESC}_u{_ESC}[0m/U{_ESC}{_BS}{_ESC}]0;d{_ESC}[31mb\x07{_ESC}Px{_ESC}{_BS}{_ESC}Py{_ESC}{_BS}{_ESC}[3{_ESC}[1mms{_CSI8}mers/alice",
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
        self._assert_decide_redacts(key_payloads[7], _TAIL16, "[redacted]")
        self._assert_decide_redacts(home_payloads[0], "alice", "[redacted home-directory path]")

        # Negative & O(N) controls
        self.assertEqual(scan.scan_text("term.log", f"{_ESC}]0;u{_ESC}[0mhi\x07{_ESC}]0;d{_ESC}[31mb\x07ok"), [])
        stress = (f"{_ESC}]0;u{_ESC}[0m\x07{_ESC}]0;d{_ESC}[31mb\x07" * 1000) + " " + _U_LOW
        t0 = time.process_time()
        self.assertEqual(scan.scan_text("stress.txt", stress), [])
        self.assertLess(time.process_time() - t0, 0.12)

    def test_f3_cross_pass_3kind_pruning_and_esc_slash_bypasses(self):
        # (a) Line 188 cross-pass pruning bypass on 3+ and 4+ string kinds
        # (b) step_ctrl ESC / <char> eats AKIA/AIza, drive+encoded colon, and root+hex escape
        key_payloads = [
            f"{_ESC}_u{_ESC}[0m{_AK[:2]}{_ESC}{_BS}{_ESC}]0;d{_ESC}[31mb\x07{_ESC}Px{_ESC}{_BS}I%1\u200bb[31%1b[0mA{_TAIL16}",
            f"{_ESC}_u{_ESC}[0m{_ESC}{_BS}{_ESC}]0;d{_ESC}[31mb\x07{_ESC}Px{_ESC}{_BS}%1\u200bb]0;{_AK[:2]}%49A{_TAIL16}%07",
            f"{_ESC}_u{_ESC}[0m{_AK[:2]}{_ESC}{_BS}{_ESC}]0;d{_ESC}[31mb\x07{_ESC}Px{_ESC}{_BS}{_ESC}Xy{_ESC}{_BS}I%e\u200b2%80%8bA{_TAIL16}",
            f"{_ESC}_u{_ESC}[0m{_AK[:2]}{_ESC}{_BS}{_ESC}]0;d{_ESC}[31mb\x07{_ESC}Px{_ESC}{_BS}{_ESC}Xy{_ESC}{_BS}I%1\u200bb[31mA{_TAIL16}",
            f"{_ESC}/{_AK[:2]}\u200b{_AK[2:]}{_TAIL16}",
            f"{_ESC}/{_GAPI[:2]}\u200b{_GAPI[2:]}" + ("B" * 35),
        ]
        for sample in key_payloads:
            with self.subTest(key_sample=repr(sample[:48])):
                self.assertEqual(scan.scan_text("cross.log", sample), ["key shape at cross.log:1"], repr(sample))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample))

        home_payloads = [
            f"{_ESC}_u{_ESC}[0m/U{_ESC}{_BS}{_ESC}]0;d{_ESC}[31mb\x07{_ESC}Px{_ESC}{_BS}{_ESC}Xy{_ESC}{_BS}%e\u200b2%80%8b{_SERS}/alice",
            f"{_ESC}/U{_BS}x7\u200b3ers/alice",
            f"{_ESC}/U{_BS}u007\u200b3ers/alice",
            f"{_ESC}/M{_BS}x6\u200bet/c/{_U_LOW}/alice",
            f"{_ESC}/P{_BS}x7\u200b2ivate/{_U}/alice",
            f"{_ESC}/S{_BS}x7\u200b9stem/Volumes/Data/{_U}/alice",
            f"{_ESC}/V{_BS}x6\u200bflumes/disk/{_U}/alice",
            f"{_ESC}/D{_BS}x6\u200b5vice/HarddiskVolume1/{_U_LOW}/alice",
            f"{_ESC}/G{_BS}x4\u200bcOBALROOT/Device/HarddiskVolume1/{_U_LOW}/alice",
            f"file:{_ESC}/E%3\u200ba/{_U_LOW}/alice",
            f"{_ESC}/F%3\u200ba/{_U_LOW}/alice",
            f"{_ESC}/C{_BS}x3\u200ba{_U_LOW}/alice",
        ]
        for sample in home_payloads:
            with self.subTest(home_sample=repr(sample[:48])):
                self.assertTrue(scan.has_home_path(sample), repr(sample))
                got = scan.scan_text("cross.log", sample)
                self.assertEqual(len(got), 1, got)
                self.assertIn("home-directory path at cross.log:1", got[0])
                self.assertNotIn("alice", " ".join(got))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", repr(sample))

        self._assert_decide_redacts(key_payloads[2], _TAIL16, "[redacted]")
        self._assert_decide_redacts(home_payloads[1], "alice", "[redacted home-directory path]")

    def test_f4_json_escaped_and_osc8_st_benign_urls_do_not_false_positive(self):
        # Everyday serialized JSON / Python strings and standard OSC-8 ST terminal hyperlinks
        benign_urls = [
            rf"line1{_BS}nhttps://example.com/{_U}/alice",
            rf"url:{_BS}thttps://docs.example.com/{_H}/start",
            rf"foo{_BS}r{_BS}nhttps://example.com/{_H}/docs",
            rf"{_BS}nhttps://example.com/{_U}/alice",
            rf"foo{_BS}nftp://files.example.com/{_H}/pub",
            f"{_ESC}]0;title{_ESC}{_BS}https://example.com/{_U}/alice",
            rf"https://example.com/{_U}/alice{_BS}nnext",
            rf"https://docs.example.com/{_H}/start{_BS}r{_BS}n",
            rf"https://example.com/{_H}/guide{_BS}t200",
            rf'{_BS}"https://example.com/{_U}/alice{_BS}"',
            rf'{{"msg": "See{_BS}nhttps://example.com/{_U}/alice{_BS}nfor details"}}',
            rf'{{"url":"https:{_BS}/{_BS}/example.com{_BS}/{_U}{_BS}/alice"}}',
            rf'{{{_BS}"url{_BS}":{_BS}"https:{_BS}/{_BS}/example.com{_BS}/{_U}{_BS}/alice{_BS}"}}',
            f"{_ESC}]8;;https://example.com/{_U}/alice{_ESC}{_BS}link{_ESC}]8;;{_ESC}{_BS}",
        ]
        for sample in benign_urls:
            with self.subTest(url=repr(sample)):
                self.assertFalse(scan.has_home_path(sample), f"false positive on benign URL: {sample!r}")
                self.assertEqual(scan.scan_text("payload.json", sample), [], repr(sample))
                self.assertNotIn("[redacted", scan.shown(sample), repr(sample))

        # Positive controls: genuine mixed-slash and file:// URLs MUST remain caught.
        for real_home in (
            f"https://example.com/{_U}/alice{_BS}sub",
            f"https://example.com/foo{_BS}{_U}{_BS}alice",
            f"https://example.com/foo{_BS}C:{_BS}{_U}{_BS}alice",
            f"https://example.com/foo{_BS2}server{_BS}{_U}{_BS}alice",
            rf"line1{_BS}nfile:///{_U}/alice",
            rf"file:///{_U}/alice{_BS}nnext",
            f"{_ESC}]8;;file:///{_U}/alice{_ESC}{_BS}link{_ESC}]8;;{_ESC}{_BS}",
            f"https://example.com/{_U}/alice{_BS}n{_BS}Users{_BS}bob",
        ):
            with self.subTest(real_home=repr(real_home)):
                self.assertTrue(scan.has_home_path(real_home), repr(real_home))
                self.assertEqual(scan.shown(real_home), "[redacted home-directory path]", repr(real_home))

    def test_f5_macos_space_volume_single_bs_nt_and_split_pct_slash_cont_bypasses(self):
        samples = [
            # (a) Zero-encoding macOS default volume with space + ANSI
            f"prefix{_ESC}[31m/Volumes/Macintosh HD/{_U}{_ESC}[31m/alice",
            f"prefix{_ESC}[31m/Volumes/My Disk/{_H}{_ESC}[31m/alice",
            f"prefix{_ESC}[31mfile:///Volumes/Macintosh HD/{_U}{_ESC}[31m/alice",
            # (b) Zero-encoding single-leading-backslash NT paths + ANSI before /alice
            f"prefix{_ESC}[31m{_BS}Device{_BS}HarddiskVolume1{_BS}{_U_LOW}{_ESC}[31m/alice",
            f"prefix{_ESC}[31m{_BS}GLOBALROOT{_BS}Device{_BS}HarddiskVolume1{_BS}{_U_LOW}{_ESC}[31m/alice",
            f"prefix{_ESC}[31m{_BS}UNC{_BS}server{_BS}{_U_LOW}{_ESC}[31m/alice",
            # (c) peek_vis line 76 truncates split %2f/%5c after _CONT_PART prefixes
            f"prefix\u200b/mnt/c\u200b%2\u200bf{_U_LOW}/alice",
            f"prefix\u200b//server\u200b%2\u200bf{_U_LOW}/alice",
            f"prefix\u200b//wsl.localhost/Ubuntu\u200b%2\u200bf{_H_UP}/alice",
            f"prefix\u200b/System/Volumes\u200b%2\u200bfData/{_U}/alice",
            f"prefix\u200bfile://localhost\u200b%2\u200bf{_U_LOW}/alice",
            f"prefix\u200b/Device\u200b%2\u200bfHarddiskVolume1/{_U_LOW}/alice",
            f"prefix\u200b/UNC\u200b%2\u200bfserver/{_U_LOW}/alice",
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
        self._assert_decide_redacts(samples[3], "alice", "[redacted home-directory path]")
        self._assert_decide_redacts(samples[6], "alice", "[redacted home-directory path]")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "homes.log"
            p.write_text(samples[0] + "\n" + samples[3] + "\n" + samples[6] + "\n", encoding="utf-8")
            got = scan.scan_change(td, [("A", "homes.log")])
            self.assertEqual(len(got), 3, got)
            self.assertNotIn("alice", " ".join(got))

        # Negative controls: libration-ci and non-home relative paths remain clean.
        for benign in (
            f"/Volumes/Macintosh HD/{_U}/libration-ci/work",
            f"prefix/Volumes/Macintosh HD/{_U}/alice",
            f"prefix/Device/HarddiskVolume1/{_U_LOW}/alice",
        ):
            with self.subTest(benign=benign):
                self.assertFalse(scan.has_home_path(benign), benign)
                self.assertEqual(scan.scan_text("paths.txt", benign), [])

    def test_f6_file_uri_encoded_scheme_json_slashes_and_userinfo_bypasses(self):
        samples = [
            # (a) Single-layer encoded file:// slashes + encoded userinfo '/'
            f"file:%2f%2fuser%2fpass@localhost/{_U}/alice",
            f"file:{_BS}x2f{_BS}x2fuser{_BS}x2fpass@localhost/{_U}/alice",
            f"file:{_BS}u002f{_BS}u002fuser{_BS}u002fpass@localhost/{_U}/alice",
            # (b) JSON-escaped file:\/\/ + encoded userinfo %2f/%20 + split escape
            f"file:{_BS}/{_BS}/user%2fpass@localhost{_BS}/{_U}{_BS}/%6\u200b1lice",
            f"file:{_BS}/{_BS}/user%20pass@localhost{_BS}/{_U}{_BS}/%6\u200b1lice",
            f"file:{_BS}/{_BS}/user%2fpass@localhost{_BS}/private{_BS}/{_U}{_BS}/%6\u200b1lice",
            # (c) needs_sep line 104 decodes %2f to '/' inside file:// userinfo before a:ss / a|ss
            f"prefix{_ESC}[31mfile://user%2fp{_ESC}[31ma:ss@localhost/private/{_U}/alice",
            f"prefix{_ESC}[31mfile://user%2fp{_ESC}[31ma|ss@localhost/private/{_U}/alice",
            # (d) _AT_P misses double-percent-encoded 4/0 (%254%2530, %25%2534%2530)
            f"file://u%2fp%254%2530localhost/private/{_U}/alice",
            f"file://u%2fp%25%2534%2530localhost/private/{_U}/alice",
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
        self._assert_decide_redacts(samples[6], "alice", "[redacted home-directory path]")

        # Negative controls: benign file:// URIs stay clean.
        for benign in (
            "file:%2f%2fuser%2fpass@localhost/etc/hosts",
            f"file:{_BS}/{_BS}/user%2fpass@localhost{_BS}/etc{_BS}/hosts",
            "file://u%2fp%254%2530localhost/etc/hosts",
            "file://localhost/etc/mail/alice@example.com",
        ):
            with self.subTest(benign=benign):
                self.assertFalse(scan.has_home_path(benign), benign)
                self.assertEqual(scan.scan_text("uri.txt", benign), [])


if __name__ == "__main__":
    unittest.main()
