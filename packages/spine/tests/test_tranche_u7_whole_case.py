"""Grade fictional packets after binding their fields to one stored U7 run."""
import json
import os
import re
import unittest
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace
from unittest.mock import patch

import psycopg

from evals.tranche import run_tranche as tranche, u7_case
from packages.spine.tests import db_util, test_review_769_receipt, test_tranche_u7_packet_evidence as fixture
from packages.spine.understand.client import CallResult
from packages.spine.understand.prompts import prompts_for
from packages.spine.understand.runs import prompt_hash


class WholeCase(unittest.TestCase):
    setUp = fixture.PacketEvidence.setUp
    invoke = fixture.PacketEvidence.invoke

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def grade(self, *args, **kwargs):
        with patch.dict(os.environ, TRANCHE_FRESH_U7="1"):
            row, seal = self.invoke(*args, **kwargs)
        self.assertEqual((row["u7_packet_evidence"]["report_id"], row["u7_packet_evidence"]["run_id"]),
                         seal[:2])
        return row

    def test_complete_authored_fields_equality_absence_and_unobserved_values(self):
        source = {fixture.SOURCE: "channel: member_sms, received: " + fixture.STAMP}
        blank = {"absent": "human fills"}
        authored = {fixture.SOURCE: None, "issue_description": "fictional hinge",
                    "location_or_asset": blank, "priority": blank, "responsible_team": blank,
                    "recommended_first_action": None, "rationale": "fictional reasoning",
                    "confidence": 1, "submitted_proof": ["a", "b", "a"],
                    "duplicate_links": [], "affected": [], "missing_information": [],
                    "policy_flags": ["b", "b", "a"], "proof_trail_from_intake": ["b"]}
        for route_case in (self.thin, self.triage):
            with self.subTest(route=route_case["id"]):
                good = self.grade(route_case, dict(source, submitted_proof=["b", "a", "a"]),
                                  authored=authored, omit=("location_or_asset", "priority", "affected"))
                self.assertIs(good["passed"], True)
                marker = "fictional other hinge"
                bad = self.grade(route_case, dict(source, location_or_asset="", issue_description=marker,
                                                  policy_flags=["b", "a", "a"], duplicate_links=["a"],
                                                  confidence=0.5), authored=authored)
                self.assertEqual({s.split(":")[0] for s in bad["disagreements"]}, {
                    "u7.issue_description", "u7.location_or_asset", "u7.policy_flags",
                    "u7.duplicate_links", "u7.confidence"})
                self.assertIs(bad["passed"], False)
                self.assertNotIn(marker, json.dumps(bad))
                # The raw string kind cannot decide equality. The SQL-bound
                # numeric comparison distinguishes the normalized values.
                for supplied, correct in (("1.0", True), ("0.5", False)):
                    normalized = self.grade(route_case, dict(source, confidence=supplied), authored=authored)
                    self.assertEqual(normalized["u7_packet_evidence"]["fields"]["confidence"], {"kind": "string"})
                    self.assertIs(normalized["passed"], correct)
                    self.assertEqual([d.split(":")[0] for d in normalized["disagreements"]],
                                     [] if correct else ["u7.confidence"])
                both = self.grade(route_case, {fixture.SOURCE: "unsupported fictional receipt",
                                               "location_or_asset": marker}, authored=authored)
                self.assertIs(both["passed"], False)
                self.assertEqual(both["unavailable_fields"], ["u7.source_and_timestamp"])
                self.assertEqual([s.split(":")[0] for s in both["disagreements"]], ["u7.location_or_asset"])

    def test_unavailable_receipt_preserves_only_comparisons_the_seal_can_make(self):
        human = {"absent": "human fills"}
        authored = {fixture.SOURCE: None, "confidence": 0.75, "priority": human, "responsible_team": human,
                    "duplicate_links": ["a", "b", "b"], "proof_trail_from_intake": ["a"],
                    "location_or_asset": {"absent": "unspecified"}}
        unknown = ["u7.location_or_asset", "u7.source_and_timestamp"]
        for case in (self.thin, self.triage):
            for bad in (False, True):
                with (self.subTest(route=case["expect"]["route"], bad=bad),
                      patch.dict(os.environ, TRANCHE_FRESH_U7="1")):
                    reply = {"confidence": 0.75, "duplicate_links": ["a", "a", "b"] if bad else ["b", "a", "b"],
                             "proof_trail_from_intake": [] if bad else ["a"], "location_or_asset": "fictional hinge"}
                    row, (_, _, seal) = self.invoke(case, reply, authored=authored, stamp="2026-08-14T02:15:00")
                    for field in ("confidence", "duplicate_links", "proof_trail_from_intake"):
                        self.assertEqual(seal[field], reply[field])
                    for field in ("priority", "responsible_team"):
                        self.assertIsNone(seal[field])
                    self.assertNotIn("location_or_asset", seal)
                    self.assertEqual(row["u7_fresh_source"], "unavailable")
                    self.assertEqual(row["unavailable_fields"], unknown)
                    self.assertIs(row["passed"], False if bad else None)
                    errors = sorted(d.split(":")[0] for d in row["disagreements"])
                    self.assertEqual(errors, ["u7.duplicate_links", "u7.proof_trail_from_intake"] if bad else [])

    def test_declared_and_undeclared_step_outcomes_remain_separate_from_fields(self):
        authored = {fixture.SOURCE: None}
        for case, outcome, passed in ((self.triage, {"cause": "invalid_output"}, True),
                                      (self.thin, {"cause": "invalid_output"}, False),
                                      (self.triage, {"cause": "low_confidence"}, False),
                                      (self.thin, {"cause": "invalid_output", "kind": "fictional-other"}, False)):
            declared = dict(case, expect=dict(case["expect"], abstained={"u7": outcome}))
            row = self.grade(declared, {"priority": "fictional override"}, authored=authored)
            self.assertEqual(row["u7_packet_evidence"]["cause"], "invalid_output")
            self.assertIs(row["passed"], passed, row["disagreements"])
            self.assertEqual(bool(row["disagreements"]), passed is False)
            self.assertNotIn("unavailable_fields", row)
            self.assertNotIn("fictional-other", json.dumps(row))
        declined = self.grade(self.thin, {"abstained": True, "cause": "low_confidence"}, authored=authored)
        self.assertFalse(declined["passed"])
        self.assertIn("ABSTAINED (low_confidence)", declined["disagreements"][0])
        # A real transport failure has a U7 seal but no returned packet or field evidence.
        with patch.dict(os.environ, TRANCHE_FRESH_U7="1"):
            failed, (_, _, sealed) = self.invoke(self.thin, ConnectionError("fixture"), authored=authored)
        self.assertEqual(sealed["cause"], "transport_error")
        self.assertFalse(failed["passed"])
        self.assertIn("ABSTAINED (transport_error)", failed["disagreements"][0])
        self.assertNotIn("unavailable_fields", failed)

    def test_unbound_reply_cannot_earn_fields_and_other_steps_keep_their_disagreements(self):
        authored = {fixture.SOURCE: None, "location_or_asset": {"absent": "location was unspecified"}}
        source = {fixture.SOURCE: "channel: member_sms, received: " + fixture.STAMP}
        self.grade(self.thin, source, authored=authored)
        stale = self.prompts[-1]

        def cached(conn, card, step, *args, **kwargs):
            return stale if step == "u7" else prompts_for(conn, card, step, *args, **kwargs)

        other = dict(self.thin, id="fictional.unbound")
        with patch.dict(os.environ, TRANCHE_FRESH_U7="1"):
            unknown, _ = self.invoke(other, source, authored=authored, builder=cached)
        self.assertEqual(unknown["unavailable_fields"], ["u7.location_or_asset", "u7.source_and_timestamp"])
        self.assertIs(unknown["passed"], None)
        self.assertEqual(unknown["disagreements"], [])

        tested = dict(self.thin, expect_model=dict(self.thin["expect_model"], u1={"person_implicating": True}))
        real_response = fixture.tranche._HARNESS.response_for
        with patch.object(fixture.tranche._HARNESS, "response_for",
                          side_effect=lambda case, step: real_response(self.thin, step)):
            legacy, _ = self.invoke(tested, source, authored=authored)
            fresh = self.grade(tested, source, authored=authored)
        non_packet = [d for d in legacy["disagreements"] if d.startswith("u1.")]
        self.assertTrue(non_packet)
        self.assertEqual(fresh["disagreements"], non_packet)
        self.assertFalse(fresh["passed"])

    def test_legacy_prefix_survives_new_unknown_grade_and_mode_changes(self):
        cli = test_review_769_receipt.ReceiptReview()
        cli.setUp()
        self.addCleanup(cli.doCleanups)
        good = "channel: member_sms, received: " + fixture.STAMP
        authored = {fixture.SOURCE: good, "location_or_asset": {"absent": "not supplied"}}
        template = dict(self.thin, expect_model=dict(self.thin["expect_model"], u7=authored),
                        tranche_u7_received_at=fixture.STAMP, classes=["u7.honest_missing"])
        old = dict(template, id="fictional.legacy.prefix")
        new = dict(template, id="fictional.fresh.suffix")
        original, calls = cli.invoke([(old, {fixture.SOURCE: good, "location_or_asset": "fictional hallway"})],
                                     fresh=False)
        self.assertEqual(len(calls), 7)
        saved = original["results"][0]
        self.assertIs(saved["passed"], False)
        self.assertNotIn("u7_fresh_source", saved)
        cli.output.write_text(json.dumps({"results": [saved]}))
        resumed, calls = cli.invoke([(new, {})])
        self.assertEqual(len(calls), 7)
        self.assertEqual(resumed["results"][0], saved)
        self.assertIs(resumed["results"][1]["passed"], None)
        self.assertEqual(resumed["u7_fresh_source"], {"correct": 0, "wrong": 0, "unavailable": 2, "n": 0})
        self.assertEqual((resumed["strata"]["u7.honest_missing"]["n"],
                          resumed["strata"]["u7.honest_missing"]["unavailable"]), (1, 1))
        replay, calls = cli.invoke([], fresh=False)
        self.assertEqual(calls, [])
        for field in ("results", "strata", "u7_fresh_source"):
            self.assertEqual(replay[field], resumed[field])

    def test_shipped_declarations_read_the_actual_dispatched_report_clock(self):
        cases = tranche.load_cases(["packet_blanks.json"])
        pending = iter(cases)
        steps, prompts = [], []
        route = SimpleNamespace(provider=None, model_id="corpus-scripted", model_version="structural")

        def build(*args, **kwargs):
            case = next(pending)

            def call(step, prompt, on_progress):
                steps.append(step)
                on_progress()
                fields = tranche._HARNESS.response_for(case, step)
                if step == "u7":
                    prompts.append(prompt)
                    header = prompt.user.rsplit("\nREPORT\n", 1)[1]
                    stamp, channel = re.match(r"  received: (\S+)\n  channel: (\w+)", header).groups()
                    if len(prompts) == 2:
                        channel = "member_web"
                        fields["location_or_asset"] = "fictional invented location"
                    fields[fixture.SOURCE] = f"channel: {channel}, received: {stamp}"
                return CallResult(fields, 13, 7, "fictional-whole-case")
            return call

        env = dict(TRANCHE_FRESH_U7="1", TRANCHE_FILES="packet_blanks.json", TRANCHE_OUT=str(self.output),
                   SPINE_DATABASE_URL=db_util.DSN)
        with (patch.dict(os.environ, env),
              patch.object(tranche.worker, "_ingredients", return_value=([], tranche._HARNESS.TAXONOMY_RELEASE, route)),
              patch.object(tranche.worker, "build_call", side_effect=build), redirect_stdout(StringIO())):
            self.assertEqual(tranche.main(), 0)
            self.assertEqual(len(steps), 21)
            result = json.loads(self.output.read_bytes())
            self.assertEqual(tranche.main(), 0)
            self.assertEqual(len(steps), 21)
        self.assertEqual(json.loads(self.output.read_bytes())["results"], result["results"])
        self.assertEqual(result["u7_fresh_source"], dict(n=2, correct=1, wrong=1, unavailable=0))
        first, second, third = result["results"]
        self.assertIs(first["passed"], True)
        self.assertIs(second["passed"], False)
        self.assertEqual({d.split(":")[0] for d in second["disagreements"]},
                         {"u7.location_or_asset", "u7.source_and_timestamp"})
        self.assertNotIn("u7_fresh_source", third)
        with psycopg.connect(db_util.DSN) as conn:
            for row, prompt in zip([first, second], prompts):
                capture = row["u7_source_capture"]
                record, = conn.execute(
                    "SELECT a.prompt_hash, r.source_channel, r.received_at, a.model_id "
                    "FROM spine.ai_runs a JOIN spine.reports r USING (tenant_id, card_id) WHERE a.step='u7' "
                    "AND a.run_id=%s AND r.report_id=%s", (capture["run_id"], capture["report_id"])).fetchall()
                hsh, channel, received, model = record
                self.assertEqual((hsh, channel, model), (prompt_hash(prompt), capture["channel"], "corpus-scripted"))
                self.assertEqual(received.strftime("%Y-%m-%dT%H:%M:%SZ"), capture["received"])
                self.assertIn("  received: " + capture["received"] + "\n", prompt.user)

    def test_undeclared_abstention_without_authored_u7_still_disagrees(self):
        # On a triage-routed case, route stays 'triage_review' when U7 abstains,
        # so an empty expect_model.u7 must not fail open as passed=True.
        no_u7 = dict(
            self.triage,
            id="fictional.enrolled.no-authored-u7",
            expect_model={k: v for k, v in self.triage["expect_model"].items() if k != "u7"},
        )
        for reply, cause in (
            ({"abstained": True, "cause": "low_confidence"}, "low_confidence"),
            ({"priority": "fictional override"}, "invalid_output"),
        ):
            with self.subTest(cause=cause):
                row = self.grade(no_u7, reply)
                self.assertIs(row["passed"], False)
                self.assertEqual(row["disagreements"],
                                 [f"u7: the case expects a claim, the machine ABSTAINED ({cause})"])
                self.assertNotIn("unavailable_fields", row)
        with patch.dict(os.environ, TRANCHE_FRESH_U7="1"):
            failed, (_, _, sealed) = self.invoke(no_u7, ConnectionError("fixture"))
        self.assertEqual(sealed["cause"], "transport_error")
        self.assertIs(failed["passed"], False)
        self.assertEqual(failed["disagreements"],
                         ["u7: the case expects a claim, the machine ABSTAINED (transport_error)"])
        self.assertNotIn("unavailable_fields", failed)
        declared = dict(no_u7, expect=dict(no_u7["expect"], abstained={"u7": {"cause": "invalid_output"}}))
        ok = self.grade(declared, {"priority": "fictional override"})
        self.assertIs(ok["passed"], True)
        self.assertEqual(ok["disagreements"], [])
        self.assertNotIn("unavailable_fields", ok)

    def test_invalid_explicit_received_at_leaves_capture_unavailable_without_clock_fallback(self):
        cases = [
            dict(self.thin, id="fictional.received-at.unzoned", received_at="2026-08-14T02:15:00",
                 expect_model=dict(self.thin["expect_model"], u7={fixture.SOURCE: None})),
            dict(self.thin, id="fictional.received-at.invalid", received_at="yesterday",
                 expect_model=dict(self.thin["expect_model"], u7={fixture.SOURCE: None})),
            dict(self.thin, id="fictional.received-at.valid", received_at=fixture.STAMP,
                 expect_model=dict(self.thin["expect_model"], u7={fixture.SOURCE: None})),
        ]
        self.corpus.write_text(json.dumps({"cases": cases}))
        self.output.unlink(missing_ok=True)
        pending = iter(cases)
        route = SimpleNamespace(provider=None, model_id="corpus-scripted", model_version="structural")

        def build(*args, **kwargs):
            case = next(pending)

            def call(step, prompt, on_progress):
                on_progress()
                fields = tranche._HARNESS.response_for(case, step)
                if step == "u7":
                    header = prompt.user.rsplit("\nREPORT\n", 1)[1]
                    stamp, channel = re.match(r"  received: (\S+)\n  channel: (\w+)", header).groups()
                    fields[fixture.SOURCE] = f"channel: {channel}, received: {stamp}"
                return CallResult(fields, 11, 7, "fictional-explicit-clock")

            return call

        env = dict(TRANCHE_FRESH_U7="1", TRANCHE_FILES=str(self.corpus), TRANCHE_OUT=str(self.output),
                   SPINE_DATABASE_URL=db_util.DSN)
        with (patch.dict(os.environ, env),
              patch.object(tranche.worker, "_ingredients", return_value=([], tranche._HARNESS.TAXONOMY_RELEASE, route)),
              patch.object(tranche.worker, "build_call", side_effect=build), redirect_stdout(StringIO())):
            self.assertEqual(tranche.main(), 0)
        result = json.loads(self.output.read_bytes())
        unzoned, invalid, valid = result["results"]
        for bad in (unzoned, invalid):
            self.assertEqual(bad["u7_source_capture"], {"status": "unavailable", "reason": "invalid_fixture_time"})
            self.assertEqual(bad["u7_packet_evidence"], {"status": "unavailable", "reason": "invalid_fixture_time"})
            self.assertEqual(bad["u7_fresh_source"], "unavailable")
            self.assertEqual(bad["unavailable_fields"], ["u7.source_and_timestamp"])
            self.assertEqual(bad["disagreements"], [])
            self.assertIs(bad["passed"], None)
        self.assertEqual(valid["u7_source_capture"]["status"], "observed")
        self.assertEqual(valid["u7_source_capture"]["received"], fixture.STAMP)
        self.assertEqual(valid["u7_fresh_source"], "correct")
        self.assertEqual(valid["disagreements"], [])
        self.assertNotIn("unavailable_fields", valid)
        self.assertIs(valid["passed"], True)
        self.assertEqual(result["u7_fresh_source"], dict(n=1, correct=1, wrong=0, unavailable=2))

    def test_malformed_source_and_timestamp_dict_skips_receipt_check(self):
        seal = ("run-1", False, None, True, {})
        packet = {
            "status": "accepted",
            "run_id": "run-1",
            "report_id": "rep-1",
            "fields": {fixture.SOURCE: {"kind": "string"}},
        }
        observed = {"status": "observed", "run_id": "run-1", "report_id": "rep-1"}
        unbound = {"status": "unavailable", "reason": "invalid_fixture_time"}
        for bad_authored in ({"bad": 1}, {"absent": ""}, {"absent": "   "}):
            authored = {fixture.SOURCE: bad_authored}
            for label, capture, receipt in (
                ("wrong_receipt", observed, "wrong"),
                ("unavailable_receipt", observed, "unavailable"),
                ("correct_receipt", observed, "correct"),
                ("unbound_capture", unbound, "unavailable"),
            ):
                with self.subTest(authored=bad_authored, mode=label):
                    errors, unknown = u7_case.grade(
                        authored, None, seal, packet, capture, receipt, tranche._HARNESS.is_absent,
                    )
                    self.assertEqual(errors, ["u7.source_and_timestamp: malformed absence declaration"])
                    self.assertEqual(unknown, [])
