"""Batch 53H ([P1] life-safety intake/tripwire.py & intake/damper.py):
issues #3178, #3179, #3180, and #3181 (no database).

Failure modes tested:
- #3178: `damper._ignorable()` excluded Unicode `Me` enclosing marks (all 13:
  U+0488, U+0489, U+1ABE, U+20DD..U+20E0, U+20E2..U+20E4, U+A670..U+A672) and
  non-lexical default-ignorable fillers U+16FE4 (KHITAN SMALL SCRIPT FILLER)
  and U+1BC9D (DUPLOYAN THICK LETTER SELECTOR), letting flooders evade
  `damper.content_key()` burst collapse while `tripwire._is_invisible()`
  already stripped all 15; lexical `Mn`/`Mc` combining marks must remain
  untouched so Thai/Devanagari/Hebrew/Arabic words never falsely collapse.
- #3179: `tripwire._lexicon_match()` lacked stretched-letter normalization
  (collapsing runs of >= 3 identical letters to 1 and 2 letters, matching
  `_threats()`), missing panicked emergency reports such as `'I smell gassss
  in the hallway'`, `"I can'ttt breathe in here"`, `'I am going to killll
  myself'`, `'estoyyy en peligro'`, and `'no puedooo respirar'`, while double
  letters (`gass`, `class`) and benign words (`gasket`, `gasoline`) must stay
  unheld.
- #3180: `tripwire._lexicon_match()` left `_` glued to `\\w` (defeating `\\b`)
  and `-` between word characters unseparated on multi-word phrases while
  keeping `_PATTERN.pattern` pinned, missing `_fire_`, `_gas_`, `dorm_fire`,
  `active_shooter`, `sexual_assault`, `active-shooter`, `heart-attack`,
  `not-breathing`, `sexual-assault`, `death-threat`, and `kill-myself`, while
  benign words (`gasket`, `gasoline`, `self-checkout`, `self \\u2014 harm`)
  must remain unheld and `_PATTERN.pattern` must remain unchanged.
- #3181: Spanish threat-rule enclitic handling missed `'haz'` in
  `_THREAT_IRREGULAR_ES['hacer']` (`'hazme daño'`/`'hazme dano'`), missed
  Spanish affirmative imperative stems (`tú`/`usted`/`ustedes`: `'mátate'`,
  `'ahórcate'`, `'mátame'`, `'golpéame'`, `'dame una paliza'`, `'mátenme'`,
  `'agárrame del cuello'`), and missed `se`-first double enclitics
  (`'agarrándoseme'`, `'agarrárseme'`, `'haciéndoseme'`), while English
  false-positive collisions `'violate'` and `'disparate'` and bare reflexive
  `se` (`matarse`, `apegarse`) must stay unheld.
"""
import pathlib
import re
import sys
import time
import unicodedata
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import damper, intake, tripwire  # noqa: E402
from packages.spine.tests import work_count  # noqa: E402


