"""A fresh source score follows the native fictional report and accepted U7 run."""
import json
import os
import unittest
from contextlib import nullcontext, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import psycopg

from evals.tranche import run_tranche as tranche
from packages.spine.tests import db_util
from packages.spine.understand.client import CallResult
from packages.spine.understand.prompts import prompts_for
from packages.spine.understand.runs import prompt_hash, record_step


class FreshScore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def setUp(self):
        directory = Path(self.enterContext(TemporaryDirectory()))
        self.corpus = directory / "packets.json"
        self.output = directory / "result.json"
        self.case = tranche.load_cases(["packet_blanks.json"])[1]
        self.answer = {}
        self.u7_prompts = []

    def invoke(self, *, resume=False, builder=None, mode="1"):
        self.corpus.write_text(json.dumps({"cases": [self.case]}))
        if not resume:
            self.output.unlink(missing_ok=True)

        def call(step, prompt, on_progress):
            on_progress()
            fields = tranche._HARNESS.response_for(self.case, step)
            if step == "u7":
                self.u7_prompts.append(prompt)
                fields.pop("source_and_timestamp", None)
                fields.update(self.answer)
                return CallResult(fields, 11, 7, "fictional-scripted")
            return fields

        route = SimpleNamespace(provider=None, model_id="corpus-scripted", model_version="structural")
        with (patch.dict(os.environ, TRANCHE_FRESH_U7=mode, TRANCHE_FILES=str(self.corpus),
                         TRANCHE_OUT=str(self.output), SPINE_DATABASE_URL=db_util.DSN),
              patch.object(tranche.worker, "_ingredients", return_value=([], tranche._HARNESS.TAXONOMY_RELEASE, route)),
              patch.object(tranche.worker, "build_call", return_value=call) as transport,
              patch.object(tranche.worker, "ratified_prompts", builder) if builder else nullcontext(),
              redirect_stdout(StringIO())):
            self.assertEqual(tranche.main(), 0)
            self.assertEqual(transport.call_count, 0 if resume else 1)
        return json.loads(self.output.read_text())

    def test_native_receipt_pairs_and_denominators(self):
        stamp = "2026-08-14T02:15:00Z"
        plain = "member_sms received " + stamp
        variants = (
            (plain, "correct"), (f'member_sms received "{stamp}"', "correct"),
            (json.dumps({"source_channel": "member_sms", "received": stamp}), "correct"),
            ('"' + plain + '"', "correct"), (f'channel: member_sms, received: "{stamp}"', "correct"),
            (f'received: "{stamp}", channel: member_sms', "correct"),
            (plain + " (−05:00)", "wrong"), (plain + " (UTC−05:00)", "wrong"),
            (plain + " (UTC+00:00)", "correct"),
            (plain + " UTC−05:00", "wrong"), (plain + ", 2026-08-14T03:15:00Z", "wrong"),
            (plain + ", 2026-08-13T21:15:00-05:00", "correct"),
            (plain + ', received: "2026-08-13T21:15:00-05:00"', "correct"),
            ('member_sms received "2026-08-13T21:15:00-05:00", received: ' + stamp, "correct"),
            (f'member_sms at "  {stamp}  "   {stamp}', "correct"),
            (f'member_sms received "{stamp}", at =  2026-08-14T03:15:00Z', "wrong"),
            (f'member_sms AT 2026-08-14T03:15:00Z, received: " {stamp} "', "wrong"),
            (f'at {stamp} / RECEIVED: "{stamp}", channel: member_sms', "correct"),
            (f'member_sms at {stamp}, via {stamp}', "unavailable"),
            (f'member_sms via {stamp}, at {stamp}', "unavailable"),
            ('{"received":"' + stamp + '","received":"2026-08-14T03:15:00Z","channel":"member_sms"}', "wrong"),
            ('{"received":"' + stamp + '","channel":"member_web","channel":"member_sms"}', "wrong"),
            ("member_sms received 2026-08-13 21:15:00 UTC−05:00", "correct"),
            ("member_sms received 2026-08-14 02:15:00 UTC−05:00", "wrong"),
            (plain.replace("member_sms", "member_web"), "wrong"),
            (plain.replace("02:15", "02:16"), "wrong"), (None, "wrong"),
            ("The fictional notice was received in the courtyard.", "unavailable"),
        )
        reports, cards, runs = set(), set(), set()
        for answer, state in variants:
            with self.subTest(answer=answer):
                self.answer = {"source_and_timestamp": answer}
                out = self.invoke()
                row, = out["results"]
                self.assertIn("u7_fresh_source", row)
                self.assertEqual(row["u7_fresh_source"], state)
                self.assertEqual(out["u7_fresh_source"], {
                    "correct": int(state == "correct"), "wrong": int(state == "wrong"),
                    "n": int(state != "unavailable"), "unavailable": int(state == "unavailable")})
                ev = row["u7_source_capture"]
                with psycopg.connect(db_util.DSN) as conn:
                    sql, = conn.execute(
                        "SELECT r.report_id, r.card_id, a.run_id, r.source_channel, r.received_at, "
                        "a.prompt_hash, a.tokens_in, a.tokens_out, "
                        "(SELECT count(*) FROM spine.ai_prose p WHERE p.run_id=a.run_id) "
                        "FROM spine.reports r JOIN spine.ai_runs a USING (tenant_id, card_id) "
                        "WHERE r.report_id=%s AND a.run_id=%s AND a.step='u7'",
                        (ev["report_id"], ev["run_id"])).fetchall()
                for seen, pk in zip((reports, cards, runs), sql[:3]):
                    self.assertNotIn(pk, seen)
                    seen.add(pk)
                self.assertEqual(sql[3], "member_sms")
                self.assertEqual(sql[4].isoformat(), "2026-08-14T02:15:00+00:00")
                self.assertEqual(sql[5:], (prompt_hash(self.u7_prompts[-1]), 11, 7, 0))
                self.assertEqual(self.invoke(resume=True)["results"], [row])

    def test_unattributed_or_unread_fields_never_enter_the_denominator(self):
        self.case = {**self.case, "expect_model": {"u7": {"source_and_timestamp": None}}}
        stamp = "2026-08-14T02:15:00Z"
        self.answer = {"source_and_timestamp": "member_sms received " + stamp}
        prior = self.invoke()["results"][0]["u7_source_capture"]
        prior_prompt = self.u7_prompts[-1]
        self.case.update(id="fictional.equal-receipt", tranche_u7_received_at=stamp)

        def old_prompt(conn, card, step, *args, **kwargs):
            if step == "u7":
                return prior_prompt
            return prompts_for(conn, card, step, *args, **kwargs)

        def check(out, reason):
            row, = out["results"]
            self.assertEqual(row["u7_source_capture"]["reason"], reason)
            self.assertEqual(row["u7_fresh_source"], "unavailable")
            self.assertIsNone(row["passed"])
            self.assertEqual(out["u7_fresh_source"], {"correct": 0, "wrong": 0, "n": 0, "unavailable": 1})
            self.assertEqual(out["strata"][self.case["classes"][0]]["n"], 0)

        check(self.invoke(builder=old_prompt), "ambiguous_header")
        with psycopg.connect(db_util.DSN) as conn:
            seals = conn.execute(
                "SELECT r.report_id, r.card_id, a.run_id FROM spine.reports r "
                "JOIN spine.ai_runs a USING (tenant_id, card_id) "
                "WHERE a.step='u7' AND a.prompt_hash=%s", (prompt_hash(prior_prompt),)).fetchall()
        self.assertIn((prior["report_id"], prior["run_id"]), [(str(r), str(a)) for r, _, a in seals])
        self.assertGreaterEqual(len(set(c for _, c, _ in seals)), 2)

        self.answer = {}
        check(self.invoke(), "missing_field")
        self.answer = {"source_and_timestamp": "member_sms", "priority": "high"}
        out = self.invoke()
        self.assertEqual(out["results"][0]["u7_source_capture"]["reason"], "no_accepted_u7")
        self.assertEqual(out["u7_fresh_source"]["n"], 0)
        self.assertFalse(out["results"][0]["passed"])  # independent route disagreement

        real_walk = tranche.understand_and_route
        self.answer = {"source_and_timestamp": "member_sms received " + stamp}

        def two_seals(conn, **kwargs):
            result = real_walk(conn, **kwargs)
            response = tranche._HARNESS.response_for(self.case, "u7")
            response.update(self.answer)
            record_step(conn, tenant_id=kwargs["tenant_id"], card_id=kwargs["card_id"], step="u7",
                        model_id="corpus-scripted", model_version="structural", prompt=self.u7_prompts[-1],
                        input_refs=kwargs["input_refs"], response=response)
            return result

        with patch.object(tranche, "understand_and_route", two_seals):
            check(self.invoke(), "ambiguous_report_or_run")

    def test_enabling_the_fresh_mode_leaves_a_prior_capture_ungraded(self):
        stamp = "2026-08-14T02:15:00Z"
        self.case["tranche_u7_received_at"] = stamp
        self.answer = {"source_and_timestamp": "member_sms received " + stamp}
        old = self.invoke(mode="")
        row, = old["results"]
        self.assertEqual(row["u7_source_capture"]["status"], "observed")
        self.assertNotIn("u7_fresh_source", row)
        resumed = self.invoke(resume=True)
        self.assertEqual(resumed["results"], [row])
        self.assertEqual(resumed["u7_fresh_source"], {"correct": 0, "wrong": 0, "n": 0, "unavailable": 1})

    def test_reduced_clocks_measure_the_fraction_of_the_written_unit(self):
        for received, clock, status in (
            ("02:15:00", "02.25", "correct"),
            ("02:15:00", "02,25", "correct"),
            ("02:15:00", "02.26", "wrong"),
            ("02:15:00", "02.2500000000001", "wrong"),
            ("02:15:30", "02:15.5", "correct"),
            ("02:15:30", "0215,50", "correct"),
            ("02:15:30", "02:15.49", "wrong"),
            ("02:15:30", "02:15.5000000000001", "wrong"),
            ("02:15:30", "02:15:30.0000000001", "wrong"),
            ("02:15:30", "02:1530.5", "unavailable"),
        ):
            with self.subTest(received=received, clock=clock):
                self.case["tranche_u7_received_at"] = f"2026-08-14T{received}Z"
                self.answer = {"source_and_timestamp": f"member_sms received 2026-08-14T{clock}Z"}
                out = self.invoke()
                row, = out["results"]
                self.assertEqual(row["u7_source_capture"]["source_and_timestamp"], self.answer["source_and_timestamp"])
                self.assertEqual(row["u7_fresh_source"], status)
                self.assertEqual(out["u7_fresh_source"]["n"], int(status != "unavailable"))

    def test_grade_uses_the_header_on_the_dispatched_report(self):
        self.case = dict(self.case, tranche_u7_received_at="2026-08-14T02:15:00Z")
        actual = "2026-08-14T02:16:00.987654+00:00"
        seat_report = tranche.seat_the_case

        def seat_web(conn, case, *, tenant_id, card_id, received):
            seat_report(conn, dict(case, channel="member_web"), tenant_id=tenant_id,
                        card_id=card_id, received=actual)

        with patch.object(tranche, "seat_the_case", seat_web):
            for answer, expected in (("member_web received 2026-08-14T02:16:00Z", "correct"),
                                     ("member_sms received 2026-08-14T02:15:00Z", "wrong")):
                with self.subTest(expected=expected):
                    self.answer = {"source_and_timestamp": answer}
                    out = self.invoke()
                    row, = out["results"]
                    capture = row["u7_source_capture"]
                    with psycopg.connect(db_util.DSN) as conn:
                        channel, received, digest = conn.execute(
                            "SELECT r.source_channel, r.received_at, a.prompt_hash "
                            "FROM spine.reports r JOIN spine.ai_runs a USING (tenant_id, card_id) "
                            "WHERE r.report_id=%s AND a.run_id=%s AND a.step='u7'",
                            (capture["report_id"], capture["run_id"])).fetchone()
                    self.assertEqual((channel, received.isoformat(), digest),
                                     ("member_web", actual, prompt_hash(self.u7_prompts[-1])))
                    self.assertEqual(capture["received"], "2026-08-14T02:16:00Z")
                    self.assertEqual(row["u7_fresh_source"], expected)

    def test_interrupted_final_summary_reuses_the_grade_in_the_case_checkpoint(self):
        self.answer = {"source_and_timestamp": "member_sms received 2026-08-14T02:15:00Z"}
        with patch.object(tranche, "wilson", side_effect=RuntimeError("fixture stopped before summary")):
            with self.assertRaisesRegex(RuntimeError, "fixture stopped before summary"):
                self.invoke()
        checkpoint = json.loads(self.output.read_text())
        row, = checkpoint["results"]
        self.assertEqual(row["u7_fresh_source"], "correct")
        self.answer = {}
        resumed = self.invoke(resume=True)
        self.assertEqual(resumed["results"], [row])
        self.assertEqual(resumed["u7_fresh_source"], {"correct": 1, "wrong": 0, "unavailable": 0, "n": 1})

    def test_fresh_mode_replaces_the_literal_source_comparison_only(self):
        self.case = dict(self.case, tranche_u7_received_at="2026-08-14T02:15:00Z",
                         expect_model={"u7": {"source_and_timestamp": "fictional static expectation"}})
        self.answer = {"source_and_timestamp": "member_sms received 2026-08-14T02:15:00Z"}
        original, = self.invoke(mode="")["results"]
        self.assertTrue(any(d.startswith("u7.source_and_timestamp:") for d in original["disagreements"]))
        self.assertNotIn("u7_fresh_source", original)

        row, = self.invoke()["results"]
        self.assertEqual(row["disagreements"], [])
        self.assertEqual(row["u7_fresh_source"], "correct")
        self.assertTrue(row["passed"])

        self.case["expect_model"]["u7"]["location_or_asset"] = "fictional north corridor"
        row, = self.invoke()["results"]
        self.assertEqual(row["u7_fresh_source"], "correct")
        self.assertFalse(row["passed"])
        self.assertTrue(any(d.startswith("u7.location_or_asset:") for d in row["disagreements"]))
        self.assertFalse(any(d.startswith("u7.source_and_timestamp:") for d in row["disagreements"]))
