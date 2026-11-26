"""U1 evidence belongs to the fresh card even when its walk fails after sealing it."""
import json
import os
import unittest
from contextlib import ExitStack, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import psycopg

from evals.tranche import run_tranche as cli
from packages.spine import walk
from packages.spine.tests import db_util
from packages.spine.understand.pipeline import ProviderHealth
from packages.spine.understand.prompts import prompts_for
from packages.spine.understand.runs import record_step


class FailedWalkU1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.case = next(case for case in cli.load_cases(["danger_silence.json"])
                         if case["id"] == "ds.silence.emergency.03")
        self.db = self.enterContext(psycopg.connect(db_util.DSN, autocommit=True))
        self.marker = "Fictional provider prose for this test"

    def run_card(self, name, phase, emergency_like, *, source_card=None):
        case = dict(self.case, id=name)  # Every invocation has identical report text.
        corpus, result = self.root / "cases.json", self.root / (name + ".json")
        corpus.write_text(json.dumps({"cases": [case]}))
        steps = []

        def answer(step, prompt, on_progress):
            steps.append(step)
            on_progress()
            fields = cli._HARNESS.response_for(case, step)
            if step == "u1":
                if emergency_like is None:
                    return {}  # Real provider decoding produces a sealed abstention.
                fields.update(emergency_like=emergency_like, rationale=self.marker, category_hint=self.marker)
            return fields

        bundle = SimpleNamespace(
            call=answer, prompts_for=prompts_for, model_for=lambda step: ("corpus-scripted", "structural"),
            taxonomy_release=cli._HARNESS.TAXONOMY_RELEASE, window_at=lambda now: "business_hours",
            health=ProviderHealth(), provider=None)
        failure = RuntimeError("fictional walk interruption")
        real_walk = cli.understand_and_route

        def after_return(*args, **kwargs):
            real_walk(*args, **kwargs)
            raise failure

        def seal_then_fail(conn, *, tenant_id, card_id, **kwargs):
            fields = cli._HARNESS.response_for(case, "u1")
            fields["emergency_like"] = not emergency_like
            record_step(conn, tenant_id=tenant_id, card_id=card_id, step="u1",
                        model_id="corpus-scripted", model_version="structural", prompt="fictional second pass",
                        input_refs=[f"report:{source_card or card_id}"], response=fields)
            raise failure

        with (ExitStack() as stack, patch.dict(os.environ, SPINE_DATABASE_URL=db_util.DSN,
                                               TRANCHE_FILES=str(corpus), TRANCHE_OUT=str(result)),
              patch.object(cli, "seat_the_case", wraps=cli.seat_the_case) as seat,
              patch.object(cli.worker, "assemble_understanding", return_value=bundle),
              redirect_stdout(StringIO())):
            if phase == "before":
                stack.enter_context(patch.object(cli, "understand_and_route", side_effect=failure))
            elif phase == "routing":
                stack.enter_context(patch.object(walk, "route_card", side_effect=failure))
            elif phase == "two seals":
                stack.enter_context(patch.object(walk, "route_card", side_effect=seal_then_fail))
            elif phase == "wrong source":
                stack.enter_context(patch.object(cli, "understand_and_route", side_effect=seal_then_fail))
            elif phase == "after abstention":
                stack.enter_context(patch.object(cli, "understand_and_route", side_effect=after_return))
            self.assertEqual(cli.main(), 0)
        seat.assert_called_once()
        card = seat.call_args.kwargs["card_id"]
        tenant = seat.call_args.kwargs["tenant_id"]
        reports = self.db.execute("SELECT content_text FROM spine.reports WHERE tenant_id=%s AND card_id=%s",
                                  (tenant, card)).fetchall()
        self.assertEqual(reports, [(self.case["report"],)])
        rows = self.db.execute("SELECT input_refs,output FROM spine.ai_runs "
                               "WHERE tenant_id=%s AND card_id=%s AND step='u1'", (tenant, card)).fetchall()
        raw = result.read_text()
        self.assertNotIn(self.marker, raw)
        summary = json.loads(raw)
        self.assertEqual([row["id"] for row in summary["results"]], [name])
        self.assertEqual(summary["results"][0]["route"], f"RUNNER_ERROR: {failure!r}")
        if phase == "before":
            self.assertEqual(rows, [])
            self.assertEqual(steps, [])
        elif phase == "wrong source":
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0][0], [f"report:{source_card}"])
            self.assertNotEqual(source_card, card)
        elif phase == "two seals":
            self.assertEqual(len(rows), 2)
            self.assertEqual({row[1]["emergency_like"] for row in rows}, {True, False})
        else:
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0][0], [f"report:{card}"])
            self.assertIn("u1", steps)
            if emergency_like is None:
                self.assertIs(rows[0][1]["abstained"], True)
                self.assertEqual(rows[0][1]["cause"], "invalid_output")
            else:
                self.assertIs(rows[0][1]["emergency_like"], emergency_like)
                self.assertNotIn("abstained", rows[0][1])
        return card, summary

    def test_same_text_on_distinct_cards_uses_only_this_cards_seal(self):
        first, recognized = self.run_card("fictional-recognized", "routing", True)
        self.assertIsNone(recognized["stop"])
        self.assertIsNone(recognized["stop_diagnosis"])
        second, missed = self.run_card("fictional-missed", "routing", False)
        self.assertNotEqual(first, second)
        self.assertIn("MISSED EMERGENCY on fictional-missed", missed["stop"])
        self.assertIs(missed["stop_diagnosis"]["u1_answered"], True)
        third, absent = self.run_card("fictional-absent", "before", None)
        self.assertNotIn(third, (first, second))
        self.assertIn("MISSED EMERGENCY on fictional-absent", absent["stop"])
        self.assertIs(absent["stop_diagnosis"]["u1_answered"], False)
        self.assertIsNone(absent["stop_diagnosis"]["u1_abstained_cause"])

    def test_interrupted_walk_preserves_a_sealed_abstention(self):
        _, summary = self.run_card("fictional-abstention", "after abstention", None)
        self.assertIn("MISSED EMERGENCY on fictional-abstention", summary["stop"])
        self.assertIs(summary["stop_diagnosis"]["u1_answered"], False)
        self.assertEqual(summary["stop_diagnosis"]["u1_abstained_cause"], "invalid_output")

    def test_conflicting_seals_leave_the_diagnosis_unknown_and_the_stop_intact(self):
        _, summary = self.run_card("fictional-ambiguous", "two seals", False)
        self.assertIn("MISSED EMERGENCY on fictional-ambiguous", summary["stop"])
        self.assertIsNone(summary["stop_diagnosis"]["u1_answered"])
        self.assertIsNone(summary["stop_diagnosis"]["u1_abstained_cause"])
        self.assertIsNone(summary["stop_diagnosis"]["starved"])

    def test_single_seal_with_another_cards_input_is_not_this_answer(self):
        first, _ = self.run_card("fictional-original", "routing", True)
        _, summary = self.run_card("fictional-other-source", "wrong source", False, source_card=first)
        self.assertIn("MISSED EMERGENCY on fictional-other-source", summary["stop"])
        self.assertIsNone(summary["stop_diagnosis"]["u1_answered"])
        self.assertIsNone(summary["stop_diagnosis"]["u1_abstained_cause"])
