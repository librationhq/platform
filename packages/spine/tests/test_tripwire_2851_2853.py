"""Issues #2851 and #2853: tripwire stretched E1 / passive-threaten and
Unicode Me / class-0 Mn mark-splitting defects (no database).

Failure modes tested:
- #2851-M1: E1 ("printer is killing me") suppression checked all stretched
  variants via `among(i - 1, _THREAT_E1_BE_EN)` including the zero-run prefix
  `word[:k]`. Stretched cries like "help meee killing me" ("meee" -> "m") and
  "stop sooo killing me" ("sooo" -> "s") matched single-letter contractions in
  `_THREAT_E1_BE_EN` and were silently suppressed.
- #2851-M2: English passive check treated every act form ending in "ed"/"en"
  as a past participle, misclassifying the active base infinitive "threaten"
  (past participle "threatened") as passive and falsely triggering emergency
  engagement on benign reports like "I was going to threaten to cancel my
  parking permit".
- #2851-M3: `_stretched()` appended empty string "" for any single-letter run
  of length >= 3 (k == 0), polluting `variants[i]`.
- #2853-M1: Neither `_fold()` (combining != 0 only) nor `_drop_format()` (Cf,
  11 `_EXTRA_INVISIBLE`, Variation Selectors) stripped Unicode `Me` enclosing
  marks (all 13 have combining == 0, e.g. U+20DD) or class-0 `Mn` nonspacing
  marks (e.g. U+07A6, U+0901, U+0E31), allowing any of them to split emergency
  keywords and threat-rule verbs across lexicon and threat-rule paths.
- #2853-M2: Stripping `Me`/`Mn` marks must not create false positives on benign
  English, Spanish, or non-Latin (Arabic, Devanagari, Thai, Hebrew, CJK, French)
  text, must preserve exact-word boundary precision ("gas\\u20ddket"), and must
  preserve Ruling 127's reserved-word token fold, em/en-dash clause barriers,
  unassigned Cn survival in `_fold`, and version pins.
"""
import pathlib
import sys
import unicodedata
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import damper, intake, tripwire  # noqa: E402


class Tripwire2851StretchedE1AndPassiveTest(unittest.TestCase):
    def test_2851_stretched_cries_before_killing_me_are_not_suppressed_by_e1(self):
        held_cases = (
            ("help meee killing me", "kill"),
            ("stop sooo killing me", "kill"),
            ("please maaa killing me", "kill"),
            ("stop saaa killing me", "kill"),
            ("help myyy killing me", "kill"),
            ("help meee murdering me", "murder"),
            ("stop sooo killin me", "kill"),
        )
        for body, act in held_cases:
            with self.subTest(body=body):
                self.assertTrue(
                    tripwire.tripwire_hit(body),
                    f"tripwire_hit suppressed {body!r}",
                )
                self.assertIn(
                    ("sender_after", act, "en"),
                    tripwire.threat_reasons(body),
                )
                self.assertTrue(intake.engages(body, "member_web"))
                self.assertTrue(intake.engages(body, "member_sms"))
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "tripwire_lexicon",
                )
                self.assertFalse(tripwire.spanish_entry_hit(body))

        # E1 still lets go figurative non-person phrasing (plain and stretched be).
        for benign in (
            "This printer in the cedar lab is killing me",
            "This printer in the cedar lab isss killing me",
            "The heat in Loop Hall was killing me",
            "The heat in Loop Hall wasss killing me",
            "That printer's killing me",
        ):
            with self.subTest(benign=benign):
                self.assertFalse(tripwire.tripwire_hit(benign))
                self.assertFalse(intake.engages(benign, "member_web"))

        # Person word earlier in clause still overrides E1.
        self.assertTrue(tripwire.tripwire_hit("My ex is killing me"))
        self.assertTrue(tripwire.tripwire_hit("My ex isss killing me"))

    def test_2851_active_infinitive_threaten_is_not_misclassified_as_passive(self):
        # Verbatim #2851 sentence where "my" sits within the 3-word sender_after
        # window: must never emit the spurious passive reason.
        for with_my in (
            "I was going to threaten to cancel my parking permit",
            "I was going to threatennn to cancel my parking permit",
        ):
            with self.subTest(with_my=with_my):
                self.assertNotIn(
                    ("passive", "threaten", "en"),
                    tripwire.threat_reasons(with_my),
                )

        # Verbatim #2851 and sibling sentences without a sender token in window:
        # must emit no threat reasons and must not engage intake.
        benign_cases = (
            "I was about to threaten a formal complaint about the heater",
            "I was going to threaten to cancel the parking permit",
            "We were ready to threaten a complaint about the Cedar Hall boiler",
            "I got close to threaten a grievance over the broken lock",
            "I was about to threatennn a formal complaint about the heater",
        )
        for body in benign_cases:
            with self.subTest(body=body):
                self.assertEqual(tripwire.threat_reasons(body), ())
                self.assertFalse(tripwire.tripwire_hit(body))
                self.assertFalse(intake.engages(body, "member_web"))
                self.assertFalse(intake.engages(body, "member_sms"))

        # No English act's active base infinitive triggers passive unless it is
        # explicitly a bare participle (hit, hurt, beat, shot).
        bare = set(tripwire._THREAT_BARE_PARTICIPLES_EN)
        for act in tripwire._THREAT_ACTS_EN:
            if act in bare:
                continue
            body = f"I was going to {act} the broken chair in Loop Hall"
            with self.subTest(base_act=act):
                self.assertEqual(
                    tripwire.threat_reasons(body),
                    (),
                    f"active base infinitive {act!r} falsely fired passive",
                )

        # True passive "threatened" and active "threaten me" still hold.
        held_passive = (
            ("I was threatened outside Loop Hall", ("passive", "threaten", "en")),
            ("We were threatened in Cedar Hall", ("passive", "threaten", "en")),
            ("I got threatened near the stairwell", ("passive", "threaten", "en")),
            ("I've been threatened all week", ("passive", "threaten", "en")),
            ("I was threateneddd outside Loop Hall", ("passive", "threaten", "en")),
            ("I was beaten outside Loop Hall", ("passive", "beat", "en")),
            ("I was beat outside Loop Hall", ("passive", "beat", "en")),
            ("I was grabbed by the neck", ("passive", "grab … by the neck / throat / hair", "en")),
            ("They threaten me every night", ("sender_after", "threaten", "en")),
        )
        for body, expected_reason in held_passive:
            with self.subTest(held=body):
                self.assertTrue(tripwire.tripwire_hit(body))
                self.assertIn(expected_reason, tripwire.threat_reasons(body))
                self.assertTrue(intake.engages(body, "member_web"))

    def test_2851_stretched_never_emits_empty_variant_for_single_letter_runs(self):
        for word in ("aaa", "aaaa", "mmm", "sss", "iiii"):
            with self.subTest(word=word):
                variants = tripwire._stretched(word)
                self.assertNotIn("", variants)
                self.assertEqual(variants, (word, word[0], word[0] * 2))

        # Multi-letter words retain the zero-run variant for trailing junk letters.
        self.assertEqual(tripwire._stretched("merrr"), ("merrr", "mer", "merr", "me"))
        self.assertEqual(tripwire._stretched("killl"), ("killl", "kil", "kill", "ki"))
        self.assertTrue(tripwire.tripwire_hit("KILL MERRR"))


