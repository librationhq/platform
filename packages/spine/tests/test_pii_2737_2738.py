"""Red-first regression witnesses for #2738 and #2737 in `packages/spine/pii.py`.

- #2738 (P0): zero-width format, bidi-mark, default-ignorable, lone-surrogate,
  private-use, and noncharacter code points plus fullwidth/small `@` and
  NFKC-confusable ASCII characters must never bypass `non_fictional_pii()`,
  `addresses_a_person()`, or `assert_no_person_data()`.
- #2737 (P1): `ALLOWED_PHONE` must reject `+11` / `+1-1-` prefixes and
  unbalanced parentheses, and `PHONE` must not truncate extended or prefixed
  multi-group numbers down into an `ALLOWED_PHONE` match.

Fictional data only: every non-fictional contact and non-dialable phone
spelling in this module is assembled at run time from fragments so no literal
violates `test_fictional_register` or `test_dialable_fictional_numbers`.
"""
from __future__ import annotations

import pathlib
import sys
import time
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import pii  # noqa: E402


def _asm(*parts: str) -> str:
    return "".join(parts)


def _to_fullwidth(text: str) -> str:
    out = []
    for ch in text:
        code = ord(ch)
        if 0x21 <= code <= 0x7E:
            out.append(chr(code + 0xFEE0))
        else:
            out.append(ch)
    return "".join(out)


# Representative code points spanning every invisible/ignorable class for #2738.
_INVISIBLE_CHARS: tuple[tuple[str, str], ...] = (
    ("zwsp_U+200B", "\u200b"),
    ("zwnj_U+200C", "\u200c"),
    ("zwj_U+200D", "\u200d"),
    ("lrm_U+200E", "\u200e"),
    ("rlm_U+200F", "\u200f"),
    ("alm_U+061C", "\u061c"),
    ("bom_U+FEFF", "\ufeff"),
    ("shy_U+00AD", "\u00ad"),
    ("wj_U+2060", "\u2060"),
    ("rlo_U+202E", "\u202e"),
    ("lri_U+2066", "\u2066"),
    ("tag_lang_U+E0001", "\U000e0001"),
    ("tag_sp_U+E0020", "\U000e0020"),
    ("cgj_U+034F", "\u034f"),
    ("vs1_U+FE00", "\ufe00"),
    ("vs16_U+FE0F", "\ufe0f"),
    ("vss_start_U+E0100", "\U000e0100"),
    ("vss_end_U+E01EF", "\U000e01ef"),
    ("hangul_cho_U+115F", "\u115f"),
    ("hangul_jung_U+1160", "\u1160"),
    ("hangul_fill_U+3164", "\u3164"),
    ("hangul_hw_U+FFA0", "\uffa0"),
    ("khmer_aq_U+17B4", "\u17b4"),
    ("khmer_aa_U+17B5", "\u17b5"),
    ("mong_fvs1_U+180B", "\u180b"),
    ("mong_fvs2_U+180C", "\u180c"),
    ("mong_fvs3_U+180D", "\u180d"),
    ("mong_mvs_U+180E", "\u180e"),
    ("mong_fvs4_U+180F", "\u180f"),
    ("res_di_U+2065", "\u2065"),
    ("res_di_U+FFF0", "\ufff0"),
    ("res_di_U+E0000", "\U000e0000"),
    ("res_di_U+E01F0", "\U000e01f0"),
    ("surrogate_hi_U+D800", "\ud800"),
    ("surrogate_lo_U+DC00", "\udc00"),
    ("surrogate_end_U+DFFF", "\udfff"),
    ("pua_bmp_start_U+E000", "\ue000"),
    ("pua_bmp_end_U+F8FF", "\uf8ff"),
    ("pua_p15_U+F0000", "\U000f0000"),
    ("pua_p16_U+10FFFD", "\U0010fffd"),
    ("nonchar_U+FDD0", "\ufdd0"),
    ("nonchar_U+FDEF", "\ufdef"),
    ("nonchar_U+FFFE", "\ufffe"),
    ("nonchar_U+FFFF", "\uffff"),
    ("nonchar_U+1FFFE", "\U0001fffe"),
    ("nonchar_U+1FFFF", "\U0001ffff"),
    ("nonchar_U+10FFFE", "\U0010fffe"),
    ("nonchar_U+10FFFF", "\U0010ffff"),
)


