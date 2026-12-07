"""Issue #2293: Unicode hyphens and dashes in tripwire lexicon matching (no database).

Failure modes tested:
- M1: Unicode hyphens/dashes (all Unicode 16.0 Pd Dash_Punctuation code points,
  U+00AD SOFT HYPHEN, and U+2212 MINUS SIGN) break hyphenated lexicon stems
  ('self-harm', 'non-consensual'), causing tripwire_hit -> False,
  intake.engages -> False, and damper.priority_of -> 'normal' (or
  'lep_low_confidence') instead of 'tripwire_lexicon'.
- M2: Normalizing dashes weakens _THREAT_PUNCT clause barriers (U+2014 em-dash,
  U+2013 en-dash) or turns ASCII '-' into a clause barrier in _threat_words().
- M3: Dash normalization causes false positives on benign hyphenated words,
  separated clauses, glued prefixes, Spanish-entry detection, or reserved words.
"""
import pathlib
import sys
import unicodedata
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import damper, intake, tripwire  # noqa: E402

_UNICODE_DASHES = (
    ("\u00ad", "U+00AD SOFT HYPHEN"),
    ("\u058a", "U+058A ARMENIAN HYPHEN"),
    ("\u05be", "U+05BE HEBREW PUNCTUATION MAQAF"),
    ("\u1400", "U+1400 CANADIAN SYLLABICS HYPHEN"),
    ("\u1806", "U+1806 MONGOLIAN TODO SOFT HYPHEN"),
    ("\u2010", "U+2010 HYPHEN"),
    ("\u2011", "U+2011 NON-BREAKING HYPHEN"),
    ("\u2012", "U+2012 FIGURE DASH"),
    ("\u2013", "U+2013 EN DASH"),
    ("\u2014", "U+2014 EM DASH"),
    ("\u2015", "U+2015 HORIZONTAL BAR"),
    ("\u2212", "U+2212 MINUS SIGN"),
    ("\u2e17", "U+2E17 DOUBLE OBLIQUE HYPHEN"),
    ("\u2e1a", "U+2E1A HYPHEN WITH DIAERESIS"),
    ("\u2e3a", "U+2E3A TWO-EM DASH"),
    ("\u2e3b", "U+2E3B THREE-EM DASH"),
    ("\u2e40", "U+2E40 DOUBLE HYPHEN"),
    ("\u2e5d", "U+2E5D OBLIQUE HYPHEN"),
    ("\u301c", "U+301C WAVE DASH"),
    ("\u3030", "U+3030 WAVY DASH"),
    ("\u30a0", "U+30A0 KATAKANA-HIRAGANA DOUBLE HYPHEN"),
    ("\ufe31", "U+FE31 PRESENTATION FORM FOR VERTICAL EM DASH"),
    ("\ufe32", "U+FE32 PRESENTATION FORM FOR VERTICAL EN DASH"),
    ("\ufe58", "U+FE58 SMALL EM DASH"),
    ("\ufe63", "U+FE63 SMALL HYPHEN-MINUS"),
    ("\uff0d", "U+FF0D FULLWIDTH HYPHEN-MINUS"),
    ("\U00010d6e", "U+10D6E GARAY HYPHEN"),
    ("\U00010ead", "U+10EAD YEZIDI HYPHENATION MARK"),
)

_ALL_DASHES = (("-", "U+002D HYPHEN-MINUS"),) + _UNICODE_DASHES

_HYPHENATED_CARRIERS = {
    "self-harm": "I am worried about a friend and {term} tonight in Cedar Hall.",
    "non-consensual": "They reported {term} contact in the residence hall tonight.",
}


