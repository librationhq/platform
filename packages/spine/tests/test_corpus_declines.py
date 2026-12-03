"""Structural provider inputs for the two admitted low-confidence examples."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import psycopg

from packages.spine.tests import corpus_harness as H
from packages.spine.tests import db_util
from packages.spine.tests.test_corpus import _case
from packages.spine.understand.contracts import Abstained, CLAIM_TYPES
from packages.spine.understand.pipeline import _needs_an_operator
from packages.spine.understand.runs import parse_response


DECLINES = {"wc.garble.decline.01": "u1", "wc.u4.low_confidence.01": "u4"}


def inputs():
    corpus = json.loads((H.CORPUS / "worst_case_v0.json").read_text())
    cases = {case["id"]: case for case in corpus["cases"] if case["id"] in DECLINES}
    for case_id, step in DECLINES.items():
        case = cases[case_id]
        H.validate(case)
        yield case, step


def misdeclared(case, step):
    return {**case, "expect": {"route": "continue", "degraded": [],
                               "abstained": {step: {"cause": "invalid_output"}}}}


class DeclineInputs(unittest.TestCase):
    def test_each_script_supplies_a_native_decline_independent_of_the_verdict(self):
        for case, step in inputs():
            with self.subTest(case=case["id"]):
                def answer(fixture):
                    return H.scripted(fixture)(step, H.prompts_for(fixture)[step], lambda: None)

                raw = answer(case)
                self.assertEqual(raw, answer(misdeclared(case, step)))
                self.assertEqual(set(raw), {"abstained", "cause", "detail"})
                self.assertIs(raw["abstained"], True)
                self.assertTrue(raw["detail"].strip())
                parsed = parse_response(step, raw)
                self.assertIsInstance(parsed, Abstained)
                self.assertEqual(parsed.cause, "low_confidence")
                self.assertTrue(_needs_an_operator({step: parsed}, {}))

                # The historic expectation alone must still produce the ordinary scaffold.
                original = case.copy()
                del original["scripted_low_confidence"]
                healthy = parse_response(step, answer(original))
                self.assertIsInstance(healthy, CLAIM_TYPES[step])
                self.assertFalse(_needs_an_operator({step: healthy}, {}))

    def test_loader_admits_later_scripts_only_when_the_u1_response_opens_the_gate(self):
        later_steps = ("u2", "u3", "u4", "u6", "u7", "u8")
        with TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "ordinary.json"
            for step in later_steps:
                for relevance in (True, False, None):
                    with self.subTest(step=step, campus_relevant=relevance):
                        case = _case(scripted_low_confidence=step)
                        case["expect_model"]["u1"]["campus_relevant"] = relevance
                        if relevance is None:
                            # An off-contract U1 answer produces a native abstention.
                            case["expect"]["abstained"] = {"u1": {"cause": "invalid_output"}}
                        path.write_text(json.dumps({"cases": [case]}))
                        if relevance is True:
                            loaded, = H.load(root)
                            reply = H.scripted(loaded)(step, H.prompts_for(loaded)[step], lambda: None)
                            self.assertEqual(parse_response(step, reply).cause, "low_confidence")
                        else:
                            with self.assertRaisesRegex(H.DefectiveCase, f"{step}.*[uU]1"):
                                H.load(root)

    def test_unusable_scripts_do_not_quietly_become_claims(self):
        for case, step in inputs():
            with self.subTest(case=case["id"]):
                with self.assertRaisesRegex(H.DefectiveCase, "scripted_low_confidence"):
                    H.validate({**case, "scripted_low_confidence": "unknown step"})
                with self.assertRaisesRegex(H.DefectiveCase, "scripted_low_confidence"):
                    H.validate({**case, "expect_model": {**case["expect_model"],
                                                         step: {"confidence": 0.8}}})


class DeclineRoutes(unittest.TestCase):
    def test_the_pipeline_routes_each_decline_and_rejects_a_misdeclared_result(self):
        db_util.start_db()
        self.addCleanup(db_util.stop_db)
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (db_util.TENANT,))
            for case, step in inputs():
                with self.subTest(case=case["id"]):
                    card_id, = conn.execute(
                        "INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id",
                        (db_util.TENANT,)).fetchone()
                    wrong = misdeclared(case, step)
                    observed = H.run(conn, wrong, tenant_id=db_util.TENANT, card_id=str(card_id))
                    self.assertEqual(H.disagreements(case, observed), [])
                    self.assertEqual(observed["route"], "triage_review")
                    self.assertEqual(observed["degraded"], [step])
                    self.assertEqual(observed["claims"][step].cause, "low_confidence")
                    mismatches = H.disagreements(wrong, observed)
                    for field in ("route", "degraded", "cause"):
                        self.assertTrue(any(field in msg for msg in mismatches), mismatches)
