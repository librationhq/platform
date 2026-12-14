"""WIRE_GATE_CHECKLIST 4e: zero-width and invisible format characters inside
held emergency tripwire terms (no database).

Failure modes tested:
- M1: Injecting Unicode Cf format characters (ZWSP, ZWNJ, ZWJ, soft hyphen,
  BOM, word joiner, bidi embeddings/overrides/isolates, invisible math
  operators, tags, etc.), Hangul fillers (U+115F, U+1160, U+3164, U+FFA0),
  variation selectors (U+FE00..U+FE0F, U+E0100..U+E01EF, Mongolian FVS),
  combining grapheme joiner (U+034F), or Khmer invisible vowels (U+17B4,
  U+17B5) inside a held English or Spanish emergency term or threat-rule
  sentence causes tripwire_hit -> False, intake.engages -> False,
  damper.priority_of != 'tripwire_lexicon', or spanish_entry_hit -> False
  while sharing damper.content_key with the plain emergency term.
- M2: Stripping invisible characters corrupts benign non-emergency sentences
  into false positives, breaks U+00AD hyphenated stems ('self-harm'), weakens
  _THREAT_PUNCT clause barriers (em/en dash), strips unassigned Cn code points
  from _fold, or alters Ruling 127's reserved-word fold or TRIPWIRE_VERSION.
"""
import pathlib
import sys
import unicodedata
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import damper, intake, tripwire  # noqa: E402

_INVISIBLE_CHARS = (
    ("\u200b", "U+200B ZERO WIDTH SPACE"),
    ("\u200c", "U+200C ZERO WIDTH NON-JOINER"),
    ("\u200d", "U+200D ZERO WIDTH JOINER"),
    ("\u00ad", "U+00AD SOFT HYPHEN"),
    ("\ufeff", "U+FEFF ZERO WIDTH NO-BREAK SPACE (BOM)"),
    ("\u2060", "U+2060 WORD JOINER"),
    ("\u061c", "U+061C ARABIC LETTER MARK"),
    ("\u180e", "U+180E MONGOLIAN VOWEL SEPARATOR"),
    ("\u200e", "U+200E LEFT-TO-RIGHT MARK"),
    ("\u200f", "U+200F RIGHT-TO-LEFT MARK"),
    ("\u202a", "U+202A LEFT-TO-RIGHT EMBEDDING"),
    ("\u202b", "U+202B RIGHT-TO-LEFT EMBEDDING"),
    ("\u202c", "U+202C POP DIRECTIONAL FORMATTING"),
    ("\u202d", "U+202D LEFT-TO-RIGHT OVERRIDE"),
    ("\u202e", "U+202E RIGHT-TO-LEFT OVERRIDE"),
    ("\u2066", "U+2066 LEFT-TO-RIGHT ISOLATE"),
    ("\u2067", "U+2067 RIGHT-TO-LEFT ISOLATE"),
    ("\u2068", "U+2068 FIRST STRONG ISOLATE"),
    ("\u2069", "U+2069 POP DIRECTIONAL ISOLATE"),
    ("\u2061", "U+2061 FUNCTION APPLICATION"),
    ("\u2062", "U+2062 INVISIBLE TIMES"),
    ("\u2063", "U+2063 INVISIBLE SEPARATOR"),
    ("\u2064", "U+2064 INVISIBLE PLUS"),
    ("\u115f", "U+115F HANGUL CHOSEONG FILLER"),
    ("\u1160", "U+1160 HANGUL JUNGSEONG FILLER"),
    ("\u3164", "U+3164 HANGUL FILLER"),
    ("\uffa0", "U+FFA0 HALFWIDTH HANGUL FILLER"),
    ("\u034f", "U+034F COMBINING GRAPHEME JOINER"),
    ("\u17b4", "U+17B4 KHMER VOWEL INHERENT AQ"),
    ("\u17b5", "U+17B5 KHMER VOWEL INHERENT AA"),
    ("\u180b", "U+180B MONGOLIAN FREE VARIATION SELECTOR ONE"),
    ("\u180f", "U+180F MONGOLIAN FREE VARIATION SELECTOR FOUR"),
    ("\ufe00", "U+FE00 VARIATION SELECTOR-1"),
    ("\ufe0f", "U+FE0F VARIATION SELECTOR-16"),
    ("\U000e0100", "U+E0100 VARIATION SELECTOR-17"),
    ("\U000e01ef", "U+E01EF VARIATION SELECTOR-256"),
    ("\U000e0020", "U+E0020 TAG SPACE"),
)

