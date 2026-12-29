"""Drive the real run_pipeline with fictional responses and no database (shared test fixture)."""
from contextlib import ExitStack, nullcontext
from types import SimpleNamespace
from unittest.mock import patch

from packages.spine.understand import pipeline
from packages.spine.understand.contracts import Abstained, CLAIM_TYPES


def pipeline_packet(mode="ordinary", *, seal=None, **fields):
    """`fields` maps a step to claim fields that replace its ordinary answer's; `seal` stands in for `record_step`."""
    common = {"rationale": "The example gallery latch sticks.", "confidence": 0.96}
    answers = {
        "u1": {"campus_relevant": mode != "noncampus", "emergency_like": False,
               "person_implicating": False},
        "u2": {"leaf": "access.entrance"},
        "u3": {"graph_release_ref": "example-graph",
               "candidates": [{"entity_ref": "example-gallery-door", "rank": 1, "score": 0.98}]},
        "u4": {"urgency": "routine", "safety_adjacent": False, "person_implicating": False},
        "u6": {"drafted_question": None},
        "u7": {"issue_description": "A latch sticks."},
        "u8": {"affected_entities": ["example-gallery-door"]},
    }
    if mode == "no_match":
        answers["u3"]["no_match"] = True
    for step, changed in fields.items():
        answers[step].update(changed)
    called = []

    def call(step, prompt, on_progress):
        called.append(step)
        on_progress()
        if mode == "refusal" and step == "u1":
            return Abstained(cause="refusal")
        return {**common, **answers[step]}

    def record_step(conn, *, step, response, leaves, **kwargs):
        return f"example-run-{step}", pipeline.parse_response(step, response, leaves)

    spawn = pipeline._spawn

    def launch(call, step, prompt, slot):
        if mode == "launch_failure" and step == "u7":
            raise RuntimeError("fictional thread launch failure")
        return spawn(call, step, prompt, slot)

    with ExitStack() as stack:
        for name, value in {
            "_card_lease": nullcontext(),
            "enter_understanding": None,
            "_seal_pipeline": None,
            "_engage_native_refusal": True,
            "load_release": {"access.entrance": mode != "nonrouting_leaf"},
            "campus_list": [("example-gallery-door", "Example Gallery Door")],
            "spend_ceiling_reached": mode == "budget",
        }.items():
            stack.enter_context(patch.object(pipeline, name, return_value=value))
        stack.enter_context(patch.object(pipeline, "record_step", side_effect=seal or record_step))
        stack.enter_context(patch.object(pipeline, "_spawn", side_effect=launch))
        packet = pipeline.run_pipeline(
            SimpleNamespace(transaction=nullcontext), tenant_id="example-campus",
            card_id="example-gallery", call=call,
            prompts={step: "The example gallery latch sticks." for step in CLAIM_TYPES},
            input_refs=[], model_for=lambda step: ("fictional-model", "v1"),
            taxonomy_release="example-taxonomy", graph_release="example-graph",
        )
    return packet, called
