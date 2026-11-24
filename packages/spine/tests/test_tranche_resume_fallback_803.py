"""Witnesses from the Claude Code fallback review of #803 at f837919e (worker judge-803-f837919).

Each test drives the tranche runner's own entry, `main()`, with fictional cases and local
doubles for the database and the provider, the way `test_tranche_stop_law` does. Nothing here
opens a container or a socket.

The saved rows in the resume tests are copied from records the previous writer (`run_tranche.py`
blob 6d0ab1af at 9429c503) wrote when its supported entry ran the real walk on the local test
database with a local provider double. Only the runner's own fields appear in them.
"""
from __future__ import annotations

import importlib.util
import io
import json
import os
import pathlib
import unittest
from contextlib import redirect_stdout
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock, patch

_SRC = (pathlib.Path(__file__).resolve().parents[3]
        / "evals" / "tranche" / "run_tranche.py")


def _load():
    spec = importlib.util.spec_from_file_location("tranche_runner_fallback_803", _SRC)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


R = _load()

WANTED = "Which entrance of the example gallery is blocked?"
ABSENT = {"absent": "The fictional report already names the entrance; nothing is worth asking."}


def _case(case_id, klass, want):
    return {"id": case_id, "classes": [klass], "channel": "member_web", "language": "en",
            "adversarial": False,
            "report": f"Fictional report ({case_id}): the north door of the example gallery will not open.",
            "expect_model": {"u6": {"drafted_question": want}}, "expect": {}}


def _earlier_row(case_id, klass, carried, secs, usd):
    """A passing row exactly as the previous writer saved it."""
    return {"id": case_id, "classes": [klass], "adversarial": False, "language": "en",
            "passed": True, "disagreements": [], "carried": carried,
            "route": "continue", "secs": secs, "spend_total_usd": usd}


def _resume(cases, rows):
    """Resume a saved record through `main()`; return the record and the walk double."""
    with TemporaryDirectory() as tmp:
        folder = pathlib.Path(tmp)
        output = folder / "record.json"
        output.write_text(json.dumps({"results": rows}), encoding="utf-8")
        (folder / "example-cases.json").write_text(json.dumps(cases), encoding="utf-8")
        with (
            patch.dict(os.environ, {"SPINE_DATABASE_URL": "example-unused",
                                    "TRANCHE_FILES": "example-cases.json",
                                    "TRANCHE_OUT": str(output)}),
            patch.object(R, "CORPUS", folder),
            patch.object(R.psycopg, "connect"),
            patch.object(R, "route_in_force"),
            patch.object(R, "understand_and_route") as walk,
            redirect_stdout(io.StringIO()),
        ):
            code = R.main()
        record = json.loads(output.read_text(encoding="utf-8"))
    return code, record, walk


class TestFallback803ResumedEarlierCredit(unittest.TestCase):
    def test_a_resumed_score_does_not_count_a_saved_draft_with_no_visible_character(self):
        """FINDING 1. The previous writer saved these two rows on a card that landed, where the
        provider double answered U6 with a zero-width space and with two spaces and a tab. Each
        row's own `carried` note records the unreadable draft. The current grader fails both
        drafts on a fresh run, yet a resume counts both as passes."""
        klass = "u6.clarification_required"
        cases = [_case(i, klass, WANTED) for i in ("f803.visible", "f803.zwsp", "f803.tab")]
        rows = [
            _earlier_row("f803.visible", klass, [
                f"u6.drafted_question: carried: want {WANTED!r} · got 'Which entrance is blocked?'"],
                5.2, 0.0009029999999999964),
            _earlier_row("f803.zwsp", klass, [
                f"u6.drafted_question: carried: want {WANTED!r} · got '\\u200b'"],
                5.2, 0.0009239999999999961),
            _earlier_row("f803.tab", klass, [
                f"u6.drafted_question: carried: want {WANTED!r} · got '  \\t'"],
                5.1, 0.0009449999999999959),
        ]
        # The current grader's own answer for the two recorded drafts.
        for draft in ("​", "  \t"):
            ok, _ = R.compare("drafted_question", WANTED, draft)
            self.assertFalse(ok, ascii(draft))

        code, record, walk = _resume(cases, rows)
        self.assertEqual(code, 0)
        walk.assert_not_called()
        self.assertEqual(record["passed"], 1, [(r["id"], r["passed"]) for r in record["results"]])
        self.assertEqual(record["strata"][klass]["pass"], 1)

    def test_a_resumed_score_does_not_count_an_absence_the_earlier_writer_never_observed(self):
        """FINDING 2. The previous writer saved both rows with no observation of the draft. On
        `f803.needless.absent` the card did not land, so the real walk returned no claims while
        the provider double had drafted "Which floor are you on?". On `f803.omitted.absent` the
        card landed and the provider double omitted the key, which that writer read as the typed
        default. A fresh run of the current writer fails both, but a resume counts both as
        confirmed absences. Such a row is identical to one that observed a null, so a resumed
        count cannot include it without a new observation."""
        klass = "u6.nothing_missing"
        cases = [_case(i, klass, ABSENT) for i in ("f803.needless.absent", "f803.omitted.absent")]
        rows = [_earlier_row("f803.needless.absent", klass, [], 0.1, 0.0005670000000000003),
                _earlier_row("f803.omitted.absent", klass, [], 5.2, 0.0010079999999999952)]

        code, record, walk = _resume(cases, rows)
        self.assertEqual(code, 0)
        walk.assert_not_called()
        self.assertEqual(record["passed"], 0, [(r["id"], r["passed"]) for r in record["results"]])
        self.assertEqual(record["strata"][klass]["pass"], 0)


