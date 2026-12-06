"""RULING 1609 (#652) + W6-3 IMPLICATED-CHAIN SHIELD (#1983) ON APPEALS.

Two inseparable protections on contests of elevated reports:

  1. **Founder Ruling 1609 (`PRODUCT_RULINGS.md:1609-1617`, issue #652):**
     On a contest of an elevated report, her words (`concerns`) are shown ONLY
     to the one non-implicated seat that currently holds the contest and may
     answer it. Every other non-implicated seat sees only that a contest is
     waiting, for how long (`opened_at`), and who holds it (`held_by`), with
     `concerns=None` and `concerns_withheld=True`. Once a non-implicated seat
     records a take-over with its reason and becomes the holder, its next read
     shows her words and the former holder loses visibility of them.

  2. **W6-3 Implicated-Chain Reporter Shield (0038 + issue #1983):**
     A seat in an elevated card's `implicated_refs` (matched case-insensitively
     after trimming whitespace, re-checking card-scoped `shield_level =
     'elevated'` per 0038's belt):
       - is NEVER made the contest's holder (`_route` skips it; `_HOLDER_SQL`
         drops it if widened later);
       - is SHOWN NOTHING in `open_appeals` / `GET /api/console/appeals`
         (neither `concerns` nor `card_id` nor waiting metadata — row omitted);
       - gets a flat `404` (`_FLAT_MISS_APPEAL`, byte-identical to a
         nonexistent appeal UUID, zero 403/409/503 oracle) on both
         `POST /api/console/appeals/{id}/take-over` and
         `POST /api/console/appeals/{id}/answer` in EVERY state (unheld, held
         by another, previously routed to itself, contested, already answered);
       - cannot probe or attach an implicated elevated card via `_named_cards`
         (`checked_cards` on an un-anchored appeal's answer): gets the exact
         same 409 unreadable-card refusal as a nonexistent card UUID.

Every campus, seat, phone number, and person here is fictional.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import appeal  # noqa: E402
from packages.spine.api import console_api  # noqa: E402
from packages.spine.api.session import WitnessedOperator  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
PW = "meridian-sandbox"
DEAN, OPS, OKAFOR = "dean-rivera", "ops-lead", "r-okafor"
BYSTANDER = "grounds-night"
EP_PRIMARY = "+12025550141"
EP_BACKUP = "+12025550142"
FIXED_OPENED_AT = datetime(2026, 12, 6, 10, 30, 0, tzinfo=timezone.utc)
SECRET_WORDS = (
    "My supervisor in the fictional north garage retaliated after my report."
)


class TestElevatedAppealPrivacyUnit(unittest.TestCase):
    """Zero-DB unit & contract tests for Ruling 1609 (#652) and W6-3 (#1983)."""

    def test_norm_ref_and_is_implicated_ref_case_and_whitespace(self):
        self.assertEqual(appeal._norm_ref("  OPS-Lead\t\n "), "ops-lead")
        self.assertEqual(appeal._norm_ref("   \t "), "")
        self.assertEqual(appeal._norm_ref(None), "")

        refs = ["  OPS-LEAD\t ", None, "", "   ", "Supervisor-East"]
        # Exact, case-skewed, whitespace-padded matches on elevated card
        self.assertTrue(appeal._is_implicated_ref("ops-lead", refs, elevated=True))
        self.assertTrue(appeal._is_implicated_ref("OPS-LEAD", refs, elevated=True))
        self.assertTrue(
            appeal._is_implicated_ref("  Ops-Lead\n", refs, elevated=True)
        )
        self.assertTrue(
            appeal._is_implicated_ref("supervisor-east", refs, elevated=True)
        )
        # Non-matches: distinct handle, prefix/substring, blank/None
        self.assertFalse(
            appeal._is_implicated_ref("ops-lead-2", refs, elevated=True)
        )
        self.assertFalse(
            appeal._is_implicated_ref("dean-rivera", refs, elevated=True)
        )
        self.assertFalse(appeal._is_implicated_ref("", refs, elevated=True))
        self.assertFalse(appeal._is_implicated_ref("   ", refs, elevated=True))
        self.assertFalse(appeal._is_implicated_ref(None, refs, elevated=True))
        # 0038 elevation belt: non-elevated card is NEVER implicated
        self.assertFalse(
            appeal._is_implicated_ref("ops-lead", refs, elevated=False)
        )
        # Elevated card with empty/None implicated_refs -> nobody implicated
        self.assertFalse(
            appeal._is_implicated_ref("ops-lead", None, elevated=True)
        )
        self.assertFalse(
            appeal._is_implicated_ref("ops-lead", [], elevated=True)
        )

    def test_project_open_appeal_ruling_1609_visibility_matrix(self):
        aid = str(uuid.uuid4())
        cid = str(uuid.uuid4())
        concerns = {"report_id": str(uuid.uuid4()), "description": SECRET_WORDS}

        # 1. Elevated + current answering holder -> sees verbatim concerns
        holder_view = appeal._project_open_appeal(
            appeal_id=aid, card_id=cid, state="routed", held_by=DEAN,
            concerns=concerns, opened_at=FIXED_OPENED_AT, overlay="none",
            emergency=False, elevated=True, seat=DEAN, contested=False,
            shield=False,
        )
        self.assertEqual(holder_view["concerns"], concerns)
        self.assertFalse(holder_view["concerns_withheld"])
        self.assertEqual(holder_view["held_by"], DEAN)
        self.assertEqual(holder_view["opened_at"], FIXED_OPENED_AT)
        self.assertTrue(holder_view["this_seat"]["may_answer"])

        # 2. Elevated + other non-implicated seat -> waiting metadata only,
        #    concerns withheld (None), may_take_over=True
        other_view = appeal._project_open_appeal(
            appeal_id=aid, card_id=cid, state="routed", held_by=DEAN,
            concerns=concerns, opened_at=FIXED_OPENED_AT, overlay="none",
            emergency=False, elevated=True, seat=OKAFOR, contested=False,
            shield=False,
        )
        self.assertIsNone(other_view["concerns"])
        self.assertTrue(other_view["concerns_withheld"])
        self.assertEqual(other_view["appeal_id"], aid)
        self.assertEqual(other_view["card_id"], cid)
        self.assertEqual(other_view["held_by"], DEAN)
        self.assertEqual(other_view["opened_at"], FIXED_OPENED_AT)
        self.assertFalse(other_view["this_seat"]["may_answer"])
        self.assertTrue(other_view["this_seat"]["may_take_over"])
        self.assertNotIn(SECRET_WORDS, json.dumps(other_view, default=str))

        # 3. Elevated + unheld -> concerns withheld from every seat
        unheld_view = appeal._project_open_appeal(
            appeal_id=aid, card_id=cid, state="opened", held_by=None,
            concerns=concerns, opened_at=FIXED_OPENED_AT, overlay="none",
            emergency=False, elevated=True, seat=OKAFOR, contested=False,
            shield=False,
        )
        self.assertIsNone(unheld_view["concerns"])
        self.assertTrue(unheld_view["concerns_withheld"])
        self.assertIsNone(unheld_view["held_by"])
        self.assertTrue(unheld_view["this_seat"]["may_take_over"])

        # 4. Elevated + seat=None (unidentified caller) -> fail closed
        anon_view = appeal._project_open_appeal(
            appeal_id=aid, card_id=cid, state="routed", held_by=DEAN,
            concerns=concerns, opened_at=FIXED_OPENED_AT, overlay="none",
            emergency=False, elevated=True, seat=None, contested=False,
            shield=False,
        )
        self.assertIsNone(anon_view["concerns"])
        self.assertTrue(anon_view["concerns_withheld"])
        self.assertNotIn("this_seat", anon_view)

        # 5. Elevated + holder who is contested or shield -> cannot answer, so
        #    words stay withheld
        contested_holder = appeal._project_open_appeal(
            appeal_id=aid, card_id=cid, state="routed", held_by=DEAN,
            concerns=concerns, opened_at=FIXED_OPENED_AT, overlay="none",
            emergency=False, elevated=True, seat=DEAN, contested=True,
            shield=False,
        )
        self.assertIsNone(contested_holder["concerns"])
        self.assertTrue(contested_holder["concerns_withheld"])

        shield_holder = appeal._project_open_appeal(
            appeal_id=aid, card_id=cid, state="routed", held_by=DEAN,
            concerns=concerns, opened_at=FIXED_OPENED_AT, overlay="none",
            emergency=False, elevated=True, seat=DEAN, contested=False,
            shield=True,
        )
        self.assertIsNone(shield_holder["concerns"])
        self.assertTrue(shield_holder["concerns_withheld"])

        # 6. Non-elevated (ordinary) card -> non-holder still sees concerns
        ordinary_other = appeal._project_open_appeal(
            appeal_id=aid, card_id=cid, state="routed", held_by=DEAN,
            concerns=concerns, opened_at=FIXED_OPENED_AT, overlay="none",
            emergency=False, elevated=False, seat=OKAFOR, contested=False,
            shield=False,
        )
        self.assertEqual(ordinary_other["concerns"], concerns)
        self.assertFalse(ordinary_other["concerns_withheld"])

    def test_sql_predicates_enforce_elevation_belt_and_trim_casefold(self):
        pred = appeal._seat_implicated_sql("c", "%(seat)s::text")
        self.assertIn("shield_level = 'elevated'", pred)
        self.assertIn("c.implicated_refs IS NOT NULL", pred)
        self.assertIn("lower(btrim(", pred)
        self.assertIn("COALESCE(", pred)
        self.assertIn("<> ''", pred)
        # _HOLDER_SQL must exclude implicated seats on unanswered appeals
        self.assertIn("implicated_refs", appeal._HOLDER_SQL)
        self.assertIn("shield_level = 'elevated'", appeal._HOLDER_SQL)

    def test_settle_raises_lookup_error_for_implicated_even_when_answered(self):
        cur = mock.MagicMock()
        cur.__enter__.return_value = cur
        cur.__exit__.return_value = False
        # (card_id, anchored, created_at, state='answered', implicated=True)
        cur.fetchone.return_value = (
            str(uuid.uuid4()), True, FIXED_OPENED_AT, "answered", True,
        )
        conn = mock.MagicMock()
        conn.cursor.return_value = cur
        with mock.patch.object(appeal, "assert_session_tenant"):
            with self.assertRaises(LookupError):
                appeal._settle(conn, T1, str(uuid.uuid4()), seat=OPS)
        # Must NEVER poll pg_stat_activity or raise ValueError(ANSWERED_ALREADY)
        self.assertEqual(cur.execute.call_count, 1)
        sql, params = cur.execute.call_args.args
        self.assertIn("implicated_refs", sql)
        self.assertEqual(params["seat"], OPS)

    def test_locked_keeps_3_arg_signature_and_fits_pg_stat_activity_1024_bytes(self):
        """Regression guard for `test_appeal_holder_answers` (`_locked`
        3-arg gate) and `test_appeal_clock` (`pg_stat_activity.query`
        1024-byte `track_activity_query_size` matching `FROM spine.appeals`
        and `FOR UPDATE`), plus `_implicated_on_card` running before `_locked`."""
        import inspect

        params = list(inspect.signature(appeal._locked).parameters)
        self.assertEqual(params, ["cur", "tenant_id", "appeal_id"])

        cur = mock.MagicMock()
        cur.fetchone.return_value = (
            "routed", DEAN, str(uuid.uuid4()), True, FIXED_OPENED_AT, DEAN,
        )
        appeal._locked(cur, T1, str(uuid.uuid4()))
        sql, bind = cur.execute.call_args.args
        self.assertIn("FROM spine.appeals", sql)
        self.assertIn("FOR UPDATE", sql)
        # Even after expanding two 38-byte UUID string literals, the full
        # statement must fit inside PostgreSQL's 1024-byte query snapshot.
        expanded_len = len(sql) + sum(len(str(v)) + 2 for v in bind)
        self.assertLess(
            expanded_len, 1024,
            f"_locked SQL ({expanded_len} bytes) would truncate FOR UPDATE "
            "in pg_stat_activity.query",
        )

        # `_implicated_on_card` raises LookupError before `_locked` on
        # concurrent widening + answer, preventing a 409 oracle.
        cur_imp = mock.MagicMock()
        cur_imp.__enter__.return_value = cur_imp
        cur_imp.__exit__.return_value = False
        cur_imp.fetchone.return_value = (True,)
        conn = mock.MagicMock()
        conn.transaction.return_value.__enter__.return_value = None
        conn.transaction.return_value.__exit__.return_value = False
        conn.cursor.return_value = cur_imp
        with (
            mock.patch.object(appeal, "assert_session_tenant"),
            mock.patch.object(
                appeal, "_settle", return_value=(str(uuid.uuid4()), True)
            ),
            mock.patch.object(appeal, "_hold_cards"),
            mock.patch.object(
                appeal, "_locked", side_effect=AssertionError("must not reach _locked")
            ),
        ):
            with self.assertRaises(LookupError):
                appeal.take_over_appeal(
                    conn, tenant_id=T1, appeal_id=str(uuid.uuid4()),
                    by=OPS, reason="Fictional concurrent widening probe.",
                )
            with self.assertRaises(LookupError):
                appeal.answer_appeal(
                    conn, tenant_id=T1, appeal_id=str(uuid.uuid4()),
                    by=OPS, outcome="covered",
                    reason="Fictional concurrent widening probe.",
                )

    def test_hold_cards_skips_implicated_and_locks_for_share_of_c(self):
        cur = mock.MagicMock()
        cur.fetchone.return_value = ("0",)
        cid = str(uuid.uuid4())
        appeal._hold_cards(cur, T1, [cid], seat=OPS)
        lock_calls = [
            c.args for c in cur.execute.call_args_list
            if "FOR SHARE OF c" in c.args[0]
        ]
        self.assertEqual(len(lock_calls), 1)
        sql, params = lock_calls[0]
        self.assertIn("implicated_refs", sql)
        self.assertEqual(params["seat"], OPS)
        self.assertEqual(params["cards"], [cid])

    def test_named_cards_refuses_unreadable_implicated_before_contested_403(self):
        cur = mock.MagicMock()
        cid = str(uuid.uuid4())
        # found=False (unreadable because implicated) AND acted=True -> must
        # raise ValueError (409), NEVER NotThisSeat (403)!
        cur.fetchall.return_value = [(cid, False, True)]
        with self.assertRaises(ValueError) as ctx:
            appeal._named_cards(
                cur, T1, [cid], FIXED_OPENED_AT, OPS, str(uuid.uuid4())
            )
        self.assertIn("not readable here", str(ctx.exception))
        sql = cur.execute.call_args.args[0]
        self.assertIn("implicated_refs", sql)

    def test_open_appeals_sql_filters_implicated_and_projects_withheld(self):
        aid = str(uuid.uuid4())
        cid = str(uuid.uuid4())
        concerns = {"report_id": str(uuid.uuid4()), "description": SECRET_WORDS}
        cur = mock.MagicMock()
        cur.__enter__.return_value = cur
        cur.__exit__.return_value = False
        cur.fetchall.return_value = [
            (aid, cid, "routed", DEAN, concerns, FIXED_OPENED_AT, "none",
             False, False, False, True),
        ]
        conn = mock.MagicMock()
        conn.cursor.return_value = cur
        with mock.patch.object(appeal, "assert_session_tenant"):
            items = appeal.open_appeals(conn, tenant_id=T1, seat=OKAFOR)
        sql, params = cur.execute.call_args.args
        self.assertIn("AND NOT COALESCE(c.implicated_refs IS NOT NULL", sql)
        self.assertEqual(params["seat"], OKAFOR)
        self.assertEqual(len(items), 1)
        self.assertIsNone(items[0]["concerns"])
        self.assertTrue(items[0]["concerns_withheld"])
        self.assertEqual(items[0]["held_by"], DEAN)

    def test_route_sql_excludes_implicated_seats_on_elevated_card(self):
        """Kills mutant M13: `_route` must filter out seats in an elevated
        card's `implicated_refs` case-insensitively and trimmed."""
        cur = mock.MagicMock()
        cur.fetchone.return_value = (DEAN,)
        cid = str(uuid.uuid4())
        chosen = appeal._route(cur, T1, cid, anchored=True)
        self.assertEqual(chosen, DEAN)
        sql, params = cur.execute.call_args.args
        self.assertIn("AND NOT EXISTS (SELECT 1 FROM spine.cards ic", sql)
        self.assertIn("ic.implicated_refs IS NOT NULL", sql)
        self.assertIn("shield_level = 'elevated'", sql)
        self.assertIn("lower(btrim(", sql)
        self.assertEqual(params["card"], cid)

        # When every candidate is excluded, `_route` returns None (unheld)
        cur.fetchone.return_value = None
        self.assertIsNone(appeal._route(cur, T1, cid, anchored=True))

    def test_born_emergency_inherits_elevation_and_implicated_refs(self):
        """P0 Ruling 1609 + W6-3/#1983: a born emergency report from a closed
        elevated card inherits `shield_level = 'elevated'` and `implicated_refs`
        in the same transaction; ordinary cards run neither UPDATE (0038 belt)."""
        born_card = str(uuid.uuid4())
        born_report = str(uuid.uuid4())
        aid = str(uuid.uuid4())
        rid = str(uuid.uuid4())
        emergency_words = (
            "There is smoke and fire in the fictional north garage."
        )

        def run_born(*, elevated, implicated_refs):
            cur = mock.MagicMock()
            cur.__enter__.return_value = cur
            cur.__exit__.return_value = False
            conn = mock.MagicMock()
            conn.cursor.return_value = cur
            with mock.patch.object(
                appeal, "intake_report",
                return_value={"card_id": born_card, "report_id": born_report},
            ):
                out = appeal._born_emergency(
                    conn, T1, words=emergency_words, tier="unverified",
                    provenance={"source": "member_web", "chain": "direct"},
                    appeal_id=aid, report_id=rid, elevated=elevated,
                    implicated_refs=implicated_refs,
                )
            return out, [c.args for c in cur.execute.call_args_list]

        # 1. Elevated + implicated_refs -> updates both reports and cards
        out, calls = run_born(elevated=True, implicated_refs=[OPS])
        self.assertEqual(out, {"card_id": born_card, "report_id": born_report})
        self.assertEqual(len(calls), 2)
        self.assertIn("UPDATE spine.reports SET shield_level = 'elevated'",
                      calls[0][0])
        self.assertEqual(calls[0][1], (T1, born_report))
        self.assertIn("UPDATE spine.cards SET implicated_refs = %s",
                      calls[1][0])
        self.assertEqual(calls[1][1], ([OPS], T1, born_card))

        # 2. Elevated + implicated_refs=None -> elevates report only
        _, calls_no_imp = run_born(elevated=True, implicated_refs=None)
        self.assertEqual(len(calls_no_imp), 1)
        self.assertIn("UPDATE spine.reports SET shield_level = 'elevated'",
                      calls_no_imp[0][0])

        # 3. Ordinary (non-elevated) even with implicated_refs -> zero updates
        _, calls_ord = run_born(elevated=False, implicated_refs=[OPS])
        self.assertEqual(calls_ord, [])

    def test_open_appeal_forwards_elevated_and_implicated_refs_to_born_emergency(self):
        """Zero-DB witness that `open_appeal` reads card elevation and
        `implicated_refs` under `FOR NO KEY UPDATE OF c` and forwards both to
        `_born_emergency`."""
        card_id = str(uuid.uuid4())
        report_id = str(uuid.uuid4())
        born_card = str(uuid.uuid4())
        born_report = str(uuid.uuid4())
        cur = mock.MagicMock()
        cur.__enter__.return_value = cur
        cur.__exit__.return_value = False
        # Sequence of fetchone calls in open_appeal:
        # 1. FOR NO KEY UPDATE OF c -> (can_engage=False, held_now=False, elevated=True, implicated_refs=[OPS])
        # 2. INSERT INTO spine.appeals RETURNING appeal_id -> (appeal_id,)
        cur.fetchone.side_effect = [
            (False, False, True, [OPS]),
            (str(uuid.uuid4()),),
        ]
        conn = mock.MagicMock()
        conn.transaction.return_value.__enter__.return_value = None
        conn.transaction.return_value.__exit__.return_value = False
        conn.cursor.return_value = cur
        with (
            mock.patch.object(appeal, "assert_session_tenant"),
            mock.patch.object(
                appeal, "_proved", return_value=(card_id, "unverified")
            ),
            mock.patch.object(appeal, "_same_words", return_value=None),
            mock.patch.object(
                appeal, "_born_emergency",
                return_value={"card_id": born_card, "report_id": born_report},
            ) as born_mock,
            mock.patch.object(appeal, "_route", return_value=DEAN),
            mock.patch.object(appeal, "start_appeal_clock"),
            mock.patch.object(appeal, "_stage"),
        ):
            appeal.open_appeal(
                conn, tenant_id=T1, by=None,
                words="There is smoke and fire in the fictional north garage.",
                report_id=report_id,
            )
        born_mock.assert_called_once()
        self.assertIs(born_mock.call_args.kwargs["elevated"], True)
        self.assertEqual(born_mock.call_args.kwargs["implicated_refs"], [OPS])
        lock_sqls = [
            c.args[0] for c in cur.execute.call_args_list
            if "FOR NO KEY UPDATE OF c" in c.args[0]
        ]
        self.assertEqual(len(lock_sqls), 1)
        self.assertIn("shield_level = 'elevated'", lock_sqls[0])
        self.assertIn("c.implicated_refs", lock_sqls[0])


class TestConsoleAppealsImplicatedFlatMissUnit(unittest.TestCase):
    """Zero-DB HTTP contract witness through the public FastAPI console routes."""

    def setUp(self):
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        from packages.spine.api.session import require_operator

        self.app = app
        self.client = TestClient(app)
        self._operator = WitnessedOperator(
            operator_id="00000000-0000-4000-8000-0000000000f1",
            handle=OPS,
            display_name="Fictional Ops Lead",
            tenant_id=T1,
            campus="Meridian Ridge",
        )
        app.dependency_overrides[require_operator] = lambda: self._operator
        self.addCleanup(app.dependency_overrides.clear)
        self._prior_tenant = os.environ.get("SPINE_TENANT_ID")
        os.environ["SPINE_TENANT_ID"] = T1
        self.addCleanup(self._restore_tenant)

    def _restore_tenant(self):
        if self._prior_tenant is None:
            os.environ.pop("SPINE_TENANT_ID", None)
        else:
            os.environ["SPINE_TENANT_ID"] = self._prior_tenant

    def _fake_conn(self):
        conn = mock.MagicMock()
        conn.__enter__.return_value = conn
        conn.__exit__.return_value = False
        cur = mock.MagicMock()
        cur.__enter__.return_value = cur
        cur.__exit__.return_value = False
        conn.cursor.return_value = cur
        return conn

    def test_take_over_and_answer_lookup_error_return_flat_404(self):
        aid = str(uuid.uuid4())
        with (
            mock.patch.object(console_api, "_conn", return_value=self._fake_conn()),
            mock.patch.object(
                console_api, "take_over_appeal",
                side_effect=LookupError("no appeal with that id in this campus"),
            ),
            mock.patch.object(
                console_api, "answer_appeal",
                side_effect=LookupError("no appeal with that id in this campus"),
            ),
        ):
            r_take = self.client.post(
                f"/api/console/appeals/{aid}/take-over",
                json={"reason": "Fictional attempt to seize."},
            )
            r_ans = self.client.post(
                f"/api/console/appeals/{aid}/answer",
                json={
                    "outcome": "covered",
                    "reason": "Fictional attempt to answer.",
                },
            )
        self.assertEqual(r_take.status_code, 404)
        self.assertEqual(r_take.json(), {"detail": console_api._FLAT_MISS_APPEAL})
        self.assertEqual(r_ans.status_code, 404)
        self.assertEqual(r_ans.json(), {"detail": console_api._FLAT_MISS_APPEAL})

    def test_console_appeals_get_passes_seat_and_seals_only_served_rows(self):
        aid = str(uuid.uuid4())
        cid = str(uuid.uuid4())
        withheld_item = appeal._project_open_appeal(
            appeal_id=aid, card_id=cid, state="routed", held_by=DEAN,
            concerns={"report_id": str(uuid.uuid4()), "description": SECRET_WORDS},
            opened_at=FIXED_OPENED_AT, overlay="none", emergency=False,
            elevated=True, seat=OPS, contested=False, shield=False,
        )
        with (
            mock.patch.object(console_api, "_conn", return_value=self._fake_conn()),
            mock.patch.object(
                console_api, "open_appeals", return_value=[withheld_item]
            ) as open_mock,
            mock.patch.object(console_api.access, "seal") as seal_mock,
        ):
            r = self.client.get("/api/console/appeals")
        self.assertEqual(r.status_code, 200, r.text)
        open_mock.assert_called_once()
        self.assertEqual(open_mock.call_args.kwargs["seat"], OPS)
        seal_mock.assert_called_once()
        body = r.json()
        self.assertEqual(len(body["appeals"]), 1)
        self.assertIsNone(body["appeals"][0]["concerns"])
        self.assertTrue(body["appeals"][0]["concerns_withheld"])
        self.assertNotIn(SECRET_WORDS, r.text)


class TestElevatedAppealPrivacyLivePG(unittest.TestCase):
    """Live-PostgreSQL end-to-end witness through the public doors and store."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        import psycopg
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app

        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (T1,)
            )
            cur.execute(
                "INSERT INTO spine.operators "
                "(tenant_id, handle, display_name, password_hash) VALUES "
                "(%s, %s, 'Fictional Grounds Night', "
                "crypt(%s, gen_salt('bf'))) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T1, BYSTANDER, PW),
            )

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        os.environ["SPINE_TENANT_ID"] = T1
        self.client.cookies.clear()
        from packages.spine.intake import damper

        self.enterContext(
            mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 500})
        )
        self._on_call(OPS, DEAN)

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (T1,)
            )
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _sign_in(self, handle):
        r = self.client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PW},
        )
        self.assertEqual(r.status_code, 200, r.text)

    def _as(self, handle, method, path, body=None):
        self._sign_in(handle)
        r = self.client.request(method, path, json=body)
        self.client.cookies.clear()
        return r

    def _on_call(self, primary, backup=None):
        body = {"primary_ref": primary, "primary_endpoint": EP_PRIMARY}
        if backup is not None:
            body.update(backup_ref=backup, backup_endpoint=EP_BACKUP)
        r = self._as(DEAN, "PUT", "/api/console/oncall/roster", body)
        self.assertEqual(r.status_code, 200, r.text)

    def _report(self, tag, *, elevated=False, implicated=None):
        r = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": f"reporter-{tag}@example.edu",
                "content_text": (
                    f"Fictional incident {tag} in North Hall east stair."
                ),
            },
        )
        self.assertEqual(r.status_code, 200, r.text)
        mine = r.json()
        self.assertEqual(mine["disposition"], "admitted", mine)
        if elevated:
            self._q(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND report_id = %s",
                T1, mine["report_id"],
            )
        if implicated is not None:
            self._q(
                "UPDATE spine.cards SET implicated_refs = %s "
                "WHERE tenant_id = %s AND card_id = %s",
                implicated, T1, mine["card_id"],
            )
        return mine

    def _contest(self, mine, words=SECRET_WORDS):
        r = self.client.post(
            "/api/reports",
            json={
                "content_text": words,
                "appeal": {"receipt": mine["receipt"]},
            },
        )
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _appeals_for(self, handle):
        r = self._as(handle, "GET", "/api/console/appeals")
        self.assertEqual(r.status_code, 200, r.text)
        return r, {a["appeal_id"]: a for a in r.json()["appeals"]}

    def _row(self, appeal_id):
        return self._q(
            "SELECT state, routed_to, answer_class, answered_by "
            "FROM spine.appeals WHERE tenant_id = %s AND appeal_id = %s",
            T1, appeal_id,
        )[0]

    def test_1_implicated_seat_omitted_and_never_routed_case_whitespace(self):
        # ops-lead is primary on-call, but is implicated with mixed case +
        # surrounding whitespace in spine.cards.implicated_refs.
        mine = self._report(
            "imp-omit-1", elevated=True, implicated=["  OPS-LEAD\t "]
        )
        words = "Fictional elevated contest words 1609-omit-check."
        contested = self._contest(mine, words)
        aid = contested["appeal_id"]

        # Never routed to implicated primary on-call; routed to backup DEAN
        # (POST /api/reports omits held_by per Ruling 215 and returns HELD)
        self.assertEqual(contested["words"], appeal.HELD)
        self.assertEqual(self._row(aid)[:2], ("routed", DEAN))
        _, map_dean = self._appeals_for(DEAN)
        self.assertEqual(map_dean[aid]["held_by"], DEAN)

        # Implicated seat sees NOTHING: neither row, card_id, appeal_id, nor words
        resp_ops, map_ops = self._appeals_for(OPS)
        self.assertNotIn(aid, map_ops)
        self.assertNotIn(aid, resp_ops.text)
        self.assertNotIn(mine["card_id"], resp_ops.text)
        self.assertNotIn(words, resp_ops.text)

        # Direct Python store read with case/whitespace skewed seat also omits
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        direct_ids = [
            a["appeal_id"]
            for a in appeal.open_appeals(
                self.conn, tenant_id=T1, seat="  Ops-Lead\n"
            )
        ]
        self.assertNotIn(aid, direct_ids)

    def test_2_all_candidates_implicated_leaves_appeal_unheld(self):
        # Every active routing candidate is implicated on the elevated card
        mine = self._report(
            "imp-all-2",
            elevated=True,
            implicated=[OPS, DEAN.upper(), f" {OKAFOR} ", BYSTANDER],
        )
        contested = self._contest(mine, "Fictional unheld elevated contest.")
        aid = contested["appeal_id"]
        self.assertEqual(contested["words"], appeal.UNHELD)
        self.assertEqual(self._row(aid)[:2], ("opened", None))
        routed_events = self._q(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'appeal.routed' AND payload->>'appeal_id' = %s",
            T1, aid,
        )[0][0]
        self.assertEqual(routed_events, 0)

    def test_3_implicated_seat_gets_flat_404_across_all_states_zero_oracle(self):
        ghost = str(uuid.uuid4())
        ghost_take = self._as(
            OPS, "POST", f"/api/console/appeals/{ghost}/take-over",
            {"reason": "Fictional baseline probe."},
        )
        ghost_ans = self._as(
            OPS, "POST", f"/api/console/appeals/{ghost}/answer",
            {"outcome": "covered", "reason": "Fictional baseline probe."},
        )
        self.assertEqual(ghost_take.status_code, 404)
        self.assertEqual(ghost_ans.status_code, 404)

        def assert_flat_miss(aid, label):
            before = self._row(aid)
            r_take = self._as(
                OPS, "POST", f"/api/console/appeals/{aid}/take-over",
                {"reason": f"Fictional take-over probe ({label})."},
            )
            self.assertEqual(
                (r_take.status_code, r_take.text),
                (ghost_take.status_code, ghost_take.text),
                f"take-over oracle in state {label}",
            )
            r_ans = self._as(
                OPS, "POST", f"/api/console/appeals/{aid}/answer",
                {
                    "outcome": "covered",
                    "reason": f"Fictional answer probe ({label}).",
                },
            )
            self.assertEqual(
                (r_ans.status_code, r_ans.text),
                (ghost_ans.status_code, ghost_ans.text),
                f"answer oracle in state {label}",
            )
            self.assertEqual(self._row(aid), before, f"state mutated in {label}")

        # State A: held by another seat (DEAN)
        m_held = self._report("imp-st-a", elevated=True, implicated=[" OPS-LEAD "])
        aid_held = self._contest(m_held, "Fictional state A.")["appeal_id"]
        self.assertEqual(self._row(aid_held)[:2], ("routed", DEAN))
        assert_flat_miss(aid_held, "held_by_other")

        # State B: open unheld (all routing candidates implicated)
        m_unheld = self._report(
            "imp-st-b", elevated=True,
            implicated=[OPS, DEAN, OKAFOR, BYSTANDER],
        )
        aid_unheld = self._contest(m_unheld, "Fictional state B.")["appeal_id"]
        self.assertEqual(self._row(aid_unheld)[:2], ("opened", None))
        assert_flat_miss(aid_unheld, "open_unheld")

        # State C: routed to OPS BEFORE implicated_refs widened to include OPS
        m_widened = self._report("imp-st-c", elevated=True, implicated=None)
        aid_widened = self._contest(m_widened, "Fictional state C.")["appeal_id"]
        self.assertEqual(self._row(aid_widened)[:2], ("routed", OPS))
        self._q(
            "UPDATE spine.cards SET implicated_refs = %s "
            "WHERE tenant_id = %s AND card_id = %s",
            ["ops-lead"], T1, m_widened["card_id"],
        )
        # Holder rule immediately drops OPS so DEAN sees held_by=None and can
        # take over, while OPS gets flat 404 (NOT 409 already_yours!)
        _, map_dean = self._appeals_for(DEAN)
        self.assertIsNone(map_dean[aid_widened]["held_by"])
        self.assertTrue(map_dean[aid_widened]["this_seat"]["may_take_over"])
        assert_flat_miss(aid_widened, "widened_former_holder")

        # State D: OPS ALSO acted on the card (contested + implicated) -> still 404,
        # NOT 403 contested!
        m_contested = self._report("imp-st-d", elevated=True, implicated=[OPS])
        r_nc = self._as(
            OPS, "POST", f"/api/console/cards/{m_contested['card_id']}/not-campus",
            {"reason": "Fictional prior act by implicated seat."},
        )
        self.assertEqual(r_nc.status_code, 200, r_nc.text)
        aid_contested = self._contest(m_contested, "Fictional state D.")["appeal_id"]
        assert_flat_miss(aid_contested, "contested_and_implicated")

        # State E: already answered by DEAN -> still flat 404, NOT 409 answered!
        r_close = self._as(
            DEAN, "POST", f"/api/console/appeals/{aid_held}/answer",
            {"outcome": "covered", "reason": "Fictional answer by holder."},
        )
        self.assertEqual(r_close.status_code, 200, r_close.text)
        assert_flat_miss(aid_held, "already_answered")

    def test_4_named_cards_on_unanchored_appeal_withholds_implicated_card(self):
        # Elevated card where OPS is implicated (and another where OPS also acted)
        m_imp = self._report("nc-imp", elevated=True, implicated=[" OPS-LEAD "])
        m_imp_acted = self._report("nc-imp-act", elevated=True, implicated=[OPS])
        r_nc = self._as(
            OPS, "POST", f"/api/console/cards/{m_imp_acted['card_id']}/not-campus",
            {"reason": "Fictional prior act."},
        )
        self.assertEqual(r_nc.status_code, 200, r_nc.text)

        # Un-anchored question routed to OPS (on-call)
        q = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": "asker-nc@example.edu",
                "content_text": "Fictional standing question for _named_cards.",
                "appeal": {"where": "West Quad", "when": "yesterday"},
            },
        )
        self.assertEqual(q.status_code, 200, q.text)
        qid = q.json()["appeal_id"]
        self.assertEqual(self._row(qid)[:2], ("routed", OPS))

        # Baseline refusal for a nonexistent card UUID
        ghost_card = str(uuid.uuid4())
        r_ghost = self._as(
            OPS, "POST", f"/api/console/appeals/{qid}/answer",
            {
                "outcome": "covered",
                "reason": "Fictional check against ghost card.",
                "checked_cards": [ghost_card],
            },
        )
        self.assertEqual(r_ghost.status_code, 409)

        # Naming implicated elevated card -> identical 409, NOT 200!
        r_probe = self._as(
            OPS, "POST", f"/api/console/appeals/{qid}/answer",
            {
                "outcome": "covered",
                "reason": "Fictional probe against implicated card.",
                "checked_cards": [m_imp["card_id"]],
            },
        )
        self.assertEqual(
            (r_probe.status_code, r_probe.text),
            (r_ghost.status_code, r_ghost.text),
        )

        # Naming implicated elevated card OPS acted on -> identical 409, NOT 403!
        r_probe_act = self._as(
            OPS, "POST", f"/api/console/appeals/{qid}/answer",
            {
                "outcome": "covered",
                "reason": "Fictional probe against acted implicated card.",
                "checked_cards": [m_imp_acted["card_id"]],
            },
        )
        self.assertEqual(
            (r_probe_act.status_code, r_probe_act.text),
            (r_ghost.status_code, r_ghost.text),
        )
        self.assertEqual(self._row(qid)[0], "routed")

    def test_5_ruling_1609_holder_only_words_and_take_over_transfer(self):
        # Elevated card implicating OPS -> routed to DEAN; OKAFOR & BYSTANDER
        # are other non-implicated seats.
        mine = self._report("r1609-xfer", elevated=True, implicated=[OPS])
        words = "Fictional verbatim contest words 1609-unique-marker."
        aid = self._contest(mine, words)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", DEAN))

        # Holder DEAN sees verbatim concerns
        resp_dean_1, map_dean_1 = self._appeals_for(DEAN)
        self.assertEqual(map_dean_1[aid]["concerns"]["description"], words)
        self.assertFalse(map_dean_1[aid]["concerns_withheld"])
        self.assertTrue(map_dean_1[aid]["this_seat"]["may_answer"])

        # Non-holder OKAFOR sees waiting metadata, with concerns withheld
        resp_ok_1, map_ok_1 = self._appeals_for(OKAFOR)
        row_ok_1 = map_ok_1[aid]
        self.assertIsNone(row_ok_1["concerns"])
        self.assertTrue(row_ok_1["concerns_withheld"])
        self.assertEqual(row_ok_1["held_by"], DEAN)
        self.assertIsNotNone(row_ok_1["opened_at"])
        self.assertTrue(row_ok_1["this_seat"]["may_take_over"])
        self.assertNotIn(words, resp_ok_1.text)

        # Anonymous store read (seat=None) also withholds concerns
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        [anon] = [
            a for a in appeal.open_appeals(self.conn, tenant_id=T1, seat=None)
            if a["appeal_id"] == aid
        ]
        self.assertIsNone(anon["concerns"])
        self.assertTrue(anon["concerns_withheld"])

        # OKAFOR records take-over with a reason -> becomes holder
        r_take = self._as(
            OKAFOR, "POST", f"/api/console/appeals/{aid}/take-over",
            {"reason": "Fictional handoff: taking over elevated contest."},
        )
        self.assertEqual(r_take.status_code, 200, r_take.text)
        self.assertEqual(r_take.json()["held_by"], OKAFOR)

        # Now OKAFOR sees her words verbatim...
        _, map_ok_2 = self._appeals_for(OKAFOR)
        self.assertEqual(map_ok_2[aid]["concerns"]["description"], words)
        self.assertFalse(map_ok_2[aid]["concerns_withheld"])
        self.assertTrue(map_ok_2[aid]["this_seat"]["may_answer"])

        # ...and previous holder DEAN immediately loses visibility of her words!
        resp_dean_2, map_dean_2 = self._appeals_for(DEAN)
        self.assertIsNone(map_dean_2[aid]["concerns"])
        self.assertTrue(map_dean_2[aid]["concerns_withheld"])
        self.assertEqual(map_dean_2[aid]["held_by"], OKAFOR)
        self.assertNotIn(words, resp_dean_2.text)

        # Holder OKAFOR answers cleanly
        r_ans = self._as(
            OKAFOR, "POST", f"/api/console/appeals/{aid}/answer",
            {"outcome": "covered", "reason": "Fictional verified answer."},
        )
        self.assertEqual(r_ans.status_code, 200, r_ans.text)
        self.assertEqual(self._row(aid)[0], "answered")

    def test_6_elevated_without_implicated_refs_still_withholds_from_non_holders(self):
        # Elevated report contested before routing wrote implicated_refs
        mine = self._report("r1609-no-imp", elevated=True, implicated=None)
        words = "Fictional elevated pre-routing contest words."
        aid = self._contest(mine, words)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS))

        # Holder OPS sees words; non-holder DEAN gets withheld concerns
        _, map_ops = self._appeals_for(OPS)
        self.assertEqual(map_ops[aid]["concerns"]["description"], words)
        self.assertFalse(map_ops[aid]["concerns_withheld"])

        resp_dean, map_dean = self._appeals_for(DEAN)
        self.assertIsNone(map_dean[aid]["concerns"])
        self.assertTrue(map_dean[aid]["concerns_withheld"])
        self.assertNotIn(words, resp_dean.text)

    def test_7_ordinary_card_unchanged_and_0038_elevation_belt(self):
        # Ordinary (non-elevated) card, even with implicated_refs set (0038 belt)
        mine = self._report("ord-belt", elevated=False, implicated=[OPS])
        words = "Fictional ordinary card contest words."
        aid = self._contest(mine, words)["appeal_id"]
        # Routed normally to primary on-call OPS
        self.assertEqual(self._row(aid)[:2], ("routed", OPS))
        # Both holder OPS and non-holder DEAN see concerns verbatim
        _, map_ops = self._appeals_for(OPS)
        _, map_dean = self._appeals_for(DEAN)
        self.assertEqual(map_ops[aid]["concerns"]["description"], words)
        self.assertFalse(map_ops[aid]["concerns_withheld"])
        self.assertEqual(map_dean[aid]["concerns"]["description"], words)
        self.assertFalse(map_dean[aid]["concerns_withheld"])

    def test_8_born_emergency_on_closed_elevated_card_inherits_shield_and_implicated_refs(self):
        """P0 bypass cure: an emergency contest on a closed elevated card
        births an emergency report/card that inherits `shield_level='elevated'`
        and `implicated_refs` in the same transaction, so `GET /api/console/queue`
        withholds her words and `console.queue` hides the born card from the
        implicated seat."""
        mine = self._report("born-elev", elevated=True, implicated=[OPS])
        # Close her elevated card so her emergency contest births a new card
        r_close = self._as(
            DEAN, "POST", f"/api/console/cards/{mine['card_id']}/not-campus",
            {"reason": "Fictional close before emergency contest."},
        )
        self.assertEqual(r_close.status_code, 200, r_close.text)

        alarm_words = (
            "There is smoke and fire in the fictional north garage where my "
            "supervisor retaliated."
        )
        contested = self._contest(mine, alarm_words)
        aid = contested["appeal_id"]
        self.assertTrue(contested["emergency_redirect"], contested)
        self.assertIsNotNone(contested.get("emergency_report"), contested)

        # Read the born emergency link from the appeal row
        [(born_emg,)] = self._q(
            "SELECT concerns->'emergency' FROM spine.appeals "
            "WHERE tenant_id = %s AND appeal_id = %s",
            T1, aid,
        )
        born_card = born_emg["card_id"]
        born_report = born_emg["report_id"]

        # Born report inherited elevated shield; born card inherited implicated_refs
        [(shield_level,)] = self._q(
            "SELECT shield_level FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s",
            T1, born_report,
        )
        self.assertEqual(shield_level, "elevated")
        [(born_imp,)] = self._q(
            "SELECT implicated_refs FROM spine.cards "
            "WHERE tenant_id = %s AND card_id = %s",
            T1, born_card,
        )
        self.assertEqual(born_imp, [OPS])

        # Public HTTP queue read withholds her verbatim contest words
        r_q = self._as(OKAFOR, "GET", "/api/console/queue")
        self.assertEqual(r_q.status_code, 200, r_q.text)
        by_card = {row["card_id"]: row for row in r_q.json()["rows"]}
        self.assertIn(born_card, by_card)
        self.assertTrue(by_card[born_card]["content_withheld"])
        self.assertIsNone(by_card[born_card]["content_text"])
        self.assertNotIn(alarm_words, r_q.text)

        # W6-3 0038 view scoping: implicated seat does NOT see the born card
        # on console.queue; non-implicated seat sees it with content withheld
        def queue_cards_for(reader_seat):
            with self.conn.transaction(), self.conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_console_reader")
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, true)", (T1,)
                )
                cur.execute(
                    "SELECT set_config('app.reader_seat', %s, true)",
                    (reader_seat,),
                )
                cur.execute(
                    "SELECT card_id::text, content_withheld, content_text "
                    "FROM console.queue"
                )
                return {r[0]: (r[1], r[2]) for r in cur.fetchall()}

        imp_q = queue_cards_for(OPS)
        self.assertNotIn(born_card, imp_q)
        ok_q = queue_cards_for(OKAFOR)
        self.assertIn(born_card, ok_q)
        self.assertEqual(ok_q[born_card], (True, None))

        # Appeals surface: OPS (implicated) sees nothing; DEAN (contested,
        # non-holder) sees withheld concerns; OKAFOR (holder) sees verbatim words
        resp_ops, map_ops = self._appeals_for(OPS)
        self.assertNotIn(aid, map_ops)
        self.assertNotIn(alarm_words, resp_ops.text)
        resp_dean, map_dean = self._appeals_for(DEAN)
        self.assertIsNone(map_dean[aid]["concerns"])
        self.assertTrue(map_dean[aid]["concerns_withheld"])
        self.assertNotIn(alarm_words, resp_dean.text)
        _, map_ok = self._appeals_for(OKAFOR)
        self.assertEqual(map_ok[aid]["held_by"], OKAFOR)
        self.assertEqual(map_ok[aid]["concerns"]["description"], alarm_words)
        self.assertFalse(map_ok[aid]["concerns_withheld"])


if __name__ == "__main__":
    unittest.main()
