"""Round-two observations of missing facts in the public scorer."""
import unittest

from evals.tranche.pipeline_observation import reconcile_observation
from packages.spine.tests.test_pipeline_observation import pipeline_packet, serialized


class ObservationCureEvidenceTest(unittest.TestCase):
    def test_receipts_returned_from_partial_observations_preserve_what_was_observed(self):
        native, _ = pipeline_packet()
        for step, field in (("u3", "candidates"), ("u5", "failure_kind")):
            with self.subTest(step=step, field=field):
                recorded = serialized(native)
                del recorded["claims"][step][field]
                first = reconcile_observation(recorded)
                self.assertEqual((first.status, first.route, first.required_route),
                                 (None, "continue", None))

                # Re-read exactly the receipts made available by the public result.
                second = reconcile_observation({**recorded, "claims": first.claims})
                self.assertEqual((second.status, second.route, second.required_route),
                                 (first.status, first.route, first.required_route))

    def test_erasing_provider_attribution_from_a_budget_receipt_leaves_an_unknown(self):
        stopped, called = pipeline_packet("budget")
        self.assertEqual(called, [])
        self.assertIs(reconcile_observation(stopped).status, True)
        for field, wire_value in (("detail", "ConnectionRefusedError"),
                                  ("failure_kind", "overloaded_error")):
            with self.subTest(field=field):
                compatible = serialized(stopped)
                contradictory = serialized(stopped)
                self.assertIsNone(compatible["claims"]["u7"][field])
                contradictory["claims"]["u7"][field] = wire_value
                self.assertIs(reconcile_observation(compatible).status, True)
                self.assertIs(reconcile_observation(contradictory).status, False)

                del compatible["claims"]["u7"][field]
                del contradictory["claims"]["u7"][field]
                self.assertEqual(compatible, contradictory)
                partial = reconcile_observation(compatible)
                self.assertEqual((partial.status, partial.route, partial.required_route),
                                 (None, "triage_review", "triage_review"))

    def test_downstream_seal_and_nonbudget_cause_together_establish_the_ordinary_path(self):
        packet, _ = pipeline_packet("launch_failure")
        self.assertEqual(packet["causes"], ["not_dispatched"])
        self.assertIn("u7", packet["runs"])
        self.assertEqual(reconcile_observation(packet).path, "ordinary")

        run_only = {"runs": {"u7": packet["runs"]["u7"]}}
        self.assertIsNone(reconcile_observation(run_only).path)
        partial = reconcile_observation({**run_only, "causes": packet["causes"]})
        self.assertEqual((partial.status, partial.route, partial.required_route, partial.path),
                         (None, None, "triage_review", "ordinary"))
