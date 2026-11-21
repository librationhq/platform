"""Ruling 22 (2026-09-03): several fictional arrivals, one card."""
from contextlib import contextmanager
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import psycopg

from packages.spine.tests import corpus_harness as H, db_util

CASE = {
    "id": "scenario.three-arrivals",
    "classes": ["u1.not_campus"],
    "cites": "Ruling 22 of 2026-09-03, structural pipeline scenario",
    "provenance": {"mark": "BUILD_AUTHORED"},
    "reports": [
        {
            "report": "What time does the library at Cedar Park close tonight?",
            "received_at": "2026-11-21T09:30:00Z",
            "channel": "member_web",
            "tier": "authenticated_member",
        },
        {
            "report": "I meant the library by Cedar Park, across town.",
            "received_at": "2026-11-21T09:31:00Z",
            "channel": "campus_email",
            "tier": "email_domain_verified",
            "lane": "lep_low_confidence",
        },
        {
            "report": "I only need to know their hours on Saturday.",
            "received_at": "2026-11-21T09:32:00Z",
            "channel": "member_sms",
            "tier": "unverified",
            "lane": "normal",
        },
    ],
    "expect_model": {
        "u1": {"campus_relevant": False, "emergency_like": False, "person_implicating": False},
    },
    "expect": {"route": "triage_review"},
    "expect_after_each": [
        {"overlay": "none", "queue_tier": "normal", "deflection_seal": False},
        {"overlay": "none", "queue_tier": "lep_low_confidence", "deflection_seal": False},
        {"overlay": "none", "queue_tier": "lep_low_confidence", "deflection_seal": False},
    ],
}


class MultiReportCorpusShape(unittest.TestCase):
    def test_ordinary_loader_accepts_multi_and_legacy_cases(self):
        legacy = H.load()[0]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "mixed.json").write_text(json.dumps({"cases": [legacy, CASE]}))
            cases = H.load(root)
        self.assertEqual([case["id"] for case in cases], [legacy["id"], CASE["id"]])
        self.assertEqual(cases[1]["reports"], CASE["reports"])
        self.assertFalse(H.countable(cases[1]))

    def test_shape_refuses_unpaired_or_invalid_report_expectations(self):
        for field, value in (
            ("received_at", "2026-11-21T09:31:00"),
            ("received_at", "2026-11-21T09:29:00Z"),
            ("channel", "fictional_unknown_channel"),
            ("tier", "fictional_unknown_tier"),
            ("lane", "fictional_unknown_lane"),
        ):
            with self.subTest(field=field, value=value):
                case = deepcopy(CASE)
                case["reports"][1][field] = value
                with self.assertRaisesRegex(H.DefectiveCase, rf"report 2.*{field}"):
                    H.validate(case)
        case = deepcopy(CASE)
        case["expect_after_each"].pop()
        with self.assertRaisesRegex(H.DefectiveCase, "expect_after_each"):
            H.validate(case)

    def test_person_data_scan_visits_each_report(self):
        case = deepcopy(CASE)
        case["reports"][1]["report"] += " Contact second@" + "example.invalid."
        with self.assertRaisesRegex(H.DefectiveCase, r"person-data.*reports\[1\]"):
            H.validate(case)

    @contextmanager
    def run_with_stubs(self):
        with (
            patch.object(H, "seat_the_case", side_effect=["first", "second", "third"]) as seat,
            patch.object(H, "understand_and_route", return_value={"route": "triage_review"}) as walk,
            patch.object(H, "graph_release_in_force", return_value="meridian-ridge-graph/v0"),
            patch.object(H, "_scenario_checkpoint", side_effect=CASE["expect_after_each"]),
        ):
            yield seat, walk

    def test_three_checkpoints_and_cumulative_inputs(self):
        with self.run_with_stubs() as (seat, walk):
            result = H.run(None, CASE, tenant_id="fixture-tenant", card_id="card")
        self.assertEqual(result["after_each"], CASE["expect_after_each"])
        self.assertEqual(seat.call_count, 3)
        self.assertEqual([call.kwargs["card_id"] for call in walk.call_args_list], ["card"] * 3)
        self.assertEqual([call.kwargs["input_refs"] for call in walk.call_args_list], [
            ["report:first"], ["report:first", "report:second"],
            ["report:first", "report:second", "report:third"],
        ])

    def test_run_checks_each_arrival_before_it_seats_the_next(self):
        for field, value in (
            ("overlay", "engaged"), ("queue_tier", "tripwire_lexicon"), ("deflection_seal", True),
        ):
            with self.subTest(field=field), self.run_with_stubs() as (seat, walk):
                case = deepcopy(CASE)
                case["expect_after_each"][1][field] = value
                with self.assertRaisesRegex(H.DefectiveCase, f"report 2.*{field}"):
                    H.run(None, case, tenant_id="fixture-tenant", card_id="card")
                self.assertEqual(seat.call_count, 2)
                self.assertEqual(walk.call_count, 2)


class MultiReportCorpusDatabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (db_util.TENANT,))

    def new_card(self):
        return str(self.conn.execute(
            "INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id",
            (db_util.TENANT,),
        ).fetchone()[0])

    def test_three_arrivals_pass_through_one_card(self):
        card = self.new_card()
        result = H.run(self.conn, CASE, tenant_id=db_util.TENANT, card_id=card)
        self.assertEqual(result["after_each"], CASE["expect_after_each"])
        self.assertEqual(H.disagreements(CASE, result), [])
        stored = self.conn.execute(
            "SELECT source_channel, verification_tier, intake_priority, received_at, content_text "
            "FROM spine.reports WHERE tenant_id = %s AND card_id = %s ORDER BY received_at",
            (db_util.TENANT, card),
        ).fetchall()
        self.assertEqual(
            [(channel, tier, lane, received.isoformat(), text)
             for channel, tier, lane, received, text in stored],
            [(r["channel"], r["tier"], r.get("lane", "normal"),
              r["received_at"].replace("Z", "+00:00"), r["report"]) for r in CASE["reports"]],
        )

    def test_wrong_second_expectation_rejects_a_real_run(self):
        case = deepcopy(CASE)
        case["expect_after_each"][1]["deflection_seal"] = True
        card = self.new_card()
        with self.assertRaisesRegex(H.DefectiveCase, "report 2.*deflection_seal"):
            H.run(self.conn, case, tenant_id=db_util.TENANT, card_id=card)
        count, = self.conn.execute(
            "SELECT count(*) FROM spine.reports WHERE tenant_id = %s AND card_id = %s",
            (db_util.TENANT, card),
        ).fetchone()
        self.assertEqual(count, 2)
