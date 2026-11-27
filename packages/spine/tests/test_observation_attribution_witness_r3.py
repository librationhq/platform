"""Reviewer witness for #1030 round three at 35031fd: preconstructed fictional receipts only.

The producer evidence is read from the shipped code, not generated:
- `client.stream_call` starts its watchdog thread (`dog.start()` calls `threading.Thread.start()`) inside a `try`
  that catches only OSError and HTTPException;
- `Thread.start()` raises RuntimeError when the OS refuses a thread, the condition `pipeline._spawn` already
  handles for the step's own thread;
- the runner seals any other exception from the call as `transport_error` with `type(exc).__name__` as detail.
"""
import unittest

from evals.tranche.pipeline_observation import reconcile_observation

ABORT_CAUSES = ("refusal", "first_progress", "hard_timeout")


def read(receipt):
    result = reconcile_observation({"route": "triage_review", "degraded": ["u1"], "causes": [receipt["cause"]],
                                    "claims": {"u1": receipt}})
    return result.status, result.route, result.required_route


def sealed(cause, detail):
    return {"abstained": True, "cause": cause, "failure_kind": None, "detail": detail}


class RecordedTransportDetailTest(unittest.TestCase):
    def test_round_two_recursion_error_control(self):
        self.assertEqual(read(sealed("transport_error", "RecursionError")), (True, "triage_review", "triage_review"))
        for cause in ABORT_CAUSES:
            with self.subTest(cause=cause):
                self.assertEqual(read(sealed(cause, "RecursionError")), (False, "triage_review", "triage_review"))

    def test_the_runners_seal_of_a_watchdog_thread_failure_is_a_wire_failure_detail(self):
        """FINDING 5: the shipped client's own thread-start failure, relabelled as an abort cause."""
        self.assertEqual(read(sealed("transport_error", "RuntimeError")), (True, "triage_review", "triage_review"))
        for cause in ABORT_CAUSES:
            with self.subTest(cause=cause):
                self.assertEqual(read(sealed(cause, None)), (True, "triage_review", "triage_review"))
                self.assertEqual(read(sealed(cause, "RuntimeError")), (False, "triage_review", "triage_review"))


if __name__ == "__main__":
    unittest.main()
