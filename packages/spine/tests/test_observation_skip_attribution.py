"""Reconcile recorded reasons for fictional steps that never left the runner."""
from copy import deepcopy
import unittest

from evals.tranche.pipeline_observation import reconcile_observation
from packages.spine.tests.test_observation_receipt_evidence import packet_with_step_answer
from packages.spine.tests.test_pipeline_observation import pipeline_packet, serialized


class ObservationSkipAttributionTest(unittest.TestCase):
    def test_missing_launch_failure_kind_leaves_consistency_unknown(self):
        native, called = pipeline_packet("launch_failure")
        self.assertNotIn("u7", called)
        self.assertEqual(native["degraded"], ["u7"])
        recorded = serialized(native)
        genuine = recorded["claims"]["u7"]
        self.assertEqual((genuine["cause"], genuine["failure_kind"]), ("not_dispatched", None))
        self.assertIs(reconcile_observation(recorded).status, True)

        wrong = deepcopy(recorded)
        wrong["claims"]["u7"]["failure_kind"] = recorded["claims"]["u5"]["failure_kind"]
        self.assertIs(reconcile_observation(wrong).status, False)

        # Erasing one field from the two records makes them identical.
        del wrong["claims"]["u7"]["failure_kind"]
        del genuine["failure_kind"]
        self.assertEqual(recorded, wrong)
        compact = native["claims"]["u7"].model_dump(mode="json", exclude_unset=True)
        self.assertNotIn("failure_kind", compact)
        for form, receipt in (("missing one field", genuine), ("compact JSON", compact)):
            with self.subTest(form=form):
                recorded["claims"]["u7"] = receipt
                result = reconcile_observation(recorded)
                self.assertEqual(result.claims["u7"].as_record(), receipt)
                self.assertEqual((result.status, result.route, result.required_route),
                                 (None, "triage_review", "triage_review"))

    def test_ordinary_structural_skip_cannot_report_a_wire_failure(self):
        def offline(_answer):
            raise ConnectionRefusedError("fictional provider connection")

        wire_failure, called = packet_with_step_answer("u7", offline)
        self.assertIn("u7", called)
        transport = wire_failure["claims"]["u7"]
        self.assertEqual((transport.cause, transport.detail),
                         ("transport_error", "ConnectionRefusedError"))

        native, called = pipeline_packet()
        self.assertNotIn("u5", called)
        skipped = native["claims"]["u5"]
        self.assertEqual((skipped.cause, skipped.failure_kind),
                         ("not_dispatched", "no_recall_producer"))
        self.assertNotEqual(skipped.detail, transport.detail)
        self.assertIs(reconcile_observation(native).status, True)
        for form in ("native", "json"):
            with self.subTest(form=form):
                if form == "native":
                    packet = {**native, "claims": dict(native["claims"])}
                    packet["claims"]["u5"] = skipped.model_copy(update={"detail": transport.detail})
                else:
                    packet = serialized(native)
                    packet["claims"]["u5"]["detail"] = transport.detail
                result = reconcile_observation(packet)
                self.assertEqual(result.claims["u5"].as_record()["detail"], transport.detail)
                self.assertIs(result.status, False)
