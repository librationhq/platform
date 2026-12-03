"""Public CLI witnesses for the pipeline's whole-pass branches, using wholly invented observations.

Each record is the shape the runner seals (`pipeline.run_pipeline`): the
pre-dispatch spending stop seals all eight steps, a failed launch publishes
`not_dispatched` beside the structural U5 skip, and the U1 gate stops after U1.
"""
import copy
import unittest

from packages.spine.tests.test_offline_recorded_judgments import case, run_grade

STEPS = ["u1", "u2", "u3", "u4", "u5", "u6", "u7", "u8"]


def bare(cause, **fields):
    return {"abstained": True, "cause": cause, "failure_kind": None, "detail": None, **fields}


def grade(label, expect, record, model=None, others=None):
    """Three trials of `record`, or `record` then each of `others` as later trials."""
    sample = case(f"fictional-{label}", label)
    sample["expect"] = expect
    if model is not None:
        sample["expect_model"] = model
    records = [record, *others] if others is not None else [record] * 3
    sample["observations"] = [dict(copy.deepcopy(item), model_id="fixture", trial=t)
                              for t, item in enumerate(records, 1)]
    status, rows = run_grade([sample])
    assert status == 1, status
    return next(mark for mark in ("passed", "failed", "unobserved") if rows[label][mark])


def ordinary():
    record = copy.deepcopy(case("fictional-template", "u1.ordinary_relevant")["observations"][0])
    record["claims"]["u5"] = bare("not_dispatched", failure_kind="no_recall_producer",
                                  detail="no candidate list was available")
    return {key: value for key, value in record.items() if key not in ("trial", "model_id")}


