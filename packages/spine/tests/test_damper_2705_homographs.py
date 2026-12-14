"""Issue #2705 · #2509 regression in `intake/damper.py` W5-P2 LEP ordering.

PR #2509 added Norwegian/Danish (`NO/DA`) and Dutch (`NL`) homograph support
to `_LANG_HOMOGRAPHS` and `_NON_EN_STRONG`, but left four high-frequency
closed-class cross-language homographs inside `_EN_STRONG`:
  - `for`   (NO/DA/SV)
  - `her`   (NO/DA/DE/TR)
  - `over`  (NO/DA/NL/SV)
  - `under` (NO/DA/SV)

Because `_EN_STRONG` overrides both `_NON_EN_STRONG` tie-breaks and the
0.15 English-ratio floor, unaccented ASCII-typed NO/DA, NL, TR, SV, and DE
campus reports collapsed to `normal` instead of `lep_low_confidence`.

All tests drive the public entry point `damper.priority_of` with zero DB.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import damper  # noqa: E402


class Damper2705HomographsTest(unittest.TestCase):
    def test_norwegian_danish_reports_with_for_her_over_under_stay_in_lep_lane(self):
        cases = [
            "Lyset virker ikke her i gangen for tiden",
            "Lyset mangler her i gangen for tiden",
            "Vann lekker under gulvet over hele gangen",
            "Doren sitter fast her under trappen i bygget",
            "Vandet lober over gulvet her for tiden",
            "Lyset virker ikke her over trappen i bygget",
            "Det lekker vann under vasken i kjelleren",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "lep_low_confidence",
                )

    def test_dutch_reports_with_over_stay_in_lep_lane(self):
        cases = [
            "Water loopt over de vloer op",
            "Water loopt over vloer in gang twee",
            "Er is water over de vloer",
            "De lamp hangt los over de trap",
            "Even kijken of water over vloer loopt",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "lep_low_confidence",
                )

    def test_turkish_reports_with_her_stay_in_lep_lane(self):
        cases = [
            "Her katta elektrik kesildi bina karanlik",
            "Her odada su sizintisi var bakin",
            "Bina icinde her lambada sorun cikiyor",
            "Koridorda her kapi kilitli kaldi bugun",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "lep_low_confidence",
                )

    def test_swedish_and_german_reports_with_homographs_stay_in_lep_lane(self):
        cases = [
            # Swedish (unaccented)
            "Vatten rinner under dorren i korridoren",
            "Vatten rinner in under dorren i hallen",
            "Lampan fungerade inte for lang tid",
            "Vatten flodar over golvet i korridoren idag",
            "Vi kommer inte in for dorren ar last",
            # German (unaccented)
            "Wasser tropft von oben her in Flur 2",
            "Licht flackert hin her am Eingang Nord",
            "Wasser laeuft her an Wand vorbei",
            "Licht im Flur geht her aus",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "lep_low_confidence",
                )

    def test_english_reports_using_for_her_over_under_stay_normal(self):
        cases = [
            "The light is broken for her under the stairs over by the hall",
            "Please check the pipe under the sink in Aspen Hall.",
            "Water is spilling over the floor in Cedar Hall.",
            "We have been waiting for a repair in Aspen Hall.",
            "She locked her keys inside room 204 in Aspen Hall.",
            "Need a key for room 204 in Aspen Hall.",
            "Water is leaking for hours in Aspen Hall.",
            "Water is leaking under a sink in Aspen Hall.",
            "The door has been broken for over two days now.",
            "Elevator is stuck for over ten minutes in Cedar Hall.",
            "I saw her in Aspen Hall near the stairs.",
            "Water is leaking over a drain in Cedar Hall.",
            "Key needed for room on third floor.",
            "The door locked for her by mistake in Aspen Hall.",
            "A door is locked for her in Aspen Hall.",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "normal",
                )

    def test_word_table_invariants_for_2705_homographs(self):
        demoted = frozenset({"for", "her", "over", "under"})
        for word in demoted:
            self.assertNotIn(word, damper._EN_STRONG)
            self.assertIn(word, damper._EN_WEAK)
        for lang_set in damper._LANG_HOMOGRAPHS:
            self.assertTrue(
                lang_set <= damper._EN_WEAK,
                f"{lang_set - damper._EN_WEAK} not in _EN_WEAK",
            )
        # NO/DA covers all four demoted homographs alongside at/by/i
        self.assertTrue(
            any(
                {"at", "by", "for", "her", "i", "over", "under"} <= lang
                for lang in damper._LANG_HOMOGRAPHS
            )
        )
        # NL covers `over` alongside existing NL homographs
        self.assertTrue(
            any(
                {"in", "is", "over", "was"} <= lang
                for lang in damper._LANG_HOMOGRAPHS
            )
        )
        # DE covers `her` alongside existing DE homographs
        self.assertTrue(
            any(
                {"am", "an", "her", "in", "was"} <= lang
                for lang in damper._LANG_HOMOGRAPHS
            )
        )
        # SV covers `for`, `i`, `in`, `over`, `under`
        self.assertTrue(
            any(
                {"for", "i", "in", "over", "under"} <= lang
                for lang in damper._LANG_HOMOGRAPHS
            )
        )
        # TR covers `her`
        self.assertTrue(
            any("her" in lang for lang in damper._LANG_HOMOGRAPHS)
        )


if __name__ == "__main__":
    unittest.main()
