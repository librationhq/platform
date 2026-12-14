"""Reviewer witness for #1083 at 2e3246f: a refusal or a client deadline relabelled as a wire failure (fictional).

Every packet comes from the real run_pipeline driven by the shared fictional fixture. The runner seals
`transport_error` only with what the client learned: the exception's class name, `provider:<kind>`,
`truncated after <n> frame(s)` or `unmodelled:<cause>` (pipeline.py, `_await_round`). No shipped transport
seal carries a null `detail`; a refusal and a client deadline always do.
"""
import json
import unittest
from unittest.mock import patch

from evals.tranche.pipeline_observation import reconcile_observation
from packages.spine.tests.fictional_pipeline import pipeline_packet
from packages.spine.tests.test_observation_attribution_witness import driven, raising
from packages.spine.tests.test_pipeline_observation import serialized
from packages.spine.understand import provider
from packages.spine.understand.client import CallAborted, ProviderStreamError, StreamTruncated


def anthropic_refusal():
    """The shipped Anthropic adapter, reading a native `stop_reason: refusal` on U4."""
    shipped = provider.make_anthropic_call(
        model="fictional-model", api_key="fictional-key", first_progress_seconds=6.0,
        hard_timeout_seconds=30.0, max_tokens=64, host="provider.example.edu", port=443, tls=True)
    events = [json.dumps({"type": "message_start", "message": {"usage": {"input_tokens": 3}}}),
              json.dumps({"type": "message_delta", "delta": {"stop_reason": "refusal"}}),
              json.dumps({"type": "message_stop"})]

    def stream_call(*, on_progress, **_kwargs):
        on_progress()
        return {"events": events}

    with patch.object(provider, "stream_call", stream_call):
        return driven("u4", lambda step, prompt, on_progress, _original: shipped(step, prompt, on_progress))


def unmodelled_abort():
    abort = CallAborted("first_progress")
    abort.cause = "fictional_unmodelled"
    return abort


def relabelled(packet, step, form):
    """The same passage with the step's cause and the summary's cause word read as a wire failure."""
    if form == "native":
        claims = dict(packet["claims"])
        claims[step] = claims[step].model_copy(update={"cause": "transport_error"})
        record = {**packet, "claims": claims}
    else:
        record = serialized(packet)
        record["claims"][step]["cause"] = "transport_error"
    record["causes"] = ["transport_error"]
    return record


class TransportRelabelTest(unittest.TestCase):
    def passages(self):
        passages = {
            "refusal at the U1 gate": (pipeline_packet("refusal"), "u1", "refusal"),
            "native Anthropic refusal on U4": (anthropic_refusal(), "u4", "refusal"),
            "client first_progress on U7": (driven("u7", raising(CallAborted("first_progress"))), "u7",
                                            "first_progress"),
            "client hard_timeout on U8": (driven("u8", raising(CallAborted("hard_timeout"))), "u8",
                                          "hard_timeout"),
        }
        for label, ((packet, called), step, cause) in passages.items():
            self.assertIn(step, called, label)
            yield label, packet, step, cause

    def test_control_every_shipped_transport_seal_records_what_the_client_learned(self):
        for failure in (ConnectionRefusedError("fictional provider connection"),
                        RuntimeError("fictional thread start"),
                        ProviderStreamError("overloaded_error", "fictional overload"),
                        StreamTruncated("fictional truncation", ["fictional frame"]),
                        unmodelled_abort()):
            packet, called = driven("u7", raising(failure))
            seal = packet["claims"]["u7"]
            with self.subTest(failure=type(failure).__name__, detail=seal.detail):
                self.assertIn("u7", called)
                self.assertEqual(seal.cause, "transport_error")
                self.assertIsInstance(seal.detail, str)
                self.assertTrue(seal.detail)
                # Wire details stay agreement, as the change claims.
                self.assertIs(reconcile_observation(packet).status, True)
                self.assertIs(reconcile_observation(serialized(packet)).status, True)

    def test_a_refusal_or_deadline_relabelled_as_a_wire_failure_is_not_agreement(self):
        for label, packet, step, cause in self.passages():
            genuine = packet["claims"][step]
            self.assertEqual((genuine.cause, genuine.failure_kind, genuine.detail), (cause, None, None))
            self.assertEqual((packet["route"], packet["degraded"], packet["causes"]),
                             ("triage_review", [step], [cause]))
            self.assertIs(reconcile_observation(packet).status, True)
            for form in ("native", "serialized"):
                record = relabelled(packet, step, form)
                claim = record["claims"][step]
                detail = claim.detail if form == "native" else claim["detail"]
                with self.subTest(passage=label, form=form):
                    # An explicit null detail on a wire failure: no shipped transport seal has one.
                    self.assertIsNone(detail)
                    self.assertIsNot(reconcile_observation(record).status, True)


if __name__ == "__main__":
    unittest.main()
