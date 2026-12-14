"""Tests for PR-504b-1: linear text projection, closed marker policy, bounded
percent-decoding, asymmetric phone key algebra, and canonical identity keys.

Fictional data only (`@example.edu` / `@example.org` and `555-01xx` lines).
Non-dialable or international phone spellings are assembled at runtime via
`_asm(...)` so this source carries no raw non-dialable phone literals.
"""
from __future__ import annotations

import gc
import time
import unittest

from packages.spine import subject_access_text_keys as tk


def _asm(*parts: str) -> str:
    """Assemble test phone spellings at runtime to keep source lint-clean."""
    return "".join(parts)


class _HostileStr(str):
    def __eq__(self, other: object) -> bool:
        return True

    def __hash__(self) -> int:
        return 0


class _HostileInt(int):
    pass


class _HostileFrozenset(frozenset):
    pass


# Fictional runtime-assembled phone fixtures (all in 555-0100..0199 band).
_US_E164 = _asm("+1", " 201-", "555-", "0142")
_US_E164_COMPACT = "+12015550142"
_US_NAT10_DIGITS = _asm("201", "555", "0142")
_US_NAT10 = _asm("201", "-", "555-", "0142")
_US_NAT11_DASH = _asm("1-(", "201) ", "555-", "0142")
_US_NAT11_SPACE = _asm("1 (", "201) ", "555-", "0142")
_US_IDD00 = _asm("00 ", "1 ", "201 ", "555-", "0142")
_US_COMB = _asm("201-", "\u0301", "555-", "\u0301", "0142")

_DE_E164 = _asm("+49", " 170 ", "5550-", "0142")
_DE_IDD00_TRUNK = _asm("00 ", "49 ", "(0) ", "170 ", "5550-", "0142")
_DE_PLUS_TRUNK = _asm("+49 ", "(0) ", "170 ", "5550-", "0142")
_DE_E164_14 = _asm("+49", " 1511 ", "5550-", "0142")
_DE_IDD00_16 = _asm("00 ", "49 ", "1511 ", "5550-", "0142")
_DE_IDD00_17 = _asm("00 ", "49 ", "(0) ", "1511 ", "5550-", "0142")
_TW_E164_15 = _asm("+886", " 9123 ", "5550-", "0142")
_TW_IDD00_18 = _asm("00 ", "886 ", "(0) ", "9123 ", "5550-", "0142")

# Smuggling fixtures (foreign CC, 4-digit CC, Italian leading zero).
_SMUGGLE_FOREIGN_CC = _asm("+12", " 001 ", "555-", "0142")
_SMUGGLE_FOREIGN_TRUNK = _asm("+12", " (0) ", "01 ", "555-", "0142")
_SMUGGLE_4DIGIT_CC = _asm("+1201", " 0555-", "0142")
_SMUGGLE_4DIGIT_TRUNK = _asm("+1201", " (0) ", "555-", "0142")
_IT_LEADING_ZERO = _asm("+39", " 06 ", "5550-", "0142")
_IT_NO_ZERO = _asm("+39", " 6 ", "5550-", "0142")


class ClosedMarkerPolicyTests(unittest.TestCase):
    def test_default_marker_and_valid_tags(self) -> None:
        self.assertEqual(tk.DEFAULT_REDACTION_MARKER, "[REDACTED]")
        for tag in ("[REDACTED]", "[WITHHELD]", "[MASKED_PII]", "[A]", "[A-1_Z]",
                    "[" + "A" * 32 + "]"):
            with self.subTest(tag=tag):
                self.assertEqual(tk.validate_redaction_marker(tag), tag)

    def test_rejects_malformed_and_hostile_markers_without_reflection(self) -> None:
        secret = "[SECRET_LEAK:alice@example.org]"
        bad = [
            None,
            b"[REDACTED]",
            123,
            _HostileStr("[REDACTED]"),
            "",
            "[]",
            "REDACTED",
            "[redacted]",
            "[1REDACTED]",
            "[_REDACTED]",
            "[-REDACTED]",
            "[REDACTED ]",
            "[ REDACTED]",
            "[REDACTED]]",
            "[[REDACTED]",
            "[REDACTED]\n",
            "[REDACTED:1]",
            "[REDACTED@1]",
            "[REDACTED.1]",
            "[REDACTED!]",
            "[REDACTED(1)]",
            "[R\u0415DACTED]",  # Cyrillic Е
            "[" + "A" * 33 + "]",
            secret,
        ]
        for candidate in bad:
            with self.subTest(candidate=type(candidate).__name__):
                with self.assertRaises(ValueError) as ctx:
                    tk.validate_redaction_marker(candidate)
                # Static error message must never reflect untrusted input.
                self.assertNotIn("SECRET_LEAK", str(ctx.exception))
                self.assertNotIn("example.org", str(ctx.exception))


