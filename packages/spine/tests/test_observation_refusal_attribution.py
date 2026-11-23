"""Attack witness for #804 at c04fd4a9: a refusal cannot also report a provider connection failure (fictional)."""
from copy import deepcopy
import unittest

from evals.tranche.pipeline_observation import reconcile_observation
from packages.spine.tests.test_observation_receipt_evidence import packet_with_step_answer
from packages.spine.tests.test_pipeline_observation import serialized
from packages.spine.understand.client import CallAborted
from packages.spine.understand.contracts import Abstained


def typed_refusal(_answer):
    """What the provider hands back once transport completed with a native refusal."""
    return Abstained(cause="refusal")


def aborted_refusal(_answer):
    """What the streaming client raises when its watchdog reads a refusal."""
    raise CallAborted("refusal")


class ObservationRefusalAttributionTest(unittest.TestCase):
    def test_a_refusal_cannot_report_a_provider_connection_failure(self):
        for producer in (typed_refusal, aborted_refusal):
            native, called = packet_with_step_answer("u4", producer)
            self.assertIn("u4", called)
            recorded = serialized(native)
            refused = recorded["claims"]["u4"]
            self.assertEqual((refused["cause"], refused["failure_kind"], refused["detail"]),
                             ("refusal", None, None))
            self.assertEqual((recorded["route"], recorded["degraded"], recorded["causes"]),
                             ("triage_review", ["u4"], ["refusal"]))
            self.assertIs(reconcile_observation(recorded).status, True)
            for kind, detail in (("connection_error", "provider:connection_error"),
                                 (None, "ConnectionRefusedError")):
                with self.subTest(producer=producer.__name__, failure_kind=kind, detail=detail):
                    claimed = deepcopy(recorded)
                    claimed["claims"]["u4"].update(failure_kind=kind, detail=detail)
                    result = reconcile_observation(claimed)
                    self.assertEqual((result.status, result.route, result.required_route),
                                     (False, "triage_review", "triage_review"))


if __name__ == "__main__":
    unittest.main()
