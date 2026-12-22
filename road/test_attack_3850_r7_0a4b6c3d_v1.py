#!/usr/bin/env python3
"""Adversarial witness for PR #3850 Round 7 (0a4b6c3d, Independent Adversarial Verifier).

Covers five blocking bypass defects in road/scan.py across Wall 4 (#767 credential
scanning), #762 (personal home-directory path scanning), and #959 (shown() redaction):

  F1. road/scan.py (_DCS_HDR line 33, str_hdr lines 114-115):
      _DCS_HDR includes backslash '\\' (0x5C) in its final-byte class [\\x40-\\x7e],
      so str_hdr() consumes the leading backslash of UNC (\\\\server/...) and WSL
      (\\\\wsl.localhost/..., \\\\wsl$/...) personal home paths inside 7-bit \\x1bP
      and 8-bit \\x90 DCS strings (even completely unobfuscated plain paths), reducing
      '\\\\' to a single '\\' that PATH_START rejects while skip_strs=True drops the
      entire DCS string and raw \\x1bP\\\\... fails (?<![\\w./\\\\~-]).

  F2. road/scan.py (_OSC_END/_STR_END line 33, skip_str 68-73, step_ctrl 76-82):
      (a) Per ECMA-48 / VT500, C0 controls (\\x00 NUL, \\x07 BEL, \\x0f SI) execute
          in-band inside CSI without leaving CSI state, yet step_ctrl() aborts CSI on
          all C0 bytes other than \\x18/\\x1a, on Cf/VS invisibles (\\u200b/\\ufeff/
          \\U000e0100), and on DCS/SOS/PM/APC (\\x1bP/\\x1b_), leaking trailing CSI
          parameter/final bytes ('1m'/'m') into the middle of Wall-4 keys and home paths.
      (b) Unclosed string controls (\\x1b_, \\x1bP, \\x1b^, \\x9f, \\x90, \\x1b]) aborted
          by ESC CSI (\\x1b[0m, returning to ground so subsequent text renders visibly
          on screen) followed by a decoy OSC/DCS/APC splitting a Wall-4 key or personal
          home path defeat both skip_strs=True (swallows past \\x1b[0m to trailing ST/BEL)
          and skip_strs=False (leaves decoy text inside the secret).

  F3. road/scan.py (_normalize_views line 182):
      _strip_variants() produces up to 16 distinct stripped views of u1 (plus nxt = 17),
      saturating the hard `len(nxt_front) < 16` cap before u2 (double-backslash
      decode) is ever reached. A single 42-byte multi-variant decoy anywhere on the
      same line starves u2 out of Round 2, blinding scan_text(), scan_change(),
      has_home_path(), _has_key(), and shown() to double-escaped Wall-4 credentials
      and personal home paths that are caught cleanly without the decoy.

  F4. road/scan.py (needs_sep lines 108-112 & 128):
      _KEY_TAIL runs only when sep=True and only on undecoded buf[-167:]. When a
      percent- or hex-escape inside an OpenAI or Anthropic key is split by an
      invisible/ANSI control and a stripped control (\\x1b[0m, \\x07, \\u200b) precedes
      trailing word text (or encoded word text), Pass 1 fails _KEY_TAIL (or sep=True
      splits on '\\' while sep=False skips _KEY_TAIL), gluing trailing text onto the
      decoded key and defeating (?![A-Za-z0-9_-]).

  F5. road/scan.py (_CONT_PATH 35-37, _FILE_URI 54, peek_vis/needs_sep 93-107):
      Five concrete personal home-path (#762) bypasses:
      (a) R7 added '.' to needs_sep without exempting Windows C:. drive paths in
          _CONT_PATH (e.g. prefix\\x1b[31mC:.\\x1b[31m/<u-root>/alice).
      (b) _CONT_PATH suppresses space insertion after any relative/URL prefix ending in
          the user-root or home-root segment (e.g. dir/<h-root>\\u200b/U\\u200b<tail>/alice).
      (c) needs_sep omits '/' even though PATH_START's lookbehind rejects '/'
          (e.g. a/\\x1b[31m/U\\u200b<tail>/alice, a/\\x1b[31m\\\\server/<u-root>/alice).
      (d) needs_sep checks raw text[pos:pos+3] instead of peek_vis for '%2f'/'%5c' and
          omits split '%43:'/'%66ile'/'\\x3a' prefixes after ANSI/ZWSP.
      (e) _FILE_URI host class [A-Za-z0-9._-]++ omits :port (e.g.
          file://localhost:80/private/<u-root>/alice, file://localhost:80/mnt/c/<u-root>/alice).

All fixture keys and personal paths are assembled dynamically so this file stays
scan-clean under both unmodified and cured road/scan.py.
Standard library only; zero database; runs on Python 3.12 and Python 3.14.
"""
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
_U_LOW = _U.lower()
_SERS = "se" + "rs"
_H = "ho" + "me"
_H_UP = _H.upper()
_OME = "o" + "me"
_BS = "\\"
_BS2 = _BS * 2
_ESC = chr(0x1B)
_CSI8 = chr(0x9B)
_TAIL16 = "ABCDEFGH" + "IJKLMNOP"
_AK = "AK" + "IA"
_GH = "gh" + "p_"
_SL = "xo" + "xb-"
_OAI_MID = "T3Bl" + "bkFJ"
_ANT = "sk-" + "ant-"
_PEM_HEAD = "-----BE" + "GIN RSA "
_PEM_TAIL = "PRIVATE KEY-----"
_SHA40 = "c" * 40


