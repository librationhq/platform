"""Independent fictional record-reconciliation witnesses for PR 798."""
import unittest
from unittest.mock import patch

from evals.tranche.pipeline_observation import reconcile_observation
from packages.spine.tests.test_pipeline_observation import pipeline_packet, serialized
from packages.spine.understand import pipeline
from packages.spine.understand.contracts import Abstained


def packet_with_step_answer(step_name, replace):
    """Keep the real rounds and sealing logic, replacing one scripted provider answer."""
    run = pipeline.run_pipeline

    def with_fictional_answer(conn, *, call, **kwargs):
        def answer(step, prompt, on_progress):
            original = call(step, prompt, on_progress)
            return replace(original) if step == step_name else original

        return run(conn, call=answer, **kwargs)

    with patch.object(pipeline, "run_pipeline", with_fictional_answer):
        return pipeline_packet()


class ObservationReceiptEvidenceTest(unittest.TestCase):
    def test_losing_u3_candidates_does_not_establish_an_empty_result(self):
        identified, _ = pipeline_packet()
        unresolved, _ = packet_with_step_answer(
            "u3", lambda answer: {**answer, "candidates": []}
        )
        self.assertEqual(identified["route"], "continue")
        self.assertEqual(unresolved["route"], "triage_review")
        self.assertTrue(reconcile_observation(identified).status)
        self.assertTrue(reconcile_observation(unresolved).status)

        observations = [serialized(identified), serialized(unresolved)]
        for observation in observations:
            del observation["claims"]["u3"]["candidates"]

        with_no_publication = [
            {key: value for key, value in observation.items() if key != "route"}
            for observation in observations
        ]
        self.assertEqual(with_no_publication[0], with_no_publication[1])
        for observation in [*observations, with_no_publication[0]]:
            published = observation.get("route")
            with self.subTest(published=published):
                result = reconcile_observation(observation)
                self.assertEqual(
                    (result.status, result.route, result.required_route),
                    (None, published, None),
                )

    def test_null_step_receipt_and_omitted_step_receipt_are_both_unobserved(self):
        native, _ = pipeline_packet("refusal")
        observation = serialized(native)
        del observation["claims"]["u1"]
        omitted = reconcile_observation(observation)
        self.assertEqual((omitted.status, omitted.route, omitted.required_route),
                         (None, "triage_review", "triage_review"))
        observation["claims"]["u1"] = None
        missing = reconcile_observation(observation)
        self.assertEqual((missing.status, missing.route, missing.required_route),
                         (omitted.status, omitted.route, omitted.required_route))

    def test_downstream_run_id_still_contradicts_an_observed_u1_stop(self):
        stopped, called = pipeline_packet("noncampus")
        continued, _ = pipeline_packet()
        self.assertEqual(called, ["u1"])
        self.assertEqual(set(stopped["runs"]), {"u1"})
        self.assertTrue(reconcile_observation(stopped).status)
        stopped["runs"]["u2"] = continued["runs"]["u2"]
        self.assertNotIn("u2", stopped["claims"])
        self.assertIs(reconcile_observation(stopped).status, False)

    def test_timeout_requires_null_detail_and_distinguishes_missing_or_incompatible_evidence(self):
        packet, called = packet_with_step_answer(
            "u7", lambda _: Abstained(cause="first_progress"),
        )
        self.assertIn("u7", called)
        self.assertIs(reconcile_observation(packet).status, True)
        recorded = serialized(packet)
        expected = recorded["claims"]["u7"]
        self.assertIs(reconcile_observation(recorded).status, True)

        annotated = {**expected, "detail": "no token in the fixture window"}
        recorded["claims"]["u7"] = annotated
        self.assertIs(reconcile_observation(recorded).status, None)

        for missing in ("failure_kind", "detail"):
            with self.subTest(missing=missing):
                receipt = {key: value for key, value in expected.items() if key != missing}
                recorded["claims"]["u7"] = receipt
                self.assertIs(reconcile_observation(recorded).status, None)

        receipt = {**expected, "failure_kind": "overloaded_error"}
        del receipt["detail"]
        recorded["claims"]["u7"] = receipt
        result = reconcile_observation(recorded)
        self.assertIs(result.status, False)
        self.assertNotIn("detail", result.claims["u7"].observed_fields)

    def test_non_null_detail_never_establishes_refusal_or_deadline_while_transport_stays_true(self):
        def read(claim):
            cause = claim.cause if isinstance(claim, Abstained) else claim["cause"]
            result = reconcile_observation({
                "route": "triage_review", "degraded": ["u1"], "causes": [cause],
                "claims": {"u1": claim},
            })
            self.assertEqual((result.route, result.required_route), ("triage_review", "triage_review"))
            return result.status

        for wire_detail in ("RecursionError", "RuntimeError", "MemoryError"):
            transport = Abstained(cause="transport_error", failure_kind=None, detail=wire_detail)
            self.assertIs(read(transport), True)
            self.assertIs(read(transport.model_dump()), True)

        for missing_transport in (
            Abstained(cause="transport_error"),
            {"cause": "transport_error"},
            {"cause": "transport_error", "failure_kind": "overloaded_error"},
        ):
            with self.subTest(omitted_transport_detail=missing_transport):
                self.assertIs(read(missing_transport), None)

        for empty_detail in (
            None, "", "   ", "\t\n", "\u200b", "\u2800",
            "\u115f", "\u1160", "\u3164", "\uffa0", "\u0301",
        ):
            with self.subTest(contradictory_transport_detail=empty_detail):
                bad_transport = Abstained(cause="transport_error", failure_kind=None, detail=empty_detail)
                self.assertIs(read(bad_transport), False)
                self.assertIs(read(bad_transport.model_dump()), False)

        for cause in ("refusal", "first_progress", "hard_timeout"):
            complete = {"cause": cause, "failure_kind": None, "detail": None}
            self.assertIs(read(Abstained(**complete)), True)
            for non_null_detail in (
                "fictional timing note",
                "RuntimeError",
                "MemoryError",
                "RecursionError",
                "ConnectionRefusedError",
                "provider:rate_limit",
            ):
                with self.subTest(cause=cause, non_null_detail=non_null_detail):
                    self.assertIs(read(Abstained(**{**complete, "detail": non_null_detail})), None)
                    self.assertIs(read({"cause": cause, "detail": non_null_detail}), None)
            for missing in ("failure_kind", "detail"):
                with self.subTest(cause=cause, missing=missing):
                    partial = {key: value for key, value in complete.items() if key != missing}
                    self.assertIs(read(partial), None)
            for fields in (
                {"cause": cause, "failure_kind": "overloaded_error"},
                {**complete, "failure_kind": "overloaded_error"},
            ):
                with self.subTest(cause=cause, contradictory=fields):
                    self.assertIs(read(fields), False)

    def test_budget_stop_cannot_credit_a_recorded_transport_failure_detail(self):
        def offline(_):
            raise ConnectionRefusedError("fictional transport failure")

        failed, called = packet_with_step_answer("u7", offline)
        self.assertIn("u7", called)
        wire_receipt = failed["claims"]["u7"]
        self.assertEqual((wire_receipt.cause, wire_receipt.failure_kind, wire_receipt.detail),
                         ("transport_error", None, "ConnectionRefusedError"))

        stopped, called = pipeline_packet("budget")
        self.assertEqual(called, [])
        self.assertTrue(reconcile_observation(stopped).status)
        observation = serialized(stopped)
        observation["claims"]["u7"]["detail"] = wire_receipt.detail
        self.assertIs(reconcile_observation(observation).status, False)
