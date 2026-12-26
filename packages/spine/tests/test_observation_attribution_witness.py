"""Reviewer witness for #1030 at 201e114: what a recorded refusal or timeout establishes (fictional).

Every packet below comes from the real run_pipeline driven by the shared fictional fixture.
"""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

from evals.tranche.pipeline_observation import reconcile_observation
from evals.tranche.refusal_attribution import refusal_attribution
from packages.spine.tests.fictional_pipeline import pipeline_packet
from packages.spine.tests.test_observation_breaker_attribution import breaker_packet
from packages.spine.tests.test_pipeline_observation import serialized
from packages.spine.understand import pipeline, provider
from packages.spine.understand.client import CallAborted, ProviderStreamError
from packages.spine.understand.contracts import Abstained
from packages.spine.understand.runs import _withhold_prose


def driven(step_name, answer):
    """The real rounds and seals; one dispatched step answers `answer(step, prompt, on_progress, original)`."""
    run = pipeline.run_pipeline

    def with_answer(conn, *, call, **kwargs):
        def respond(step, prompt, on_progress):
            original = call(step, prompt, on_progress)  # the fixture records the dispatch
            if step != step_name:
                return original
            return answer(step, prompt, on_progress, original)

        return run(conn, call=respond, **kwargs)

    with patch.object(pipeline, "run_pipeline", with_answer):
        return pipeline_packet()


def raising(exc):
    def answer(step, prompt, on_progress, original):
        on_progress()
        raise exc
    return answer


def reading(record):
    result = reconcile_observation(record)
    return result.status, result.route, result.required_route


def sealed_envelope(claim):
    """The abstention as the unerasable ai_runs row keeps it: prose fields withheld (runs._PROSE_FIELDS)."""
    kept, withheld = _withhold_prose(claim.model_dump(mode="json"))
    assert withheld == ["detail"], withheld
    return kept


class RefusalEvidenceTest(unittest.TestCase):
    """FINDING 1. An erased refusal attribution must read as unknown, as it does for a breaker stop."""

    def packets(self):
        gated, called = pipeline_packet("refusal")
        self.assertEqual(called, ["u1"])
        downstream, called = driven("u4", lambda *_: Abstained(cause="refusal"))
        self.assertIn("u4", called)
        self.assertEqual((downstream["route"], downstream["degraded"], downstream["causes"]),
                         ("triage_review", ["u4"], ["refusal"]))
        return (("U1 gate", gated, "u1"), ("downstream U4", downstream, "u4"))

    def test_erasing_a_refusals_attribution_leaves_an_unknown(self):
        for label, packet, step in self.packets():
            recorded = serialized(packet)
            genuine = recorded["claims"][step]
            self.assertEqual((genuine["cause"], genuine["failure_kind"], genuine["detail"]),
                             ("refusal", None, None))
            self.assertEqual(reading(recorded), (True, "triage_review", "triage_review"))
            for field, wire_value, expected in (
                ("failure_kind", "overloaded_error", False),
                ("detail", "ConnectionRefusedError", None),
            ):
                with self.subTest(passage=label, field=field):
                    altered = deepcopy(recorded)
                    altered["claims"][step][field] = wire_value
                    self.assertEqual(reading(altered), (expected, "triage_review", "triage_review"))

                    erased = deepcopy(recorded)
                    del erased["claims"][step][field]
                    del altered["claims"][step][field]
                    # The two records are now the same bytes; neither establishes agreement.
                    self.assertEqual(erased, altered)
                    self.assertIsNone(refusal_attribution(erased["claims"][step]))
                    self.assertEqual(reading(erased), (None, "triage_review", "triage_review"))

    def test_a_compact_or_sealed_refusal_record_does_not_establish_its_attribution(self):
        stopped, called = breaker_packet()
        self.assertEqual(called, ["u1"])
        for label, packet, step in (*self.packets(), ("breaker control", stopped, "u7")):
            native = packet["claims"][step]
            for form, receipt in (
                ("compact JSON", native.model_dump(mode="json", exclude_unset=True)),
                ("sealed ai_runs envelope", sealed_envelope(native)),
            ):
                with self.subTest(passage=label, form=form):
                    recorded = serialized(packet)
                    recorded["claims"][step] = receipt
                    self.assertNotIn("detail", receipt)
                    result = reconcile_observation(json.loads(json.dumps(recorded)))
                    self.assertEqual((result.status, result.route, result.required_route),
                                     (None, "triage_review", "triage_review"))


