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
        short_en = [w for w in damper._COMMON_EN if len(w) < 3]
        self.assertEqual(short_en, [], f"1-2 letter words in _COMMON_EN: {short_en}")
        overlap = set(damper._COMMON_EN) & set(damper._COMMON_NON_EN)
        self.assertEqual(overlap, set(), f"overlap between EN and non-EN tables: {overlap}")


if __name__ == "__main__":
    unittest.main()
