"""The selected grading command keeps #824's whole-pass evidence rules (fictional).

The record is the real runner's downstream open breaker from #824's
round-two witness: U1 answered, then six steps sealed `breaker_open` with a
null kind and a null detail. The case names only U7's abstention. A missing
receipt or field leaves the pass unobserved; a measured wrong route, or a
provider kind on another breaker receipt, still fails it.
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


def without(record, *steps):
    partial = copy.deepcopy(record)
    partial["claims"] = {step: claim for step, claim in partial["claims"].items() if step not in steps}
    return partial


class SelectedWholePassEvidence(unittest.TestCase):
    def test_incomplete_breaker_evidence_is_unobserved(self):
        record, expect = breaker_case()
        self.assertEqual(grade(expect, record), "passed")
        partials = {f"{step} receipt removed": without(record, step) for step in STOPPED}
        for step in ("u3", "u7"):
            for field in ("failure_kind", "detail"):
                partial = copy.deepcopy(record)
                del partial["claims"][step][field]
                partials[f"{step} {field} removed"] = partial
        partials["only u1, u5 and u7 kept"] = without(record, *(set(CLAIM_TYPES) - {"u1", "u5", "u7"}))
        for name, partial in partials.items():
            with self.subTest(partial=name):
                self.assertEqual(grade(expect, partial), "unobserved")

    def test_a_measured_contradiction_still_fails_beside_a_missing_receipt(self):
        record, expect = breaker_case()
        for erased in STOPPED:
            other = next(step for step in STOPPED if step != erased)
            rerouted = {**without(record, erased), "route": "continue"}
            wired = without(record, erased)
            wired["claims"][other]["failure_kind"] = "overloaded_error"
            for name, partial in (("route continue", rerouted), (f"{other} kind overloaded_error", wired)):
                with self.subTest(erased=erased, contradiction=name):
                    self.assertEqual(grade(expect, partial), "failed")


if __name__ == "__main__":
    unittest.main()