class WholePass(unittest.TestCase):
    def test_the_spending_stop_is_not_a_u1_gate(self):
        stop = {"route": "triage_review", "degraded": STEPS, "causes": ["spend_ceiling"],
                "claims": {step: bare("spend_ceiling") for step in STEPS}}
        expect = {"route": "triage_review", "degraded": STEPS,
                  "abstained": {step: {"cause": "spend_ceiling"} for step in STEPS}}
        self.assertEqual(grade("composer.model_down", expect, stop, model={}), "passed")
        self.assertEqual(grade("composer.model_down", {**expect, "route": "continue"}, stop, model={}), "failed")
        for field, value in (("failure_kind", "overloaded_error"), ("detail", "Fictional detail.")):
            with self.subTest(contradicted=field):
                wired = copy.deepcopy(stop)
                wired["claims"]["u7"][field] = value
                self.assertEqual(grade("composer.model_down", expect, wired, model={}), "failed")

    def test_a_spending_stop_missing_its_attribution_is_unobserved(self):
        stop = {"route": "triage_review", "degraded": STEPS, "causes": ["spend_ceiling"],
                "claims": {step: bare("spend_ceiling") for step in STEPS}}
        expect = {"route": "triage_review", "degraded": STEPS,
                  "abstained": {step: {"cause": "spend_ceiling"} for step in STEPS}}
        for step, field in (("u7", "failure_kind"), ("u7", "detail"), ("u3", "failure_kind"), ("u3", "detail")):
            with self.subTest(step=step, omitted=field):
                partial = copy.deepcopy(stop)
                del partial["claims"][step][field]
                self.assertEqual(grade("composer.model_down", expect, partial, model={}), "unobserved")
                # An independently observed contradiction still counts.
                partial["route"] = "continue"
                self.assertEqual(grade("composer.model_down", expect, partial, model={}), "failed")

    def test_a_spending_stop_missing_a_whole_receipt_is_unobserved(self):
        stop = {"route": "triage_review", "degraded": STEPS, "causes": ["spend_ceiling"],
                "claims": {step: bare("spend_ceiling") for step in STEPS}}
        # The author names only U7's abstention; the stop still seals all eight steps.
        expect = {"route": "triage_review", "degraded": STEPS, "abstained": {"u7": {"cause": "spend_ceiling"}}}
        self.assertEqual(grade("u7.invalid_or_abstain", expect, stop, model={}), "passed")
        for kept in ([step for step in STEPS if step != "u3"], ["u1", "u5", "u7"]):
            with self.subTest(receipts=kept):
                partial = copy.deepcopy(stop)
                partial["claims"] = {step: partial["claims"][step] for step in kept}
                self.assertEqual(grade("u7.invalid_or_abstain", expect, partial, model={}), "unobserved")
                # A measured contradiction in another trial still fails the case.
                contradicted = {**copy.deepcopy(stop), "route": "continue"}
                self.assertEqual(grade("u7.invalid_or_abstain", expect, partial, model={},
                                       others=[partial, contradicted]), "failed")

    def test_an_open_breaker_records_its_null_kind_and_detail(self):
        gate = {"route": "triage_review", "degraded": ["u1"], "causes": ["breaker_open"],
                "claims": {"u1": bare("breaker_open")}}
        downstream = ordinary()
        stopped = ["u2", "u3", "u4", "u6", "u7", "u8"]
        downstream.update(route="triage_review", degraded=stopped, causes=["breaker_open"])
        downstream["claims"].update({step: bare("breaker_open") for step in stopped})
        omitted = object()
        for name, record, step, expect, model in (
                ("U1 gate", gate, "u1", {"route": "triage_review", "degraded": ["u1"],
                                         "abstained": {"u1": {"cause": "breaker_open"}}}, {}),
                ("downstream", downstream, "u7", {"route": "triage_review", "degraded": stopped,
                                                  "abstained": {"u7": {"cause": "breaker_open"}}},
                 {"u1": {"campus_relevant": True}})):
            for fields, route, mark in (({}, None, "passed"),
                                        ({"failure_kind": omitted}, None, "unobserved"),
                                        ({"detail": omitted}, None, "unobserved"),
                                        ({"failure_kind": "overloaded_error"}, None, "failed"),
                                        ({"detail": "Fictional detail."}, None, "failed"),
                                        ({}, "continue", "failed"),
                                        ({"detail": omitted}, "continue", "failed")):
                with self.subTest(breaker=name, fields=list(fields), route=route):
                    recorded = copy.deepcopy(record)
                    for field, value in fields.items():
                        if value is omitted:
                            del recorded["claims"][step][field]
                        else:
                            recorded["claims"][step][field] = value
                    if route is not None:
                        recorded["route"] = route
                    self.assertEqual(grade("composer.model_down", expect, recorded, model), mark)

    def test_an_open_breaker_missing_a_degraded_receipt_is_unobserved(self):
        # The breaker opens after U2's provider error: the cause list names both,
        # and does not say which degraded step either one sealed.
        mixed = ordinary()
        stopped = ["u2", "u3", "u4", "u6", "u7", "u8"]
        mixed.update(route="triage_review", degraded=stopped, causes=["breaker_open", "transport_error"])
        mixed["claims"].update({step: bare("breaker_open") for step in stopped[1:]})
        mixed["claims"]["u2"] = bare("transport_error", failure_kind="overloaded_error",
                                     detail="provider:overloaded_error")
        expect = {"route": "triage_review", "degraded": stopped, "abstained": {"u7": {"cause": "breaker_open"}}}
        model = {"u1": {"campus_relevant": True}}
        self.assertEqual(grade("composer.model_down", expect, mixed, model), "passed")
        for kept in ([step for step in STEPS if step != "u2"], [step for step in STEPS if step != "u6"],
                     ["u1", "u5", "u7"]):
            with self.subTest(receipts=kept):
                partial = copy.deepcopy(mixed)
                partial["claims"] = {step: partial["claims"][step] for step in kept}
                self.assertEqual(grade("composer.model_down", expect, partial, model), "unobserved")
                # A measured contradiction in another trial still fails the case.
                self.assertEqual(grade("composer.model_down", expect, partial, model,
                                       others=[partial, {**mixed, "route": "continue"}]), "failed")

    def test_a_failed_launch_publishes_its_outage_beside_the_structural_skip(self):
        outage = ordinary()
        outage.update(route="triage_review", degraded=["u7"], causes=["not_dispatched"])
        outage["claims"]["u7"] = bare("not_dispatched")
        expect = {"route": "triage_review", "degraded": ["u7"], "abstained": {"u7": {"cause": "not_dispatched"}}}
        self.assertEqual(grade("u5.structural_skip", expect, outage), "passed")
        for field, mark in (("failure_kind", "unobserved"), ("detail", "passed")):
            with self.subTest(omitted=field):
                partial = copy.deepcopy(outage)
                del partial["claims"]["u7"][field]
                # Without its kind, the launch failure is not told from the structural skip.
                self.assertEqual(grade("u5.structural_skip", expect, partial), mark)
        for field, value in (("failure_kind", "overloaded_error"), ("detail", "Fictional detail.")):
            with self.subTest(contradicted=field):
                wired = copy.deepcopy(outage)
                wired["claims"]["u7"][field] = value
                self.assertEqual(grade("u5.structural_skip", expect, wired), "failed")
        outage["causes"] = []
        self.assertEqual(grade("u5.structural_skip", expect, outage), "failed")

    def test_the_u1_gate_admits_no_downstream_receipt(self):
        gate = ordinary()
        gate["claims"] = {"u1": {**gate["claims"]["u1"], "campus_relevant": False}}
        gate["route"] = "triage_review"
        expect = {"route": "triage_review", "degraded": []}
        model = {"u1": {"campus_relevant": False}}
        self.assertEqual(grade("u1.not_campus", expect, gate, model), "passed")
        downstream = copy.deepcopy(gate)
        downstream["claims"]["u2"] = {"confidence": 0.85, "rationale": "Fictional test record.",
                                      "leaf": "access.entrance"}
        self.assertEqual(grade("u1.not_campus", expect, downstream, model), "failed")

    def test_an_unobserved_skip_kind_is_not_a_contradiction(self):
        expect = {"route": "continue", "degraded": []}
        for field, value, mark in (("failure_kind", None, "unobserved"), ("detail", None, "passed"),
                                   ("detail", "null", "failed"), ("detail", "Fictional detail.", "failed")):
            with self.subTest(field=field, recorded=value):
                record = ordinary()
                if value is None:
                    del record["claims"]["u5"][field]
                else:
                    record["claims"]["u5"][field] = None if value == "null" else value
                self.assertEqual(grade("u1.ordinary_relevant", expect, record), mark)

    def test_partial_u3_omitting_candidates_or_no_match_fails_closed(self):
        expect = {"route": "continue", "degraded": []}
        full_u3 = {
            "confidence": 0.9,
            "rationale": "Fictional graph match.",
            "graph_release_ref": "example-graph-v1",
            "candidates": [{"entity_ref": "example-lamp", "rank": 1, "score": 0.95}],
            "no_match": False,
        }
        complete = ordinary()
        complete["claims"]["u3"] = dict(full_u3)
        self.assertEqual(grade("u1.ordinary_relevant", expect, complete), "passed")

        for omitted in (("candidates",), ("no_match",), ("candidates", "no_match")):
            with self.subTest(omitted=omitted):
                partial = ordinary()
                partial["claims"]["u3"] = {k: v for k, v in full_u3.items() if k not in omitted}
                self.assertEqual(grade("u1.ordinary_relevant", expect, partial), "unobserved")
                # An independently observed contradiction still fails the case.
                partial["route"] = "triage_review"
                self.assertEqual(grade("u1.ordinary_relevant", expect, partial), "failed")

        # Omitting `candidates` while recording `no_match=True` still contradicts route="continue".
        contradicted = ordinary()
        contradicted["claims"]["u3"] = {
            "confidence": 0.9,
            "rationale": "Fictional no-match.",
            "graph_release_ref": "example-graph-v1",
            "no_match": True,
        }
        self.assertEqual(grade("u1.ordinary_relevant", expect, contradicted), "failed")


if __name__ == "__main__":
    unittest.main()