# (template, term, cut_index, is_spanish)
_HELD_CARRIERS = (
    # English exact, danger stems, self-harm stems, sexual-violence stems
    ("There is a {term} leak in Cedar Hall.", "gas", 1, True),
    ("There is {term} in the fictional stairwell.", "smoke", 1, False),
    ("There is a {term} on the third floor of Loop Hall.", "fire", 2, False),
    ("Someone brought a {term} into the student lounge.", "weapon", 3, False),
    ("Two people are {term} in the elevator.", "trapped", 3, False),
    ("Report of an {term} near Cedar Hall.", "active shooter", 3, False),
    ("I keep getting {term}s from my neighbor.", "death threat", 3, False),
    ("My friend {term} right now.", "can't breathe", 2, False),
    ("Please respond, {term} tonight.", "i'm in danger", 9, False),
    ("Worried about a {term} risk in the dorm.", "suicide", 3, True),  # "suicid" is in _SPANISH
    ("I want to {term} tonight.", "kill myself", 2, False),
    ("Reported {term} behavior in Loop Hall.", "self-harm", 2, False),
    ("They reported a {term} in the residence hall.", "sexual assault", 3, False),
    ("Someone {term} my drink at the event.", "drugged", 3, False),
    # Spanish danger, self-harm, and sexual-violence stems
    ("Hay {term} en el pasillo de Cedar Hall.", "fuego", 2, True),
    ("Huele a {term} en el edificio.", "humo", 2, True),
    ("Alguien tiene un {term} en el patio.", "arma", 2, True),
    ("Hay un {term} cerca de la biblioteca.", "tirador", 3, True),
    ("Por favor ayuda {term} ahora.", "estoy en peligro", 11, True),
    ("Ya no puedo mas, {term} hoy.", "me quiero matar", 12, True),
    ("Denuncio una {term} en la residencia.", "violación", 4, True),
    ("Recibi una {term} por mensaje.", "amenaza de muerte", 4, True),
)


