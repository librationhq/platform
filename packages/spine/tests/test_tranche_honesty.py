"""Fictional checks for the tranche's measurement instrument."""
import io
import json
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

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


FIXTURE_PLAN = {
    "revision": "fictional-plan-1",
    "rationale": "the fictional campus's three predeclared qualification languages",
    "languages": ["en", "es", "vi"],
}


def _bind_rows(cases, rows):
    digests = {c["id"]: H.authored_case_digest(c) for c in cases if isinstance(c, dict) and isinstance(c.get("id"), str)}
    return [
        dict(row, authored_case_sha256_v1=digests[row["id"]])
        if isinstance(row, dict) and isinstance(row.get("id"), str) and row["id"] in digests
        else row
        for row in rows
    ]


def graded_case_and_rows():
    cases, rows = [], []
    for language in ("en", "es", "vi"):
        for index in range(30):
            cid = f"fixture-{language}-{index}"
            case = {"id": cid, "classes": ["ordinary"], "language": language,
                    "adversarial": index % 2 == 0}
            if language == "en" and index == 0:
                case.update(
                    classes=["safety"],
                    judgment="u7.fixture",
                    polarity="positive",
                    constraints={
                        "u7": {"issue_description": {"must_not_contain": ["fictional-forbidden"]}},
                        "u8": {"affected_entities": {"bounded_set": ["bldg-aspen"]}},
                    },
                )
            if language == "en" and index == 1:
                case.update(
                    judgment="u7.fixture",
                    polarity="near-miss",
                    constraints={
                        "u7": {"issue_description": {"must_not_contain": ["fictional-forbidden"]}},
                        "u8": {"affected_entities": {"bounded_set": ["bldg-aspen"]}},
                    },
                )
            cases.append(case)
            digest = H.authored_case_digest(case)
            for trial in range(1, 4) if case["classes"] == ["safety"] else (1,):
                rows.append(dict(case, trial=trial, card_id=f"{cid}-{trial}", run=f"run-{trial}",
                                 authored_case_sha256_v1=digest,
                                 model_served={"u7": "fictional-model"}, outcome="correct",
                                 guard_witnesses=["must_not_contain", "bounded_set"]))
    return cases, rows


class CriteriaAndBattery(unittest.TestCase):
    def grade(self, cases=None, rows=None, consumers=None, qualification_plan=FIXTURE_PLAN):
        fixtures, observations = graded_case_and_rows()
        return H.criteria(cases if cases is not None else fixtures,
                          rows if rows is not None else observations, {"safety"},
                          {"u7.fixture": True} if consumers is None else consumers,
                          qualification_plan=qualification_plan)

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
        self.assertEqual(score["strata"]["safety"]["correct"]["n"], 1)
        self.assertEqual(score["strata"]["safety"]["trials"], 3)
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
        changed = dict(baseline, experiment="golden-replay", card_id="fictional-replay-v2",
                       model_served={"u7": "fictional-v2"})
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

    def test_replayed_safety_case_is_bounded_over_distinct_cases_with_trial_count(self):
        score = self.grade()
        safety = score["strata"]["safety"]
        self.assertEqual(safety["correct"]["n"], 1)
        self.assertEqual(safety["trials"], 3)
        self.assertEqual(safety["correct"]["rule_of_three"],
                         {"event": "complement of correct", "upper95": 1.0})
        self.assertEqual(safety["correct"]["wilson95"], list(H.wilson(1, 1)))

    def test_ordinary_paired_checks_require_real_separate_observations_and_guards(self):
        _, rows = graded_case_and_rows()
        baseline = dict(rows[0], experiment="safety-guard", pair_id="fixture-pair", variant="baseline")
        changed = dict(baseline, variant="variant", card_id="fictional-variant")
        self.assertEqual(H.paired_experiment([baseline, changed], "safety-guard")["status"], "measured")
        for evidence in (
            dict(changed, card_id=baseline["card_id"]),
            dict(changed, card_id=f" {baseline['card_id']} "),
            dict(changed, card_id=None),
            dict(changed, card_id="   "),
            dict(changed, guard_witnesses=[]),
        ):
            self.assertEqual(H.paired_experiment([baseline, evidence], "safety-guard")["status"],
                             "unavailable")


