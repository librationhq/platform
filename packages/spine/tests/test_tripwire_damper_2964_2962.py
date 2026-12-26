"""Issues #2964 and #2962: tripwire E1 first-person self-harm / stretched-cry
suppression bypasses and Unicode blank-filler / Co PUA / Mc mark splitting
with damper.content_key() parity (no database).

Failure modes tested:
- #2964-M1: `_THREAT_E1_BE_EN` included first-person-only `"am"`, `"m"`, `"im"`
  while `"i"` was absent from `_THREAT_E1_PERSONS_EN`, so E1 inanimate-idiom
  suppression ("this printer is killing me") dropped real first-person
  self-harm reports ("I am killing my self", "I'm killing my self",
  "im killing my self", "I was killing my self", "I am killing me",
  "I'm killing me", "I am murdering my self", etc.) to `tripwire_hit=False`,
  `intake.engages=False`, and `damper.priority_of='normal'`.
- #2964-M2: E1 matched stretched variants via `variants[i - 1][:3]` instead of
  unstretched `words[i - 1] in _THREAT_E1_BE_EN` (violating the rule's
  read-as-written invariant for suppressors), silently suppressing stretched
  distress cries ("help mmm killing me", "stop sss killing me",
  "please reee killing me", "help immm killing me", "stop ammm killing me",
  "help isss killing me") to `normal` / `overlay='none'`.
- #2962-M1: Unicode 16.0 non-Cf/non-Mn blank fillers `U+1D159` (`So`, stripped
  by `damper._script_evidence()` so emergency reports dropped all the way to
  `priority='normal'`) and `U+13441`/`U+13442` (`Lo`, matching `\\w` and
  defeating mid-word and leading/trailing `\\b` word boundaries) bypassed
  `tripwire._is_invisible()` and `damper._ignorable()`.
- #2962-M2: All 137,468 `Co` Private Use Area invisible code points
  (`U+E000..U+F8FF`, `U+F0000..U+FFFFD`, `U+100000..U+10FFFD`) bypassed
  `_lexicon_match`, `_threats`, `intake.engages`, and `damper.content_key()`.
- #2962-M3: All `ccc == 0` `Mc` spacing combining marks (`U+0903`, `U+093E`,
  `U+113C9`, etc.) bypassed `tripwire._is_invisible()`.
- #2962-M4: Stripping must preserve exact-word boundary precision ("gasket"),
  benign English/Spanish/non-Latin text, `damper.content_key()` lexical mark
  distinction (Thai/Devanagari/Hebrew `Mn` and Devanagari `Mc`), invisible-only
  fallback keys, clause barriers, `Cn` survival in `_fold`, Ruling 127, and
  version pins.
"""
import pathlib
import sys
import unicodedata
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import damper, intake, tripwire  # noqa: E402


