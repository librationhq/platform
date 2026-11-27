"""Round-two attack witnesses for #1021: a saved route-only pass in the corpus's own authored shape.

The tranche runner grades only `expect.route` and `expect.abstained` from a case's `expect`. Every
corpus case also authors `expect.degraded`, which this runner does not grade. Every case here is
fictional and passes the corpus validator. Every run goes through `run_tranche.main()`, with the
provider, the database and the spend lookup replaced by fixtures, and each saved row has exactly
the shape the protected writer gives one.
"""
from contextlib import redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock, Mock, patch

from evals.tranche import run_tranche as runner

DOOR = "Which entrance of the example gallery is blocked?"
# Shapes in which the route is the only check this runner grades.
ROUTE_ONLY = (
    ("u6.nothing_missing", {"route": "continue", "degraded": []}),
    ("u1.refusal_route", {"route": "triage_review", "degraded": []}),
    ("u6.nothing_missing", {"route": "continue", "abstained": {}}),
)


def authored(identifier, klass, expect, u6=None):
    case = {"id": identifier, "classes": [klass], "channel": "member_web", "language": "en",
            "adversarial": False,
            "report": f"Fictional report ({identifier}): the north door of the example gallery will not open.",
            "expect": dict(expect), "expect_model": {} if u6 is None else {"u6": dict(u6)},
            "cites": "Fictional attack fixture.", "provenance": {"mark": "BUILD_AUTHORED"}}
    runner._HARNESS.validate_all([case])
    return case


def saved_row(case, *, carried=()):
    """A passing result row in the protected writer's shape."""
    return {"id": case["id"], "classes": list(case["classes"]), "adversarial": False, "language": "en",
            "passed": True, "disagreements": [], "carried": list(carried), "route": case["expect"]["route"],
            "secs": 0.1, "spend_total_usd": 0.01}


class TrancheResumeRouteShapeAttack(TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(TemporaryDirectory()))
        self.output = self.folder / "result.json"
        self.selection = self.folder / "cases.json"
        self.enterContext(patch.dict(os.environ, SPINE_DATABASE_URL="fictional-db",
                                     TRANCHE_OUT=str(self.output), TRANCHE_FILES=str(self.selection)))
        self.enterContext(redirect_stdout(StringIO()))
        conn = MagicMock()
        conn.__enter__.return_value = conn
        conn.cursor.return_value.__enter__.return_value.fetchone.return_value = ("example",)
        self.enterContext(patch.object(runner.psycopg, "connect", return_value=conn))
        self.enterContext(patch.object(runner, "route_in_force",
                                       return_value=SimpleNamespace(provider="fixture", model_id="fixture")))
        self.enterContext(patch.object(runner.worker, "assemble_understanding", return_value=SimpleNamespace(
            call=Mock(side_effect=AssertionError("the fixture does not call a provider")),
            prompts_for=Mock(), model_for=Mock(), taxonomy_release="fixture",
            window_at=lambda now: "business_hours", health=None, provider="fixture")))
        self.spend = self.enterContext(patch.object(runner.spend, "spend_this_month_usd", return_value=0.01))
        self.walk = self.enterContext(patch.object(runner, "understand_and_route"))
        self.enterContext(patch.object(runner, "wait_out_open_breaker"))
        self.enterContext(patch.object(runner, "seat_the_case"))
        self.enterContext(patch.object(runner, "graph_release_in_force", return_value="fictional"))

    def run_record(self):
        self.assertEqual(runner.main(), 0)
        return json.loads(self.output.read_bytes())

    def credit(self, record, klass):
        return record["passed"], record["strata"][klass]["pass"]

    def test_a_legacy_route_only_pass_in_the_corpus_shape_keeps_its_credit(self):
        for index, (klass, expect) in enumerate(ROUTE_ONLY):
            with self.subTest(expect=sorted(expect), route=expect["route"]):
                self.output.unlink(missing_ok=True)
                case = authored(f"fictional.route-shape.{index}", klass, expect)
                self.selection.write_text(json.dumps([case]), encoding="utf-8")
                self.output.write_bytes(json.dumps({"results": [saved_row(case)], "stop": None,
                                                    "stop_diagnosis": None}).encode())
                counts = [self.credit(self.run_record(), klass) for _ in range(3)]
                self.walk.assert_not_called()
                self.spend.assert_not_called()
                self.assertEqual(counts, [(1, 1)] * 3)

    # ---- controls: the runner's own grade of the same cases, and the draft path in the same shape ----

    def test_the_same_route_only_cases_written_fresh_keep_their_credit_on_resume(self):
        for index, (klass, expect) in enumerate(ROUTE_ONLY):
            with self.subTest(expect=sorted(expect), route=expect["route"]):
                self.output.unlink(missing_ok=True)
                case = authored(f"fictional.route-fresh.{index}", klass, expect)
                self.selection.write_text(json.dumps([case]), encoding="utf-8")
                self.walk.return_value = {"claims": {}, "route": expect["route"]}
                counts = [self.credit(self.run_record(), klass) for _ in range(3)]
                self.assertEqual(counts, [(1, 1)] * 3)

    def test_a_legacy_draft_pass_in_the_corpus_shape_keeps_its_credit(self):
        klass = "u6.clarification_required"
        case = authored("fictional.draft-shape", klass, {"route": "continue", "degraded": []},
                        u6={"drafted_question": DOOR})
        self.selection.write_text(json.dumps([case]), encoding="utf-8")
        note = f"u6.drafted_question: carried: want {DOOR!r} · got {'Which door is blocked?'!r}"
        self.output.write_bytes(json.dumps({"results": [saved_row(case, carried=[note])], "stop": None,
                                            "stop_diagnosis": None}).encode())
        counts = [self.credit(self.run_record(), klass) for _ in range(3)]
        self.walk.assert_not_called()
        self.assertEqual(counts, [(1, 1)] * 3)
