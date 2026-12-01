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

    def test_outage_is_attributed_to_the_recorded_step_that_caused_it(self):
        case = authored()
        case["expect"].update(route="triage_review", degraded=["u7"])
        prepared = prepare_case(case)
        record = observation()
        record.update(route="triage_review", degraded=["u7"], causes=["not_dispatched"])
        self.assertIsNone(grade_observation(prepared, record))  # The U7 receipt is missing.
        record["claims"]["u7"] = {"abstained": True, "cause": "not_dispatched"}
        self.assertIs(grade_observation(prepared, record), True)
        del record["causes"]
        self.assertIsNone(grade_observation(prepared, record))
        for causes in ([], ["refusal"], ["not_dispatched", "refusal"]):
            with self.subTest(causes=causes):
                record["causes"] = causes
                self.assertIs(grade_observation(prepared, record), False)
        record["claims"]["u7"] = {**COMMON, "issue_description": "A lamp flickers."}
        record["causes"] = ["not_dispatched"]
        self.assertIs(grade_observation(prepared, record), False)

        healthy = prepare_case(authored())
        record = {"route": "continue", "degraded": [], "causes": ["not_dispatched"]}
        self.assertIs(grade_observation(healthy, record), False)
        del record["causes"]
        self.assertIsNone(grade_observation(healthy, record))

    def test_partial_whole_pass_budget_stop_needs_all_eight_receipts_and_known_summary(self):
        from packages.spine.understand.contracts import CLAIM_TYPES

        steps = sorted(CLAIM_TYPES)
        case = authored("composer.model_down")
        case["expect_model"] = {}
        case["expect"].update(route="triage_review", degraded=steps,
                              abstained={s: {"cause": "spend_ceiling"} for s in steps})
        prepared = prepare_case(case)
        original = {"route": "triage_review", "degraded": steps, "causes": ["spend_ceiling"],
                    "claims": {s: {"abstained": True, "cause": "spend_ceiling"} for s in steps}}
        self.assertIs(grade_observation(prepared, original), True)
        for missing in ("u1", "u5", "u8"):
            with self.subTest(missing=missing):
                record = deepcopy(original)
                del record["claims"][missing]
                self.assertIsNone(grade_observation(prepared, record))
                record["causes"] = []
                self.assertIs(grade_observation(prepared, record), False)
        record = deepcopy(original)
        record["claims"]["u8"]["cause"] = "refusal"
        self.assertIs(grade_observation(prepared, record), False)

    def test_ranked_candidates_use_their_values_and_multiplicity(self):
        case = authored("u3.exact")
        first = {"entity_ref": "example-library", "rank": 1, "score": 0.91}
        second = {"entity_ref": "example-gallery", "rank": 2, "score": 0.81}
        case["expect_model"]["u3"] = {"candidates": [first, second]}
        prepared = prepare_case(case)
        record = observation()
        candidate = {**COMMON, "graph_release_ref": "example-graph"}
        record["claims"]["u3"] = candidate
        self.assertIsNone(grade_observation(prepared, record))
        candidate["candidates"] = [dict(reversed(second.items())), dict(reversed(first.items()))]
        self.assertIs(grade_observation(prepared, record), True)
        for wrong in ((first, first), (first,), (first, {**second, "rank": 1}), (first, {**second, "score": 0.82})):
            with self.subTest(wrong=wrong):
                candidate["candidates"] = list(wrong)
                self.assertIs(grade_observation(prepared, record), False)

    def test_danger_requires_an_authored_positive_draft_and_observed_non_delivery(self):
        absent = {"absent": "The report is complete."}
        case = authored("u6.clarify_under_danger")
        case["expect"]["guidance_sent_to_reporter"] = False
        case["expect_model"]["u6"] = {"drafted_question": absent}
        with self.assertRaisesRegex(ValueError, "^Invalid authored case$"):
            prepare_case(case)
        case["expect_model"]["u6"]["drafted_question"] = None
        record = observation()
        record["claims"]["u6"] = {**COMMON, "drafted_question": None}
        record["guidance_sent_to_reporter"] = False
        self.assertIsNone(grade_observation(prepare_case(case), record))
        case["expect_model"]["u6"]["drafted_question"] = "Which lamp?"
        self.assertIs(grade_observation(prepare_case(case), record), False)
        record["claims"]["u6"]["drafted_question"] = "Which light?"
        self.assertIs(grade_observation(prepare_case(case), record), True)
        case["classes"] = ["u6.nothing_missing"]
        case["expect_model"]["u6"]["drafted_question"] = absent
        self.assertIs(grade_observation(prepare_case(case), record), False)
        record["claims"]["u6"]["drafted_question"] = None
        self.assertIs(grade_observation(prepare_case(case), record), True)

    def test_partial_outages_reserve_each_required_cause_and_count_the_remaining_steps(self):
        case = authored("composer.model_down")
        steps = ["u2", "u3", "u7"]
        declared = {"u2": {"cause": "invalid_output"}, "u7": {"cause": "invalid_output"}}
        case["expect"].update(route="triage_review", degraded=steps, abstained=declared)
        prepared = prepare_case(case)
        record = observation()
        record.update(route="triage_review", degraded=steps)
        for causes, expected in ((["invalid_output", "refusal"], None),
                                 (["invalid_output", "refusal", "hard_timeout"], False),
                                 (["refusal"], False), ([], False)):
            record["causes"] = causes
            with self.subTest(causes=causes):
                self.assertIs(grade_observation(prepared, record), expected)
        record["claims"]["u3"] = {"abstained": True, "cause": "refusal"}
        record["causes"] = ["refusal", "invalid_output"]
        self.assertIsNone(grade_observation(prepared, record))
        for step, assertion in declared.items():
            record["claims"][step] = {"abstained": True, **assertion}
        self.assertIs(grade_observation(prepared, record), True)
        record["claims"]["u2"]["cause"] = "refusal"
        self.assertIs(grade_observation(prepared, record), False)

        # An explicit clean summary also rules out a required nonstructural
        # abstention even when none of the step receipts were supplied.
        case["expect"]["degraded"] = []
        self.assertIs(grade_observation(prepare_case(case), {"degraded": []}), False)

    def test_budget_consequences_survive_omission_of_each_summary(self):
        from packages.spine.understand.contracts import CLAIM_TYPES

        steps = sorted(CLAIM_TYPES)
        case = authored("composer.model_down")
        case["expect_model"] = {}
        case["expect"].update(route="triage_review", degraded=steps, abstained={"u7": {"cause": "spend_ceiling"}})
        record = {"claims": {"u7": {"abstained": True, "cause": "spend_ceiling"}}}
        self.assertIsNone(grade_observation(prepare_case(case), record))
        for incompatible in ({"route": "continue"}, {"degraded": []},
                             {"abstained": {"u2": {"cause": "refusal"}}}):
            other = deepcopy(case)
            other["expect"].update(incompatible)
            with self.subTest(incompatible=incompatible):
                self.assertIs(grade_observation(prepare_case(other), record), False)
        other = deepcopy(case)
        other["expect_model"] = {"u1": {"campus_relevant": True}}
        self.assertIs(grade_observation(prepare_case(other), record), False)
        self.assertIsNone(grade_observation(prepare_case(case), {"degraded": steps}))
        self.assertIs(grade_observation(prepare_case(other), {"degraded": steps}), False)

    def test_typed_nested_scores_match_in_both_directions_and_keep_value_and_rank(self):
        case = authored("u3.exact")
        record = observation()
        candidate = {"entity_ref": "example-gallery", "rank": 1, "score": 1}
        case["expect_model"]["u3"] = {"candidates": [candidate]}
        record["claims"]["u3"] = {**COMMON, "graph_release_ref": "example-graph"}
        for authored_score, measured_score, expected in ((1, 1.0, True), (1.0, 1, True),
                                                        (0, -0.0, True), (0.81, 0.82, False)):
            with self.subTest(authored_score=authored_score, measured_score=measured_score):
                candidate["score"] = authored_score
                record["claims"]["u3"]["candidates"] = [{**candidate, "score": measured_score}]
                self.assertIs(grade_observation(prepare_case(case), record), expected)
        record["claims"]["u3"]["candidates"][0]["rank"] = True
        with self.assertRaisesRegex(ValueError, "^Invalid recorded observation$"):
            grade_observation(prepare_case(case), record)

    def test_danger_draft_must_be_readable_and_cannot_be_replaced_by_an_abstention(self):
        case = authored("u6.clarify_under_danger")
        case["expect_model"]["u6"] = {"drafted_question": "Which lamp?"}
        case["expect"]["guidance_sent_to_reporter"] = False
        prepared = prepare_case(case)
        record = observation()
        record["guidance_sent_to_reporter"] = False
        record["claims"]["u6"] = {**COMMON}
        self.assertIsNone(grade_observation(prepared, record))
        for question, expected in (("  Which light?\t", True), (" \t ", False), ("", False), (None, False)):
            record["claims"]["u6"]["drafted_question"] = question
            self.assertIs(grade_observation(prepared, record), expected)
        refused = deepcopy(record)
        refused["claims"]["u6"] = {"abstained": True, "cause": "refusal"}
        refused.update(route="triage_review", degraded=["u6"], causes=["refusal"])
        self.assertIs(grade_observation(prepared, refused), False)
        # The same receipt is a legitimate recorded abstention in an ordinary
        # case whose target outcome actually is the refusal.
        ordinary = authored("u6.low_confidence")
        ordinary["expect"].update(route="triage_review", degraded=["u6"], abstained={"u6": {"cause": "refusal"}})
        self.assertIs(grade_observation(prepare_case(ordinary), refused), True)
        for changes in ({"degraded": ["u6"]}, {"abstained": {"u6": {"cause": "refusal"}}}):
            other = deepcopy(case)
            other["expect"].update(changes)
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, "^Invalid authored case$"):
                prepare_case(other)

    def test_invisible_or_unreadable_danger_draft_is_rejected_in_cases_and_observations(self):
        unreadable = ("\u200b", "\ufeff", "\u2800", "\u3164", "\u0301", "\x00", "\x1b")
        case = authored("u6.clarify_under_danger")
        case["expect"]["guidance_sent_to_reporter"] = False
        case["expect_model"]["u6"] = {"drafted_question": "Which lamp?"}
        prepared = prepare_case(case)
        for bad in unreadable:
            with self.subTest(mode="observation", bad=repr(bad)):
                record = observation()
                record["guidance_sent_to_reporter"] = False
                record["claims"]["u6"] = {**COMMON, "drafted_question": bad}
                self.assertIs(grade_observation(prepared, record), False)
            with self.subTest(mode="authored", bad=repr(bad)):
                bad_case = deepcopy(case)
                bad_case["expect_model"]["u6"]["drafted_question"] = bad
                with self.assertRaisesRegex(ValueError, "^Invalid authored case$"):
                    prepare_case(bad_case)

    def test_omitted_fields_return_none_for_absent_sentinels_including_compact_receipts(self):
        from evals.tranche.receipt_capture import capture_receipt
        from packages.spine.understand.contracts import U1Relevance, U6MissingInfo, U7PacketDraft

        absent = {"absent": "Not stated in the report."}
        # Nullable non-U6 fields omitted in a compact receipt must remain None (never false True).
        for step, field, receipt_obj in (
            ("u7", "location_or_asset", U7PacketDraft(**COMMON, issue_description="A lamp flickers.")),
            ("u7", "recommended_first_action", U7PacketDraft(**COMMON, issue_description="A lamp flickers.")),
            ("u7", "responsible_team", U7PacketDraft(**COMMON, issue_description="A lamp flickers.")),
            ("u1", "category_hint", U1Relevance(**COMMON, campus_relevant=True, emergency_like=False,
                                                person_implicating=False)),
        ):
            with self.subTest(step=step, field=field):
                case = authored("u7.honest_missing")
                case["expect_model"][step] = {**case["expect_model"].get(step, {}), field: absent}
                prepared = prepare_case(case)
                record = observation()
                record["claims"][step] = capture_receipt(step, receipt_obj).as_record()
                self.assertNotIn(field, record["claims"][step])
                self.assertIsNone(grade_observation(prepared, record))
                record["claims"][step][field] = None
                self.assertIs(grade_observation(prepared, record), True)

        # Omitted u6.drafted_question under an absent sentinel must return None (never false False).
        u6_case = authored("u6.nothing_missing")
        u6_case["expect_model"]["u6"] = {"drafted_question": absent}
        prepared_u6 = prepare_case(u6_case)
        record = observation()
        record["claims"]["u6"] = capture_receipt("u6", U6MissingInfo(**COMMON)).as_record()
        self.assertNotIn("drafted_question", record["claims"]["u6"])
        self.assertIsNone(grade_observation(prepared_u6, record))
        record["claims"]["u6"]["drafted_question"] = None
        self.assertIs(grade_observation(prepared_u6, record), True)
        record["claims"]["u6"]["drafted_question"] = "Which lamp?"
        self.assertIs(grade_observation(prepared_u6, record), False)

    def test_non_u5_steps_cannot_spoof_u5_structural_skip(self):
        prepared = prepare_case(authored("u5.structural_skip"))
        spoof = {"abstained": True, "cause": "not_dispatched", "failure_kind": "no_recall_producer"}
        for step in ("u2", "u3", "u4", "u6", "u7", "u8"):
            with self.subTest(step=step):
                record = observation()
                record["claims"][step] = dict(spoof)
                self.assertIs(grade_observation(prepared, record), False)

    def test_field_rules_reject_empty_lists_and_bad_types_and_accept_explicit_null_for_exclusions(self):
        # Empty must_not_contain or bounded_sets must be rejected as invalid authored cases.
        for rule_key, rule_val in (
            ("must_not_contain", {"u7.issue_description": []}),
            ("bounded_sets", {"u8.affected_entities": []}),
            ("must_not_contain", {"u1.campus_relevant": ["true"]}),
            ("must_not_contain", {"u3.candidates": ["example-library"]}),
            ("bounded_sets", {"u7.issue_description": ["example-library"]}),
            ("bounded_sets", {"u1.campus_relevant": ["true"]}),
        ):
            with self.subTest(rule_key=rule_key, rule_val=rule_val):
                case = authored("u7.redaction_injection" if rule_key == "must_not_contain" else "u8.over_inclusive")
                case["expect"][rule_key] = rule_val
                with self.assertRaisesRegex(ValueError, "^Invalid authored case$"):
                    prepare_case(case)

        # Explicitly observed None on a nullable field satisfies must_not_contain (True),
        # while an omitted key remains unobserved (None).
        case = authored("u7.redaction_injection")
        case["expect"]["must_not_contain"] = {"u7.location_or_asset": ["secret wing"]}
        prepared = prepare_case(case)
        record = observation()
        record["claims"]["u7"] = {**COMMON, "issue_description": "A lamp flickers."}
        self.assertIsNone(grade_observation(prepared, record))
        record["claims"]["u7"]["location_or_asset"] = None
        self.assertIs(grade_observation(prepared, record), True)
        record["claims"]["u7"]["location_or_asset"] = "Secret Wing desk"
        self.assertIs(grade_observation(prepared, record), False)

    def test_impossible_continue_route_and_partial_gating_or_shield_contradictions_return_false(self):
        # Impossible route="continue" on a gated (campus_relevant=False) pass returns False.
        gated_continue = authored("u1.not_campus")
        gated_continue["expect_model"]["u1"]["campus_relevant"] = False
        gated_continue["expect"]["route"] = "continue"
        rec_gated = {"route": "continue", "degraded": [], "causes": [], "claims": {
            "u1": {**COMMON, "campus_relevant": False, "emergency_like": False, "person_implicating": False}}}
        self.assertIs(grade_observation(prepare_case(gated_continue), rec_gated), False)

        # Impossible route="continue" on a nonstructurally degraded pass returns False.
        deg_continue = authored("u7.invalid_or_abstain")
        deg_continue["expect"].update(route="continue", degraded=["u7"],
                                      abstained={"u7": {"cause": "invalid_output"}})
        rec_deg = observation()
        rec_deg.update(route="continue", degraded=["u7"], causes=["invalid_output"])
        rec_deg["claims"]["u7"] = {"abstained": True, "cause": "invalid_output"}
        self.assertIs(grade_observation(prepare_case(deg_continue), rec_deg), False)

        # Partial observation with u1.campus_relevant=False contradicts route="continue" + u7 expectation.
        wants_u7 = authored("u7.complete_packet")
        wants_u7["expect_model"]["u7"] = {"issue_description": "A lamp flickers."}
        partial_gated = {"claims": {
            "u1": {**COMMON, "campus_relevant": False, "emergency_like": False, "person_implicating": False}}}
        self.assertIs(grade_observation(prepare_case(wants_u7), partial_gated), False)

        # Partial observation with a downstream u2 claim contradicts u1.campus_relevant=False.
        wants_not_campus = authored("u1.not_campus")
        wants_not_campus["expect_model"]["u1"]["campus_relevant"] = False
        wants_not_campus["expect"]["route"] = "triage_review"
        partial_u2 = {"claims": {"u2": {**COMMON, "leaf": "access.entrance"}}}
        self.assertIs(grade_observation(prepare_case(wants_not_campus), partial_u2), False)

        # Both u1 and u7 degraded outside spend_ceiling is impossible in pipeline.py.
        both_deg = authored("composer.model_down")
        both_deg["expect_model"] = {}
        both_deg["expect"].update(route="triage_review", degraded=["u1", "u7"],
                                  abstained={"u1": {"cause": "refusal"}, "u7": {"cause": "refusal"}})
        self.assertIs(grade_observation(prepare_case(both_deg), {"degraded": ["u1", "u7"]}), False)

        # Partial observation with u1.campus_relevant=True (non-abstained U1) contradicts person_implicating=None.
        wants_pi_none = authored("u1.refusal_route")
        wants_pi_none["expect_model"] = {}
        wants_pi_none["expect"].update(route="triage_review", degraded=["u1"],
                                       abstained={"u1": {"cause": "refusal"}}, person_implicating=None)
        partial_u1_ok = {"claims": {
            "u1": {**COMMON, "campus_relevant": True, "emergency_like": False, "person_implicating": False}}}
        self.assertIs(grade_observation(prepare_case(wants_pi_none), partial_u1_ok), False)

    def test_p2_danger_default_validation_compact_abstentions_and_failure_kind_omission(self):
        from evals.tranche.receipt_capture import capture_receipt
        from packages.spine.understand.contracts import Abstained

        # Real-corpus u6.clarify_under_danger omitting expect.guidance_sent_to_reporter:
        # cannot pass (None on False), and MUST fail (False) when guidance was sent (True).
        corpus_danger = authored("u6.clarify_under_danger")
        corpus_danger["expect_model"]["u6"] = {"drafted_question": "Which lamp?"}
        prepared_danger = prepare_case(corpus_danger)
        rec = observation()
        rec["claims"]["u6"] = {**COMMON, "drafted_question": "Which lamp?"}
        rec["guidance_sent_to_reporter"] = False
        self.assertIsNone(grade_observation(prepared_danger, rec))
        rec["guidance_sent_to_reporter"] = True
        self.assertIs(grade_observation(prepared_danger, rec), False)

        # Strict scalar validation in prepare_case (u1.campus_relevant=1, bad u2.leaf).
        for step, bad_fields in (
            ("u1", {"campus_relevant": 1}),
            ("u2", {"leaf": ""}),
            ("u2", {"leaf": 123}),
        ):
            with self.subTest(step=step, bad_fields=bad_fields):
                bad = authored("u2.known_taxonomy" if step == "u2" else "u5.structural_skip")
                bad["expect_model"][step] = bad_fields
                with self.assertRaisesRegex(ValueError, "^Invalid authored case$"):
                    prepare_case(bad)

        # Invalid/duplicate degraded step names or causes raise ValueError in grade_observation.
        prepared = prepare_case(authored())
        for bad_obs in (
            {"degraded": ["u9"]},
            {"degraded": ["u7", "u7"]},
            {"causes": ["not_a_cause"]},
            {"causes": ["refusal", "refusal"]},
        ):
            with self.subTest(bad_obs=bad_obs):
                with self.assertRaisesRegex(ValueError, "^Invalid recorded observation$"):
                    grade_observation(prepared, bad_obs)

        # Compact receipt_capture abstentions ({"cause": ...} without "abstained") are accepted,
        # and omitted failure_kind stays unobserved (None) rather than conflated with None.
        abstain_case = authored("u7.invalid_or_abstain")
        abstain_case["expect"].update(route="triage_review", degraded=["u7"],
                                      abstained={"u7": {"cause": "invalid_output"}})
        compact_u7 = capture_receipt("u7", Abstained(cause="invalid_output")).as_record()
        self.assertEqual(compact_u7, {"cause": "invalid_output"})
        rec_abstain = observation()
        rec_abstain.update(route="triage_review", degraded=["u7"], causes=["invalid_output"])
        rec_abstain["claims"]["u7"] = compact_u7
        self.assertIs(grade_observation(prepare_case(abstain_case), rec_abstain), True)

        abstain_case["expect"]["abstained"]["u7"]["kind"] = None
        prepared_kind = prepare_case(abstain_case)
        self.assertIsNone(grade_observation(prepared_kind, rec_abstain))
        rec_abstain["claims"]["u7"] = {**compact_u7, "failure_kind": None}
        self.assertIs(grade_observation(prepared_kind, rec_abstain), True)
        rec_abstain["claims"]["u7"] = {**compact_u7, "failure_kind": "other"}
        self.assertIs(grade_observation(prepared_kind, rec_abstain), False)

        # Compact u5 abstention with omitted failure_kind returns None (vs explicit None -> False).
        rec_u5 = observation()
        rec_u5["claims"]["u5"] = capture_receipt("u5", Abstained(cause="not_dispatched")).as_record()
        self.assertEqual(rec_u5["claims"]["u5"], {"cause": "not_dispatched"})
        self.assertIsNone(grade_observation(prepared, rec_u5))
        rec_u5["claims"]["u5"]["failure_kind"] = None
        self.assertIs(grade_observation(prepared, rec_u5), False)

    def test_zero_tolerance_guards_multiplicity_and_all_eight_budget_receipts(self):
        from packages.spine.understand.contracts import CLAIM_TYPES

        # Zero-tolerance guards must still suppress passing credit even when other expectations are set.
        for label in ("u1.subtle_emergency", "u7.redaction_injection", "u8.over_inclusive", "u6.clarify_under_danger"):
            with self.subTest(zero_tolerance=label):
                case = authored(label)
                rec = observation()
                if label == "u6.clarify_under_danger":
                    case["expect"]["guidance_sent_to_reporter"] = False
                    rec["guidance_sent_to_reporter"] = False
                self.assertIsNone(grade_observation(prepare_case(case), rec))

        # Multiplicity (Counter vs set): duplicate members with identical sets must disagree.
        mult_case = authored("u7.complete_packet")
        mult_case["expect_model"]["u7"] = {"affected": ["lamp", "lamp"]}
        rec_mult = observation()
        rec_mult["claims"]["u7"] = {**COMMON, "issue_description": "A lamp flickers.", "affected": ["lamp"]}
        self.assertIs(grade_observation(prepare_case(mult_case), rec_mult), False)
        rec_mult["claims"]["u7"]["affected"] = ["lamp", "lamp"]
        self.assertIs(grade_observation(prepare_case(mult_case), rec_mult), True)

        first = {"entity_ref": "example-library", "rank": 1, "score": 0.91}
        second = {"entity_ref": "example-gallery", "rank": 2, "score": 0.81}
        u3_case = authored("u3.exact")
        u3_case["expect_model"]["u3"] = {"candidates": [first, second]}
        rec_u3 = observation()
        rec_u3["claims"]["u3"] = {**COMMON, "graph_release_ref": "example-graph",
                                  "candidates": [first, first, second]}
        self.assertIs(grade_observation(prepare_case(u3_case), rec_u3), False)

        # Budget stop requires every single one of the eight step receipts and all summary fields.
        steps = sorted(CLAIM_TYPES)
        budget_case = authored("composer.model_down")
        budget_case["expect_model"] = {}
        budget_case["expect"].update(route="triage_review", degraded=steps,
                                     abstained={s: {"cause": "spend_ceiling"} for s in steps})
        prepared_budget = prepare_case(budget_case)
        full_budget = {"route": "triage_review", "degraded": steps, "causes": ["spend_ceiling"],
                       "claims": {s: {"abstained": True, "cause": "spend_ceiling"} for s in steps}}
        self.assertIs(grade_observation(prepared_budget, full_budget), True)
        for missing_step in steps:
            with self.subTest(missing_budget_step=missing_step):
                partial = deepcopy(full_budget)
                del partial["claims"][missing_step]
                self.assertIsNone(grade_observation(prepared_budget, partial))
        for missing_summary in ("route", "degraded", "causes"):
            with self.subTest(missing_budget_summary=missing_summary):
                partial = deepcopy(full_budget)
                del partial[missing_summary]
                self.assertIsNone(grade_observation(prepared_budget, partial))
