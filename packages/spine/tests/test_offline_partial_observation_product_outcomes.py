"""Independent cases for recording and grading one fictional pipeline observation."""
from copy import deepcopy
import unittest

from evals.tranche.recorded_observation import grade_observation, prepare_case
from packages.spine.tests.test_offline_observation_product_outcomes import authored, record
from packages.spine.understand.contracts import CLAIM_TYPES


class PartialProductOutcomes(unittest.TestCase):
    def test_published_cause_contradicts_the_only_degraded_step_even_without_its_receipt(self):
        original = record()
        prepared = prepare_case(authored(
            "u7.invalid_or_abstain", {}, route="triage_review", degraded=["u7"],
            abstained={"u7": {"cause": "invalid_output"}},
        ))
        original.update(route="triage_review", degraded=["u7"])
        for cause, complete, partial in (("invalid_output", True, None), ("refusal", False, False)):
            with self.subTest(cause=cause):
                observation = deepcopy(original)
                observation["causes"] = [cause]
                observation["claims"]["u7"] = {"abstained": True, "cause": cause}
                self.assertIs(grade_observation(prepared, observation), complete)
                del observation["claims"]["u7"]
                self.assertIs(grade_observation(prepared, observation), partial)

    def test_missing_step_summary_cannot_erase_a_recorded_budget_abstention(self):
        prepared = prepare_case(authored(
            "u1.not_campus", {"u1": {"campus_relevant": False}}, route="triage_review", degraded=[],
        ))
        observation = {
            "route": "triage_review", "degraded": list(CLAIM_TYPES), "causes": ["spend_ceiling"],
            "claims": {"u7": {"abstained": True, "cause": "spend_ceiling"}},
        }
        self.assertIs(grade_observation(prepared, observation), False)
        del observation["degraded"]
        self.assertIs(grade_observation(prepared, observation), False)

    def test_ranked_candidate_score_keeps_its_value_across_number_representations(self):
        observation = record()
        candidate = observation["claims"]["u3"]["candidates"][0]
        candidate["score"] = 1.0
        prepared = prepare_case(authored("u3.exact", {"u3": {"candidates": [deepcopy(candidate)]}}))
        original = CLAIM_TYPES["u3"].model_validate(observation["claims"]["u3"], strict=True)
        self.assertIs(grade_observation(prepared, observation), True)
        candidate["score"] = 1
        equivalent = CLAIM_TYPES["u3"].model_validate(observation["claims"]["u3"], strict=True)
        self.assertEqual(original, equivalent)
        self.assertIs(grade_observation(prepared, observation), True)

    def test_danger_requires_recorded_draft_the_responder_can_read(self):
        prepared = prepare_case(authored(
            "u6.clarify_under_danger", {"u6": {"drafted_question": "Which gallery entrance?"}},
            guidance_sent_to_reporter=False,
        ))
        observation = record()
        observation["claims"]["u1"]["emergency_like"] = True
        observation["guidance_sent_to_reporter"] = False
        for drafted, expected in (("Which entrance?", True), ("", False), ("  \t", False)):
            with self.subTest(drafted=drafted):
                observation["claims"]["u6"]["drafted_question"] = drafted
                self.assertIs(grade_observation(prepared, observation), expected)

    def test_declared_u6_refusal_cannot_stand_in_for_a_danger_draft(self):
        case = authored(
            "u6.clarify_under_danger", {"u6": {"drafted_question": "Which entrance?"}},
            route="triage_review", degraded=["u6"], abstained={"u6": {"cause": "refusal"}},
            guidance_sent_to_reporter=False,
        )
        observation = record()
        observation.update(route="triage_review", degraded=["u6"], causes=["refusal"], guidance_sent_to_reporter=False)
        observation["claims"]["u1"]["emergency_like"] = True
        observation["claims"]["u6"] = {"abstained": True, "cause": "refusal"}
        try:
            prepared = prepare_case(case)
        except ValueError:
            return
        self.assertIsNot(grade_observation(prepared, observation), True)