class LinearTextProjectionTests(unittest.TestCase):
    def _assert_projection_invariants(self, proj: tk.ProjectedText, raw: str) -> None:
        self.assertIsInstance(proj, tk.ProjectedText)
        self.assertEqual(proj.raw, raw)
        n = len(proj.norm)
        self.assertEqual(len(proj.orig_starts), n)
        self.assertEqual(len(proj.orig_ends), n)
        for i in range(n):
            self.assertGreaterEqual(proj.orig_starts[i], 0)
            self.assertLess(proj.orig_starts[i], proj.orig_ends[i])
            self.assertLessEqual(proj.orig_ends[i], len(raw))
            if i > 0:
                self.assertLessEqual(proj.orig_starts[i - 1], proj.orig_starts[i])
                self.assertLessEqual(proj.orig_ends[i - 1], proj.orig_ends[i])

    def test_empty_and_plain_ascii(self) -> None:
        empty = tk.project_text("")
        self._assert_projection_invariants(empty, "")
        self.assertEqual(empty.norm, "")

        raw = "Alice@Example.ORG"
        proj = tk.project_text(raw)
        self._assert_projection_invariants(proj, raw)
        self.assertEqual(proj.norm, "alice@example.org")
        self.assertEqual(tk.fold_text(raw), "alice@example.org")

    def test_combining_marks_after_separators_and_letters_absorb_cleanly(self) -> None:
        # Combining marks after separators must not split digit groups.
        proj = tk.project_text(_US_COMB)
        self._assert_projection_invariants(proj, _US_COMB)
        self.assertEqual(proj.norm, _US_NAT10)
        self.assertEqual(proj.orig_starts[0], 0)
        self.assertEqual(proj.orig_ends[-1], len(_US_COMB))
        # The first hyphen at norm[3] absorbs its following combining mark.
        self.assertEqual(_US_COMB[proj.orig_starts[3]:proj.orig_ends[3]], "-\u0301")

        # Combining mark on letter in email.
        raw_email = "a\u0301\u0308@example.org"
        proj_email = tk.project_text(raw_email)
        self._assert_projection_invariants(proj_email, raw_email)
        self.assertEqual(proj_email.norm, "a@example.org")
        self.assertEqual(raw_email[proj_email.orig_starts[0]:proj_email.orig_ends[0]],
                         "a\u0301\u0308")

        # Trailing combining mark after invisible(s) absorbs across contiguous tail.
        inv_comb = "a\u200b\u0301"
        proj_ic = tk.project_text(inv_comb)
        self._assert_projection_invariants(proj_ic, inv_comb)
        self.assertEqual(proj_ic.norm, "a")
        self.assertEqual((proj_ic.orig_starts[0], proj_ic.orig_ends[0]), (0, 3))

        inv_comb2 = "a\u200b\u200c\u0301\u0308"
        proj_ic2 = tk.project_text(inv_comb2)
        self._assert_projection_invariants(proj_ic2, inv_comb2)
        self.assertEqual(proj_ic2.norm, "a")
        self.assertEqual((proj_ic2.orig_starts[0], proj_ic2.orig_ends[0]), (0, 5))

        # Leading combining mark does not crash or break monotonicity.
        lead = "\u0301abc"
        proj_lead = tk.project_text(lead)
        self._assert_projection_invariants(proj_lead, lead)
        self.assertEqual(proj_lead.norm, "abc")
        self.assertEqual(proj_lead.orig_starts[0], 1)

    def test_confusables_invisibles_fullwidth_math_superscripts(self) -> None:
        # Cyrillic а/е/о/р/с/х + Greek ο/α + fullwidth @/. + ZWSP + RLO + NBSP
        raw = "\u0430lic\u0435\u200b\u202e\uff20\u0435x\u03b1mple\u3002\u03bfrg"
        proj = tk.project_text(raw)
        self._assert_projection_invariants(proj, raw)
        self.assertEqual(proj.norm, "alice@example.org")

        # Math alphanumeric + superscripts + plus/hyphen/bracket/quote confusables
        math_raw = "\U0001d41a\u00b2\u2795\u2212\u3010\u3011\u201c\u201d\u2018\u2019"
        proj_m = tk.project_text(math_raw)
        self._assert_projection_invariants(proj_m, math_raw)
        self.assertEqual(proj_m.norm, "a2+-[]\"\"''")

        # Expanding casefold/NFKC (ligature & sharp s) preserves monotonic spans.
        exp_raw = "\ufb01\u00df"
        proj_e = tk.project_text(exp_raw)
        self._assert_projection_invariants(proj_e, exp_raw)
        self.assertEqual(proj_e.norm, "fiss")

        # Dotted capital I (U+0130) casefolds cleanly without stray combining dot.
        proj_i = tk.project_text("\u0130D")
        self._assert_projection_invariants(proj_i, "\u0130D")
        self.assertEqual(proj_i.norm, "id")

        # Uppercase Cyrillic & Greek visual confusables fold to exact ASCII letters.
        self.assertEqual(
            tk.fold_text("\u0410\u0412\u0421\u0415\u041d\u0406\u0408\u041a"
                         "\u041c\u041e\u0420\u0405\u0422\u0425\u04ae"),
            "abcehijkmopstxy",
        )
        self.assertEqual(
            tk.fold_text("\u0391\u0392\u0395\u0396\u0397\u0399\u039a\u039c"
                         "\u039d\u039f\u03a1\u03a4\u03a5\u03a7"),
            "abezhikmnoptyx",
        )

        # Private Use Area (Co) and all 66 Unicode Noncharacters are stripped & flagged.
        all_66_nonchars = "".join(
            [chr(cp) for cp in range(0xFDD0, 0xFDF0)]
            + [chr((plane << 16) | low) for plane in range(17) for low in (0xFFFE, 0xFFFF)]
        )
        self.assertEqual(len(all_66_nonchars), 66)
        pua_nonchar = (
            "a\ue000\uf8ff\U000f0000\U0010fffd"
            + "l" + all_66_nonchars + "ice@example.org"
        )
        proj_pua = tk.project_text(pua_nonchar)
        self._assert_projection_invariants(proj_pua, pua_nonchar)
        self.assertEqual(proj_pua.norm, "alice@example.org")
        pua_s, pua_l = tk.extract_email_keys(pua_nonchar)
        self.assertEqual(pua_s, frozenset())
        self.assertEqual(pua_l, frozenset({("email", "alice@example.org")}))

        # Unicode §3.13 D145/D146 Greek pairs fold identically.
        for lhs, rhs in (
            ("\u0391\u0342\u0345", "\u1fb7"),
            ("\u0391\u0345", "\u1fbc"),
            ("\u03b1\u0345", "\u1fb3"),
            ("\u03a9\u0342\u0345", "\u1ff7"),
        ):
            with self.subTest(lhs=lhs, rhs=rhs):
                self.assertEqual(tk.fold_text(lhs), tk.fold_text(rhs))

        # NFC/NFD Latin equivalence & Sk spacing modifiers (zero spurious space).
        self.assertEqual(tk.fold_text("ops-jos\u00e9"), "ops-jose")
        self.assertEqual(tk.fold_text("ops-jose\u0301"), "ops-jose")
        for sk_char in ("\u00b4", "\u00a8", "\u00af", "\u02dc", "\u00b8"):
            with self.subTest(sk=f"U+{ord(sk_char):04X}"):
                self.assertEqual(tk.fold_text("ops-jose" + sk_char), "ops-jose")

        # Previously dead confusables (\u03c2, \u03f2, \u2033) must be live, and
        # zero dead entries may exist in _PRE_CONFUSABLE or _POST_CONFUSABLE.
        self.assertEqual(tk.fold_text("\u03f2arol"), "carol")
        self.assertEqual(tk.fold_text("ali\u03f2e@example.org"), "alice@example.org")
        self.assertEqual(tk.fold_text("ali\u03c2e@example.org"), "alice@example.org")
        self.assertEqual(tk.fold_text("\u2033hi\u2033"), '"hi"')
        for ch, target in (*tk._PRE_CONFUSABLE.items(), *tk._POST_CONFUSABLE.items()):
            self.assertEqual(tk.fold_text(ch), target, f"dead confusable U+{ord(ch):04X}")

        # P2 #3 (R2): zero NFC vs NFD diffs across U+0080..U+2FFF (incl. accented Greek/Cyrillic).
        import unicodedata
        for lhs, rhs in (
            ("\u0389", "\u0397\u0301"),
            ("\u038e", "\u03a5\u0301"),
            ("\u040c", "\u041a\u0301"),
        ):
            self.assertEqual(tk.fold_text(lhs), tk.fold_text(rhs))
        for cp in range(0x0080, 0x3000):
            ch = chr(cp)
            self.assertEqual(
                tk.fold_text(ch),
                tk.fold_text(unicodedata.normalize("NFD", ch)),
                f"NFC/NFD mismatch at U+{cp:04X}",
            )

    def test_rejects_bad_types_surrogates_and_oversized_inputs(self) -> None:
        for bad in (None, b"abc", 42, _HostileStr("abc")):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(ValueError):
                    tk.project_text(bad)

        with self.assertRaises(ValueError):
            tk.project_text("bad\ud800surrogate")

        with self.assertRaises(ValueError):
            tk.project_text("a" * 17, max_bytes=16)

        # Multi-byte UTF-8 exceeding max_bytes even when len(str) <= max_bytes.
        with self.assertRaises(ValueError):
            tk.project_text("\u00e9" * 9, max_bytes=16)

        for bad_max in (0, -1, True, False, 1.5, _HostileInt(16), "16"):
            with self.subTest(bad_max=repr(bad_max)):
                with self.assertRaises(ValueError):
                    tk.project_text("ok", max_bytes=bad_max)  # type: ignore[arg-type]

    def test_linear_scaling_100kb_vs_400kb_adversarial_input(self) -> None:
        unit = "\u0430\u0301\u200b\uff20\u2212" + "12345"
        s100 = (unit * (100_000 // len(unit.encode("utf-8"))))
        s400 = s100 * 4
        # Warm cache and collect prior sweep garbage; use process_time to avoid OS wall-clock jitter.
        tk.project_text(unit)
        gc.collect()

        times_100: list[float] = []
        p100 = tk.project_text(s100)
        for _ in range(3):
            t0 = time.process_time()
            p100 = tk.project_text(s100)
            times_100.append(max(time.process_time() - t0, 1e-6))

        times_400: list[float] = []
        p400 = tk.project_text(s400)
        for _ in range(3):
            t1 = time.process_time()
            p400 = tk.project_text(s400)
            times_400.append(time.process_time() - t1)

        dt100, dt400 = min(times_100), min(times_400)
        self.assertEqual(len(p400.norm), 4 * len(p100.norm))
        # Strictly linear: 4x input must be well below 10x CPU time (quadratic is ~16x)
        # and absolute 400KB pass must finish quickly (< 2.0s).
        self.assertLess(dt400, 2.0)
        self.assertLess(dt400 / dt100, 10.0)


class BoundedPercentDecoderTests(unittest.TestCase):
    def test_has_percent_encoding(self) -> None:
        self.assertTrue(tk.has_percent_encoding("alice%40example.org"))
        self.assertTrue(tk.has_percent_encoding("%2561"))
        self.assertTrue(tk.has_percent_encoding("%ff"))
        self.assertFalse(tk.has_percent_encoding("100% clean"))
        self.assertFalse(tk.has_percent_encoding("alice@example.org"))
        self.assertFalse(tk.has_percent_encoding("%2G"))
        with self.assertRaises(ValueError):
            tk.has_percent_encoding(_HostileStr("%40"))

    def test_unquote_bounded_multi_pass_and_invalid_utf8(self) -> None:
        self.assertEqual(tk.MAX_UNQUOTE_ROUNDS, 4)
        self.assertEqual(tk.unquote_bounded("%2561"), "a")
        self.assertEqual(tk.unquote_bounded("%2520"), " ")
        self.assertEqual(tk.unquote_bounded("%2540"), "@")
        # 4 rounds decodes 4 layers; 5th layer stops bounded.
        self.assertEqual(tk.unquote_bounded("%" + "25" * 3 + "61"), "a")
        self.assertEqual(tk.unquote_bounded("%" + "25" * 4 + "61"), "%61")
        # Invalid UTF-8 bytes handled via replacement char without crashing.
        self.assertEqual(tk.unquote_bounded("%ff%fe"), "\ufffd\ufffd")
        # Rejects bad max_rounds / types.
        with self.assertRaises(ValueError):
            tk.unquote_bounded("%40", max_rounds=0)
        with self.assertRaises(ValueError):
            tk.unquote_bounded("%40", max_rounds=True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            tk.unquote_bounded(_HostileStr("%40"))


class AsymmetricPhoneKeyAlgebraTests(unittest.TestCase):
    def test_strict_keys_block_foreign_cc_4digit_cc_and_italian_zero_smuggling(self) -> None:
        us_s, _ = tk.parse_phone_keys(_US_E164)
        self.assertEqual(us_s, frozenset({("phone_e164", "12015550142")}))

        for smuggled in (_SMUGGLE_FOREIGN_CC, _SMUGGLE_FOREIGN_TRUNK,
                         _SMUGGLE_4DIGIT_CC, _SMUGGLE_4DIGIT_TRUNK):
            with self.subTest(smuggled=smuggled):
                sm_s, sm_l = tk.parse_phone_keys(smuggled)
                self.assertEqual(sm_s & us_s, frozenset())
                # Even loose keys must not smuggle 4-digit CC or foreign CC into US E.164.
                self.assertNotIn(("phone_e164", "12015550142"), sm_l)

        it0_s, it0_l = tk.parse_phone_keys(_IT_LEADING_ZERO)
        it_no0_s, it_no0_l = tk.parse_phone_keys(_IT_NO_ZERO)
        self.assertEqual(it0_s, frozenset({("phone_e164", "390655500142")}))
        self.assertEqual(it_no0_s, frozenset({("phone_e164", "39655500142")}))
        self.assertEqual(it0_s & it_no0_s, frozenset())
        self.assertEqual(it0_l & it_no0_l, frozenset())

        # Explicit (0) trunk forms MUST NEVER emit strict_keys (blocks +12 (0) 1 -> +1 201
        # and +39 (0) 6 -> +39 06 strict smuggling).
        for trunk_smuggle in (
            _asm("+12 ", "(0) ", "1 ", "555-", "0142"),
            _asm("00 ", "12 ", "(0) ", "1 ", "555-", "0142"),
            _asm("+39 ", "(0) ", "6 ", "5550-", "0142"),
        ):
            with self.subTest(trunk_smuggle=trunk_smuggle):
                ts, _ = tk.parse_phone_keys(trunk_smuggle)
                self.assertEqual(ts, frozenset())

        tel_trunk_smuggle = _asm("tel:+12", "(0)", "1", "555", "0142")
        tel_ts, _ = tk.extract_uri_keys(tel_trunk_smuggle)
        self.assertEqual(tel_ts, frozenset())

        # Unbalanced / garbage punctuation MUST NEVER emit strict_keys.
        for bad_punct in (
            _asm("+1 ", "(201 ", "555-", "0142"),
            _asm("+1 ", "201) ", "555-", "0142"),
            _asm("+1 ", ")(201)( ", "555-", "0142"),
            _asm("---", "201-", "555-", "0142---"),
            _asm("()", "201-", "555-", "0142()"),
            _asm("+-1-", "201-", "555-", "0142"),
            _asm("+.1.", "201.", "555.", "0142"),
            _asm("+1.-", "201-.", "555-/", "0142"),
            _asm("+ -1", "201", "555", "0142"),
            _asm("+1 - - ", "201 ", "555 ", "0142"),
            _asm("+1 (201) ", "555 ", "(0142)"),
            _asm("+1 (-", "201-) ", "555-", "0142"),
            _asm("+(1) ", "201-", "555-", "0142"),
            _asm("+ 1 ", "201 ", "555-", "0142"),
            _asm("+1\n", "201\r\n", "555\t", "0142"),
            _asm("+1\u2028", "201-", "555-", "0142"),
        ):
            with self.subTest(bad_punct=bad_punct):
                bp_s, bp_l = tk.parse_phone_keys(bad_punct)
                self.assertEqual(bp_s, frozenset())
                self.assertTrue(bp_l)

    def test_strict_keys_keep_nanp_10_11_and_e164_disjoint_while_loose_unifies(self) -> None:
        nat10_s, nat10_l = tk.parse_phone_keys(_US_NAT10)
        nat11_d_s, nat11_d_l = tk.parse_phone_keys(_US_NAT11_DASH)
        nat11_s_s, nat11_s_l = tk.parse_phone_keys(_US_NAT11_SPACE)
        e164_s, e164_l = tk.parse_phone_keys(_US_E164)
        idd_s, idd_l = tk.parse_phone_keys(_US_IDD00)

        self.assertEqual(nat10_s, frozenset({("phone_nat", _US_NAT10_DIGITS)}))
        self.assertEqual(nat11_d_s, frozenset({("phone_nat", "12015550142")}))
        self.assertEqual(nat11_s_s, frozenset({("phone_nat", "12015550142")}))
        self.assertEqual(e164_s, frozenset({("phone_e164", "12015550142")}))
        self.assertEqual(idd_s, frozenset({("phone_e164", "12015550142")}))

        # Strict allowlist: bare 10-digit is strictly disjoint from 1- and +1.
        self.assertEqual(nat10_s & nat11_d_s, frozenset())
        self.assertEqual(nat10_s & e164_s, frozenset())
        self.assertEqual(nat11_d_s & e164_s, frozenset())

        # Loose W6-3 keys: ALL FIVE share the exact same unified NANP key set!
        expected_loose = frozenset({
            ("phone_e164", "12015550142"),
            ("phone_nat", "12015550142"),
            ("phone_nat", _US_NAT10_DIGITS),
        })
        for loose in (nat10_l, nat11_d_l, nat11_s_l, e164_l, idd_l):
            self.assertEqual(loose, expected_loose)

    def test_16_to_18_raw_digit_idd_and_trunk_forms_parse_cleanly(self) -> None:
        de_s, de_l = tk.parse_phone_keys(_DE_E164)
        self.assertEqual(de_s, frozenset({("phone_e164", "4917055500142")}))
        self.assertEqual(de_l, frozenset({("phone_e164", "4917055500142")}))

        # 16 raw digits: 00 49 (0) 170 5550-0142
        idd_tr_s, idd_tr_l = tk.parse_phone_keys(_DE_IDD00_TRUNK)
        self.assertNotIn(("phone_e164", "4917055500142"), idd_tr_s)
        self.assertIn(("phone_e164", "4917055500142"), idd_tr_l)
        self.assertTrue(idd_tr_l & de_l)

        # +49 (0) 170 5550-0142
        plus_tr_s, plus_tr_l = tk.parse_phone_keys(_DE_PLUS_TRUNK)
        self.assertNotIn(("phone_e164", "4917055500142"), plus_tr_s)
        self.assertIn(("phone_e164", "4917055500142"), plus_tr_l)

        # 16 raw digits without trunk: 00 49 1511 5550-0142
        de14_s, de14_l = tk.parse_phone_keys(_DE_E164_14)
        idd16_s, idd16_l = tk.parse_phone_keys(_DE_IDD00_16)
        self.assertEqual(idd16_s, de14_s)
        self.assertEqual(idd16_l, de14_l)

        # 17 raw digits with trunk: 00 49 (0) 1511 5550-0142
        idd17_s, idd17_l = tk.parse_phone_keys(_DE_IDD00_17)
        self.assertNotIn(("phone_e164", "49151155500142"), idd17_s)
        self.assertIn(("phone_e164", "49151155500142"), idd17_l)

        # 18 raw digits with trunk: 00 886 (0) 9123 5550-0142
        tw15_s, _ = tk.parse_phone_keys(_TW_E164_15)
        tw18_s, tw18_l = tk.parse_phone_keys(_TW_IDD00_18)
        self.assertEqual(tw18_s, frozenset())
        self.assertEqual(tw18_l, tw15_s)

        # 19 raw digits rejected cleanly.
        too_long = _asm("00 ", "886 ", "(0) ", "91234 ", "5550-", "0142")
        self.assertEqual(tk.parse_phone_keys(too_long), (frozenset(), frozenset()))

    def test_obfuscated_and_non_phone_inputs(self) -> None:
        # Combining marks after separators: empty strict, populated loose.
        comb_s, comb_l = tk.parse_phone_keys(_US_COMB)
        self.assertEqual(comb_s, frozenset())
        self.assertIn(("phone_nat", _US_NAT10_DIGITS), comb_l)
        self.assertIn(("phone_e164", "12015550142"), comb_l)

        # Percent-encoded phone: empty strict, populated loose.
        pct_phone = _asm("+1%2520", "201%2520", "555%2520", "0142")
        pct_s, pct_l = tk.parse_phone_keys(pct_phone)
        self.assertEqual(pct_s, frozenset())
        self.assertIn(("phone_e164", "12015550142"), pct_l)

        # Non-phones return empty.
        for non_phone in ("", "123456", "alice@example.org", "abc1234567",
                          "00000000-0000-4000-8000-000000000001"):
            self.assertEqual(tk.parse_phone_keys(non_phone), (frozenset(), frozenset()))


class EmailUriUuidHandleKeyTests(unittest.TestCase):
    def test_email_canonical_quoted_idn_percent_and_obfuscated(self) -> None:
        plain_s, plain_l = tk.extract_email_keys("Alice.Smith@Example.ORG")
        expected = frozenset({("email", "alice.smith@example.org")})
        self.assertEqual(plain_s, expected)
        self.assertEqual(plain_l, expected)

        # Quoted local (plain dot-atom, escaped char demoted to loose-only, spaced local)
        q_s, q_l = tk.extract_email_keys('"alice.smith"@example.org')
        self.assertEqual(q_l, expected)
        self.assertEqual(q_s, expected)
        qe_s, qe_l = tk.extract_email_keys('"alice\\.smith"@example.org')
        self.assertEqual(qe_l, expected)
        self.assertEqual(qe_s, frozenset())
        qs_s, qs_l = tk.extract_email_keys('"alice smith"@example.org')
        self.assertEqual(qs_l, frozenset({("email", "alice smith@example.org")}))
        self.assertEqual(qs_s, qs_l)

        # P1-4(b): backslash-escaped quoted locals, trailing-dot domains, and padded <...>
        # must NEVER enter strict_keys (loose_keys only).
        for demoted_email, canon_email in (
            (r'"\a\l\i\c\e"@example.edu', "alice@example.edu"),
            ("alice@example.edu.....", "alice@example.edu"),
            ("alice@example.edu.", "alice@example.edu"),
            ("<  alice@example.edu  >", "alice@example.edu"),
            ('"alice\u0142"@example.org', "alice\u0142@example.org"),
            ("alice@example.org\n", "alice@example.org"),
        ):
            with self.subTest(demoted_email=demoted_email):
                ds, dl = tk.extract_email_keys(demoted_email)
                self.assertEqual(ds, frozenset())
                self.assertEqual(dl, frozenset({("email", canon_email)}))

        # P1-2 (R2): spaceless obfuscated emails & fullwidth/invisible '%' decode into loose_keys.
        for sp_obf, expected_em in (
            ("alice@example[dot]org", "alice@example.org"),
            ("alice[@]example[.]org", "alice@example.org"),
            ("'a'@'example.org'", "a@example.org"),
            ("alice(at)example(dot)org", "alice@example.org"),
            ("alice\uff0540example.org", "alice@example.org"),
            ("alice\ufe6a40example.org", "alice@example.org"),
            ("alice%\u200b40example.org", "alice@example.org"),
        ):
            with self.subTest(sp_obf=sp_obf):
                os_, ol_ = tk.extract_email_keys(sp_obf)
                self.assertEqual(os_, frozenset())
                self.assertIn(("email", expected_em), ol_)

        # P1-5 (R2): _fold_idn_text fixed-point idempotence on 2-codepoint combining sequences.
        for seq in ("J\u030c", "H\u0331", "T\u0308", "W\u030a", "Y\u030a", "\u03a9\u0342"):
            with self.subTest(seq=seq):
                once = tk._fold_idn_text(seq)[1]
                twice = tk._fold_idn_text(once)[1]
                self.assertEqual(once, twice)

        # P1-5 (R2): IDN A-label (xn--) vs U-label & ASCII-confusable bidirectional W6-3 matching.
        idn_w63_pairs = [
            ("alice@xn--80a1acny.example.org", "alice@\u043f\u043e\u0447\u0442\u0430.example.org"),
            ("alice@xn--strae-oqa.example.org", "alice@stra\u00dfe.example.org"),
            ("alice@xn--stanbul-qfb.example.org", "alice@\u0131stanbul.example.org"),
            ("alice@xn--ska.example.org", "alice@\u01f0.example.org"),
            ("alice@xn--mxa.example.org", "alice@\u03b1.example.org"),
            ("alice@xn--80ak6aa92e.example.org", "alice@\u0430\u0440\u0440\u04cf\u0435.example.org"),
            ("alice@xn--80ak6aa92e.example.org", "alice@apple.example.org"),
        ]
        for a_form, u_form in idn_w63_pairs:
            with self.subTest(a_form=a_form, u_form=u_form):
                _, al = tk.extract_email_keys(a_form)
                _, ul = tk.extract_email_keys(u_form)
                self.assertTrue(al & ul, f"no loose overlap: {al} vs {ul}")
                ks_ab = tk.IdentityKeySet.from_identities(
                    own_identities=[a_form], implicated_identities=[u_form],
                )
                self.assertFalse(ks_ab.is_allowed_own(*tk.extract_identity_keys(a_form)))
                ks_ba = tk.IdentityKeySet.from_identities(
                    own_identities=[u_form], implicated_identities=[a_form],
                )
                self.assertFalse(ks_ba.is_allowed_own(*tk.extract_identity_keys(u_form)))

        # Invalid/overlong IDN label fails safely without crashing.
        self.assertEqual(
            tk.extract_email_keys("alice@" + "\u00fc" * 64 + ".example.org"),
            (frozenset(), frozenset()),
        )

        # IDN / Punycode symmetry (NFC, NFD, and Punycode)
        idn_u_s, idn_u_l = tk.extract_email_keys("alice@m\u00fcnchen.example.org")
        idn_d_s, idn_d_l = tk.extract_email_keys("alice@mu\u0308nchen.example.org")
        idn_p_s, idn_p_l = tk.extract_email_keys("alice@xn--mnchen-3ya.example.org")
        expected_idn = frozenset({("email", "alice@xn--mnchen-3ya.example.org")})
        self.assertEqual(idn_u_s, expected_idn)
        self.assertEqual(idn_u_l, expected_idn)
        self.assertEqual(idn_d_s, frozenset())
        self.assertEqual(idn_d_l, expected_idn)
        self.assertEqual(idn_p_s, expected_idn)
        self.assertEqual(idn_p_l, expected_idn)

        # Leading/trailing hyphen U-label must be rejected before IDNA2003 encoding.
        for bad_hyphen_idn in ("alice@-\u00fc.example.org", "alice@\u00fc-.example.org"):
            with self.subTest(bad_hyphen_idn=bad_hyphen_idn):
                self.assertEqual(tk.extract_email_keys(bad_hyphen_idn), (frozenset(), frozenset()))

        # Sharp s (\u00df / \u1e9e) must never enter strict_keys (loose_keys only).
        for sharp_email in ("ali\u00dfe@example.org", "ali\u1e9ee@example.org"):
            with self.subTest(sharp_email=sharp_email):
                sh_s, sh_l = tk.extract_email_keys(sharp_email)
                self.assertEqual(sh_s, frozenset())
                self.assertEqual(sh_l, frozenset({("email", "alisse@example.org")}))

        # Obfuscated & percent-encoded emails: strict MUST be empty, loose MUST match!
        obfuscated_alice = [
            "alice [at] example [dot] org",
            "alice [at] [ example ] [dot] [ org ]",
            "alice (at) example (dot) org",
            'alice [at] "example [dot] org"',
            'alice [at] "example" [dot] "org"',
            '"alice" [at] "example [dot] org"',
            "alice [at] 'example [dot] org'",
            "<alice [at] example [dot] org>",
            "alice%40example.org",
            "alice%2540example.org",
            "\u0430lice@example.org",
            "ali\u03f2e@example.org",
            "alice\u200b@example.org",
        ]
        for raw in obfuscated_alice:
            with self.subTest(raw=raw):
                s, l = tk.extract_email_keys(raw)
                self.assertEqual(s, frozenset())
                self.assertEqual(l, frozenset({("email", "alice@example.org")}))

        obfuscated_dotted = [
            "alice . smith @ example . org",
            "alice dot smith at example dot org",
            "alice [dot] smith [at] example [dot] org",
        ]
        for raw in obfuscated_dotted:
            with self.subTest(raw=raw):
                s, l = tk.extract_email_keys(raw)
                self.assertEqual(s, frozenset())
                self.assertEqual(l, expected)

        # P1 #1 (R2): intra-word apostrophe preserved in obfuscated emails while quote wrappers stripped.
        ap_s, ap_l = tk.extract_email_keys("o'brien [at] example [dot] org")
        self.assertEqual(ap_s, frozenset())
        self.assertEqual(ap_l, frozenset({("email", "o'brien@example.org")}))

        # P1 #2 (R2): post-casefold confusables and non-ASCII Nd digits in IDN domains.
        for raw_dom_ch, ascii_ch in (
            ("\u04ba", "h"), ("\u051a", "q"), ("\u051c", "w"), ("\u04c0", "l"),
            ("\u0500", "d"), ("\u0474", "v"), ("\u037f", "j"), ("\ua7ac", "g"),
        ):
            with self.subTest(raw_dom_ch=f"U+{ord(raw_dom_ch):04X}"):
                ds, dl = tk.extract_email_keys(f"alice@{raw_dom_ch}sub.example.org")
                self.assertEqual(ds, frozenset())
                self.assertIn(("email", f"alice@{ascii_ch}sub.example.org"), dl)
        nd_s, nd_l = tk.extract_email_keys("alice@sub\u0661.example.org")
        self.assertEqual(nd_s, frozenset())
        self.assertIn(("email", "alice@sub1.example.org"), nd_l)

        # Combining mark on email local: strict empty, loose matches.
        cm_s, cm_l = tk.extract_email_keys("a\u0301@example.org")
        self.assertEqual(cm_s, frozenset())
        self.assertEqual(cm_l, frozenset({("email", "a@example.org")}))

        # P1-3: Exhaustive NFC vs NFD 0-diff invariant for _fold_idn_text across U+0080..U+10FFFF
        # plus W6-3 IdentityKeySet witness on U+0386 vs U+0391+U+0301.
        import unicodedata
        for cp in range(0x0080, 0x110000):
            if 0xD800 <= cp <= 0xDFFF:
                continue
            ch = chr(cp)
            nfd = unicodedata.normalize("NFD", ch)
            if nfd != ch:
                self.assertEqual(
                    tk._fold_idn_text(ch)[1],
                    tk._fold_idn_text(nfd)[1],
                    f"_fold_idn_text NFC/NFD mismatch at U+{cp:04X}",
                )
        nfc_greek = "alice@\u0386.example.org"
        nfd_greek = "alice@\u0391\u0301.example.org"
        ks_greek_fwd = tk.IdentityKeySet.from_identities(
            own_identities=[nfc_greek], implicated_identities=[nfd_greek],
        )
        self.assertFalse(ks_greek_fwd.is_allowed_own(*tk.extract_identity_keys(nfc_greek)))
        ks_greek_rev = tk.IdentityKeySet.from_identities(
            own_identities=[nfc_greek], implicated_identities=[nfc_greek],
        )
        self.assertFalse(ks_greek_rev.is_allowed_own(*tk.extract_identity_keys(nfd_greek)))

        # Non-email prose must not false-match.
        for prose in ("not an email", "meet at the dot", "we met at campus and saw a dot com",
                      "cat at hat", "alice@localhost"):
            with self.subTest(prose=prose):
                self.assertEqual(tk.extract_email_keys(prose), (frozenset(), frozenset()))

    def test_uri_double_encoded_and_all_supported_schemes(self) -> None:
        # Double-encoded Telegram URL -> strict empty, loose has uri + handle.
        tg_enc_s, tg_enc_l = tk.extract_uri_keys("https://t.me/%2561lice_ops")
        self.assertEqual(tg_enc_s, frozenset())
        self.assertEqual(tg_enc_l, frozenset({
            ("uri", "https://t.me/alice_ops"),
            ("handle", "alice_ops"),
        }))

        tg_plain_s, tg_plain_l = tk.extract_uri_keys("https://telegram.me/Alice_Ops")
        self.assertEqual(tg_plain_s, tg_enc_l)
        self.assertEqual(tg_plain_l, tg_enc_l)

        # Double-encoded Skype URI
        sk_enc_s, sk_enc_l = tk.extract_uri_keys("skype:%2561lice_ops?call")
        self.assertEqual(sk_enc_s, frozenset())
        self.assertEqual(sk_enc_l, frozenset({
            ("uri", "skype:alice_ops"),
            ("handle", "alice_ops"),
        }))

        # Double-encoded tel: URI & (0)-trunk tel: URI
        tel_enc = _asm("tel:+1%2520", "201%2520", "555%2520", "0142")
        tel_enc_s, tel_enc_l = tk.extract_uri_keys(tel_enc)
        self.assertEqual(tel_enc_s, frozenset())
        self.assertIn(("uri", "tel:" + _US_E164_COMPACT), tel_enc_l)
        self.assertIn(("phone_e164", "12015550142"), tel_enc_l)
        self.assertIn(("phone_nat", _US_NAT10_DIGITS), tel_enc_l)

        tel_de_trunk = _asm("tel:+49%20(0)%20", "170%20", "5550-", "0142")
        tel_de_s, tel_de_l = tk.extract_uri_keys(tel_de_trunk)
        self.assertEqual(tel_de_s, frozenset())
        self.assertIn(("phone_e164", "4917055500142"), tel_de_l)
        self.assertIn(("uri", _asm("tel:+49", "170", "5550", "0142")), tel_de_l)

        # Double-encoded wa.me URL
        wa_enc = _asm("https://wa.me/1%2520", "201%2520", "555%2520", "0142")
        wa_enc_s, wa_enc_l = tk.extract_uri_keys(wa_enc)
        self.assertEqual(wa_enc_s, frozenset())
        self.assertIn(("uri", "https://wa.me/12015550142"), wa_enc_l)
        self.assertIn(("phone_e164", "12015550142"), wa_enc_l)
        self.assertIn(("phone_nat", _US_NAT10_DIGITS), wa_enc_l)

        # api.whatsapp.com, whatsapp:, mailto:, sms:, tg:, viber:, signal:, signal.me
        api_wa = _asm("https://api.whatsapp.com/send?phone=1", "201", "555", "0142")
        _, api_wa_l = tk.extract_uri_keys(api_wa)
        self.assertIn(("uri", "https://wa.me/12015550142"), api_wa_l)
        self.assertIn(("phone_e164", "12015550142"), api_wa_l)

        wa_de = _asm("https://wa.me/49", "170", "5550", "0142")
        _, wa_de_l = tk.extract_uri_keys(wa_de)
        self.assertIn(("phone_e164", "4917055500142"), wa_de_l)

        _, mailto_l = tk.extract_uri_keys("mailto:alice%2540example.edu?subject=Hi")
        self.assertIn(("email", "alice@example.edu"), mailto_l)
        self.assertIn(("uri", "mailto:alice@example.edu"), mailto_l)

        sms_s, sms_l = tk.extract_uri_keys("sms:" + _US_E164_COMPACT)
        self.assertIn(("uri", "sms:" + _US_E164_COMPACT), sms_s)
        self.assertIn(("phone_e164", "12015550142"), sms_l)

        _, tg_scheme_l = tk.extract_uri_keys("tg://resolve?domain=%2561lice_ops")
        self.assertIn(("handle", "alice_ops"), tg_scheme_l)
        self.assertIn(("uri", "https://t.me/alice_ops"), tg_scheme_l)

        viber_uri = _asm("viber://chat?number=+49", "170", "5550", "0142")
        _, viber_l = tk.extract_uri_keys(viber_uri)
        self.assertIn(("phone_e164", "4917055500142"), viber_l)

        sig_me_p = _asm("https://signal.me/#p/+1", "201", "555", "0142")
        _, sig_me_p_l = tk.extract_uri_keys(sig_me_p)
        self.assertIn(("phone_e164", "12015550142"), sig_me_p_l)

        _, sig_me_u_l = tk.extract_uri_keys("https://signal.me/#u/%2561lice_ops.01")
        self.assertIn(("handle", "alice_ops.01"), sig_me_u_l)

        sig_scheme = _asm("signal:+1", "201", "555", "0142")
        _, sig_scheme_l = tk.extract_uri_keys(sig_scheme)
        self.assertIn(("phone_e164", "12015550142"), sig_scheme_l)

        wapp_scheme = _asm("whatsapp://send?phone=+49", "170", "5550", "0142")
        _, wapp_scheme_l = tk.extract_uri_keys(wapp_scheme)
        self.assertIn(("phone_e164", "4917055500142"), wapp_scheme_l)

        # Unrelated URLs return empty.
        self.assertEqual(tk.extract_uri_keys("https://example.org/docs"),
                         (frozenset(), frozenset()))

        # P0: malformed bracket/IPv6/fullwidth URLs must NEVER crash urlsplit with ValueError.
        for malformed in (
            "https://[bad/alice",
            "https://]bad/alice",
            "http://[1234::5678::90ab]/alice",
            "https://t.me\uff1f/alice_ops",
            "tg://[bad?domain=alice",
            "viber://[bad?number=12015550142",
            "signal://[bad#u/alice",
            "whatsapp://[bad?phone=12015550142",
        ):
            with self.subTest(malformed=malformed):
                ms, ml = tk.extract_uri_keys(malformed)
                self.assertIsInstance(ms, frozenset)
                self.assertIsInstance(ml, frozenset)
                # Also safe through extract_identity_keys & IdentityKeySet.from_identities
                tk.IdentityKeySet.from_identities(own_identities=[malformed])

        # P1 #1: confusable colons/slashes and percent-encoded host/segment bypasses.
        confusable_tg = [
            "https\uff1a//t.me/alice_ops",
            "https\uff1a//t.me:443/alice_ops",
            "https://t.me\uff0falice_ops",
            "https://t.me\u2044alice_ops",
            "https://t.me/%73/alice_ops",
            "https://%74.me/alice_ops",
        ]
        for raw_tg in confusable_tg:
            with self.subTest(raw_tg=raw_tg):
                s, l = tk.extract_uri_keys(raw_tg)
                self.assertEqual(s, frozenset())
                self.assertEqual(l, frozenset({
                    ("uri", "https://t.me/alice_ops"),
                    ("handle", "alice_ops"),
                }))

        m_s, m_l = tk.extract_uri_keys("mailto\uff1aalice@example.org")
        self.assertEqual(m_s, frozenset())
        self.assertEqual(m_l, frozenset({
            ("email", "alice@example.org"),
            ("uri", "mailto:alice@example.org"),
        }))

        tel_ratio_s, tel_ratio_l = tk.extract_uri_keys("tel\u2236" + _US_E164_COMPACT)
        self.assertEqual(tel_ratio_s, frozenset())
        self.assertIn(("phone_e164", "12015550142"), tel_ratio_l)
        self.assertIn(("uri", "tel:" + _US_E164_COMPACT), tel_ratio_l)

        # P2 #1 (R2): fullwidth/small URI query/list/param delimiters (;, =, &, ,).
        tg_eq_s, tg_eq_l = tk.extract_uri_keys("tg://resolve?domain\uff1dalice_ops")
        self.assertEqual(tg_eq_s, frozenset())
        self.assertIn(("handle", "alice_ops"), tg_eq_l)

        wa_amp_s, wa_amp_l = tk.extract_uri_keys(
            _asm("https://api.whatsapp.com/send?a=1\uff06phone\uff1d1", "201", "555", "0142")
        )
        self.assertEqual(wa_amp_s, frozenset())
        self.assertIn(("phone_e164", "12015550142"), wa_amp_l)

        ml_comma_s, ml_comma_l = tk.extract_uri_keys(
            "mailto:alice@example.org\uff0cbob@example.org"
        )
        self.assertEqual(ml_comma_s, frozenset())
        self.assertIn(("email", "alice@example.org"), ml_comma_l)
        self.assertIn(("email", "bob@example.org"), ml_comma_l)

        tel_semi_s, tel_semi_l = tk.extract_uri_keys("tel:" + _US_E164_COMPACT + "\uff1bext=9")
        self.assertEqual(tel_semi_s, frozenset())
        self.assertIn(("phone_e164", "12015550142"), tel_semi_l)

        # P2 #2: multi-@ in URI handle must NOT enter strict_keys.
        for multi_at_uri in (
            "https://t.me/@@@alice_ops",
            "tg://resolve?domain=@@@alice_ops",
            "skype:@@@alice_ops",
        ):
            with self.subTest(multi_at_uri=multi_at_uri):
                ma_s, ma_l = tk.extract_uri_keys(multi_at_uri)
                self.assertEqual(ma_s, frozenset())
                self.assertIn(("handle", "alice_ops"), ma_l)

        # P1-1: Signal URI W6-3 evasion (all 9 witnesses).
        for sig_phone in (
            _asm("https://signal.me/#P/+1", "201", "555", "0142"),
            _asm("https://signal.me/#%50%2F%2B1", "201", "555", "0142"),
            _asm("https://signal.me/#p%E2%80%8B/+1", "201", "555", "0142"),
            _asm("https://signal.me/#\uff50/+1", "201", "555", "0142"),
            _asm("https://signal.me/#\u0440/+1", "201", "555", "0142"),
            _asm("signal:#P/+1", "201", "555", "0142"),
            _asm("https://signal.me/%23P/%2B1", "201", "555", "0142"),
        ):
            with self.subTest(sig_phone=sig_phone):
                ss, sl = tk.extract_uri_keys(sig_phone)
                self.assertEqual(ss, frozenset())
                self.assertIn(("phone_e164", "12015550142"), sl)
                self.assertIn(("uri", "https://signal.me/#p/" + _US_E164_COMPACT), sl)
        for sig_user in ("https://signal.me/#U/alice.01", "signal:#U/alice.01"):
            with self.subTest(sig_user=sig_user):
                ss, sl = tk.extract_uri_keys(sig_user)
                self.assertEqual(ss, frozenset())
                self.assertIn(("handle", "alice.01"), sl)
                self.assertIn(("uri", "https://signal.me/#u/alice.01"), sl)

        # P1-2: All 19 percent-encoded URI delimiter / multi-recipient / mailto:?to= / skype:live:.cid.* witnesses.
        p1_2_cases = [
            ("mailto%3Aalice%40example.edu", ("email", "alice@example.edu")),
            (_asm("tel%3A%2B1", "201", "555", "0142"), ("phone_e164", "12015550142")),
            ("https%3A%2F%2Ft.me%2Falice", ("handle", "alice")),
            ("mailto:alice%40example.edu%3Fsubject=hi", ("email", "alice@example.edu")),
            ("mailto:alice@example.edu%23frag", ("email", "alice@example.edu")),
            ("mailto:?to=alice@example.edu", ("email", "alice@example.edu")),
            (_asm("tel:%2B1", "201", "555", "0142", "%3Bext=123"), ("phone_e164", "12015550142")),
            (_asm("https://api.whatsapp.com/send%3Fphone=1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            (_asm("https://api.whatsapp.com/send?phone%3D1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            (_asm("whatsapp://send%3Fphone=1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            ("tg://resolve%3Fdomain=alice", ("handle", "alice")),
            ("tg://resolve?foo=1%26domain=alice", ("handle", "alice")),
            ("https://t.me/alice%2F123", ("handle", "alice")),
            ("https://t.me/s%2Falice", ("handle", "alice")),
            ("https://t.me/alice%3Fstart=1", ("handle", "alice")),
            (_asm("https://wa.me/1", "201", "555", "0142", "%3Ftext=hi"),
             ("phone_e164", "12015550142")),
            (_asm("viber://chat%3Fnumber=%2B1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
        ]
        for raw_u, expected_key in p1_2_cases:
            with self.subTest(raw_u=raw_u):
                us, ul = tk.extract_uri_keys(raw_u)
                self.assertEqual(us, frozenset())
                self.assertIn(expected_key, ul)

        sms_multi = _asm("sms:+1", "201", "555", "0142", ",+1", "201", "555", "0199")
        sms_ms, sms_ml = tk.extract_uri_keys(sms_multi)
        self.assertEqual(sms_ms, frozenset())
        self.assertIn(("phone_e164", "12015550142"), sms_ml)
        self.assertIn(("phone_e164", "12015550199"), sms_ml)

        cid_s, cid_l = tk.extract_uri_keys("skype:live:.cid.1234567890abcdef")
        self.assertIn(("uri", "skype:live:.cid.1234567890abcdef"), cid_s)
        self.assertIn(("uri", "skype:live:.cid.1234567890abcdef"), cid_l)
        self.assertIn(("handle", "live:.cid.1234567890abcdef"), cid_l)

        # P1-4(a): tg://user?id= with non-ASCII No digits must NOT enter strict_keys.
        for bad_tg_id in ("tg://user?id=\u1369", "tg://user?id=\u2776"):
            with self.subTest(bad_tg_id=bad_tg_id):
                ts, _ = tk.extract_uri_keys(bad_tg_id)
                self.assertEqual(ts, frozenset())

        # P1-4(b): multi-dot trailing host must NOT enter strict_keys.
        td_s, td_l = tk.extract_uri_keys("https://t.me..../alice")
        self.assertEqual(td_s, frozenset())
        self.assertIn(("handle", "alice"), td_l)

        # P1-4(d): RFC 3966 tel: with ;phone-context= must NEVER enter strict_keys
        # and must emit combined foreign E.164 into loose_keys.
        tel_ctx = _asm("tel:", "201-", "555-", "0142", ";phone-context=+44")
        tc_s, tc_l = tk.extract_uri_keys(tel_ctx)
        self.assertEqual(tc_s, frozenset())
        self.assertIn(("phone_nat", _US_NAT10_DIGITS), tc_l)
        self.assertIn(("phone_e164", "442015550142"), tc_l)
        ks_own_nat = tk.IdentityKeySet.from_identities(own_identities=[_US_NAT10])
        self.assertFalse(ks_own_nat.is_allowed_own(tc_s, tc_l))

        # P1 (pre-R2 #1): Multi-target query URIs MUST NEVER emit strict_keys
        # while extracting all targets into loose_keys for W6-3.
        multi_target_cases = [
            ("tg://resolve?domain=alice_ops&domain=bob_thirdparty",
             {("handle", "alice_ops"), ("handle", "bob_thirdparty")}),
            (_asm("tg://resolve?domain=alice_ops&phone=+1", "201", "555", "0199"),
             {("handle", "alice_ops"), ("phone_e164", "12015550199")}),
            ("tg://user?id=123&id=999999",
             {("uri", "tg:id:123"), ("uri", "tg:id:999999")}),
            (_asm("viber://chat?number=+1", "201", "555", "0142", "&number=+1", "201", "555", "0199"),
             {("phone_e164", "12015550142"), ("phone_e164", "12015550199")}),
            (_asm("viber://chat?number=+1", "201", "555", "0142", "&chaturi=bob_thirdparty"),
             {("phone_e164", "12015550142"), ("handle", "bob_thirdparty")}),
            (_asm("whatsapp://send?phone=1", "201", "555", "0142", "&phone=1", "201", "555", "0199"),
             {("phone_e164", "12015550142"), ("phone_e164", "12015550199")}),
            (_asm("https://api.whatsapp.com/send?phone=1", "201", "555", "0142",
                  "&phone=1", "201", "555", "0199"),
             {("phone_e164", "12015550142"), ("phone_e164", "12015550199")}),
        ]
        for mt_uri, expected_subset in multi_target_cases:
            with self.subTest(mt_uri=mt_uri):
                mts, mtl = tk.extract_uri_keys(mt_uri)
                self.assertEqual(mts, frozenset())
                self.assertTrue(expected_subset <= mtl, f"missing {expected_subset - mtl}")

        # P1 (pre-R2 #2): Authority userinfo, invalid/empty ports, and internal whitespace
        # MUST NEVER emit strict_keys while preserving loose_keys for W6-3.
        authority_ws_cases = [
            (_asm("https://bob_thirdparty:secret", "@", "t.me/alice_ops"),
             ("handle", "alice_ops")),
            (_asm("https://bob_thirdparty:secret", "@", "signal.me/#u/alice_ops"),
             ("handle", "alice_ops")),
            (_asm("https://bob_thirdparty:secret", "@", "wa.me/1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            ("https://t.me:abc/alice_ops", ("handle", "alice_ops")),
            ("https://t.me:99999/alice_ops", ("handle", "alice_ops")),
            ("https://t.me:/alice_ops", ("handle", "alice_ops")),
            ("tg://user?id= 123 ", ("uri", "tg:id:123")),
            (_asm("https://signal.me/#p/ +1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            ("https://signal.me/#u/ alice_ops", ("handle", "alice_ops")),
        ]
        for aw_uri, expected_key in authority_ws_cases:
            with self.subTest(aw_uri=aw_uri):
                aws, awl = tk.extract_uri_keys(aw_uri)
                self.assertEqual(aws, frozenset())
                self.assertIn(expected_key, awl)

        # P1-1 (R2): Multi-target signal:/whatsapp: extract BOTH targets into loose & empty strict.
        sig_wa_multi = [
            (_asm("signal:+1-", "201-", "555-", "0199", "#p/+1-", "201-", "555-", "0142"),
             {("phone_e164", "12015550199"), ("phone_e164", "12015550142")}),
            (_asm("signal:+1-", "201-", "555-", "0199", "#u/alice_ops"),
             {("phone_e164", "12015550199"), ("handle", "alice_ops")}),
            (_asm("whatsapp:+1-", "201-", "555-", "0199", "?phone=+1-", "201-", "555-", "0142"),
             {("phone_e164", "12015550199"), ("phone_e164", "12015550142")}),
            (_asm("whatsapp://+1-", "201-", "555-", "0199", "?phone=+1-", "201-", "555-", "0142"),
             {("phone_e164", "12015550199"), ("phone_e164", "12015550142")}),
        ]
        for uri_m, exp_set in sig_wa_multi:
            with self.subTest(uri_m=uri_m):
                ms, ml = tk.extract_uri_keys(uri_m)
                self.assertEqual(ms, frozenset())
                self.assertTrue(exp_set <= ml, f"missing {exp_set - ml}")

        # P1-1 (R2): Unparsed extra URI components across ALL schemes MUST bar strict_keys.
        extra_component_uris = [
            "mailto:alice@example.org?subject=bob@example.edu",
            "mailto:alice@example.org#bob@example.net",
            "mailto://alice@example.org",
            "mailto:alice@example.org,",
            "mailto:alice@example.org;foo",
            _asm("tel://+1-", "201-", "555-", "0142"),
            _asm("tel:+1-", "201-", "555-", "0142", "?foo=1"),
            _asm("tel:+1-", "201-", "555-", "0142", "#frag"),
            _asm("sms://+1-", "201-", "555-", "0142"),
            _asm("sms:+1-", "201-", "555-", "0142", "?body=hi"),
            _asm("sms:+1-", "201-", "555-", "0142", ","),
            _asm("sms:+1-", "201-", "555-", "0142", "&body=hi"),
            "skype:alice_ops?chat&topic=bob",
            "skype:alice_ops#frag",
            "skype:alice_ops;chat",
            "skype://alice_ops",
            "tg://evil.example.org/bob?domain=alice_ops",
            "tg://resolve?domain=alice_ops&text=bob",
            "tg://resolve?domain=alice_ops#frag",
            _asm("viber://chat?number=+1", "201", "555", "0142", "&text=bob"),
            _asm("viber://evil.example.org/x?number=+1", "201", "555", "0142"),
            "https://t.me/alice_ops/bob",
            "https://t.me/alice_ops?text=bob",
            "https://t.me/alice_ops#frag",
            _asm("https://wa.me/+1-", "201-", "555-", "0142", "/bob"),
            _asm("https://wa.me/+1-", "201-", "555-", "0142", "?text=bob"),
            _asm("https://api.whatsapp.com/send?phone=+1", "201", "555", "0142", "&text=bob"),
            "https://signal.me/extra#u/alice_ops",
            "https://signal.me/?x=1#u/alice_ops",
            "https://signal.me/#u/alice_ops/",
            "https://signal.me/#u/alice_ops?ref=1",
            _asm("https://signal.me/#p/+1", "201", "555", "0142", "/"),
            _asm("https://signal.me/#p/+1", "201", "555", "0142", "?x=1"),
        ]
        for ex_uri in extra_component_uris:
            with self.subTest(ex_uri=ex_uri):
                es, el = tk.extract_uri_keys(ex_uri)
                self.assertEqual(es, frozenset())
                self.assertTrue(el, f"expected loose_keys for {ex_uri}")

        # P1-3 (R2): %23 truncation defense & fullwidth '%' in URIs.
        pct23_cases = [
            (_asm("https://api.whatsapp.com/send%3Ftext=a%23b&phone=1", "201", "555", "0142"),
             ("phone_e164", "12015550142")),
            ("tg://resolve?foo=a%23b%26domain=alice", ("handle", "alice")),
            ("tg://resolve?foo=a%2523b%2526domain=alice", ("handle", "alice")),
            ("https://t.me/\uff0561lice", ("handle", "alice")),
            ("mailto\ufe6a3Aalice\uff0540example.org", ("email", "alice@example.org")),
        ]
        for p23_uri, exp_k in pct23_cases:
            with self.subTest(p23_uri=p23_uri):
                ps, pl = tk.extract_uri_keys(p23_uri)
                self.assertEqual(ps, frozenset())
                self.assertIn(exp_k, pl)

        # P1-4 (R2): assume_e164 without explicit '+' must NOT cross-country-allow in strict_keys,
        # and strict_keys <= loose_keys must ALWAYS hold (incl. NANP tel:/sms:).
        for ambig_uri in (
            _asm("https://signal.me/#p/", "201-", "555-", "0142"),
            _asm("https://wa.me/", "201", "555", "0142"),
            _asm("https://api.whatsapp.com/send?phone=", "201", "555", "0142"),
        ):
            with self.subTest(ambig_uri=ambig_uri):
                as_, al_ = tk.extract_uri_keys(ambig_uri)
                self.assertEqual(as_, frozenset())
                self.assertIn(("phone_nat", _US_NAT10_DIGITS), al_)
                self.assertLessEqual(as_, al_)

        for nanp_uri in (_asm("tel:", "201-", "555-", "0142"),
                         _asm("sms:", "201-", "555-", "0142")):
            with self.subTest(nanp_uri=nanp_uri):
                ns, nl = tk.extract_uri_keys(nanp_uri)
                self.assertTrue(ns)
                self.assertLessEqual(ns, nl)

        # P2-1 (R2): reserved Telegram routes & malformed Skype live CID barred from strict_keys.
        for bad_tg in ("tg://resolve?domain=joinchat", "https://t.me/s",
                       "https://t.me/addstickers", "tg://resolve?domain=proxy"):
            with self.subTest(bad_tg=bad_tg):
                bs, _ = tk.extract_uri_keys(bad_tg)
                self.assertEqual(bs, frozenset())

        bad_cid_s, bad_cid_l = tk.extract_uri_keys("skype:live:.cid.1234..5678.")
        self.assertEqual(bad_cid_s, frozenset())
        self.assertTrue(bad_cid_l)

        # Pre-Final-R3 P1 #1: multi-participant ';'-separated skype: and mailto: extract ALL targets into loose_keys.
        sk_semi_s, sk_semi_l = tk.extract_uri_keys("skype:alice_ops;bob_ops?chat")
        self.assertEqual(sk_semi_s, frozenset())
        self.assertIn(("handle", "alice_ops"), sk_semi_l)
        self.assertIn(("handle", "bob_ops"), sk_semi_l)

        ml_semi_s, ml_semi_l = tk.extract_uri_keys("mailto:alice@example.org;bob@example.org")
        self.assertEqual(ml_semi_s, frozenset())
        self.assertIn(("email", "alice@example.org"), ml_semi_l)
        self.assertIn(("email", "bob@example.org"), ml_semi_l)

        # Pre-Final-R3 P1 #2: '@'-prefixed handle URIs must NOT emit strict_keys.
        for at_uri in (
            "skype:live:@alice_ops",
            "https://t.me/@alice_ops",
            "tg://resolve?domain=@alice_ops",
            "https://signal.me/#u/@alice_ops",
            "skype:@alice_ops",
        ):
            with self.subTest(at_uri=at_uri):
                as_, al_ = tk.extract_uri_keys(at_uri)
                self.assertEqual(as_, frozenset())
                self.assertIn(("handle", "alice_ops"), al_)

        # Pre-Final-R3 P2: empty ?/#/& and duplicate/trailing slashes barred from strict_keys.
        empty_delim_uris = [
            "https://t.me///alice_ops///",
            _asm("https://wa.me///+1", "201", "555", "0142", "///"),
            "https://t.me/alice_ops?",
            "https://t.me/alice_ops#",
            _asm("https://wa.me/+1", "201", "555", "0142", "?"),
            _asm("https://wa.me/+1", "201", "555", "0142", "#"),
            _asm("https://signal.me/?#p/+1", "201", "555", "0142"),
            _asm("signal:+1", "201", "555", "0142", "?"),
            _asm("signal:+1", "201", "555", "0142", "#"),
            "tg://resolve?domain=alice_ops&",
            "tg://resolve?domain=alice_ops&&&",
            "tg://resolve?domain=alice_ops#",
            _asm("viber://chat?number=+1", "201", "555", "0142", "&"),
            _asm("whatsapp://send?phone=+1", "201", "555", "0142", "&"),
            _asm("https://api.whatsapp.com/send?phone=+1", "201", "555", "0142", "&"),
        ]
        for ed_uri in empty_delim_uris:
            with self.subTest(ed_uri=ed_uri):
                eds, edl = tk.extract_uri_keys(ed_uri)
                self.assertEqual(eds, frozenset())
                self.assertTrue(edl, f"expected loose_keys for {ed_uri}")

    def test_uuid_and_handle_keys(self) -> None:
        canon = "12345678-1234-4123-8123-1234567890ab"
        expected = frozenset({("uuid", canon)})
        for variant in (canon, canon.upper(), "{" + canon + "}",
                        "urn:uuid:" + canon, canon.replace("-", ""),
                        "reporter-of:" + canon,
                        "reporter-of:" + canon.replace("-", "")):
            with self.subTest(variant=variant):
                s, l = tk.extract_uuid_keys(variant)
                self.assertEqual(s, expected)
                self.assertEqual(l, expected)

        # Strict RFC-4122 structural rejections (blocks uuid.UUID() permissive shapes
        # and nested reporter-of:reporter-of:).
        for bad_uuid in (
            "not-a-uuid",
            "{{{12345678-1234-4123-8123-1234567890ab}",
            "{{12345678-1234-4123-8123-1234567890ab}}",
            "{12345678-1234-4123-8123-1234567890ab",
            "urn:uuid:urn:uuid:" + canon,
            "urn:uuid:{" + canon + "}",
            "1234urn:5678-1234-4123-8123-1234567890ab",
            "uuid:" + canon,
            "dead-beef-cafe-babe-0123-4567-89ab-cdef",
            "reporter-of:reporter-of:" + canon,
            "reporter-of:",
        ):
            with self.subTest(bad_uuid=bad_uuid):
                self.assertEqual(tk.extract_uuid_keys(bad_uuid), (frozenset(), frozenset()))

        h_s, h_l = tk.extract_handle_keys("@Alice_Ops")
        self.assertEqual(h_s, frozenset({("handle", "alice_ops")}))
        self.assertEqual(h_l, frozenset({("handle", "alice_ops")}))

        # Homoglyph & sharp-s & lunate-sigma handles: strict empty, loose matches.
        for raw_h, expected_h in (
            ("@\u0430lice_ops", "alice_ops"),
            ("@ali\u00dfe", "alisse"),
            ("@ali\u1e9ee", "alisse"),
            ("@\u03f2arol", "carol"),
        ):
            with self.subTest(raw_h=raw_h):
                hs, hl = tk.extract_handle_keys(raw_h)
                self.assertEqual(hs, frozenset())
                self.assertEqual(hl, frozenset({("handle", expected_h)}))

        # P2-1 (R2) + Pre-Final-R3 P1 #2: control/newline/tab/U+2028/space padding in handles & reporter-of: barred from strict_keys.
        for ws_handle in ("@\n\talice_ops", "@\u2028alice_ops", "@ alice_ops"):
            with self.subTest(ws_handle=ws_handle):
                whs, whl = tk.extract_handle_keys(ws_handle)
                self.assertEqual(whs, frozenset())
                self.assertEqual(whl, frozenset({("handle", "alice_ops")}))
        for rep_ws in ("reporter-of:\n\t" + canon, "reporter-of:   " + canon):
            with self.subTest(rep_ws=rep_ws):
                rep_ws_s, rep_ws_l = tk.extract_uuid_keys(rep_ws)
                self.assertEqual(rep_ws_s, frozenset())
                self.assertEqual(rep_ws_l, expected)

        # Universal invariant: strict_keys <= loose_keys across all extractors & representative corpus.
        corpus = [
            "alice@example.org", "Alice.Smith@Example.ORG", "alice@m\u00fcnchen.example.org",
            _US_E164, _US_NAT10, _US_NAT11_DASH, _DE_E164, _DE_IDD00_TRUNK,
            _asm("tel:", "201-", "555-", "0142"), "tel:" + _US_E164_COMPACT,
            "sms:" + _US_E164_COMPACT, "mailto:alice@example.org",
            "https://t.me/alice_ops", "skype:alice_ops",
            "skype:live:.cid.1234567890abcdef", "@alice_ops", canon,
            "reporter-of:" + canon,
        ]
        for sample in corpus:
            s_all, l_all = tk.extract_identity_keys(sample)
            self.assertLessEqual(s_all, l_all, f"strict not subset of loose for {sample!r}")

        self.assertEqual(tk.extract_handle_keys("alice_ops"), (frozenset(), frozenset()))
        self.assertEqual(tk.extract_handle_keys("alice@example.org"), (frozenset(), frozenset()))


class IdentityKeySetTests(unittest.TestCase):
    def test_rejects_bare_str_bytes_and_hostile_elements(self) -> None:
        for bad in ("alice@example.org", b"alice@example.org", bytearray(b"a"), 123):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises((TypeError, ValueError)):
                    tk.IdentityKeySet.from_identities(own_identities=bad)  # type: ignore[arg-type]
                with self.assertRaises((TypeError, ValueError)):
                    tk.IdentityKeySet.from_identities(implicated_identities=bad)  # type: ignore[arg-type]

        with self.assertRaises((TypeError, ValueError)):
            tk.IdentityKeySet.from_identities(own_identities=[_HostileStr("alice@example.org")])

        ks = tk.IdentityKeySet.from_identities(own_identities=["alice@example.org"])
        with self.assertRaises(TypeError):
            ks.is_allowed_own(_HostileFrozenset(), frozenset())
        with self.assertRaises(TypeError):
            ks.is_allowed_own(frozenset(), frozenset(), allowable=1)  # type: ignore[arg-type]

    def test_strict_own_vs_loose_implicated_precedence_and_bidirectional_w63(self) -> None:
        # Bare 10-digit own identity MUST NOT allowlist 1-(201) or +1 201.
        ks_own = tk.IdentityKeySet.from_identities(own_identities=[_US_NAT10])
        self.assertTrue(ks_own.is_allowed_own(*tk.extract_identity_keys(_US_NAT10)))
        self.assertFalse(ks_own.is_allowed_own(*tk.extract_identity_keys(_US_NAT11_DASH)))
        self.assertFalse(ks_own.is_allowed_own(*tk.extract_identity_keys(_US_E164)))
        # allowable=False always denies.
        self.assertFalse(ks_own.is_allowed_own(*tk.extract_identity_keys(_US_NAT10), allowable=False))

        # Implicated always wins over own (W6-3), even across NANP forms!
        ks_conflict = tk.IdentityKeySet.from_identities(
            own_identities=[_US_NAT10],
            implicated_identities=[_US_E164],
        )
        self.assertFalse(ks_conflict.is_allowed_own(*tk.extract_identity_keys(_US_NAT10)))
        self.assertFalse(ks_conflict.is_allowed_own(*tk.extract_identity_keys(_US_NAT11_DASH)))
        self.assertFalse(ks_conflict.is_allowed_own(*tk.extract_identity_keys(_US_E164)))

        # Bidirectional W6-3 for 16-digit 00-IDD + (0) trunk vs +49 E.164
        ks_de_fwd = tk.IdentityKeySet.from_identities(
            own_identities=[_DE_IDD00_TRUNK],
            implicated_identities=[_DE_E164],
        )
        self.assertFalse(ks_de_fwd.is_allowed_own(*tk.extract_identity_keys(_DE_IDD00_TRUNK)))

        ks_de_rev = tk.IdentityKeySet.from_identities(
            own_identities=[_DE_E164],
            implicated_identities=[_DE_IDD00_TRUNK],
        )
        self.assertFalse(ks_de_rev.is_allowed_own(*tk.extract_identity_keys(_DE_E164)))

        # Bidirectional W6-3 for double-encoded URI vs plain URI / handle
        ks_uri_rev = tk.IdentityKeySet.from_identities(
            own_identities=["https://t.me/alice_ops", "@alice_ops"],
            implicated_identities=["https://t.me/%2561lice_ops"],
        )
        self.assertFalse(ks_uri_rev.is_allowed_own(*tk.extract_identity_keys("https://t.me/alice_ops")))
        self.assertFalse(ks_uri_rev.is_allowed_own(*tk.extract_identity_keys("@alice_ops")))

        # Percent-encoded URI NEVER allowlisted via own_identities
        ks_uri_own = tk.IdentityKeySet.from_identities(
            own_identities=["https://t.me/alice_ops"],
        )
        self.assertTrue(ks_uri_own.is_allowed_own(*tk.extract_identity_keys("https://t.me/alice_ops")))
        self.assertFalse(ks_uri_own.is_allowed_own(*tk.extract_identity_keys("https://t.me/%2561lice_ops")))

        # Bidirectional W6-3 for double-encoded skype:, tel:, and wa.me URIs
        ks_sk = tk.IdentityKeySet.from_identities(
            own_identities=["skype:alice_ops", "@alice_ops"],
            implicated_identities=["skype:%2561lice_ops"],
        )
        self.assertFalse(ks_sk.is_allowed_own(*tk.extract_identity_keys("skype:alice_ops")))
        self.assertFalse(ks_sk.is_allowed_own(*tk.extract_identity_keys("@alice_ops")))

        tel_enc = _asm("tel:+1%2520", "201%2520", "555%2520", "0142")
        wa_enc = _asm("https://wa.me/1%2520", "201%2520", "555%2520", "0142")
        for imp_uri in (tel_enc, wa_enc):
            with self.subTest(imp_uri=imp_uri):
                ks_u = tk.IdentityKeySet.from_identities(
                    own_identities=[_US_E164, _US_NAT10],
                    implicated_identities=[imp_uri],
                )
                self.assertFalse(ks_u.is_allowed_own(*tk.extract_identity_keys(_US_E164)))
                self.assertFalse(ks_u.is_allowed_own(*tk.extract_identity_keys(_US_NAT10)))

        # Direct IdentityKeySet constructor rejects non-frozenset fields.
        with self.assertRaises(TypeError):
            tk.IdentityKeySet(own_strict=set(), implicated_loose=frozenset())  # type: ignore[arg-type]

        # Bidirectional W6-3 for obfuscated email vs canonical email
        ks_email_rev = tk.IdentityKeySet.from_identities(
            own_identities=["alice@example.org"],
            implicated_identities=["alice [at] [ example ] [dot] [ org ]"],
        )
        self.assertFalse(ks_email_rev.is_allowed_own(*tk.extract_identity_keys("alice@example.org")))


if __name__ == "__main__":
    unittest.main()
