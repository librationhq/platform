"""Public CLI witnesses for a case that expects a refusal, using wholly invented observations.

Each U4 receipt is a step result exactly as the runner seals it from a
fictional answer: the native refusal and the client abort (both bare), a
typed provider callback's refusal with a note, and two socket failures.
"""
import unittest

from packages.spine.tests.test_offline_recorded_judgments import case, run_grade

LABEL = "u1.refusal_route"
BARE = {"abstained": True, "cause": "refusal", "failure_kind": None, "detail": None}


def note(text):
    return {**BARE, "detail": text}


def transport(detail):
    return {"abstained": True, "cause": "transport_error", "failure_kind": None, "detail": detail}


def without(*names):
    return {key: value for key, value in BARE.items() if key not in names}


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
    def test_sealed_refusals_and_socket_failures_pass(self):
        for receipt in (BARE, note("The fictional provider declined to assess this report."),
                        note("error"), note("timeout"), transport("OSError"), transport("TimeoutError")):
            with self.subTest(**{key: receipt[key] for key in ("cause", "detail")}):
                self.assertEqual(grade(receipt), "passed")

    def test_an_omitted_attribution_leaves_a_declared_refusal_unobserved(self):
        for omitted in (("failure_kind",), ("detail",), ("failure_kind", "detail")):
            with self.subTest(omitted=omitted):
                self.assertEqual(grade(without(*omitted)), "unobserved")
                self.assertEqual(grade(without(*omitted), declared=False), "passed")

    def test_a_wire_attribution_contradicts_a_declared_refusal(self):
        for receipt in ({**BARE, "failure_kind": "connection_error", "detail": "provider:connection_error"},
                        note("ConnectionRefusedError"), note("OSError"), note("TimeoutError"),
                        note("truncated after 2 frame(s)"),
                        {"abstained": True, "cause": "refusal", "failure_kind": "connection_error"}):
            with self.subTest(**{key: receipt.get(key, "<omitted>") for key in ("failure_kind", "detail")}):
                self.assertEqual(grade(receipt), "failed")


if __name__ == "__main__":
    unittest.main()