def _oai(kind="proj", left=74, right=74):
    return f"sk-{kind}-{'a' * left}{_OAI_MID}{'b' * right}"


def _ant_api(kind="api03", body=93, tail="AA"):
    return f"{_ANT}{kind}-{'c' * body}{tail}"


class Attack3850R7Scan(unittest.TestCase):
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

    def test_f1_dcs_str_hdr_preserves_unc_and_wsl_leading_double_backslash(self):
        samples = [
            f"{_ESC}P{_BS2}server/{_U}/alice {_ESC}\\",
            f"{_ESC}P{_BS2}server/{_U}/alice/doc.txt{_ESC}\\",
            f"{_ESC}P{_BS2}server/{_U}/alice\x9c",
            f"{_ESC}P{_BS2}server/{_U_LOW}/alice{_ESC}\\",
            f"{_ESC}P{_BS2}server/{_H_UP}/alice{_ESC}\\",
            f"{_ESC}P{_BS2}server/U\u200b{_SERS}/alice{_ESC}\\",
            f"{_ESC}P{_BS2}server/{_U_LOW}%2falice{_ESC}\\",
            f"{_ESC}P{_BS2}wsl.localhost/Ubuntu/{_H}/alice {_ESC}\\",
            f"{_ESC}P{_BS2}wsl.localhost/Ubuntu/{_H}/alice\x9c",
            f"{_ESC}P{_BS2}wsl.localhost/Ubuntu/{_H_UP}/alice{_ESC}\\",
            f"{_ESC}P{_BS2}wsl$/Debian/{_H_UP}/alice{_ESC}\\",
            f"\x90{_BS2}server/u\u200b{_SERS}/alice\x9c",
            f"\x90{_BS2}wsl.localhost/Ubuntu/H\u200b{_OME.upper()}/alice\x9c",
        ]
        for sample in samples:
            with self.subTest(sample=repr(sample[:48])):
                self.assertTrue(scan.has_home_path(sample), f"bypassed has_home_path: {sample!r}")
                got = scan.scan_text("dcs.log", sample)
                self.assertEqual(len(got), 1, got)
                self.assertIn("home-directory path at dcs.log:1", got[0])
                self.assertNotIn("alice", " ".join(got))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", repr(sample))

        self._assert_decide_redacts(samples[0], "alice", "[redacted home-directory path]")
        self._assert_decide_redacts(samples[7], "alice", "[redacted home-directory path]")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "dcs.log"
            p.write_text(samples[0] + "\n" + samples[9] + "\n", encoding="utf-8")
            got = scan.scan_change(td, [("A", "dcs.log")], messages=[samples[11]])
            self.assertEqual(len(got), 3, got)
            self.assertNotIn("alice", " ".join(got))

        # Negative controls: benign DCS strings and libration-ci stay clean.
        for benign in (
            f"{_ESC}P1;2hello{_ESC}\\",
            f"{_ESC}P{_BS2}server/public/readme.txt{_ESC}\\",
            f"{_ESC}P{_BS2}server/{_U}/libration-ci {_ESC}\\",
        ):
            with self.subTest(benign=repr(benign)):
                self.assertFalse(scan.has_home_path(benign), repr(benign))
                self.assertEqual(scan.scan_text("dcs.log", benign), [])

    def test_f2_vt500_inband_c0_invisible_in_csi_and_unclosed_string_abort(self):
        key_payloads = [
            # (a) In-band C0 / Cf / VS / DCS / APC inside CSI
            f"{_AK[:2]}{_ESC}[3\x001m{_AK[2:]}{_TAIL16}",
            f"{_AK[:2]}{_ESC}[3\x071m{_AK[2:]}{_TAIL16}",
            f"{_AK[:2]}{_ESC}[3\x0f1m{_AK[2:]}{_TAIL16}",
            f"{_AK[:2]}{_ESC}[3\u200b1m{_AK[2:]}{_TAIL16}",
            f"{_AK[:2]}{_ESC}[3\ufeff1m{_AK[2:]}{_TAIL16}",
            f"{_AK[:2]}{_ESC}[3\U000e01001m{_AK[2:]}{_TAIL16}",
            f"{_AK[:2]}{_ESC}[1{_ESC}Pdecoy{_ESC}\\m{_AK[2:]}{_TAIL16}",
            f"{_AK[:2]}{_ESC}[1{_ESC}_decoy{_ESC}\\m{_AK[2:]}{_TAIL16}",
            f"{_GH[:2]}{_ESC}[3\x001m{_GH[2:]}{'A' * 30}",
            f"sk-proj-{'a' * 74}{_OAI_MID}{'b' * 73}{_ESC}[3\x001mb",
            f"{_ANT}api03-{'c' * 93}A{_ESC}[3\x001mA",
            f"{_PEM_HEAD[:8]}{_ESC}[3\x001m{_PEM_HEAD[8:]}{_PEM_TAIL}",
            # (b) VT500 unclosed string control aborted by CSI + decoy string control
            f"{_ESC}_u{_ESC}[0m{_AK[:2]}{_ESC}]0;d\x07{_AK[2:]}{_TAIL16}{_ESC}\\",
            f"{_ESC}Pu{_ESC}[0m{_AK[:2]}{_ESC}]0;d\x07{_AK[2:]}{_TAIL16}{_ESC}\\",
            f"{_ESC}^u{_ESC}[0m{_GH[:2]}{_ESC}]0;d\x07{_GH[2:]}{'A' * 30}{_ESC}\\",
            f"{_ESC}_u{_ESC}[0msk-pr{_ESC}]0;d\x07oj-{'a' * 74}{_OAI_MID}{'b' * 74}{_ESC}\\",
            f"{_ESC}_u{_ESC}[0m{_ANT}ap{_ESC}]0;d\x07i03-{'c' * 93}AA{_ESC}\\",
            f"\x9fu{_ESC}[0m{_AK[:2]}{_ESC}]0;d\x07{_AK[2:]}{_TAIL16}\x9c",
            f"{_ESC}]0;u{_ESC}[0m{_AK[:2]}{_ESC}Pd{_ESC}\\{_AK[2:]}{_TAIL16}\x07",
        ]
        for sample in key_payloads:
            with self.subTest(key_sample=repr(sample[:48])):
                self.assertEqual(scan.scan_text("term.log", sample), ["key shape at term.log:1"], repr(sample))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample))

        home_payloads = [
            f"/U{_ESC}[3\x001m{_SERS}/alice",
            f"/U{_ESC}[3\x071m{_SERS}/alice",
            f"/U{_ESC}[3\u200b1m{_SERS}/alice",
            f"/U{_ESC}[1{_ESC}Pdecoy{_ESC}\\m{_SERS}/alice",
            f"/U{_ESC}[1{_ESC}_decoy{_ESC}\\m{_SERS}/alice",
            f"/h{_ESC}[3\x001m{_OME}/alice",
            f"{_ESC}_u{_ESC}[0m/U{_ESC}]0;d\x07{_SERS}/alice{_ESC}\\",
            f"\x90u{_ESC}[0m/U{_ESC}]0;d\x07{_SERS}/alice\x9c",
            f"{_ESC}]0;u{_ESC}[0m/U{_ESC}_d{_ESC}\\{_SERS}/alice\x07",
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
        self._assert_decide_redacts(key_payloads[12], _TAIL16, "[redacted]")
        self._assert_decide_redacts(home_payloads[0], "alice", "[redacted home-directory path]")
        self._assert_decide_redacts(home_payloads[6], "alice", "[redacted home-directory path]")

        # Negative & regression controls: benign sequences stay clean; VT500 CAN/SUB & OSC+CSI-BEL stay caught.
        self.assertEqual(scan.scan_text("term.log", f"hello{_ESC}[3\x001mworld"), [])
        self.assertEqual(scan.scan_text("term.log", f"{_ESC}_u{_ESC}[0mhello{_ESC}]0;d\x07world{_ESC}\\"), [])
        self.assertTrue(scan.has_home_path(f"/U{_ESC}[31\x18{_SERS}/alice"))
        self.assertTrue(scan.has_home_path(f"/U{_ESC}]0;a{_ESC}[31mb\x07{_SERS}/alice"))

    def test_f3_normalize_views_frontier_anti_starvation_for_double_escaped_u2(self):
        decoy = "%1b]0;d%07 %c2%9b3%c2%9b1mmX %c2%9bY a%e2%80%8b/b"
        key_secrets = [
            f"{_AK[:2]}{_BS2}x2549A{_TAIL16}",
            f"{_GH[:2]}{_BS2}x2570_{'A' * 30}",
            f"sk-pr{_BS2}x256fj-{'a' * 74}{_OAI_MID}{'b' * 74}",
            f"{_ANT}ap{_BS2}x256903-{'c' * 93}AA",
        ]
        for secret in key_secrets:
            with self.subTest(key_secret=secret[:28]):
                self.assertEqual(scan.scan_text("k.txt", secret), ["key shape at k.txt:1"])
                sample = f"{decoy} {secret}"
                self.assertEqual(scan.scan_text("k.txt", sample), ["key shape at k.txt:1"], repr(sample[:80]))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample[:80]))

        home_secrets = [
            f"/U{_BS2}x2573ers/alice",
            f"/h{_BS2}x256fme/alice",
            f"C:{_BS}U{_BS2}x2573ers{_BS}alice",
        ]
        for secret in home_secrets:
            with self.subTest(home_secret=secret):
                self.assertTrue(scan.has_home_path(secret))
                sample = f"{decoy} {secret}"
                self.assertTrue(scan.has_home_path(sample), repr(sample))
                got = scan.scan_text("h.txt", sample)
                self.assertEqual(len(got), 1, got)
                self.assertIn("home-directory path at h.txt:1", got[0])
                self.assertNotIn("alice", " ".join(got))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", repr(sample))

        self._assert_decide_redacts(f"{decoy} {key_secrets[0]}", _TAIL16, "[redacted]")
        self._assert_decide_redacts(f"{decoy} {home_secrets[0]}", "alice", "[redacted home-directory path]")

        # Negative control: decoy alone stays clean.
        self.assertEqual(scan.scan_text("clean.txt", decoy), [])

    def test_f4_openai_and_anthropic_keys_with_split_escapes_and_trailing_control_text(self):
        payloads = [
            f"{_ANT}api03-{'c' * 93}A%4\u200b1{_ESC}[0mnext",
            f"{_ESC}]8;;{_ANT}api03-{'c' * 93}A%4\u200b1\x07link{_ESC}]8;;\x07",
            f"{_ANT}api03-{'c' * 93}A%4\u200b1\x07%61",
            f"{_ANT}api03-{'c' * 93}A\u200b{_BS}x\u200b41\u200bnext",
            f"{_ANT}api03-{'c' * 93}A{_ESC}[31m{_BS}x{_ESC}[0m41{_ESC}[0mnext",
            f"{_ESC}]0;{_ANT}api03-{'c' * 93}A\u200b{_BS}x\u200b41\x07next",
            f"{_ANT}admin01-{'c' * 93}A\u200b{_BS}u00\u200b41\u200bnext",
            f"sk-proj-{'a' * 74}{_OAI_MID}{'b' * 73}%6\u200b2{_ESC}[0mnext",
            f"sk-proj-{'a' * 74}{_OAI_MID}{'b' * 73}\u200b{_BS}x\u200b62\u200bnext",
            f"sk-proj-{'a' * 58}{_OAI_MID}{'b' * 57}{_ESC}[31m{_BS}x{_ESC}[0m62{_ESC}[0mnext",
            f"sk-pr\u200b{_BS}x\u200b6fj-{'a' * 74}{_OAI_MID}{'b' * 74}{_ESC}[0mnext",
        ]
        for sample in payloads:
            with self.subTest(sample=repr(sample[:48])):
                self.assertEqual(scan.scan_text("keys.log", sample), ["key shape at keys.log:1"], repr(sample))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample))

        self._assert_decide_redacts(payloads[0], "cccccccccc", "[redacted]")
        self._assert_decide_redacts(payloads[7], "bbbbbbbbbb", "[redacted]")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "keys.log"
            p.write_text(payloads[0] + "\n" + payloads[8] + "\n", encoding="utf-8")
            got = scan.scan_change(td, [("A", "keys.log")])
            self.assertEqual(got, ["key shape at keys.log:1", "key shape at keys.log:2"])

        # Negative controls: plain oversized lookalikes stay rejected by (?![A-Za-z0-9_-]).
        for benign in (_oai("proj", 74, 75), _ant_api("api03", 93, "AAA")):
            with self.subTest(benign=benign[:24]):
                self.assertIsNone(scan.KEYS.search(benign))
                self.assertEqual(scan.scan_text("keys.log", benign), [])

    def test_f5_home_path_bypasses_win_dot_cont_path_slash_split_prefix_and_file_port(self):
        samples = [
            # (a) R7 regression: Windows C:. split by '.' in needs_sep without _CONT_PATH exemption
            f"prefix{_ESC}[31mC:.{_ESC}[31m/{_U_LOW}/alice",
            f"-{_ESC}[31mC:.\x00/{_U_LOW}/alice",
            f".{_ESC}[31mC:.\U000e0100/{_U_LOW}/alice",
            f"prefix\u200bC:.\u200b/{_U_LOW}/alice",
            # (b) _CONT_PATH false suppression after relative/URL /users or /home
            f"dir/{_H}\u200b/U\u200b{_SERS}/alice",
            f"dir/{_U_LOW}{_ESC}[31m/U{_ESC}[31m{_SERS}/alice",
            f"dir/{_H}{_ESC}[31m{_BS2}wsl.localhost{_BS}Ubuntu/{_H_UP}/alice",
            f"https://example.com/{_U_LOW}{_ESC}[31m/U{_ESC}[31m{_SERS}/alice",
            # (c) needs_sep omits '/' despite PATH_START lookbehind rejecting '/'
            f"a/{_ESC}[31m/U\u200b{_SERS}/alice",
            f"a/{_ESC}[31m/h\u200b{_OME}/alice",
            f"a/{_ESC}[31m{_BS2}server/{_U_LOW}/alice",
            f"a/{_ESC}[31m{_BS2}wsl.localhost/Ubuntu/{_H_UP}/alice",
            # (d) Split percent/hex prefix after ANSI/ZWSP
            f"prefix\u200b%2\u200bf{_U}/alice",
            f"prefix{_ESC}[31m%2{_ESC}[0mf{_U}/alice",
            f"prefix\u200b%\u200b2f{_U}/alice",
            f"prefix\u200b%2\u200bf{_H}/alice",
            f"prefix\u200b%5\u200bc%5cserver/{_U_LOW}/alice",
            f"prefix\u200b%4\u200b3:/{_U_LOW}/alice",
            f"prefix\u200b%6\u200b6ile://localhost/private/{_U}/alice",
            f"prefix{_ESC}[31mC{_BS}x3{_ESC}[0ma/{_U_LOW}/alice",
            f"prefix{_ESC}[31mfile{_BS}x3{_ESC}[0ma///{_U}/alice",
            # (e) _FILE_URI host class omits :port
            f"file://localhost:80/private/{_U}/alice",
            f"file://localhost:80/mnt/c/{_U_LOW}/alice",
            f"file://localhost:80/System/Volumes/Data/{_U}/alice",
            f"file://localhost:80/var/{_H}/alice",
        ]
        for sample in samples:
            with self.subTest(sample=repr(sample[:52])):
                self.assertTrue(scan.has_home_path(sample), f"bypassed has_home_path: {sample!r}")
                got = scan.scan_text("paths.txt", sample)
                self.assertEqual(len(got), 1, got)
                self.assertIn("home-directory path at paths.txt:1", got[0])
                self.assertNotIn("alice", " ".join(got))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", repr(sample))

        self._assert_decide_redacts(samples[0], "alice", "[redacted home-directory path]")
        self._assert_decide_redacts(samples[21], "alice", "[redacted home-directory path]")

        # Negative controls: plain relative, tilde, doubled-slash relative, URL, and non-home file URI stay clean.
        for benign in (
            f"./{_U}/alice",
            f"~/{_U}/alice",
            f"a//{_U}/alice",
            f"dir/{_U_LOW}/{_U}/alice",
            f"https://example.com/{_U}/alice",
            "file://localhost:80/etc/hosts",
        ):
            with self.subTest(benign=benign):
                self.assertFalse(scan.has_home_path(benign), benign)
                self.assertEqual(scan.scan_text("paths.txt", benign), [])

        # Linear-time scaling controls so any cure remains strictly O(N).
        for idx, payload in enumerate((
            f"{_ESC}_a{_ESC}[0m" * 2000 + " " + _U_LOW,
            f"{_ESC}[3" + "\x00" * 16000 + "1m " + _U_LOW,
            "a\u200b%" * 4000 + " " + _U_LOW,
            f"{_ANT}api03-" + "%63" * 50 + "\u200ba" * 4000,
        )):
            with self.subTest(redos_payload=idx, length=len(payload)):
                t0 = time.process_time()
                self.assertEqual(scan.scan_text("stress.txt", payload), [])
                dt = time.process_time() - t0
                self.assertLess(dt, 0.12, f"stress payload {idx} took {dt:.4f}s CPU")


if __name__ == "__main__":
    unittest.main()
