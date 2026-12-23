#!/usr/bin/env python3
"""Adversarial witness for PR #3850 Round 10 (fae46dd8, Independent Adversarial Verifier).

Covers six blocking defects in road/scan.py across O(N) DoS resistance, zero-FP diff/URL
scanning, Wall 4 (#767 credential scanning), #762 (personal home-directory path scanning), and
#959 (shown() redaction / road/decide.py):

  F1. road/scan.py (_ansi_sig line 177, _strip_modes line 180, _normalize_views lines 186-215,
      _match_home line 221):
      (a) Multi-kind view-explosion + LRU cache-thrashing DoS: with all 5 VT500 string-control
          kinds (`]`, `P`, `X`, `^`, `_`), `dup=True`, `e=True`, `c1=True`, and `/`,
          _strip_modes() expands to 84 modes and _normalize_views() emits ~2,367 distinct views
          with no global cap. When a benign 2.4 KB line contains `"Volumes"` (so _match_home()
          bypasses token slicing and runs _match_chunk() across all ~2,367 distinct views,
          thrashing lru_cache(512)), scan_text() and shown() burn >1.0s CPU (>20x over the
          50ms O(N) budget).
      (b) Cross-pass mode-pruning bypasses introduced in fae46dd8:
          - Pure-ASCII Round-2 `tag[3]=True` lock-in (lines 207 & 215): when Pass 0 has no raw
            ANSI (`mode is None`, `not smap`), Pass 1 tags pushed views with `tag[3]=True`,
            forcing Round 2 (line 215) to run ONLY Pass 1's single mode `[tag[2]]`; pure-ASCII
            double-encoded OSC titles containing ANSI-split keys or personal home paths
            (`%251b]0;AK%1b[31mIA...%2507`, `%251b]0;/U<ansi><tail>/alice%2507`) bypass Wall 4,
            #762, and shown() / decide.py.
          - Line 206 unstripped `_dec(sc, 1, True)` drop (never calling _strip_ansi and forcing
            `flat=True` that destroys UNC leading double-backslash), Line 215 omitting
            `(bare_csi=True, skip_strs=False)`, and Pass-0 `sep=False` locking out Pass-1
            `sep=True` (line 201) allow two-layer ANSI/escape payloads to bypass Wall 4, #762,
            and shown().

  F2. road/scan.py (step_ctrl line 62, _ansi_sig line 177, _strip_modes line 180):
      (a) Closed string control with CSI + VT500 CSI restart (`len(ks) == 1`, `e=True`):
          _ansi_sig emits only `!k` (`use_end=False`), and _strip_modes skips `nested=False` for
          `!k`, so single-layer zero-encoding sequences combining a closed OSC/APC containing CSI
          (`\\x1b]0;d\\x1b[31mb\\x07`) with a VT500 CSI restart (`\\x1b[31\\x1b[0m` / `\\x9b31\\x9b0m`)
          defeat every strip mode (and likewise 3 kinds `!k` + CSI restart).
      (b) `step_ctrl` line 62 (`ESC / <char>`) excludes only `"USVPMC"`, consuming non-listed
          Windows drive letters (`ESC / D:` / `ESC / E:`) and UNC/WSL leading backslashes
          (`ESC /` before double-backslash server/WSL paths), bypassing #762 and shown().

  F3. road/scan.py (_URL_SKIP line 21, PATH_START line 28):
      (a) Plain Windows doubled-slash drive paths (`C://...`, `D://...`, `c://...`) are
          swallowed as 1-letter URL schemes by `_URL_SKIP`'s `[A-Za-z][A-Za-z0-9+.-]*+://`
          (zero obfuscation required), bypassing #762 detection and shown() / decide.py.
      (b) `_URL_SKIP`'s `(?<![/\\w.+-])` rejects `+`, `-`, `.`, digits, and `_` before
          `http(s)://`, causing real-world unified `git diff` lines (`+https://example.com/...`,
          `-https://example.com/...`), colored `git diff --color=always` lines, and
          numbered/prefixed colored URLs to fall through to `//` `_UNC_BODY` and false-positive
          in has_home_path(), scan_text(), scan_change(), and shown() / road/decide.py.

  F4. road/scan.py (_FILE_USERINFO line 10, dec_outs line 190):
      (a) `_FILE_USERINFO`'s `(?:/|(?<=\\\\)\\\\|\\\\(?!...)){2,}+` greedily consumes both
          backslashes of `\\\\x75` after `file://`, corrupting
          `file://\\\\x75ser@localhost/private/<U>/alice` to 4 slashes (`file://\\\\localhost/...`)
          which fails `_FILE_URI`.
      (b) `_FILE_USERINFO` omits hex-escaped percent `@` (`\\x2540`, `\\u002540`) and 3+ backslash
          `\\\\\\x40`, so encoded userinfo separators (`%2f`, `%5c`, `%20`) decode before `@` in
          Pass 1 and permanently block `_FILE_USERINFO`, bypassing #762 and shown().

  F5. road/scan.py (peek_vis line 75, _is_cont lines 88 & 91):
      (a) `peek_vis` counts leading slashes inside its 14-char limit, truncating multi-slash
          segments after Windows drive (`C:.`) or `/mnt/<d>` prefixes, and `_is_cont` line 91
          rejects `//` for `g == "uh"`, splitting `/mnt/c` from `//users/alice` or
          `//////////users/alice`.
      (b) `_is_cont` line 88 omits single-leading-slash NT/Device/GLOBALROOT/UNC paths
          (`/GLOBALROOT/Device/...`, `/Device/...`, `/UNC/...`), splitting lowercase user-root
          segments from `/alice` while `sep=False` fuses the preceding token onto the NT path.

  F6. road/scan.py (_dk_push line 154, key_tail lines 112-120):
      When decoded buffer length exceeds 384 bytes in `_dk_push()` with a decoy `sk-proj-`
      followed by an unclosed encoded string introducer (`%1\\u200bb]0;`, `%1\\u200bb_`,
      `%1\\u200bbP`) and a real Anthropic or OpenAI exact-length key with a split escape +
      trailing `\\x1b[0mnext`, line 154 returns `raw[s0:op]` — truncating and discarding the
      real key after `op` so `key_tail()` returns False, gluing `next` onto the key and
      defeating `(?![A-Za-z0-9_-])` across scan_text(), scan_change(), shown(), and decide.py.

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
_SHA40 = "f" * 40


def _oai(kind="proj", left=74, right=74):
    return f"sk-{kind}-{'a' * left}{_OAI_MID}{'b' * right}"


def _ant_api(kind="api03", body=93, tail="AA"):
    return f"{_ANT}{kind}-{'c' * body}{tail}"


class Attack3850R10Scan(unittest.TestCase):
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

    def test_f1_multi_kind_dos_and_cross_pass_pruning_bypasses(self):
        # (a) 5-kind view explosion + lru_cache thrashing DoS on benign 2.4 KB line
        raw5 = (
            f"{_ESC}]0;a{_ESC}[0m\x07{_ESC}]0;b{_ESC}[31mc\x07 "
            f"{_ESC}Pa{_ESC}[0m{_ESC}{_BS}{_ESC}Pb{_ESC}[31mc{_ESC}{_BS} "
            f"{_ESC}Xa{_ESC}[0m{_ESC}{_BS}{_ESC}Xb{_ESC}[31mc{_ESC}{_BS} "
            f"{_ESC}^a{_ESC}[0m{_ESC}{_BS}{_ESC}^b{_ESC}[31mc{_ESC}{_BS} "
            f"{_ESC}_a{_ESC}[0m{_ESC}{_BS}{_ESC}_b{_ESC}[31mc{_ESC}{_BS} "
            f"{_CSI8}3{_CSI8}1mmX {_CSI8}Y a\u200b/b "
        )
        r1_5 = (
            f"%1b]0;a%1b[0m%07%1b]0;b%1b[31mc%07 "
            f"%1bPa%1b[0m%1b{_BS}%1bPb%1b[31mc%1b{_BS} "
            f"%1bXa%1b[0m%1b{_BS}%1bXb%1b[31mc%1b{_BS} "
            f"%1b^a%1b[0m%1b{_BS}%1b^b%1b[31mc%1b{_BS} "
            f"%1b_a%1b[0m%1b{_BS}%1b_b%1b[31mc%1b{_BS} "
            f"%c2%9b3%c2%9b1mmX %c2%9bY a%e2%80%8b/b "
        )
        r2_5 = (
            f"%251b]0;a%251b[0m%2507%251b]0;b%251b[31mc%2507 "
            f"%251bPa%251b[0m%251b{_BS}%251bPb%251b[31mc%251b{_BS} "
            f"%251bXa%251b[0m%251b{_BS}%251bXb%251b[31mc%251b{_BS} "
            f"%251b^a%251b[0m%251b{_BS}%251b^b%251b[31mc%251b{_BS} "
            f"%251b_a%251b[0m%251b{_BS}%251b_b%251b[31mc%251b{_BS} "
            f"%25c2%259b3%25c2%259b1mmX %25c2%259bY a%25e2%2580%258b/b "
        )
        bs_decoy = (_BS * 6) + "x41 " + (_BS * 4) + "x2541 " + _BS + "/ " + _BS + "n/ "
        payload = raw5 + r1_5 + r2_5 + bs_decoy + "Volumes " + (f"p/{_U}/a " * 180)

        scan._strip_ansi.cache_clear()
        scan._match_chunk.cache_clear()
        t0 = time.process_time()
        findings = scan.scan_text("dos.txt", payload)
        dt_scan = time.process_time() - t0
        with self.subTest("f1a_scan_dos"):
            self.assertEqual(findings, [])
            self.assertLess(
                dt_scan,
                0.15,
                f"scan_text on {len(payload)}-byte 5-kind line took {dt_scan:.4f}s CPU (view-explosion DoS)",
            )

        scan._strip_ansi.cache_clear()
        scan._match_chunk.cache_clear()
        t1 = time.process_time()
        redacted = scan.shown(payload)
        dt_shown = time.process_time() - t1
        with self.subTest("f1a_shown_dos"):
            self.assertNotIn("[redacted", redacted)
            self.assertLess(
                dt_shown,
                0.15,
                f"shown() on {len(payload)}-byte 5-kind line took {dt_shown:.4f}s CPU (view-explosion DoS)",
            )

        # Positive control: real secret after the heavy 5-kind decoys is still caught.
        secret_key = f"{_AK[:2]}{_BS2}x2549A{_TAIL16}"
        self.assertEqual(scan.scan_text("dos.txt", f"{payload} {secret_key}"), ["key shape at dos.txt:1"])

        # (b) Cross-pass mode-pruning bypasses (pure-ASCII tag[3]=True, line 206 unstripped _dec,
        #     line 215 bare_csi+skip_strs=False, and Pass-0 sep=False -> Pass-1 sep=True)
        key_bypasses = [
            f"%251b]0;{_AK[:2]}%1b[31mIA{_TAIL16}%2507",
            f"%251b]0;{_AK[:2]}%1b[31%1b[0mIA{_TAIL16}%2507",
            f"%1b]0;{_AK[:2]}{_ESC}[31{_ESC}[0mI%25e2%2580%258bA{_TAIL16}%07",
            f"{_ESC}[31m%251b]0;{_AK[:2]}%1b[31mI%25c2%259bmA{_TAIL16}%2507",
        ]
        for sample in key_bypasses:
            with self.subTest(key_bypass=repr(sample[:52])):
                self.assertEqual(scan.scan_text("cross.log", sample), ["key shape at cross.log:1"], repr(sample))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample))

        home_bypasses = [
            f"%251b]0;/U%1b[31m{_SERS}/alice%2507",
            f"%1b]0;{_ESC}[31{_ESC}[0m{_BS2}{_BS2}server/{_U_LOW}/%2561lice%07",
            f"{_ESC}[31m{_BS2}{_BS2}server/%1b[31%1b[0m{_U_LOW}/%2561lice",
            f"prefix%1b[31mfile://u\u200ba|p@localhost/private/{_U}/alice",
            f"prefix%1b[31m//s\u200be:r/{_U}/alice",
        ]
        for sample in home_bypasses:
            with self.subTest(home_bypass=repr(sample[:52])):
                self.assertTrue(scan.has_home_path(sample), repr(sample))
                got = scan.scan_text("cross.log", sample)
                self.assertEqual(len(got), 1, got)
                self.assertIn("home-directory path at cross.log:1", got[0])
                self.assertNotIn("alice", " ".join(got))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", repr(sample))

        self._assert_decide_redacts(key_bypasses[0], _TAIL16, "[redacted]")
        self._assert_decide_redacts(home_bypasses[0], "alice", "[redacted home-directory path]")

    def test_f2_vt500_closed_osc_plus_csi_restart_and_esc_slash_bypasses(self):
        key_payloads = [
            # (a) Closed OSC/APC containing CSI + VT500 CSI restart (len(ks)==1 & 3-kind !k)
            f"{_AK[:2]}{_ESC}]0;d{_ESC}[31mb\x07I{_ESC}[31{_ESC}[0mA{_TAIL16}",
            f"{_AK[:2]}{_ESC}_d{_ESC}[31mb{_ESC}{_BS}I{_ESC}[31{_ESC}[0mA{_TAIL16}",
            f"{_AK[:2]}{_ESC}]0;d{_ESC}[31mb\x07I{_CSI8}31{_CSI8}0mA{_TAIL16}",
            f"{_ESC}_u{_ESC}[0m{_AK[:2]}{_ESC}{_BS}{_ESC}]0;d{_ESC}[31mb\x07{_ESC}Pd{_ESC}[31mb{_ESC}{_BS}I{_ESC}[31{_ESC}[0mA{_TAIL16}",
            f"{_ANT}ap{_ESC}]0;d{_ESC}[31mb\x07i03-" + ("c" * 40) + f"{_ESC}[31{_ESC}[0m" + ("c" * 53) + "AA",
            f"sk-pr{_ESC}]0;d{_ESC}[31mb\x07oj-" + ("a" * 74) + _OAI_MID + ("b" * 30) + f"{_ESC}[31{_ESC}[0m" + ("b" * 44),
        ]
        for sample in key_payloads:
            with self.subTest(key_sample=repr(sample[:48])):
                self.assertEqual(scan.scan_text("term.log", sample), ["key shape at term.log:1"], repr(sample))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample))

        home_payloads = [
            f"/U{_ESC}]0;d{_ESC}[31mb\x07s{_ESC}[31{_ESC}[0mers/alice",
            f"{_ESC}_u{_ESC}[0m/U{_ESC}{_BS}{_ESC}]0;d{_ESC}[31mb\x07{_ESC}Pd{_ESC}[31mb{_ESC}{_BS}s{_ESC}[31{_ESC}[0mers/alice",
            # (b) step_ctrl ESC / <char> eats non-USVPMC Windows drive letter or UNC/WSL backslash
            f"{_ESC}/D:/u\u200b{_SERS}/alice",
            f"file:{_ESC}/E:/u\u200b{_SERS}/alice",
            f"{_ESC}/{_BS2}server/u\u200b{_SERS}/alice",
            f"{_ESC}/{_BS2}wsl.localhost/Ubuntu/H\u200bOME/alice",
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
        self._assert_decide_redacts(home_payloads[2], "alice", "[redacted home-directory path]")

        # Negative & O(N) controls
        self.assertEqual(scan.scan_text("term.log", f"hi{_ESC}]0;d{_ESC}[31mb\x07ok{_ESC}[31{_ESC}[0mend"), [])
        stress = (f"{_ESC}]0;d{_ESC}[31mb\x07{_ESC}[31{_ESC}[0m" * 1000) + " " + _U_LOW
        t0 = time.process_time()
        self.assertEqual(scan.scan_text("stress.txt", stress), [])
        self.assertLess(time.process_time() - t0, 0.12)

    def test_f3_url_skip_one_letter_win_drive_bypass_and_git_diff_url_false_positives(self):
        # (a) Plain Windows doubled-slash drive paths swallowed as 1-letter URL schemes
        win_doubled = [
            f"C://{_U}/alice",
            f"C://{_U_LOW}/alice",
            f"D://{_U}/alice/project",
            f"c://{_U_LOW}/alice/work",
            f"prefix\u200bC:\u200b//////////{_U_LOW}/alice",
        ]
        for sample in win_doubled:
            with self.subTest(win_doubled=repr(sample)):
                self.assertTrue(scan.has_home_path(sample), f"bypassed has_home_path: {sample!r}")
                got = scan.scan_text("win.txt", sample)
                self.assertEqual(len(got), 1, got)
                self.assertIn("home-directory path at win.txt:1", got[0])
                self.assertNotIn("alice", " ".join(got))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", repr(sample))

        self._assert_decide_redacts(win_doubled[0], "alice", "[redacted home-directory path]")

        # (b) Benign unified git diff lines, colored git diff lines, and prefixed colored HTTP(S) URLs
        benign_urls = [
            f"+https://example.com/{_U}/alice",
            f"-https://example.com/{_U}/alice",
            f"-https://docs.example.com/{_H}/start",
            f"{_ESC}[32m+https://example.com/{_U}/alice{_ESC}[0m",
            f"{_ESC}[32m+{_ESC}[0mhttps://example.com/{_U}/alice",
            f"+{_ESC}[32mhttps://example.com/{_U}/alice{_ESC}[0m",
            f"-{_ESC}[31mhttps://example.com/{_U}/alice{_ESC}[0m",
            f"1.{_ESC}[32mhttps://example.com/{_U}/alice{_ESC}[0m",
            f"1{_ESC}[32mhttps://example.com/{_U}/alice{_ESC}[0m",
            f"url_{_ESC}[32mhttps://example.com/{_U}/alice{_ESC}[0m",
        ]
        for sample in benign_urls:
            with self.subTest(url=repr(sample)):
                self.assertFalse(scan.has_home_path(sample), f"false positive on benign URL: {sample!r}")
                self.assertEqual(scan.scan_text("diff.patch", sample), [], repr(sample))
                self.assertNotIn("[redacted", scan.shown(sample), repr(sample))

        # Positive controls: file://, mixed-slash URLs, /usr/bin://, foo:42://, and a-file:// stay caught.
        for real_home in (
            f"+file:///{_U}/alice",
            f"-file:///{_H}/bob",
            f"{_ESC}[32m+file:///{_U}/alice{_ESC}[0m",
            f"+https://example.com/{_U}/alice{_BS}sub",
            f"/usr/bin://{_U}/alice",
            f"foo:42://{_U}/alice",
            f"a-file://{_U}/alice",
        ):
            with self.subTest(real_home=repr(real_home)):
                self.assertTrue(scan.has_home_path(real_home), repr(real_home))
                self.assertEqual(scan.shown(real_home), "[redacted home-directory path]", repr(real_home))

    def test_f4_file_userinfo_double_bs_hex_and_mixed_encoded_at_bypasses(self):
        samples = [
            f"file://{_BS2}x75ser@localhost/private/{_U}/alice",
            f"file://{_BS2}u0075ser@localhost/private/{_U}/alice",
            f"file://user%2fpass{_BS}x2540localhost/private/{_U}/alice",
            f"file://user%5cpass{_BS}x2540localhost/private/{_U}/alice",
            f"file://user%20pass{_BS}x2540localhost/private/{_U}/alice",
            f"file://user%2fpass{_BS}u002540localhost/private/{_U}/alice",
            f"file://user%2fpass{_BS * 3}x40localhost/private/{_U}/alice",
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
        self._assert_decide_redacts(samples[2], "alice", "[redacted home-directory path]")

        # Negative controls: benign file:// URIs stay clean.
        for benign in (
            f"file://{_BS2}x75ser@localhost/etc/hosts",
            f"file://user%2fpass{_BS}x2540localhost/etc/hosts",
            "file://localhost/etc/mail/alice@example.com",
        ):
            with self.subTest(benign=benign):
                self.assertFalse(scan.has_home_path(benign), benign)
                self.assertEqual(scan.scan_text("uri.txt", benign), [])

    def test_f5_peek_vis_multi_slash_and_single_slash_nt_cont_bypasses(self):
        samples = [
            # (a) peek_vis 14-char slash truncation & _is_cont line 91 rejecting // on g=='uh'
            f"prefix\u200bC:.\u200b//////////{_U_LOW}/alice",
            f"prefix\u200b/mnt/c\u200b//{_U_LOW}/alice",
            f"prefix\u200b/mnt/c\u200b//////////{_U_LOW}/alice",
            # (b) _is_cont line 88 omits single-leading-slash NT/Device/GLOBALROOT/UNC paths
            f"prefix{_ESC}[31m/GLOBALROOT/Device/HarddiskVolume1/{_U_LOW}{_ESC}[31m/alice",
            f"prefix{_ESC}[31m/Device/HarddiskVolume1/{_U_LOW}{_ESC}[31m/alice",
            f"prefix{_ESC}[31m/UNC/server/{_U_LOW}{_ESC}[31m/alice",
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

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "homes.log"
            p.write_text(samples[0] + "\n" + samples[3] + "\n", encoding="utf-8")
            got = scan.scan_change(td, [("A", "homes.log")])
            self.assertEqual(len(got), 2, got)
            self.assertNotIn("alice", " ".join(got))

        # Negative controls: genuine non-home relative/prefixed paths stay clean.
        for benign in (
            f"prefix/{_U}/alice",
            f"prefix/Device/HarddiskVolume1/{_U_LOW}/alice",
            f"prefix/UNC/server/{_U_LOW}/alice",
        ):
            with self.subTest(benign=benign):
                self.assertFalse(scan.has_home_path(benign), benign)
                self.assertEqual(scan.scan_text("paths.txt", benign), [])

    def test_f6_dk_push_truncates_key_after_unclosed_string_introducer(self):
        payloads = [
            "sk-proj-" + ("x" * 280) + "%1\u200bb]0;" + f"{_ANT}api03-" + ("c" * 40) + "\u200b" + ("c" * 53) + f"A%4\u200b1{_ESC}[0mnext%07",
            "sk-proj-" + ("x" * 280) + "%1\u200bb]0;" + "sk-proj-" + ("a" * 74) + _OAI_MID + ("b" * 40) + "\u200b" + ("b" * 33) + f"%6\u200b2{_ESC}[0mnext%07",
            "sk-proj-" + ("x" * 280) + "%1\u200bb_" + f"{_ANT}admin01-" + ("c" * 40) + "\u200b" + ("c" * 53) + f"A%4\u200b1{_ESC}[0mnext%1b{_BS}",
            "sk-proj-" + ("x" * 280) + "%1\u200bbP" + f"{_ANT}api03-" + ("c" * 40) + "\u200b" + ("c" * 53) + f"A%4\u200b1{_ESC}[0mnext%1b{_BS}",
        ]
        for sample in payloads:
            with self.subTest(sample=repr(sample[:52])):
                self.assertEqual(scan.scan_text("keys.log", sample), ["key shape at keys.log:1"], repr(sample[:80]))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample[:80]))

        self._assert_decide_redacts(payloads[0], "cccccccccc", "[redacted]")
        self._assert_decide_redacts(payloads[1], "bbbbbbbbbb", "[redacted]")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "keys.log"
            p.write_text(payloads[0] + "\n" + payloads[2] + "\n", encoding="utf-8")
            got = scan.scan_change(td, [("A", "keys.log")])
            self.assertEqual(got, ["key shape at keys.log:1", "key shape at keys.log:2"])

        # Negative controls: plain oversized lookalikes stay rejected by (?![A-Za-z0-9_-]).
        for benign in (_oai("proj", 74, 75), _ant_api("api03", 93, "AAA")):
            with self.subTest(benign=benign[:24]):
                self.assertIsNone(scan.KEYS.search(benign))
                self.assertEqual(scan.scan_text("keys.log", benign), [])


if __name__ == "__main__":
    unittest.main()
