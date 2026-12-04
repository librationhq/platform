"""Bounded field evidence from an actual fictional packet on either route."""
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
from packages.spine.understand.prompts import prompts_for
from packages.spine.understand.runs import prompt_hash


SOURCE = "source_and_timestamp"
STAMP = "2026-08-14T02:15:00Z"
PACKET = "u7_packet_evidence"


class PacketEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def setUp(self):
        directory = Path(self.enterContext(TemporaryDirectory()))
        self.corpus = directory / "cases.json"
        self.output = directory / "results.json"
        self.thin = tranche.load_cases(["packet_blanks.json"])[2]
        self.triage = next(case for case in tranche.load_cases(["t2_tripwire_lanes.json"])
                           if case["id"] == "tw2.notbreathing.01")
        self.seals = set()
        self.prompts = []

    def invoke(self, case, packet, *, omit=(), authored=None, stamp=STAMP, resume=False, builder=prompts_for):
        case = dict(case)
        if authored is not None:
            case["expect_model"] = dict(case["expect_model"], u7=authored)
        if stamp is not None:
            case["tranche_u7_received_at"] = stamp
        self.corpus.write_text(json.dumps({"cases": [case]}))
        if not resume:
            self.output.unlink(missing_ok=True)
        dispatch = []
        route = SimpleNamespace(provider=None, model_id="corpus-scripted", model_version="structural")

        def call(step, prompt, on_progress):
            on_progress()
            result = tranche._HARNESS.response_for(case, step)
            if step == "u7":
                dispatch.append(prompt)
                self.prompts.append(prompt)
                if isinstance(packet, ConnectionError):
                    raise packet
                for name in omit:
                    result.pop(name, None)
                result.update(packet)
                if result.get("abstained") is True:
                    result = packet
            return CallResult(result, 11, 7, "fictional-packet")

        with (patch.dict(os.environ, TRANCHE_FILES=str(self.corpus), TRANCHE_OUT=str(self.output),
                         SPINE_DATABASE_URL=db_util.DSN),
              patch.object(tranche.worker, "ratified_prompts", builder),
              patch.object(tranche.worker, "_ingredients", return_value=([], tranche._HARNESS.TAXONOMY_RELEASE, route)),
              patch.object(tranche.worker, "build_call", return_value=call) as assemble,
              patch.object(tranche, "seat_the_case", wraps=tranche.seat_the_case) as seat,
              redirect_stdout(StringIO())):
            self.assertEqual(tranche.main(), 0)
        result = json.loads(self.output.read_bytes())
        row, = result["results"]
        self.assertEqual(assemble.call_count, int(not resume))
        if resume:
            self.assertEqual(dispatch, [])
            return row, None
        card = seat.call_args.kwargs["card_id"]
        with psycopg.connect(db_util.DSN) as conn:
            (report, run, hsh, tokens, model, output, prose), = conn.execute(
                "SELECT r.report_id, a.run_id, a.prompt_hash, a.tokens_in, a.model_id, a.output, "
                "(SELECT count(*) FROM spine.ai_prose p WHERE p.run_id = a.run_id) "
                "FROM spine.reports r JOIN spine.ai_runs a USING (tenant_id,card_id) "
                "WHERE r.card_id=%s AND a.step='u7'", (card,)).fetchall()
        self.assertNotIn(run, self.seals)
        self.seals.add(run)
        self.assertEqual((hsh, model, prose), (prompt_hash(dispatch[0]), "corpus-scripted", 0))
        if not isinstance(packet, ConnectionError):
            self.assertEqual(tokens, 11)
        self.assertNotIn("location_or_asset", output)
        return row, (str(report), str(run), output)

    def test_omitted_null_and_supplied_locations_on_both_public_routes(self):
        packet = {SOURCE: f"member_sms received {STAMP}"}
        missing = self.thin["expect_model"]["u7"]["location_or_asset"]
        authored = {SOURCE: packet[SOURCE], "location_or_asset": missing}
        for case, route in ((self.thin, "continue"), (self.triage, "triage_review")):
            outputs = []
            for label, added in (("omitted", {}), ("null", {"location_or_asset": None}),
                                 ("string", {"location_or_asset": "fictional north corridor"})):
                with self.subTest(route=route, kind=label):
                    row, (report, run, sealed) = self.invoke(case, {**packet, **added},
                                                             omit=("location_or_asset",), authored=authored)
                    self.assertEqual(row["route"], route)
                    self.assertFalse(sealed.get("abstained", False))
                    outputs.append(sealed)
                    self.assertEqual((row["u7_source_capture"]["report_id"], row["u7_source_capture"]["run_id"]),
                                     (report, run))
                    evidence = row[PACKET]
                    self.assertEqual(evidence, {"report_id": report, "run_id": run, "status": "accepted",
                                                "fields": {SOURCE: {"kind": "string"},
                                                           "location_or_asset": {"kind": label}}})
                    replay, _ = self.invoke(case, {}, authored=authored, resume=True)
                    self.assertEqual(replay, row)
            self.assertEqual(outputs, [outputs[0]] * 3)  # SQL defaults/withholding erase the difference.

    def test_literal_and_multiset_comparisons_keep_only_bounded_evidence(self):
        authored = dict(issue_description="fictional loose hinge", recommended_first_action="inspect bracket",
                        location_or_asset="fictional corridor", missing_information=["a", "b", "a"],
                        affected=["b", "a"], responsible_team={"absent": "human fills"},
                        priority={"absent": "human fills"})
        packet = dict(issue_description="fictional loose hinge", recommended_first_action="fictional different action",
                      location_or_asset=None, missing_information=["a", "a", "b"], affected=["a", "a"],
                      priority=None)
        row, _ = self.invoke(self.thin, packet, omit=(SOURCE, "responsible_team"), authored=authored)
        facts = row[PACKET]["fields"]
        self.assertEqual(facts, {SOURCE: {"kind": "omitted"}, "issue_description": {"kind": "string", "equals_authored": True},
                                 "recommended_first_action": {"kind": "string", "equals_authored": False},
                                 "location_or_asset": {"kind": "null"}, "missing_information": {"kind": "array", "equals_authored": True},
                                 "affected": {"kind": "array", "equals_authored": False}, "priority": {"kind": "null"},
                                 "responsible_team": {"kind": "omitted"}})
        self.assertNotIn("fictional different action", json.dumps(row[PACKET]))
        # Empty arrays/strings are supplied values. A different declared literal
        # changes the equality bit without changing the captured shape.
        packet.update(recommended_first_action="", missing_information=[], affected=[])
        altered = dict(authored, issue_description="different authored issue", missing_information=[])
        other, _ = self.invoke(self.thin, packet, omit=(SOURCE, "responsible_team"), authored=altered)
        fields = other[PACKET]["fields"]
        for name, kind, matches in (("recommended_first_action", "string", False),
                                    ("issue_description", "string", False), ("missing_information", "array", True),
                                    ("affected", "array", False)):
            self.assertEqual(fields[name], {"kind": kind, "equals_authored": matches})
        blank, _ = self.invoke(self.thin, {}, omit=("missing_information",), authored=authored)
        self.assertEqual(blank[PACKET]["fields"]["missing_information"], {"kind": "omitted"})

    def test_returned_source_type_survives_a_sealed_rejection_without_becoming_an_accepted_field(self):
        for fields, kind in (({SOURCE: None}, "null"), ({SOURCE: "member_sms"}, "string"),
                             ({SOURCE: ["member_sms"]}, "array"), ({SOURCE: {}}, "object"),
                             ({SOURCE: 5}, "number"), ({SOURCE: True}, "boolean"),
                             ({SOURCE: "member_sms", "issue_description": ""}, "string")):
            with self.subTest(kind=kind, other_invalid="issue_description" in fields):
                row, (report, run, sealed) = self.invoke(self.thin, fields)
                rejected = sealed.get("cause") == "invalid_output"
                self.assertEqual(rejected, kind not in {"null", "string"} or "issue_description" in fields)
                facts = row[PACKET]
                self.assertEqual((facts["report_id"], facts["run_id"], facts["status"], facts["fields"][SOURCE]),
                                 (report, run, "rejected" if rejected else "accepted", {"kind": kind}))
                if rejected:
                    self.assertEqual(facts["cause"], "invalid_output")
                    self.assertEqual(row["u7_source_capture"], {"status": "unavailable", "reason": "no_accepted_u7"})
        row, (report, run, sealed) = self.invoke(self.thin, {"abstained": True, "cause": "low_confidence"})
        self.assertEqual(sealed.get("cause"), "low_confidence")
        self.assertEqual(row[PACKET], {"status": "abstained", "cause": "low_confidence",
                                      "report_id": report, "run_id": run})

    def test_authored_claim_metadata_and_packet_lists_remain_bounded(self):
        authored = {"rationale": "fictional bracket inspection", "confidence": 1,
                    "proof_trail_from_intake": ["a", "b", "a"], "submitted_proof": ["a", "a", "b"]}
        case = dict(self.thin, expect_model=dict(self.thin["expect_model"], u7=authored))
        tranche._HARNESS.validate(case)
        for confidence, equal in ((1.0, True), (0.5, False)):
            with self.subTest(equal=equal):
                packet = {"rationale": "fictional bracket inspection", "confidence": confidence,
                          "proof_trail_from_intake": ["b", "a", "a"], "submitted_proof": ["a", "b", "b"]}
                row, (_, _, sealed) = self.invoke(case, packet)
                self.assertFalse(sealed.get("abstained", False))
                facts = row[PACKET]["fields"]
                self.assertEqual(facts["rationale"], {"kind": "string", "equals_authored": True})
                self.assertEqual(facts["confidence"], {"kind": "number", "equals_authored": equal})
                self.assertEqual(facts["proof_trail_from_intake"], {"kind": "array", "equals_authored": True})
                self.assertEqual(facts["submitted_proof"], {"kind": "array", "equals_authored": False})

    def test_invalid_or_future_input_cannot_introduce_a_field_or_invent_a_comparison(self):
        authored = {"submitted_proof": [], "proof_trail_from_intake": [], "fictional_future_field": None}
        case = dict(self.thin, expect_model=dict(self.thin["expect_model"], u7=authored),
                    expect=dict(self.thin["expect"], abstained={"u7": {"cause": "invalid_output"}}))
        tranche._HARNESS.validate(case)
        envelope = {"abstained": True, "cause": "low_confidence", "fictional_future_field": "fictional marker"}
        row, (_, _, sealed) = self.invoke(case, envelope)
        self.assertEqual(sealed["cause"], "invalid_output")
        evidence = row[PACKET]
        self.assertEqual((evidence["status"], evidence.get("reason")), ("rejected", "no_packet_object"))
        self.assertNotIn("fields", evidence)
        mixed = dict(envelope, submitted_proof=[{}], proof_trail_from_intake=None)
        row, (_, _, sealed) = self.invoke(case, mixed)
        self.assertEqual(sealed["cause"], "invalid_output")
        self.assertEqual(row[PACKET]["fields"], {"submitted_proof": {"kind": "array"},
                                                "proof_trail_from_intake": {"kind": "null"},
                                                SOURCE: {"kind": "omitted"}})
        self.assertNotIn("fictional_future_field", row[PACKET]["fields"])
        self.assertNotIn("fictional marker", json.dumps(row[PACKET]))

    def test_identical_prompt_from_another_card_cannot_supply_any_fields(self):
        first, _ = self.invoke(self.thin, {SOURCE: "member_sms"})
        original = self.prompts[-1]

        def cached(conn, card, step, *args, **kwargs):
            return original if step == "u7" else prompts_for(conn, card, step, *args, **kwargs)

        second = dict(self.thin, id="fictional.same-words-next-card")
        for packet in ({SOURCE: None}, {SOURCE: []}):
            stale, _ = self.invoke(second, packet, builder=cached)
            self.assertEqual(stale[PACKET], {"status": "unavailable", "reason": "ambiguous_header"})
        fresh, _ = self.invoke(second, {SOURCE: None})
        self.assertEqual(original, self.prompts[-1])
        self.assertIsNot(original, self.prompts[-1])
        self.assertNotEqual(first[PACKET]["report_id"], fresh[PACKET]["report_id"])
        self.assertNotEqual(first[PACKET]["run_id"], fresh[PACKET]["run_id"])
        self.assertEqual(fresh[PACKET]["fields"][SOURCE], {"kind": "null"})

    def test_sealed_transport_failure_observes_no_packet(self):
        row, (_, _, sealed) = self.invoke(self.thin, ConnectionError("fictional unavailable"))
        self.assertEqual(sealed.get("cause"), "transport_error")
        self.assertEqual(row[PACKET], {"status": "unavailable", "reason": "no_observed_reply"})
        self.assertEqual(row["u7_source_capture"], {"status": "unavailable", "reason": "no_accepted_u7"})

    def test_unenrolled_and_old_saved_rows_keep_their_grades(self):
        old, _ = self.invoke(self.thin, {}, stamp=None)
        self.assertNotIn(PACKET, old)
        resumed, _ = self.invoke(self.thin, {}, stamp=None, resume=True)
        self.assertEqual(old, resumed)
        re_enrolled, _ = self.invoke(self.thin, {}, resume=True)
        self.assertNotIn(PACKET, re_enrolled)
        self.assertFalse(re_enrolled["passed"])
        self.assertEqual(re_enrolled["resume_assessment"]["state"], "unverified")
        new, _ = self.invoke(self.thin, {})
        for key in ("route", "passed", "carried", "disagreements", "classes"):
            self.assertEqual(new[key], old[key])
        bad, _ = self.invoke(self.thin, {}, stamp="not a fixture timestamp")
        self.assertEqual(bad[PACKET], {"status": "unavailable", "reason": "invalid_fixture_time"})
