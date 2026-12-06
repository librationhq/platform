"""The fresh receipt metric and legacy grades on the same scripted fictional packets."""
import json
import os
import re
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

from evals.tranche import run_tranche as tranche, u7_case
from packages.spine.tests import db_util
from packages.spine.understand.client import CallResult
from packages.spine.understand.runs import prompt_hash


class TrancheSourceMetric(unittest.TestCase):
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

    def invoke(self, dispatch, *, fresh=True, standalone=False):
        self.corpus.write_text(json.dumps({"cases": [case for case, _ in dispatch]}))
        existing = json.loads(self.output.read_text())["results"] if self.output.exists() else []
        done_ids = {row["id"] for row in existing}
        pending = iter((case, answer) for case, answer in dispatch if case["id"] not in done_ids)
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
                    supplied = override(prompt) if callable(override) else override
                    fields = dict(supplied) if supplied.get("abstained") is True else {**fields, **supplied}
                    prompts[case["id"]] = prompt
                return CallResult(fields, 13, 7, "fictional-review")

            return call

        env = dict(SPINE_DATABASE_URL=db_util.DSN, TRANCHE_FILES=str(self.corpus), TRANCHE_OUT=str(self.output))
        with patch.dict(os.environ, env):
            if fresh:
                os.environ["TRANCHE_FRESH_U7"] = fresh if isinstance(fresh, str) else "measure"
            else:
                os.environ.pop("TRANCHE_FRESH_U7", None)
            with (patch.object(tranche.worker, "_ingredients", return_value=([], tranche._HARNESS.TAXONOMY_RELEASE, route)),
                  patch.object(tranche.worker, "build_call", side_effect=build),
                  redirect_stdout(StringIO())):
                if standalone:
                    with self.assertRaises(SystemExit) as done:
                        runpy.run_path(tranche.__file__, run_name="__main__")
                    self.assertEqual(done.exception.code, 0)
                else:
                    self.assertEqual(tranche.main(), 0)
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
                self.assertEqual(received.astimezone(timezone.utc).replace(microsecond=0),
                                 datetime.fromisoformat(capture["received"]))
                prompt = prompts[row["id"]]
                self.assertIn("  channel: " + channel + "\n", prompt.user)
                self.assertIn("  received: " + capture["received"] + "\n", prompt.user)
                self.assertEqual((hsh, model, prose), (prompt_hash(prompt), "corpus-scripted", 0))
        return result, steps

    def assert_legacy_equal(self, measured, legacy):
        for key in ("passed", "cases_run", "strata"):
            self.assertEqual(measured[key], legacy[key], key)
        for new, old in zip(measured["results"], legacy["results"], strict=True):
            for key in ("id", "passed", "disagreements", "carried", "route", "classes"):
                self.assertEqual(new[key], old[key], key)

    def test_four_route_controls_measure_source_without_changing_legacy_comparisons(self):
        # Same corpus inputs and scripted replies as the #774 third review.
        thin_report = self.packets[2]  # "somethings wrong with the door"
        missing = thin_report["expect_model"]["u7"]["location_or_asset"]
        source = "source_channel 'member_sms' / received " + self.stamp
        unknown_leaf = next(case for case in tranche.load_cases(["t2_tripwire_lanes.json"])
                            if case["id"] == "tw2.notbreathing.01")
        dispatch = []
        for route_case in [thin_report, unknown_leaf]:
            for filled in [False, True]:
                packet = {"source_and_timestamp": source, "location_or_asset": missing}
                case = dict(route_case, id=f"fictional.review.location.{len(dispatch)}",
                            classes=["u7.honest_missing"], tranche_u7_received_at=self.stamp,
                            expect_model=dict(route_case["expect_model"], u7=packet))
                reply = {"source_and_timestamp": source}
                if filled:
                    reply["location_or_asset"] = "fictional north corridor"
                dispatch.append((case, reply))

        legacy, calls = self.invoke(dispatch, fresh=False, standalone=True)
        self.assertEqual(len(calls), 28)
        self.assertFalse(legacy["results"][1]["passed"])
        self.assertEqual([d.split(":")[0] for d in legacy["results"][1]["disagreements"]],
                         ["u7.location_or_asset"])
        self.output.unlink()

        result, calls = self.invoke(dispatch, standalone=True)
        self.assertEqual(len(calls), 28)
        rows = result["results"]
        self.assertEqual([row["route"] for row in rows], ["continue"] * 2 + ["triage_review"] * 2)
        self.assertEqual([row["u7_fresh_source"] for row in rows], ["correct"] * 4)
        self.assertEqual(result["u7_fresh_source"], dict(correct=4, wrong=0, unavailable=0, n=4))
        self.assertEqual(len(self.run_ids), 8)
        self.assertEqual(len(self.report_ids), 8)
        replay, calls = self.invoke(dispatch, standalone=True)
        self.assertEqual(calls, [])
        self.assertEqual(replay["results"], rows)
        self.assertEqual(replay["strata"], result["strata"])
        self.assert_legacy_equal(result, legacy)
        self.assertEqual(result["u7_fresh_source"], replay["u7_fresh_source"])

    def test_whole_packet_abstention_keeps_its_legacy_failure(self):
        # The unknown U2 leaf routes all three to triage, including the good packet.
        base = next(case for case in tranche.load_cases(["t2_tripwire_lanes.json"])
                    if case["id"] == "tw2.notbreathing.01")
        oracle = dict(base["expect_model"], u7={"source_and_timestamp": None})
        base = dict(base, expect_model=oracle, tranche_u7_received_at=self.stamp)
        correct = {"source_and_timestamp": "channel: member_sms, received: " + self.stamp}
        replies = [correct, {}, dict(correct, priority="high")]
        dispatch = [(dict(base, id=f"fictional.review.triage.{i}"), reply)
                    for i, reply in enumerate(replies)]
        def abstained_runs():
            with psycopg.connect(db_util.DSN) as conn:
                return conn.execute(
                    "SELECT count(*), count(*) FILTER (WHERE output->>'abstained'='true' "
                    "AND output->>'cause'='invalid_output') FROM spine.ai_runs "
                    "WHERE step='u7' AND model_id='corpus-scripted'").fetchone()

        before = abstained_runs()
        legacy, calls = self.invoke(dispatch, fresh=False)
        self.assertEqual(len(calls), 21)
        rejection = legacy["results"][-1]["disagreements"]
        self.assertEqual(len(rejection), 1)
        self.assertIn("ABSTAINED (invalid_output)", rejection[0])
        self.assertIs(legacy["results"][-1]["passed"], False)
        self.output.unlink()

        scored, calls = self.invoke(dispatch)
        self.assertEqual(len(calls), 21)
        rows = scored["results"]
        self.assertEqual([r["route"] for r in rows], ["triage_review"] * 3)
        self.assertEqual([r["u7_fresh_source"] for r in rows],
                         ["correct", "unavailable", "unavailable"])
        self.assertEqual([r["u7_source_capture"]["reason"] for r in rows[1:]],
                         ["missing_field", "no_accepted_u7"])
        self.assertEqual(scored["u7_fresh_source"], dict(n=1, correct=1, wrong=0, unavailable=2))
        self.assert_legacy_equal(scored, legacy)
        self.assertEqual(rows[-1]["disagreements"], rejection)
        self.assertEqual(tuple(a - b for a, b in zip(abstained_runs(), before)), (6, 2))
        replay, calls = self.invoke(dispatch)
        self.assertEqual(calls, [])
        self.assertEqual(replay["results"], rows)
        self.assertEqual(replay["u7_fresh_source"], scored["u7_fresh_source"])

    def test_enrollment_unknowns_and_contradictions_keep_their_own_denominator(self):
        case = self.packets[1]
        correct = "channel: member_sms, received: " + self.stamp
        late = self.stamp.replace("02:15", "03:15")
        variants = [(correct, "correct"), (correct.replace("member_sms", "member_web"), "wrong"),
                    ("channel: member_sms, received: " + late + ", via " + self.stamp, "wrong"),
                    (correct + ", via " + late, "unavailable"),
                    ("channel: member_sms, received: 2026-08-14T02:15:00+24:00", "wrong"),
                    (None, "wrong"), (42, "unavailable"), (case["report"], "unavailable")]
        dispatch = [(dict(case, id=f"fictional.metric.{i}", tranche_u7_received_at=self.stamp),
                     {"source_and_timestamp": value}) for i, (value, _) in enumerate(variants)]
        dispatch += [(dict(case, id="fictional.metric.bad-fixture", tranche_u7_received_at="yesterday"),
                      {"source_and_timestamp": correct}), (case, {"source_and_timestamp": correct})]
        baseline, _ = self.invoke(dispatch, fresh=False)
        self.assertNotIn("u7_fresh_source", baseline)
        self.output.unlink()
        measured, calls = self.invoke(dispatch)
        self.assertEqual(len(calls), 7 * len(dispatch))
        self.assert_legacy_equal(measured, baseline)
        rows = measured["results"]
        self.assertEqual([row["u7_fresh_source"] for row in rows[:-1]],
                         [status for _, status in variants] + ["unavailable"])
        self.assertNotIn("u7_fresh_source", rows[-1])
        self.assertEqual(rows[-2]["u7_source_capture"]["reason"], "invalid_fixture_time")
        self.assertIn("string_sha256", rows[-3]["u7_source_capture"])
        self.assertEqual(measured["u7_fresh_source"], dict(n=5, correct=1, wrong=4, unavailable=4))

        self.output.unlink()
        unenrolled, calls = self.invoke([(case, {"source_and_timestamp": correct})])
        self.assertEqual(len(calls), 7)
        self.assertNotIn("u7_fresh_source", unenrolled)
        self.assertNotIn("u7_fresh_source", unenrolled["results"][0])

    def test_only_a_new_row_can_supply_a_measurement(self):
        answer = {"source_and_timestamp": "channel: member_sms, received: " + self.stamp}
        case = dict(self.packets[1], tranche_u7_received_at=self.stamp)
        first = [(case, answer)]
        old, _ = self.invoke(first, fresh=False)
        second = first + [(dict(case, id="fictional.metric.new"), answer)]
        measured, calls = self.invoke(second)
        self.assertEqual(len(calls), 7)
        self.assertEqual(measured["results"][0], old["results"][0])
        self.assertEqual(measured["results"][1]["u7_fresh_source"], "correct")
        self.assertEqual(measured["u7_fresh_source"], dict(n=1, correct=1, wrong=0, unavailable=1))
        # A process can stop after the case checkpoint and before its summary.
        self.output.write_text(json.dumps({
            "results": measured["results"], "grading_evidence": measured["grading_evidence"],
        }))
        for mode in (True, False):
            replay, calls = self.invoke(second, fresh=mode)
            self.assertEqual(calls, [])
            self.assertEqual(replay["results"], measured["results"])
            self.assertEqual(replay["strata"], measured["strata"])
            self.assertEqual(replay["u7_fresh_source"], measured["u7_fresh_source"])

    def test_old_captures_and_unknown_enrollment_survive_a_changed_corpus(self):
        case = self.packets[1]
        answer = {"source_and_timestamp": "channel: member_sms, received: " + self.stamp}
        observed = dict(case, id="fictional.earlier.observed", tranche_u7_received_at=self.stamp)
        unavailable = dict(case, id="fictional.earlier.invalid", tranche_u7_received_at="yesterday")
        unknown = dict(case, id="fictional.earlier.unknown")
        outside = dict(case, id="fictional.current.outside")
        cases = [observed, unavailable, unknown, outside]
        original, _ = self.invoke([(item, answer) for item in cases], fresh=False)
        rows = original["results"]
        self.assertEqual([r.get("u7_source_enrolled") for r in rows], [True, True, False, False])
        self.assertEqual([r["u7_source_capture"]["status"] for r in rows[:2]], ["observed", "unavailable"])
        # The first three rows predate the enrollment marker. Their stored
        # fields are exactly what acquisition and the earlier runner wrote.
        for row in rows[:3]:
            del row["u7_source_enrolled"]
        self.output.write_text(json.dumps({
            "results": rows, "grading_evidence": original["grading_evidence"],
        }))
        expected_source = dict(n=0, correct=0, wrong=0, unavailable=2, enrollment_unknown=1)
        for mode in (True, False):
            replay, calls = self.invoke([], fresh=mode, standalone=True)
            self.assertEqual(calls, [])
            self.assertEqual(replay["results"], rows)
            self.assertEqual(replay["strata"], original["strata"])
            self.assertEqual(replay["u7_fresh_source"], expected_source)
        selected = [(dict(unknown, tranche_u7_received_at=self.stamp), answer),
                    (dict(outside, tranche_u7_received_at=self.stamp), answer)]
        replay, calls = self.invoke(selected, fresh=True, standalone=True)
        self.assertEqual(calls, [])
        self.assertEqual(replay["results"][:2], rows[:2])
        self.assertEqual([r["resume_assessment"]["state"] for r in replay["results"][2:]],
                         ["unverified", "unverified"])
        self.assertEqual(replay["u7_fresh_source"], expected_source)

    def test_report_survives_a_mode_change_and_an_intermediate_checkpoint(self):
        base = self.packets[1]
        enrolled = dict(base, id="fictional.unmeasured", tranche_u7_received_at=self.stamp)
        outside = dict(base, id="fictional.new.outside")
        final = dict(base, id="fictional.new.enrolled", tranche_u7_received_at=self.stamp)
        reply = {"source_and_timestamp": "channel: member_sms, received: " + self.stamp}
        self.invoke([(enrolled, reply)], fresh=False)
        summary, steps = self.invoke([(enrolled, reply)])
        self.assertEqual(steps, [])
        self.assertEqual(summary["u7_fresh_source"], dict(n=0, correct=0, wrong=0, unavailable=1))
        seat = tranche.seat_the_case

        def interrupt(conn, case, **kwargs):
            if case["id"] == final["id"]:
                raise RuntimeError("fictional interruption after checkpoint")
            return seat(conn, case, **kwargs)

        with (patch.object(tranche, "seat_the_case", interrupt),
              self.assertRaisesRegex(RuntimeError, "after checkpoint")):
            self.invoke([(outside, reply), (final, reply)], fresh=False)
        partial = json.loads(self.output.read_text())
        self.assertNotIn("strata", partial)
        self.assertEqual([r["id"] for r in partial["results"]], [enrolled["id"], outside["id"]])
        resumed, steps = self.invoke([(final, reply)], fresh=False, standalone=True)
        self.assertEqual(len(steps), 7)
        self.assertEqual(resumed["results"][:2], partial["results"])
        self.assertNotIn("u7_fresh_source", resumed["results"][-1])
        self.assertEqual(resumed["u7_fresh_source"], dict(n=0, correct=0, wrong=0, unavailable=2))

    def test_measurement_uses_the_sql_bound_header_and_abstains_for_a_substitute_builder(self):
        case = dict(self.packets[1], tranche_u7_received_at=self.stamp)
        seat = tranche.seat_the_case
        actual = "2026-08-14T02:16:00.987654+00:00"

        def seat_web(conn, case, *, tenant_id, card_id, received=None):
            seat(conn, dict(case, channel="member_web"), tenant_id=tenant_id, card_id=card_id,
                 received=actual)

        values = ["channel: member_web, received: 2026-08-14T02:16:00Z",
                  "channel: member_sms, received: " + self.stamp]
        dispatch = [(dict(case, id=f"fictional.metric.seated.{i}"), {"source_and_timestamp": value})
                    for i, value in enumerate(values)]
        with patch.object(tranche, "seat_the_case", seat_web):
            measured, _ = self.invoke(dispatch)
        self.assertEqual([r["u7_fresh_source"] for r in measured["results"]], ["correct", "wrong"])
        with psycopg.connect(db_util.DSN) as conn:
            for row in measured["results"]:
                capture = row["u7_source_capture"]
                sql = conn.execute("SELECT source_channel, received_at FROM spine.reports WHERE report_id = %s",
                                   (capture["report_id"],)).fetchone()
                self.assertEqual((sql[0], sql[1].isoformat()), ("member_web", actual))
        self.output.unlink()
        original = tranche.worker.ratified_prompts
        with patch.object(tranche.worker, "ratified_prompts", side_effect=original):
            unknown, _ = self.invoke(dispatch)
        for row in unknown["results"]:
            self.assertEqual(row["u7_source_capture"]["reason"], "ambiguous_header")
            self.assertEqual(row["u7_fresh_source"], "unavailable")
        self.assertEqual(unknown["u7_fresh_source"], dict(n=0, correct=0, wrong=0, unavailable=2))

    def test_explicit_received_at_and_whole_case_edge_guards(self):
        thin = self.packets[2]
        triage = next(case for case in tranche.load_cases(["t2_tripwire_lanes.json"])
                      if case["id"] == "tw2.notbreathing.01")

        def echo_header(prompt):
            header = prompt.user.rsplit("\nREPORT\n", 1)[1]
            stamp, channel = re.match(r"  received: (\S+)\n  channel: (\w+)", header).groups()
            return {"source_and_timestamp": f"channel: {channel}, received: {stamp}"}

        invalid_clock = dict(thin, id="fictional.metric.explicit-invalid", received_at="2026-08-14T02:15:00",
                             expect_model=dict(thin["expect_model"], u7={"source_and_timestamp": None}))
        valid_clock = dict(thin, id="fictional.metric.explicit-valid", received_at=self.stamp,
                           expect_model=dict(thin["expect_model"], u7={"source_and_timestamp": None}))
        empty_u7_abstain = dict(triage, id="fictional.metric.empty-u7-abstain", tranche_u7_received_at=self.stamp,
                                expect_model={k: v for k, v in triage["expect_model"].items() if k != "u7"})
        dispatch = [
            (invalid_clock, echo_header),
            (valid_clock, echo_header),
            (empty_u7_abstain, {"abstained": True, "cause": "low_confidence"}),
        ]
        scored, steps = self.invoke(dispatch, fresh="1")
        self.assertEqual(len(steps), 7 * len(dispatch))
        r_invalid, r_valid, r_abstain = scored["results"]

        self.assertEqual(r_invalid["u7_source_capture"], {"status": "unavailable", "reason": "invalid_fixture_time"})
        self.assertEqual(r_invalid["u7_fresh_source"], "unavailable")
        self.assertEqual(r_invalid["unavailable_fields"], ["u7.source_and_timestamp"])
        self.assertEqual(r_invalid["disagreements"], [])
        self.assertIs(r_invalid["passed"], None)

        self.assertEqual(r_valid["u7_fresh_source"], "correct")
        self.assertEqual(r_valid["u7_source_capture"]["received"], self.stamp)
        self.assertIs(r_valid["passed"], True)
        self.assertNotIn("unavailable_fields", r_valid)

        self.assertEqual(r_abstain["u7_fresh_source"], "unavailable")
        self.assertIs(r_abstain["passed"], False)
        self.assertEqual(r_abstain["disagreements"],
                         ["u7: the case expects a claim, the machine ABSTAINED (low_confidence)"])
        self.assertNotIn("unavailable_fields", r_abstain)

        self.assertEqual(scored["u7_fresh_source"], dict(n=1, correct=1, wrong=0, unavailable=2))

        # A malformed non-sentinel dict on source_and_timestamp must record only
        # the malformed absence disagreement without falling into receipt checks.
        seal = ("run-1", False, None, True, {})
        packet = {"status": "accepted", "run_id": "run-1", "report_id": "rep-1",
                  "fields": {"source_and_timestamp": {"kind": "string"}}}
        capture = {"status": "observed", "run_id": "run-1", "report_id": "rep-1"}
        for cap, receipt in ((capture, "wrong"), (capture, "unavailable"), ({}, "unavailable")):
            errors, unknown = u7_case.grade(
                {"source_and_timestamp": {"bad": 1}}, None, seal, packet, cap, receipt, tranche._HARNESS.is_absent,
            )
            self.assertEqual(errors, ["u7.source_and_timestamp: malformed absence declaration"])
            self.assertEqual(unknown, [])
