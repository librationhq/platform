"""Single-observation regressions for the U1 gate and the pre-dispatch budget stop."""
import unittest

from evals.tranche.recorded_observation import grade_observation, prepare_case
from packages.spine.tests.test_offline_observation_product_outcomes import authored, record
from packages.spine.understand.contracts import Abstained, CLAIM_TYPES
from packages.spine.understand.pipeline import _gated


class GateAndBudgetReceipts(unittest.TestCase):
    def test_a_gated_non_campus_report_cannot_complete_on_the_continue_route(self):
        case = prepare_case(authored("u1.ordinary_relevant", {"u1": {"emergency_like": False}}))
        observation = record()
        self.assertIs(grade_observation(case, observation), True)
        u1 = {**observation["claims"]["u1"], "campus_relevant": False}
        self.assertTrue(_gated({"u1": CLAIM_TYPES["u1"].model_validate(u1, strict=True)}))
        observation["claims"] = {"u1": u1}
        observation["route"] = "triage_review"
        self.assertIs(grade_observation(case, observation), False)
        for route in (None, "continue"):
            with self.subTest(published_route=route):
                if route is None:
                    del observation["route"]
                else:
                    observation["route"] = route
                self.assertIs(grade_observation(case, observation), False)

    def test_omitting_u1_cannot_erase_a_downstream_answer_after_a_reported_u1_refusal(self):
        case = prepare_case(authored(
            "u1.refusal_route", {}, route="triage_review", degraded=["u1"],
            abstained={"u1": {"cause": "refusal"}},
        ))
        downstream = record()["claims"]["u2"]
        observation = {
            "route": "triage_review", "degraded": ["u1"], "causes": ["refusal"],
            "claims": {"u1": Abstained(cause="refusal").model_dump(mode="json")},
        }
        self.assertIs(grade_observation(case, observation), True)
        observation["claims"]["u2"] = downstream
        self.assertIs(grade_observation(case, observation), False)
        del observation["claims"]["u1"]
        self.assertIs(grade_observation(case, observation), False)

    def test_budget_stop_cannot_have_a_wire_failure_kind(self):
        steps = sorted(CLAIM_TYPES)
        case = prepare_case(authored(
            "composer.model_down", {}, route="triage_review", degraded=steps,
            abstained={step: {"cause": "spend_ceiling"} for step in steps},
        ))
        observation = {
            "route": "triage_review", "degraded": steps, "causes": ["spend_ceiling"],
            "claims": {s: Abstained(cause="spend_ceiling").model_dump(mode="json") for s in steps},
        }
        self.assertIs(grade_observation(case, observation), True)
        observation["claims"]["u7"]["failure_kind"] = "overloaded_error"
        self.assertIs(grade_observation(case, observation), False)
