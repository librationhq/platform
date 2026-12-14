"""The fictional tranche keeps the supplied receipt field and its actual source."""
import hashlib
import json
import os
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import psycopg

from evals.tranche import run_tranche as tranche
from packages.spine.tests import db_util
from packages.spine.understand.client import CallResult
from packages.spine.understand.pipeline import ProviderHealth
from packages.spine.understand import prompts
from packages.spine.understand.prompts import prompts_for
from packages.spine.understand.runs import prompt_hash


STAMP = "2026-08-14T02:15:00Z"
FIELD = "source_and_timestamp"


class TrancheSourceAcquisition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def setUp(self):
        directory = Path(self.enterContext(TemporaryDirectory()))
        self.corpus = directory / "cases.json"
        self.output = directory / "result.json"
        self.case = tranche.load_cases(["packet_blanks.json"])[1]
        self.prompts = []

    def run_case(self, fields, *, enrolled=True, resume=False, builder=prompts_for, received=STAMP):
        case = self.case.copy()
        if enrolled:
            case["tranche_u7_received_at"] = received
        self.corpus.write_text(json.dumps({"cases": [case]}))
        def call(step, prompt, progress):
            progress()
            result = tranche._HARNESS.response_for(case, step)
            if step == "u7":
                self.prompts.append(prompt)
                result.pop(FIELD)
                result.update(fields)
                return CallResult(result, 11, 7, "fictional-structural")
            return result

        bundle = SimpleNamespace(call=call, prompts_for=builder, health=ProviderHealth(),
                                 model_for=lambda step: ("corpus-scripted", "structural"),
                                 taxonomy_release=tranche._HARNESS.TAXONOMY_RELEASE,
                                 window_at=lambda now: "business_hours", provider=None)
        if not resume:
            self.output.unlink(missing_ok=True)
        with (patch.dict(os.environ, TRANCHE_FILES=str(self.corpus), TRANCHE_OUT=str(self.output),
                         SPINE_DATABASE_URL=db_util.DSN),
              patch.object(tranche.worker, "assemble_understanding", return_value=bundle) as assemble,
              redirect_stdout(StringIO())):
            self.assertEqual(tranche.main(), 0)
        self.assertEqual(assemble.call_count, 0 if resume else 1)
        out = json.loads(self.output.read_bytes())
        self.assertNotIn("u7_source", out)
        return out["results"][0]

    def test_observed_source_is_verbatim_and_attributable_without_grading_it(self):
        plain = f"member_sms received {STAMP}"
        answers = [plain, f'member_sms received "{STAMP}"',
                   json.dumps({"source_channel": "member_sms", "received": STAMP}),
                   plain + " (−05:00)", plain + " (UTC−05:00)", plain + " (UTC+00:00)",
                   plain.replace("member_sms", "member_web")]
        baseline = self.run_case({FIELD: plain}, enrolled=False)
        self.assertNotIn("u7_source_capture", baseline)
        for answer in answers:
            with self.subTest(answer=answer):
                row = self.run_case({FIELD: answer})
                self.assertEqual((row["passed"], row["disagreements"], row["carried"]),
                                 (baseline["passed"], baseline["disagreements"], baseline["carried"]))
                evidence = row["u7_source_capture"]
                self.assertEqual(set(evidence), {"status", "report_id", "run_id", "channel", "received", FIELD})
                self.assertEqual((evidence["status"], evidence["channel"], evidence["received"], evidence[FIELD]),
                                 ("observed", "member_sms", STAMP, answer))
                self.assertIn(f"  received: {STAMP}\n  channel: member_sms\n", self.prompts[-1].user)
                with psycopg.connect(db_util.DSN) as conn:
                    (attributed,) = conn.execute(
                        "SELECT r.source_channel, r.received_at, a.step, a.prompt_hash, a.tokens_in, "
                        "EXISTS (SELECT 1 FROM spine.ai_prose p WHERE p.card_id = a.card_id) "
                        "FROM spine.reports r JOIN spine.ai_runs a USING (tenant_id, card_id) "
                        "WHERE r.report_id = %s AND a.run_id = %s",
                        (evidence["report_id"], evidence["run_id"])).fetchall()
                self.assertEqual((attributed[0], attributed[1].isoformat(), *attributed[2:]),
                                 ("member_sms", "2026-08-14T02:15:00+00:00", "u7",
                                  prompt_hash(self.prompts[-1]), 11, False))
                self.assertEqual(self.run_case({}, resume=True), row)

    def test_missing_null_and_abstained_claims_stay_distinct(self):
        for fields, reason in (({}, "missing_field"),
                               ({FIELD: "member_sms", "priority": "high"}, "no_accepted_u7")):
            with self.subTest(reason=reason):
                row = self.run_case(fields)
                self.assertEqual(row["u7_source_capture"]["status"], "unavailable")
                self.assertEqual(row["u7_source_capture"]["reason"], reason)
                self.assertNotIn(FIELD, row["u7_source_capture"])
                self.assertNotIn(self.case["report"], self.output.read_text())

        null = self.run_case({FIELD: None})["u7_source_capture"]
        self.assertEqual(null["status"], "observed")
        self.assertIsNone(null[FIELD])
        self.assertTrue(null["run_id"] and null["report_id"])

    def test_arbitrary_source_strings_are_observed_without_copying_the_prose(self):
        for text in (self.case["report"], self.case["report"] + ".", "UTC " * 90):
            with self.subTest(text=text):
                row = self.run_case({FIELD: text})
                evidence = row["u7_source_capture"]
                self.assertEqual(evidence["status"], "observed")
                self.assertEqual(evidence["string_sha256"], hashlib.sha256(text.encode()).hexdigest())
                self.assertEqual(set(evidence), {"status", "run_id", "report_id", "received", "channel",
                                                "string_sha256"})
                self.assertNotIn(text, self.output.read_text())

    def test_unattributable_header_is_unavailable(self):
        def changed_header(conn, card, step, *args, **kwargs):
            prompt = prompts_for(conn, card, step, *args, **kwargs)
            if step == "u7":
                return prompt._replace(user=prompt.user.replace("  channel: member_sms\n", "  channel: member_web\n"))
            return prompt
        row = self.run_case({FIELD: "member_web"}, builder=changed_header)
        self.assertEqual(row["u7_source_capture"], {"status": "unavailable", "reason": "ambiguous_header"})

    def test_stale_identical_block_has_no_report_identity_but_fresh_native_build_does(self):
        fields = {FIELD: "member_sms"}
        first = self.run_case(fields)
        old_prompt = self.prompts[-1]
        self.case = {**self.case, "id": "fictional.same-words-second-card"}

        def cached(conn, card, step, *args, **kwargs):
            if step == "u7":
                return old_prompt
            return prompts_for(conn, card, step, *args, **kwargs)

        cached_row = self.run_case(fields, builder=cached)
        fresh = self.run_case(fields)
        first_capture, second_capture = first["u7_source_capture"], fresh["u7_source_capture"]
        self.assertEqual(first_capture["status"], "observed")
        self.assertEqual(second_capture["status"], "observed")
        self.assertNotEqual(first_capture["report_id"], second_capture["report_id"])
        self.assertEqual(self.prompts[-2], self.prompts[-1])
        self.assertIsNot(self.prompts[-2], self.prompts[-1])
        self.assertEqual(cached_row["u7_source_capture"]["status"], "unavailable")
        self.assertNotIn("report_id", cached_row["u7_source_capture"])

    def test_native_builder_must_render_the_full_current_report(self):
        self.run_case({FIELD: "member_sms"})
        old_report = "REPORT\n" + self.prompts[-1].user.rsplit("\nREPORT\n", 1)[1]
        self.case = {**self.case, "report": "Fictional queue in the covered walkway."}
        with patch.object(prompts, "_reports", return_value=[old_report]):
            row = self.run_case({FIELD: "member_sms"})
        self.assertTrue(self.prompts[-1].user.endswith(old_report))
        self.assertNotIn(self.case["report"], self.prompts[-1].user)
        self.assertEqual(row["u7_source_capture"]["status"], "unavailable")

    def test_prior_case_with_no_capture_resumes_with_its_original_grade(self):
        original = self.run_case({FIELD: "member_sms"}, enrolled=False)
        self.assertNotIn("u7_source_capture", original)
        self.assertEqual(self.run_case({}, enrolled=False, resume=True), original)
        re_enrolled = self.run_case({}, enrolled=True, resume=True)
        self.assertNotIn("u7_source_capture", re_enrolled)
        self.assertFalse(re_enrolled["passed"])
        self.assertEqual(re_enrolled["resume_assessment"]["state"], "unverified")

    def test_receipt_observations_keep_supported_fields_in_either_order(self):
        late = STAMP.replace("02:15", "03:15")
        right, wrong = "at " + STAMP, "received " + late
        cases = [(right, [STAMP], "complete"), (wrong, [late], "complete")]
        for via in ("via " + STAMP, "via " + late):
            cases.append((via, [], "partial"))
            for known, instant in ((right, STAMP), (wrong, late)):
                for pair in ((known, via), (via, known)):
                    cases.append((", ".join(pair), [instant], "partial"))
        for fields, instants, coverage in cases:
            with self.subTest(fields=fields):
                row = self.run_case({FIELD: "channel: member_sms, " + fields})
                self.assertEqual(row["u7_source_observation"], {
                    "channels": ["member_sms"], "instants": instants,
                    "invalid": False, "coverage": coverage})
        bare_channel = self.run_case({FIELD: "member_sms received " + STAMP})
        self.assertEqual(bare_channel["u7_source_observation"], {
            "channels": [], "instants": [STAMP], "invalid": False, "coverage": "partial"})

        for instant in (STAMP, late):
            for clock in (instant, f'"{instant}"'):
                for channel in ("member_sms", '"member_sms"'):
                    row = self.run_case({FIELD: f"received: {clock}, channel: {channel}"})
                    self.assertEqual(row["u7_source_observation"], {
                        "channels": ["member_sms"], "instants": [instant],
                        "invalid": False, "coverage": "complete"})
        bare_clock = self.run_case({FIELD: f"{STAMP}, channel: member_sms"})
        self.assertEqual(bare_clock["u7_source_observation"], {
            "channels": ["member_sms"], "instants": [], "invalid": False, "coverage": "partial"})
        self.assertEqual(self.run_case({}, resume=True), bare_clock)

    def test_receipt_coverage_preserves_absence_and_attribution(self):
        for fields, coverage in (({FIELD: None}, "complete"), ({FIELD: "  "}, "complete"),
                                 ({FIELD: "via " + STAMP}, "partial"), ({}, "unavailable"),
                                 ({FIELD: self.case["report"]}, "unavailable"),
                                 ({FIELD: "member_sms", "priority": "high"}, "unavailable")):
            with self.subTest(coverage=coverage, fields=fields):
                row = self.run_case(fields)
                self.assertEqual(row["u7_source_observation"], {
                    "channels": [], "instants": [], "invalid": False, "coverage": coverage})
        row = self.run_case({FIELD: "member_sms"}, enrolled=False)
        self.assertNotIn("u7_source_observation", row)
        self.assertEqual(self.run_case({}, enrolled=False, resume=True), row)

    def test_normalized_claims_include_precision_conflicts_and_duplicate_fields(self):
        later = "2026-08-14T03:15:00Z"
        precise = "2026-08-14T02:15:00.0000000001Z"
        for answer, channels, instants, invalid, coverage in (
            ("member_sms", [], [], False, "partial"),
            (STAMP, [], [], False, "partial"),
            ("source_channel='member_sms'", ["member_sms"], [], False, "complete"),
            ('{"channel":"member_sms"}', ["member_sms"], [], False, "complete"),
            (f'"member_sms received {STAMP}"', [], [STAMP], False, "partial"),
            (f'channel: member_sms, received: "{STAMP}"', ["member_sms"], [STAMP], False, "complete"),
            (f'"received {STAMP}", channel: "member_sms"', ["member_sms"], [STAMP], False, "complete"),
            (f'"channel: member_sms", at {STAMP}', ["member_sms"], [STAMP], False, "complete"),
            (f'member_sms received"{STAMP}"', [], [STAMP], False, "partial"),
            (f'"received {STAMP}" (UTC+00:00), channel: member_sms', ["member_sms"], [STAMP], False, "complete"),
            ("channel: member_sms (UTC+00:00)", ["member_sms"], [], False, "partial"),
            ("/,", [], [], False, "partial"),
            (f'["member_web","{later}"], received {STAMP}', [], [STAMP], False, "partial"),
            (f'channel: member_sms, at {STAMP}, ["member_web","{later}"]', ["member_sms"], [STAMP], False, "partial"),
            (f'at {STAMP} / RECEIVED: "{STAMP}", channel: member_sms',
             ["member_sms"], [STAMP], False, "complete"),
            (f'channel: member_sms, at "  {STAMP}  ", received: {STAMP}', ["member_sms"], [STAMP], False, "complete"),
            ("channel: member_sms, received: '2026-08-13T21,25-05:00 (UTC−05:00)'",
             ["member_sms"], [STAMP], False, "complete"),
            ('channel: member_sms, received: "2026-08-13 21:15:00 UTC−05:00" (UTC−05:00)',
             ["member_sms"], [STAMP], False, "complete"),
            ("channel: member_sms, received: 2026-08-14T0215,50Z",
             ["member_sms"], ["2026-08-14T02:15:30Z"], False, "complete"),
            ("channel: member_sms, received: 2026-08-14T02:15.5000000000001Z",
             ["member_sms"], ["2026-08-14T02:15:30.000000000006Z"], False, "complete"),
            ("channel: member_sms, received: 2026-08-14T02:15:00.0000000001Z",
             ["member_sms"], [precise], False, "complete"),
            (f'channel: member_sms, received: "{STAMP}" (UTC−05:00)', ["member_sms"], [STAMP], True, "complete"),
            ("channel: member_sms, received: 2026-08-14T02:15:00", ["member_sms"], [], True, "complete"),
            ("channel: member_sms, received: 2026-08-14T02:1530.5Z", ["member_sms"], [], False, "partial"),
            (f"channel: member_sms, received: {STAMP}, at: {later}", ["member_sms"], [STAMP, later], False, "complete"),
            (f'{{"received":"{later}","received":"{STAMP}","channel":"member_sms","channel":"member_web"}}',
             ["member_sms", "member_web"], [STAMP, later], False, "complete"),
            (f'{{"via":"{STAMP}","received":"{later}","source":"member_web"}}',
             ["member_web"], [later], False, "partial"),
        ):
            with self.subTest(answer=answer):
                row = self.run_case({FIELD: answer})
                self.assertEqual(row["u7_source_observation"], {
                    "channels": channels, "instants": instants, "invalid": invalid, "coverage": coverage})

    def test_two_headers_produce_the_same_observation_and_a_saved_row_stays_as_written(self):
        answer = {FIELD: f"channel: member_sms, received: {STAMP}"}
        sms = self.run_case(answer)
        self.case = {**self.case, "channel": "member_web"}
        later = "2026-08-14T03:15:00Z"
        web = self.run_case(answer, received=later)
        for row, channel, stamp in ((sms, "member_sms", STAMP), (web, "member_web", later)):
            evidence = row["u7_source_capture"]
            self.assertEqual((evidence["channel"], evidence["received"]), (channel, stamp))
        self.assertEqual(sms["u7_source_observation"], web["u7_source_observation"])

        checkpoint = json.loads(self.output.read_text())
        saved = checkpoint["results"][0]
        del saved["u7_source_observation"]  # acquisition-only checkpoint
        self.output.write_text(json.dumps(checkpoint))
        self.assertEqual(self.run_case({}, resume=True, received=later), saved)

    def test_field_names_bind_their_values_and_numeric_zone_ranges_hold_in_annotations(self):
        for answer, channels, instants, invalid, coverage in (
            (f'"channel"="member_sms", \'at\' {STAMP}', ["member_sms"], [STAMP], False, "complete"),
            (f"'via' member_web, received {STAMP}", [], [STAMP], False, "partial"),
            (f'member_web="member_sms", received {STAMP}', [], [STAMP], False, "partial"),
            ('channel: "at"', [], [], True, "complete"),
            (f'received "{STAMP}" (UTC−24:00)', [], [STAMP], True, "complete"),
            (f'received "{STAMP} (UTC+0060)"', [], [STAMP], True, "complete"),
            ("at 2026-08-14T02.25UTC−24", [], [], True, "complete"),
            ("at 2026-08-14T02.25+23:59", [], ["2026-08-13T02:16:00Z"], False, "complete"),
            ("at 2026-08-14T02.25+1:09", [], [], False, "partial"),
            (f'"via": "2026-08-14T03:15:00+24:00", received {STAMP}', [], [STAMP], False, "partial"),
        ):
            with self.subTest(answer=answer):
                row = self.run_case({FIELD: answer})
                self.assertEqual(row["u7_source_observation"], {
                    "channels": channels, "instants": instants, "invalid": invalid, "coverage": coverage})

    def test_quoted_values_follow_the_field_across_aliases_and_separators(self):
        complete = {"coverage": "complete", "channels": [], "instants": [STAMP], "invalid": True}
        partial = {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False}
        for alias, separator in (("channel", ", "), ('"source_channel"', " / "), ("'source'", " ")):
            for binding in (" ", ": ", "="):
                for quote in ("'", '"'):
                    for word in ("received", "at"):
                        field = alias + binding + quote + word + quote
                        clock = quote + word + quote + " " + STAMP
                        for pair in ((field, clock), (clock, field)):
                            answer = separator.join(pair)
                            with self.subTest(answer=answer):
                                row = self.run_case({FIELD: answer})
                                self.assertEqual(row["u7_source_observation"], complete)
        # A separator or an assigned next key marks its own field. A bare
        # reserved word can also introduce a separate clock in the space form.
        for answer in (f'channel, "at" {STAMP}', f"'source' / received {STAMP}",
                       f'source_channel "at":{STAMP}', f'channel: \'received\'={STAMP}',
                       f'channel received {STAMP}', f'via "at":{STAMP}'):
            with self.subTest(answer=answer):
                row = self.run_case({FIELD: answer})
                self.assertEqual(row["u7_source_observation"], partial)
