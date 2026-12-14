"""Fallback review witness for #804: a step the breaker stopped cannot report a provider failure (fictional)."""
from contextlib import ExitStack, nullcontext
from copy import deepcopy
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from evals.tranche.pipeline_observation import reconcile_observation
from packages.spine.tests.test_pipeline_observation import serialized
from packages.spine.understand import pipeline
from packages.spine.understand.contracts import CLAIM_TYPES

COMMON = {"rationale": "The example gallery latch sticks.", "confidence": 0.96}
ANSWERS = {
    "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
    "u2": {"leaf": "access.entrance"},
    "u3": {"graph_release_ref": "example-graph",
           "candidates": [{"entity_ref": "example-gallery-door", "rank": 1, "score": 0.98}]},
    "u4": {"urgency": "routine", "safety_adjacent": False, "person_implicating": False},
    "u6": {"drafted_question": None},
    "u7": {"issue_description": "A latch sticks."},
    "u8": {"affected_entities": ["example-gallery-door"]},
}


def breaker_packet():
    """Run the fictional pipeline with a breaker that admits U1 and is open for every later step."""
    called, admitted = [], []

    def call(step, prompt, on_progress):
        called.append(step)
        on_progress()
        return {**COMMON, **ANSWERS[step]}

    def record_step(conn, *, step, response, leaves, **kwargs):
        return f"example-run-{step}", pipeline.parse_response(step, response, leaves)

    def admit():
        admitted.append(True)
        return len(admitted) == 1, False

    health = pipeline.ProviderHealth()
    health.admit = admit
    with ExitStack() as stack:
        for name, value in {
            "_card_lease": nullcontext(), "enter_understanding": None, "_seal_pipeline": None,
            "_engage_native_refusal": True, "load_release": {"access.entrance": True},
            "campus_list": [("example-gallery-door", "Example Gallery Door")],
            "spend_ceiling_reached": False,
        }.items():
            stack.enter_context(patch.object(pipeline, name, return_value=value))
        stack.enter_context(patch.object(pipeline, "record_step", side_effect=record_step))
        packet = pipeline.run_pipeline(
            SimpleNamespace(transaction=nullcontext), tenant_id="example-campus",
            card_id="example-gallery", call=call,
            prompts={step: "The example gallery latch sticks." for step in CLAIM_TYPES},
            input_refs=[], model_for=lambda step: ("fictional-model", "v1"),
            taxonomy_release="example-taxonomy", graph_release="example-graph", health=health,
        )
    return packet, called


class ObservationBreakerAttributionTest(unittest.TestCase):
    def test_a_step_the_breaker_stopped_cannot_report_a_provider_failure(self):
        packet, called = breaker_packet()
        self.assertEqual(called, ["u1"])
        recorded = serialized(packet)
        stopped = recorded["claims"]["u7"]
        self.assertEqual((stopped["cause"], stopped["failure_kind"], stopped["detail"]),
                         ("breaker_open", None, None))
        self.assertIs(reconcile_observation(recorded).status, True)
        for kind, detail in (("connection_error", "provider:connection_error"),
                             (None, "ConnectionRefusedError")):
            with self.subTest(failure_kind=kind, detail=detail):
                claimed = deepcopy(recorded)
                claimed["claims"]["u7"].update(failure_kind=kind, detail=detail)
                result = reconcile_observation(claimed)
                self.assertEqual((result.status, result.route, result.required_route),
                                 (False, "triage_review", "triage_review"))


if __name__ == "__main__":
    unittest.main()