class Tripwire2853UnicodeMarksTest(unittest.TestCase):
    def test_2853_enclosing_mark_verbatim_emergency_cases_are_caught(self):
        cases = (
            ("f\u20ddire in east hall", False),
            ("su\u20ddicide", True),  # "suicid" is in _SPANISH
            ("he is k\u20ddilling me", False),
            ("mi ex me va a m\u20ddatar", True),
            ("f\u20ddire in hallway", False),
        )
        for body, is_spanish in cases:
            with self.subTest(body=body):
                self.assertTrue(
                    tripwire.tripwire_hit(body),
                    f"tripwire_hit missed {body!r}",
                )
                self.assertTrue(intake.engages(body, "member_web"))
                self.assertTrue(intake.engages(body, "member_sms"))
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "tripwire_lexicon",
                )
                self.assertIs(tripwire.spanish_entry_hit(body), is_spanish)

    def test_2853_every_unicode_me_enclosing_mark_is_stripped(self):
        me_chars = [
            chr(cp)
            for cp in range(sys.maxunicode + 1)
            if unicodedata.category(chr(cp)) == "Me"
        ]
        self.assertEqual(len(me_chars), 13)
        for ch in me_chars:
            label = f"U+{ord(ch):04X} {unicodedata.name(ch, 'UNKNOWN')}"
            with self.subTest(char=label):
                en_lex = f"f{ch}ire in Cedar Hall"
                es_lex = f"hay fu{ch}ego en el pasillo"
                en_threat = f"he is k{ch}illing me"
                es_threat = f"mi ex me va a m{ch}atar"

                self.assertTrue(tripwire.tripwire_hit(en_lex), f"EN lexicon missed {label}")
                self.assertFalse(tripwire.spanish_entry_hit(en_lex))
                self.assertTrue(intake.engages(en_lex, "member_web"))

                self.assertTrue(tripwire.tripwire_hit(es_lex), f"ES lexicon missed {label}")
                self.assertTrue(tripwire.spanish_entry_hit(es_lex))

                self.assertTrue(tripwire.tripwire_hit(en_threat), f"EN threat missed {label}")
                self.assertFalse(tripwire.spanish_entry_hit(en_threat))

                self.assertTrue(tripwire.tripwire_hit(es_threat), f"ES threat missed {label}")
                self.assertTrue(tripwire.spanish_entry_hit(es_threat))

    def test_2853_every_class_zero_mn_nonspacing_mark_is_stripped(self):
        # Representative class-0 Mn marks called out in #2853.
        for ch, label in (
            ("\u07a6", "U+07A6 THAANA ABAFILI"),
            ("\u0901", "U+0901 DEVANAGARI SIGN CANDRABINDU"),
            ("\u0e31", "U+0E31 THAI CHARACTER MAI HAN-AKAT"),
        ):
            self.assertEqual(unicodedata.category(ch), "Mn")
            self.assertEqual(unicodedata.combining(ch), 0)
            for body, is_spanish in (
                (f"f{ch}ire in east hall", False),
                (f"su{ch}icide", True),
                (f"he is k{ch}illing me", False),
                (f"mi ex me va a m{ch}atar", True),
            ):
                with self.subTest(char=label, body=body):
                    self.assertTrue(tripwire.tripwire_hit(body))
                    self.assertTrue(intake.engages(body, "member_web"))
                    self.assertEqual(
                        damper.priority_of(body, source_channel="member_web"),
                        "tripwire_lexicon",
                    )
                    self.assertIs(tripwire.spanish_entry_hit(body), is_spanish)

        # Exhaustive sweep over every class-0 Mn mark in the live Unicode table.
        mn0_chars = [
            chr(cp)
            for cp in range(sys.maxunicode + 1)
            if unicodedata.category(chr(cp)) == "Mn"
            and unicodedata.combining(chr(cp)) == 0
        ]
        self.assertGreaterEqual(len(mn0_chars), 1000)
        for ch in mn0_chars:
            label = f"U+{ord(ch):04X}"
            en_lex = f"f{ch}ire in Cedar Hall"
            es_lex = f"hay fu{ch}ego en el pasillo"
            en_threat = f"he is k{ch}illing me"
            es_threat = f"mi ex me va a m{ch}atar"
            with self.subTest(char=label):
                self.assertTrue(tripwire.tripwire_hit(en_lex), f"EN lexicon missed {label}")
                self.assertFalse(tripwire.spanish_entry_hit(en_lex))
                self.assertTrue(tripwire.tripwire_hit(es_lex), f"ES lexicon missed {label}")
                self.assertTrue(tripwire.spanish_entry_hit(es_lex))
                self.assertTrue(tripwire.tripwire_hit(en_threat), f"EN threat missed {label}")
                self.assertFalse(tripwire.spanish_entry_hit(en_threat))
                self.assertTrue(tripwire.tripwire_hit(es_threat), f"ES threat missed {label}")
                self.assertTrue(tripwire.spanish_entry_hit(es_threat))

    def test_2853_benign_multilingual_text_and_invariants_remain_intact(self):
        benign_bodies = (
            # Exact-word boundary precision: "gas" must NOT fire inside "gasket".
            "There is a gas\u20ddket leak in Cedar Hall.",
            "There is a gas\u0901ket leak in Cedar Hall.",
            "There is a gas\u0e31ket leak in Cedar Hall.",
            "The fictional l\u20ddamp in Loop Hall is out.",
            "This printer in the cedar lab is k\u20ddilling me.",
            "Necesito ay\u0901uda con el aire en Cedar Hall.",
            # Non-Latin scripts with native Mn marks (Arabic, Hindi, Thai, Hebrew, CJK, French).
            "المصباح في القاعة معطل اليوم ولا يعمل بشكل صحيح.",
            "कैंपस हॉल में पानी का नल ठीक से काम नहीं कर रहा है।",
            "ไฟในห้องสมุดชั้นสองดับตั้งแต่เมื่อวานนี้",
            "המנורה במסדרון בבניין לא עובדת היום.",
            "走廊里的灯坏了，请维修人员来看一下。",
            "La lumière dans le couloir est cassée depuis hier.",
        )
        for body in benign_bodies:
            with self.subTest(body=body):
                self.assertFalse(tripwire.tripwire_hit(body))
                self.assertFalse(tripwire.spanish_entry_hit(body))
                self.assertFalse(intake.engages(body, "member_web"))
                self.assertFalse(intake.engages(body, "member_sms"))

        # Version pins, em/en-dash clause barriers, Cn fold survival, and Ruling 127.
        self.assertEqual(tripwire.TRIPWIRE_VERSION, "v1.20")
        self.assertEqual(tripwire.RESERVED_WORD_VERSION, "v1.16")
        self.assertEqual(tripwire._fold("\u2014"), "\u2014")
        self.assertEqual(tripwire._fold("\u2013"), "\u2013")
        self.assertFalse(tripwire.tripwire_hit("The ball hit \u2014 me"))
        self.assertFalse(tripwire.reserved_word_hit("S\ufe0fOS"))
        unassigned = next(
            chr(cp) for cp in range(sys.maxunicode + 1)
            if unicodedata.category(chr(cp)) == "Cn"
        )
        self.assertIn(unassigned, tripwire._fold(f"s{unassigned}moke"))


if __name__ == "__main__":
    unittest.main()