class TimeoutEvidenceTest(unittest.TestCase):
    """FINDING 2. A timeout record cannot carry the attribution the runner seals for a provider failure."""

    def test_a_timeout_carrying_a_provider_failure_contradicts_the_pipeline(self):
        for step, cause in (("u7", "first_progress"), ("u8", "hard_timeout")):
            timed_out, called = driven(step, raising(CallAborted(cause)))
            self.assertIn(step, called)
            recorded = serialized(timed_out)
            sealed = recorded["claims"][step]
            self.assertEqual((sealed["cause"], sealed["failure_kind"], sealed["detail"]), (cause, None, None))
            self.assertEqual((recorded["degraded"], recorded["causes"]), ([step], [cause]))
            self.assertEqual(reading(recorded), (True, "triage_review", "triage_review"))

            for failure, expected in (
                (ProviderStreamError("overloaded_error", "fictional overload"), False),
                (ConnectionRefusedError("fictional provider connection"), None),
            ):
                wire, _ = driven(step, raising(failure))
                provider_seal = wire["claims"][step]
                # The runner names these failures transport_error, never a timeout.
                self.assertEqual(provider_seal.cause, "transport_error")
                with self.subTest(cause=cause, kind=provider_seal.failure_kind, detail=provider_seal.detail):
                    claimed = deepcopy(recorded)
                    claimed["claims"][step].update(failure_kind=provider_seal.failure_kind,
                                                   detail=provider_seal.detail)
                    self.assertEqual(reading(claimed), (expected, "triage_review", "triage_review"))


class ReservedWireSpellingTest(unittest.TestCase):
    """Per the founder's #1030 ruling, any non-null detail on a refusal reads as unknown (never agreement)."""

    def test_a_refusal_carrying_the_shipped_calls_wire_failure_detail_is_not_established(self):
        shipped = provider.make_anthropic_call(
            model="fictional-model", api_key="fictional-key", first_progress_seconds=6.0,
            hard_timeout_seconds=30.0, max_tokens=64, host="provider.example.edu", port=443, tls=True)
        stop = json.dumps({"type": "message_stop"})
        malformed = {
            "message_start without an object": json.dumps({"type": "message_start", "message": ["x"]}),
            "text delta without an object": json.dumps({"type": "content_block_delta", "delta": "x"}),
            "usage as a number": json.dumps({"type": "message_delta", "usage": 5}),
        }
        for label, frame in malformed.items():
            def stream_call(*, on_progress, **_kwargs):
                on_progress()
                return {"events": [frame, stop]}

            with patch.object(provider, "stream_call", stream_call):
                packet, called = driven(
                    "u7", lambda step, prompt, on_progress, _original: shipped(step, prompt, on_progress))
            self.assertIn("u7", called)
            seal = packet["claims"]["u7"]
            with self.subTest(frame=label, detail=seal.detail):
                self.assertEqual((seal.cause, seal.failure_kind), ("transport_error", None))
                self.assertIs(reconcile_observation(packet).status, True)
                relabeled = serialized(packet)
                relabeled["claims"]["u7"]["cause"] = "refusal"
                relabeled["causes"] = ["refusal"]
                self.assertEqual(reading(relabeled), (None, "triage_review", "triage_review"))
                self.assertIsNone(refusal_attribution(relabeled["claims"]["u7"]))


if __name__ == "__main__":
    unittest.main()