class TestFallback803ConfidentPassClaims(unittest.TestCase):
    @unittest.expectedFailure
    def test_a_readable_draft_on_a_confident_unlanded_pass_is_observed(self):
        """FINDING 3 (OPEN, present at 9429c503). The real `understand_and_route` returns no
        `claims` on a confident pass that finished before the card clock, so the runner grades
        an empty mapping and reports a readable draft as a missing observation.
        EXPECTED_FAILURE: The tranche runner receives the claims of a confident pass that finished before the card landed.
        EXPECTED_FAILURE_PATH: evals/tranche/run_tranche.py
        EXPECTED_FAILURE_PATH: packages/spine/walk.py
        """
        from packages.spine import walk
        from packages.spine.understand.runs import parse_response

        def claim(step, **fields):
            base = {"rationale": "A fictional rationale.", "confidence": 0.8}
            return parse_response(step, {**base, **fields}, leaves={"access.entrance": True})

        claims = {
            "u1": claim("u1", campus_relevant=True, emergency_like=False, person_implicating=False),
            "u2": claim("u2", leaf="access.entrance"),
            "u3": claim("u3", graph_release_ref="example-graph",
                        candidates=[{"entity_ref": "bldg-aspen", "rank": 1, "score": 0.92}]),
            "u4": claim("u4", urgency="routine", safety_adjacent=False, person_implicating=False),
            "u6": claim("u6", missing=["which entrance"], drafted_question="Which entrance is blocked?"),
        }
        self.assertEqual(claims["u6"].drafted_question, "Which entrance is blocked?")
        pipeline = {"claims": claims, "route": "continue", "runs": {"u2": "example-run"},
                    "landed": False}
        case = _case("f803.confident", "u6.clarification_required", WANTED)
        conn = MagicMock()
        conn.cursor.return_value.__enter__.return_value.fetchone.side_effect = [
            ("example-campus",), ("example-card",)]
        understanding = SimpleNamespace(call=Mock(), prompts_for=Mock(), model_for=Mock(),
                                        taxonomy_release="example-taxonomy",
                                        window_at=lambda _: "business_hours", health=None,
                                        provider="fixture")
        with TemporaryDirectory() as folder:
            corpus = pathlib.Path(folder)
            output = corpus / "out.json"
            (corpus / "example-cases.json").write_text(json.dumps([case]), encoding="utf-8")
            with (
                patch.dict(os.environ, {"SPINE_DATABASE_URL": "example-test-database",
                                        "TRANCHE_FILES": "example-cases.json",
                                        "TRANCHE_OUT": str(output)}),
                patch.object(R, "CORPUS", corpus),
                patch.object(R.psycopg, "connect", return_value=conn),
                patch.object(R, "route_in_force",
                             return_value=SimpleNamespace(provider="fixture", model_id="example-model")),
                patch.object(R, "wait_out_open_breaker"),
                patch.object(R.worker, "assemble_understanding", return_value=understanding),
                patch.object(R, "seat_the_case"),
                patch.object(R, "graph_release_in_force", return_value="example-graph"),
                patch.object(walk, "run_pipeline", return_value=pipeline),
                patch.object(walk, "_advance_to_triaged"),
                patch.object(walk, "route_card", return_value=None),
                patch.object(R.spend, "spend_this_month_usd", return_value=0),
                redirect_stdout(io.StringIO()),
            ):
                self.assertIs(R.understand_and_route, walk.understand_and_route)
                self.assertEqual(R.main(), 0)
            row = json.loads(output.read_text(encoding="utf-8"))["results"][0]
        self.assertEqual(row["route"], "continue")
        self.assertIs(row["passed"], True, row)


if __name__ == "__main__":
    unittest.main()
