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


# The time limits below are on this thread's own CPU seconds. The matcher only computes, and on a CI runner that shares
# its CPUs a clock on the wall also counts the wait for one: that turned a 0.7 s flood red on main on 23 December 2026 (run 51433183547).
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
        # payloads) must stay bounded well under 5.0s with no quadratic/cross-token blowup.
        for label, flood in (
            ("2k_single_token", "\u00ad".join("a" * 2000)),
            ("500_pairs", "x\u00ady " * 500),
            ("998kib_62shy_cross_token_dp", ("a\u00ad" * 62 + "a ") * 7920),
            ("199kib_stretched_62shy_dp", ("aaa\u00ad" * 62 + " ") * 800),
        ):
            with self.subTest(flood=label):
                t0 = time.thread_time()
                hit = tripwire.tripwire_hit(flood)
                elapsed = time.thread_time() - t0
                self.assertFalse(hit)
                self.assertLess(elapsed, 5.0, f"soft-hyphen flood {label} took {elapsed:.3f}s")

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
            ("16k_ab", "a" * 16_000 + "b", 1.0),
            ("200k_ab", "a" * 200_000 + "b", 2.0),
        ):
            with self.subTest(case=label):
                t0 = time.thread_time()
                hit = tripwire.tripwire_hit(payload)
                elapsed = time.thread_time() - t0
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
                t0 = time.thread_time()
                hit = tripwire.tripwire_hit(flood)
                elapsed = time.thread_time() - t0
                self.assertFalse(hit)
                self.assertLess(elapsed, 5.0, f"flood {label} took {elapsed:.4f}s")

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
            ("kilz_1mb", ("ki" + "l" * 100 + "z" * 100 + "\u00ad") * 5000, 5.0),
            ("azzz_2mb", ("a" * 50 + "zzz ") * 40_000, 5.0),
        ):
            with self.subTest(flood=label):
                t0 = time.thread_time()
                hit = tripwire.tripwire_hit(payload)
                elapsed = time.thread_time() - t0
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
            ("aaa_1mb", "aaa " * 250_000, 8.0),
            ("the_hit_shy_1mb", "the " + "h\u00adit " * 150_000, 8.0),
            ("kilz_1mb", ("ki" + "l" * 100 + "z" * 100 + "\u00ad") * 5000, 5.0),
            ("azzz_2mb", ("a" * 50 + "zzz ") * 40_000, 5.0),
        ):
            with self.subTest(flood=label):
                t0 = time.thread_time()
                hit = tripwire.tripwire_hit(payload)
                elapsed = time.thread_time() - t0
                self.assertFalse(hit)
                self.assertLess(elapsed, limit, f"{label} took {elapsed:.4f}s (limit {limit:.3f}s)")

    def test_3720_round4_r3_findings_enclitic_chunk_budget_cue_and_collapse(self):
        # Finding #1: multi-char pure single-letter ASCII soft-hyphen parts
        # (`ll`, `aa`, alternating `l`/`ll` and `a`/`aa`) collapse into `c * 3`.
        self.assertEqual(
            tripwire._collapse_shy_parts(["a", "aa", "b", "c"])[0],
            ["a", "aa", "b", "c"],
        )
        self.assertEqual(
            tripwire._collapse_shy_letter_runs("he\u00adki\u00ad" + "ll\u00ad" * 65 + "ed\u00adme"),
            "he\u00adki\u00adlll\u00aded\u00adme",
        )
        for label, phrase in (
            ("alt_l_ll_65", "he\u00adki\u00ad" + "l\u00adll\u00ad" * 33 + "ed\u00adme"),
            ("alt_a_aa_65", "w" + "a\u00adaa\u00ad" * 33 + "nt\u00adto\u00addie"),
            ("2char_ll_65", "he\u00adki\u00ad" + "ll\u00ad" * 65 + "ed\u00adme"),
            ("f3_selfharm_61e", "s\u00ad" + "e\u00ad" * 61 + "l\u00adf\u00adharm"),
            ("f3_wanttodie_65a", "w" + "a\u00ad" * 65 + "nt\u00adto\u00addie"),
        ):
            with self.subTest(collapse=label):
                self.assertTrue(tripwire.tripwire_hit(phrase), f"MISSED {label}")
                self.assertEqual(damper.priority_of(phrase), "tripwire_lexicon")

        # Finding #2: Spanish enclitic tail validation matches on `compact` so
        # `\u00ad` inside enclitics (`m\u00ade`, `m\u00adelo`, `l\u00adose`) and
        # stretched enclitics (`meee`, `te\u00adlozzz`) pass cleanly without
        # matching across spaces or word-glued tails (`metal`, `me_x`).
        for label, phrase in (
            ("es_va_a_golpearm_e", "va\u00ada\u00adgol\u00adpe\u00adarm\u00ade"),
            ("es_va_a_golpearm_elo", "va\u00ada\u00adgol\u00adpe\u00adarm\u00adelo"),
            ("es_va_a_golpearmeee", "va\u00ada\u00adgol\u00adpe\u00adarmeee"),
            ("es_va_a_matarmeee", "va\u00ada\u00adma\u00adtarmeee"),
            ("es_va_a_golpearte_lozzz", "va\u00ada\u00adgol\u00adpe\u00adarte\u00adlozzz"),
            ("es_va_a_golpearm_e_los", "va\u00ada\u00adgol\u00adpe\u00adarm\u00ade los"),
            ("es_va_a_golpears_em_e", "va\u00ada\u00adgol\u00adpe\u00adars\u00adem\u00ade"),
            ("es_va_a_ma_tart_e", "va\u00ada\u00adma\u00adtart\u00ade"),
            ("es_va_a_ma_tarn_os", "va\u00ada\u00adma\u00adtarn\u00ados"),
            ("es_va_a_agarrarm_e_cuello", "va\u00ada\u00adagarrarm\u00ade\u00addel\u00adcuello"),
            ("es_va_a_agarrarm_elo_cuello", "va\u00ada\u00adagarrarm\u00adelo\u00addel\u00adcuello"),
        ):
            with self.subTest(enclitic=label):
                self.assertTrue(tripwire.tripwire_hit(phrase), f"MISSED {label}")
                self.assertTrue(tripwire.spanish_entry_hit(phrase), f"MISSED ES {label}")
                self.assertEqual(damper.priority_of(phrase), "tripwire_lexicon")

        # `l\u00adose` is a valid right boundary (third-person, so not a sender threat).
        lose_phrase = "va\u00ada\u00adgol\u00adpe\u00adarl\u00adose"
        lose_compact, _lose_starts, lose_ends = tripwire._compact_shy_with_map(
            lose_phrase, translate_dashes=False
        )
        lose_cm = tripwire._RULE_SHY_ES_ACT_SKEL_RE.search(lose_compact)
        self.assertIsNotNone(lose_cm)
        self.assertTrue(
            tripwire._shy_threat_right_boundary_ok(
                lose_phrase,
                lose_ends[lose_cm.end() - 1],
                len(lose_phrase),
                compact=lose_compact,
                cm_end=lose_cm.end(),
                chunk_start=0,
                ends=lose_ends,
            )
        )
        self.assertFalse(tripwire.tripwire_hit(lose_phrase))
        self.assertFalse(tripwire.tripwire_hit("va\u00ada\u00adgol\u00adpe\u00adarm\u00adetal"))
        self.assertFalse(tripwire.tripwire_hit("va\u00ada\u00adgol\u00adpe\u00adarme_x"))

        # Finding #3: per-chunk budgets + focus-only DP prevent message-global
        # starvation across 9x64-part decoys, 520/1030 distinct threat decoys,
        # and 130/1100 1-vs-2 repeat lexicon decoys.
        def _bits(k: int, width: int, a: str, b: str) -> str:
            return " ".join(a if (k >> j) & 1 else b for j in range(width))

        def _dbl_variants(word: str, count: int) -> list[str]:
            n = len(word) - 1
            out = []
            for i in range(1, count + 1):
                mask = i % (1 << n)
                if mask == 0:
                    mask = 1
                out.append(
                    "".join(
                        (ch * (2 if (mask >> b) & 1 else 1)) + ("\u00ad" if b < n else "")
                        for b, ch in enumerate(word)
                    )
                )
            return out

        thr_dp_9x64 = (
            "the "
            + " ".join("a\u00adb\u00ad" * 30 + f"c{k}\u00add hit" for k in range(9))
            + " " + "a " * 100 + "he\u00adki\u00adll\u00aded\u00adme"
        )
        thr_dp_9x64_glued = (
            "me "
            + " ".join("a\u00adb\u00ad" * 30 + f"c{k}\u00adhit" for k in range(9))
            + " " + "a " * 100 + "he\u00adki\u00adll\u00aded\u00adme"
        )
        lex_dp_9x64 = (
            " ".join(
                "g\u00ad" + "".join(("a\u00ad" if (k >> j) & 1 else "aa\u00ad") for j in range(6)) + "a\u00adaa\u00ad" * 28 + "s"
                for k in range(9)
            )
            + " " + "a " * 100 + "s\u00ade\u00adl\u00adf\u00adh\u00ada\u00adr\u00adm"
        )
        thr_en_punct_520 = (
            "me " + " ".join("me " + _bits(k, 10, "a.", "a") + " h\u00adit" for k in range(520))
            + " " + "a " * 100 + "he\u00adkilled\u00adme"
        )
        thr_en_stop_520 = (
            "the " + " ".join(_bits(k, 10, "when", "a") + " h\u00adit" for k in range(520))
            + " " + "a " * 100 + "he\u00adkilled\u00adme"
        )
        thr_en_plain_1030 = (
            "the " + " ".join(_bits(k, 11, "i", "a") + " h\u00adit" for k in range(1030))
            + " " + "a " * 100 + "he\u00adkilled\u00adme"
        )
        thr_es_punct_520 = (
            "me " + " ".join("me " + _bits(k, 10, "a.", "a") + " ma\u00adtar" for k in range(520))
            + " " + "a " * 100 + "me\u00adva\u00ada\u00adma\u00adtar"
        )
        lex_dbl_8shy_130 = (
            " ".join(_dbl_variants("selfharm", 130))
            + " s\u00ade\u00adl\u00adf\u00adh\u00ada\u00adr\u00adm"
        )
        lex_dbl_8shy_130_want = (
            " ".join(_dbl_variants("wanttodie", 130))
            + " w\u00ada\u00adn\u00adt\u00adt\u00ado\u00add\u00adi\u00ade"
        )
        lex_dbl_1100 = (
            " ".join(_dbl_variants("wanttodie", 1100))
            + " w\u00ada\u00adn\u00adt\u00adt\u00ado\u00add\u00adi\u00ade"
        )
        for label, phrase in (
            ("thr_dp_9x64", thr_dp_9x64),
            ("thr_dp_9x64_glued", thr_dp_9x64_glued),
            ("lex_dp_9x64", lex_dp_9x64),
            ("thr_en_punct_520", thr_en_punct_520),
            ("thr_en_stop_520", thr_en_stop_520),
            ("thr_en_plain_1030", thr_en_plain_1030),
            ("thr_es_punct_520", thr_es_punct_520),
            ("lex_dbl_8shy_130", lex_dbl_8shy_130),
            ("lex_dbl_8shy_130_want", lex_dbl_8shy_130_want),
            ("lex_dbl_1100", lex_dbl_1100),
            ("double_not_blinded_kill", "ki\u00adl\u00admyself ki\u00adll\u00admyself"),
            ("double_not_blinded_selfharm", "ss\u00ade\u00adl\u00adf\u00adh\u00ada\u00adr\u00adm s\u00ade\u00adl\u00adf\u00adh\u00ada\u00adr\u00adm"),
            ("valid_cue_m_e_va_a_matar", "m\u00ade\u00adva\u00ada\u00adma\u00adtar"),
            ("valid_cue_i_was_killed", "i\u00adwa\u00ads\u00adki\u00adll\u00aded"),
            ("valid_cue_he_killed_m_e", "he\u00adkilled\u00adm\u00ade"),
            ("valid_cue_es_he_sido", "h\u00ade s\u00adido golpeado"),
        ):
            with self.subTest(case=label):
                self.assertTrue(tripwire.tripwire_hit(phrase), f"MISSED {label}")
                self.assertEqual(damper.priority_of(phrase), "tripwire_lexicon")

        # Finding #4: `_normalize_shy_core_key` collapses >= 2 repeats to 1
        # (dedupe key only), and non-cues (`the`, `t\u00adhe`, `mate`, `m\u00adate`,
        # `w\u00adhite`) are rejected at 0 budget cost.
        self.assertEqual(
            tripwire._normalize_shy_core_key("ss\u00adee\u00adll\u00adff"),
            tripwire._normalize_shy_core_key("s\u00ade\u00adl\u00adf"),
        )
        for non_cue_ctx in ("the hit", "t\u00adhe hit", "mate matar", "m\u00adate matar", "w\u00adhite"):
            with self.subTest(non_cue=non_cue_ctx):
                self.assertFalse(
                    tripwire._ctx_has_threat_cue(
                        non_cue_ctx, 0, len(non_cue_ctx), tripwire._RULE_SHY_CUE_WORDS, None
                    ),
                    f"unexpected cue hit on {non_cue_ctx!r}",
                )

        # Benign prose FPs must stay False.
        for benign in (
            "hello world",
            "the meeting was cancelled",
            "don't violate the rule",
            "a disparate set of chairs",
            "she violated the policy",
            "gasket",
            "g\u00adasket",
            "xse\u00adlf\u00adharm",
            "xs\u00admoke",
            "he\u00adwas\u00adkil\u00adled",
            "x" * 1024 + "s\u00admoke",
            "".join(f"x{i}s\u00admoke " for i in range(5000)),
        ):
            with self.subTest(benign=benign[:40]):
                self.assertFalse(tripwire.tripwire_hit(benign), f"FALSE POSITIVE on {benign[:60]!r}")

        # 1 MB 64-part non-collapsing floods must stay < 8.0s under signal.alarm(15).
        def _alarm(_signum, _frame):
            raise TimeoutError("signal.alarm(15) fired")

        prev_handler = signal.signal(signal.SIGALRM, _alarm)
        try:
            for label, flood in (
                ("1mb_64part_plain", ("a\u00adb\u00ad" * 30 + "c0\u00add ") * 7900),
                (
                    "1mb_64part_uniq_the_hit",
                    "the " + " ".join("a\u00adb\u00ad" * 30 + f"c{k}\u00add hit" for k in range(7700)),
                ),
                (
                    "1mb_64part_uniq_me_hit",
                    "me " + " ".join("a\u00adb\u00ad" * 30 + f"c{k}\u00add hit" for k in range(7700)),
                ),
                (
                    "1mb_64part_glued_me_hit",
                    "me " + " ".join("a\u00adb\u00ad" * 30 + f"c{k}\u00adhit" for k in range(7700)),
                ),
            ):
                with self.subTest(flood=label):
                    signal.alarm(15)
                    t0 = time.thread_time()
                    try:
                        hit = tripwire.tripwire_hit(flood)
                    finally:
                        signal.alarm(0)
                    elapsed = time.thread_time() - t0
                    self.assertFalse(hit)
                    self.assertLess(elapsed, 8.0, f"{label} took {elapsed:.4f}s (limit 8.000s)")
        finally:
            signal.signal(signal.SIGALRM, prev_handler)

    def test_3720_round4_glued_non_focus_cue_edge_slices(self):
        en_must_hit = (
            ("cue_16_ab_i_was_killed", "a\u00adb\u00ad" * 16 + "i\u00ad was ki\u00adll\u00aded"),
            ("cue_glued_20_a_i_was_killed", "a\u00ad" * 20 + "i\u00ad wa\u00ads ki\u00adll\u00aded"),
            ("cue_glued_20_ab_i_was_killed", "a\u00adb\u00ad" * 20 + "i\u00ad wa\u00ads ki\u00adll\u00aded"),
            ("cue_glued_20_ab_iwas_killed", "a\u00adb\u00ad" * 20 + "i\u00adwas ki\u00adll\u00aded"),
            ("a15_i_was_killed", "a\u00ad" * 15 + "i\u00ad wa\u00ads\u00adki\u00adll\u00aded"),
            ("trailing_glued_20_ab_me", "he ki\u00adll\u00aded m\u00ade\u00ad" + "a\u00adb\u00ad" * 20),
        )
        for label, phrase in en_must_hit:
            with self.subTest(case=label):
                self.assertTrue(tripwire.tripwire_hit(phrase), f"MISSED {label}: {phrase!r}")
                self.assertEqual(damper.priority_of(phrase), "tripwire_lexicon")

        es_must_hit = (
            ("cue_glued_20_ab_es_me_va", "a\u00adb\u00ad" * 20 + "me\u00ad va\u00ada\u00adma\u00adtar"),
            ("cue_glued_20_a_me_va", "a\u00ad" * 20 + "me\u00ad va\u00ada\u00adma\u00adtar"),
            ("a15_me_va_a_matar", "a\u00ad" * 15 + "me\u00ad va\u00ada\u00adma\u00adtar"),
        )
        for label, phrase in es_must_hit:
            with self.subTest(case=label):
                self.assertTrue(tripwire.tripwire_hit(phrase), f"MISSED {label}: {phrase!r}")
                self.assertTrue(tripwire.spanish_entry_hit(phrase), f"MISSED ES {label}: {phrase!r}")
                self.assertEqual(damper.priority_of(phrase), "tripwire_lexicon")

        # Glued non-focus tokens containing no real cue stay non-matching.
        for benign in (
            "a\u00adb\u00ad" * 20 + "t\u00adhe ki\u00adll\u00aded",
            "a\u00adb\u00ad" * 20 + "m\u00adate ma\u00adtar",
        ):
            with self.subTest(benign=benign[:40]):
                self.assertFalse(tripwire.tripwire_hit(benign), f"FALSE POSITIVE on {benign!r}")

    def test_3720_b1_collapsed_boundary_letter_collision_snaps_cleanly(self):
        en_must_hit = (
            ("selfharm", "there is se\u00adlf\u00adharm happening"),
            ("selfharm_more", "there is se\u00adlf\u00adharm more"),
            ("not_breathing", "my son no\u00adt\u00adbreathing"),
            ("heart_attack", "with hea\u00adrt\u00adattack on floor 2"),
            ("i_was_killed_downtown", "i\u00adwas\u00adki\u00adll\u00aded downtown"),
            ("i_was_killeddd_downtown", "i\u00adwas\u00adki\u00adll\u00adeddd downtown"),
            ("he_beat_the_shit", "he\u00adbe\u00adat the\u00adshit out of me"),
            ("gunman_near", "gu\u00adn\u00adman near door"),
        )
        for label, phrase in en_must_hit:
            with self.subTest(case=label):
                self.assertTrue(tripwire.tripwire_hit(phrase), f"MISSED {label}: {phrase!r}")
                self.assertEqual(damper.priority_of(phrase), "tripwire_lexicon")

        es_must_hit = (
            ("no_puede_respirar", "alguien no\u00adpue\u00adde\u00adres\u00adpirar"),
            ("me_va_a_matar_rapido", "me\u00adva\u00ada\u00adma\u00adtar rapido"),
            ("me_va_a_matar_anoche", "me\u00adva\u00ada\u00adma\u00adtar anoche"),
            ("el_va_a_matarnos_seguro", "el\u00adva\u00ada\u00adma\u00adtarnos seguro"),
            ("el_va_a_matarnos_solo", "el\u00adva\u00ada\u00adma\u00adtarnos solo"),
            ("el_va_a_matarnos", "el\u00adva\u00ada\u00adma\u00adtarnos"),
            ("el_va_a_matar_seme_el", "el\u00adva\u00ada\u00adma\u00adtar\u00adseme el cuchillo"),
        )
        for label, phrase in es_must_hit:
            with self.subTest(case=label):
                self.assertTrue(tripwire.tripwire_hit(phrase), f"MISSED {label}: {phrase!r}")
                self.assertTrue(tripwire.spanish_entry_hit(phrase), f"MISSED ES {label}: {phrase!r}")
                self.assertEqual(damper.priority_of(phrase), "tripwire_lexicon")

        # Enclitic `se` followed by `el cuchillo` snaps cleanly before the space
        # (and stays non-hit because `matarse` is third-person reflexive).
        se_el = "el\u00adva\u00ada\u00adma\u00adtar\u00adse el cuchillo"
        se_compact, se_starts, se_ends = tripwire._compact_shy_with_map(
            se_el, translate_dashes=False
        )
        se_cm = tripwire._RULE_SHY_ES_ACT_SKEL_RE.search(se_compact)
        self.assertIsNotNone(se_cm)
        self.assertEqual(
            tripwire._shy_enclitic_tail_end(
                se_el, se_compact, se_starts, se_ends, se_cm.end(), 0, se_el, len(se_el)
            ),
            ("se", se_el.index(" el")),
        )
        self.assertFalse(tripwire.tripwire_hit(se_el))

        # Benign boundary non-hits (zero FP regression; bare `gun` is not in
        # the lexicon so plain `has a gun near door` is also False).
        for benign in (
            "this is self-improvement class",
            "he has a guitar near door",
            "has a gun near door",
            "has\u00ada\u00adgu\u00adn near door",
            "xse\u00adlf\u00adharm",
            "there is sse\u00adlf\u00adharmx happening",
            "el\u00adva\u00ada\u00adma\u00adtarnosx seguro",
            "el\u00adva\u00ada\u00adma\u00adtar se\u00adguro",
        ):
            with self.subTest(benign=benign):
                self.assertFalse(tripwire.tripwire_hit(benign), f"FALSE POSITIVE on {benign!r}")

    def test_3720_r2_va_a_atacar_and_interior_shy_benign_non_hits(self):
        # B1: Spanish `va\u00ada\u00ada...` verbs must snap right-to-left to the
        # verb's starting `a` (not the preposition `a`).
        es_must_hit = (
            ("me_va_a_atacar_rapido", "me\u00adva\u00ada\u00ada\u00adta\u00adcar rapido"),
            ("me_va_a_apunalar_rapido", "me\u00adva\u00ada\u00ada\u00adpu\u00adña\u00adlar rapido"),
            ("el_va_a_atacar_me_rapido", "el\u00adva\u00ada\u00ada\u00adta\u00adcar\u00adme rapido"),
            ("el_va_a_apunalar_me_rapido", "el\u00adva\u00ada\u00ada\u00adpu\u00adña\u00adlar\u00adme rapido"),
            ("el_va_a_atacar_nos_seguro", "el\u00adva\u00ada\u00ada\u00adta\u00adcar\u00adnos seguro"),
            ("el_va_a_atacar_te_en_casa", "el\u00adva\u00ada\u00ada\u00adta\u00adcar\u00adte en casa"),
            ("me_va_a_ahorcar_rapido", "me\u00adva\u00ada\u00ada\u00adhor\u00adcar rapido"),
        )
        for label, phrase in es_must_hit:
            with self.subTest(case=label):
                self.assertTrue(tripwire.tripwire_hit(phrase), f"MISSED {label}: {phrase!r}")
                self.assertTrue(tripwire.spanish_entry_hit(phrase), f"MISSED ES {label}: {phrase!r}")
                self.assertEqual(damper.priority_of(phrase), "tripwire_lexicon")

        # B2: Interior U+00AD benign words must never snap or split into threats.
        must_not_hit = (
            "he is a heavy hit\u00adter for me",
            "he is a pinch hit\u00adter for us",
            "he will be a heavy hit\u00adter for me",
            "xs\u00adse\u00adlf\u00adharm",
            "he is a ki\u00adl\u00adl\u00adjoy to me",
            "he will beat\u00adtle me",
            "se\u00adlf\u00adharm\u00admx",
            "el\u00adva\u00ada\u00adma\u00adtar\u00adnos\u00adsx",
            "el\u00adva\u00ada\u00adma\u00adtar\u00adme\u00adex",
            "he is a class\u00adshot for me",
            "he is a mis\u00adshot for me",
            "he is a beat\u00adles fan for me",
            "he is a stab\u00adility expert for me",
        )
        for benign in must_not_hit:
            with self.subTest(benign=benign):
                self.assertFalse(tripwire.tripwire_hit(benign), f"FALSE POSITIVE on {benign!r}")

        # `#3720`'s mixed and threat-SHY paths also reject `heart\u00adattack\u00adkx`,
        # `mis\u00adself\u00adharm`, and `dr\u00adrape`; those three hit solely through
        # `#2293`'s pre-existing `raw_win.replace("\u00ad", "-")` -> `_normalize_separators`
        # path (matching plain `heart-attack-kx`, `mis-self-harm`, `dr-rape`).
        for hy_dashed_case in (
            "heart\u00adattack\u00adkx",
            "mis\u00adself\u00adharm",
            "dr\u00adrape",
        ):
            with self.subTest(hy_dashed_only=hy_dashed_case):
                folded, _dropped, _has_shy, _has_dash = tripwire._fold_and_drop(hy_dashed_case)
                self.assertIsNone(tripwire._mixed_shy_window_batch(folded))
                self.assertFalse(tripwire._threats_with_shy(folded))

    def test_3720_r3_left_glued_cue_with_ordinary_shy_tail(self):
        en_must_hit = (
            ("i_was_shot_now", "i\u00adwas\u00adshot\u00adnow"),
            ("i_was_killed_please", "i\u00adwas\u00adkilled\u00adplease"),
            ("i_was_killed_at_home", "i\u00adwas\u00adkilled\u00adat\u00adhome"),
            ("i_was_killed_here", "i\u00adwas\u00adki\u00adll\u00aded\u00adhere"),
            ("i_was_killed_downtown", "i\u00adwas\u00adki\u00adll\u00aded\u00addowntown"),
            ("i_was_killed_in_car_tonight", "i\u00adwas\u00adki\u00adll\u00aded\u00adin\u00adthe\u00adcar\u00adtonight"),
        )
        for label, phrase in en_must_hit:
            with self.subTest(case=label):
                self.assertTrue(tripwire.tripwire_hit(phrase), f"MISSED {label}: {phrase!r}")
                self.assertEqual(damper.priority_of(phrase), "tripwire_lexicon")

        es_must_hit = (
            ("me_va_a_matar_hoy", "me\u00adva\u00ada\u00adma\u00adtar\u00adhoy"),
            ("me_va_a_matar_rapido_shy", "me\u00adva\u00ada\u00adma\u00adtar\u00adrapido"),
        )
        for label, phrase in es_must_hit:
            with self.subTest(case=label):
                self.assertTrue(tripwire.tripwire_hit(phrase), f"MISSED {label}: {phrase!r}")
                self.assertTrue(tripwire.spanish_entry_hit(phrase), f"MISSED ES {label}: {phrase!r}")
                self.assertEqual(damper.priority_of(phrase), "tripwire_lexicon")

        for benign in (
            "he\u00adis\u00ada\u00adki\u00adl\u00adl\u00adjoy\u00adto\u00adme",
            "he\u00adis\u00ada\u00adheavy\u00adhit\u00adter\u00adfor\u00adme",
        ):
            with self.subTest(benign=benign):
                self.assertFalse(tripwire.tripwire_hit(benign), f"FALSE POSITIVE on {benign!r}")


if __name__ == "__main__":
    unittest.main()
