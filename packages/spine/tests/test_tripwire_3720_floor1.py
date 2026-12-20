"""Issue #3720 (Floor-1 §5.8): frozen skeleton map, mixed U+00AD soft-hyphen
matching, trailing-run stretched double threats, and decoy-starvation bounds."""
from __future__ import annotations

import pathlib
import re
import signal
import sys
import time
import unittest
from types import MappingProxyType

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import damper, tripwire  # noqa: E402


class Wave56AFIssue3720Floor1TripwireTest(unittest.TestCase):
    """#3720 (Floor-1 §5.8): frozen skeleton map, mixed U+00AD, and trailing-run double threats."""

    def test_3720_lexicon_double_by_skeleton_is_frozen_mapping_proxy(self):
        self.assertIsInstance(tripwire._LEXICON_DOUBLE_BY_SKELETON, MappingProxyType)
        with self.assertRaises(TypeError):
            tripwire._LEXICON_DOUBLE_BY_SKELETON["poison"] = "poison"

    def test_3720_mixed_intra_and_inter_word_soft_hyphens_hit_and_bound_combinatorics(self):
        must_hit = (
            "se\u00adlf\u00adharm",
            "ac\u00adtive\u00adshooter",
            "hea\u00adrt\u00adattack",
            "no\u00adt\u00adbreathing",
            "ki\u00adll\u00admyself",
            "wa\u00adnt\u00adto\u00addie",
            "no\u00adpue\u00adde\u00adres\u00adpirar",
            "a\u00adc\u00adt\u00adi\u00adv\u00ade\u00ads\u00adh\u00ado\u00ado\u00adt\u00ade\u00adr",
        )
        for phrase in must_hit:
            with self.subTest(phrase=phrase):
                self.assertTrue(tripwire.tripwire_hit(phrase), f"MISSED mixed U+00AD emergency: {phrase!r}")
                self.assertEqual(damper.priority_of(phrase), "tripwire_lexicon")

        # Adversarial soft-hyphen floods (including 998 KiB / 199 KiB cross-token DP
        # payloads) must stay bounded well under 0.5s with no quadratic/cross-token blowup.
        for label, flood in (
            ("2k_single_token", "\u00ad".join("a" * 2000)),
            ("500_pairs", "x\u00ady " * 500),
            ("998kib_62shy_cross_token_dp", ("a\u00ad" * 62 + "a ") * 7920),
            ("199kib_stretched_62shy_dp", ("aaa\u00ad" * 62 + " ") * 800),
        ):
            with self.subTest(flood=label):
                t0 = time.perf_counter()
                hit = tripwire.tripwire_hit(flood)
                elapsed = time.perf_counter() - t0
                self.assertFalse(hit)
                self.assertLess(elapsed, 0.5, f"soft-hyphen flood {label} took {elapsed:.3f}s")

    def test_3720_stretched_trailing_run_zero_drop_matches_double_threats_without_fp(self):
        must_hit = (
            "he killledzzz me",
            "he kiiillllledzzz me",
            "he stabbbedzzz me",
            "he grabbbbedzzz my neck",
            "va a agaaarrrarmezzz del cuello",
            "va a acuuuchilllarmezzz",
            "i want to killllzzz myself",
            "he is going to killllzzz myself",
            "he\u00adkilled\u00adme",
            "he\u00adkillledzzz\u00adme",
            "va\u00ada\u00admatarme",
        )
        for phrase in must_hit:
            with self.subTest(phrase=phrase):
                self.assertTrue(tripwire.tripwire_hit(phrase), f"MISSED stretched trailing-run threat: {phrase!r}")
                self.assertEqual(damper.priority_of(phrase), "tripwire_lexicon")

        must_not_hit = (
            "he rappedzzz on the stage",
            "the classszzz started on time",
            "she violated the library policy",
            "a disparate set of chairs in cedar hall",
        )
        for benign in must_not_hit:
            with self.subTest(benign=benign):
                self.assertFalse(tripwire.tripwire_hit(benign), f"FALSE POSITIVE on benign text: {benign!r}")

    def test_3720_trailing_stretch_run_is_linear_and_matches_word_boundaries(self):
        self.assertEqual(tripwire._strip_trailing_stretch_runs("killllzzz"), "killll")
        self.assertEqual(tripwire._strip_trailing_stretch_runs("killllzzz!"), "killll!")
        self.assertIsNone(tripwire._strip_trailing_stretch_runs("killllzzz_x"))
        self.assertEqual(tripwire._strip_trailing_stretch_runs("killll"), "ki")
        self.assertTrue(tripwire.tripwire_hit("i want to killllzzz myself"))
        self.assertTrue(tripwire.tripwire_hit("he killllzzz me"))
        self.assertFalse(tripwire.tripwire_hit("i want to killllzzz_x myself"))
        self.assertTrue(tripwire.tripwire_hit("i want to killll myself"))

        for label, payload, limit in (
            ("16k_ab", "a" * 16_000 + "b", 0.01),
            ("200k_ab", "a" * 200_000 + "b", 0.05),
        ):
            with self.subTest(case=label):
                t0 = time.perf_counter()
                hit = tripwire.tripwire_hit(payload)
                elapsed = time.perf_counter() - t0
                self.assertFalse(hit)
                self.assertLess(elapsed, limit, f"{label} took {elapsed:.4f}s (limit {limit:.3f}s)")

    def test_3720_shy_budget_not_starved_by_junk_prefixes_and_floods_stay_bounded(self):
        must_hit = (
            ("3x62_selfharm", ("a\u00ad" * 62 + "a ") * 3 + "se\u00adlf\u00adharm"),
            ("3x62_wanttodie", ("a\u00ad" * 62 + "a ") * 3 + "wa\u00adnt\u00adto\u00addie"),
            ("1365_selfharm", ("a\u00adb " * 1365) + "se\u00adlf\u00adharm"),
            ("7920x62_selfharm", ("a\u00ad" * 62 + "a ") * 7920 + "se\u00adlf\u00adharm"),
            ("glued_62_selfharm", ("a\u00ad" * 62) + "se\u00adlf\u00adharm"),
            ("shy_bounded_smoke", "x\u00ads\u00admoke"),
            ("shy_bounded_selfharm", "x\u00adse\u00adlf\u00adharm"),
        )
        for label, phrase in must_hit:
            with self.subTest(case=label):
                self.assertTrue(tripwire.tripwire_hit(phrase), f"MISSED {label}")
                self.assertEqual(damper.priority_of(phrase), "tripwire_lexicon")

        self.assertFalse(tripwire.tripwire_hit("xse\u00adlf\u00adharm"))

        for label, flood in (
            ("2k_a_shy", "a\u00ad" * 2000),
            ("5k_self_shy", "self\u00ad" * 5000),
            ("1500x62_self_x_shy", ("self\u00ad" * 62 + "x ") * 1500),
            ("5k_unique_xsmoke", "".join(f"x{i}s\u00admoke " for i in range(5000))),
        ):
            with self.subTest(flood=label):
                t0 = time.perf_counter()
                hit = tripwire.tripwire_hit(flood)
                elapsed = time.perf_counter() - t0
                self.assertFalse(hit)
                self.assertLess(elapsed, 0.5, f"flood {label} took {elapsed:.4f}s")

    def test_3720_mixed_shy_threats_and_long_noise_prefix_without_fp(self):
        must_hit = (
            ("he_kil_led_me", "he\u00adkil\u00adled\u00adme"),
            ("he_ki_llllzzz_me", "he\u00adki\u00adllllzzz\u00adme"),
            ("he_ki_llllzzz_me_bang", "he\u00adki\u00adllllzzz\u00adme!"),
            ("6000_noise_hekilledme", ("a\u00adb " * 6000) + "he\u00adkilled\u00adme"),
            ("6000_noise_hekilllzzzme", ("a\u00adb " * 6000) + "he\u00adki\u00adllllzzz\u00adme"),
            ("glued_62_hekilllzzzme", ("a\u00ad" * 62) + "he\u00adki\u00adllllzzz\u00adme"),
            ("i_was_killed_mixed", "i\u00adwa\u00ads\u00adki\u00adll\u00aded"),
            ("es_va_a_matarme", "va\u00ada\u00adma\u00adtarme"),
            ("es_me_va_a_matar", "me\u00adva\u00ada\u00adma\u00adtar"),
        )
        for label, phrase in must_hit:
            with self.subTest(case=label):
                self.assertTrue(tripwire.tripwire_hit(phrase), f"MISSED {label}: {phrase!r}")
                self.assertEqual(damper.priority_of(phrase), "tripwire_lexicon")

        self.assertTrue(tripwire.spanish_entry_hit("va\u00ada\u00adma\u00adtarme"))
        self.assertTrue(tripwire.spanish_entry_hit("me\u00adva\u00ada\u00adma\u00adtar"))

        must_not_hit = (
            "hello world",
            "the meeting was cancelled",
            "he\u00adllo world",
            "i\u00adnter\u00adesting",
            "don't vio\u00adlate the rule",
            "a dis\u00adparate set of chairs",
            "she vio\u00adlated the policy",
        )
        for benign in must_not_hit:
            with self.subTest(benign=benign):
                self.assertFalse(tripwire.tripwire_hit(benign), f"FALSE POSITIVE on {benign!r}")

    def test_3720_double_tail_and_trailing_stretch_flood_latency(self):
        for label, payload, limit in (
            ("kilz_1mb", ("ki" + "l" * 100 + "z" * 100 + "\u00ad") * 5000, 0.5),
            ("azzz_2mb", ("a" * 50 + "zzz ") * 40_000, 0.7),
        ):
            with self.subTest(flood=label):
                t0 = time.perf_counter()
                hit = tripwire.tripwire_hit(payload)
                elapsed = time.perf_counter() - t0
                self.assertFalse(hit)
                self.assertLess(elapsed, limit, f"{label} took {elapsed:.4f}s (limit {limit:.3f}s)")

    def test_3720_round3_collapse_shy_letter_runs_and_no_budget_starvation(self):
        # Finding #3: identical 1-char ASCII soft-hyphen runs collapse to 3 copies
        # before part-counting / DP / single-split enumeration.
        self.assertEqual(
            tripwire._collapse_shy_letter_runs("xs\u00ad" + "m\u00ad" * 63 + "oke").count("\u00ad"),
            2,
        )
        finding3_must_hit = (
            ("f3_selfharm_61e", "s\u00ad" + "e\u00ad" * 61 + "l\u00adf\u00adharm"),
            ("f3_hekilledme_65l", "he\u00adki\u00ad" + "l\u00ad" * 65 + "ed\u00adme"),
            ("f3_wanttodie_65a", "w" + "a\u00ad" * 65 + "nt\u00adto\u00addie"),
        )
        for label, phrase in finding3_must_hit:
            with self.subTest(case=label):
                self.assertTrue(tripwire.tripwire_hit(phrase), f"MISSED {label}")
                self.assertEqual(damper.priority_of(phrase), "tripwire_lexicon")

        # Finding #1: mixed lexicon window batch must not be starved by prefixed,
        # stretched, dashed, spaced, or repeated-letter decoys.
        finding1_must_hit = (
            ("f1_xsm63oke_selfharm", "xs\u00ad" + "m\u00ad" * 63 + "oke se\u00adlf\u00adharm"),
            (
                "f1_xsm65oke_gap_selfharm",
                "xs\u00ad" + "m\u00ad" * 65 + "oke " + "a " * 1100 + "a\u00adb se\u00adlf\u00adharm",
            ),
            (
                "f1_33_xksmoooke_selfharm",
                " ".join(f"x{k}s\u00adm{'o' * k}ke" for k in range(1, 34)) + " se\u00adlf\u00adharm",
            ),
            (
                "f1_65_dashed_xsmoke_selfharm",
                " ".join(f"xs\u00ad{'-' * k}moke" for k in range(1, 66)) + " se\u00adlf\u00adharm",
            ),
            (
                "f1_65_spaced_xsmoke_selfharm",
                " ".join(f"xs\u00ad{' ' * k}moke" for k in range(1, 66)) + " se\u00adlf\u00adharm",
            ),
            (
                "f1_selfharm_65e_wanttodie",
                "s\u00ad" + "e\u00ad" * 65 + "l\u00adf\u00adharm wa\u00adnt\u00adto\u00addie",
            ),
            (
                "f1_1000_xsmoke_selfharm",
                " ".join(f"x{k}s\u00adm{'o' * (k % 10 + 1)}ke" for k in range(1, 1001))
                + " se\u00adlf\u00adharm",
            ),
            (
                "f1_1000_gasket_selfharm",
                " ".join(f"g\u00adask{k}et" for k in range(1000)) + " se\u00adlf\u00adharm",
            ),
            ("f1_stem_selfharming", "se\u00adlf\u00adharming"),
            ("f1_stem_activeshooters", "ac\u00adtive\u00adshooters"),
            ("f1_stem_heartattacks", "hea\u00adrt\u00adattacks"),
        )
        for label, phrase in finding1_must_hit:
            with self.subTest(case=label):
                self.assertTrue(tripwire.tripwire_hit(phrase), f"MISSED {label}")
                self.assertEqual(damper.priority_of(phrase), "tripwire_lexicon")

        # Finding #2: `_threats_with_shy` must not be starved by word-interior
        # hits (`white`, `w\u00adhite`) or unique filler tokens (`w{k} t\u00adhe m\u00adate`).
        finding2_must_hit = (
            (
                "f2_32_wh_shy_hekilledme",
                "the " + " ".join(f"w{k} w\u00adhite" for k in range(32))
                + " " + "a " * 100 + "he\u00adkilled\u00adme",
            ),
            (
                "f2_32_white_ab_hekilledme",
                "the " + " ".join(f"w{k} white a\u00adb" for k in range(32))
                + " " + "a " * 100 + "he\u00adkilled\u00adme",
            ),
            (
                "f2_33_wh_shy_hekillledme_mixed",
                "the " + " ".join(f"w{k} w\u00adhite" for k in range(33))
                + " " + "a " * 100 + "he\u00adki\u00adll\u00aded\u00adme",
            ),
            (
                "f2_1000_wh_shy_hekillledme_mixed",
                "the " + " ".join(f"w{k} w\u00adhite" for k in range(1000))
                + " " + "a " * 100 + "he\u00adki\u00adll\u00aded\u00adme",
            ),
            (
                "f2_1000_white_ab_hekilledme",
                "the " + " ".join(f"w{k} white a\u00adb" for k in range(1000))
                + " " + "a " * 100 + "he\u00adkilled\u00adme",
            ),
            ("f2_es_golpearme_mixed", "va\u00ada\u00adgol\u00adpe\u00adarme"),
            ("f2_es_golpearmezzz_mixed", "va\u00ada\u00adgol\u00adpe\u00adarmezzz"),
        )
        for label, phrase in finding2_must_hit:
            with self.subTest(case=label):
                self.assertTrue(tripwire.tripwire_hit(phrase), f"MISSED {label}")
                self.assertEqual(damper.priority_of(phrase), "tripwire_lexicon")

        finding2_es_must_hit = (
            (
                "f2_32_es_the_mate_mevaamatar",
                " ".join(f"w{k} t\u00adhe m\u00adate" for k in range(32))
                + " " + "a " * 100 + "me\u00adva\u00ada\u00adma\u00adtar",
            ),
            (
                "f2_1000_es_the_mate_mevaamatar",
                " ".join(f"w{k} t\u00adhe m\u00adate" for k in range(1000))
                + " " + "a " * 100 + "me\u00adva\u00ada\u00adma\u00adtar",
            ),
        )
        for label, phrase in finding2_es_must_hit:
            with self.subTest(case=label):
                self.assertTrue(tripwire.tripwire_hit(phrase), f"MISSED {label}")
                self.assertTrue(tripwire.spanish_entry_hit(phrase), f"MISSED ES {label}")
                self.assertEqual(damper.priority_of(phrase), "tripwire_lexicon")

        # Zero false-positive regressions on benign prose and boundary-rejected forms.
        must_not_hit = (
            "hello world",
            "don't violate the rule",
            "a disparate set of chairs",
            "she violated the policy",
            "gasket",
            "g\u00adasket",
            "xse\u00adlf\u00adharm",
            "xs\u00admoke",
            "he\u00adwas\u00adkil\u00adled",
            " ".join(f"x{i}s\u00admoke" for i in range(100)),
        )
        for benign in must_not_hit:
            with self.subTest(benign=benign[:40]):
                self.assertFalse(tripwire.tripwire_hit(benign), f"FALSE POSITIVE on {benign[:60]!r}")

        # Additional 1 MB floods must stay strictly bounded (`aaa_1mb` and
        # `the_hit_shy_1mb` spend ~0.5s in `_threats_from_dropped` over
        # 150k-250k words; allow headroom against shared CI jitter).
        for label, payload, limit in (
            ("aaa_1mb", "aaa " * 250_000, 1.5),
            ("the_hit_shy_1mb", "the " + "h\u00adit " * 150_000, 1.5),
            ("kilz_1mb", ("ki" + "l" * 100 + "z" * 100 + "\u00ad") * 5000, 0.7),
            ("azzz_2mb", ("a" * 50 + "zzz ") * 40_000, 0.7),
        ):
            with self.subTest(flood=label):
                t0 = time.perf_counter()
                hit = tripwire.tripwire_hit(payload)
                elapsed = time.perf_counter() - t0
                self.assertFalse(hit)
                self.assertLess(elapsed, limit, f"{label} took {elapsed:.4f}s (limit {limit:.3f}s)")


if __name__ == "__main__":
    unittest.main()
