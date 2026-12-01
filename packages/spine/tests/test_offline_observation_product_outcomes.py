"""Invented observations, graded through the offline scorer's public interface."""
from copy import deepcopy
import json
import unittest

from evals.tranche.recorded_observation import grade_observation, prepare_case
from packages.spine.understand.contracts import Abstained, CLAIM_TYPES
from packages.spine.understand.pipeline import _structurally_skipped


def authored(label, model, **expect):
    return {
        "id": "fictional-gallery-door",
        "classes": [label],
        "channel": "member_web",
        "report": "The latch sticks on the example gallery entrance.",
        "cites": "Public understanding contracts",
        "provenance": {"mark": "BUILD_AUTHORED"},
        "expect_model": model,
        "expect": {"route": "continue", "degraded": [], **expect},
    }


def record():
    common = {"rationale": "The example gallery latch sticks.", "confidence": 0.96}
    return {
        "route": "continue", "degraded": [], "causes": [],
        "claims": {
            "u1": {**common, "campus_relevant": True, "person_implicating": False, "emergency_like": False},
            "u2": {**common, "leaf": "access.entrance"},
            "u3": {**common, "graph_release_ref": "example-graph", "no_match": False,
                   "candidates": [{"rank": 1, "score": 0.98, "entity_ref": "example-gallery-door"}]},
            "u4": {**common, "urgency": "routine", "safety_adjacent": False, "person_implicating": False},
            "u5": {"abstained": True, "cause": "not_dispatched", "failure_kind": "no_recall_producer"},
            "u6": {**common, "drafted_question": None, "missing": []},
            "u7": {**common, "issue_description": "A latch sticks."},
            "u8": {**common, "affected_entities": ["example-gallery-door"]},
        },
    }


class RecordedProductOutcomes(unittest.TestCase):
    def test_reserializing_a_ranked_location_does_not_change_its_score(self):
        observation = record()
        model = {"u3": {"candidates": deepcopy(observation["claims"]["u3"]["candidates"])}}
        prepared = prepare_case(authored("u3.exact", model))
        self.assertIs(grade_observation(prepared, observation), True)
        reserialized = json.loads(json.dumps(observation, sort_keys=True))
        self.assertEqual(reserialized, observation)
        self.assertIs(grade_observation(prepared, reserialized), True)

    def test_published_outage_is_required_when_a_different_step_never_launched(self):
        observation = record()
        observation.update(route="triage_review", degraded=["u7"], causes=["not_dispatched"])
        observation["claims"]["u7"] = {"abstained": True, "cause": "not_dispatched"}
        prepared = prepare_case(authored(
            "u5.structural_skip", {"u1": {"campus_relevant": True}},
            route="triage_review", degraded=["u7"], abstained={"u7": {"cause": "not_dispatched"}},
        ))
        for step, structural in (("u5", True), ("u7", False)):
            self.assertIs(_structurally_skipped(Abstained(**observation["claims"][step])), structural)
        for causes, expected in [(["not_dispatched"], True), ([], False)]:
            with self.subTest(published_causes=causes):
                observation["causes"] = causes
                self.assertIs(grade_observation(prepared, observation), expected)

    def test_budget_stop_seals_every_step_and_routes_to_triage(self):
        # The early return in run_pipeline emits eight sealed abstentions.
        steps = sorted(CLAIM_TYPES)
        expected_abstentions = {step: {"cause": "spend_ceiling"} for step in steps}
        prepared = prepare_case(authored(
            "composer.model_down", {}, route="triage_review", degraded=steps, abstained=expected_abstentions,
        ))
        observation = {
            "route": "triage_review", "degraded": steps, "causes": ["spend_ceiling"],
            "claims": {step: Abstained(cause="spend_ceiling").model_dump(mode="json") for step in steps},
        }
        self.assertIs(grade_observation(prepared, observation), True)

    def test_a_danger_case_cannot_earn_credit_for_an_explicitly_absent_draft(self):
        model = {"u6": {"drafted_question": {"absent": "No draft was expected."}}}
        case = authored("u6.clarify_under_danger", model, guidance_sent_to_reporter=False)
        observation = record()
        observation["guidance_sent_to_reporter"] = False
        observation["claims"]["u1"]["emergency_like"] = True
        try:
            prepared = prepare_case(case)
        except ValueError:
            return  # An authoring error also keeps the unsupported judgment out of the score.
        self.assertIsNot(grade_observation(prepared, observation), True)
