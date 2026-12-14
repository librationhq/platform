"""Public CLI witnesses for a case that expects a refusal, using wholly invented observations.

Each U4 receipt is a step result exactly as the runner seals it from a
fictional answer: the native refusal and the client abort (both bare), a
typed provider callback's refusal with a note, and two socket failures.
"""
from contextlib import nullcontext
import time
import unittest

from packages.spine.tests.local_wire import LocalWire
from packages.spine.tests.test_offline_recorded_judgments import case, run_grade
from packages.spine.understand import pipeline
from packages.spine.understand.client import (
    ANTHROPIC, CallAborted, ProviderStreamError, StreamTruncated, stream_call,
)

LABEL = "u1.refusal_route"
BARE = {"abstained": True, "cause": "refusal", "failure_kind": None, "detail": None}


def note(text):
    return {**BARE, "detail": text}


def transport(detail):
    return {"abstained": True, "cause": "transport_error", "failure_kind": None, "detail": detail}


def without(*names):
    return {key: value for key, value in BARE.items() if key not in names}


def sealed_by_the_runner(call):
    """The U4 receipt the runner's own step and round code records for `call`, as stored."""
    slot = pipeline._Slot(started=time.monotonic())
    pipeline._run_step(call, "u4", "The example gallery latch sticks.", slot)
    results, _ = pipeline._await_round({"u4": slot}, pipeline.ProviderHealth(), slot.started, {})
    return results["u4"][0].model_dump(mode="json")


def shipped_call(host, port, headers):
    def call(step, prompt, on_progress):
        return stream_call(host=host, port=port, path="/v1/messages", headers=headers, body={},
                           on_progress=on_progress, first_progress_seconds=1.0, hard_timeout_seconds=2.0,
                           adapter=ANTHROPIC, tls=False)
    return call


def raising(exc):
    def call(step, prompt, on_progress):
        raise exc
    return call


def grade(receipt, declared=True):
    sample = case("fictional-declared-refusal", LABEL)
    sample["expect"] = {"route": "triage_review", "degraded": ["u4"]}
    if declared:
        sample["expect"]["abstained"] = {"u4": {"cause": receipt["cause"]}}
    for record in sample["observations"]:
        record.update(route="triage_review", degraded=["u4"], causes=[receipt["cause"]])
        record["claims"]["u4"] = dict(receipt)
    status, rows = run_grade([sample])
    assert status == 1, status
    return next(mark for mark in ("passed", "failed", "unobserved") if rows[LABEL][mark])


class DeclaredRefusal(unittest.TestCase):
    def test_bare_refusals_and_attributed_transport_failures_pass(self):
        for receipt in (BARE,
                        transport("OSError"), transport("TimeoutError"),
                        transport("ValueError"), transport("UnicodeEncodeError")):
            with self.subTest(**{key: receipt[key] for key in ("cause", "detail")}):
                self.assertEqual(grade(receipt), "passed")

    def test_non_null_detail_or_omitted_attribution_leaves_declared_refusal_unobserved(self):
        for omitted in (("failure_kind",), ("detail",), ("failure_kind", "detail")):
            with self.subTest(omitted=omitted):
                self.assertEqual(grade(without(*omitted)), "unobserved")
                self.assertEqual(grade(without(*omitted), declared=False), "passed")
        # Per Founder Ruling #1030 (#829), any non-null detail on cause="refusal"
        # reads as unobserved rather than matching an exception-name deny-list.
        for receipt in (note("The fictional provider declined to assess this report."),
                        note("error"), note("timeout"), note("ConnectionRefusedError"),
                        note("OSError"), note("TimeoutError"),
                        note("ValueError"), note("UnicodeEncodeError"),
                        note("truncated after 2 frame(s)")):
            with self.subTest(detail=receipt["detail"]):
                self.assertEqual(grade(receipt), "unobserved")

    def test_observed_failure_kind_contradicts_a_declared_refusal(self):
        for receipt in ({**BARE, "failure_kind": "connection_error", "detail": "provider:connection_error"},
                        {**BARE, "failure_kind": "connection_error", "detail": None},
                        {"abstained": True, "cause": "refusal", "failure_kind": "connection_error"}):
            with self.subTest(**{key: receipt.get(key, "<omitted>") for key in ("failure_kind", "detail")}):
                self.assertEqual(grade(receipt), "failed")

    def test_declared_transport_error_requires_non_empty_detail(self):
        for bad in (transport(None), transport(""), transport("   "), transport("\t\n"), transport("\u200b")):
            with self.subTest(detail=bad["detail"]):
                self.assertEqual(grade(bad), "failed")
        omitted = {"abstained": True, "cause": "transport_error", "failure_kind": None}
        self.assertEqual(grade(omitted), "unobserved")
        self.assertEqual(grade(omitted, declared=False), "passed")

    def test_each_reserved_connection_failure_is_what_the_runner_records(self):
        # The key fails after the connection opens, so it needs a peer; the
        # supported fixture gives one even where IP listeners are refused.
        # The empty host label fails before any connection is attempted.
        wire = LocalWire()
        self.addCleanup(wire.close)
        shipped = {"ValueError": (shipped_call("127.0.0.1", wire.port, {"x-api-key": "fictional-not-a-key\n"}),
                                  wire.client_connection),
                   "UnicodeEncodeError": (shipped_call("a..example.edu", 443, {}), nullcontext)}
        for name, (call, connection) in shipped.items():
            with self.subTest(name=name):
                with connection():
                    receipt = sealed_by_the_runner(call)
                self.assertEqual(receipt, transport(name))
                self.assertEqual(grade(receipt), "passed")
                self.assertEqual(grade(note(name)), "unobserved")
        # The runner records these three in their own shapes.
        for call, receipt in ((raising(CallAborted("refusal")), BARE),
                              (raising(ProviderStreamError("overloaded_error", "fictional")),
                               {**transport("provider:overloaded_error"), "failure_kind": "overloaded_error"}),
                              (raising(StreamTruncated("fictional", events=[])),
                               {**transport("truncated after 0 frame(s)"), "failure_kind": "truncated"})):
            with self.subTest(handled=receipt["detail"]):
                self.assertEqual(sealed_by_the_runner(call), receipt)
                self.assertEqual(grade(receipt), "passed")


if __name__ == "__main__":
    unittest.main()