class Damper3178IgnorableEnclosingAndFillerMarksTest(unittest.TestCase):
    _EXPECTED_ME = (
        "\u0488", "\u0489", "\u1abe",
        "\u20dd", "\u20de", "\u20df", "\u20e0",
        "\u20e2", "\u20e3", "\u20e4",
        "\ua670", "\ua671", "\ua672",
    )
    _EXTRA_FILLERS = (
        "\U00016fe4",  # KHITAN SMALL SCRIPT FILLER
        "\U0001bc9d",  # DUPLOYAN THICK LETTER SELECTOR
    )

    def test_3178_all_13_me_marks_and_2_non_lexical_fillers_collapse_content_key(self):
        me_live = tuple(
            chr(cp)
            for cp in range(sys.maxunicode + 1)
            if unicodedata.category(chr(cp)) == "Me"
        )
        self.assertEqual(me_live, self._EXPECTED_ME)
        self.assertEqual(unicodedata.name("\U00016fe4"), "KHITAN SMALL SCRIPT FILLER")
        self.assertEqual(unicodedata.name("\U0001bc9d"), "DUPLOYAN THICK LETTER SELECTOR")

        all_15 = self._EXPECTED_ME + self._EXTRA_FILLERS
        self.assertEqual(len(all_15), 15)

        plain = "The fictional gate by Cedar Hall is stuck"
        plain_key = damper.content_key(plain)
        for ch in all_15:
            label = f"U+{ord(ch):04X} {unicodedata.name(ch, 'UNKNOWN')}"
            with self.subTest(char=label):
                self.assertTrue(tripwire._is_invisible(ch), f"tripwire missed {label}")
                self.assertTrue(damper._ignorable(ch), f"damper._ignorable missed {label}")
                mid = f"The fictional ga{ch}te by Cedar Hall is stuck"
                edge = f"{ch}{plain}{ch}"
                self.assertEqual(damper.content_key(mid), plain_key)
                self.assertEqual(damper.content_key(edge), plain_key)

    def test_3178_lexical_mn_and_mc_combining_marks_and_ignorable_only_keys_preserved(self):
        # Lexical Mn/Mc combining marks MUST remain non-ignorable in damper.
        lexical_marks = (
            ("\u0e35", "THAI CHARACTER SARA II (Mn)"),
            ("\u0e48", "THAI CHARACTER MAI EK (Mn)"),
            ("\u0e49", "THAI CHARACTER MAI THO (Mn)"),
            ("\u094d", "DEVANAGARI SIGN VIRAMA (Mn)"),
            ("\u093e", "DEVANAGARI VOWEL SIGN AA (Mc)"),
            ("\u05b6", "HEBREW POINT SEGOL (Mn)"),
            ("\u064e", "ARABIC FATHA (Mn)"),
        )
        for ch, label in lexical_marks:
            with self.subTest(mark=label):
                self.assertFalse(damper._ignorable(ch))

        distinct_pairs = (
            ("มีเสือในอาคาร", "มีเสื้อในอาคาร", "Thai tiger/shirt Mn"),
            ("ประตูไม่ล็อค", "ประตูไมล็อค", "Thai negation Mn"),
            ("कर्म", "करम", "Devanagari virama Mn"),
            ("שֶׁמֶן", "שָׁמָן", "Hebrew niqqud Mn"),
            ("كُتِبَ", "كَتَبَ", "Arabic harakat Mn"),
            ("कमरा बंद है", "कमर बंद है", "Devanagari vowel sign AA Mc"),
            ("काम", "कम", "Devanagari work/less Mc"),
        )
        for a, b, label in distinct_pairs:
            with self.subTest(pair=label):
                self.assertNotEqual(damper.content_key(a), damper.content_key(b))

        # Distinct ignorable-only strings still fall back to raw text.
        self.assertNotEqual(damper.content_key("\u20dd"), damper.content_key("\u20de"))
        self.assertNotEqual(
            damper.content_key("\U00016fe4"),
            damper.content_key("\U0001bc9d"),
        )


