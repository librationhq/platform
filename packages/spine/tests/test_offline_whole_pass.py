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


def grade(label, expect, record, model=None):
    sample = case(f"fictional-{label}", label)
    sample["expect"] = expect
    if model is not None:
        sample["expect_model"] = model
    sample["observations"] = [dict(copy.deepcopy(record), model_id="fixture", trial=t) for t in (1, 2, 3)]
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


if __name__ == "__main__":
    unittest.main()