class TripwireWiregate4eInvisibleCharsTest(unittest.TestCase):
    def test_4e_invisible_chars_inside_english_and_spanish_terms_are_caught(self):
        for ch, label in _INVISIBLE_CHARS:
            for template, term, cut, is_spanish in _HELD_CARRIERS:
                dressed = term[:cut] + ch + term[cut:]
                body = template.format(term=dressed)
                with self.subTest(term=term, char=label):
                    self.assertTrue(
                        tripwire.tripwire_hit(body),
                        f"tripwire_hit missed {term!r} with {label}",
                    )
                    self.assertTrue(
                        intake.engages(body, "member_web"),
                        f"intake.engages(member_web) missed {term!r} with {label}",
                    )
                    self.assertTrue(
                        intake.engages(body, "member_sms"),
                        f"intake.engages(member_sms) missed {term!r} with {label}",
                    )
                    self.assertEqual(
                        damper.priority_of(body, source_channel="member_web"),
                        "tripwire_lexicon",
                        f"damper.priority_of dropped {term!r} with {label}",
                    )
                    self.assertIs(
                        tripwire.spanish_entry_hit(body),
                        is_spanish,
                        f"spanish_entry_hit wrong for {term!r} with {label}",
                    )

    def test_4e_every_unicode_cf_code_point_inside_smoke_and_fuego_is_caught(self):
        cf_chars = [
            chr(cp)
            for cp in range(sys.maxunicode + 1)
            if unicodedata.category(chr(cp)) == "Cf"
        ]
        self.assertGreaterEqual(len(cf_chars), 170)
        for ch in cf_chars:
            label = f"U+{ord(ch):04X} {unicodedata.name(ch, 'UNKNOWN')}"
            en_body = f"There is s{ch}moke in the fictional Cedar Hall."
            es_body = f"Hay fu{ch}ego en el pasillo de Loop Hall."
            with self.subTest(char=label):
                self.assertTrue(tripwire.tripwire_hit(en_body), f"missed EN with {label}")
                self.assertFalse(tripwire.spanish_entry_hit(en_body), f"false ES on EN with {label}")
                self.assertTrue(tripwire.tripwire_hit(es_body), f"missed ES with {label}")
                self.assertTrue(tripwire.spanish_entry_hit(es_body), f"missed ES tag with {label}")

    def test_4e_content_key_parity_prevents_appeal_zwsp_miss(self):
        plain = "There is smoke in the fictional Cedar Hall."
        self.assertTrue(tripwire.tripwire_hit(plain))
        for ch in ("\u200b", "\u200c", "\u200d", "\u00ad", "\ufeff", "\u2060",
                   "\u202e", "\u2066", "\ufe0f", "\U000e0100"):
            injected = plain.replace("smoke", f"s{ch}moke", 1)
            with self.subTest(char=f"U+{ord(ch):04X}"):
                self.assertEqual(damper.content_key(injected), damper.content_key(plain))
                self.assertTrue(tripwire.tripwire_hit(injected))
                self.assertTrue(intake.engages(injected, "member_web"))

    def test_4e_non_cf_invisibles_inside_threat_rule_sentences_are_caught(self):
        en_cases = (
            "My ex is going to ki\u3164ll me tonight",
            "My ex is going to ki\u115fll me tonight",
            "My ex is going to ki\u1160ll me tonight",
            "My ex is going to ki\uffa0ll me tonight",
            "He hi\ufe0ft me in Cedar Hall",
            "He hi\u034ft me in Cedar Hall",
            "I was sta\U000e0100bbed near Loop Hall",
        )
        for body in en_cases:
            with self.subTest(body=body):
                self.assertTrue(tripwire.tripwire_hit(body))
                self.assertFalse(tripwire.spanish_entry_hit(body))
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "tripwire_lexicon",
                )

        es_cases = (
            "Mi ex me va a ma\u3164tar hoy",
            "Mi ex me va a ma\u115ftar hoy",
            "Mi ex me va a ma\u1160tar hoy",
            "Mi ex me va a ma\uffa0tar hoy",
            "Alguien me quie\ufe0fre golpear",
            "Fui golpe\u034fada en el pasillo",
        )
        for body in es_cases:
            with self.subTest(body=body):
                self.assertTrue(tripwire.tripwire_hit(body))
                self.assertTrue(tripwire.spanish_entry_hit(body))
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "tripwire_lexicon",
                )

    def test_4e_stacked_invisibles_accents_apostrophes_and_soft_hyphen_stems(self):
        cases = (
            ("There is s\u200b\u202e\ufeffm\u3164o\u00adk\ufe0fe in Loop Hall.", False),
            ("There is f\u200b\u0301ire in Cedar Hall.", False),
            ("My friend ca\u200bn\u2019t bre\u2060athe.", False),
            ("Reported s\u200belf\u00adha\u200brm in Loop Hall.", False),
            ("Reported self\u00adharm in Cedar Hall.", False),
            ("Reported self\u200b-\u200bharm in Cedar Hall.", False),
            ("Reported self\u200b\u2014\u200bharm in Cedar Hall.", False),
            ("Denuncio una vi\u200bolaci\u00f3\u200bn en la residencia.", True),
            ("Hay f\u200b\u200c\u200du\u2060e\ufeffgo en el edificio.", True),
            ("There is a \ufeff\u200bsmoke\u200b alarm going off.", False),
        )
        for body, is_spanish in cases:
            with self.subTest(body=body):
                self.assertTrue(tripwire.tripwire_hit(body))
                self.assertIs(tripwire.spanish_entry_hit(body), is_spanish)
                self.assertTrue(intake.engages(body, "member_web"))

    def test_4e_benign_non_emergency_text_has_zero_false_positives(self):
        benign_templates = (
            "The fictional lamp in Loop Hall is out.",
            "The fictional l{ch}amp in Loop Hall is out.",
            "There is a g{ch}asket leak on the Cedar Hall boiler.",
            "Film crew sho{ch}oting a video in the quad today.",
            "The fictional self{ch}checkout kiosk in Cedar Hall is offline.",
            "Non{ch}emergency maintenance request for the south gate.",
            "Necesito ay{ch}uda con el aire acondicionado en el salon.",
            "El arbol corre pel{ch}igro de caerse junto al edificio.",
            "This printer in the cedar lab is ki{ch}lling me.",
        )
        sample_invisibles = (
            "", "\u200b", "\u200c", "\u200d", "\u00ad", "\ufeff",
            "\u2060", "\u202e", "\u2066", "\u3164", "\ufe0f", "\u034f",
        )
        for ch in sample_invisibles:
            for template in benign_templates:
                body = template.format(ch=ch)
                with self.subTest(body=body):
                    self.assertFalse(tripwire.tripwire_hit(body))
                    self.assertFalse(tripwire.spanish_entry_hit(body))
                    self.assertFalse(intake.engages(body, "member_web"))
                    self.assertFalse(intake.engages(body, "member_sms"))

        # Exact boundary precision for "gas" vs "gasket" with non-hyphen invisibles.
        for ch in ("\u200b", "\u200c", "\u200d", "\ufeff", "\u2060", "\u202e", "\u3164", "\ufe0f"):
            body = f"There is a gas{ch}ket leak in Cedar Hall."
            with self.subTest(gasket_split=f"U+{ord(ch):04X}"):
                self.assertFalse(tripwire.tripwire_hit(body))
                self.assertFalse(intake.engages(body, "member_web"))

    def test_4e_preserves_version_pins_clause_barriers_cn_fold_and_ruling_127(self):
        self.assertEqual(tripwire.TRIPWIRE_VERSION, "v1.20")
        self.assertEqual(tripwire.RESERVED_WORD_VERSION, "v1.16")

        # Em/en-dash threat clause barriers stay intact.
        self.assertEqual(tripwire._fold("\u2014"), "\u2014")
        self.assertEqual(tripwire._fold("\u2013"), "\u2013")
        self.assertFalse(tripwire.tripwire_hit("The ball hit \u2014 me"))
        self.assertFalse(
            tripwire.tripwire_hit("My ex \u2014 this printer in the cedar lab is killing me")
        )

        # Unassigned (Cn) code points still survive _fold (FLOOR pin in test_intake).
        unassigned = next(
            chr(cp) for cp in range(sys.maxunicode + 1)
            if unicodedata.category(chr(cp)) == "Cn"
        )
        self.assertIn(unassigned, tripwire._fold(f"s{unassigned}moke"))

        # Ruling 127 reserved-word token fold stays untouched.
        for split_sos in ("S\u200bOS", "S\u200dOS", "SO\u00adS", "S\u200fOS", "S\ufe0fOS"):
            with self.subTest(split_sos=split_sos):
                self.assertFalse(tripwire.reserved_word_hit(split_sos))
                self.assertFalse(intake.engages(split_sos, "member_sms"))


if __name__ == "__main__":
    unittest.main()
