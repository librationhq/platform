"""THE TRANCHE RUNNER'S PUBLIC COMMAND, ON THE CONFIDENT PATH.

Found by the fallback review of #801 (worker judge-801-7d20fcb), driving the
unmodified `main()` of `evals/tranche/run_tranche.py` end to end on head
7d20fcb6. The fault is older than #801, which neither touches nor reaches it;
the same drive on its base 9429c503 gives the same result.

A confident pass that finishes inside the card's landing budget routes
`continue`, and the card does not land. On that path
`walk.understand_and_route` returns `route`, `landed`, `issue_class`,
`entities`, `urgency`, `safety_adjacent` and `outcome`, but no `claims`
(the routed return at the end of `understand_and_route`), and `main()` grades
`walked.get("claims", {})` (`claims = walked.get("claims", {})`). So every
authored field is graded against nothing. A correct answer is saved as a
disagreement. A case that expects `u1.emergency_like` stops the whole run as
a MISSED EMERGENCY even when the model said exactly that, and the record's
diagnosis says U1 "produced no fields at all".

Driven through the real `main()`, the real test database, `seat_the_case`,
`walk.understand_and_route` and `run_pipeline`. Only the provider call is
replaced, by a local scripted double with `corpus_harness.scripted`'s
contract. The card budget is raised for the test so that the card cannot land:
the confident, unlanded path is held by construction, never by the machine's
speed. Fictional data only.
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

    def _main(self, case, answers):
        """The runner's `main()` over one case. The scripted provider answers
        the harness's quiet scaffold, with `answers[step]` laid over it."""
        from packages.spine.understand import router
        from packages.spine.understand.pipeline import BUDGETS

        rt = _runner()
        walked = []

        def call(step, prompt, on_progress):
            on_progress()
            return copy.deepcopy({**H._BASE, **H._SCAFFOLD[step],
                                  **answers.get(step, {})})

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
                        for spec in router.PROVIDERS.values()
                        if not os.environ.get(spec.key_env)}
        with tempfile.TemporaryDirectory() as folder:
            cases = pathlib.Path(folder, "cases.json")
            cases.write_text(json.dumps({"cases": [case]}), encoding="utf-8")
            out = pathlib.Path(folder, "out.json")
            env = {**placeholders, "SPINE_DATABASE_URL": db_util.DSN,
                   "TRANCHE_FILES": str(cases), "TRANCHE_OUT": str(out)}
            with mock.patch.dict(os.environ, env), \
                    mock.patch.dict(BUDGETS, {"card_landing_seconds": 3600.0}), \
                    mock.patch.object(rt.worker, "assemble_understanding", assemble), \
                    mock.patch.object(rt, "understand_and_route", walk):
                self.assertEqual(rt.main(), 0)
            record = json.loads(out.read_text(encoding="utf-8"))
        # The path under test: confident and unlanded.
        self.assertEqual([(w["route"], w["landed"]) for w in walked],
                         [("continue", False)])
        return record

    @unittest.expectedFailure
    def test_a_CORRECT_confident_location_answer_is_saved_as_PASSED(self):
        """EXPECTED_FAILURE: The tranche runner grades the claims the pipeline sealed when a confident pass routes `continue` without landing (the walk's routed return carries `claims`, or `main()` reads them from the pass).
        EXPECTED_FAILURE_PATH: evals/tranche/run_tranche.py
        EXPECTED_FAILURE_PATH: packages/spine/walk.py
        """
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

    @unittest.expectedFailure
    def test_a_CORRECT_emergency_answer_does_NOT_stop_the_run(self):
        """EXPECTED_FAILURE: The tranche runner grades the claims the pipeline sealed when a confident pass routes `continue` without landing (the walk's routed return carries `claims`, or `main()` reads them from the pass).
        EXPECTED_FAILURE_PATH: evals/tranche/run_tranche.py
        EXPECTED_FAILURE_PATH: packages/spine/walk.py
        """
        case = {"id": "fictional.confident.emergency", "report": REPORT,
                "classes": ["fictional.confident"],
                "expect": {"route": "continue"},
                "expect_model": {"u1": {"emergency_like": True}}}
        record = self._main(case, {"u1": {"emergency_like": True}})
        self.assertIsNone(record["stop"])
        (row,) = record["results"]
        self.assertTrue(row["passed"], row["disagreements"])


if __name__ == "__main__":
    unittest.main()
