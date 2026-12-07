"""Ruling 22 (2026-09-03): several fictional arrivals, one card."""
from contextlib import contextmanager, redirect_stdout
from copy import deepcopy
from datetime import datetime, timezone
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import psycopg

from evals.tranche import run_tranche
from packages.spine.tests import corpus_harness as H, db_util, test_walk_front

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
            "report": "Me refiero a la biblioteca de Cedar Park, ¿a qué hora cierra?",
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

    def test_public_run_refuses_a_hold_before_seating_any_arrival(self):
        for channel, words in (
            ("member_web", "There is a fire in the Aspen Hall north stairwell."),
            ("member_sms", "HELP"),
        ):
            for overlay in ("none", "engaged"):
                with self.subTest(channel=channel, overlay=overlay):
                    case = deepcopy(CASE)
                    case["reports"][1].update(report=words, channel=channel, lane="tripwire_lexicon")
                    case["expect_after_each"][1]["overlay"] = overlay
                    with patch.object(H, "seat_the_case") as seat:
                        with self.assertRaisesRegex(H.DefectiveCase, r"report 2.*intake hold"):
                            H.run(None, case, tenant_id="fictional", card_id="fictional")
                        seat.assert_not_called()

    def test_series_seats_the_intake_lane_and_refuses_a_contradictory_override(self):
        case = deepcopy(CASE)
        del case["reports"][1]["lane"]
        with self.run_with_stubs() as (seat, _walk):
            H.run(None, case, tenant_id="fictional", card_id="fictional")
            self.assertEqual(seat.call_args_list[1].kwargs["lane"], "lep_low_confidence")
        case["reports"][1]["lane"] = "normal"
        with self.assertRaisesRegex(H.DefectiveCase, r"report 2.*lane"):
            H.validate(case)

    def test_tranche_plan_lists_structural_cases_and_keeps_both_ordinary_neighbors(self):
        ordinary = [c for c in H.load() if H.countable(c)][:2]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, content in (("before.json", [ordinary[0]]),
                                  ("rest.json", {"cases": [CASE, ordinary[1]]})):
                (root / name).write_text(json.dumps(content))
            listed = io.StringIO()
            with patch.object(run_tranche, "CORPUS", root), redirect_stdout(listed):
                plan = run_tranche.load_cases(["before.json", "rest.json"])
        self.assertEqual([c["id"] for c in plan], [c["id"] for c in ordinary])
        self.assertIn(CASE["id"], listed.getvalue())

    def test_conflicting_json_keys_stop_both_plans_before_connecting(self):
        ordinary = H.load()[0]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "first.json").write_text(json.dumps({"cases": [ordinary]}))
            for case, key in ((ordinary, "expect"), (CASE, "expect_after_each")):
                with self.subTest(key=key):
                    doubled = json.dumps(case)[:-1] + ', "' + key + '": {}}'
                    (root / "last.json").write_text('{"cases": [' + doubled + ']}')
                    with self.assertRaisesRegex(H.DefectiveCase, "last.json.*duplicate"):
                        H.load(root)
                    with (patch.object(run_tranche, "CORPUS", root),
                          patch.dict(os.environ, {"TRANCHE_FILES": "first.json,last.json",
                                                  "TRANCHE_OUT": str(root / "out.json")}),
                          patch.object(run_tranche.psycopg, "connect") as connect):
                        with self.assertRaisesRegex(ValueError, "last.json.*duplicate"):
                            run_tranche.main()
                        connect.assert_not_called()

    def test_landed_pass_preserves_three_checkpoints_without_restarting_understanding(self):
        with self.run_with_stubs() as (seat, walk):
            walk.return_value = {"route": "continue", "outcome": None, "landed": True}
            out = H.run(None, CASE, tenant_id="fictional", card_id="fictional")
        self.assertEqual(out["walked_report_numbers"], [1])
        self.assertEqual(out["after_each"], CASE["expect_after_each"])
        self.assertEqual(seat.call_count, 3)
        walk.assert_called_once()

    def test_person_data_scan_visits_each_report(self):
        case = deepcopy(CASE)
        case["reports"][1]["report"] += " Contact second@" + "example.invalid."
        with self.assertRaisesRegex(H.DefectiveCase, r"person-data.*reports\[1\]"):
            H.validate(case)

    @contextmanager
    def run_with_stubs(self):
        with (
            patch.object(H, "seat_the_case", side_effect=["first", "second", "third"]) as seat,
            patch.object(H, "understand_and_route", return_value={"route": "triage_review", "outcome": None, "landed": False}) as walk,
            patch.object(H, "graph_release_in_force", return_value="meridian-ridge-graph/v0"),
            patch.object(H, "_scenario_checkpoint", side_effect=CASE["expect_after_each"]),
        ):
            yield seat, walk

    def test_three_checkpoints_and_cumulative_inputs(self):
        with self.run_with_stubs() as (seat, walk):
            result = H.run(None, CASE, tenant_id="fixture-tenant", card_id="card")
        self.assertEqual(result["after_each"], CASE["expect_after_each"])
        self.assertEqual(result["walked_report_numbers"], [1, 2, 3])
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

    def test_later_reports_keep_the_routing_decision_and_change_the_observed_tier(self):
        ordinary = next(case for case in H.load() if case["id"] == "du.same_asset.01")
        for state, event, candidates in (
            ("routing_exception", "route.exception", None),
            ("active", "route.resolved", test_walk_front._confident("u3")["candidates"]),
        ):
            case = deepcopy(CASE)
            case["classes"] = ordinary["classes"]
            case["expect_model"] = deepcopy(ordinary["expect_model"])
            case["expect"] = {"route": "continue"}
            if candidates:
                case["expect_model"]["u3"] = {"candidates": candidates}
            for report, words in zip(case["reports"], (
                ordinary["report"], "Las puertas del ascensor ficticio de Aspen continúan cerradas.",
                "The fictional Aspen lift is still stopped on this floor.",
            ), strict=True):
                report["report"] = words
                report["received_at"] = report["received_at"].replace("2026-11-21", "2026-W47-6")
            for wrong_second in (False, True):
                with self.subTest(state=state, wrong_second=wrong_second):
                    card = self.new_card()
                    if wrong_second:
                        case["expect_after_each"][1]["queue_tier"] = "normal"
                        with self.assertRaisesRegex(H.DefectiveCase, "report 2 queue_tier"):
                            H.run(self.conn, case, tenant_id=db_util.TENANT, card_id=card)
                        count = 2
                    else:
                        out = H.run(self.conn, case, tenant_id=db_util.TENANT, card_id=card)
                        self.assertEqual(out["walked_report_numbers"], [1])
                        self.assertEqual(out["after_each"], case["expect_after_each"])
                        self.assertEqual(H.disagreements(case, out), [])
                        count = 3
                    self.assertEqual(self.conn.execute(
                        "SELECT base FROM spine.cards WHERE card_id=%s", (card,),
                    ).fetchone(), (state,))
                    reports = self.conn.execute(
                        "SELECT content_text, received_at FROM spine.reports WHERE card_id=%s "
                        "ORDER BY received_at", (card,),
                    ).fetchall()
                    self.assertEqual(reports, [
                        (r["report"], datetime.fromisoformat(r["received_at"]))
                        for r in case["reports"][:count]
                    ])
                    decisions = self.conn.execute(
                        "SELECT literal FROM spine.event_staging WHERE card_id=%s "
                        "AND literal IN ('route.resolved','route.exception')", (card,),
                    ).fetchall()
                    self.assertEqual(decisions, [(event,)])

    def test_structural_cases_are_named_separately_from_the_ordinary_cost(self):
        legacy = next(case for case in H.load() if case["id"] == "du.same_asset.01")

        def new_card(case):
            card = self.new_card()
            H.seat_the_case(self.conn, case, tenant_id=db_util.TENANT, card_id=card,
                            received=datetime(2026, 11, 21, tzinfo=timezone.utc))
            return card

        def estimate(cases):
            return H.dry_run_cost(self.conn, cases, tenant_id=db_util.TENANT, new_card=new_card)

        plain = estimate([legacy])
        mixed = estimate([CASE, legacy])
        self.assertEqual(mixed["structural_only"], [CASE["id"]])
        self.assertEqual({k: v for k, v in plain.items() if k != "structural_only"},
                         {k: v for k, v in mixed.items() if k != "structural_only"})
        report = H.cost_report(mixed)
        self.assertIn(CASE["id"], report)
        self.assertEqual([line for line in report.splitlines() if CASE["id"] not in line],
                         H.cost_report(plain).splitlines())
        gated = next(case for case in H.load() if case["id"] == "ch.sms.notcampus.01")
        gated_cost = estimate([CASE, gated])
        self.assertEqual(gated_cost["dispatches_real"], 1)
        self.assertIn("no ungated case", H.cost_report(gated_cost))
        structural = estimate([CASE])
        self.assertEqual(structural["cases"], [])
        self.assertEqual(structural["dispatches_real"], 0)
        self.assertIn(CASE["id"], H.cost_report(structural))
