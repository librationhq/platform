"""Issue #2470 · W5-P2 LEP lane classification in `intake/damper.py`.

Two-sided failure addressed:
  1. False negatives starving real LEP reporters: `_COMMON_EN` carried 1-2
     letter cross-language homographs (`a`, `he`, `on`, `in`, `an`, `to`,
     `my`, `is`, `i`), causing unaccented Spanish, French, Italian,
     Portuguese, German, and Polish reports to score >= 0.15 and drop to
     `normal` (subjecting them to burst deferral and rank-3 triage ordering).
  2. Pure-ASCII lane hijacking: naive `.split()` + edge-strip kept empty
     tokens from standalone punctuation (`" . . . . ."`, `"! ! ! ! !"`) and
     left brackets/parens/underscores attached (`"(the) (door) ..."`),
     letting pure ASCII English flood spam dilute the protected
     `lep_low_confidence` lane and bypass burst deferral with zero Unicode.

All tests drive the public entry point `damper.priority_of` with zero DB.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import damper  # noqa: E402


class Damper2470LepHomographsTest(unittest.TestCase):
    def test_unaccented_spanish_reports_stay_in_lep_lane(self):
        cases = [
            "No puedo entrar a mi cuarto",
            "Nadie viene a abrir la puerta",
            "He llamado a mantenimiento para venir a ver la fuga hoy",
            "Has llamado a la puerta hoy para pedir ayuda",
            "El ascensor no funciona en el edificio norte",
            "La luz del pasillo no funciona desde ayer",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "lep_low_confidence",
                )

    def test_unaccented_french_reports_stay_in_lep_lane(self):
        cases = [
            "On a besoin de reparer la porte",
            "La lumiere dans le couloir ne marche pas",
            "Il y a une fuite dans la salle",
            "Je ne peux pas ouvrir la porte du batiment",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "lep_low_confidence",
                )

    def test_unaccented_italian_reports_stay_in_lep_lane(self):
        cases = [
            "Non posso entrare in stanza a vedere",
            "La porta del bagno non si chiude bene",
            "Abbiamo bisogno di aiuto con la finestra rotta",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "lep_low_confidence",
                )

    def test_unaccented_polish_reports_stay_in_lep_lane(self):
        cases = [
            "To jest my problem w budynku",
            "Nie moge otworzyc drzwi w moim pokoju",
            "Swiatlo na korytarzu nie dziala od rana",
            "Dla was to problem w budynku",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "lep_low_confidence",
                )

    def test_unaccented_portuguese_and_german_reports_stay_in_lep_lane(self):
        cases = [
            "Nao consigo abrir a porta do meu quarto",
            "A luz do corredor nao funciona hoje",
            "Die Tuer an dem Eingang ist kaputt",
            "Es gibt ein Problem in dem Gebaeude",
            "Was ist los mit dem Licht im Flur",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "lep_low_confidence",
                )

    def test_unaccented_other_latin_languages_with_homographs_stay_in_lep_lane(self):
        """Even languages outside the positive stopword list must not be
        dropped to `normal` by 1-2 letter cross-language homographs."""
        cases = [
            "Nu pot a intra in camera mea acum",
            "May sira ang pinto sa hall na ito",
            "Pintu di lantai dua tidak bisa dibuka sekarang",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "lep_low_confidence",
                )

    def test_short_unaccented_non_english_with_positive_stopwords_stay_in_lep_lane(self):
        cases = [
            "No puedo entrar aqui",
            "Das Licht ist nicht an",
            "To nie jest dobrze",
            "Nao consigo abrir agora",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "lep_low_confidence",
                )

    def test_pure_ascii_punctuation_and_bracket_spam_stays_normal(self):
        cases = [
            "The door is broken . . . . . . . . . .",
            "the door is broken . . . . .",
            "The elevator stopped ! ! ! ! ! ! ! !",
            "The door is broken ? ? ? ? ? ? ? ?",
            "The door is broken - - - - - - - -",
            "The door is broken \u2026 \u2026 \u2026 \u2026 \u2026 \u2026",
            "The door is broken \u2014 \u2014 \u2014 \u2014 \u2014 \u2014",
            "(the) (door) (is) (broken) (in) (aspen)",
            "[the] [lights] [are] [out] [in] [hall]",
            "{the} {gate} {is} {stuck} {on} {campus}",
            "<the> <door> <is> <broken> <in> <aspen>",
            "_the_ _door_ _is_ _broken_ _in_ _aspen_",
            "'the' 'door' 'is' 'broken' 'in' 'aspen'",
            "! ! ! ! !",
            "! ! ! ! ! ! ! !",
            " . . . . .",
            " . . . . . . . .",
            "( ) [ ] { } < > ! ?",
            "The door is broken 1 2 3 4 5 6 7 8 9",
            "1 2 3 4 5 6 7 8 9 0",
            "The door is broken " + " ".join(["\U0001f600"] * 12),
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "normal",
                )

    def test_ordinary_english_reports_stay_normal(self):
        cases = [
            "The door is broken in Aspen Hall",
            "An ordinary later report about a door.",
            "The gate on Ash Walk is stuck open again.",
            "A door alarm sounding on the north side.",
            "Broken window third floor east",
            "I can't open the door because it's jammed.",
            "I can\u2019t open the door \u2014 it\u2019s stuck.",
            "The door at La Mesa Hall is broken and will not lock.",
            "The door at Del Mar Hall is broken.",
            "The elevator in De La Salle Hall is out of service.",
            "The door is non-functional in Aspen Hall.",
            "Water is leaking from the ceiling in the third floor hallway.",
            "The fictional 3a9f0c12b4e8d7a1b2c3d4e5f6a7b8c9 porch light flickers.",
            "The fictional 3a9f0c12b4 north door is propped open.",
            "Please send someone to fix the sink in Kessler.",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "normal",
                )

    def test_existing_terse_floor_and_script_evidence_contracts_preserved(self):
        # Six-word terse English control pinned by test_damper.py
        self.assertEqual(
            damper.priority_of("Broken window third floor east wing"),
            "lep_low_confidence",
        )
        # Accented Latin and non-Latin scripts remain lep_low_confidence
        for body in (
            "El grifo del ba\u00f1o del segundo piso gotea mucho.",
            "L'ascenseur est en panne \u00e0 l'\u00e9tage.",
            "\u0414\u0432\u0435\u0440\u044c \u043d\u0435 \u043e\u0442\u043a\u0440\u044b\u0432\u0430\u0435\u0442\u0441\u044f",
            "\u4e09\u697c\u7684\u7535\u68af\u574f\u4e86",
            "\u0627\u0644\u0628\u0627\u0628 \u0644\u0627 \u064a\u0641\u062a\u062d \u0641\u064a \u0627\u0644\u0637\u0627\u0628\u0642 \u0627\u0644\u062b\u0627\u0644\u062b",
            "\u0e1b\u0e23\u0e30\u0e15\u0e39\u0e44\u0e21\u0e48\u0e25\u0e47\u0e2d\u0e04",
        ):
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "lep_low_confidence",
                )
        # Emergency tripwire still takes precedence over LEP
        self.assertEqual(
            damper.priority_of("There is a fire in the west stairwell."),
            "tripwire_lexicon",
        )
        self.assertEqual(
            damper.priority_of("Hay fuego en el segundo piso"),
            "tripwire_lexicon",
        )

    def test_stopword_tables_have_no_short_homographs_and_are_disjoint(self):
        sets = (
            ("_EN_STRONG", damper._EN_STRONG),
            ("_EN_WEAK", damper._EN_WEAK),
            ("_NON_EN_STRONG", damper._NON_EN_STRONG),
            ("_NON_EN_SHORT", damper._NON_EN_SHORT),
        )
        for i in range(len(sets)):
            for j in range(i + 1, len(sets)):
                n1, s1 = sets[i]
                n2, s2 = sets[j]
                overlap = set(s1) & set(s2)
                self.assertEqual(overlap, set(), f"overlap between {n1} and {n2}: {overlap}")
        short_non_en_strong = [w for w in damper._NON_EN_STRONG if len(w) < 3]
        self.assertEqual(short_non_en_strong, [])
        non_two_short = [w for w in damper._NON_EN_SHORT if len(w) != 2]
        self.assertEqual(non_two_short, [])
        for lang_set in damper._LANG_HOMOGRAPHS:
            self.assertTrue(lang_set <= damper._EN_WEAK, f"{lang_set - damper._EN_WEAK} not in _EN_WEAK")
        self.assertTrue(damper._HU_HOMOGRAPHS <= damper._EN_WEAK)
        for english_word in ("dont", "pour", "para", "cant", "wont", "im", "mit"):
            self.assertNotIn(english_word, damper._NON_EN_STRONG)
        for homograph in ("a", "an", "am", "at", "be", "by", "he", "i", "in", "is", "my", "of", "on", "to", "we"):
            self.assertNotIn(homograph, damper._EN_STRONG)
            self.assertIn(homograph, damper._EN_WEAK)

    def test_english_words_not_hijacked_by_non_en_collisions_or_repetition(self):
        """Attacker finding #1: ordinary English (`dont`, `pour`, `para`) and
        repeated-token spam must stay `normal`."""
        cases = [
            "I dont know what is wrong in Aspen Hall",
            "People dont see the wet floor sign in Aspen",
            "The door dont open in Aspen Hall",
            "I dont have a key to room 204",
            "Water began to pour out of a pipe",
            "A guy tried to pour oil on the stairs",
            "Water started to pour in Aspen Hall basement",
            "A para transit van is blocking the ramp",
            "dont dont",
            "pour pour",
            "the door is broken dont dont",
            "nicht nicht",
            "the door is broken nicht nicht",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "normal",
                )

    def test_ordinary_english_with_short_words_contractions_and_repeat_padding_stays_normal(self):
        """Attacker finding #2: ordinary English campus reports relying on
        short English function words or contractions, plus repeated-token
        denominator padding, must stay `normal`."""
        cases = [
            "A pipe is leaking in Aspen Hall on floor 2",
            "My door lock is broken in Aspen Hall",
            "Water is leaking in a bathroom at Cedar Library",
            "A window is broken at Cedar Hall room 204",
            "We need a technician to come fix a broken door",
            "I am locked in a room at Aspen Hall",
            "It is dark on Ash Walk at night",
            "He fell on a wet floor in Aspen Hall",
            "We've got a leaking pipe in Aspen Hall",
            "I'll be waiting at a bench in Aspen",
            "I cant open a door in Aspen Hall",
            "ac in cedar blowing warm again, third floor sticky to work on",
            "the door is broken a a a a a a a a a a",
            "the door is broken in aspen a a a a a a a a a a",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "normal",
                )

    def test_unaccented_lep_with_3plus_homographs_and_room_numbers_stays_in_lep_lane(self):
        """Attacker finding #3: unaccented PL/DE/ES/NL/RO reports containing
        3+ letter cross-language homographs (`has`, `was`, `will`, `not`,
        `are`, `same`, `most`, `even`) or 6-token room/floor numbers stay in
        `lep_low_confidence`."""
        cases = [
            "U was tez woda leci z sufitu",
            "Same drzwi sa zepsute w budynku",
            "Most za akademikiem ma zepsute swiatlo",
            "Was passiert in Raum 204 im Nordbau",
            "Not in Raum 204 im zweiten Stock",
            "Er will in Raum 204 gehen Tuer klemmt",
            "Has visto a mi hermano en Aspen Hall",
            "Wil even melden dat de kraan lekt",
            "El are o problema in camera lui",
            "La puerta del cuarto 204 fallo",
            "El bano del piso 3 gotea",
            "Heizung im Zimmer 204 geht kaputt",
            "Kran w pokoju 204 caly cieknie",
            # Additional adversarial multi-homograph unaccented LEP probes
            "He abierto a mi amigo la entrada",
            "To ma byc my problem w sali",
            "On a vu la porte fermee ce matin",
            "Non riesco a entrare in ufficio",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "lep_low_confidence",
                )

    def test_r2_same_language_homograph_pairs_never_rescue_lep_reports(self):
        """Round-2 structural finding: any weak-homograph set contained in a
        single language's homograph table must never rescue an unaccented LEP
        report to `normal`."""
        cases = [
            # FR
            "On a casse la fenetre du couloir nord",
            "On a ferme la porte de la salle",
            "On a trouve une fuite au deuxieme etage",
            "On a entendu un bruit au troisieme etage",
            # IT
            "La porta in bagno a destra non chiude",
            "I bagni in edificio nord non funzionano",
            "I rubinetti a piano terra perdono acqua",
            "La luce in corridoio a sinistra si spegne",
            # ES
            "He ido a ver la fuga en Aspen",
            # PL
            "A to na korytarzu na parterze przecieka",
            "On i koledzy utkneli na trzecim pietrze",
            "To by pomoglo naprawic kran na parterze",
            # DE
            "Am Eingang in Gebaeude 3 fehlt Licht",
            "Was in Flur 2 an Wand tropft stark",
            "Er will in Flur 2 am Lift helfen",
            "Not in Flur 2 am Ausgang Nord",
            # NL
            "Is er water in de gang op vloer 2",
            "We staan in de donkere gang op vloer 2",
            "De lamp is kapot of los in de gang",
            # RO
            "El are o problema in camera sa",
            "A cazut lumina in holul de la etaj",
            "S a spart geamul in sala 204",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "lep_low_confidence",
                )

    def test_r2_multi_digit_spam_and_borrowed_english_phrases_stay_normal(self):
        """Round-2 structural finding: pure-digit padding with <5 distinct
        alphabetic words must stay `normal`, and English reports containing a
        borrowed 2-letter phrase (`en route`, `de facto`, `LA`) stay `normal`."""
        cases = [
            "x 1 2 3 4 5",
            "hello 1 2 3 4 5",
            "broken door 1 2 3 4",
            "spam message 1 2 3 4",
            "Aspen Hall 1 2 3 4",
            "Room 204 door 3 lock 5",
            "Call 555-0142 ext 12 room 204",
            "The student is en route to Aspen Hall.",
            "The student is en route to the clinic.",
            "This is a de facto rule in Aspen Hall.",
            "This is a de facto policy for the building.",
            "The door at LA campus entrance is broken.",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "normal",
                )

    def test_sidekick_r1_omitted_homographs_and_at_be_lep_reports_stay_in_lep_lane(self):
        """Side-Kick Round-1 [P1]: Romanian `am`+`in`/`a`, Dutch `was`+`in`,
        French `an`+`on`+`a`, and 6-word unaccented Tagalog (`at`), Norwegian
        (`at`), and Hungarian (`be`) reports must stay in `lep_low_confidence`."""
        cases = [
            # RO am + in / a
            "Am gasit apa in holul de etaj",
            "Am vazut o problema in sala",
            "Am vazut apa in hol etaj",
            "Am incercat a deschide usa in hol",
            # NL was + in / is
            "Er was water in gang twee",
            "Het licht was kapot in gang",
            "Licht was stuk in gang twee",
            "Water was op vloer in gang twee",
            # FR an + on + a
            "On a casse porte chaque an",
            # TL 6-word unaccented with `at`
            "Sira pinto at bintana sa kwarto",
            "Basa sahig at hagdan sa gusali",
            "Walang ilaw at tubig sa banyo",
            # NO/DA 6-word unaccented with `at` (+ `i`)
            "Vi ser at lyset mangler i gang",
            "Melder at doren sitter fast i bygg",
            # HU 6-word unaccented with `be` (+ `a` / `is` / `a`+`is`)
            "Lampa be ragadt folyoson masodik emelet",
            "Viz folyik be a szoba falon",
            "Ajto be van zarva ma is",
            "Az ajto be is szorult a masodik emeleten",
            "A masodik emeleten be is zartak az ajtot",
            # DE with `mit` still stays LEP
            "Wasser tropft mit starkem Druck in Flur 2",
            "Mit Wasser in Flur 2 am Lift",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "lep_low_confidence",
                )

    def test_sidekick_r1_mit_lab_and_at_be_english_reports_stay_normal(self):
        """Side-Kick Round-1 [P2] + [P1] regression guard: English reports
        mentioning `MIT` or relying on `at`/`be` must remain `normal`."""
        cases = [
            "The MIT lab door is broken",
            "The MIT lab door is broken in Aspen Hall",
            "A MIT lab door is broken in Aspen Hall",
            "The door at La Mesa Hall is broken.",
            "A door lock is broken third floor",
        ]
        for body in cases:
            with self.subTest(body=body):
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "normal",
                )


if __name__ == "__main__":
    unittest.main()
