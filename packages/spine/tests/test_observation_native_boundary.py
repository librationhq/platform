"""Tell the runner's own fictional results apart from typed claims rebuilt from their records (#800)."""
import copy
import json
import pickle
import unittest

from evals.tranche.pipeline_observation import reconcile_observation
from packages.spine.tests.test_observation_breaker_attribution import breaker_packet
from packages.spine.tests.test_observation_receipt_evidence import packet_with_step_answer
from packages.spine.tests.test_pipeline_observation import pipeline_packet, serialized
from packages.spine.understand.contracts import EntityCandidate, evaluated_fields


def reading(packet):
    result = reconcile_observation(packet)
    return result.status, result.route, result.required_route, result.path


def rebuilt(claim):
    """The typed claim a compact record of `claim` gives back."""
    return type(claim).model_validate(claim.model_dump(mode="json", exclude_unset=True), strict=True)


def offline(_answer):
    raise ConnectionRefusedError("fictional provider connection")


class NativeBoundaryTest(unittest.TestCase):
    def test_the_runners_own_packets_keep_their_one_argument_reading(self):
        packets = {mode: pipeline_packet(mode)[0] for mode in (
            "ordinary", "budget", "launch_failure", "refusal", "noncampus", "nonrouting_leaf", "no_match")}
        packets["breaker"] = breaker_packet()[0]
        packets["transport"] = packet_with_step_answer("u7", offline)[0]
        self.assertEqual(packets["budget"]["claims"]["u7"].model_fields_set, {"cause"})
        self.assertNotIn("no_match", packets["ordinary"]["claims"]["u3"].model_fields_set)
        for mode, packet in packets.items():
            with self.subTest(mode=mode):
                for claim in packet["claims"].values():
                    self.assertEqual(evaluated_fields(claim), type(claim).model_fields.keys())
                self.assertIs(reconcile_observation(packet).status, True)
                self.assertEqual(reading(packet), reading(serialized(packet)))

    def test_replay_keeps_an_omitted_field_apart_from_an_explicit_null_in_every_form(self):
        for mode, step, field in (("budget", "u7", "failure_kind"), ("ordinary", "u5", "failure_kind"),
                                  ("ordinary", "u3", "no_match"), ("breaker", "u7", "failure_kind")):
            native = breaker_packet()[0] if mode == "breaker" else pipeline_packet(mode)[0]
            for omitted in (True, False):
                record = serialized(native)
                if omitted:
                    del record["claims"][step][field]
                first = reconcile_observation(record)
                receipts = dict(first.claims)
                forms = {
                    "mapping": record,
                    "receipts": {**record, "claims": receipts},
                    "receipt JSON": json.loads(json.dumps(
                        {**record, "claims": {s: e.as_record() for s, e in receipts.items()}})),
                    "typed views": {**record, "claims": {s: e.claim for s, e in receipts.items()}},
                    "validated models": {**record, "claims": {
                        s: type(e.claim).model_validate(e.as_record(), strict=True) for s, e in receipts.items()}},
                }
                for form, packet in forms.items():
                    with self.subTest(mode=mode, step=step, omitted=omitted, form=form):
                        result = reconcile_observation(packet)
                        self.assertIs(result.status, None if omitted else True)
                        self.assertEqual(field in result.claims[step].observed_fields, not omitted)

    def test_a_reconstructed_claim_in_a_live_packet_is_read_as_its_record(self):
        for mode, step in (("budget", "u7"), ("ordinary", "u3"), ("breaker", "u7"), ("launch_failure", "u7")):
            live = breaker_packet()[0] if mode == "breaker" else pipeline_packet(mode)[0]
            native = live["claims"][step]
            compact = rebuilt(native)
            full = type(native).model_validate(native.model_dump(mode="json"), strict=True)
            with self.subTest(mode=mode, step=step):
                self.assertEqual(compact, native)
                self.assertEqual(evaluated_fields(compact), frozenset())
                self.assertIs(reconcile_observation(live).status, True)
                replaced = reconcile_observation({**live, "claims": {**live["claims"], step: compact}})
                self.assertIs(replaced.status, None)
                self.assertEqual((replaced.route, replaced.required_route),
                                 (live["route"], reconcile_observation(live).required_route))
                self.assertIs(reconcile_observation({**live, "claims": {**live["claims"], step: full}}).status, True)
                loaded = pickle.loads(pickle.dumps({**live, "claims": {**live["claims"], step: compact}}))
                self.assertIs(reconcile_observation(loaded).status, None)
                self.assertIs(reconcile_observation(pickle.loads(pickle.dumps(live))).status, True)

    def test_copies_of_a_result_keep_what_the_runner_evaluated(self):
        for mode in ("ordinary", "budget"):
            live, _ = pipeline_packet(mode)
            as_records = {**live, "claims": {s: rebuilt(c) for s, c in live["claims"].items()}}
            with self.subTest(mode=mode):
                self.assertIs(reconcile_observation(live).status, True)
                self.assertIs(reconcile_observation(as_records).status, None)
                self.assertIs(reconcile_observation(pickle.loads(pickle.dumps(as_records))).status, None)
                for form, copied in (
                    ("shallow", copy.copy(live)),
                    ("claims dict", {**live, "claims": dict(live["claims"])}),
                    ("deep", copy.deepcopy(live)),
                    ("pickle", pickle.loads(pickle.dumps(live))),
                    ("copied claims", {**live, "claims": {s: copy.copy(c) for s, c in live["claims"].items()}}),
                    ("model_copy", {**live, "claims": {s: c.model_copy() for s, c in live["claims"].items()}}),
                    ("deep model_copy", {**live, "claims": {s: c.model_copy(deep=True) for s, c in live["claims"].items()}}),
                    ("full JSON", serialized(live)),
                ):
                    with self.subTest(form=form):
                        self.assertEqual(reading(copied), reading(live))
                        if form != "full JSON":
                            self.assertEqual(copied["claims"], live["claims"])

    def test_mutating_a_candidate_list_changes_values_never_what_was_observed(self):
        live, _ = pipeline_packet()
        first = reconcile_observation(live)
        retained = first.claims["u3"].as_record()
        extra = EntityCandidate(entity_ref="example-gallery-annex-door", rank=2, score=0.5)
        live["claims"]["u3"].candidates.append(extra)
        self.assertIs(reconcile_observation(live).status, True)
        live["claims"]["u3"].candidates.clear()
        self.assertEqual(reading(live), (False, "continue", "triage_review", "ordinary"))
        self.assertEqual(first.claims["u3"].as_record(), retained)
        self.assertEqual(reading({**live, "claims": first.claims}), reading(pipeline_packet()[0]))

        ordinary, _ = pipeline_packet()
        u3 = rebuilt(ordinary["claims"]["u3"])
        u3.candidates.append(extra)
        result = reconcile_observation({**ordinary, "claims": {**ordinary["claims"], "u3": u3}})
        self.assertNotIn("no_match", result.claims["u3"].observed_fields)
        self.assertEqual(result.claims["u3"].as_record()["candidates"][-1]["entity_ref"], extra.entity_ref)
        self.assertIs(result.status, None)

    def test_a_provider_failure_and_a_breaker_stop_before_any_call_stay_apart(self):
        wire, called = packet_with_step_answer("u7", offline)
        self.assertIn("u7", called)
        stopped, called = breaker_packet()
        self.assertEqual(called, ["u1"])
        failure, stop = wire["claims"]["u7"], stopped["claims"]["u7"]
        self.assertEqual((failure.cause, failure.detail), ("transport_error", "ConnectionRefusedError"))
        self.assertEqual((stop.cause, stop.failure_kind, stop.detail), ("breaker_open", None, None))
        self.assertIs(reconcile_observation(wire).status, True)
        self.assertIs(reconcile_observation(stopped).status, True)
        for claimed in (stop.model_copy(update={"detail": failure.detail}),
                        stop.model_copy(update={"failure_kind": "connection_error",
                                                "detail": "provider:connection_error"})):
            with self.subTest(claimed=claimed.model_dump(mode="json", exclude_unset=True)):
                result = reconcile_observation({**stopped, "claims": {**stopped["claims"], "u7": claimed}})
                self.assertEqual((result.status, result.required_route), (False, "triage_review"))
        compact = {**stopped, "claims": {**stopped["claims"], "u7": rebuilt(stop)}}
        self.assertEqual(reading(compact)[:3], (None, "triage_review", "triage_review"))


    def test_a_later_pass_does_not_change_an_earlier_observation_of_its_input(self):
        typed = reconcile_observation({"claims": {"u1": {"cause": "refusal"}}}).claims["u1"].claim
        observation = {"route": "triage_review", "degraded": ["u1"], "causes": ["refusal"],
                       "claims": {"u1": typed}}
        before = reconcile_observation(observation)
        self.assertEqual(before.claims["u1"].observed_fields, {"cause"})

        packet, called = packet_with_step_answer("u1", lambda _answer: typed)
        self.assertEqual(called, ["u1"])
        self.assertEqual(packet["claims"]["u1"], typed)
        self.assertIsNot(packet["claims"]["u1"], typed)
        self.assertEqual(reconcile_observation(packet).claims["u1"].observed_fields,
                         type(typed).model_fields.keys())

        after = reconcile_observation(observation)
        self.assertEqual(after.claims["u1"].observed_fields, {"cause"})
        self.assertEqual(reading(observation), (before.status, before.route, before.required_route, before.path))
        self.assertEqual(after.claims["u1"].as_record(), {"cause": "refusal"})

if __name__ == "__main__":
    unittest.main()