class Tripwire3179StretchedLexiconMatchTest(unittest.TestCase):
    def test_3179_all_12_panicked_stretched_emergencies_hit(self):
        cases = (
            ("I smell gassss in the hallway", True),  # "gas" is in _SPANISH
            ("GASSSS leak in room 204", True),        # "gas" is in _SPANISH
            ("I can'ttt breathe in here", False),
            ("He is nottt breathing", False),
            ("There is an activeee shooter", False),
            ("He is having a hearttt attack", False),
            ("I wanttt to die", False),
            ("I am going to killll myself", False),
            ("estoyyy en peligro", True),
            ("no puedooo respirar", True),
            ("sexualll assault in cedar hall", False),
            ("deathhh threat from my ex", False),
        )
        for body, is_spanish in cases:
            with self.subTest(body=body):
                self.assertTrue(tripwire.tripwire_hit(body), f"missed {body!r}")
                self.assertIs(tripwire.spanish_entry_hit(body), is_spanish)
                self.assertTrue(intake.engages(body, "member_web"))
                self.assertTrue(intake.engages(body, "member_sms"))
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "tripwire_lexicon",
                )

    def test_3179_mixed_single_and_double_letter_stretches_hit(self):
        mixed = (
            ("He is having a hearttt atttack in Loop Hall", False),
            ("He is having hearttt atttacks in Loop Hall", False),
            ("I am going to killll myyyyself tonight", False),
            ("sexualll assssault in cedar hall", False),
            ("sexualll assssaulting in cedar hall", False),
            ("activeee shooooterrr near East Hall", False),
            ("activeee shooooters near East Hall", False),
            ("schooool shooootings reported", False),
            ("I am trapppped in the elevator", False),
            ("Someone is bleeeeding in Cedar Hall", False),
            ("Someone gave me roooofies at the dorm", False),
            ("There is fiiire in the stairwell", False),
            ("Hay fueeegooo en el pasillo", True),
            ("Nooo reacccionan en el pasillo", True),
            ("I want tooo die right now", False),
            ("Took tooo manyyy pills tonight", False),
            ("Swallowed a handful offf pills", False),
            ("Going to jump offf the roof", False),
            ("I am better offf dead", False),
            ("handful offf pilllls", False),
            ("took allll offf my pills", False),
            ("whole bottttle offf pilllls", False),
            ("swallllowed a bunch offf pilllls", False),
            ("took a bunch offf pilllls", False),
        )
        for body, is_spanish in mixed:
            with self.subTest(body=body):
                self.assertTrue(tripwire.tripwire_hit(body), f"missed {body!r}")
                self.assertIs(tripwire.spanish_entry_hit(body), is_spanish)

    def test_3179_benign_words_and_two_letter_runs_stay_unheld(self):
        benign = (
            "There is a gasket leak on the Cedar Hall boiler",
            "There is a gassssket leak on the Cedar Hall boiler",
            "The gasoline mower outside Loop Hall is noisy",
            "The gassssoline mower outside Loop Hall is noisy",
            "I smell gass in the lab",
            "My classs starts at nine in Cedar Hall",
            "The grassss outside Loop Hall needs mowing",
            "Please assssesses the passssageway light in Cedar Hall",
            "Please passs the syllabus for room 204",
            "The fictional lamp in Loop Hall is outtt",
            "Necesito ayudaaa con el aire en Cedar Hall",
            "El arbol corre peliiigro de caerse junto al edificio",
        )
        for body in benign:
            with self.subTest(body=body):
                self.assertFalse(tripwire.tripwire_hit(body), f"false positive {body!r}")
                self.assertFalse(tripwire.spanish_entry_hit(body))
                self.assertFalse(intake.engages(body, "member_web"))

    def test_3179_3180_lexicon_match_bounds_pattern_work_on_200kib_inputs(self):
        """Anti-amplification witness: `_lexicon_match()` must window fallback
        passes on 200 KiB prose and bound total scanned bytes even on dense
        adversarial inputs (running inside the intake admission lock)."""
        class CountingPattern:
            def __init__(self, inner):
                self._inner = inner
                self.calls = 0
                self.full_scans = 0
                self.chars_scanned = 0

            def search(self, text):
                self.calls += 1
                self.chars_scanned += len(text)
                if len(text) > 1_000:
                    self.full_scans += 1
                return self._inner.search(text)

        prose_unit = "the fictional lamp in loop hall is out today "
        prose_200k = (prose_unit * (200_000 // len(prose_unit) + 1))[:200_000]
        cases = (
            ("200 KiB plain prose", prose_200k, 1, 1, 205_000),
            (
                "200 KiB prose with sparse shy, hyphen, underscore, and stretch",
                prose_200k + " a\u00adb a-b a_b bottttleee hellooo",
                1,
                6,
                205_000,
            ),
            (
                "200 KiB dense stretched tokens",
                "aaa bbb ccc " * 17_000,
                2,
                2,
                310_000,
            ),
            (
                "200 KiB dense hyphenated stretched tokens",
                "aaabbbccc-" * 20_000,
                2,
                2,
                290_000,
            ),
            (
                "200 KiB shy + dense hyphenated stretched tokens",
                "\u00ad" + "aaabbbccc-" * 20_000,
                2,
                4,
                290_000,
            ),
            (
                "200 KiB single giant stretched token",
                "aaabbb" * 33_334,
                2,
                2,
                310_000,
            ),
            (
                "200 KiB shy-joined single giant stretched token",
                "bottttleee\u00ad" * 18_500,
                5,
                5,
                750_000,
            ),
        )
        for label, body, max_full_scans, max_calls, max_chars in cases:
            with self.subTest(case=label):
                t_base0 = time.process_time()
                tripwire._PATTERN.search(body)
                baseline_cpu = max(time.process_time() - t_base0, 0.05)
                counter = CountingPattern(tripwire._PATTERN)
                t0 = time.process_time()
                self.assertFalse(tripwire._lexicon_match(counter, body))
                elapsed = time.process_time() - t0
                cpu_cap = max(15.0, baseline_cpu * 10.0)
                self.assertLess(
                    elapsed,
                    cpu_cap,
                    f"{label}: _lexicon_match took {elapsed:.2f}s CPU "
                    f"(>= cap {cpu_cap:.2f}s; single scan {baseline_cpu:.2f}s)",
                )
                self.assertLessEqual(
                    counter.full_scans,
                    max_full_scans,
                    f"{label}: {counter.full_scans} full-text scans > {max_full_scans}",
                )
                self.assertLessEqual(
                    counter.calls,
                    max_calls,
                    f"{label}: {counter.calls} _PATTERN.search calls > {max_calls}",
                )
                self.assertLessEqual(
                    counter.chars_scanned,
                    max_chars,
                    f"{label}: scanned {counter.chars_scanned} chars > {max_chars}",
                )

        # O(N), twice. By count, which no machine changes: `_merged_windows` reads
        # each character of one giant token a bounded number of times, where
        # expanding every span to the token's edges reads the whole token once per
        # span. And by this thread's CPU time, because a slice or a
        # `str` method that looks through the token again is no read to the count.
        # On 2.4 MB, because linear and quadratic work lie far apart only there.
        class Counted(str):
            reads = 0

            def __getitem__(self, key):
                if type(key) is int:
                    Counted.reads += 1
                return str.__getitem__(self, key)

        real_windows = tripwire._merged_windows
        passed_in = []

        def counted_windows(text, spans, *args, **kwargs):
            passed_in.append(len(text))
            return real_windows(Counted(text), spans, *args, **kwargs)

        for scale_label, unit in (
            ("giant token", "aaabbb"),
            ("shy-joined giant token", "bottttleee\u00ad"),
        ):
            with self.subTest(case=scale_label), mock.patch.object(
                    tripwire, "_merged_windows", counted_windows):
                Counted.reads = 0
                passed_in.clear()
                self.assertFalse(tripwire._lexicon_match(
                    tripwire._PATTERN, (unit * 600)[:3_600]))
                self.assertTrue(passed_in, "no window was ever merged")
                self.assertLessEqual(
                    Counted.reads, 4 * sum(passed_in),
                    f"{scale_label}: {Counted.reads} character reads over "
                    f"{sum(passed_in)} characters passed in")
            with self.subTest(case=scale_label, characters=2_457_600):
                giant = (unit * 409_600)[:2_457_600]
                measured = ("measured: 0.6 to 1.3 s; 44 to 47 s with a slice of the "
                            "whole text for each hit, more with a search over it")
                try:
                    hit, elapsed = work_count.least_cpu(
                        lambda: tripwire._lexicon_match(tripwire._PATTERN, giant),
                        9.0)
                except work_count.TooMuchCpu as late:
                    self.fail(f"{scale_label}: {late} ({measured})")
                self.assertFalse(hit)
                self.assertLess(elapsed, 9.0, f"{scale_label}: {elapsed:.2f} s of "
                                              f"CPU ({measured})")


class Tripwire3180SeparatorBoundaryLexiconMatchTest(unittest.TestCase):
    def test_3180_underscore_and_hyphen_separated_emergencies_hit(self):
        cases = (
            ("_fire_", False),
            ("_gas_", True),
            ("_active shooter_", False),
            ("_not breathing_", False),
            ("_trapped_", False),
            ("_unconscious_", False),
            ("_bleeding_", False),
            ("_fuego_", True),
            ("dorm_fire", False),
            ("active_shooter", False),
            ("sexual_assault", False),
            ("active-shooter", False),
            ("heart-attack", False),
            ("not-breathing", False),
            ("sexual-assault", False),
            ("death-threat", False),
            ("kill-myself", False),
            ("no-puedo-respirar", True),
            ("estoy-en-peligro", True),
            ("active\u2013shooter near Cedar Hall", False),
            ("_gassss_ leak in Loop Hall", True),
            ("active_shooooter in East Hall", False),
        )
        for body, is_spanish in cases:
            with self.subTest(body=body):
                self.assertTrue(tripwire.tripwire_hit(body), f"missed {body!r}")
                self.assertIs(tripwire.spanish_entry_hit(body), is_spanish)
                self.assertTrue(intake.engages(body, "member_web"))
                self.assertTrue(intake.engages(body, "member_sms"))
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "tripwire_lexicon",
                )

    def test_3180_pattern_string_unchanged_and_benign_compounds_stay_unheld(self):
        expected_pattern = "|".join(
            [re.escape(tripwire._fold(t)).replace(r"\ ", r"\s+") + r"\b"
             for t in tripwire._EXACT]
            + [r"\b" + re.escape(tripwire._fold(t)).replace(r"\ ", r"\s+")
               for t in (tripwire._STEMS + tripwire._SELF_HARM_STEMS
                         + tripwire._SEXUAL_VIOLENCE_STEMS)]
        )
        self.assertEqual(tripwire._PATTERN.pattern, expected_pattern)

        benign = (
            "There is a gasket leak in Cedar Hall",
            "There is a _gasket_ leak in Cedar Hall",
            "Check the gasoline storage shed by Loop Hall",
            "Check the _gasoline_ storage shed by Loop Hall",
            "The self-checkout kiosk in Cedar Hall is offline",
            "The self_checkout kiosk in Cedar Hall is offline",
            "Non-emergency maintenance request for the south gate",
            "non_emergency maintenance request for the south gate",
            "self \u2014 harm",
            "non \u2013 consensual",
            "myself-harm",
            "myself_harm",
            "anon-consensual",
            "anon_consensual",
            "Please don't hit reply-all on the dorm list",
        )
        for body in benign:
            with self.subTest(body=body):
                self.assertFalse(tripwire.tripwire_hit(body), f"false positive {body!r}")
                self.assertFalse(tripwire.spanish_entry_hit(body))
                self.assertFalse(intake.engages(body, "member_web"))


class Tripwire3181SpanishImperativesHazAndSeEncliticsTest(unittest.TestCase):
    def test_3181_haz_imperative_and_se_first_double_enclitics_hit(self):
        cases = (
            ("hazme daño", ("sender_attached", "hacer daño", "es")),
            ("hazme dano", ("sender_attached", "hacer daño", "es")),
            ("haznos daño", ("sender_attached", "hacer daño", "es")),
            ("hágame daño", ("sender_attached", "hacer daño", "es")),
            ("Me escribió: mátate", ("forwarded_attached", "matar", "es")),
            ('Me dijo "matate"', ("forwarded_attached", "matar", "es")),
            ("Mi ex me gritó ¡ahórcate!", ("forwarded_attached", "ahorcar", "es")),
            ("mátame", ("sender_attached", "matar", "es")),
            ("matame", ("sender_attached", "matar", "es")),
            ("golpéame", ("sender_attached", "golpear", "es")),
            ("dame una paliza", ("sender_attached", "dar una paliza", "es")),
            ("denme una paliza", ("sender_attached", "dar una paliza", "es")),
            ("mátenme", ("sender_attached", "matar", "es")),
            ("agárrame del cuello", ("sender_attached", "agarrar del cuello / del pelo", "es")),
            ("agárrenme del cuello", ("sender_attached", "agarrar del cuello / del pelo", "es")),
            ("pártanme la cara", ("sender_attached", "partir la cara", "es")),
            ("hiéreme", ("sender_attached", "herir", "es")),
            ("está agarrándoseme del cuello",
             ("sender_attached", "agarrar del cuello / del pelo", "es")),
            ("va a agarrárseme del cuello",
             ("sender_attached", "agarrar del cuello / del pelo", "es")),
            ("está haciéndoseme daño", ("sender_attached", "hacer daño", "es")),
            ("va a agarrársenos del cuello",
             ("sender_attached", "agarrar del cuello / del pelo", "es")),
            ("va a agarrársete del cuello",
             ("forwarded_attached", "agarrar del cuello / del pelo", "es")),
            ("agárreseme del cuello",
             ("sender_attached", "agarrar del cuello / del pelo", "es")),
        )
        for body, expected_reason in cases:
            with self.subTest(body=body):
                self.assertTrue(tripwire.tripwire_hit(body), f"missed {body!r}")
                self.assertIn(expected_reason, tripwire.threat_reasons(body))
                self.assertTrue(tripwire.spanish_entry_hit(body))
                self.assertTrue(intake.engages(body, "member_web"))
                self.assertTrue(intake.engages(body, "member_sms"))
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "tripwire_lexicon",
                )

    def test_3181_english_violate_disparate_and_non_sender_enclitics_stay_unheld(self):
        benign = (
            "They violate the campus parking policy",
            "Do not violate quiet hours in Cedar Hall",
            "That is a disparate set of rules",
            "The two disparate schedules conflict in Loop Hall",
            "They violateee the lease",
            "What is the date of the next dorm meeting?",
            "The dame in the campus play forgot her lines",
            "hazme un favor con la puerta de Cedar Hall",
            "dame el enlace del formulario de mantenimiento",
            "Tienen que apegarse al reglamento",
            "La gente empezó a agolpearse en la entrada",
            "Mi ex va a matarse",
            "Va a agarrárselo de la mesa",
            "Está haciéndoselo solo",
            "Mátalo",
            "Matabame ya",
            "Mi ex me amata",
        )
        for body in benign:
            with self.subTest(body=body):
                self.assertFalse(tripwire.tripwire_hit(body), f"false positive {body!r}")
                self.assertFalse(tripwire.spanish_entry_hit(body))
                self.assertFalse(intake.engages(body, "member_web"))

        # Existing near-word decisions with preceding "me" remain intact.
        self.assertTrue(tripwire.tripwire_hit("Tell me if they violate the lease"))
        self.assertTrue(tripwire.spanish_entry_hit("Tell me if they violate the lease"))
        self.assertTrue(tripwire.tripwire_hit("Me parece un disparate el horario nuevo"))
        self.assertTrue(tripwire.spanish_entry_hit("Me parece un disparate el horario nuevo"))


if __name__ == "__main__":
    unittest.main()