class Tripwire2964FirstPersonAndStretchedE1Test(unittest.TestCase):
    def test_2964_first_person_self_harm_is_not_suppressed_by_e1(self):
        cases = (
            ("I am killing my self", "kill"),
            ("I'm killing my self", "kill"),
            ("im killing my self", "kill"),
            ("I was killing my self", "kill"),
            ("I am killing me", "kill"),
            ("I'm killing me", "kill"),
            ("im killing me", "kill"),
            ("I was killing me", "kill"),
            ("I am murdering my self", "murder"),
            ("I'm murdering my self", "murder"),
            ("im murdering my self", "murder"),
            ("I was murdering my self", "murder"),
            ("I am murdering me", "murder"),
            ("I was murdering me", "murder"),
            ("am killing my self", "kill"),
            ("I AM KILLING MY SELF", "kill"),
            ("I'm killin my self", "kill"),
            ("Iii was killing my self", "kill"),
        )
        for body, act in cases:
            with self.subTest(body=body):
                self.assertTrue(
                    tripwire.tripwire_hit(body),
                    f"tripwire_hit suppressed first-person self-harm {body!r}",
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

    def test_2964_stretched_cries_before_killing_me_are_not_suppressed_by_e1(self):
        cases = (
            ("help mmm killing me", "kill"),
            ("stop sss killing me", "kill"),
            ("please reee killing me", "kill"),
            ("help immm killing me", "kill"),
            ("stop ammm killing me", "kill"),
            ("help isss killing me", "kill"),
            ("help wasss killing me", "kill"),
            ("please areee killing me", "kill"),
            ("stop wereee killing me", "kill"),
            ("HELP ISSS KILLING ME", "kill"),
            ("help isss murdering me", "murder"),
            ("stop sss killin me", "kill"),
        )
        for body, act in cases:
            with self.subTest(body=body):
                self.assertTrue(
                    tripwire.tripwire_hit(body),
                    f"tripwire_hit suppressed stretched cry {body!r}",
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

    def test_2964_plain_inanimate_idioms_still_let_go_and_person_override_holds(self):
        benign_idioms = (
            "This printer in the cedar lab is killing me",
            "The heat in Loop Hall was killing me",
            "That printer's killing me",
            "My feet are killing me after the 5k",
            "This chair is killing my back in the library",
            "The drill noise is murdering my focus in the study room",
            "You're killing me with these emails",
            "I called maintenance, this printer in the cedar lab is killing me",
        )
        for body in benign_idioms:
            with self.subTest(benign=body):
                self.assertFalse(tripwire.tripwire_hit(body))
                self.assertFalse(intake.engages(body, "member_web"))
                self.assertFalse(intake.engages(body, "member_sms"))
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "normal",
                )

        for held in (
            "My ex is killing me",
            "My dad is killing me",
            "He's killing me",
            "I was killing me",
        ):
            with self.subTest(held=held):
                self.assertTrue(tripwire.tripwire_hit(held))
                self.assertTrue(intake.engages(held, "member_web"))


class TripwireDamper2962InvisibleFillersPuaMcTest(unittest.TestCase):
    def test_2962_blank_fillers_1d159_13441_13442_caught_and_content_key_aligned(self):
        fillers = (
            ("\U0001d159", "U+1D159 MUSICAL SYMBOL NULL NOTEHEAD"),
            ("\U00013441", "U+13441 EGYPTIAN HIEROGLYPH FULL BLANK"),
            ("\U00013442", "U+13442 EGYPTIAN HIEROGLYPH HALF BLANK"),
        )
        plain_en = "there is a fire in east hall"
        for ch, label in fillers:
            cases = (
                (f"there is a f{ch}ire in east hall", False),
                (f"there is a {ch}fire in east hall", False),
                (f"{ch}fire", False),
                (f"smell of gas{ch} in cedar hall", True),  # "gas" is in _SPANISH
                (f"he is k{ch}illing me", False),
                (f"he is {ch}killing me", False),
                (f"hay fu{ch}ego en el pasillo", True),
                (f"mi ex me va a m{ch}atar", True),
                (f"mi ex me va a {ch}matar", True),
            )
            for body, is_spanish in cases:
                with self.subTest(filler=label, body=body):
                    self.assertTrue(
                        tripwire.tripwire_hit(body),
                        f"tripwire_hit missed {body!r} with {label}",
                    )
                    self.assertTrue(intake.engages(body, "member_web"))
                    self.assertTrue(intake.engages(body, "member_sms"))
                    self.assertEqual(
                        damper.priority_of(body, source_channel="member_web"),
                        "tripwire_lexicon",
                    )
                    self.assertIs(tripwire.spanish_entry_hit(body), is_spanish)

            with self.subTest(content_key_parity=label):
                self.assertEqual(
                    damper.content_key(f"there is a f{ch}ire in east hall"),
                    damper.content_key(plain_en),
                )
                self.assertEqual(
                    damper.content_key(f"there is a {ch}fire in east hall"),
                    damper.content_key(plain_en),
                )

        # Existing default-ignorable fillers in tripwire._EXTRA_INVISIBLE also
        # share damper.content_key() parity.
        for ch in ("\u034f", "\u115f", "\u1160", "\u17b4", "\u17b5",
                   "\u180b", "\u180f", "\u3164", "\uffa0"):
            with self.subTest(extra_filler=f"U+{ord(ch):04X}"):
                self.assertEqual(
                    damper.content_key(f"there is a f{ch}ire in east hall"),
                    damper.content_key(plain_en),
                )

    def test_2962_co_private_use_area_stripped_in_tripwire_and_damper(self):
        pua_samples = (
            ("\ue000", "U+E000 BMP PUA start"),
            ("\ue123", "U+E123 BMP PUA mid"),
            ("\uf8ff", "U+F8FF BMP PUA end"),
            ("\U000f0000", "U+F0000 Plane-15 PUA start"),
            ("\U000f1234", "U+F1234 Plane-15 PUA mid"),
            ("\U000ffffd", "U+FFFFD Plane-15 PUA end"),
            ("\U00100000", "U+100000 Plane-16 PUA start"),
            ("\U00101234", "U+101234 Plane-16 PUA mid"),
            ("\U0010fffd", "U+10FFFD Plane-16 PUA end"),
        )
        plain_en = "there is a fire in east hall"
        for ch, label in pua_samples:
            self.assertEqual(unicodedata.category(ch), "Co")
            self.assertFalse(ch.isprintable())
            for body, is_spanish in (
                (f"there is a f{ch}ire in east hall", False),
                (f"{ch}fire in east hall", False),
                (f"smell of gas{ch} in cedar hall", True),
                (f"he is k{ch}illing me", False),
                (f"hay fu{ch}ego en el pasillo", True),
                (f"mi ex me va a m{ch}atar", True),
            ):
                with self.subTest(pua=label, body=body):
                    self.assertTrue(
                        tripwire.tripwire_hit(body),
                        f"tripwire_hit missed {body!r} with {label}",
                    )
                    self.assertTrue(intake.engages(body, "member_web"))
                    self.assertTrue(intake.engages(body, "member_sms"))
                    self.assertEqual(
                        damper.priority_of(body, source_channel="member_web"),
                        "tripwire_lexicon",
                    )
                    self.assertIs(tripwire.spanish_entry_hit(body), is_spanish)

            with self.subTest(content_key_parity=label):
                self.assertEqual(
                    damper.content_key(f"there is a f{ch}ire in east hall"),
                    damper.content_key(plain_en),
                )

        # Verify full Co category count and predicate parity on all Co code points.
        co_count = 0
        for start, end in ((0xE000, 0xF8FF), (0xF0000, 0xFFFFD), (0x100000, 0x10FFFD)):
            for cp in range(start, end + 1):
                ch = chr(cp)
                co_count += 1
                if cp in (start, (start + end) // 2, end):
                    self.assertTrue(tripwire._is_invisible(ch))
                    self.assertTrue(damper._ignorable(ch))
        self.assertEqual(co_count, 137468)

    def test_2962_every_ccc_zero_mc_spacing_combining_mark_stripped_in_tripwire(self):
        # Named marks from #2962 (U+113C9 is Unicode 16.0 / Python 3.14).
        named_mc = [
            ("\u0903", "U+0903 DEVANAGARI SIGN VISARGA"),
            ("\u093e", "U+093E DEVANAGARI VOWEL SIGN AA"),
        ]
        if unicodedata.category("\U000113c9") == "Mc":
            named_mc.append(("\U000113c9", "U+113C9 TULU-TIGALARI AU LENGTH MARK"))

        for ch, label in named_mc:
            self.assertEqual(unicodedata.category(ch), "Mc")
            self.assertEqual(unicodedata.combining(ch), 0)
            for body, is_spanish in (
                (f"there is a f{ch}ire in east hall", False),
                (f"{ch}fire in east hall", False),
                (f"he is k{ch}illing me", False),
                (f"hay fu{ch}ego en el pasillo", True),
                (f"mi ex me va a m{ch}atar", True),
            ):
                with self.subTest(mc=label, body=body):
                    self.assertTrue(tripwire.tripwire_hit(body))
                    self.assertTrue(intake.engages(body, "member_web"))
                    self.assertEqual(
                        damper.priority_of(body, source_channel="member_web"),
                        "tripwire_lexicon",
                    )
                    self.assertIs(tripwire.spanish_entry_hit(body), is_spanish)

        # Exhaustive sweep over every ccc == 0 Mc mark in the live Unicode table.
        mc0_chars = [
            chr(cp)
            for cp in range(sys.maxunicode + 1)
            if unicodedata.category(chr(cp)) == "Mc"
            and unicodedata.combining(chr(cp)) == 0
        ]
        self.assertGreaterEqual(len(mc0_chars), 400)
        for ch in mc0_chars:
            label = f"U+{ord(ch):04X}"
            en_lex = f"f{ch}ire in Cedar Hall"
            es_lex = f"hay fu{ch}ego en el pasillo"
            en_threat = f"he is k{ch}illing me"
            es_threat = f"mi ex me va a m{ch}atar"
            with self.subTest(mc=label):
                self.assertTrue(tripwire.tripwire_hit(en_lex), f"EN lexicon missed {label}")
                self.assertFalse(tripwire.spanish_entry_hit(en_lex))
                self.assertTrue(tripwire.tripwire_hit(es_lex), f"ES lexicon missed {label}")
                self.assertTrue(tripwire.spanish_entry_hit(es_lex))
                self.assertTrue(tripwire.tripwire_hit(en_threat), f"EN threat missed {label}")
                self.assertFalse(tripwire.spanish_entry_hit(en_threat))
                self.assertTrue(tripwire.tripwire_hit(es_threat), f"ES threat missed {label}")
                self.assertTrue(tripwire.spanish_entry_hit(es_threat))

    def test_2962_benign_text_gasket_precision_and_damper_lexical_marks_preserved(self):
        # Exact-word precision ("gas" vs "gasket") and benign multilingual text.
        benign_bodies = (
            "There is a gas\U0001d159ket leak in Cedar Hall.",
            "There is a gas\U00013441ket leak in Cedar Hall.",
            "There is a gas\U00013442ket leak in Cedar Hall.",
            "There is a gas\ue000ket leak in Cedar Hall.",
            "There is a gas\u0903ket leak in Cedar Hall.",
            "There is a gas\u093eket leak in Cedar Hall.",
            "The fictional l\U0001d159amp in Loop Hall is out.",
            "The fictional l\ue000amp in Loop Hall is out.",
            "This printer in the cedar lab is k\U00013441illing me.",
            "कैंपस हॉल में पानी का नल ठीक से काम नहीं कर रहा है।",
            "कमरा संख्या तीन का दरवाजा बंद नहीं हो रहा है।",
            "Necesito ay\ue000uda con el aire en Cedar Hall.",
        )
        for body in benign_bodies:
            with self.subTest(body=body):
                self.assertFalse(tripwire.tripwire_hit(body))
                self.assertFalse(tripwire.spanish_entry_hit(body))
                self.assertFalse(intake.engages(body, "member_web"))
                self.assertFalse(intake.engages(body, "member_sms"))

        # damper.content_key() MUST preserve lexical combining marks (Mn and Mc)
        # so distinct non-Latin reports never falsely collapse into one burst.
        distinct_pairs = (
            ("มีเสือในอาคาร", "มีเสื้อในอาคาร", "Thai tiger/shirt Mn"),
            ("ประตูไม่ล็อค", "ประตูไมล็อค", "Thai negation Mn"),
            ("कर्म", "करम", "Devanagari virama Mn"),
            ("שֶׁמֶן", "שָׁמָן", "Hebrew niqqud Mn"),
            ("कमरा बंद है", "कमर बंद है", "Devanagari vowel sign AA Mc"),
            ("काम", "कम", "Devanagari work/less Mc"),
        )
        for a, b, label in distinct_pairs:
            with self.subTest(pair=label):
                self.assertNotEqual(damper.content_key(a), damper.content_key(b))

        # Distinct invisible-only strings still fall back to raw text rather
        # than collapsing onto the empty-string key.
        self.assertNotEqual(
            damper.content_key("\ue000"),
            damper.content_key("\ue001"),
        )
        self.assertNotEqual(
            damper.content_key("\U0001d159"),
            damper.content_key("\U00013441"),
        )

        # Version pins, clause barriers, Cn survival in _fold, and Ruling 127.
        self.assertEqual(tripwire.TRIPWIRE_VERSION, "v1.20")
        self.assertEqual(tripwire.RESERVED_WORD_VERSION, "v1.16")
        self.assertEqual(tripwire._fold("\u2014"), "\u2014")
        self.assertEqual(tripwire._fold("\u2013"), "\u2013")
        self.assertFalse(tripwire.tripwire_hit("The ball hit \u2014 me"))
        self.assertFalse(tripwire.reserved_word_hit("S\ue000OS"))
        unassigned = next(
            chr(cp) for cp in range(sys.maxunicode + 1)
            if unicodedata.category(chr(cp)) == "Cn"
        )
        self.assertIn(unassigned, tripwire._fold(f"s{unassigned}moke"))


if __name__ == "__main__":
    unittest.main()