class Pii2738InvisibleAndConfusableTest(unittest.TestCase):
    """#2738: invisible/ignorable/surrogate/PUA/nonchar & NFKC confusables."""

    def test_invisible_chars_cannot_split_non_fictional_email(self):
        for label, ch in _INVISIBLE_CHARS:
            for pos, sample in (
                ("before_at", _asm("alice", ch, "@", "realcampus", ".test")),
                ("after_at", _asm("alice", "@", ch, "realcampus", ".test")),
                ("inside_domain", _asm("alice", "@", "real", ch, "campus.test")),
                ("before_tld", _asm("alice", "@", "realcampus.", ch, "test")),
            ):
                with self.subTest(char=label, pos=pos):
                    self.assertEqual(pii.non_fictional_pii(sample), ["email"])
                    self.assertTrue(pii.addresses_a_person(sample))
                    with self.assertRaises(pii.PersonalDataInPrompt) as caught:
                        pii.assert_no_person_data({"u2": f"reach {sample}"}, [])
                    self.assertIn("email", str(caught.exception))
                    self.assertNotIn("realcampus", str(caught.exception))

    def test_invisible_chars_cannot_split_non_fictional_phone(self):
        samples = (
            ("zwsp", "\u200b"),
            ("lrm", "\u200e"),
            ("alm", "\u061c"),
            ("bom", "\ufeff"),
            ("shy", "\u00ad"),
            ("wj", "\u2060"),
            ("cgj", "\u034f"),
            ("vs16", "\ufe0f"),
            ("vss", "\U000e0100"),
            ("hangul_cho", "\u115f"),
            ("hangul_fill", "\u3164"),
            ("hangul_hw", "\uffa0"),
            ("mong_fvs1", "\u180b"),
            ("surrogate", "\ud800"),
            ("pua", "\ue000"),
            ("nonchar_fdd0", "\ufdd0"),
            ("nonchar_ffff", "\uffff"),
            ("nonchar_10ffff", "\U0010ffff"),
        )
        for label, ch in samples:
            for fmt, number in (
                ("nanp_dashed", _asm("+1-212-", ch, "555-9999")),
                ("e164", _asm("+1415", ch, "8675309")),
                ("bare_ten", _asm("415", ch, "8675309")),
            ):
                with self.subTest(char=label, fmt=fmt):
                    self.assertEqual(pii.non_fictional_pii(number), ["phone"])
                    self.assertTrue(pii.addresses_a_person(number))
                    with self.assertRaises(pii.PersonalDataInPrompt) as caught:
                        pii.assert_no_person_data({}, [f"cb:{number}"])
                    self.assertIn("phone", str(caught.exception))
                    self.assertNotIn("867", str(caught.exception))
                    self.assertNotIn("9999", str(caught.exception))

    def test_invisible_chars_inside_fictional_contacts_still_address_a_person(self):
        for label, sample in (
            ("fictional_email_zwsp", _asm("alice", "\u200b", "@example.edu")),
            ("fictional_email_surrogate", _asm("alice", "\ud800", "@example.edu")),
            ("fictional_email_fullwidth_at", _asm("alice", "\uff20", "example.edu")),
            ("fictional_email_small_at", _asm("alice", "\ufe6b", "example.edu")),
            ("fictional_local_zwsp", _asm("555", "\u200b", "-0142")),
            ("fictional_local_surrogate", _asm("555", "\ud800", "0142")),
            ("fictional_local_fullwidth", _to_fullwidth(_asm("555", "-", "0142"))),
            ("fictional_nanp_zwsp", _asm("+1-212-", "\u200b", "555", "-0142")),
        ):
            with self.subTest(label=label):
                self.assertTrue(pii.addresses_a_person(sample))
                self.assertEqual(pii.non_fictional_pii(sample), [])

    def test_invisible_and_fullwidth_dialling_uris_still_address_a_person(self):
        for label, sample in (
            ("tel_zwsp", _asm("t", "\u200b", "el:1234")),
            ("sms_cgj", _asm("s", "\u034f", "ms:1234")),
            ("mailto_bom", _asm("m", "\ufeff", "ailto:desk")),
            ("callto_vs16", _asm("call", "\ufe0f", "to:desk")),
            ("tel_surrogate", _asm("t", "\ud800", "el:1234")),
            ("tel_fullwidth", _to_fullwidth("tel:1234")),
            ("mailto_fullwidth", _to_fullwidth("mailto:desk")),
        ):
            with self.subTest(label=label):
                self.assertTrue(pii.addresses_a_person(sample))

    def test_fullwidth_and_small_at_and_ascii_confusables_are_caught(self):
        real_email = _asm("alice", "@", "realcampus", ".test")
        real_phone = _asm("+1", "-", "415", "-", "867", "-", "5309")
        real_e164 = _asm("+1", "415", "867", "5309")
        for label, sample, expected in (
            ("fullwidth_at", _asm("alice", "\uff20", "realcampus", ".test"), ["email"]),
            ("small_at", _asm("alice", "\ufe6b", "realcampus", ".test"), ["email"]),
            ("fullwidth_email", _to_fullwidth(real_email), ["email"]),
            ("fullwidth_phone", _to_fullwidth(real_phone), ["phone"]),
            ("fullwidth_e164", _to_fullwidth(real_e164), ["phone"]),
            ("small_punct_phone", _asm("\ufe621\ufe63", "415\ufe63", "867\ufe63", "5309"), ["phone"]),
            ("nbsp_phone", _asm("+1\u00a0", "415\u00a0", "867\u00a0", "5309"), ["phone"]),
        ):
            with self.subTest(label=label):
                self.assertEqual(pii.non_fictional_pii(sample), expected)
                self.assertTrue(pii.addresses_a_person(sample))
                with self.assertRaises(pii.PersonalDataInPrompt):
                    pii.assert_no_person_data({"u1": sample}, [])

    def test_dual_view_fails_closed_when_either_raw_or_normalized_matches(self):
        cases = (
            ("domain_ext_hidden_by_zwsp", _asm("alice@example.edu", "\u200b", ".evil.test"), ["email"]),
            ("subdomain_laundered_by_zwsp", _asm("alice@real", ".edu", "\u200b", ".example.edu"), ["email"]),
            ("hex_suffix_after_zwsp", _asm("415", "-", "867", "-", "5309", "\u200b", "a"), ["phone"]),
            ("hex_prefix_before_zwsp", _asm("a", "\u200b", "415", "-", "867", "-", "5309"), ["phone"]),
            ("phone_ext_hidden_by_zwsp", _asm("212", "-", "555", "-", "0142", "\u200b", "-9999"), ["phone"]),
            ("phone_prefix_hidden_by_zwsp", _asm("9999-", "\u200b", "212", "-", "555", "-", "0142"), ["phone"]),
        )
        for label, sample, expected in cases:
            with self.subTest(label=label):
                self.assertEqual(pii.non_fictional_pii(sample), expected)
                self.assertTrue(pii.addresses_a_person(sample))

    def test_clean_unicode_prose_has_no_false_positives(self):
        for label, text in (
            ("spanish_accents", "La puerta del edificio Simón Bolívar no cierra bien."),
            ("emoji_zwj_vs16", "Status check \u2705\ufe0f family \U0001f469\u200d\U0001f467"),
            ("math_and_units", "Floor 3 temp 72\u00b0F, area 120 m\u00b2, pressure 10\u00b3 Pa."),
            ("uuid_and_epoch", "00000000-0000-4000-8000-000000000001 ts=1754640300"),
            ("fictional_prose", "Reach ra@example.edu or +12015550134 for demo."),
            ("em_dash_around_fictional", "Reach ra@example.edu \u2014 or 212-555-0134 \u2014 step u1."),
        ):
            with self.subTest(label=label):
                self.assertEqual(pii.non_fictional_pii(text), [])

    def test_combining_marks_controls_dashes_braille_and_unassigned_are_caught(self):
        """P0 #3 regression: Mn/Mc/Me combining marks, non-whitespace C0/C1
        controls, non-ASCII hyphens/dashes/minus, Braille blank U+2800, and
        Cn unassigned code points must never bypass PII/person guards."""
        email_cases = (
            ("mn_after_dot", _asm("alice@example.edu.", "\u0301", "evil.test")),
            ("mc_before_at", _asm("alice", "\u0903", "@", "realcampus", ".test")),
            ("me_keycap_before_at", _asm("alice", "\u20e3", "@", "realcampus", ".test")),
            ("c0_nul", _asm("alice", "\x00", "@", "realcampus", ".test")),
            ("c0_bel", _asm("alice", "\x07", "@", "realcampus", ".test")),
            ("ascii_del", _asm("alice", "\x7f", "@", "realcampus", ".test")),
            ("c1_pad_u0080", _asm("alice", "\u0080", "@", "realcampus", ".test")),
            ("c1_u009f", _asm("alice", "\u009f", "@", "realcampus", ".test")),
            ("braille_blank", _asm("alice", "\u2800", "@", "realcampus", ".test")),
            ("cn_unassigned_u0378", _asm("alice", "\u0378", "@", "realcampus", ".test")),
        )
        for label, sample in email_cases:
            with self.subTest(email=label):
                self.assertEqual(pii.non_fictional_pii(sample), ["email"])
                self.assertTrue(pii.addresses_a_person(sample))
                with self.assertRaises(pii.PersonalDataInPrompt):
                    pii.assert_no_person_data({"u2": f"reach {sample}"}, [])

        phone_cases = (
            ("mn_acute", _asm("415", "\u0301", "-867-", "5309")),
            ("me_keycap", _asm("4", "\ufe0f\u20e3", "15-867-", "5309")),
            ("mc_visarga", _asm("415", "\u0903", "-867-", "5309")),
            ("c0_nul", _asm("415", "\x00", "-867-", "5309")),
            ("ascii_del", _asm("415", "\x7f", "-867-", "5309")),
            ("c1_u0080", _asm("415", "\u0080", "-867-", "5309")),
            ("braille_blank", _asm("415", "\u2800", "-867-", "5309")),
            ("cn_unassigned_u0378", _asm("415", "\u0378", "-867-", "5309")),
            ("hyphen_u2010", _asm("415", "\u2010", "867", "\u2010", "5309")),
            ("nb_hyphen_u2011", _asm("415", "\u2011", "867", "\u2011", "5309")),
            ("figure_dash_u2012", _asm("415", "\u2012", "867", "\u2012", "5309")),
            ("en_dash_u2013", _asm("415", "\u2013", "867", "\u2013", "5309")),
            ("em_dash_u2014", _asm("415", "\u2014", "867", "\u2014", "5309")),
            ("minus_u2212", _asm("415", "\u2212", "867", "\u2212", "5309")),
        )
        for label, sample in phone_cases:
            with self.subTest(phone=label):
                self.assertEqual(pii.non_fictional_pii(sample), ["phone"])
                self.assertTrue(pii.addresses_a_person(sample))
                with self.assertRaises(pii.PersonalDataInPrompt):
                    pii.assert_no_person_data({}, [f"cb:{sample}"])

        uri_cases = (
            ("tel_mn_acute", _asm("t", "\u0301", "el:1234")),
            ("tel_c0_nul", _asm("t", "\x00", "el:1234")),
            ("tel_ascii_del", _asm("t", "\x7f", "el:1234")),
            ("tel_braille_blank", _asm("t", "\u2800", "el:1234")),
            ("tel_cn_u0378", _asm("t", "\u0378", "el:1234")),
            ("local_en_dash", _asm("555", "\u2013", "0142")),
        )
        for label, sample in uri_cases:
            with self.subTest(uri=label):
                self.assertTrue(pii.addresses_a_person(sample))

    def test_subject_access_blanks_ideographic_stops_line_seps_pd_dashes_and_heavy_plus(self):
        """Side-Kick R1 Finding 2 regression (#2738): invisible blanks from
        subject_access_core (U+13441/13442/16FE4/1BC9D/1D159), RFC 3490
        ideographic stops (U+3002/FF61), Zl/Zp (U+2028/2029), Unicode Pd
        dashes + U+2043, and U+2795 Heavy Plus Sign must never bypass PII
        detection."""
        email_cases = (
            ("egypt_full_blank", _asm("alice", "\U00013441", "@", "campus", ".test")),
            ("egypt_half_blank", _asm("alice", "\U00013442", "@", "campus", ".test")),
            ("khitan_blank", _asm("alice", "\U00016fe4", "@", "campus", ".test")),
            ("duployan_blank", _asm("alice", "\U0001bc9d", "@", "campus", ".test")),
            ("musical_blank", _asm("alice", "\U0001d159", "@", "campus", ".test")),
            ("domain_ext_egypt_blank", _asm("alice@example.edu", "\U00013441", ".evil.test")),
            ("ideographic_full_stop", _asm("alice@", "campus", "\u3002", "test")),
            ("halfwidth_ideographic_stop", _asm("alice@", "campus", "\uff61", "test")),
            ("line_sep_u2028", _asm("alice", "\u2028", "@", "campus", ".test")),
            ("para_sep_u2029", _asm("alice", "\u2029", "@", "campus", ".test")),
        )
        for label, sample in email_cases:
            with self.subTest(email=label):
                self.assertEqual(pii.non_fictional_pii(sample), ["email"])
                self.assertTrue(pii.addresses_a_person(sample))
                with self.assertRaises(pii.PersonalDataInPrompt):
                    pii.assert_no_person_data({"u2": f"reach {sample}"}, [])

        phone_cases = (
            ("egypt_full_blank_phone", _asm("201", "\U00013441", "867", "5309")),
            ("egypt_half_blank_phone", _asm("201", "\U00013442", "867", "5309")),
            ("musical_blank_phone", _asm("201", "\U0001d159", "867", "5309")),
            ("line_sep_u2028_phone", _asm("201", "\u2028", "867", "\u2028", "5309")),
            ("para_sep_u2029_phone", _asm("201", "\u2029", "867", "\u2029", "5309")),
            ("horiz_bar_u2015", _asm("201", "\u2015", "867", "\u2015", "5309")),
            ("armenian_hyphen_u058a", _asm("201", "\u058a", "867", "\u058a", "5309")),
            ("hebrew_maqaf_u05be", _asm("201", "\u05be", "867", "\u05be", "5309")),
            ("two_em_dash_u2e3a", _asm("201", "\u2e3a", "867", "\u2e3a", "5309")),
            ("small_em_dash_ufe58", _asm("201", "\ufe58", "867", "\ufe58", "5309")),
            ("hyphen_bullet_u2043", _asm("201", "\u2043", "867", "\u2043", "5309")),
            ("heavy_plus_u2795", _asm("\u2795", "1", "415", "867", "5309")),
        )
        for label, sample in phone_cases:
            with self.subTest(phone=label):
                self.assertEqual(pii.non_fictional_pii(sample), ["phone"])
                self.assertTrue(pii.addresses_a_person(sample))
                with self.assertRaises(pii.PersonalDataInPrompt):
                    pii.assert_no_person_data({}, [f"cb:{sample}"])

        for label, sample in (
            ("tel_egypt_blank", _asm("t", "\U00013441", "el:1234")),
            ("tel_line_sep", _asm("t", "\u2028", "el:1234")),
            ("local_horiz_bar", _asm("555", "\u2015", "0142")),
        ):
            with self.subTest(uri=label):
                self.assertTrue(pii.addresses_a_person(sample))


