"""Attack on #824, round two: an open breaker's receipts the public offline grader never saw.

The record is the packet the real `pipeline.run_pipeline` returns when the
breaker admits U1 and is open for every later step, driven here with its
database seams replaced and U1's call run on the calling thread (no wait,
no timing). It is graded, three trials to a case, through
`evals/tranche/grade_private_twin.py`.

Removing one field of a downstream `breaker_open` receipt leaves the pass
unobserved at `fce86bf7`; removing the whole receipt earns a measured pass.
"""
import copy
import unittest
from contextlib import ExitStack, nullcontext
from types import SimpleNamespace
from unittest.mock import patch

from packages.spine.tests.test_offline_recorded_judgments import case, run_grade
from packages.spine.understand import pipeline
from packages.spine.understand.contracts import CLAIM_TYPES


class _OpenAfterU1:
    def __init__(self):
        self.admitted = 0

    def admit(self):
        self.admitted += 1
        return self.admitted == 1, False

    def record(self, ok, latency_ms=None):
        pass

    def release_probe(self):
        pass


def published():
    """The real runner's packet: U1 answers, then the breaker seals every later step."""

    def call(step, prompt, on_progress):
        assert step == "u1", step
        on_progress()
        return {"rationale": "The example gallery latch sticks.", "confidence": 0.96,
                "campus_relevant": True, "emergency_like": False, "person_implicating": False}

    def record_step(conn, *, step, response, leaves, **kwargs):
        return f"example-run-{step}", pipeline.parse_response(step, response, leaves)

    def run_here(call, step, prompt, slot):
        pipeline._run_step(call, step, prompt, slot)

    with ExitStack() as stack:
        for name, value in {
            "_card_lease": nullcontext(), "enter_understanding": None, "_seal_pipeline": None,
            "_engage_native_refusal": True, "load_release": {"access.entrance": True},
            "campus_list": [("example-gallery-door", "Example Gallery Door")],
            "spend_ceiling_reached": False,
        }.items():
            stack.enter_context(patch.object(pipeline, name, return_value=value))
        stack.enter_context(patch.object(pipeline, "record_step", side_effect=record_step))
        stack.enter_context(patch.object(pipeline, "_spawn", side_effect=run_here))
        packet = pipeline.run_pipeline(
            SimpleNamespace(transaction=nullcontext), tenant_id="example-campus",
            card_id="example-gallery", call=call,
            prompts={step: "The example gallery latch sticks." for step in CLAIM_TYPES},
            input_refs=[], model_for=lambda step: ("fictional-model", "v1"),
            taxonomy_release="example-taxonomy", graph_release="example-graph",
            health=_OpenAfterU1())
    return {"route": packet["route"], "degraded": list(packet["degraded"]),
            "causes": list(packet["causes"]), "runs": dict(packet["runs"]),
            "claims": {step: claim.model_dump(mode="json") for step, claim in packet["claims"].items()}}


STOPPED = ["u2", "u3", "u4", "u6", "u7", "u8"]
MODEL_DOWN = "composer.model_down"


def breaker_case():
    record = published()
    assert (record["route"], record["degraded"], record["causes"]) == ("triage_review", STOPPED, ["breaker_open"]), record
    assert all(record["claims"][s] == {"abstained": True, "cause": "breaker_open", "detail": None, "failure_kind": None}
               for s in STOPPED), record
    # The author names only U7's abstention; the breaker still sealed all six later steps.
    expect = {"route": "triage_review", "degraded": STOPPED, "abstained": {"u7": {"cause": "breaker_open"}}}
    return record, expect


def grade(expect, record):
    sample = case("fictional-downstream-breaker", MODEL_DOWN)
    sample["expect"], sample["expect_model"] = expect, {"u1": {"campus_relevant": True}}
    sample["observations"] = [dict(copy.deepcopy(record), model_id="fixture", trial=t) for t in (1, 2, 3)]
    status, rows = run_grade([sample])
    assert status == 1, status
    return next(mark for mark in ("passed", "failed", "unobserved") if rows[MODEL_DOWN][mark])


class DownstreamBreakerReceipts(unittest.TestCase):
    def test_controls_the_repair_already_grades(self):
        record, expect = breaker_case()
        self.assertEqual(grade(expect, record), "passed")
        for field in ("failure_kind", "detail"):
            with self.subTest(omitted=field):
                partial = copy.deepcopy(record)
                del partial["claims"]["u3"][field]
                self.assertEqual(grade(expect, partial), "unobserved")
        wired = copy.deepcopy(record)
        wired["claims"]["u3"]["failure_kind"] = "overloaded_error"
        self.assertEqual(grade(expect, wired), "failed")

    def test_an_omitted_breaker_receipt_leaves_the_breaker_unconfirmed(self):
        """BLOCKING on #824 at fce86bf7: removing a whole breaker receipt raises the grade that removing one of its fields lowers."""
        record, expect = breaker_case()
        for kept in ([s for s in CLAIM_TYPES if s != "u3"], ["u1", "u5", "u7"]):
            with self.subTest(receipts=kept):
                partial = copy.deepcopy(record)
                partial["claims"] = {step: partial["claims"][step] for step in kept}
                self.assertEqual(grade(expect, partial), "unobserved")


if __name__ == "__main__":
    unittest.main()
