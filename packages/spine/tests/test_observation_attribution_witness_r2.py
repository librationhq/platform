"""Reviewer witness for #1030 round two at e2d5da7: a deeply nested provider frame (fictional).

Each shipped call (both wires `router.build_call` builds) is driven through the real run_pipeline. Only the socket
is replaced: the stand-in transport reads each frame in `client.stream_call`'s own order through the real adapter.
"""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

from evals.tranche.pipeline_observation import reconcile_observation
from packages.spine.tests.test_observation_attribution_witness import driven, reading
from packages.spine.tests.test_pipeline_observation import serialized
from packages.spine.understand import provider
from packages.spine.understand.client import MAX_FRAME_BYTES, ProviderStreamError, StreamTruncated

# Two megabytes of nesting, inside the transport's own per-frame cap.
DEEP_FRAME = "[" * 1_000_000 + "]" * 1_000_000


def socketless_stream_call(frames):
    """client.stream_call's read loop, frame by frame, with no connection."""
    def stream_call(*, on_progress, adapter, **_kwargs):
        events = []
        for data in frames:
            events.append(data)
            failure = adapter.error_of(data)
            if failure is not None:
                raise ProviderStreamError(*failure)
            if adapter.is_progress(data):
                on_progress()
            if adapter.is_terminal(data):
                return {"events": events}
        raise StreamTruncated("fictional end of stream", events=events)
    return stream_call


def shipped_calls():
    common = dict(model="fictional-model", api_key="fictional-key", first_progress_seconds=6.0,
                  hard_timeout_seconds=30.0, host="provider.example.edu", port=443, tls=True)
    return {
        "anthropic": (provider.make_anthropic_call(max_tokens=64, **common),
                      json.dumps({"type": "message_stop"})),
        "openai_compat": (provider.make_openai_compat_call(max_completion_tokens=64, **common), "[DONE]"),
    }


class DeepFrameAttributionTest(unittest.TestCase):
    """FINDING 4. The runner's seal of a deeply nested frame is a reserved wire-failure detail."""

    def test_an_abort_cause_carrying_the_deep_frame_seal_is_contradictory(self):
        self.assertLessEqual(len(DEEP_FRAME), MAX_FRAME_BYTES)
        for wire, (shipped, terminal) in shipped_calls().items():
            with patch.object(provider, "stream_call", socketless_stream_call([DEEP_FRAME, terminal])):
                packet, called = driven(
                    "u7", lambda step, prompt, on_progress, _original: shipped(step, prompt, on_progress))
            self.assertIn("u7", called)
            seal = packet["claims"]["u7"]
            self.assertEqual((seal.cause, seal.failure_kind, seal.detail), ("transport_error", None, "RecursionError"))
            self.assertIs(reconcile_observation(packet).status, True)
            for cause in ("refusal", "first_progress", "hard_timeout"):
                with self.subTest(wire=wire, detail=seal.detail, cause=cause):
                    relabeled = deepcopy(serialized(packet))
                    relabeled["claims"]["u7"]["cause"] = cause
                    relabeled["causes"] = [cause]
                    self.assertEqual(reading(relabeled), (False, "triage_review", "triage_review"))


if __name__ == "__main__":
    unittest.main()