class Pii2737PhoneBoundaryAndAllowlistTest(unittest.TestCase):
    """#2737: strict `ALLOWED_PHONE` prefixes/parens and non-truncating `PHONE`."""

    def test_allowed_phone_rejects_double_one_and_plus_eleven_prefixes(self):
        bad_prefixes = (
            ("plus11_dashed_full", _asm("+11-", "212-", "555-", "0142")),
            ("plus11_spaced_full", _asm("+11 ", "212 ", "555 ", "0142")),
            ("plus11_dashed_short", _asm("+11-", "555-", "0142")),
            ("plus11_spaced_short", _asm("+11 ", "555 ", "0142")),
            ("plus1_1_dashed_full", _asm("+1-1-", "212-", "555-", "0142")),
            ("plus1_1_dashed_short", _asm("+1-1-", "555-", "0142")),
            ("plus1_1_dotted_full", _asm("+1.1.", "212.", "555.", "0142")),
            ("plus1_1_spaced_full", _asm("+1 1 ", "212 ", "555 ", "0142")),
        )
        for label, number in bad_prefixes:
            with self.subTest(label=label):
                self.assertIsNone(pii.ALLOWED_PHONE.match(number.encode("ascii")))
                self.assertEqual(pii.non_fictional_pii(number), ["phone"])
                with self.assertRaises(pii.PersonalDataInPrompt):
                    pii.assert_no_person_data({"u2": f"call {number}"}, [])

    def test_allowed_phone_rejects_unbalanced_parentheses(self):
        unbalanced = (
            ("open_only_compact", _asm("(212", "555-", "0142")),
            ("open_only_dashed", _asm("(212-", "555-", "0142")),
            ("close_only_spaced", _asm("212) ", "555-", "0142")),
            ("close_only_compact", _asm("212)", "555-", "0142")),
            ("plus1_open_only", _asm("+1 (212-", "555-", "0142")),
            ("plus1_close_only", _asm("+1 212) ", "555-", "0142")),
            ("one_open_only", _asm("1 (212-", "555-", "0142")),
            ("one_close_only", _asm("1 212) ", "555-", "0142")),
        )
        for label, number in unbalanced:
            with self.subTest(label=label):
                self.assertIsNone(pii.ALLOWED_PHONE.match(number.encode("ascii")))

    def test_extended_and_prefixed_numbers_are_never_truncated_into_allowed_phone(self):
        cases = (
            ("plus1_dashed_ext", _asm("+1-", "212-", "555-", "0142", "-9999")),
            ("parens_ext", _asm("(212) ", "555-", "0142", "-9999")),
            ("dashed_ext", _asm("212-", "555-", "0142", "-9999")),
            ("dotted_ext", _asm("212.", "555.", "0142", ".9999")),
            ("one_dashed_ext", _asm("1-", "212-", "555-", "0142", "-9999")),
            ("plus1_spaced_ext", _asm("+1 ", "212 ", "555 ", "0142", " 9999")),
            ("e164_full_ext", _asm("+1", "212", "555", "0142", "-9999")),
            ("e164_short_ext", _asm("+1", "555", "0142", "-9999")),
            ("bare_ten_ext", _asm("212", "555", "0142", "-9999")),
            ("plus44_trunk_dashed", _asm("+44-0-", "212-", "555-", "0142")),
            ("plus44_trunk_parens", _asm("+44 (0) ", "212-", "555-", "0142")),
            ("us_exit_011_44", _asm("011-44-", "212-", "555-", "0142")),
            ("four_digit_prefix", _asm("9999-", "212-", "555-", "0142")),
            ("four_digit_prefix_bare", _asm("9999-", "212", "555", "0142")),
            ("plus44_bare_ten", _asm("+44-", "212", "555", "0142")),
            ("short_single_digit_ext", _asm("+1-", "555-", "0142", "-9")),
            ("short_five_digit_tail", _asm("+1-", "555-", "0142", "9")),
        )
        for label, number in cases:
            with self.subTest(label=label):
                self.assertEqual(pii.non_fictional_pii(number), ["phone"])
                self.assertTrue(pii.addresses_a_person(number))
                with self.assertRaises(pii.PersonalDataInPrompt):
                    pii.assert_no_person_data({"u2": f"reach {number}"}, [])

    def test_valid_fictional_spellings_and_non_phone_ids_remain_clean(self):
        valid_fictional = (
            ("e164_full", "+12125550134"),
            ("e164_short", _asm("+1", "555", "0151")),
            ("plus1_dashed_short", _asm("+1-", "555-", "0142")),
            ("plus1_dashed_full", _asm("+1-", "212-", "555-", "0142")),
            ("plus1_parens", _asm("+1 (212) ", "555-", "0142")),
            ("plus1_spaced", _asm("+1 212 ", "555 ", "0134")),
            ("one_dashed", _asm("1-617-", "555-", "0142")),
            ("one_parens", _asm("1 (617) ", "555-", "0142")),
            ("parens_spaced", _asm("(212) ", "555-", "0199")),
            ("parens_compact", _asm("(212)", "555-", "0199")),
            ("dashed", _asm("212-", "555-", "0134")),
            ("dotted", _asm("212.", "555.", "0134")),
            ("bare_ten", _asm("212", "555", "0134")),
        )
        for label, number in valid_fictional:
            with self.subTest(fictional=label):
                self.assertIsNotNone(pii.ALLOWED_PHONE.match(number.encode("ascii")))
                self.assertEqual(pii.non_fictional_pii(number), [])
                self.assertTrue(pii.addresses_a_person(number))

        prose_and_ids = (
            ("parenthesized_fictional", f"call Campus Safety ({_asm('212-', '555-', '0142')})"),
            ("sentence_dot_fictional", f"dial {_asm('617-', '555-', '0142')}."),
            ("iso_date", "2026-08-02"),
            ("iso_timestamp", "2026-09-30T18:20:00+05:30"),
            ("uuid", "00000000-0000-4000-8000-000000000001"),
            ("version", "version 1.20.0400"),
            ("ticket", "See ticket #2737 and #2738"),
            ("epoch", "1754640300"),
            ("leading_zero", "0123456789"),
        )
        for label, text in prose_and_ids:
            with self.subTest(quiet=label):
                self.assertEqual(pii.non_fictional_pii(text), [])

    def test_hex_suffixed_extensions_never_fail_open_and_scan_is_linear_time(self):
        """P0 #1 & #2 regression: trailing hex letters after an extension must
        never cause PHONE to fail open or backtrack quadratically."""
        for label, sample in (
            ("dashed_ext_hex", _asm("415-", "867-", "5309", "-1a")),
            ("parens_ext_hex", _asm("(415) ", "867-", "5309", "-1a")),
            ("bare_ten_ext_hex", _asm("415", "867", "5309", "-1a")),
            ("fictional_ext_hex", _asm("212-", "555-", "0142", "-1a")),
            ("e164_ext_hex", _asm("+1415", "867", "5309", "-1a")),
        ):
            with self.subTest(label=label):
                self.assertEqual(pii.non_fictional_pii(sample), ["phone"])
                self.assertTrue(pii.addresses_a_person(sample))

        # O(N) scaling check on adversarial repeated-group chain ending in hex.
        chunk = _asm("-", "123", "-", "456", "-", "7890")
        chain = (_asm("212-", "555-", "0142") + chunk * 1600 + "a").encode("ascii")
        # One hit takes the whole chain, so the scan never starts again inside it. (With a hex lookahead after the
        # groups the scan starts again 800 times, and took 44 ms: a limit of 50 ms on a clock let it pass.)
        self.assertEqual(pii.PHONE.findall(chain), [chain[:-1]])
        # Backtracking inside the one hit shows only in time. This is the thread's CPU time (one regex call: no wait,
        # no other thread or process); a linear scan of 8 times the chain takes about 1 ms, a quadratic one seconds.
        long_chain = (_asm("212-", "555-", "0142") + chunk * 12_800 + "a").encode("ascii")
        t0 = time.thread_time()
        hits = pii.PHONE.findall(long_chain)
        elapsed = time.thread_time() - t0
        self.assertEqual(hits, [long_chain[:-1]])
        self.assertLess(elapsed, 0.5, f"PHONE scan took {elapsed:.3f}s of CPU (expected < 0.5s)")
        self.assertEqual(pii.non_fictional_pii(chain.decode("ascii")), ["phone"])

    def test_space_separated_prefixes_and_extensions_are_not_exempted(self):
        """P1 #4 regression: space-separated international/double-1/4-digit
        prefixes and space-separated numeric extensions must not be truncated
        into ALLOWED_PHONE."""
        cases = (
            ("spaced_nanp_ext", _asm("212 ", "555 ", "0142", " 9999")),
            ("dashed_nanp_space_ext", _asm("212-", "555-", "0142", " 9999")),
            ("parens_nanp_space_ext", _asm("(212) ", "555-", "0142", " 9999")),
            ("one_spaced_ext", _asm("1 212 ", "555 ", "0142", " 9999")),
            ("one_dashed_space_ext", _asm("1-212-", "555-", "0142", " 9999")),
            ("plus1_dashed_single_digit_ext", _asm("+1-212-", "555-", "0142", " 9")),
            ("e164_space_ext", _asm("+1212", "555", "0142", " 9999")),
            ("bare_ten_space_ext", _asm("212", "555", "0142", " 9999")),
            ("exit_011_44_spaced", _asm("011 44 ", "212 ", "555 ", "0142")),
            ("exit_011_44_dashed", _asm("011 44 ", "212-", "555-", "0142")),
            ("exit_00_44_spaced", _asm("00 44 ", "212 ", "555 ", "0142")),
            ("exit_011_44_20_spaced", _asm("011 44 20 ", "212 ", "555 ", "0142")),
            ("exit_00_44_20_spaced", _asm("00 44 20 ", "212 ", "555 ", "0142")),
            ("exit_011_44_0_spaced", _asm("011 44 0 ", "212 ", "555 ", "0142")),
            ("exit_00_44_0_spaced", _asm("00 44 0 ", "212 ", "555 ", "0142")),
            ("exit_011_44_trunk_20", _asm("011 44 (0) 20 ", "212 ", "555 ", "0142")),
            ("exit_011_44_20_parens", _asm("011 44 20 ", "(212) ", "555-", "0142")),
            ("exit_011_44_20_bare", _asm("011 44 20 ", "212", "555", "0142")),
            ("exit_011_dot_44", _asm("011.44 ", "212 ", "555 ", "0142")),
            ("exit_00_dot_44", _asm("00.44 ", "212 ", "555 ", "0142")),
            ("four_digit_space_prefix", _asm("9999 ", "212-", "555-", "0142")),
            ("double_one_spaced", _asm("1 1 ", "212 ", "555 ", "0142")),
            ("double_one_dot_compact", _asm("1.1 ", "212 ", "555 ", "0142")),
            ("double_one_dot_spaced", _asm("1. 1 ", "212 ", "555 ", "0142")),
        )
        for label, sample in cases:
            with self.subTest(label=label):
                self.assertEqual(pii.non_fictional_pii(sample), ["phone"])
                self.assertTrue(pii.addresses_a_person(sample))
                with self.assertRaises(pii.PersonalDataInPrompt):
                    pii.assert_no_person_data({"u2": f"reach {sample}"}, [])

        # Numbered lists / sentence-ending years before a fictional number stay clean.
        for label, clean in (
            ("numbered_step_fictional", f"Step 1. {_asm('201-', '555-', '0142')}"),
            ("numbered_item_parens", f"1. {_asm('(201) ', '555-', '0142')}"),
            ("year_period_fictional", f"Updated 2026. {_asm('212-', '555-', '0142')}"),
        ):
            with self.subTest(clean=label):
                self.assertEqual(pii.non_fictional_pii(clean), [])

    def test_tab_slash_ogham_paren_extensions_and_deep_intl_prefixes_are_caught(self):
        """Side-Kick R1 Finding 1 regression (#2737): TAB, slash, Ogham space,
        parenthesized extensions, and 4+-group international prefixes must not
        be truncated into ALLOWED_PHONE."""
        cases = (
            ("tab_plus44", _asm("+44\t", "201-", "555-", "0142")),
            ("tab_plus11", _asm("+11\t", "201-", "555-", "0142")),
            ("tab_double_one", _asm("1\t1\t", "201-", "555-", "0142")),
            ("tab_011_44", _asm("011\t44\t", "201-", "555-", "0142")),
            ("tab_9999_prefix", _asm("9999\t", "201-", "555-", "0142")),
            ("tab_9999_suffix", _asm("201-", "555-", "0142", "\t9999")),
            ("tab_plus1_9999_suffix", _asm("+1-201-", "555-", "0142", "\t9999")),
            ("tab_e164_9999_suffix", _asm("+1201", "555", "0142", "\t9999")),
            ("slash_plus44", _asm("+44/", "201-", "555-", "0142")),
            ("slash_9999_suffix", _asm("201-", "555-", "0142", "/9999")),
            ("slash_011_44", _asm("011/44/", "201-", "555-", "0142")),
            ("paren_9999_suffix", _asm("201-", "555-", "0142", " (9999)")),
            ("deep_00_44_1_2_3", _asm("00 44 1 2 3 ", "201-", "555-", "0142")),
            ("deep_011_44_1_2_3", _asm("011 44 1 2 3 ", "201-", "555-", "0142")),
            ("deep_plus44_1_2_3", _asm("+44 1 2 3 ", "201-", "555-", "0142")),
            ("deep_plus44_20_1_2_3", _asm("+44 20 1 2 3 ", "201-", "555-", "0142")),
            ("ogham_plus44", _asm("+44\u1680", "201-", "555-", "0142")),
            ("ogham_9999_suffix", _asm("201-", "555-", "0142", "\u16809999")),
            ("six_digit_space_ext_dashed", _asm("201-", "555-", "0142", " 123456")),
            ("seven_digit_space_ext_dashed", _asm("201-", "555-", "0142", " 1234567")),
            ("six_digit_space_ext_e164", _asm("+1201", "555", "0142", " 999999")),
            ("six_digit_space_ext_parens", _asm("(201) ", "555-", "0142", " 123456")),
            ("six_digit_space_ext_one_dashed", _asm("1-201-", "555-", "0142", " 123456")),
        )
        for label, sample in cases:
            with self.subTest(label=label):
                self.assertEqual(pii.non_fictional_pii(sample), ["phone"])
                self.assertTrue(pii.addresses_a_person(sample))
                with self.assertRaises(pii.PersonalDataInPrompt):
                    pii.assert_no_person_data({"u2": f"reach {sample}"}, [])

    def test_paired_fictional_numbers_and_ordinary_campus_prose_stay_clean(self):
        """Side-Kick R1 Finding 3 regression: paired lawful fictional phone
        numbers and ordinary campus prose around fictional numbers must never
        false-positive."""
        controls = (
            ("paired_dashed", f"{_asm('201-', '555-', '0140')} {_asm('201-', '555-', '0141')}"),
            ("paired_e164", f"{_asm('+1201', '555', '0140')} {_asm('+1201', '555', '0141')}"),
            ("paired_parens", f"{_asm('(201) ', '555-', '0140')} {_asm('(201) ', '555-', '0141')}"),
            ("paired_plus1_dashed", f"{_asm('+1-201-', '555-', '0140')} {_asm('201-', '555-', '0141')}"),
            ("paired_plus1_spaced", f"{_asm('+1 201 ', '555 ', '0140')} {_asm('201-', '555-', '0141')}"),
            ("paired_plus1_parens", f"{_asm('+1 (201) ', '555-', '0140')} {_asm('201-', '555-', '0141')}"),
            ("prose_24_hours", f"Call {_asm('201-', '555-', '0142')} 24 hours a day."),
            ("prose_plus1_24_hours", f"Call {_asm('+1-201-', '555-', '0142')} 24 hours a day."),
            ("prose_plus1_parens_24_hours", f"Call {_asm('+1 (201) ', '555-', '0142')} 24 hours a day."),
            ("prose_2_times", f"Call {_asm('201-', '555-', '0142')} 2 times if urgent."),
            ("prose_9am_5pm", f"Dial {_asm('201-', '555-', '0142')} 9am-5pm."),
            ("prose_room_4023", f"Room 4023 {_asm('201-', '555-', '0142')} desk."),
            ("prose_in_2026", f"In 2026 {_asm('201-', '555-', '0142')} was tested."),
            ("prose_hall_zip", f"Hall {_asm('201-', '555-', '0142')} 02138"),
            ("prose_plus1_hall_zip", f"Hall {_asm('+1-201-', '555-', '0142')} 02138"),
        )
        for label, text in controls:
            with self.subTest(control=label):
                self.assertEqual(pii.non_fictional_pii(text), [])
                self.assertTrue(pii.addresses_a_person(text))


if __name__ == "__main__":
    unittest.main()
