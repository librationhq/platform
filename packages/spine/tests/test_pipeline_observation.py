"""Drive run_pipeline with fictional responses, then reconcile its returned packet."""
from copy import deepcopy
import json
import unittest

from evals.tranche.pipeline_observation import reconcile_observation
from packages.spine.tests.fictional_pipeline import pipeline_packet
from packages.spine.understand.contracts import Abstained, CLAIM_TYPES


def serialized(packet):
    return json.loads(json.dumps({
        **packet, "claims": {step: claim.model_dump(mode="json") for step, claim in packet["claims"].items()},
    }))


class PipelineObservationTest(unittest.TestCase):
    def test_noncampus_gate_requires_triage_even_if_publication_is_missing(self):
        packet, called = pipeline_packet("noncampus")
        self.assertEqual(called, ["u1"])
        self.assertEqual(list(packet["claims"]), ["u1"])
        self.assertEqual(packet["route"], "triage_review")
        result = reconcile_observation(packet)
        self.assertIs(result.status, True)
        self.assertEqual(result.path, "u1_gated")

        packet = serialized(packet)
        del packet["route"]
        partial = reconcile_observation(packet)
        self.assertIs(partial.status, None)
        self.assertIsNone(partial.route)
        self.assertEqual(partial.required_route, "triage_review")

        packet["route"] = "continue"
        impossible = reconcile_observation(packet)
        self.assertIs(impossible.status, False)
        self.assertEqual(impossible.route, "continue")
        self.assertEqual(impossible.required_route, "triage_review")

    def test_refusal_summary_keeps_the_gate_when_the_u1_receipt_is_missing(self):
        packet, called = pipeline_packet("refusal")
        ordinary, _ = pipeline_packet()
        self.assertEqual(called, ["u1"])
        self.assertEqual(list(packet["claims"]), ["u1"])
        self.assertEqual((packet["route"], packet["degraded"], packet["causes"]),
                         ("triage_review", ["u1"], ["refusal"]))
        packet = serialized(packet)
        self.assertIs(reconcile_observation(packet).status, True)

        del packet["claims"]["u1"]
        partial = reconcile_observation(packet)
        self.assertIs(partial.status, None)
        self.assertEqual(partial.path, "u1_gated")

        packet["claims"]["u2"] = ordinary["claims"]["u2"].model_dump(mode="json")
        self.assertIs(reconcile_observation(packet).status, False)

    def test_budget_stop_cannot_claim_a_provider_failure(self):
        packet, called = pipeline_packet("budget")
        self.assertEqual(called, [])
        self.assertEqual(set(packet["claims"]), set(CLAIM_TYPES))
        self.assertEqual(set(packet["degraded"]), set(CLAIM_TYPES))
        self.assertEqual(packet["causes"], ["spend_ceiling"])
        self.assertTrue(all(claim.failure_kind is None for claim in packet["claims"].values()))
        packet = serialized(packet)
        complete = reconcile_observation(packet)
        self.assertIs(complete.status, True)
        self.assertEqual(complete.path, "budget")

        problem = deepcopy(packet)
        problem["claims"]["u7"]["failure_kind"] = "overloaded_error"
        for key in (None, "degraded", "route", "causes"):
            if key is not None:
                del problem[key]
            with self.subTest(last_summary_removed=key):
                self.assertIs(reconcile_observation(problem).status, False)

        del packet["claims"]["u7"]
        self.assertIs(reconcile_observation(packet).status, None)

    def test_ordinary_packets_accept_structural_skip_and_reconcile_launch_outage(self):
        ordinary, called = pipeline_packet()
        self.assertCountEqual(called, set(CLAIM_TYPES) - {"u5"})
        self.assertEqual((ordinary["route"], ordinary["degraded"], ordinary["causes"]),
                         ("continue", [], []))
        self.assertEqual(ordinary["claims"]["u5"].failure_kind, "no_recall_producer")
        result = reconcile_observation(serialized(ordinary))
        self.assertIs(result.status, True)
        self.assertEqual(result.path, "ordinary")
        self.assertEqual(result.claims["u5"].claim, ordinary["claims"]["u5"])

        failed, called = pipeline_packet("launch_failure")
        self.assertNotIn("u7", called)
        self.assertEqual((failed["route"], failed["degraded"], failed["causes"]),
                         ("triage_review", ["u7"], ["not_dispatched"]))
        self.assertIs(reconcile_observation(failed).status, True)
        failed["causes"] = []
        self.assertIs(reconcile_observation(failed).status, False)
        del failed["claims"]["u7"]
        self.assertIs(reconcile_observation(failed).status, False)

        ordinary["claims"]["u5"] = Abstained(cause="not_dispatched", failure_kind=None)
        self.assertIs(reconcile_observation(ordinary).status, False)
        # A typed claim that omits the kind leaves it unknown, as its record does.
        ordinary["claims"]["u5"] = Abstained(cause="not_dispatched")
        omitted = reconcile_observation(ordinary)
        self.assertEqual((omitted.status, omitted.route, omitted.required_route), (None, "continue", None))

    def test_ordinary_triage_can_require_taxonomy_context(self):
        packet, _ = pipeline_packet("nonrouting_leaf")
        self.assertEqual((packet["route"], packet["degraded"], packet["causes"]),
                         ("triage_review", [], []))
        result = reconcile_observation(packet)
        self.assertIs(result.status, True)
        self.assertIsNone(result.required_route)

        del packet["route"]
        partial = reconcile_observation(packet)
        self.assertIs(partial.status, None)
        self.assertIsNone(partial.required_route)


    def test_observed_u3_evidence_can_require_triage_with_another_field_missing(self):
        packet, _ = pipeline_packet("no_match")
        observation = serialized(packet)
        u3 = observation["claims"]["u3"]
        del u3["no_match"]

        partial = reconcile_observation(observation)
        self.assertIs(partial.status, None)
        self.assertIsNone(partial.required_route)

        u3["no_match"] = True
        del u3["candidates"]
        partial = reconcile_observation(observation)
        self.assertIs(partial.status, None)
        self.assertEqual(partial.required_route, "triage_review")
        observation["route"] = "continue"
        self.assertIs(reconcile_observation(observation).status, False)

    def test_u5_skip_kind_can_be_missing_without_a_recorded_outage(self):
        packet, _ = pipeline_packet()
        observation = serialized(packet)
        skip = observation["claims"]["u5"]
        del skip["failure_kind"]

        partial = reconcile_observation(observation)
        self.assertIs(partial.status, None)
        self.assertIsNone(partial.required_route)

        skip["failure_kind"] = None
        self.assertIs(reconcile_observation(observation).status, False)

    def test_run_ids_show_a_seal_without_proving_dispatch(self):
        budget, called = pipeline_packet("budget")
        self.assertEqual(called, [])
        self.assertEqual(set(budget["runs"]), set(CLAIM_TYPES))
        self.assertIs(reconcile_observation(budget).status, True)

        partial = reconcile_observation({"runs": {"u2": budget["runs"]["u2"]}})
        self.assertIs(partial.status, None)
        self.assertIsNone(partial.path)

        stopped, _ = pipeline_packet("noncampus")
        stopped["runs"]["u2"] = None
        self.assertIs(reconcile_observation(stopped).status, True)


    def test_returned_receipts_preserve_native_defaults_and_serialized_omissions(self):
        native, _ = pipeline_packet()
        self.assertNotIn("no_match", native["claims"]["u3"].model_fields_set)
        complete = reconcile_observation(native)
        self.assertIs(complete.status, True)
        self.assertIs(complete.claims["u3"].as_record()["no_match"], False)

        recorded = serialized(native)
        del recorded["claims"]["u3"]["candidates"]
        partial = reconcile_observation(recorded)
        self.assertNotIn("candidates", partial.claims["u3"].observed_fields)
        self.assertIn("no_match", partial.claims["u3"].observed_fields)
        self.assertIs(partial.claims["u3"].as_record()["no_match"], False)

        with self.subTest(form="public receipts"):
            reread = reconcile_observation({**recorded, "claims": dict(partial.claims)})
            self.assertEqual((reread.status, reread.required_route), (None, None))
        with self.subTest(form="JSON"):
            claims = {step: receipt.as_record() for step, receipt in partial.claims.items()}
            self.assertEqual(claims, recorded["claims"])
            reread = reconcile_observation(json.loads(json.dumps({**recorded, "claims": claims})))
            self.assertEqual((reread.status, reread.required_route), (None, None))

    def test_observed_budget_failure_wins_over_missing_other_metadata(self):
        stopped, _ = pipeline_packet("budget")
        recorded = serialized(stopped)
        del recorded["claims"]["u7"]["detail"]
        recorded["claims"]["u8"]["failure_kind"] = "overloaded_error"

        incompatible = reconcile_observation(recorded)
        self.assertIs(incompatible.status, False)
        self.assertNotIn("detail", incompatible.claims["u7"].as_record())
        self.assertIsNone(incompatible.claims["u8"].as_record()["detail"])

        recorded["claims"]["u8"]["failure_kind"] = None
        partial = reconcile_observation(recorded)
        self.assertIs(partial.status, None)
        self.assertEqual(partial.required_route, "triage_review")

    def test_a_downstream_seal_needs_separate_evidence_to_identify_its_branch(self):
        ordinary, _ = pipeline_packet()
        downstream_only = {"runs": {"u2": ordinary["runs"]["u2"]}}
        self.assertIsNone(reconcile_observation(downstream_only).path)

        # A published empty cause list also excludes the budget branch.
        ordinary_partial = reconcile_observation({**downstream_only, "causes": []})
        self.assertEqual((ordinary_partial.status, ordinary_partial.path), (None, "ordinary"))
        self.assertIsNone(ordinary_partial.required_route)

        budget, _ = pipeline_packet("budget")
        budget_partial = reconcile_observation({
            "runs": downstream_only["runs"], "causes": budget["causes"],
        })
        self.assertEqual((budget_partial.status, budget_partial.path), (None, "budget"))
        self.assertEqual(budget_partial.required_route, "triage_review")
