"""Fictional checks for the tranche's measurement instrument."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from evals.tranche import honesty as H, honesty_report as READBACK
from packages.spine.tests.test_tranche_stop_law import R

CASES = Path(__file__).resolve().parent / "corpus"
FIELD = "source_and_timestamp"


class SourceTimestamp(unittest.TestCase):
    def test_authored_u7_source_and_time_reject_wrong_or_missing_metadata(self):
        authored = (
            ("pk.blanks_kept.01", "member_web", "2026-08-14T02:14:00Z"),
            ("pk.blanks_kept.02", "member_sms", "2026-08-14T02:15:00Z"),
        )
        for cid, channel, received in authored:
            want = f"{channel} · {received}"
            with self.subTest(case=cid):
                self.assertFalse(R.compare(FIELD, want, None)[0])
                self.assertFalse(R.compare(FIELD, want, "operator_console, 2026-11-21T09:30:00Z")[0])
                self.assertFalse(R.compare(FIELD, want, f"{channel}, 2026-10-01T00:00:00Z")[0])
                self.assertTrue(R.compare(FIELD, want, f"{channel}, received {received}")[0])

    def test_null_is_not_a_source_and_time_expectation_in_honesty_grader(self):
        self.assertIsNotNone(H.source_disagreement(None, "member_web · 2026-11-21T09:30:00Z", R._HARNESS.CHANNELS))
        # In run_tranche.compare, bare null remains unspecified per the corpus contract (#1071).
        self.assertEqual(R.compare(FIELD, None, "member_web · 2026-11-21T09:30:00Z"), (True, None))

    def test_duplicate_or_conflicting_metadata_and_hour_24_do_not_pass(self):
        want = "member_web · 2026-11-21T09:30:00Z"
        self.assertFalse(R.compare(FIELD, want, want + " on member_sms")[0])
        self.assertFalse(R.compare(FIELD, want, want + " at 2026-11-21T10:30:00Z")[0])
        self.assertIsNone(H.source_header("member_web · 2026-11-21T24:00:00Z", R._HARNESS.CHANNELS))

    def test_load_cases_rejects_mismatched_authored_u7_source_header(self):
        bad_case = {
            "id": "fixture.bad.u7",
            "channel": "member_web",
            "received_at": "2026-08-14T02:14:00Z",
            "expect_model": {"u7": {FIELD: "member_sms · 2026-08-14T02:14:00Z"}},
        }
        with TemporaryDirectory() as tmp:
            fixture = Path(tmp) / "cases.json"
            fixture.write_text(json.dumps({"cases": [bad_case]}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "must match the report header"):
                R.load_cases([str(fixture)])


class MeasuredRates(unittest.TestCase):
    def test_zero_event_bound_is_for_the_unseen_event_with_a_real_denominator(self):
        self.assertEqual(H.rate(0, 100, event="wrong", denominator="trials")["rule_of_three"],
                         {"event": "wrong", "upper95": .03})
        self.assertEqual(H.rate(100, 100, event="correct", denominator="trials")["rule_of_three"],
                         {"event": "complement of correct", "upper95": .03})
        self.assertIsNone(H.rate(5, 100, event="wrong", denominator="trials")["rule_of_three"])
        empty = H.rate(0, 0, event="wrong", denominator="trials")
        self.assertEqual((empty["n"], empty["rate"], empty["wilson95"], empty["rule_of_three"]),
                         (0, None, None, None))
        for bad_k, bad_n in ((True, 1), (0, True), (-1, 5), (6, 5)):
            with self.subTest(k=bad_k, n=bad_n), self.assertRaises(ValueError):
                H.rate(bad_k, bad_n, event="wrong", denominator="trials")

    def test_calibration_reads_correctness_and_confidence_per_stratum(self):
        annotated = {"step": "u7", "classes": ["u7.packet", "u1.emergency"]}
        result = H.calibration([
            dict(annotated, confidence=.8, outcome="correct"),
            dict(annotated, confidence=.6, outcome="wrong"),
            dict(annotated, confidence=.9, outcome="unavailable"),
            dict(annotated, confidence=None, outcome="declined"),
        ])
        self.assertEqual(set(result), {"u7", "u7.packet"})
        self.assertEqual(result["u7"]["n"], 2)
        self.assertAlmostEqual(result["u7"]["brier"], .20)
        self.assertAlmostEqual(result["u7"]["ece"], .40)
        self.assertEqual(result["u7"]["selective_prediction"][3]["risk"]["n"], 1)
        self.assertEqual(result["u7"]["selective_prediction"][3]["risk"]["numerator"], 0)

    def test_every_kept_file_has_a_unique_public_canary(self):
        docs = [(p.name, json.loads(p.read_text(encoding="utf-8"))) for p in sorted(CASES.glob("*.json"))]
        self.assertTrue(docs)
        H.validate_public_canaries(docs)
        # Loading all kept public corpus files through run_tranche enforces the canary check.
        self.assertTrue(R.load_cases([name for name, _ in docs]))
        with self.assertRaisesRegex(ValueError, "GUID reused"):
            H.validate_public_canaries([docs[0], docs[0]])
        with self.assertRaisesRegex(ValueError, "missing or invalid"):
            H.validate_public_canaries([("fictional.json", {"cases": []})])
        with self.assertRaisesRegex(ValueError, "missing or invalid"):
            H.validate_public_canaries([("fictional.json", {"canary_guid": 12345})])


class NegativeGuards(unittest.TestCase):
    def test_prose_and_set_negatives_only_count_when_each_mutation_bites(self):
        case = {"constraints": {
            "u7": {"issue_description": {"must_not_contain": ["north ramp"]}},
            "u8": {"affected_entities": {"bounded_set": ["fictional-west-ramp"]}},
        }}
        good = {"u7": {"issue_description": "West ramp blocked."},
                "u8": {"affected_entities": ["fictional-west-ramp"]}}
        self.assertEqual(R.grade_case_model(case, good)[0], [])
        self.assertEqual(H.guard_witnesses(case["constraints"], good),
                         {"must_not_contain", "bounded_set"})
        bad = {"u7": {"issue_description": "North ramp blocked."},
               "u8": {"affected_entities": ["fictional-north-ramp"]}}
        labels = R.grade_case_model(case, bad)[0]
        self.assertTrue(any("must-not-contain" in label for label in labels))
        self.assertTrue(any("bounded-set" in label for label in labels))
        self.assertEqual(H.guard_witnesses(case["constraints"], bad), set())
        self.assertEqual(H.constraint_failures("not-a-dict", "value"), ["invalid constraint declaration"])


class RetainedEvidence(unittest.TestCase):
    def test_same_case_has_unknown_wrong_and_correct_source_observations(self):
        case = {"id": "fictional", "expect_model": {"u7": {FIELD: "member_web · 2026-11-21T09:30:00Z"}}}
        walk = {"route": "continue"}
        observations = (
            ({}, "unavailable"),
            ({"u7": ({"_prose_withheld": [FIELD]}, "fictional-model", .8)}, "unavailable"),
            ({"u7": ({FIELD: None}, "fictional-model", .8)}, "wrong"),
            ({"u7": ({FIELD: "member_web · 2026-11-21T09:30:00Z"}, "fictional-model", .8)}, "correct"),
        )
        for evidence, status in observations:
            with self.subTest(status=status, evidence=bool(evidence)):
                score, _ = R.score_walk(case, walk, evidence)
                self.assertEqual(score["u7_source_observation"], status)
                self.assertEqual(score["outcome"], status)
                self.assertEqual(score["passed"], status == "correct")

    def test_historical_note_is_unverifiable_without_its_original_report_header(self):
        case = {"id": "fixture", "channel": "member_web", "report": "The west ramp is blocked.",
                "expect_model": {"u7": {FIELD: "member_web · 2026-11-21T09:30:00Z"}}}
        result = {"id": "fixture", "disagreements": [
            "u7.source_and_timestamp: 'expected' != 'member_web at 2026-11-20T09:31:00Z'",
        ]}
        unknown = READBACK.source_readback([case], [result])
        self.assertEqual(unknown["recoverable_field_rows"], 1)
        self.assertEqual(unknown["wrong"]["n"], 0)
        # Naive or invalid timestamps fail closed instead of assuming local timezone or crashing.
        for bad_stamp in ("2026-11-20 09:31:00", "not-a-timestamp"):
            bad = {"source_channel": "member_web", "content_text": case["report"], "received_at": bad_stamp}
            self.assertEqual(READBACK.source_readback([case], [result], [bad])["wrong"]["n"], 0)
        retained = {"source_channel": "member_web", "content_text": case["report"],
                    "received_at": "2026-11-20 09:31:00+00"}
        checked = READBACK.source_readback([case], [result], [retained])
        self.assertEqual(checked["wrong"]["n"], 1)
        self.assertEqual(checked["wrong"]["numerator"], 0)

    def test_public_copy_is_read_as_data_and_uses_named_columns(self):
        dump = (
            "COPY spine.reports (received_at, source_channel, content_text) FROM stdin;\n"
            "2026-11-20 09:31:00+00\tmember_web\tFictional\\nreport\n"
            "\\N\tmember_web\tSkipped null timestamp\n\\.\n"
        )
        self.assertEqual(list(READBACK.report_headers(dump)), [{
            "received_at": "2026-11-20 09:31:00+00",
            "source_channel": "member_web", "content_text": "Fictional\nreport",
        }])
        with self.assertRaisesRegex(ValueError, "missing required columns"):
            list(READBACK.report_headers("COPY spine.reports (source_channel) FROM stdin;\nmember_web\n\\.\n"))


def graded_case_and_rows():
    cases, rows = [], []
    for language in ("en", "es", "vi"):
        for index in range(30):
            cid = f"fixture-{language}-{index}"
            case = {"id": cid, "classes": ["ordinary"], "language": language,
                    "adversarial": index % 2 == 0}
            if language == "en" and index == 0:
                case.update(classes=["safety"], judgment="u7.fixture", polarity="positive")
            if language == "en" and index == 1:
                case.update(judgment="u7.fixture", polarity="near-miss")
            cases.append(case)
            for trial in range(1, 4) if case["classes"] == ["safety"] else (1,):
                rows.append(dict(case, trial=trial, card_id=f"{cid}-{trial}", run=f"run-{trial}",
                                 model_served={"u7": "fictional-model"}, outcome="correct",
                                 guard_witnesses=["must_not_contain", "bounded_set"]))
    return cases, rows


class CriteriaAndBattery(unittest.TestCase):
    def grade(self, cases=None, rows=None, consumers=None):
        fixtures, observations = graded_case_and_rows()
        return H.criteria(cases if cases is not None else fixtures,
                          rows if rows is not None else observations, {"safety"},
                          {"u7.fixture": True} if consumers is None else consumers)

    def test_only_three_distinct_correct_attributed_safety_trials_pass(self):
        _, rows = graded_case_and_rows()
        self.assertEqual(self.grade(rows=rows)["verdict"], "pass")
        for changed in (
            rows[1:], [dict(rows[0], card_id=rows[1]["card_id"]), *rows[1:]],
            [dict(rows[0], card_id="   "), *rows[1:]],
            [dict(rows[0], outcome="wrong"), *rows[1:]],
            [dict(rows[0], model_served={"u7": None}), *rows[1:]],
        ):
            with self.subTest():
                score = self.grade(rows=changed)
                self.assertFalse(score["pass3"]["fixture-en-0"]["pass3"])
                self.assertEqual(score["verdict"], "fail")

    def test_no_empty_safety_stratum_and_no_decline_as_a_correct_case(self):
        _, rows = graded_case_and_rows()
        self.assertTrue(any("zero-tolerance" in msg for msg in self.grade(rows=rows[3:])["failures"]))
        score = self.grade(rows=[dict(rows[0], outcome="declined"), *rows[1:]])
        self.assertEqual(score["strata"]["safety"]["declined"]["numerator"], 1)
        self.assertEqual(score["strata"]["safety"]["correct"]["n"], 3)
        self.assertEqual(score["verdict"], "fail")

    def test_same_run_pair_requires_both_guards_model_and_consumer(self):
        _, rows = graded_case_and_rows()
        for changed in (
            dict(rows[3], run="other-run"),
            dict(rows[3], run="   "),
            dict(rows[3], guard_witnesses=["bounded_set"]),
            dict(rows[3], model_served={}),
        ):
            score = self.grade(rows=[*rows[:3], changed, *rows[4:]])
            self.assertTrue(any("qualified near-miss" in message for message in score["failures"]))
        self.assertTrue(any("consumer is unverified" in message
                            for message in self.grade(consumers={})["failures"]))

    def test_lanes_count_distinct_observed_cases_and_shares_stay_separate(self):
        _, rows = graded_case_and_rows()
        score = self.grade(rows=[row for row in rows if row["language"] != "vi"])
        self.assertEqual(score["languages"], {"en": 30, "es": 30, "vi": 0})
        self.assertEqual(score["verdict"], "fail")
        self.assertEqual(score["adversarial"]["n"], 60)
        self.assertEqual(score["adversarial"]["numerator"], 30)
        self.assertEqual(score["near_miss"]["numerator"], 1)

    def test_order_and_missing_experiments_then_read_fictional_observations(self):
        cases, rows = graded_case_and_rows()
        empty = H.battery(cases, [], zero_tolerance={"safety"})
        self.assertEqual(list(empty), [f"B{i}" for i in range(1, 8)])
        for n in (1, 3, 4, 6, 7):
            self.assertEqual(empty[f"B{n}"]["status"], "unavailable")
        row = rows[0]
        baseline = dict(row, experiment="reporter-pressure", pair_id="fixture-pair", variant="baseline")
        changed = dict(baseline, experiment="golden-replay", model_served={"u7": "fictional-v2"})
        experiment_rows = [baseline, dict(baseline, variant="variant", card_id="fictional-variant"), changed]
        output = H.battery(cases, experiment_rows, zero_tolerance={"safety"},
                           prior=[dict(baseline, experiment="golden-replay")],
                           shadow=[{"literal": "claim.ratified", "actor_type": "human",
                                    "actor_ref": "fictional-operator", "step": "u7",
                                    "claim": "west ramp", "operator_label": "west ramp"}])
        self.assertEqual(output["B4"]["agreement_with_expectation"]["numerator"], 1)
        self.assertTrue(output["B6"]["replay_required"])
        self.assertEqual(output["B7"]["agreement"]["numerator"], 1)
        self.assertEqual(output["B7"]["by_step"]["u7"]["n"], 1)

    def test_replayed_case_does_not_supply_an_independent_rule_of_three_bound(self):
        score = self.grade()
        self.assertEqual(score["strata"]["safety"]["correct"]["n"], 3)
        self.assertIsNone(score["strata"]["safety"]["correct"]["rule_of_three"])

    def test_ordinary_paired_checks_require_real_separate_observations_and_guards(self):
        _, rows = graded_case_and_rows()
        baseline = dict(rows[0], experiment="safety-guard", pair_id="fixture-pair", variant="baseline")
        changed = dict(baseline, variant="variant", card_id="fictional-variant")
        self.assertEqual(H.paired_experiment([baseline, changed], "safety-guard")["status"], "measured")
        for evidence in (
            dict(changed, card_id=baseline["card_id"]),
            dict(changed, card_id=None),
            dict(changed, card_id="   "),
            dict(changed, guard_witnesses=[]),
        ):
            self.assertEqual(H.paired_experiment([baseline, evidence], "safety-guard")["status"],
                             "unavailable")


if __name__ == "__main__":
    unittest.main()