class TripwireUnicodeHyphensTest(unittest.TestCase):
    def test_2293_every_hyphenated_lexicon_stem_is_covered(self):
        lexicon = (
            tripwire._EXACT
            + tripwire._STEMS
            + tripwire._SELF_HARM_STEMS
            + tripwire._SEXUAL_VIOLENCE_STEMS
        )
        hyphenated = sorted({t for t in lexicon if "-" in t})
        self.assertEqual(
            hyphenated,
            sorted(_HYPHENATED_CARRIERS),
            "a hyphenated stem was added or removed from tripwire.py; "
            "add a carrier sentence for it here",
        )

    def test_2293_unicode_hyphens_and_dashes_hit_tripwire_intake_and_damper(self):
        for stem, template in _HYPHENATED_CARRIERS.items():
            for dash, label in _ALL_DASHES:
                term = stem.replace("-", dash)
                body = template.format(term=term)
                with self.subTest(stem=stem, dash=label):
                    self.assertTrue(
                        tripwire.tripwire_hit(body),
                        f"tripwire_hit missed {stem!r} with {label}",
                    )
                    self.assertTrue(
                        intake.engages(body, "member_web"),
                        f"intake.engages(member_web) missed {stem!r} with {label}",
                    )
                    self.assertTrue(
                        intake.engages(body, "member_sms"),
                        f"intake.engages(member_sms) missed {stem!r} with {label}",
                    )
                    self.assertEqual(
                        damper.priority_of(body, source_channel="member_web"),
                        "tripwire_lexicon",
                        f"damper.priority_of dropped {stem!r} with {label}",
                    )
                    self.assertEqual(
                        damper.priority_of(body),
                        "tripwire_lexicon",
                        f"damper.priority_of(default channel) dropped {stem!r} with {label}",
                    )

    def test_2293_unicode_dashes_preserve_case_inflection_and_combining_fold(self):
        cases = (
            "SELF\u2014HARM reported in Loop Hall",
            "NON\u2013CONSENSUAL contact in Cedar Hall",
            "Student mentioned self\u2010harming behavior in the dorm",
            "Incident involved non\u2212consensually shared photos",
            "Mentioned self\u2014\u0301harm after the meeting",
        )
        for body in cases:
            with self.subTest(body=body):
                self.assertTrue(tripwire.tripwire_hit(body))
                self.assertTrue(intake.engages(body, "member_web"))
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "tripwire_lexicon",
                )

    def test_2293_threat_punct_clause_barriers_remain_intact(self):
        self.assertIn("\u2014", tripwire._THREAT_PUNCT)
        self.assertIn("\u2013", tripwire._THREAT_PUNCT)
        self.assertNotIn("-", tripwire._THREAT_PUNCT)
        self.assertEqual(tripwire._fold("\u2014"), "\u2014")
        self.assertEqual(tripwire._fold("\u2013"), "\u2013")

        # Em-dash and en-dash still break threat clauses in _threat_words().
        for dash, label in (("\u2014", "em-dash"), ("\u2013", "en-dash")):
            with self.subTest(dash=label):
                en_text = f"The ball hit {dash} me"
                words, barrier = tripwire._threat_words(en_text)
                self.assertEqual(words, ["the", "ball", "hit", "me"])
                self.assertTrue(barrier[3], f"{label} lost clause barrier in English")
                self.assertFalse(tripwire.tripwire_hit(en_text))

                es_text = f"Mi ex me {dash} va a matar"
                self.assertFalse(tripwire.tripwire_hit(es_text))

                # E1: em/en-dash clears earlier person word before "is killing me".
                e1_text = f"My ex {dash} this printer in the cedar lab is killing me"
                self.assertFalse(tripwire.tripwire_hit(e1_text))

        # ASCII hyphen is still NOT a clause barrier in _threat_words().
        hyphen_text = "My ex-boyfriend is killing me"
        words, barrier = tripwire._threat_words(hyphen_text)
        self.assertEqual(words, ["my", "ex", "boyfriend", "is", "killing", "me"])
        self.assertFalse(any(barrier))
        self.assertTrue(tripwire.tripwire_hit(hyphen_text))

    def test_2293_negative_controls_and_boundaries_have_zero_false_positives(self):
        benign_stems = (
            "self{d}checkout",
            "self{d}service",
            "non{d}alcoholic",
            "non{d}stop",
            "non{d}emergency",
        )
        for dash, label in _ALL_DASHES:
            for pattern in benign_stems:
                body = f"The fictional {pattern.format(d=dash)} kiosk in Cedar Hall is offline."
                with self.subTest(body=body, dash=label):
                    self.assertFalse(tripwire.tripwire_hit(body))
                    self.assertFalse(intake.engages(body, "member_web"))

        separated_and_glued = (
            "self \u2014 completely unrelated clause \u2014 harm",
            "non \u2013 completely unrelated clause \u2013 consensual",
            "self \u2014 harm",
            "non \u2013 consensual",
            "myself\u2014harm",
            "anon\u2013consensual",
        )
        for body in separated_and_glued:
            with self.subTest(body=body):
                self.assertFalse(tripwire.tripwire_hit(body))
                self.assertFalse(intake.engages(body, "member_web"))

        # English hyphenated stems with Unicode dashes never flip Spanish reply.
        for dash, label in _ALL_DASHES:
            with self.subTest(spanish_check=label):
                self.assertFalse(tripwire.spanish_entry_hit(f"self{dash}harm"))
                self.assertFalse(tripwire.spanish_entry_hit(f"non{dash}consensual"))

        # Reserved-word rule stays untouched for dash-split forms.
        self.assertFalse(tripwire.reserved_word_hit("9\u20141\u20141"))
        self.assertFalse(tripwire.reserved_word_hit("S\u2013O\u2013S"))

    def test_2293_every_unicode_pd_plus_soft_hyphen_and_minus_hits(self):
        pd_chars = [
            chr(cp)
            for cp in range(sys.maxunicode + 1)
            if unicodedata.category(chr(cp)) == "Pd"
        ]
        self.assertGreaterEqual(len(pd_chars), 27)
        all_dash_chars = pd_chars + ["\u00ad", "\u2212"]
        for ch in all_dash_chars:
            label = f"U+{ord(ch):04X} {unicodedata.name(ch, 'UNKNOWN')}"
            for stem, template in _HYPHENATED_CARRIERS.items():
                body = template.format(term=stem.replace("-", ch))
                with self.subTest(stem=stem, dash=label):
                    self.assertTrue(
                        tripwire.tripwire_hit(body),
                        f"tripwire_hit missed {stem!r} with {label}",
                    )
                    self.assertTrue(
                        intake.engages(body, "member_web"),
                        f"intake.engages(member_web) missed {stem!r} with {label}",
                    )
                    self.assertEqual(
                        damper.priority_of(body, source_channel="member_web"),
                        "tripwire_lexicon",
                        f"damper.priority_of dropped {stem!r} with {label}",
                    )


if __name__ == "__main__":
    unittest.main()
