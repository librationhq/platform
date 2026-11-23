"""Attack on #824: whole-pass receipts the public offline grader never saw.

Each record is the packet the real `pipeline.run_pipeline` returns, driven
here with its database seams replaced and no provider call: the spending
stop and an open breaker both seal their steps before any provider is
asked, so no thread runs. The packet is then graded, three trials to a
case, through `evals/tranche/grade_private_twin.py`.

A grade that rises when evidence is removed is the defect: deleting one
field of a spending-stop receipt leaves the stop unobserved, while
deleting the whole receipt earns a measured pass.
"""
import copy
import unittest
from contextlib import ExitStack, nullcontext
from types import SimpleNamespace
from unittest.mock import patch

from packages.spine.tests.test_offline_recorded_judgments import case, run_grade
from packages.spine.understand import pipeline
from packages.spine.understand.contracts import CLAIM_TYPES


class _ShutBreaker:
    def admit(self):
        return False, False

    def record(self, ok, latency_ms=None):
        raise AssertionError("no step reaches a provider")

    def release_probe(self):
        pass


def published(stop=False, breaker=False):
    """The real runner's packet for a pass that asks no provider, in its JSON form."""

    def call(step, prompt, on_progress):
        raise AssertionError("no step reaches a provider")

    def record_step(conn, *, step, response, leaves, **kwargs):
        return f"example-run-{step}", pipeline.parse_response(step, response, leaves)

    with ExitStack() as stack:
        for name, value in {
            "_card_lease": nullcontext(), "enter_understanding": None, "_seal_pipeline": None,
            "_engage_native_refusal": True, "load_release": {"access.entrance": True},
            "campus_list": [("example-gallery-door", "Example Gallery Door")],
            "spend_ceiling_reached": stop,
        }.items():
            stack.enter_context(patch.object(pipeline, name, return_value=value))
        stack.enter_context(patch.object(pipeline, "record_step", side_effect=record_step))
        packet = pipeline.run_pipeline(
            SimpleNamespace(transaction=nullcontext), tenant_id="example-campus",
            card_id="example-gallery", call=call,
            prompts={step: "The example gallery latch sticks." for step in CLAIM_TYPES},
            input_refs=[], model_for=lambda step: ("fictional-model", "v1"),
            taxonomy_release="example-taxonomy", graph_release="example-graph",
            health=_ShutBreaker() if breaker else None)
    return {"route": packet["route"], "degraded": list(packet["degraded"]),
            "causes": list(packet["causes"]), "runs": dict(packet["runs"]),
            "claims": {step: claim.model_dump(mode="json") for step, claim in packet["claims"].items()}}


def grade(label, expect, record):
    sample = case(f"fictional-{label}", label)
    sample["expect"], sample["expect_model"] = expect, {}
    sample["observations"] = [dict(copy.deepcopy(record), model_id="fixture", trial=t) for t in (1, 2, 3)]
    status, rows = run_grade([sample])
    assert status == 1, status
    return next(mark for mark in ("passed", "failed", "unobserved") if rows[label][mark])


# The U7 stratum's case declares U7's abstention; the pass is the runner's whole stop.
U7 = "u7.invalid_or_abstain"


def stop_case():
    stop = published(stop=True)
    assert stop["causes"] == ["spend_ceiling"] and sorted(stop["claims"]) == sorted(CLAIM_TYPES)
    expect = {"route": "triage_review", "degraded": stop["degraded"],
              "abstained": {"u7": {"cause": "spend_ceiling"}}}
    return stop, expect


class SpendingStopReceipts(unittest.TestCase):
    def test_controls_the_increment_already_grades(self):
        stop, expect = stop_case()
        self.assertEqual(grade(U7, expect, stop), "passed")
        partial = copy.deepcopy(stop)
        del partial["claims"]["u3"]["failure_kind"]
        self.assertEqual(grade(U7, expect, partial), "unobserved")
        wired = copy.deepcopy(stop)
        wired["claims"]["u3"]["failure_kind"] = "overloaded_error"
        self.assertEqual(grade(U7, expect, wired), "failed")

    def test_an_omitted_receipt_leaves_the_stop_unconfirmed(self):
        """BLOCKING on #824 at bf8fb3a8: removing a whole receipt raises the grade that removing one of its fields lowers."""
        stop, expect = stop_case()
        for kept in ([s for s in CLAIM_TYPES if s != "u3"], ["u1", "u5", "u7"]):
            with self.subTest(receipts=kept):
                partial = copy.deepcopy(stop)
                partial["claims"] = {step: partial["claims"][step] for step in kept}
                self.assertEqual(grade(U7, expect, partial), "unobserved")


# An open breaker at U1 seals `breaker_open` with no kind and no detail, then gates.
MODEL_DOWN = "composer.model_down"


def breaker_case():
    gate = published(breaker=True)
    assert gate["degraded"] == ["u1"] and gate["causes"] == ["breaker_open"], gate
    expect = {"route": "triage_review", "degraded": ["u1"], "abstained": {"u1": {"cause": "breaker_open"}}}
    return gate, expect


class OpenBreakerReceipts(unittest.TestCase):
    def test_controls_the_increment_already_grades(self):
        gate, expect = breaker_case()
        self.assertEqual(grade(MODEL_DOWN, expect, gate), "passed")
        wired = copy.deepcopy(gate)
        wired["claims"]["u1"]["failure_kind"] = "overloaded_error"
        self.assertEqual(grade(MODEL_DOWN, expect, wired), "failed")

    @unittest.expectedFailure
    def test_an_omitted_kind_leaves_the_open_breaker_unconfirmed(self):
        """EXPECTED_FAILURE: The offline grader leaves a recorded breaker_open receipt unobserved when its failure_kind is omitted, as it already does for a spending-stop receipt and a failed launch (OPEN on #824 at bf8fb3a8; the base grader passed the same input).
        EXPECTED_FAILURE_PATH: evals/tranche/grade_private_twin.py
        EXPECTED_FAILURE_PATH: evals/tranche/whole_pass.py
        """
        gate, expect = breaker_case()
        partial = copy.deepcopy(gate)
        del partial["claims"]["u1"]["failure_kind"]
        self.assertEqual(grade(MODEL_DOWN, expect, partial), "unobserved")


if __name__ == "__main__":
    unittest.main()
