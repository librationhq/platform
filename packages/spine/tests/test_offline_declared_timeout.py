"""Drive the offline command with fictional client-deadline receipts."""
from copy import deepcopy
import unittest

from packages.spine.tests.test_observation_receipt_evidence import packet_with_step_answer
from packages.spine.tests.test_offline_malformed_authoring_attack import authored
from packages.spine.tests.test_offline_recorded_judgments import run_grade
from packages.spine.tests.test_pipeline_observation import serialized
from packages.spine.understand.client import CallAborted, ProviderStreamError


def raising(error):
    def answer(_):
        raise error

    return answer


class DeclaredTimeout(unittest.TestCase):
    def test_only_declared_timeout_attribution_is_required_for_credit(self):
        label = "u7.invalid_or_abstain"
        wire, _ = packet_with_step_answer(
            "u7", raising(ProviderStreamError("overloaded_error", "fictional stream")),
        )
        wire_receipt = serialized(wire)["claims"]["u7"]
        refusal, _ = packet_with_step_answer("u4", raising(CallAborted("refusal")))
        unrelated_receipt = serialized(refusal)["claims"]["u4"]
        del unrelated_receipt["detail"]

        for cause in ("first_progress", "hard_timeout"):
            packet, _ = packet_with_step_answer("u7", raising(CallAborted(cause)))
            full = serialized(packet)
            missing = deepcopy(full)
            del missing["claims"]["u7"]["detail"]
            missing_kind = deepcopy(full)
            del missing_kind["claims"]["u7"]["failure_kind"]
            contradictory = deepcopy(missing)
            contradictory["claims"]["u7"]["failure_kind"] = wire_receipt["failure_kind"]
            non_null_detail = deepcopy(full)
            non_null_detail["claims"]["u7"]["detail"] = "fictional note"
            unrelated = deepcopy(full)
            unrelated["claims"]["u4"] = unrelated_receipt
            unrelated["degraded"].append("u4")
            unrelated["causes"].append("refusal")

            for name, record, declared, want in (
                ("complete", full, True, "passed"),
                ("detail omitted", missing, True, "unobserved"),
                ("kind omitted", missing_kind, True, "unobserved"),
                ("non-null detail", non_null_detail, True, "unobserved"),
                ("undeclared timeout", missing, False, "passed"),
                ("unrelated refusal detail omitted", unrelated, True, "passed"),
                ("provider kind survives omission", contradictory, True, "failed"),
                ("wrong recorded cause", serialized(wire), True, "failed"),
            ):
                with self.subTest(cause=cause, receipt=name):
                    expect = {"route": "triage_review", "degraded": record["degraded"]}
                    if declared:
                        expect["abstained"] = {"u7": {"cause": cause}}
                    sample = authored(label, expect, {"u1": {"campus_relevant": True}}, record)
                    status, rows = run_grade([sample])
                    self.assertEqual(status, 1)
                    row = rows[label]
                    self.assertEqual({key: row[key] for key in ("passed", "failed", "unobserved")},
                                     {key: int(key == want) for key in ("passed", "failed", "unobserved")})
                    self.assertEqual(row["measured"], int(want != "unobserved"))
