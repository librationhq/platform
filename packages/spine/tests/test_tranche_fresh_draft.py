"""Fresh tranche scoring through main and the real understand-to-route walk.

A fictional provider pass is held on either side of the card clock by
the pipeline-result fixture. No provider calls, sockets or database writes
are needed to exercise the walk's return and the writer's grade.
"""
from contextlib import redirect_stdout
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock, patch, sentinel

from packages.spine import walk
from packages.spine.understand.runs import parse_response

_SRC = Path(__file__).resolve().parents[3] / "evals/tranche/run_tranche.py"
_SPEC = spec_from_file_location("fresh_draft_tranche", _SRC)
R = module_from_spec(_SPEC)
_SPEC.loader.exec_module(R)

WANTED = "Which entrance of the example gallery is blocked?"
ABSENT = {"absent": "The fictional report already names the entrance."}


def _claim(step, **fields):
    answer = {"rationale": "A fictional explanation.", "confidence": 0.95}
    return parse_response(step, answer | fields, leaves={"access.entrance": True})


def _pipeline(u6_fields, *, landed):
    claims = {
        "u2": _claim("u2", leaf="access.entrance"),
        "u3": _claim("u3", graph_release_ref="example-graph",
                     candidates=[{"entity_ref": "example-gallery", "rank": 1, "score": 0.97}]),
        "u4": _claim("u4", urgency="routine", safety_adjacent=False, person_implicating=False),
        "u6": _claim("u6", **u6_fields),
    }
    return {"claims": claims, "route": "continue", "runs": {"u2": "example-run"},
            "landed": landed}


class TestTrancheFreshDraft(TestCase):
    def _fresh_row(self, want, *, landed, **u6_fields):
        case = {
            "id": "example.gallery.draft",
            "classes": ["u6.fresh_draft"],
            "report": "Fictional report: an entrance of the example gallery will not open.",
            "expect": {"route": "continue"},
            "expect_model": {"u6": {"drafted_question": want}},
        }
        conn = MagicMock()
        conn.__enter__.return_value = conn
        conn.cursor.return_value.__enter__.return_value.fetchone.side_effect = [
            ("example-campus",), ("example-card",), ("example-report",)]
        understanding = SimpleNamespace(
            call=sentinel.provider_call, prompts_for=MagicMock(),
            model_for=sentinel.model_for, taxonomy_release="example-taxonomy",
            window_at=lambda now: "business_hours", health=None, provider="fixture")
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            output = folder / "record.json"
            (folder / "cases.json").write_text(json.dumps([case]), encoding="utf-8")
            with (patch.dict(os.environ, {"TRANCHE_OUT": str(output),
                                          "TRANCHE_FILES": "cases.json",
                                          "SPINE_DATABASE_URL": "fictional-db-double"}),
                  patch.object(R, "CORPUS", folder),
                  patch.object(R.psycopg, "connect", return_value=conn),
                  patch.object(R, "route_in_force",
                               return_value=SimpleNamespace(provider="fixture", model_id="example")),
                  patch.object(R, "wait_out_open_breaker"),
                  patch.object(R.worker, "assemble_understanding", return_value=understanding),
                  patch.object(R, "graph_release_in_force", return_value="example-graph"),
                  patch.object(walk, "run_pipeline",
                               return_value=_pipeline(u6_fields, landed=landed)) as pipeline,
                  patch.object(walk, "_advance_to_triaged") as advance,
                  patch.object(walk, "route_card") as route,
                  patch.object(R.spend, "spend_this_month_usd", return_value=0.0) as spend,
                  redirect_stdout(StringIO())):
                self.assertIs(R.understand_and_route, walk.understand_and_route)
                self.assertEqual(R.main(), 0)

            pipeline.assert_called_once()
            self.assertIs(pipeline.call_args.kwargs["call"], sentinel.provider_call)
            spend.assert_called_once_with(conn, tenant_id="example-campus")
            self.assertEqual(advance.call_count, 0 if landed else 1)
            self.assertEqual(route.call_count, 0 if landed else 1)
            record = json.loads(output.read_text(encoding="utf-8"))
            row, = record["results"]
        self.assertEqual(row["route"], "continue")
        self.assertEqual(row["spend_total_usd"], 0.0)
        self.assertEqual(record["passed"], int(row["passed"]))
        self.assertEqual(record["strata"]["u6.fresh_draft"]["pass"], int(row["passed"]))
        self.assertEqual(set(row), {"id", "classes", "adversarial", "language", "passed",
                                    "disagreements", "carried", "route", "secs", "spend_total_usd",
                                    "report_spend_evidence", "u7_source_enrolled"})
        return row

    def test_a_readable_draft_before_the_card_clock_earns_credit(self):
        actual = "Which entrance is blocked?"
        row = self._fresh_row(WANTED, landed=False, drafted_question=actual)
        self.assertTrue(row["passed"], row["disagreements"])
        self.assertEqual(row["carried"], [
            f"u6.drafted_question: carried: want {WANTED!r} · got {actual!r}"])

    def test_a_readable_draft_after_the_card_clock_earns_credit(self):
        row = self._fresh_row(WANTED, landed=True, drafted_question=WANTED)
        self.assertTrue(row["passed"], row["disagreements"])
        self.assertEqual(row["carried"], [])

    def test_an_omitted_draft_has_no_observation_on_either_path(self):
        for landed in (False, True):
            for want in (WANTED, ABSENT):
                with self.subTest(landed=landed, want=want):
                    row = self._fresh_row(want, landed=landed, missing=[])
                    self.assertFalse(row["passed"])
                    self.assertEqual(row["disagreements"], [
                        "u6.drafted_question: missing observation"])

    def test_an_explicit_null_earns_authored_absence_credit(self):
        for landed in (False, True):
            with self.subTest(landed=landed):
                row = self._fresh_row(ABSENT, landed=landed, drafted_question=None)
                self.assertTrue(row["passed"], row["disagreements"])
                self.assertEqual(row["carried"], [])

    def test_invisible_text_does_not_earn_authored_question_credit(self):
        for landed in (False, True):
            for draft in ("\u200b", "  \t", "\u2800", "\u3164", "\u0301"):
                with self.subTest(landed=landed, draft=draft):
                    row = self._fresh_row(WANTED, landed=landed, drafted_question=draft)
                    self.assertFalse(row["passed"])
                    self.assertEqual(row["disagreements"], [
                        f"u6.drafted_question: presence: expected a drafted question, got {draft!r}"])

    def test_the_ordinary_confident_walk_return_keeps_its_shape(self):
        with (patch.object(walk, "run_pipeline",
                           return_value=_pipeline({"drafted_question": WANTED}, landed=False)),
              patch.object(walk, "_advance_to_triaged"),
              patch.object(walk, "route_card", return_value=sentinel.routing_outcome)):
            out = walk.understand_and_route(
                sentinel.db, tenant_id="example-campus", card_id="example-card",
                call=sentinel.provider_call, prompts={}, input_refs=["report:example-card"],
                model_for=sentinel.model_for, taxonomy_release="example-taxonomy",
                calendar_window="business_hours", now=sentinel.now, health=None)
        self.assertEqual(out, {
            "route": "continue", "landed": False, "issue_class": "access.entrance",
            "entities": ["example-gallery"], "urgency": "routine", "safety_adjacent": False,
            "outcome": sentinel.routing_outcome,
        })
