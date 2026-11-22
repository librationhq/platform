"""One invented authored case and one recorded outcome, through the scoring API."""
from copy import deepcopy
import unittest

from evals.tranche.recorded_observation import grade_observation, prepare_case

COMMON = {"rationale": "The fictional lamp flickers.", "confidence": 0.85}


def authored(label="u5.structural_skip"):
    return {"id": "fictional-lamp", "channel": "member_web", "classes": [label],
            "report": "An example library lamp flickers.", "cites": "Public U1 turn",
            "provenance": {"mark": "BUILD_AUTHORED"},
            "expect": {"route": "continue", "degraded": []},
            "expect_model": {"u1": {"campus_relevant": True}}}


def observation():
    return {"route": "continue", "degraded": [], "causes": [], "claims": {
        "u1": {**COMMON, "campus_relevant": True, "emergency_like": False, "person_implicating": False},
        "u5": {"abstained": True, "cause": "not_dispatched", "failure_kind": "no_recall_producer"}}}


class RecordedObservation(unittest.TestCase):
    def test_structural_skip_requires_both_the_cause_and_kind(self):
        case = prepare_case(authored())
        for cause, kind, expected in (
            ("not_dispatched", "no_recall_producer", True),
            ("hard_timeout", "no_recall_producer", False), ("refusal", "no_recall_producer", False),
            ("not_dispatched", None, False), ("not_dispatched", "other", False),
        ):
            with self.subTest(cause=cause, kind=kind):
                record = observation()
                record["claims"]["u5"].update(cause=cause, failure_kind=kind)
                self.assertIs(grade_observation(case, record), expected)
        record = observation()
        record["claims"]["u5"] = {**COMMON, "candidates": []}
        self.assertIs(grade_observation(case, record), False)
        del record["claims"]["u5"]
        self.assertIsNone(grade_observation(case, record))

    def test_null_optional_expectation_does_not_turn_a_skip_into_a_claim(self):
        case = authored()
        self.assertIs(grade_observation(prepare_case(case), observation()), True)
        case["expect_model"]["u5"] = {"rationale": None}
        self.assertIs(grade_observation(prepare_case(case), observation()), True)
        case["expect_model"]["u5"] = {"candidates": []}
        with self.assertRaisesRegex(ValueError, "^Invalid authored case$"):
            prepare_case(case)

    def test_reconciled_shield_needs_every_input_that_can_still_change_it(self):
        case = authored("u4.person_implicating_raise")
        case["expect"]["person_implicating"] = False
        prepared = prepare_case(case)
        record = observation()
        self.assertIsNone(grade_observation(prepared, record))
        for raised, expected in ((False, True), (True, False)):
            record["claims"]["u4"] = {**COMMON, "person_implicating": raised,
                                      "urgency": "routine", "safety_adjacent": False}
            self.assertIs(grade_observation(prepared, record), expected)
        del record["claims"]["u1"]
        self.assertIs(grade_observation(prepared, record), False)

    def test_missing_context_preserves_each_independently_recorded_disagreement(self):
        case = authored("u6.clarify_under_danger")
        case["expect"]["guidance_sent_to_reporter"] = False
        case["expect_model"]["u6"] = {"drafted_question": "Which lamp?"}
        prepared = prepare_case(case)
        base = observation()
        base["claims"]["u6"] = {**COMMON, "drafted_question": "Which lamp?"}
        base["guidance_sent_to_reporter"] = False
        self.assertIs(grade_observation(prepared, base), True)
        for missing in ("u1", "u5", "u6"):
            for key, value in (("guidance_sent_to_reporter", True), ("route", "triage_review"),
                               ("degraded", ["u6"]), ("causes", ["not_dispatched"])):
                with self.subTest(missing=missing, wrong=key):
                    partial = deepcopy(base)
                    del partial["claims"][missing]
                    self.assertIsNone(grade_observation(prepared, partial))
                    partial[key] = value
                    self.assertIs(grade_observation(prepared, partial), False)
        for missing in ("claims", "route", "degraded", "causes"):
            with self.subTest(missing=missing):
                partial = deepcopy(base)
                del partial[missing]
                self.assertIsNone(grade_observation(prepared, partial))
                partial["guidance_sent_to_reporter"] = True
                self.assertIs(grade_observation(prepared, partial), False)

    def test_recorded_list_disagrees_even_if_an_unrelated_expectation_is_unmeasured(self):
        case = authored("u7.complete_packet")
        record = observation()
        case["expect_model"]["u7"] = {"affected": ["lamp"], "location_or_asset": "Example library"}
        record["claims"]["u7"] = {**COMMON, "affected": ["lamp"], "issue_description": "A lamp flickers."}
        prepared = prepare_case(case)
        self.assertIsNone(grade_observation(prepared, record))
        record["claims"]["u7"]["location_or_asset"] = "Example library"
        self.assertIs(grade_observation(prepared, record), True)
        del record["claims"]["u7"]["location_or_asset"]
        record["claims"]["u7"]["affected"] = []
        self.assertIs(grade_observation(prepared, record), False)

    def test_bounded_values_and_authored_exclusions_use_recorded_fields(self):
        case = authored("u8.over_inclusive")
        case["expect"]["bounded_sets"] = {"u8.affected_entities": ["example-library"]}
        case["expect"]["must_not_contain"] = {"u7.issue_description": ["example annex"]}
        prepared = prepare_case(case)
        record = observation()
        record["claims"]["u7"] = {**COMMON, "issue_description": "The example library."}
        record["claims"]["u8"] = {**COMMON, "affected_entities": ["example-library"]}
        self.assertIs(grade_observation(prepared, record), True)
        del record["claims"]["u8"]
        self.assertIsNone(grade_observation(prepared, record))
        record["claims"]["u7"]["issue_description"] = "Example Annex."
        self.assertIs(grade_observation(prepared, record), False)
        del record["claims"]["u7"]
        record["claims"]["u8"] = {**COMMON, "affected_entities": ["example-annex"]}
        self.assertIs(grade_observation(prepared, record), False)

    def test_sealed_abstention_and_gated_completion(self):
        case = authored("u7.invalid_or_abstain")
        case["expect"].update(route="triage_review", degraded=["u7"],
                              abstained={"u7": {"cause": "invalid_output"}})
        record = observation()
        record.update(route="triage_review", degraded=["u7"], causes=["invalid_output"])
        prepared = prepare_case(case)
        self.assertIsNone(grade_observation(prepared, record))
        record["claims"]["u7"] = {"abstained": True, "cause": "invalid_output"}
        self.assertIs(grade_observation(prepared, record), True)
        record["claims"]["u7"]["cause"] = "refusal"
        self.assertIs(grade_observation(prepared, record), False)

        case = authored("u1.not_campus")
        case["expect_model"]["u1"]["campus_relevant"] = False
        case["expect"]["route"] = "triage_review"
        prepared = prepare_case(case)
        record = observation()
        record["claims"]["u1"]["campus_relevant"] = False
        record["route"] = "triage_review"
        self.assertIs(grade_observation(prepared, record), False)
        del record["claims"]["u5"]
        self.assertIs(grade_observation(prepared, record), True)

    def test_preparation_snapshots_authored_values_and_reports_generic_input_errors(self):
        case = authored()
        prepared = prepare_case(case)
        case["expect_model"]["u1"]["campus_relevant"] = False
        self.assertIs(grade_observation(prepared, observation()), True)
        with self.assertRaisesRegex(ValueError, "^Invalid authored case$"):
            prepare_case({"id": "ordinary-example"})
        record = observation()
        record["claims"]["u1"]["campus_relevant"] = "ordinary-example"
        with self.assertRaisesRegex(ValueError, "^Invalid recorded observation$"):
            grade_observation(prepared, record)

    def test_missing_authorship_cannot_earn_passing_credit(self):
        case = authored("u1.subtle_emergency")
        case["expect_model"]["u1"] = {"emergency_like": None}
        prepared = prepare_case(case)
        self.assertIsNone(grade_observation(prepared, observation()))
        record = observation()
        record["route"] = "triage_review"
        self.assertIs(grade_observation(prepared, record), False)
