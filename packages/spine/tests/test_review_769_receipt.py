"""A scripted provider answers the public tranche CLI on an isolated fictional database."""
import json
import os
import runpy
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import psycopg

from evals.tranche import run_tranche as tranche
from packages.spine.tests import db_util
from packages.spine.understand.client import CallResult
from packages.spine.understand.runs import prompt_hash


class ReceiptReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def setUp(self):
        self.directory = Path(self.enterContext(TemporaryDirectory()))
        self.output = self.directory / "checkpoint.json"
        self.corpus = self.directory / "review.json"
        self.packets = tranche.load_cases(["packet_blanks.json"])
        self.stamp = "2026-08-14T02:15:00Z"
        self.report_ids = set()
        self.run_ids = set()

    def invoke(self, dispatch, *, fresh=True, shipped=False):
        if shipped:
            filename = "packet_blanks.json"
        else:
            self.corpus.write_text(json.dumps({"cases": [case for case, _ in dispatch]}))
            filename = str(self.corpus)
        pending = iter(dispatch)
        prompts = {}
        steps = []
        route = SimpleNamespace(provider=None, model_id="corpus-scripted", model_version="structural")

        def build(*args, **kwargs):
            case, override = next(pending)

            def call(step, prompt, on_progress):
                on_progress()
                steps.append(step)
                fields = tranche._HARNESS.response_for(case, step)
                if step == "u7":
                    fields.pop("source_and_timestamp", None)
                    fields.update(override)
                    prompts[case["id"]] = prompt
                return CallResult(fields, 13, 7, "fictional-review")

            return call

        env = dict(SPINE_DATABASE_URL=db_util.DSN, TRANCHE_FILES=filename, TRANCHE_OUT=str(self.output))
        with patch.dict(os.environ, env):
            if fresh:
                os.environ["TRANCHE_FRESH_U7"] = "1"
            else:
                os.environ.pop("TRANCHE_FRESH_U7", None)
            with (patch.object(tranche.worker, "_ingredients", return_value=([], tranche._HARNESS.TAXONOMY_RELEASE, route)),
                  patch.object(tranche.worker, "build_call", side_effect=build),
                  redirect_stdout(StringIO()), self.assertRaises(SystemExit) as done):
                runpy.run_path(tranche.__file__, run_name="__main__")
            self.assertEqual(done.exception.code, 0)
        result = json.loads(self.output.read_text())
        with psycopg.connect(db_util.DSN) as conn:
            for row in result["results"]:
                capture = row.get("u7_source_capture", {})
                if row["id"] not in prompts or "run_id" not in capture:
                    continue
                ident, report, channel, received, hsh, model, prose = conn.execute(
                    "SELECT a.run_id, r.report_id, r.source_channel, r.received_at, a.prompt_hash, a.model_id,"
                    " (SELECT count(*) FROM spine.ai_prose p WHERE p.run_id = a.run_id) "
                    "FROM spine.reports r JOIN spine.ai_runs a USING (tenant_id, card_id) "
                    "WHERE a.step = 'u7' AND r.report_id=%s AND a.run_id=%s",
                    (capture["report_id"], capture["run_id"])).fetchone()
                self.assertNotIn(ident, self.run_ids)
                self.assertNotIn(report, self.report_ids)
                self.run_ids.add(ident)
                self.report_ids.add(report)
                self.assertEqual(channel, capture["channel"])
                self.assertEqual(received.astimezone(timezone.utc), datetime.fromisoformat(capture["received"]))
                prompt = prompts[row["id"]]
                self.assertIn("  channel: " + channel + "\n", prompt.user)
                self.assertIn("  received: " + capture["received"] + "\n", prompt.user)
                self.assertEqual((hsh, model, prose), (prompt_hash(prompt), "corpus-scripted", 0))
        return result, steps

    def answer(self, value, stamp=None):
        case = self.packets[1]
        if stamp is not None:
            case = dict(case, tranche_u7_received_at=stamp)
        self.output.unlink(missing_ok=True)
        answer = {"source_and_timestamp": value}
        out, steps = self.invoke([(case, answer)])
        self.assertEqual(len(steps), 7)
        row, = out["results"]
        self.assertEqual(row["u7_source_capture"]["source_and_timestamp"], value)
        state = row["u7_fresh_source"]
        self.assertEqual(out["u7_fresh_source"],
                         dict(correct=int(state == "correct"), wrong=int(state == "wrong"),
                              unavailable=int(state == "unavailable"), n=int(state != "unavailable")))
        return state

    def test_zone_inside_and_outside_quotation(self):
        plain = "member_sms received "
        for offset, expected in (("UTC+00:00", "correct"), ("UTC−05:00", "wrong")):
            with self.subTest(offset=offset):
                annotation = " (" + offset + ")"
                self.assertEqual([self.answer(plain + clock) for clock in
                                  (self.stamp + annotation, '"' + self.stamp + '"' + annotation,
                                   '"' + self.stamp + annotation + '"')], [expected] * 3)

    def test_order_of_competing_received_claims(self):
        later = self.stamp.replace("02:15", "03:15")
        for label in ("", "received "):
            with self.subTest(label=label):
                results = []
                for first, second in ((self.stamp, later), (later, self.stamp)):
                    answer = "member_sms received " + first + ", " + label + second
                    results.append(self.answer(answer))
                self.assertEqual(results, ["wrong", "wrong"])

    def test_channel_without_instant(self):
        forms = ["member_sms", '{"channel":"member_sms"}', "channel: member_sms"]
        self.assertEqual([self.answer(value) for value in forms], ["wrong"] * 3)

    def test_fractional_hour_and_minute(self):
        for plain, reduced, stamp in (
            ("02:15:00", "02.25", self.stamp),
            ("02:15:30", "02:15.5", "2026-08-14T02:15:30Z"),
        ):
            with self.subTest(reduced=reduced):
                answers = ["member_sms received 2026-08-14T" + clock + "Z" for clock in (plain, reduced)]
                self.assertEqual(self.answer(answers[0], stamp), "correct")
                # A form outside this grader's supported set may abstain.
                self.assertIn(self.answer(answers[1], stamp), ("correct", "unavailable"))

    def test_published_receipts(self):
        plain = "member_sms received " + self.stamp
        values = [(plain, "correct"), ('member_sms received "' + self.stamp + '"', "correct"),
                  (json.dumps({"source_channel": "member_sms", "received": self.stamp}), "correct"),
                  (plain + " (−05:00)", "wrong"), (plain + " (UTC−05:00)", "wrong"),
                  ("member_sms received 2026-08-14 02:15:00 UTC", "correct")]
        for sign in ("-", "−"):
            values.extend([("member_sms received 2026-08-13 21:15:00 UTC" + sign + "05:00", "correct"),
                           ("member_sms received 2026-08-14 02:15:00 UTC" + sign + "05:00", "wrong")])
        values.extend([(plain.replace("02:15", "02:16"), "wrong"), (plain.replace("member_sms", "member_web"), "wrong"),
                       (plain + ", 2026-08-14T03:15:00Z", "wrong"), (None, "wrong")])
        for answer, state in values:
            with self.subTest(answer=answer):
                self.assertEqual(self.answer(answer), state)

    def test_shipped_restart_default_and_scope(self):
        web, sms, third = self.packets
        web_answer = 'member_web received "2026-08-14T02:14:00Z"'
        sms_answer = "member_sms received " + self.stamp + " (UTC−05:00)"
        dispatch = [(web, {"source_and_timestamp": web_answer}),
                    (sms, {"source_and_timestamp": sms_answer}), (third, {})]
        out, steps = self.invoke(dispatch, shipped=True)
        self.assertEqual(len(steps), 21)
        self.assertEqual(out["u7_fresh_source"], dict(correct=1, wrong=1, n=2, unavailable=0))
        self.assertNotIn("u7_fresh_source", out["results"][2])
        for prefix in (1, 2, 3):
            self.output.write_text(json.dumps({"results": out["results"][:prefix]}))
            replay, steps = self.invoke(dispatch[prefix:], shipped=True)
            self.assertEqual(len(steps), 7 * (3 - prefix))
            self.assertEqual(replay["results"][:prefix], out["results"][:prefix])
            self.assertEqual(replay["u7_fresh_source"], out["u7_fresh_source"])
        self.output.unlink()
        default, steps = self.invoke(dispatch, fresh=False, shipped=True)
        self.assertEqual(len(steps), 21)
        self.assertNotIn("u7_fresh_source", default)
        self.assertTrue(all("u7_source_capture" not in row for row in default["results"]))
        resumed, steps = self.invoke([], shipped=True)
        self.assertEqual(steps, [])
        self.assertEqual(resumed["results"], default["results"])
        self.assertEqual(resumed["u7_fresh_source"], dict(correct=0, wrong=0, n=0, unavailable=2))
        self.output.unlink()
        out, _ = self.invoke([(web, {"source_and_timestamp": "received: 2026-08-14T02:14:00Z\n  channel: member_web"}),
                              (sms, {"source_and_timestamp": "member_sms received " + self.stamp,
                                     "location_or_asset": "fictional north corridor"})])
        self.assertIn("string_sha256", out["results"][0]["u7_source_capture"])
        self.assertEqual(out["u7_fresh_source"], dict(correct=1, wrong=0, n=1, unavailable=1))
        self.assertFalse(out["results"][1]["passed"])
        self.assertTrue(any("location_or_asset" in d for d in out["results"][1]["disagreements"]))
