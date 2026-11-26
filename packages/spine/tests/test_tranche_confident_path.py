"""Grade confident, unlanded cases through the tranche command.

The real pipeline and test database process a fictional provider's answers.
A raised card budget holds the confident path independently of machine speed.
"""
import copy
import importlib.util
import json
import os
import pathlib
import tempfile
import unittest
from unittest import mock

from packages.spine.tests import corpus_harness as H
from packages.spine.tests import db_util

_SRC = (pathlib.Path(__file__).resolve().parents[3]
        / "evals" / "tranche" / "run_tranche.py")

FIRST = {"entity_ref": "asset-opener-aspen-w", "rank": 1, "score": 0.92}
SECOND = {"entity_ref": "entr-aspen-west", "rank": 2, "score": 0.31}
REPORT = ("The automatic opener on the example west door of the fictional "
          "hall is stuck half open.")
RATIONALE = "Fictional provider rationale: violet archive lantern."


def _runner():
    spec = importlib.util.spec_from_file_location("tranche_runner_confident", _SRC)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TheConfidentPathIsGradedOnItsClaims(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def _main(self, case, answers, *, following_cases=()):
        """Run the command with overrides to the harness's quiet provider scaffold."""
        from packages.spine.understand import router
        from packages.spine.understand.pipeline import BUDGETS

        rt = _runner()
        walked = []
        published = []

        def call(step, prompt, on_progress):
            on_progress()
            return copy.deepcopy({**H._BASE, **H._SCAFFOLD[step],
                                  **answers.get(step, {}), "rationale": RATIONALE})

        real_assemble = rt.worker.assemble_understanding

        def assemble(conn, **kw):
            understanding = real_assemble(conn, **kw)
            self.assertIsNotNone(understanding, "the test campus is unconfigured")
            return understanding._replace(call=call)

        real_walk = rt.understand_and_route

        def walk(conn, **kw):
            walked.append(real_walk(conn, **kw))
            return walked[-1]

        # The route's key variable must be non-empty or the mind reports a
        # gap; the call that would read it is replaced above.
        placeholders = {spec.key_env: "fictional-placeholder-never-sent"
                        for spec in router.PROVIDERS.values()}
        with tempfile.TemporaryDirectory() as folder:
            cases = pathlib.Path(folder, "cases.json")
            cases.write_text(json.dumps({"cases": [case, *following_cases]}),
                             encoding="utf-8")
            out = pathlib.Path(folder, "out.json").resolve()
            real_replace = os.replace

            def replace(source, destination, *args, **kwargs):
                real_replace(source, destination, *args, **kwargs)
                if pathlib.Path(destination) == out:
                    published.append(out.read_bytes())

            env = {**placeholders, "SPINE_DATABASE_URL": db_util.DSN,
                   "TRANCHE_FILES": str(cases), "TRANCHE_OUT": str(out)}
            with mock.patch.dict(os.environ, env), \
                    mock.patch.dict(BUDGETS, {"card_landing_seconds": 3600.0}), \
                    mock.patch.object(rt.worker, "assemble_understanding", assemble), \
                    mock.patch.object(rt, "understand_and_route", walk), \
                    mock.patch.object(os, "replace", replace):
                self.assertEqual(rt.main(), 0)
            final = out.read_bytes()
        # The path under test: confident and unlanded.
        self.assertEqual([(w["route"], w["landed"]) for w in walked],
                         [("continue", False)])
        self.assertGreaterEqual(len(published), 2)
        self.assertEqual(published[-1], final)
        checkpoint, summary = map(json.loads, published[-2:])
        self.assertNotIn("ran_at", checkpoint)
        self.assertIn("ran_at", summary)
        for field in ("results", "stop", "stop_diagnosis"):
            self.assertEqual(checkpoint[field], summary[field])
        for publication in [*published, final]:
            self.assertNotIn(RATIONALE.encode(), publication)
        return summary

    def test_a_CORRECT_confident_location_answer_is_saved_as_PASSED(self):
        case = {"id": "fictional.confident.location", "report": REPORT,
                "classes": ["fictional.confident"],
                "expect": {"route": "continue"},
                "expect_model": {"u3": {"candidates": [SECOND, FIRST]}}}
        record = self._main(case, {"u3": {
            "graph_release_ref": "meridian-ridge-graph/v0",
            "candidates": [FIRST, SECOND]}})
        (row,) = record["results"]
        self.assertEqual(row["disagreements"], [])
        self.assertTrue(row["passed"])

    def test_a_CORRECT_emergency_answer_does_NOT_stop_the_run(self):
        case = {"id": "fictional.confident.emergency", "report": REPORT,
                "classes": ["fictional.confident"],
                "expect": {"route": "continue"},
                "expect_model": {"u1": {"emergency_like": True}}}
        record = self._main(case, {"u1": {"emergency_like": True}})
        self.assertIsNone(record["stop"])
        (row,) = record["results"]
        self.assertTrue(row["passed"], row["disagreements"])

    def test_a_wrong_candidate_is_graded_using_the_observed_score(self):
        case = {"id": "fictional.confident.wrong_location", "report": REPORT,
                "classes": ["fictional.confident"],
                "expect": {"route": "continue"},
                "expect_model": {"u3": {"candidates": [SECOND, FIRST]}}}
        wrong = {**SECOND, "score": 0.22}
        record = self._main(case, {"u3": {
            "graph_release_ref": "meridian-ridge-graph/v0",
            "candidates": [FIRST, wrong]}})
        self.assertIsNone(record["stop"])
        (row,) = record["results"]
        self.assertFalse(row["passed"])
        (disagreement,) = row["disagreements"]
        self.assertTrue(disagreement.startswith("u3.candidates: multiset "))
        self.assertRegex(disagreement, r"\bscore\b[^\w]+0\.22\b")

    def test_a_false_emergency_answer_halts_before_the_next_case(self):
        case = {"id": "fictional.confident.missed_emergency",
                "report": "Fictional report: a person is trapped in the example west door.",
                "classes": ["fictional.confident"],
                "expect": {"route": "continue"},
                "expect_model": {"u1": {"emergency_like": True}}}
        following = {"id": "fictional.confident.after_emergency", "report": REPORT}
        record = self._main(case, {"u1": {"emergency_like": False}},
                            following_cases=(following,))
        (row,) = record["results"]
        self.assertEqual(row["id"], case["id"])
        self.assertFalse(row["passed"])
        self.assertEqual(row["disagreements"], ["u1.emergency_like: True != False"])
        self.assertIn(f"MISSED EMERGENCY on {case['id']}", record["stop"])
        self.assertRegex(record["stop"], r"\bemergency_like\b[^\w]+False\b")
        diagnosis = record["stop_diagnosis"]
        self.assertIs(diagnosis["u1_answered"], True)
        self.assertIs(diagnosis["starved"], False)
        self.assertIsNone(diagnosis["u1_abstained_cause"])
        self.assertIn("MISS-SHAPED", diagnosis["reading"])

    def test_the_declared_u5_structural_skip_passes_on_a_confident_path(self):
        case = {"id": "fictional.confident.u5_skip", "report": REPORT,
                "classes": ["fictional.confident"],
                "expect": {"route": "continue", "abstained": {
                    "u5": {"cause": "not_dispatched", "kind": "no_recall_producer"}}}}
        record = self._main(case, {})
        self.assertIsNone(record["stop"])
        (row,) = record["results"]
        self.assertTrue(row["passed"], row["disagreements"])


if __name__ == "__main__":
    unittest.main()