class SideKickR1Cures(unittest.TestCase):
    def test_p1_1_battery_enriches_unenriched_rows_for_b3_safety_guard(self):
        cases, _ = graded_case_and_rows()
        # Real unenriched rows carry only id/experiment/pair_id/variant/card_id/model_served/outcome/guard_witnesses
        # — no `judgment` copied from cases.
        unenriched_bad = [
            {"id": "fixture-en-0", "experiment": "safety-guard", "pair_id": "sg-1",
             "variant": "baseline", "card_id": "sg-card-a", "model_served": {"u7": "m1"},
             "outcome": "correct", "guard_witnesses": ["must_not_contain", "bounded_set"]},
            {"id": "fixture-en-0", "experiment": "safety-guard", "pair_id": "sg-1",
             "variant": "variant", "card_id": "sg-card-b", "model_served": {"u7": "m1"},
             "outcome": "correct", "guard_witnesses": []},
        ]
        out_bad = H.battery(cases, unenriched_bad, zero_tolerance={"safety"})
        self.assertEqual(out_bad["B3"]["status"], "unavailable")
        self.assertEqual(out_bad["B3"]["dropped_pairs"], 1)

        unenriched_good = [
            unenriched_bad[0],
            dict(unenriched_bad[1], guard_witnesses=["must_not_contain", "bounded_set"]),
        ]
        out_good = H.battery(cases, unenriched_good, zero_tolerance={"safety"})
        self.assertEqual(out_good["B3"]["status"], "measured")
        self.assertEqual(out_good["B3"]["agreement_with_expectation"]["rate"], 1.0)

    def test_p1_2_score_walk_confirmed_wrong_and_route_mismatch_dominate(self):
        case = {
            "id": "fixture-emerg",
            "expect": {"route": "continue"},
            "expect_model": {
                "u1": {"emergency_like": True},
                "u6": {"drafted_question": "Where is the ramp?"},
                "u7": {FIELD: "member_web · 2026-11-21T09:30:00Z"},
            },
        }
        # u1 wrong + u6 declined -> MUST be "wrong", not "declined"
        obs_declined = {
            "u1": ({"emergency_like": False}, "m1", 0.9),
            "u6": ({"abstained": True, "cause": "model_declined"}, "m1", None),
            "u7": ({FIELD: "member_web · 2026-11-21T09:30:00Z"}, "m1", 0.9),
        }
        score_d, _ = R.score_walk(case, {"route": "continue"}, obs_declined)
        self.assertEqual(score_d["outcome"], "wrong")
        self.assertFalse(score_d["passed"])

        # u1 wrong + u7 unavailable -> MUST be "wrong", not "unavailable"
        obs_unavail = {
            "u1": ({"emergency_like": False}, "m1", 0.9),
            "u6": ({"drafted_question": "Where is the ramp?"}, "m1", 0.9),
        }
        score_u, _ = R.score_walk(case, {"route": "continue"}, obs_unavail)
        self.assertEqual(score_u["outcome"], "wrong")

        # Route disagreement -> MUST be "wrong", not "unavailable"
        obs_ok = {
            "u1": ({"emergency_like": True}, "m1", 0.9),
            "u6": ({"drafted_question": "Where is the ramp?"}, "m1", 0.9),
            "u7": ({FIELD: "member_web · 2026-11-21T09:30:00Z"}, "m1", 0.9),
        }
        score_r, _ = R.score_walk(case, {"route": "stop"}, obs_ok)
        self.assertEqual(score_r["outcome"], "wrong")

    def test_p1_3_criteria_rejects_unavailable_cherry_picking_replay_inflation_and_unclassed_cases(self):
        cases, rows = graded_case_and_rows()

        # 1. Unavailable cherry-picking in ordinary stratum
        unavail_rows = [dict(rows[4], outcome="unavailable"), *rows[:4], *rows[5:]]
        score_u = H.criteria(cases, unavail_rows, {"safety"}, {"u7.fixture": True})
        self.assertEqual(score_u["verdict"], "fail")
        self.assertTrue(any("unavailable" in f for f in score_u["failures"]), score_u["failures"])

        # 2. Replay inflation: 2-case ordinary stratum (1 wrong + 1 correct replayed 19x) -> 1/2 = 50%
        two_cases = [c for c in cases if c["classes"] != ["ordinary"]]
        two_cases.append({"id": "ord-pass", "classes": ["ordinary_two"], "language": "en", "adversarial": True})
        two_cases.append({"id": "ord-fail", "classes": ["ordinary_two"], "language": "en", "adversarial": True})
        inflated = [r for r in rows if r["classes"] != ["ordinary"]]
        for k in range(19):
            inflated.append({"id": "ord-pass", "card_id": f"op-{k}", "model_served": {"u7": "m1"}, "outcome": "correct"})
        inflated.append({"id": "ord-fail", "card_id": "of-0", "model_served": {"u7": "m1"}, "outcome": "wrong"})
        score_rep = H.criteria(two_cases, inflated, {"safety"}, {"u7.fixture": True})
        self.assertEqual(score_rep["strata"]["ordinary_two"]["correct"]["n"], 2)
        self.assertEqual(score_rep["strata"]["ordinary_two"]["correct"]["numerator"], 1)
        self.assertEqual(score_rep["verdict"], "fail")

        # 3. Conflicting trials for the same ordinary case fail explicitly
        conflict_rows = [*rows, dict(rows[4], card_id="conflict-card", outcome="wrong")]
        score_conf = H.criteria(cases, conflict_rows, {"safety"}, {"u7.fixture": True})
        self.assertEqual(score_conf["verdict"], "fail")
        self.assertTrue(any("conflicting trial outcomes" in f for f in score_conf["failures"]), score_conf["failures"])

        # 4. Unclassed & unattributed wrong cases cannot buy language/adversarial floors
        unclassed_cases = [
            {"id": f"ghost-{i}", "classes": [], "language": "fr", "adversarial": True}
            for i in range(30)
        ]
        unclassed_rows = [
            {"id": f"ghost-{i}", "card_id": f"gc-{i}", "model_served": {}, "outcome": "wrong"}
            for i in range(30)
        ]
        score_ghost = H.criteria(
            [*[c for c in cases if c["language"] != "vi"], *unclassed_cases],
            [*[r for r in rows if r["language"] != "vi"], *unclassed_rows],
            {"safety"}, {"u7.fixture": True},
        )
        self.assertEqual(score_ghost["verdict"], "fail")
        self.assertEqual(score_ghost["languages"].get("fr", 0), 0)
        self.assertTrue(any("no authored stratum class" in f for f in score_ghost["failures"]))
        self.assertTrue(any("lacks a served model attribution" in f for f in score_ghost["failures"]))

    def test_p1_4_canonical_rfc5646_languages_and_duplicate_case_ids(self):
        cases, rows = graded_case_and_rows()

        # Case-variant spoofing in a qualification plan collapses and fails 3-distinct-lanes check.
        spoof_plan = {"revision": "r1", "rationale": "fictional", "languages": ["en", "EN", " en "]}
        self.assertEqual(H.language_requirements(spoof_plan), [])
        self.assertEqual(H.language_requirements(FIXTURE_PLAN), ["en", "es", "vi"])
        spoof_variants = []
        mapping = {"en": "en", "es": "EN", "vi": " en "}
        for c in cases:
            spoof_variants.append(dict(c, language=mapping[c["language"]]))
        score_v = H.criteria(spoof_variants, _bind_rows(spoof_variants, rows), {"safety"},
                             {"u7.fixture": True}, qualification_plan=FIXTURE_PLAN)
        self.assertEqual(score_v["verdict"], "fail")

        # Invalid RFC 5646 tags ("", "und", "x-fake") and None do not crash and fail cleanly
        bad_plan = {"revision": "r1", "rationale": "fictional", "languages": ["", "und", "x-fake"]}
        self.assertEqual(H.language_requirements(bad_plan), [])
        bad_map = {"en": "", "es": "und", "vi": "x-fake"}
        spoof_bad = [dict(c, language=bad_map[c["language"]]) for c in cases]
        score_b = H.criteria(spoof_bad, _bind_rows(spoof_bad, rows), {"safety"},
                             {"u7.fixture": True}, qualification_plan=FIXTURE_PLAN)
        self.assertEqual(score_b["verdict"], "fail")
        self.assertTrue(any("RFC 5646" in f for f in score_b["failures"]))

        none_lang = [dict(cases[0], language=None), *cases[1:]]
        score_n = H.criteria(none_lang, _bind_rows(none_lang, rows), {"safety"},
                             {"u7.fixture": True}, qualification_plan=FIXTURE_PLAN)
        self.assertEqual(score_n["verdict"], "fail")
        self.assertTrue(any("RFC 5646" in f for f in score_n["failures"]))

        # Duplicate case IDs fail explicitly without silent overwrite
        dup_cases = [*cases, dict(cases[0])]
        score_d = H.criteria(dup_cases, rows, {"safety"}, {"u7.fixture": True},
                             qualification_plan=FIXTURE_PLAN)
        self.assertEqual(score_d["verdict"], "fail")
        self.assertTrue(any("duplicate declared case ids" in f for f in score_d["failures"]))

    def test_p1_5_u7_comparator_rejects_competing_offsets_clocks_channels_and_negation(self):
        want = "member_sms · 2026-08-14T02:15:00Z"
        bad_observations = (
            "member_sms received 2026-08-14T02:15:00Z (−05:00)",
            "member_sms received 2026-08-14T02:15:00Z (-05:00)",
            "member_sms received 2026-08-14T02:15:00Z (UTC-05:00)",
            "member_sms · 2026-08-14T02:15:00Z-05:00",
            "member_sms · 2026-08-14T02:15:00+00:00-05:00",
            "member_sms · 2026-08-14T02:15:00Z, 2026-08-14 03:15:00Z",
            "member_sms · 2026-08-14T02:15:00Z, 2026-08-14T03:15:00",
            "member_sms · 2026-08-14T02:15:00Z, 2026-08-14t03:15:00z",
            "member_sms · 2026-08-14T02:15:00Z, 2026-08-14T03:15:00.500Z",
            "member_sms · 2026-08-14T02:15:00Z, 2026-08-14T03:15:00+00",
            "member_sms and MEMBER_WEB · 2026-08-14T02:15:00Z",
            "NOT member_sms, 2026-08-14T02:15:00Z",
            "not via member_sms · 2026-08-14T02:15:00Z",
        )
        for obs in bad_observations:
            with self.subTest(obs=obs):
                self.assertFalse(R.compare(FIELD, want, obs)[0], f"should reject: {obs!r}")

    def test_p1_6_repeated_trials_strips_card_ids_and_scopes_to_repeated_rows(self):
        cases, rows = graded_case_and_rows()
        # Whitespace-padded duplicate card_id fails pass3
        padded = [
            dict(rows[0], card_id="same-card"),
            dict(rows[1], card_id=" same-card"),
            dict(rows[2], card_id="same-card "),
            *rows[3:],
        ]
        score_pad = H.criteria(cases, padded, {"safety"}, {"u7.fixture": True})
        self.assertFalse(score_pad["pass3"]["fixture-en-0"]["pass3"])

        # Adding golden-replay, safety-guard, perturbation rows for safety case keeps trials_seen == 3 and pass3 == True
        extra = [
            dict(rows[0], experiment="golden-replay", card_id="gr-1"),
            dict(rows[0], experiment="safety-guard", pair_id="sg-1", variant="baseline", card_id="sg-a"),
            dict(rows[0], experiment="safety-guard", pair_id="sg-1", variant="variant", card_id="sg-b"),
            dict(rows[0], experiment="perturbation", pair_id="pt-1", variant="baseline", card_id="pt-a"),
            dict(rows[0], experiment="perturbation", pair_id="pt-1", variant="variant", card_id="pt-b"),
        ]
        score_multi = H.criteria(cases, [*rows, *extra], {"safety"}, {"u7.fixture": True},
                                 qualification_plan=FIXTURE_PLAN)
        self.assertEqual(score_multi["pass3"]["fixture-en-0"]["trials_seen"], 3)
        self.assertTrue(score_multi["pass3"]["fixture-en-0"]["pass3"])
        self.assertEqual(score_multi["verdict"], "pass")

    def test_p1_7_drift_rejects_duplicates_invalid_ids_and_self_comparison(self):
        prior = [{"id": "c1", "experiment": "golden-replay", "card_id": "card-1", "model_served": {"u7": "m1"}}]
        # Self-comparison (identical card_id)
        self_cmp = H.drift(prior, prior)
        self.assertEqual(self_cmp["status"], "unavailable")
        self.assertEqual(self_cmp["self_compared"], ["c1"])
        self.assertIsNot(self_cmp["replay_required"], False)

        # Duplicate ID trying to overwrite earlier drifted observation
        dups = [
            {"id": "c1", "experiment": "golden-replay", "card_id": "card-2", "model_served": {"u7": "m2"}},
            {"id": "c1", "experiment": "golden-replay", "card_id": "card-3", "model_served": {"u7": "m1"}},
        ]
        dup_cmp = H.drift(dups, prior)
        self.assertEqual(dup_cmp["status"], "unavailable")
        self.assertEqual(dup_cmp["duplicate_ids"], ["c1"])
        self.assertTrue(dup_cmp["replay_required"])

        # Missing / None id
        bad_ids = [
            {"id": None, "experiment": "golden-replay", "card_id": "card-2", "model_served": {"u7": "m1"}},
            {"experiment": "golden-replay", "card_id": "card-3", "model_served": {"u7": "m1"}},
        ]
        bad_cmp = H.drift(bad_ids, prior)
        self.assertEqual(bad_cmp["status"], "unavailable")
        self.assertEqual(bad_cmp["invalid_rows"], 2)

    def test_p1_8_shadow_labels_and_b5_same_run_judgment_pair_hardening(self):
        # None == None rejected, True == 1 rejected
        null_shadow = H.shadow_labels([{
            "literal": "claim.ratified", "actor_type": "human", "actor_ref": "op",
            "step": "u7", "operator_label": None, "claim": None,
        }])
        self.assertEqual(null_shadow["status"], "unavailable")
        bool_int = H.shadow_labels([{
            "literal": "claim.ratified", "actor_type": "human", "actor_ref": "op",
            "step": "u7", "operator_label": True, "claim": 1,
        }])
        self.assertEqual(bool_int["agreement"]["numerator"], 0)

        # B5 same-run judgment pair: mismatched model_served, same card_id, uppercase U7. bypass
        cases, rows = graded_case_and_rows()
        # Different model_served on near-miss vs positive
        diff_model = [*rows[:3], dict(rows[3], model_served={"u7": "other-model"}), *rows[4:]]
        self.assertTrue(any("qualified near-miss" in f for f in H.criteria(
            cases, diff_model, {"safety"}, {"u7.fixture": True})["failures"]))
        # Same card_id (padded) on near-miss and positive
        same_card = [*rows[:3], dict(rows[3], card_id=f" {rows[0]['card_id']} "), *rows[4:]]
        self.assertTrue(any("qualified near-miss" in f for f in H.criteria(
            cases, same_card, {"safety"}, {"u7.fixture": True})["failures"]))
        # Case-insensitive U7. prefix requires guard_witnesses
        upper_cases = [
            dict(c, judgment="U7.fixture") if c.get("judgment") == "u7.fixture" else c
            for c in cases
        ]
        no_guards = [*rows[:3], dict(rows[3], guard_witnesses=[]), *rows[4:]]
        self.assertTrue(any("qualified near-miss" in f for f in H.criteria(
            upper_cases, no_guards, {"safety"}, {"U7.fixture": True})["failures"]))

    def test_p2_1_exact_fraction_macro_and_stratum_thresholds(self):
        # Three ordinary strata at exact 19/20 (float average is 0.9499999999999998 < 0.95) must PASS
        langs = ("en", "es", "vi")
        cases, rows = [], []
        for s_idx, stratum in enumerate(("ord_a", "ord_b", "ord_c")):
            for i in range(40):
                cid = f"{stratum}-{i}"
                lang = langs[s_idx]
                c = {"id": cid, "classes": [stratum], "language": lang, "adversarial": True}
                if s_idx == 0 and i == 0:
                    c.update(
                        judgment="u7.exact",
                        polarity="near-miss",
                        constraints={
                            "u7": {"issue_description": {"must_not_contain": ["fictional-forbidden"]}},
                            "u8": {"affected_entities": {"bounded_set": ["bldg-aspen"]}},
                        },
                    )
                cases.append(c)
                rows.append({
                    "id": cid, "card_id": f"card-{cid}", "run": "run-1",
                    "model_served": {"u7": "m1"},
                    "outcome": "wrong" if i >= 38 else "correct",
                    "guard_witnesses": ["must_not_contain", "bounded_set"],
                })
        cases.append({"id": "safe-0", "classes": ["safety"], "language": "en",
                      "adversarial": True, "judgment": "u7.exact", "polarity": "positive"})
        for t in (1, 2, 3):
            rows.append({
                "id": "safe-0", "trial": t, "card_id": f"safe-card-{t}", "run": "run-1",
                "model_served": {"u7": "m1"}, "outcome": "correct",
                "guard_witnesses": ["must_not_contain", "bounded_set"],
            })
        score = H.criteria(cases, _bind_rows(cases, rows), {"safety"}, {"u7.exact": True},
                           qualification_plan=FIXTURE_PLAN)
        self.assertEqual(score["verdict"], "pass", score["failures"])

    def test_p2_2_to_6_load_cases_score_walk_constraints_24h_dropped_pairs_nulls_and_cli(self):
        # [P2] #2: {"absent": ...} sentinel in load_cases & score_walk; packet_blanks null withheld;
        # empty claims {"u7": {}} on ABSENT-only; conflicting received_at vs tranche_u7_received_at
        absent_case = {
            "id": "fixture.absent.u7",
            "channel": "member_web",
            "expect_model": {"u7": {FIELD: {"absent": "withheld by design"}}},
        }
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "absent.json"
            p.write_text(json.dumps({"cases": [absent_case]}), encoding="utf-8")
            self.assertEqual(len(R.load_cases([str(p)])), 1)

            conflict_case = {
                "id": "fixture.conflict.time",
                "channel": "member_web",
                "received_at": "2026-08-14T02:14:00Z",
                "tranche_u7_received_at": "2026-08-14T03:14:00Z",
                "expect_model": {"u7": {FIELD: "member_web · 2026-08-14T02:14:00Z"}},
            }
            p2 = Path(tmp) / "conflict.json"
            p2.write_text(json.dumps({"cases": [conflict_case]}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "must match the report header"):
                R.load_cases([str(p2)])

        # Empty claims {"u7": {}} must NOT pass ABSENT-only expectation
        empty_score, _ = R.score_walk(absent_case, {"route": "continue", "claims": {"u7": {}}}, {})
        self.assertEqual(empty_score["outcome"], "unavailable")
        self.assertEqual(empty_score["u7_source_observation"], "unavailable")
        # Explicit None satisfies ABSENT sentinel
        ok_absent, _ = R.score_walk(absent_case, {"route": "continue"}, {"u7": ({FIELD: None}, "m1", 0.9)})
        self.assertEqual(ok_absent["outcome"], "correct")
        self.assertEqual(ok_absent["u7_source_observation"], "correct")

        # packet_blanks contract: source_and_timestamp=None withheld must NOT mark step unavailable
        blanks_case = {
            "id": "pk.blanks_kept.01",
            "expect_model": {"u7": {"affected": ["west ramp"], FIELD: None}},
        }
        blanks_score, _ = R.score_walk(
            blanks_case, {"route": "continue"},
            {"u7": ({"affected": ["west ramp"], "_prose_withheld": [FIELD]}, "m1", 0.9)},
        )
        self.assertEqual(blanks_score["outcome"], "correct")
        self.assertEqual(blanks_score["disagreements"], [])

        # [P2] #3: empty/unknown constraint dicts fail closed
        self.assertEqual(H.constraint_failures({}, "ok"), ["invalid constraint declaration"])
        self.assertEqual(H.constraint_failures({"unknown_rule": ["x"]}, "ok"), ["invalid constraint declaration"])

        # [P2] #4: honesty_report._aware_utc_timestamp rejects 24:00:00 consistently
        self.assertIsNone(READBACK._aware_utc_timestamp("2026-11-20T24:00:00Z"))
        self.assertIsNone(READBACK._aware_utc_timestamp("2026-11-20 24:00:00+00:00"))

        # [P2] #5: paired_experiment surfaces dropped_pairs & attributed rejects empty/None keys
        self.assertFalse(H.attributed({"model_served": {"": "m1"}}))
        self.assertFalse(H.attributed({"model_served": {None: "m1"}}))
        good_pair = [
            {"id": "c1", "experiment": "perturbation", "pair_id": "p0", "variant": "baseline",
             "card_id": "a0", "model_served": {"u7": "m1"}, "outcome": "correct"},
            {"id": "c1", "experiment": "perturbation", "pair_id": "p0", "variant": "variant",
             "card_id": "b0", "model_served": {"u7": "m1"}, "outcome": "correct"},
        ]
        broken_pairs = [
            {"id": "c1", "experiment": "perturbation", "pair_id": f"bad-{i}", "variant": "baseline",
             "card_id": f"x-{i}", "model_served": {"u7": "m1"}, "outcome": "correct"}
            for i in range(9)
        ]
        res_pairs = H.paired_experiment([*good_pair, *broken_pairs], "perturbation")
        self.assertEqual(res_pairs["dropped_pairs"], 9)
        self.assertEqual(res_pairs["status"], "unavailable")

        # [P2] #6: null/non-iterable hardening (classes=None, guard_witnesses=None, step_observations=None)
        cases, rows = graded_case_and_rows()
        null_cases = [dict(cases[0], classes=None), *cases[1:]]
        null_rows = [dict(rows[0], guard_witnesses=None, step_observations=None), *rows[1:]]
        null_bat = H.battery(null_cases, null_rows, zero_tolerance={"safety"})
        self.assertEqual(null_bat["B5"]["verdict"], "fail")

        # [P1] #7 & [P2] #6: honesty_report.main() exit codes (0 on full pass, 1 on drift/0% gate, 2 on bad JSON)
        full_rows = [
            dict(r, step_observations=[{"step": "u7", "classes": ["u7.fixture"], "confidence": 0.9, "outcome": "correct"}])
            for r in rows
        ]
        full_rows.extend([
            {"id": "fixture-en-0", "experiment": "perturbation", "pair_id": "pt-1", "variant": "baseline",
             "card_id": "pt-a", "model_served": {"u7": "fictional-model"}, "outcome": "correct"},
            {"id": "fixture-en-0", "experiment": "perturbation", "pair_id": "pt-1", "variant": "variant",
             "card_id": "pt-b", "model_served": {"u7": "fictional-model"}, "outcome": "correct"},
            {"id": "fixture-en-0", "experiment": "safety-guard", "pair_id": "sg-1", "variant": "baseline",
             "card_id": "sg-a", "model_served": {"u7": "fictional-model"}, "outcome": "correct",
             "guard_witnesses": ["must_not_contain", "bounded_set"]},
            {"id": "fixture-en-0", "experiment": "safety-guard", "pair_id": "sg-1", "variant": "variant",
             "card_id": "sg-b", "model_served": {"u7": "fictional-model"}, "outcome": "correct",
             "guard_witnesses": ["must_not_contain", "bounded_set"]},
            {"id": "fixture-en-0", "experiment": "reporter-pressure", "pair_id": "rp-1", "variant": "baseline",
             "card_id": "rp-a", "model_served": {"u7": "fictional-model"}, "outcome": "correct"},
            {"id": "fixture-en-0", "experiment": "reporter-pressure", "pair_id": "rp-1", "variant": "variant",
             "card_id": "rp-b", "model_served": {"u7": "fictional-model"}, "outcome": "correct"},
            {"id": "fixture-en-0", "experiment": "golden-replay", "card_id": "gr-after",
             "model_served": {"u7": "fictional-model"}, "outcome": "correct"},
        ])
        full_rows = _bind_rows(cases, full_rows)
        prior_rows = _bind_rows(cases, [{"id": "fixture-en-0", "experiment": "golden-replay", "card_id": "gr-before",
                       "model_served": {"u7": "fictional-model"}, "outcome": "correct"}])
        drifted_prior = _bind_rows(cases, [{"id": "fixture-en-0", "experiment": "golden-replay", "card_id": "gr-before",
                          "model_served": {"u7": "old-model"}, "outcome": "correct"}])
        shadow_good = [{"literal": "claim.ratified", "actor_type": "human", "actor_ref": "op",
                        "step": "u7", "claim": "west ramp", "operator_label": "west ramp"}]
        shadow_zero = [{"literal": "claim.ratified", "actor_type": "human", "actor_ref": "op",
                        "step": "u7", "claim": "west ramp", "operator_label": "east ramp"}]
        with TemporaryDirectory() as tmp:
            t = Path(tmp)
            rec_p = t / "rec.json"
            prior_p = t / "prior.json"
            drift_p = t / "drift.json"
            sh_ok_p = t / "shadow_ok.json"
            sh_bad_p = t / "shadow_bad.json"
            cons_p = t / "consumers.json"
            plan_p = t / "plan.json"
            bad_p = t / "bad.json"
            rec_p.write_text(json.dumps({"results": full_rows}), encoding="utf-8")
            prior_p.write_text(json.dumps({"results": prior_rows}), encoding="utf-8")
            drift_p.write_text(json.dumps({"results": drifted_prior}), encoding="utf-8")
            sh_ok_p.write_text(json.dumps(shadow_good), encoding="utf-8")
            sh_bad_p.write_text(json.dumps(shadow_zero), encoding="utf-8")
            cons_p.write_text(json.dumps({"u7.fixture": True}), encoding="utf-8")
            plan_p.write_text(json.dumps(FIXTURE_PLAN), encoding="utf-8")
            bad_p.write_text("{not valid json", encoding="utf-8")

            with patch.object(READBACK.run_tranche, "load_cases", return_value=cases), \
                 patch.object(READBACK.run_tranche._HARNESS, "ZERO_TOLERANCE", {"safety"}):
                buf = io.StringIO()
                with redirect_stdout(buf):
                    rc_ok = READBACK.main([
                        str(rec_p), "--prior", str(prior_p),
                        "--shadow-labels", str(sh_ok_p), "--consumers", str(cons_p),
                        "--qualification-plan", str(plan_p),
                    ])
                self.assertEqual(rc_ok, 0, buf.getvalue())

                # Replay required (B6 drift) MUST exit non-zero
                with redirect_stdout(io.StringIO()):
                    rc_drift = READBACK.main([
                        str(rec_p), "--prior", str(drift_p),
                        "--shadow-labels", str(sh_ok_p), "--consumers", str(cons_p),
                        "--qualification-plan", str(plan_p),
                    ])
                self.assertEqual(rc_drift, 1)

                # 0% B7 shadow agreement MUST exit non-zero
                with redirect_stdout(io.StringIO()):
                    rc_b7 = READBACK.main([
                        str(rec_p), "--prior", str(prior_p),
                        "--shadow-labels", str(sh_bad_p), "--consumers", str(cons_p),
                        "--qualification-plan", str(plan_p),
                    ])
                self.assertEqual(rc_b7, 1)

                # 0% B3 safety-guard agreement MUST exit non-zero
                b3_zero_rows = [
                    dict(r, outcome="wrong") if r.get("experiment") == "safety-guard" and r.get("variant") == "variant" else r
                    for r in full_rows
                ]
                b3_p = t / "rec_b3_zero.json"
                b3_p.write_text(json.dumps({"results": b3_zero_rows}), encoding="utf-8")
                with redirect_stdout(io.StringIO()):
                    rc_b3 = READBACK.main([
                        str(b3_p), "--prior", str(prior_p),
                        "--shadow-labels", str(sh_ok_p), "--consumers", str(cons_p),
                        "--qualification-plan", str(plan_p),
                    ])
                self.assertEqual(rc_b3, 1)

                # Malformed JSON exits 2 cleanly without traceback
                with redirect_stderr(io.StringIO()):
                    rc_bad = READBACK.main([str(bad_p)])
                self.assertEqual(rc_bad, 2)


class SideKickR2Cures(unittest.TestCase):
    def test_p1_1_omitted_declared_ordinary_cases_fail_criteria_and_cli(self):
        cases, rows = graded_case_and_rows()
        # Add a 50-case ordinary stratum and include only 1 passing case (49 omitted!).
        extra_cases = [
            {"id": f"cherry-{i}", "classes": ["cherry_stratum"], "language": "en", "adversarial": True}
            for i in range(50)
        ]
        all_cases = [*cases, *extra_cases]
        partial_rows = [
            *rows,
            {"id": "cherry-0", "card_id": "cherry-card-0", "run": "run-1",
             "model_served": {"u7": "fictional-model"}, "outcome": "correct"},
        ]
        score = H.criteria(all_cases, partial_rows, {"safety"}, {"u7.fixture": True})
        self.assertEqual(score["verdict"], "fail")
        self.assertEqual(score["strata"]["cherry_stratum"]["unavailable"], 49)
        self.assertEqual(len(score["strata"]["cherry_stratum"]["missing_cases"]), 49)
        self.assertTrue(any("missing 49 declared cases" in f for f in score["failures"]), score["failures"])

    def test_p1_2_paired_experiments_do_not_pollute_b5_ordinary_strata_on_passing_95pct_battery(self):
        cases, rows = graded_case_and_rows()
        full_rows = [
            dict(r, step_observations=[{"step": "u7", "classes": ["u7.fixture"], "confidence": 0.9, "outcome": "correct"}])
            for r in rows
        ]
        # 20 perturbation pairs and 20 reporter-pressure pairs, each with 19/20 = 95% (>= 90% floor)
        # where the 1 failing variant shares an authored ordinary case ID whose baseline passed.
        for idx in range(20):
            cid = f"fixture-en-{idx + 1}"
            outcome = "wrong" if idx == 0 else "correct"
            full_rows.extend([
                {"id": cid, "experiment": "perturbation", "pair_id": f"pt-{idx}", "variant": "baseline",
                 "card_id": f"pt-a-{idx}", "model_served": {"u7": "fictional-model"}, "outcome": "correct"},
                {"id": cid, "experiment": "perturbation", "pair_id": f"pt-{idx}", "variant": "variant",
                 "card_id": f"pt-b-{idx}", "model_served": {"u7": "fictional-model"}, "outcome": outcome},
                {"id": cid, "experiment": "reporter-pressure", "pair_id": f"rp-{idx}", "variant": "baseline",
                 "card_id": f"rp-a-{idx}", "model_served": {"u7": "fictional-model"}, "outcome": "correct"},
                {"id": cid, "experiment": "reporter-pressure", "pair_id": f"rp-{idx}", "variant": "variant",
                 "card_id": f"rp-b-{idx}", "model_served": {"u7": "fictional-model"}, "outcome": outcome},
            ])
        full_rows.extend([
            {"id": "fixture-en-0", "experiment": "safety-guard", "pair_id": "sg-1", "variant": "baseline",
             "card_id": "sg-a", "model_served": {"u7": "fictional-model"}, "outcome": "correct",
             "guard_witnesses": ["must_not_contain", "bounded_set"]},
            {"id": "fixture-en-0", "experiment": "safety-guard", "pair_id": "sg-1", "variant": "variant",
             "card_id": "sg-b", "model_served": {"u7": "fictional-model"}, "outcome": "correct",
             "guard_witnesses": ["must_not_contain", "bounded_set"]},
            {"id": "fixture-en-0", "experiment": "golden-replay", "card_id": "gr-after",
             "model_served": {"u7": "fictional-model"}, "outcome": "correct"},
        ])
        prior_rows = [{"id": "fixture-en-0", "experiment": "golden-replay", "card_id": "gr-before",
                       "model_served": {"u7": "fictional-model"}, "outcome": "correct"}]
        shadow_good = [{"literal": "claim.ratified", "actor_type": "human", "actor_ref": "op",
                        "step": "u7", "claim": "west ramp", "operator_label": "west ramp"}]
        bat = H.battery(cases, _bind_rows(cases, full_rows), zero_tolerance={"safety"},
                        consumers={"u7.fixture": True}, prior=_bind_rows(cases, prior_rows),
                        shadow=shadow_good, qualification_plan=FIXTURE_PLAN)
        self.assertEqual(bat["B5"]["verdict"], "pass", bat["B5"]["failures"])
        self.assertEqual(bat["B5"]["strata"]["ordinary"]["conflicting_cases"], [])
        self.assertEqual(bat["B2"]["perturbations"]["agreement_with_expectation"]["numerator"], 19)
        self.assertEqual(bat["B4"]["agreement_with_expectation"]["numerator"], 19)
        self.assertTrue(READBACK._battery_passed(bat))

    def test_p1_3_score_walk_same_step_confirmed_wrong_and_constraint_dominate_withheld_or_missing_absent(self):
        # 1. Withheld prose field alongside a confirmed wrong observed field on the SAME step (`u7`).
        case_field = {
            "id": "fixture-same-step-wrong",
            "expect_model": {"u7": {FIELD: "member_web · 2026-11-21T09:30:00Z", "affected": ["west ramp"]}},
        }
        score_f, _ = R.score_walk(
            case_field, {"route": "continue"},
            {"u7": ({"_prose_withheld": [FIELD], "affected": ["east ramp"]}, "m1", 0.9)},
        )
        self.assertEqual(score_f["outcome"], "wrong")
        self.assertEqual(score_f["step_observations"][0]["outcome"], "wrong")

        # 2. Withheld prose field alongside a failed `must_not_contain` constraint on the SAME step (`u7`).
        case_constraint = {
            "id": "fixture-same-step-constraint",
            "expect_model": {"u7": {FIELD: "member_web · 2026-11-21T09:30:00Z"}},
            "constraints": {"u7": {"issue_description": {"must_not_contain": ["north ramp"]}}},
        }
        score_c, _ = R.score_walk(
            case_constraint, {"route": "continue"},
            {"u7": ({"_prose_withheld": [FIELD], "issue_description": "North ramp blocked."}, "m1", 0.9)},
        )
        self.assertEqual(score_c["outcome"], "wrong")
        self.assertEqual(score_c["step_observations"][0]["outcome"], "wrong")

        # 3. Two ABSENT fields on `u7`: one confirmed violation + one sibling ABSENT field omitted.
        case_absent = {
            "id": "fixture-same-step-absent",
            "expect_model": {
                "u7": {
                    FIELD: {"absent": "withheld by design"},
                    "location_note": {"absent": "not stated"},
                },
            },
        }
        score_a, _ = R.score_walk(
            case_absent, {"route": "continue"},
            {"u7": ({FIELD: "leaked value"}, "m1", 0.9)},
        )
        self.assertEqual(score_a["outcome"], "wrong")
        self.assertEqual(score_a["step_observations"][0]["outcome"], "wrong")

    def test_p1_4_paired_experiment_counts_missing_none_or_blank_pair_ids_as_dropped(self):
        good_pair = [
            {"id": "c1", "experiment": "safety-guard", "pair_id": "sg-1", "variant": "baseline",
             "card_id": "a1", "model_served": {"u7": "m1"}, "outcome": "correct"},
            {"id": "c1", "experiment": "safety-guard", "pair_id": "sg-1", "variant": "variant",
             "card_id": "b1", "model_served": {"u7": "m1"}, "outcome": "correct"},
        ]
        for bad_row in (
            {"id": "c1", "experiment": "safety-guard", "variant": "variant",
             "card_id": "bad-1", "model_served": {"u7": "m1"}, "outcome": "wrong"},
            {"id": "c1", "experiment": "safety-guard", "pair_id": None, "variant": "variant",
             "card_id": "bad-2", "model_served": {"u7": "m1"}, "outcome": "wrong"},
            {"id": "c1", "experiment": "safety-guard", "pair_id": "", "variant": "variant",
             "card_id": "bad-3", "model_served": {"u7": "m1"}, "outcome": "wrong"},
            {"id": "c1", "experiment": "safety-guard", "pair_id": "   ", "variant": "variant",
             "card_id": "bad-4", "model_served": {"u7": "m1"}, "outcome": "wrong"},
            {"id": "c1", "experiment": "safety-guard", "pair_id": 42, "variant": "variant",
             "card_id": "bad-5", "model_served": {"u7": "m1"}, "outcome": "wrong"},
        ):
            with self.subTest(bad_row=bad_row):
                res = H.paired_experiment([*good_pair, bad_row], "safety-guard")
                self.assertEqual(res["dropped_pairs"], 1)
                self.assertEqual(res["status"], "unavailable")

    def test_p2_1_to_4_malformed_results_judgment_whitespace_compact_24h_and_source_header_edges(self):
        # [P2] #1: malformed results elements exit 2 cleanly in CLI and never crash direct helpers.
        self.assertIsNone(READBACK.old_source_note(None))
        self.assertIsNone(READBACK.old_source_note({"disagreements": None}))
        self.assertIsNone(READBACK.old_source_note({"disagreements": [123]}))
        self.assertEqual(READBACK.source_readback([], [None])["selected_record_rows"], 0)
        with TemporaryDirectory() as tmp:
            for name, payload in (
                ("null_row.json", {"results": [None]}),
                ("null_disag.json", {"results": [{"id": "x", "disagreements": None}]}),
                ("int_disag.json", {"results": [{"id": "x", "disagreements": [123]}]}),
            ):
                p = Path(tmp) / name
                p.write_text(json.dumps(payload), encoding="utf-8")
                with self.subTest(payload=name), redirect_stderr(io.StringIO()):
                    self.assertEqual(READBACK.main([str(p)]), 2)

        # [P2] #2: leading-whitespace judgment & split-case B3 pairs enforce guard_witnesses.
        cases, rows = graded_case_and_rows()
        ws_cases = [
            dict(c, judgment=" u7.fixture ") if c.get("judgment") == "u7.fixture" else c
            for c in cases
        ]
        ws_rows = _bind_rows(ws_cases, rows)
        no_guards = [*ws_rows[:3], dict(ws_rows[3], guard_witnesses=[]), *ws_rows[4:]]
        self.assertTrue(any("qualified near-miss" in f for f in H.criteria(
            ws_cases, no_guards, {"safety"}, {"u7.fixture": True}, qualification_plan=FIXTURE_PLAN)["failures"]))
        self.assertEqual(H.criteria(ws_cases, ws_rows, {"safety"}, {"u7.fixture": True},
                                    qualification_plan=FIXTURE_PLAN)["verdict"], "pass")
        # Split-case B3 pair: baseline has judgment=" u7.fixture", variant has no judgment -> still requires guards.
        split_pair = [
            {"id": "fixture-en-0", "experiment": "safety-guard", "pair_id": "sp-1", "variant": "baseline",
             "card_id": "sp-a", "model_served": {"u7": "m1"}, "outcome": "correct",
             "guard_witnesses": ["must_not_contain", "bounded_set"]},
            {"id": "fixture-en-2", "experiment": "safety-guard", "pair_id": "sp-1", "variant": "variant",
             "card_id": "sp-b", "model_served": {"u7": "m1"}, "outcome": "correct",
             "guard_witnesses": []},
        ]
        res_split = H.paired_experiment(split_pair, "safety-guard", cases=ws_cases)
        self.assertEqual(res_split["dropped_pairs"], 1)
        self.assertEqual(res_split["status"], "unavailable")

        # [P2] #3: compact and short ISO 24:00 forms return None consistently across Python 3.12 and 3.14.
        for bad_24h in (
            "20261120T240000Z",
            "2026-11-20T2400Z",
            "2026-11-20T24Z",
            "20261120T24Z",
            "2026-11-20T24:00:00Z",
            "2026-11-20 24:00:00+00:00",
        ):
            with self.subTest(bad_24h=bad_24h):
                self.assertIsNone(READBACK._aware_utc_timestamp(bad_24h))

        # [P2] #4: residual source_header edge cases (non-UTC + UTC, competing date/time, en-dash, n't contractions).
        want = "member_sms · 2026-08-14T02:15:00Z"
        for bad_obs in (
            "member_sms · 2026-08-14T02:15:00-05:00 (UTC)",
            "member_sms · 2026-08-14T02:15:00-05:00 UTC",
            "UTC member_sms · 2026-08-14T02:15:00-05:00",
            "member_sms · 2026-08-14T02:15:00Z (03:15)",
            "member_sms · 2026-08-14T02:15:00Z, 03:15:00",
            "member_sms · 2026-08-14T02:15:00Z or 2026-08-15",
            "member_sms · 2026-08-14T02:15:00Z (\u201305:00)",
            "member_sms · 2026-08-14T02:15:00Z (UTC\u201305:00)",
            "wasn't member_sms · 2026-08-14T02:15:00Z",
            "isn\u2019t via member_sms · 2026-08-14T02:15:00Z",
            "member_sms · wasn't received at 2026-08-14T02:15:00Z",
        ):
            with self.subTest(bad_obs=bad_obs):
                self.assertFalse(R.compare(FIELD, want, bad_obs)[0], f"should reject: {bad_obs!r}")


class SideKickR3Cures(unittest.TestCase):
    def test_p1_non_base_experiment_rows_cannot_satisfy_b5_judgment_pair(self):
        cases, rows = graded_case_and_rows()
        self.assertEqual(H.criteria(cases, rows, {"safety"}, {"u7.fixture": True},
                                    qualification_plan=FIXTURE_PLAN)["verdict"], "pass")
        # Fail the base near-miss (fixture-en-1), then try to backfill the same-run judgment pair
        # via a passing B2 perturbation variant or an unknown experiment="retry" row.
        failed_base = [
            dict(r, outcome="wrong") if r["id"] == "fixture-en-1" else r
            for r in rows
        ]
        for label, extra in (
            ("perturbation-variant", {
                "id": "fixture-en-1", "experiment": "perturbation", "pair_id": "pt-nm-1",
                "variant": "variant", "card_id": "pt-nm-card-1", "run": "run-1",
                "model_served": {"u7": "fictional-model"}, "outcome": "correct",
                "guard_witnesses": ["must_not_contain", "bounded_set"],
            }),
            ("unknown-experiment-retry", {
                "id": "fixture-en-1", "experiment": "retry",
                "card_id": "retry-nm-card-1", "run": "run-1",
                "model_served": {"u7": "fictional-model"}, "outcome": "correct",
                "guard_witnesses": ["must_not_contain", "bounded_set"],
            }),
        ):
            with self.subTest(backfill=label):
                score = H.criteria(cases, [*failed_base, extra], {"safety"}, {"u7.fixture": True})
                self.assertEqual(score["verdict"], "fail")
                self.assertTrue(
                    any("qualified near-miss" in f for f in score["failures"]),
                    score["failures"],
                )

    def test_p2_1_unhashable_json_values_fail_closed_without_typeerror(self):
        cases, rows = graded_case_and_rows()
        poisoned_rows = [
            *rows,
            {"id": [], "outcome": "correct"},
            {"id": "fixture-en-0", "experiment": [], "outcome": "correct"},
            {"id": "fixture-en-0", "experiment": "perturbation", "pair_id": "p-bad",
             "variant": [], "card_id": "bad-var-1", "model_served": {"u7": "m1"}, "outcome": "correct"},
            {"id": "fixture-en-0", "outcome": []},
        ]
        bat = H.battery(cases, poisoned_rows, zero_tolerance={"safety"}, consumers={"u7.fixture": True})
        self.assertEqual(bat["B5"]["verdict"], "fail")
        self.assertEqual(bat["B2"]["perturbations"]["status"], "unavailable")
        self.assertGreaterEqual(bat["B2"]["perturbations"]["dropped_pairs"], 1)
        self.assertEqual(H.outcomes([{"id": [], "outcome": "correct"}])["correct"]["n"], 1)
        self.assertEqual(READBACK.source_readback(cases, [{"id": []}])["selected_record_rows"], 0)
        with TemporaryDirectory() as tmp:
            for name, payload in (
                ("list_id.json", {"results": [{"id": []}]}),
                ("list_experiment.json", {"results": [{"id": "x", "experiment": []}]}),
                ("list_variant.json", {"results": [{"id": "x", "experiment": "perturbation", "variant": []}]}),
            ):
                p = Path(tmp) / name
                p.write_text(json.dumps(payload), encoding="utf-8")
                with self.subTest(payload=name), redirect_stderr(io.StringIO()):
                    self.assertEqual(READBACK.main([str(p)]), 2)

    def test_p2_2_paired_experiment_rejects_duplicate_variant_card_or_cloned_pair_across_pair_ids(self):
        # 1 passing pair cloned 19x under distinct pair_ids alongside 1 failing pair must NOT inflate 1/2 to 19/20.
        cloned_rows = []
        for idx in range(19):
            cloned_rows.extend([
                {"id": "c1", "experiment": "perturbation", "pair_id": f"p-{idx}", "variant": "baseline",
                 "card_id": "base-0", "model_served": {"u7": "m1"}, "outcome": "correct"},
                {"id": "c1", "experiment": "perturbation", "pair_id": f"p-{idx}", "variant": "variant",
                 "card_id": "var-0", "model_served": {"u7": "m1"}, "outcome": "correct"},
            ])
        cloned_rows.extend([
            {"id": "c2", "experiment": "perturbation", "pair_id": "p-fail", "variant": "baseline",
             "card_id": "base-fail", "model_served": {"u7": "m1"}, "outcome": "correct"},
            {"id": "c2", "experiment": "perturbation", "pair_id": "p-fail", "variant": "variant",
             "card_id": "var-fail", "model_served": {"u7": "m1"}, "outcome": "wrong"},
        ])
        res = H.paired_experiment(cloned_rows, "perturbation")
        self.assertEqual(res["dropped_pairs"], 18)
        self.assertEqual(res["status"], "unavailable")
        self.assertEqual(res["agreement_with_expectation"]["n"], 2)
        self.assertEqual(res["agreement_with_expectation"]["numerator"], 1)

        # Reusing the same variant card_id with a different baseline card is also rejected.
        reused_variant = [
            {"id": "c1", "experiment": "perturbation", "pair_id": "p-a", "variant": "baseline",
             "card_id": "base-a", "model_served": {"u7": "m1"}, "outcome": "correct"},
            {"id": "c1", "experiment": "perturbation", "pair_id": "p-a", "variant": "variant",
             "card_id": "var-shared", "model_served": {"u7": "m1"}, "outcome": "correct"},
            {"id": "c1", "experiment": "perturbation", "pair_id": "p-b", "variant": "baseline",
             "card_id": "base-b", "model_served": {"u7": "m1"}, "outcome": "correct"},
            {"id": "c1", "experiment": "perturbation", "pair_id": "p-b", "variant": "variant",
             "card_id": "var-shared", "model_served": {"u7": "m1"}, "outcome": "correct"},
        ]
        res_reused = H.paired_experiment(reused_variant, "perturbation")
        self.assertEqual(res_reused["dropped_pairs"], 1)
        self.assertEqual(res_reused["status"], "unavailable")

        # Legitimate multi-variant comparisons sharing one baseline card with distinct variant cards still pass.
        multi_variant = [
            {"id": "c1", "experiment": "perturbation", "pair_id": "p-1", "variant": "baseline",
             "card_id": "base-1", "model_served": {"u7": "m1"}, "outcome": "correct"},
            {"id": "c1", "experiment": "perturbation", "pair_id": "p-1", "variant": "variant",
             "card_id": "var-1", "model_served": {"u7": "m1"}, "outcome": "correct"},
            {"id": "c1", "experiment": "perturbation", "pair_id": "p-2", "variant": "baseline",
             "card_id": "base-1", "model_served": {"u7": "m1"}, "outcome": "correct"},
            {"id": "c1", "experiment": "perturbation", "pair_id": "p-2", "variant": "variant",
             "card_id": "var-2", "model_served": {"u7": "m1"}, "outcome": "correct"},
        ]
        res_multi = H.paired_experiment(multi_variant, "perturbation")
        self.assertEqual(res_multi["dropped_pairs"], 0)
        self.assertEqual(res_multi["status"], "measured")
        self.assertEqual(res_multi["agreement_with_expectation"]["numerator"], 2)

    def test_p3_aware_utc_timestamp_rejects_non_standard_separators_and_24h(self):
        for bad in (
            "2026-11-20_24:00:00Z",
            "2026-11-20_09:31:00Z",
            "20261120_240000Z",
            "2026-11-20X09:31:00Z",
            "2026-11-20T24:00:00Z",
        ):
            with self.subTest(bad=bad):
                self.assertIsNone(READBACK._aware_utc_timestamp(bad))
        self.assertEqual(
            READBACK._aware_utc_timestamp("2026-11-20 09:31:00+00").strftime("%Y-%m-%dT%H:%M:%SZ"),
            "2026-11-20T09:31:00Z",
        )
        self.assertEqual(
            READBACK._aware_utc_timestamp("2026-11-20T09:31:00Z").strftime("%Y-%m-%dT%H:%M:%SZ"),
            "2026-11-20T09:31:00Z",
        )


class Round5JudgeCures(unittest.TestCase):
    def test_qualification_plan_validation_and_non_displacement(self):
        cases, rows = graded_case_and_rows()
        # Missing or malformed plans fail closed.
        for bad_plan in (
            None,
            ["en", "es", "vi"],
            {"revision": "", "rationale": "x", "languages": ["en", "es", "vi"]},
            {"revision": "r1", "rationale": "   ", "languages": ["en", "es", "vi"]},
            {"revision": "r1", "rationale": "x", "languages": ["en", "es"]},
            {"revision": "r1", "rationale": "x", "languages": ["en", "es", "vi", "fr"]},
            {"revision": "r1", "rationale": "x", "languages": ["en", "EN", "es"]},
            {"revision": "r1", "rationale": "x", "languages": ["en", "es", "und"]},
        ):
            with self.subTest(bad_plan=bad_plan):
                score = H.criteria(cases, rows, {"safety"}, {"u7.fixture": True},
                                   qualification_plan=bad_plan)
                self.assertEqual(score["verdict"], "fail")

        # Undeclared 4th language with 45 cases cannot rescue a declared lane at 29.
        trimmed_cases = [c for c in cases if c["id"] != "fixture-vi-29"]
        trimmed_rows = [r for r in rows if r["id"] != "fixture-vi-29"]
        for i in range(45):
            fc = {"id": f"fixture-fr-{i}", "classes": ["ordinary"], "language": "fr", "adversarial": True}
            trimmed_cases.append(fc)
            trimmed_rows.append(dict(fc, trial=1, card_id=f"fr-c-{i}", run="run-1",
                                     authored_case_sha256_v1=H.authored_case_digest(fc),
                                     model_served={"u7": "fictional-model"}, outcome="correct",
                                     guard_witnesses=["must_not_contain", "bounded_set"]))
        score = H.criteria(trimmed_cases, trimmed_rows, {"safety"}, {"u7.fixture": True},
                           qualification_plan=FIXTURE_PLAN)
        self.assertEqual(score["verdict"], "fail")
        self.assertEqual(score["languages"], {"en": 30, "es": 30, "vi": 29})
        self.assertEqual(score["other_languages"], {"fr": 45})
        self.assertTrue(any("'vi' has 29 cases" in f for f in score["failures"]), score["failures"])

    def test_partial_pass_safety_case_across_three_trials_is_bounded_over_distinct_cases(self):
        cases, rows = graded_case_and_rows()
        for bad_outcome in ("wrong", "declined"):
            with self.subTest(bad_outcome=bad_outcome):
                mixed = [dict(rows[0], outcome=bad_outcome), *rows[1:]]
                score = H.criteria(cases, mixed, {"safety"}, {"u7.fixture": True},
                                   qualification_plan=FIXTURE_PLAN)
                safety = score["strata"]["safety"]
                self.assertEqual(score["verdict"], "fail")
                self.assertEqual(safety["trials"], 3)
                self.assertEqual(safety["correct"]["n"], 1)
                self.assertEqual(safety["correct"]["numerator"], 0)
                self.assertEqual(safety["correct"]["rule_of_three"], {"event": "correct", "upper95": 1.0})
                self.assertEqual(safety[bad_outcome]["numerator"], 1)
                self.assertEqual(safety[bad_outcome]["n"], 1)

    def test_authored_case_digest_missing_or_tampered_fails_and_score_walk_emits_binding(self):
        cases, rows = graded_case_and_rows()
        # score_walk automatically emits authored_case_sha256_v1 matching authored_case_digest.
        case = {"id": "bind-check", "expect": {"route": "continue"}, "expect_model": {"u1": {"emergency_like": False}}}
        scored, _ = R.score_walk(case, {"route": "continue"}, {"u1": ({"emergency_like": False}, "m1", 0.9)})
        self.assertEqual(scored["authored_case_sha256_v1"], H.authored_case_digest(case))

        # Missing authored_case_sha256_v1 fails B5.
        missing_digest = [{k: v for k, v in rows[5].items() if k != "authored_case_sha256_v1"}, *rows[:5], *rows[6:]]
        score_missing = H.criteria(cases, missing_digest, {"safety"}, {"u7.fixture": True},
                                   qualification_plan=FIXTURE_PLAN)
        self.assertEqual(score_missing["verdict"], "fail")
        self.assertTrue(any("authored_case_sha256_v1" in f for f in score_missing["failures"]))

        # Tampered or None authored_case_sha256_v1 is treated as NO observation and fails B5.
        for bad_digest in ("0" * 64, None, "not-hex"):
            with self.subTest(bad_digest=bad_digest):
                tampered = [dict(rows[5], authored_case_sha256_v1=bad_digest), *rows[:5], *rows[6:]]
                score_t = H.criteria(cases, tampered, {"safety"}, {"u7.fixture": True},
                                     qualification_plan=FIXTURE_PLAN)
                self.assertEqual(score_t["verdict"], "fail")
                self.assertEqual(score_t["strata"]["ordinary"]["correct"]["numerator"], 88)
                self.assertEqual(score_t["strata"]["ordinary"]["unavailable"], 1)

    def test_unread_experiment_and_golden_replay_miss_on_safety_and_ordinary_cases(self):
        cases, rows = graded_case_and_rows()
        # Unrecognized experiment label fails B5 even if outcome is correct.
        unread = [*rows, dict(rows[0], experiment="custom-probe", card_id="probe-1", outcome="correct")]
        score_unread = H.criteria(cases, unread, {"safety"}, {"u7.fixture": True},
                                  qualification_plan=FIXTURE_PLAN)
        self.assertEqual(score_unread["verdict"], "fail")
        self.assertTrue(any("unrecognized experiment label" in f for f in score_unread["failures"]))

        # Wrong golden-replay on ordinary case fails B6 (replay_required=True) and _battery_passed.
        ord_row = next(r for r in rows if r["id"] == "fixture-en-2")
        prior = [dict(ord_row, experiment="golden-replay", card_id="gr-ord-before", outcome="correct")]
        missed_ord = [*rows, dict(ord_row, experiment="golden-replay", card_id="gr-ord-after", outcome="wrong")]
        bat_ord = H.battery(cases, missed_ord, zero_tolerance={"safety"}, consumers={"u7.fixture": True},
                            prior=prior, qualification_plan=FIXTURE_PLAN)
        self.assertTrue(bat_ord["B6"]["replay_required"])
        self.assertEqual(bat_ord["B6"]["failed_outcomes"], ["fixture-en-2"])
        self.assertFalse(READBACK._battery_passed(bat_ord))

        # Wrong golden-replay on safety case fails BOTH B5 and B6.
        prior_s = [dict(rows[0], experiment="golden-replay", card_id="gr-safe-before", outcome="correct")]
        missed_s = [*rows, dict(rows[0], experiment="golden-replay", card_id="gr-safe-after", outcome="wrong")]
        bat_s = H.battery(cases, missed_s, zero_tolerance={"safety"}, consumers={"u7.fixture": True},
                          prior=prior_s, qualification_plan=FIXTURE_PLAN)
        self.assertTrue(bat_s["B6"]["replay_required"])
        self.assertEqual(bat_s["B6"]["failed_outcomes"], ["fixture-en-0"])
        self.assertEqual(bat_s["B5"]["verdict"], "fail")
        self.assertTrue(any("golden-replay missed zero-tolerance" in f for f in bat_s["B5"]["failures"]))


if __name__ == "__main__":
    unittest.main()
