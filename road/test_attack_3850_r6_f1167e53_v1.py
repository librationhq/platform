#!/usr/bin/env python3
"""Adversarial witness for PR #3850 Round 6 (f1167e53, Independent Reviewer V1).

Covers four blocking bypass defects in road/scan.py across Wall 4 (#767 credential
scanning), #762 (personal home-directory path scanning), and #959 (shown() redaction):

  F1. road/scan.py (_strip_variants line 146 vs _needs_sep lines 73-75):
      _strip_variants() gates sep=False on ("/" in text or "\\" in text or "%" in text
      or ":" in text), omitting "|", even though _needs_sep() injects a space whenever
      a stripped invisible/control immediately precedes <alpha>| (v[1] in ":|"). Any
      Wall-4 credential (AWS AKIA, GitHub, Slack, legacy sk-, Google AIza, OpenAI,
      Anthropic) with an invisible/CSI separator before its final letter and followed
      by "|" (or fullwidth U+FF5C normalized to "|" by _clean(), e.g. Markdown table
      cells or pipe-delimited logs) is split by sep=True while sep=False never runs,
      bypassing scan_text(), scan_change(), _has_key(), and shown() (and road/decide.py).

  F2. road/scan.py (_strip_variants lines 151-152):
      When a terminal string control introducer (_STR_INTRO: OSC/DCS/SOS/PM/APC or C1
      8-bit equivalents) is present, skip_strs=False gates (False, False, False) on
      `e` ("\\x1b[" in text) instead of `(e or c1)` and gates (False, True, False) on
      `(e and c1)` instead of `c1`. Wrapping any Wall-4 key or personal home path inside
      an OSC/DCS/APC string control with an 8-bit CSI VT500 restart (\\x9b31\\x9b0m or
      \\x9b31\\x9bm) and no 7-bit \\x1b[ causes skip_strs=True to drop the string while
      skip_strs=False only executes nested=True (consuming the following payload byte),
      bypassing scan_text(), scan_change(), has_home_path(), _has_key(), and shown().

  F3. road/scan.py (KEYS lines 21-22, _strip_ansi lines 111-126, _normalize_views 178):
      OpenAI and Anthropic credential patterns require a trailing negative lookahead
      (?![A-Za-z0-9_-]). In _normalize_views(), whenever _NEED_STRIP matches a decoded
      string, only stripped variants are emitted; in _strip_ansi(), stripped terminal
      string terminators (\\x07, \\x9c, \\x1b\\\\), ANSI resets (\\x1b[0m), NUL (\\x00),
      and ZWSP (\\u200b) glue immediately following word text onto the end of a completed
      OpenAI or Anthropic key (e.g. OSC-8 hyperlinks with link text or syntax-highlighted
      terminal output), defeating (?![A-Za-z0-9_-]) and bypassing Wall-4 scanning and
      shown() redaction.

  F4. road/scan.py (_normalize_views 176, _needs_sep 71, _peek_vis 58-68, str_hdr 89-94,
      _BOUNDARY_ESC 29, _CONT_PATH 34-36):
      Four concrete personal home-path (#762) bypasses:
      (a) _normalize_views() unconditionally applies .replace("\\\\\\\\", "\\\\") before
          scanning decoded text, destroying the leading \\\\\\\\ of UNC and WSL paths
          whenever any percent/hex/unicode escape is present.
      (b) _needs_sep() only checks out[-1].isalnum() or out[-1] == "_", omitting "-",
          ".", and "~" (all rejected by PATH_START's lookbehinds), so a single ANSI/Cf
          separator after "-", ".", or "~" fuses onto POSIX/Windows home prefixes.
      (c) _peek_vis() fails to skip Variation Selectors (U+FE0F/U+180B/U+E0100), 8-bit
          CSI, ISO-2022, OSC decoys, and >40-char invisible runs, suppressing the space
          before file: and Windows drive prefixes.
      (d) str_hdr() fails to skip 0-param/intermediate/trailing-semicolon DCS headers
          (e.g. \\x1bPq, \\x1bP$q, \\x1bP1;2;q, \\x90q); _BOUNDARY_ESC omits "|" in
          [A-Za-z][:|]; _CONT_PATH omits JSON-escaped \\\\/ in compound mount paths.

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
_ME = "m" + "e"
_BS = "\\"
_BS2 = _BS * 2
_ESC = chr(0x1B)
_CSI8 = chr(0x9B)
_TAIL15 = "ABCDEFGH" + "IJKLMNO"
_TAIL16 = _TAIL15 + "P"
_AK = "AK" + "IA"
_GH = "gh" + "p_"
_SL = "xo" + "xb-"
_AI = "AI" + "za"
_SK = "s" + "k-"
_OAI_MID = "T3Bl" + "bkFJ"
_ANT = "sk-" + "ant-"
_SHA40 = "b" * 40


def _oai(kind="proj", left=74, right=74):
    return f"sk-{kind}-{'a' * left}{_OAI_MID}{'b' * right}"


def _ant_api(kind="api03", body=93, tail="AA"):
    return f"{_ANT}{kind}-{'c' * body}{tail}"


class Attack3850R6Scan(unittest.TestCase):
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

    def test_f1_pipe_delimited_obfuscated_keys_are_caught_and_redacted(self):
        payloads = [
            f"{_AK}{_TAIL15}\u200bP|",
            f"{_AK}{_TAIL15}{_ESC}[31mP|",
            f"{_AK}{_TAIL15}\u200bP\uff5c",
            f"| {_AK}{_TAIL15}\u200bP|",
            f"{_AK}{_TAIL15}{_CSI8}31mP|",
            f"{_AK}{_TAIL15}{_ESC}[0mP|col2",
            f"{_GH}{'A' * 29}\u200bA|",
            f"{_SL}12345" + "6789\u200ba|",
            f"{_SK}{'a' * 31}\u200ba|",
            f"{_AI}{'B' * 34}\u200bB|",
            f"sk-proj-{'a' * 74}{_OAI_MID}{'b' * 73}\u200bb|",
            f"{_ANT}api03-{'c' * 93}A\u200bA|",
            f"{_ANT}oat01-{'d' * 66}\u200bd|",
        ]
        for sample in payloads:
            with self.subTest(sample=repr(sample[:40])):
                self.assertEqual(scan.scan_text("table.md", sample), ["key shape at table.md:1"], repr(sample))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample))

        self._assert_decide_redacts(payloads[0], _TAIL15, "[redacted]")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "pipe.md"
            p.write_text(payloads[0] + "\n", encoding="utf-8")
            got = scan.scan_change(td, [("A", "pipe.md")], messages=[payloads[1]])
            self.assertEqual(got, ["key shape at pipe.md:1", "key shape at commit message 1:1"])
            self.assertNotIn(_TAIL15, " ".join(got))

        # Negative control: ordinary pipe-delimited Markdown row stays clean.
        self.assertEqual(scan.scan_text("table.md", "| token_name | status |"), [])

    def test_f2_terminal_string_controls_with_8bit_csi_restart_are_caught(self):
        key_payloads = [
            f"{_ESC}]0;{_AK[:2]}{_CSI8}31{_CSI8}0m{_AK[2:]}{_TAIL16}\x07",
            f"{_ESC}]0;{_AK[:2]}{_CSI8}31{_CSI8}m{_AK[2:]}{_TAIL16}\x07",
            f"{_ESC}]0;{_AK[:2]}{_CSI8}31{_CSI8}0m{_CSI8}{_AK[2:]}{_TAIL16}\x07",
            f"{_ESC}]8;;{_AK[:2]}{_CSI8}31{_CSI8}0m{_AK[2:]}{_TAIL16}\x07link",
            f"{_ESC}]0;{_GH[:2]}{_CSI8}31{_CSI8}0m{_GH[2:]}{'A' * 30}\x07",
            f"{_ESC}]0;{_ANT}ap{_CSI8}31{_CSI8}0mi03-{'c' * 93}AA\x07",
            f"{_ESC}]0;sk-pr{_CSI8}31{_CSI8}0moj-{'a' * 74}{_OAI_MID}{'b' * 74}\x07",
            f"{_ESC}P{_AK[:2]}{_CSI8}31{_CSI8}0m{_AK[2:]}{_TAIL16}{_ESC}\\",
            f"{_ESC}_{_AK[:2]}{_CSI8}31{_CSI8}0m{_AK[2:]}{_TAIL16}{_ESC}\\",
            f"\x9d0;{_AK[:2]}{_CSI8}31{_CSI8}0m{_AK[2:]}{_TAIL16}\x07",
            f"\x90{_AK[:2]}{_CSI8}31{_CSI8}0m{_AK[2:]}{_TAIL16}\x9c",
        ]
        for sample in key_payloads:
            with self.subTest(key_sample=repr(sample[:44])):
                self.assertEqual(scan.scan_text("term.log", sample), ["key shape at term.log:1"], repr(sample))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample))

        home_payloads = [
            f"{_ESC}]0;/U{_CSI8}31{_CSI8}0m{_SERS}/alice\x07",
            f"{_ESC}]0;/U{_CSI8}31{_CSI8}m{_SERS}/alice\x07",
            f"{_ESC}]0;/U{_CSI8}31{_CSI8}0ms{_CSI8}ers/alice\x07",
            f"{_ESC}]8;;file:///U{_CSI8}31{_CSI8}0m{_SERS}/alice\x07link",
            f"\x9d0;/h{_CSI8}31{_CSI8}0m{_OME}/alice\x9c",
            f"{_ESC}P/U{_CSI8}31{_CSI8}0m{_SERS}/alice{_ESC}\\",
        ]
        for sample in home_payloads:
            with self.subTest(home_sample=repr(sample[:44])):
                self.assertTrue(scan.has_home_path(sample), repr(sample))
                got = scan.scan_text("term.log", sample)
                self.assertEqual(len(got), 1, got)
                self.assertIn("home-directory path at term.log:1", got[0])
                self.assertNotIn("alice", " ".join(got))
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", repr(sample))

        self._assert_decide_redacts(key_payloads[0], _TAIL16, "[redacted]")
        self._assert_decide_redacts(home_payloads[0], "alice", "[redacted home-directory path]")

        # Negative control: benign OSC title with 8-bit CSI stays clean.
        self.assertEqual(scan.scan_text("term.log", f"{_ESC}]0;hello{_CSI8}31{_CSI8}0mworld\x07"), [])

    def test_f3_openai_and_anthropic_keys_followed_by_stripped_control_and_text_are_caught(self):
        payloads = [
            f"{_ESC}]8;;{_ANT}api03-{'c' * 93}%41%41\x07link{_ESC}]8;;\x07",
            f"{_ESC}]0;{_ANT}api03-{'c' * 93}%41%41\x07ok",
            f"{_ESC}]0;{_ANT}\u200bapi03-{'c' * 93}AA\x07prompt",
            f"{_ESC}]0;sk-pr%6fj-{'a' * 74}{_OAI_MID}{'b' * 74}\x07prompt",
            f"{_ESC}]0;sk-pr\u200boj-{'a' * 58}{_OAI_MID}{'b' * 58}\x07prompt",
            f"{_ESC}[32m{_ANT}{_ESC}[33mapi03-{'c' * 93}AA{_ESC}[0mnext",
            f"{_ESC}[32msk-pr{_ESC}[33moj-{'a' * 74}{_OAI_MID}{'b' * 74}{_ESC}[0mnext",
            f"{_ANT}api03-{'c' * 93}%41%41{_ESC}[0mnext",
            f"{_ANT}\u200bapi03-{'c' * 93}AA\u200bnext",
            f"{_ESC}P{_ANT}admin01-{'c' * 93}%41%41{_ESC}\\next",
            f"{_ANT}api03-{'c' * 93}%41A\x00next",
            f"sk-svc\u200bacct-{'a' * 58}{_OAI_MID}{'b' * 58}{_ESC}[0mdone",
        ]
        for sample in payloads:
            with self.subTest(sample=repr(sample[:48])):
                self.assertEqual(scan.scan_text("keys.log", sample), ["key shape at keys.log:1"], repr(sample))
                self.assertEqual(scan.shown(sample), "[redacted]", repr(sample))

        self._assert_decide_redacts(payloads[0], "cccccccccc", "[redacted]")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "term_keys.log"
            p.write_text(payloads[5] + "\n" + payloads[6] + "\n", encoding="utf-8")
            got = scan.scan_change(td, [("A", "term_keys.log")])
            self.assertEqual(got, ["key shape at term_keys.log:1", "key shape at term_keys.log:2"])

        # Negative controls: plain oversized lookalikes must stay rejected by trailing lookahead.
        for benign in (_oai("proj", 74, 75), _ant_api("api03", 93, "AAA")):
            with self.subTest(benign=benign[:24]):
                self.assertIsNone(scan.KEYS.search(benign))
                self.assertEqual(scan.scan_text("keys.log", benign), [])

    def test_f4_home_path_bypasses_unc_wsl_collapse_needs_sep_peek_vis_dcs_and_boundary_esc(self):
        samples = [
            # (a) UNC / WSL leading \\ destroyed by unconditional .replace("\\\\", "\\")
            f"{_BS2}server{_BS}{_U}/%61lice",
            f"{_BS2}server{_BS}{_U_LOW}/%61lice",
            f"{_BS2}server{_BS}{_H}/%61lice",
            f"{_BS2}server/{_U_LOW}/%61lice",
            f"{_BS2}server{_BS}%55{_SERS}/alice",
            f"{_BS2}server{_BS}U{_BS}u200b{_SERS}/alice",
            f"{_BS2}wsl.localhost{_BS}Ubuntu{_BS}{_H}/%61lice",
            f"{_BS2}wsl${_BS}Debian{_BS}{_H}/%61lice",
            f"{_BS2}wsl.localhost{_BS}Ubuntu/{_H_UP}/%61lice",
            f"{_BS2}wsl.localhost{_BS}Ubuntu{_BS}%68{_OME}/alice",
            f"{_BS2}wsl.localhost{_BS}Ubuntu{_BS}h{_BS}x6f{_ME}/alice",
            # (b) _needs_sep out[-1] omits '-', '.', '~'
            f"-{_ESC}[31m/{_U}/alice",
            f"foo-{_ESC}[31m/{_U}/alice",
            f"foo.{_ESC}[31m/{_U}/alice",
            f"~{_ESC}[31m/{_U}/alice",
            f"-{_ESC}[31m/{_H}/alice",
            f"-{_ESC}[31mC:/{_U_LOW}/alice",
            f"foo.{_ESC}[31mC:/{_U_LOW}/alice",
            f"~{_ESC}[31mC:/{_U_LOW}/alice",
            f"-\u200b/U\u200b{_SERS}/alice",
            f".\u200b%2f{_U}%2falice",
            f"~\u200b%2f{_H}%2falice",
            # (c) _peek_vis misses Variation Selectors, 8-bit CSI, ISO-2022, OSC decoys, >40-char runs
            f"prefix{_ESC}[31mf\ufe0file:///{_U}/alice",
            f"prefix{_ESC}[31mC\ufe0f:/{_U_LOW}/alice",
            f"prefix\u200bC\u180b:/{_U_LOW}/alice",
            f"prefix\u200bf\U000e0100ile:///{_U}/alice",
            f"prefix\u200bC{_CSI8}31m:/{_U_LOW}/alice",
            f"prefix\u200bf{_ESC}(Bile:///{_U}/alice",
            f"prefix\u200bf{_ESC}]0;x\x07ile:///{_U}/alice",
            f"prefix\u200bC" + "\u200b" * 40 + f":/{_U_LOW}/alice",
            f"prefix{_ESC}[31mC" + f"{_ESC}[31m" * 10 + f":/{_U_LOW}/alice",
            f"prefix\u200bf" + "\u200b" * 40 + f"ile:///{_U}/alice",
            # (d) str_hdr DCS headers, _BOUNDARY_ESC '|', and JSON-escaped compound mount
            f"{_ESC}Pq/{_U}/alice/sub{_ESC}\\",
            f"{_ESC}Pq/{_U}%2falice{_ESC}\\",
            f"{_ESC}PqC:/{_U_LOW}/alice{_ESC}\\",
            f"{_ESC}P$q/{_U}/alice/sub{_ESC}\\",
            f"{_ESC}P1;2;q/{_U}/alice/sub{_ESC}\\",
            f"{_ESC}P+q/{_H}/alice/sub{_ESC}\\",
            f"\x90q/{_U}/alice\x9c",
            f"msg\\nC|/{_U_LOW}/alice",
            f"msg\\tC|/{_U_LOW}/alice",
            f"prefix{_ESC}[31m\\/mnt\\/c\u200b\\/{_U_LOW}\\/alice",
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
        self._assert_decide_redacts(samples[11], "alice", "[redacted home-directory path]")

        # Negative controls: plain relative, tilde, prefixed, libration-ci, and HTTPS URLs stay clean.
        for benign in (
            f"./{_U}/alice",
            f"~/{_U}/alice",
            f"prefix/{_U}/alice",
            f"/{_U}/libration-ci/work",
            f"https://example.com/{_U}/alice",
            f"{_ESC}P1;2hello{_ESC}\\",
        ):
            with self.subTest(benign=benign):
                self.assertFalse(scan.has_home_path(benign), benign)
                self.assertEqual(scan.scan_text("paths.txt", benign), [])

        # Linear-time scaling controls so any cure remains strictly O(N).
        for idx, payload in enumerate((
            "a\u200bC" + "\u200b" * 16000 + " " + _U_LOW,
            f"{_ESC}P" + "$" * 16000 + "q " + _U_LOW,
            "a\u200bf" * 4000 + " " + _U_LOW,
            "a\u200b/" * 4000 + " " + _U_LOW,
        )):
            with self.subTest(redos_payload=idx, length=len(payload)):
                t0 = time.process_time()
                self.assertEqual(scan.scan_text("stress.txt", payload), [])
                dt = time.process_time() - t0
                self.assertLess(dt, 0.08, f"stress payload {idx} took {dt:.4f}s CPU")


if __name__ == "__main__":
    unittest.main()
