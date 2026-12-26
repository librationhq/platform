"""Issue #2230 (Floor-2 #730 bypass on #1889 appeal-page fallback ack).

When every active non-shield seat on a campus is contested on an unanswered
appeal (or the #1889 fallback writes a shield seat into `spine.pages.contact_ref`),
`page_delivery` suppresses SMS and transitions the page to `manual_required`.
Prior to this fix, `paging.page_addressed_to()` omitted the appeal-seat
eligibility guard on Leg 1 (`p.contact_ref = %(seat)s`) AND explicitly exempted
`p.contact_ref = %(seat)s` inside `not_blocked_appeal_seat`, letting a contested
or shield fallback seat POST `/api/console/pages/{page_id}/acknowledge` -> 200
and erase `manual_required` and `/dispatch`.

These witnesses prove:
  1. Zero-DB contract: `page_addressed_to()` removes `p.contact_ref <> %(seat)s`
     and enforces `_appeal_seat_eligible_sql` across ALL three legs (Leg 1
     `p.contact_ref`, Leg 2 `page_delivery_attempts`, Leg 3 `page_deliveries`
     backup slot); `acknowledge_page()` atomically enforces the same guard for
     `APPEAL_KIND` pages in canonical lock order (`cards -> operators ->
     appeals -> pages`) while leaving non-appeal pages untouched; and W6-3
     (`implicated_refs` on elevated cards) is enforced alongside shield and
     contested checks.
  2. Live PG18 + FastAPI HTTP under restricted `spine_app`:
     - Contested `seat-alpha` written into `spine.pages.contact_ref` via #1889
       all-contested fallback -> `page_addressed_to` is `False`, HTTP POST
       `/api/console/pages/{page_id}/acknowledge` returns `403`, `acked_at`
       remains `NULL`, `manual_required` and `/dispatch` remain intact, and
       direct `acknowledge_page()` raises `ValueError` writing nothing.
     - Shield seat (`contact_ref` fallback when no active non-shield seat
       exists) -> `page_addressed_to` is `False`, HTTP POST returns `403`,
       direct `acknowledge_page()` raises `ValueError` writing nothing.
     - W6-3 implicated seat on an elevated card -> `page_addressed_to` is
       `False`, HTTP POST returns flat `404` (`_FLAT_MISS_PAGE`), direct
       `acknowledge_page()` raises `AppealPageSeatImplicatedError` writing
       nothing.
     - Uncontested non-shield active seat addressed on an appeal page ->
       `page_addressed_to` is `True`, HTTP POST succeeds (`200`).
     - Non-appeal page addressed to a seat -> `page_addressed_to` is `True`,
       HTTP POST succeeds (`200`).

Fictional data only (`example.edu`, `555-01xx`, fictional seat handles).
"""
from __future__ import annotations

import os
import pathlib
import re
import sys
import unicodedata
import unittest
import uuid
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi import HTTPException  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import escalation, page_delivery, paging  # noqa: E402
from packages.spine.api import console_api  # noqa: E402
from packages.spine.api.session import WitnessedOperator  # noqa: E402
from packages.spine.escalation import APPEAL_KIND  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

PW = "meridian-sandbox"
APP_DSN = make_conninfo(db_util.DSN, options="-c role=spine_app")
AFTER_HOURS = lambda now: "after_hours"  # noqa: E731
FIXED_NOW = datetime(2026, 12, 6, 3, 0, tzinfo=timezone.utc)

SEAT_ALPHA = "seat-alpha"
SEAT_BETA = "seat-beta"
SEAT_SHIELD = "seat-shield"
SEAT_DESK = "seat-desk"
EP_PRIMARY = "+12015550191"
EP_BACKUP = "+12015550192"


class _FakeWire:
    wire = "fake_2230"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


class _RecordingConn:
    """Zero-DB recording connection for SQL contract and lock-order tests."""

    def __init__(self, ones=None, alls=None):
        self._ones = list(ones or [])
        self._alls = list(alls or [])
        self.calls = []

    def transaction(self):
        return self

    def cursor(self):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, sql, params=None):
        self.calls.append((sql, params))

    def fetchone(self):
        return self._ones.pop(0)

    def fetchall(self):
        return self._alls.pop(0)


class AppealPageAckContractTest(unittest.TestCase):
    """Zero-DB contract tests for #2230 in `packages/spine/paging.py`."""

    CAMPUS_ID = "00000000-0000-4000-8000-000000002230"

    def test_page_addressed_to_enforces_eligibility_on_all_three_legs_without_contact_ref_exemption(self):  # noqa: E501
        page_id = str(uuid.uuid4())
        conn = _RecordingConn(ones=[(False,)])
        with mock.patch.object(paging, "assert_session_tenant"):
            result = paging.page_addressed_to(
                conn, tenant_id=self.CAMPUS_ID, page_id=page_id, seat=SEAT_ALPHA)
        self.assertFalse(result)
        self.assertEqual(len(conn.calls), 1)
        sql, params = conn.calls[0]

        # The #2230 exemption MUST be gone.
        self.assertNotIn("p.contact_ref <> %(seat)s", sql)

        # All 3 outer legs must exist and EVERY leg must apply the eligibility guard.
        self.assertIn("  EXISTS (SELECT 1 FROM spine.pages p", sql)
        leg1, rest = sql.split("  OR EXISTS (SELECT 1 FROM spine.page_delivery_attempts a", 1)
        leg2, leg3 = rest.split("  OR EXISTS (SELECT 1 FROM spine.page_deliveries d", 1)
        self.assertIn("p.contact_ref = %(seat)s", leg1)
        for idx, leg in enumerate((leg1, leg2, leg3), start=1):
            with self.subTest(leg=idx):
                self.assertIn("spine.operators o", leg)
                self.assertIn("o.active", leg)
                self.assertIn("shield_officer", leg)
                self.assertIn("spine.appeals ap", leg)
                self.assertIn("implicated_refs", leg)
                self.assertIn("shield_level = 'elevated'", leg)
                self.assertIn("tenant_id = %(t)s", leg)

        self.assertEqual(params["t"], self.CAMPUS_ID)
        self.assertEqual(params["page_id"], page_id)
        self.assertEqual(params["seat"], SEAT_ALPHA)
        self.assertEqual(params["appeal_kind"], APPEAL_KIND)

    def test_acknowledge_page_guards_appeal_pages_in_canonical_lock_order(self):
        page_id = str(uuid.uuid4())
        appeal_id = str(uuid.uuid4())
        card_a = "00000000-0000-4000-8000-0000000000a1"
        card_b = "00000000-0000-4000-8000-0000000000b2"
        card_c = "00000000-0000-4000-8000-0000000000c3"

        # (a) Non-implicated blocked seat on APPEAL_KIND page with distinct
        # p.card_id, ap.card_id, AND #1063 born emergency card_id:
        # -> enforces READ COMMITTED, locks operators -> operator_roles ->
        # cards (sorted) -> reports (sorted) -> appeals, checks implication,
        # then raises AppealPageSeatIneligibleError before UPDATE.
        blocked_conn = _RecordingConn(ones=[
            ("read committed",),                                 # SHOW transaction_isolation
            (APPEAL_KIND, appeal_id, card_c, card_a, card_b),    # meta SELECT (unsorted 3 cards)
            (False,),                                            # _page_implicates_seat_cur -> False
            (False,),                                            # _page_addressed_to_cur -> False
        ])
        with mock.patch.object(paging, "assert_session_tenant"):
            with self.assertRaises(paging.AppealPageSeatIneligibleError) as ctx:
                paging.acknowledge_page(
                    blocked_conn, tenant_id=self.CAMPUS_ID,
                    page_id=page_id, actor_ref=SEAT_ALPHA)
        self.assertIsInstance(ctx.exception, ValueError)
        self.assertNotIsInstance(ctx.exception, paging.AppealPageSeatImplicatedError)

        sqls = [sql for sql, _ in blocked_conn.calls]
        self.assertFalse(any("UPDATE spine.pages" in s for s in sqls), sqls)
        self.assertFalse(any("INSERT INTO spine.event_staging" in s for s in sqls), sqls)

        iso_idx = next(i for i, s in enumerate(sqls) if s == "SHOW transaction_isolation")
        meta_idx = next(i for i, s in enumerate(sqls) if "FROM spine.pages p" in s and "LEFT JOIN spine.appeals" in s)
        self.assertIn("concerns->'emergency'", sqls[meta_idx])
        # Canonical global total order:
        # operators (ORDER BY operator_id ASC FOR SHARE) -> operator_roles (SHARE)
        # -> cards (ORDER BY card_id FOR SHARE) -> reports (ORDER BY card_id, report_id FOR SHARE)
        # -> appeals (FOR SHARE) -> guards -> pages
        op_lock = next(i for i, s in enumerate(sqls)
                       if "FROM spine.operators" in s and "ORDER BY o.operator_id ASC FOR SHARE" in s)
        role_lock = next(i for i, s in enumerate(sqls)
                         if s == "LOCK TABLE spine.operator_roles IN SHARE MODE")
        card_lock = next(i for i, s in enumerate(sqls)
                         if "FROM spine.cards" in s and "FOR SHARE" in s)
        self.assertIn("ANY(%s::uuid[])", sqls[card_lock])
        self.assertIn("ORDER BY card_id FOR SHARE", sqls[card_lock])
        self.assertEqual(blocked_conn.calls[card_lock][1][1], [card_a, card_b, card_c])
        report_lock = next(i for i, s in enumerate(sqls)
                           if "FROM spine.reports" in s and "ORDER BY card_id, report_id FOR SHARE" in s)
        self.assertIn("ANY(%s::uuid[])", sqls[report_lock])
        self.assertEqual(blocked_conn.calls[report_lock][1][1], [card_a, card_b, card_c])
        appeal_lock = next(i for i, s in enumerate(sqls)
                           if "FROM spine.appeals" in s and "FOR SHARE" in s)
        implicated_idx = next(i for i, s in enumerate(sqls)
                              if "p.subject_kind = %(appeal_kind)s" in s)
        guard_idx = next(i for i, s in enumerate(sqls)
                         if "p.contact_ref = %(seat)s" in s)
        self.assertLess(iso_idx, op_lock)
        self.assertLess(op_lock, role_lock)
        self.assertLess(role_lock, card_lock)
        self.assertLess(card_lock, report_lock)
        self.assertLess(report_lock, appeal_lock)
        self.assertLess(appeal_lock, implicated_idx)
        self.assertLess(implicated_idx, guard_idx)

        # (a2) W6-3 implicated seat on APPEAL_KIND page -> raises dedicated
        # AppealPageSeatImplicatedError (subclass of AppealPageSeatIneligibleError)
        # before UPDATE without running _page_addressed_to_cur.
        implicated_conn = _RecordingConn(ones=[
            ("read committed",),
            (APPEAL_KIND, appeal_id, card_b, card_a, None),  # meta SELECT
            (True,),                                         # _page_implicates_seat_cur -> True
        ])
        with mock.patch.object(paging, "assert_session_tenant"):
            with self.assertRaises(paging.AppealPageSeatImplicatedError) as imp_ctx:
                paging.acknowledge_page(
                    implicated_conn, tenant_id=self.CAMPUS_ID,
                    page_id=page_id, actor_ref=SEAT_ALPHA)
        self.assertIsInstance(imp_ctx.exception, paging.AppealPageSeatIneligibleError)
        imp_sqls = [sql for sql, _ in implicated_conn.calls]
        self.assertFalse(any("UPDATE spine.pages" in s for s in imp_sqls), imp_sqls)

        # (b) Eligible seat on APPEAL_KIND page -> locks in order, then UPDATE + stage.
        ok_conn = _RecordingConn(ones=[
            ("read committed",),
            (APPEAL_KIND, appeal_id, card_a, card_a, None),  # meta SELECT (deduped)
            (False,),                                        # _page_implicates_seat_cur -> False
            (True,),                                         # _page_addressed_to_cur -> True
            (page_id, APPEAL_KIND, appeal_id, card_a),       # UPDATE spine.pages RETURNING
        ])
        with mock.patch.object(paging, "assert_session_tenant"):
            paging.acknowledge_page(
                ok_conn, tenant_id=self.CAMPUS_ID,
                page_id=page_id, actor_ref=SEAT_BETA)
        ok_sqls = [sql for sql, _ in ok_conn.calls]
        card_lock_ok = next(i for i, s in enumerate(ok_sqls)
                            if "FROM spine.cards" in s and "FOR SHARE" in s)
        self.assertEqual(ok_conn.calls[card_lock_ok][1][1], [card_a])
        update_idx = next(i for i, s in enumerate(ok_sqls)
                          if "UPDATE spine.pages" in s)
        stage_idx = next(i for i, s in enumerate(ok_sqls)
                         if "INSERT INTO spine.event_staging" in s)
        appeal_lock_ok = next(i for i, s in enumerate(ok_sqls)
                              if "FROM spine.appeals" in s and "FOR SHARE" in s)
        self.assertLess(appeal_lock_ok, update_idx)
        self.assertLess(update_idx, stage_idx)

        # (c) Non-appeal page WITH a card -> locks operators -> operator_roles ->
        # cards -> reports FOR SHARE, checks W6-3 implication (refuses implicated
        # with AppealPageSeatImplicatedError, admits non-implicated straight to
        # UPDATE + stage without appeal lock).
        task_id = str(uuid.uuid4())
        non_appeal_implicated_conn = _RecordingConn(ones=[
            ("read committed",),
            ("escalation_task", task_id, card_a, None, None),  # meta SELECT
            (True,),                                           # _page_implicates_seat_cur -> True
        ])
        with mock.patch.object(paging, "assert_session_tenant"):
            with self.assertRaises(paging.AppealPageSeatImplicatedError):
                paging.acknowledge_page(
                    non_appeal_implicated_conn, tenant_id=self.CAMPUS_ID,
                    page_id=page_id, actor_ref=SEAT_ALPHA)
        nai_sqls = [sql for sql, _ in non_appeal_implicated_conn.calls]
        self.assertFalse(any("UPDATE spine.pages" in s for s in nai_sqls), nai_sqls)
        self.assertFalse(any("FROM spine.appeals" in s and "FOR SHARE" in s for s in nai_sqls), nai_sqls)
        nai_op_lock = next(i for i, s in enumerate(nai_sqls)
                           if "FROM spine.operators" in s and "ORDER BY o.operator_id ASC FOR SHARE" in s)
        nai_role_lock = next(i for i, s in enumerate(nai_sqls)
                             if s == "LOCK TABLE spine.operator_roles IN SHARE MODE")
        nai_card_lock = next(i for i, s in enumerate(nai_sqls)
                             if "FROM spine.cards" in s and "FOR SHARE" in s)
        nai_report_lock = next(i for i, s in enumerate(nai_sqls)
                               if "FROM spine.reports" in s and "ORDER BY card_id, report_id FOR SHARE" in s)
        self.assertLess(nai_op_lock, nai_role_lock)
        self.assertLess(nai_role_lock, nai_card_lock)
        self.assertLess(nai_card_lock, nai_report_lock)

        non_appeal_conn = _RecordingConn(ones=[
            ("read committed",),
            ("escalation_task", task_id, card_a, None, None),  # meta SELECT
            (False,),                                          # _page_implicates_seat_cur -> False
            (page_id, "escalation_task", task_id, card_a),     # UPDATE spine.pages RETURNING
        ])
        with mock.patch.object(paging, "assert_session_tenant"):
            paging.acknowledge_page(
                non_appeal_conn, tenant_id=self.CAMPUS_ID,
                page_id=page_id, actor_ref="round-desk")
        na_sqls = [sql for sql, _ in non_appeal_conn.calls]
        self.assertFalse(any("FROM spine.appeals" in s and "FOR SHARE" in s for s in na_sqls), na_sqls)
        self.assertTrue(any("UPDATE spine.pages" in s for s in na_sqls), na_sqls)
        self.assertTrue(any("INSERT INTO spine.event_staging" in s for s in na_sqls), na_sqls)

        # (d) Card-less non-appeal page (e.g. fold_quarantine) -> zero FOR SHARE locks.
        q_id = str(uuid.uuid4())
        cardless_conn = _RecordingConn(ones=[
            ("read committed",),
            ("fold_quarantine", q_id, None, None, None),      # meta SELECT
            (page_id, "fold_quarantine", q_id, None),         # UPDATE spine.pages RETURNING
        ])
        with mock.patch.object(paging, "assert_session_tenant"):
            paging.acknowledge_page(
                cardless_conn, tenant_id=self.CAMPUS_ID,
                page_id=page_id, actor_ref="round-desk")
        cl_sqls = [sql for sql, _ in cardless_conn.calls]
        self.assertFalse(any("FOR SHARE" in s for s in cl_sqls), cl_sqls)
        self.assertFalse(any("LOCK TABLE spine.operator_roles" in s for s in cl_sqls), cl_sqls)
        self.assertTrue(any("UPDATE spine.pages" in s for s in cl_sqls), cl_sqls)

    def test_acknowledge_page_refuses_non_read_committed_isolation_before_locks(self):
        """[P0-2] acknowledge_page enforces READ COMMITTED isolation before
        acquiring any row/table locks or writing spine.pages."""
        page_id = str(uuid.uuid4())
        for bad_iso in ("repeatable read", "serializable"):
            with self.subTest(isolation=bad_iso):
                conn = _RecordingConn(ones=[(bad_iso,)])
                with mock.patch.object(paging, "assert_session_tenant"):
                    with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                        paging.acknowledge_page(
                            conn, tenant_id=self.CAMPUS_ID,
                            page_id=page_id, actor_ref=SEAT_ALPHA)
                self.assertEqual([s for s, _ in conn.calls], ["SHOW transaction_isolation"])

        for bad_level in (
            psycopg.IsolationLevel.REPEATABLE_READ,
            psycopg.IsolationLevel.SERIALIZABLE,
        ):
            with self.subTest(conn_isolation_level=bad_level):
                conn = _RecordingConn()
                conn.isolation_level = bad_level
                with mock.patch.object(paging, "assert_session_tenant"):
                    with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                        paging.acknowledge_page(
                            conn, tenant_id=self.CAMPUS_ID,
                            page_id=page_id, actor_ref=SEAT_ALPHA)
                self.assertEqual(conn.calls, [])

    def test_w63_fail_closed_pre_routing_corrupted_emergency_card_and_page_delivery_card_id(self):
        """[P0-3] Zero-DB contract covering all 4 W6-3 fail-closed sub-defects:
          1. Pre-routing elevated cards (implicated_refs IS NULL or cardinality = 0)
             fail closed for non-shield seats.
          2. Corrupted non-empty implicated_refs (NULL element or empty canonical
             ref like '' or ZWSP) fails closed for all seats.
          3. #1063 born emergency card (concerns->'emergency'->>'card_id') is
             included in _appeal_implicated_sql and _page_implicates_seat_cur.
          4. _appeal_page_recipient accepts card_id and page_delivery passes
             card_id_expr='p.card_id' at all 6 _appeal_seat_eligible_sql call sites."""
        # (1) & (2): _cards_implicate_seat_sql fails closed on pre-routing and corrupted refs
        cards_sql = paging._cards_implicate_seat_sql(
            "%(seat)s", "SELECT p.card_id AS cid WHERE p.card_id IS NOT NULL")
        self.assertNotIn("AND c_imp.implicated_refs IS NOT NULL", cards_sql)
        self.assertIn("c_imp.implicated_refs IS NULL", cards_sql)
        self.assertIn("pg_catalog.cardinality(c_imp.implicated_refs) = 0", cards_sql)
        self.assertIn("ref_imp.raw_ref IS NULL", cards_sql)
        self.assertIn("cr_imp.canon_ref = ''", cards_sql)

        # (3): #1063 born emergency card included in _appeal_implicated_sql and _page_implicates_seat_cur
        appeal_imp = paging._appeal_implicated_sql("%(seat)s", "p.subject_id", card_id_expr="p.card_id")
        self.assertIn("ap_imp.concerns->'emergency'->>'card_id'", appeal_imp)
        self.assertIn("OPERATOR(pg_catalog.~)", appeal_imp)

        page_id = str(uuid.uuid4())
        imp_conn = _RecordingConn(ones=[(True,)])
        with mock.patch.object(paging, "assert_session_tenant"):
            self.assertTrue(paging.page_implicates_seat(
                imp_conn, tenant_id=self.CAMPUS_ID, page_id=page_id, seat=SEAT_ALPHA))
        self.assertIn("ap_imp.concerns->'emergency'->>'card_id'", imp_conn.calls[0][0])

        # (4a): _appeal_page_recipient accepts card_id and includes it in _appeal_implicated_sql
        appeal_id = str(uuid.uuid4())
        card_id = str(uuid.uuid4())
        rec_conn = _RecordingConn(ones=[(SEAT_BETA,)])
        chosen = paging._appeal_page_recipient(
            rec_conn, tenant_id=self.CAMPUS_ID, appeal_id=appeal_id,
            fallback=SEAT_ALPHA, card_id=card_id)
        self.assertEqual(chosen, SEAT_BETA)
        rec_sql, rec_params = rec_conn.calls[0]
        self.assertIn("%(page_card_id)s::pg_catalog.uuid", rec_sql)
        self.assertEqual(rec_params["page_card_id"], card_id)

        # (4b): every _appeal_seat_eligible_sql call site in page_delivery.py passes card_id_expr="p.card_id"
        import ast
        pd_src = (
            pathlib.Path(__file__).resolve().parents[1] / "page_delivery.py"
        ).read_text()
        calls = [
            node for node in ast.walk(ast.parse(pd_src))
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "_appeal_seat_eligible_sql"
        ]
        self.assertEqual(len(calls), 6, f"expected 6 call sites in page_delivery.py, found {len(calls)}")
        for idx, call in enumerate(calls, start=1):
            with self.subTest(page_delivery_call=idx):
                kw = {k.arg: k.value for k in call.keywords}
                self.assertIn("card_id_expr", kw)
                self.assertIsInstance(kw["card_id_expr"], ast.Constant)
                self.assertEqual(kw["card_id_expr"].value, "p.card_id")

    def test_canonical_operator_ref_sql_strips_all_ignorable_chars_and_unwraps_uuids(self):
        # Verify paging reuses appeal._SQL_STRIP_SEAT_RE covering ALL 8 non-Cf
        # ignorable/control chars, ALL 170 Unicode 16.0 Cf chars, and ALL 29
        # Python str.isspace() code points.
        from packages.spine.appeal import _SQL_STRIP_SEAT_RE

        self.assertIs(paging._SQL_STRIP_SEAT_RE, _SQL_STRIP_SEAT_RE)
        strip_literal = paging._SQL_STRIP_SEAT_RE
        self.assertTrue(strip_literal.startswith("E'") and strip_literal.endswith("'"))
        py_pattern = strip_literal[2:-1].encode("ascii").decode("unicode_escape")
        compiled = re.compile(py_pattern)

        for label, ch in (
            ("braille_blank", "\u2800"),
            ("hangul_filler", "\u3164"),
            ("halfwidth_hangul_filler", "\uFFA0"),
            ("combining_grapheme_joiner", "\u034F"),
            ("variation_selector_16", "\uFE0F"),
            ("esc_control", "\x1b"),
            ("del_control", "\x7f"),
            ("egyptian_hieroglyph_blank", "\U00013441"),
        ):
            with self.subTest(non_cf_ignorable=label):
                self.assertIsNotNone(compiled.fullmatch(ch), f"{label} ({ch!r}) not stripped")

        for cp in range(0x110000):
            ch = chr(cp)
            if unicodedata.category(ch) == "Cf" or ch.isspace():
                self.assertIsNotNone(
                    compiled.fullmatch(ch),
                    f"U+{cp:04X} ({unicodedata.category(ch)}) not stripped",
                )

        # Verify pg_catalog-qualified non-recursive canonicalizer:
        # strip BEFORE AND AFTER NFKC, PG18 casefold, arbitrary-depth non-recursive
        # UUID unwrap (zero WITH RECURSIVE / depth < 16), cast valid UUID via
        # ::pg_catalog.uuid::pg_catalog.text, fall back to _b.base for non-UUIDs.
        canon_sql = paging._canonical_operator_ref_sql("ref_imp.raw_ref")
        self.assertNotIn("%(", canon_sql)
        self.assertNotIn("WITH RECURSIVE", canon_sql)
        self.assertNotIn("depth < 16", canon_sql)
        self.assertEqual(canon_sql.count(strip_literal), 2, "must strip BEFORE and AFTER NFKC")
        self.assertIn("pg_catalog.normalize(", canon_sql)
        self.assertIn("'NFKC'", canon_sql)
        self.assertIn("pg_catalog.casefold(", canon_sql)
        self.assertIn('COLLATE pg_catalog."pg_unicode_fast"', canon_sql)
        self.assertIn('COLLATE pg_catalog."default"', canon_sql)
        self.assertIn(r"'^(?:[{}]|urn:uuid:|uuid:|urn:)+'", canon_sql)
        self.assertIn(r"'[{}]+$'", canon_sql)
        self.assertIn("OPERATOR(pg_catalog.~)", canon_sql)
        self.assertIn("^[0-9a-f]{32}$", canon_sql)
        self.assertIn("^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", canon_sql)
        self.assertIn("::pg_catalog.uuid::pg_catalog.text", canon_sql)
        self.assertIn("ELSE _b.base END", canon_sql)
        # PG18 correlated reference safety: must NOT wrap base_norm in a non-LATERAL
        # FROM (SELECT ...) derived table that cannot see outer columns.
        self.assertNotIn("FROM (SELECT", canon_sql)
        self.assertIn("FROM LATERAL (SELECT", canon_sql)

    def test_cards_implicate_seat_sql_uses_bidirectional_canonical_operator_and_shield_joins(self):
        """[P0]/[P1] _cards_implicate_seat_sql computes canon_seat once via
        LATERAL, fails closed on NULL/empty canon_seat, keeps exact handle
        matching on o_sh (matching appeal._active_shield so case-colliding
        non-shield handles never inherit shield exemption), and matches o_imp
        bidirectionally on canonical handle OR operator_id::pg_catalog.text."""
        cards_sql = paging._cards_implicate_seat_sql(
            "%(seat)s", "SELECT p.card_id AS cid WHERE p.card_id IS NOT NULL")
        self.assertIn("AS canon_seat) cs_imp", cards_sql)
        self.assertIn("cs_imp.canon_seat IS NULL", cards_sql)
        self.assertIn("cs_imp.canon_seat = ''", cards_sql)
        self.assertIn("o_sh.handle = (%(seat)s)::pg_catalog.text", cards_sql)
        self.assertNotIn("o_sh.operator_id::pg_catalog.text = cs_imp.canon_seat", cards_sql)
        self.assertIn("o_i.operator_id::pg_catalog.text = cs_imp.canon_seat", cards_sql)
        self.assertIn("o_imp.operator_id::pg_catalog.text", cards_sql)
        self.assertIn("cr_imp.canon_ref = cs_imp.canon_seat", cards_sql)
        self.assertIn("cr_imp.canon_ref = o_imp.canon_handle", cards_sql)
        self.assertNotIn("o_imp.handle = (%(seat)s)::pg_catalog.text", cards_sql)

    def test_appeal_recipient_and_eligible_sql_include_dual_card_and_canonical_w63(self):
        appeal_id = str(uuid.uuid4())
        page_id = str(uuid.uuid4())

        # Dual-card predicate checks BOTH ap_imp.card_id and card_id_expr (p.card_id)
        # and matches both canonical handle and operator_id UUID.
        sql_pred = paging._appeal_seat_eligible_sql(
            "%(seat)s", "p.subject_id", card_id_expr="p.card_id")
        self.assertIn("implicated_refs", sql_pred)
        self.assertIn("shield_level = 'elevated'", sql_pred)
        self.assertIn("p.card_id", sql_pred)
        self.assertIn("o_imp.operator_id::pg_catalog.text", sql_pred)
        self.assertIn("pg_catalog.unnest(c_imp.implicated_refs)", sql_pred)
        self.assertIn("o.active", sql_pred)
        self.assertIn("shield_officer", sql_pred)

        # _cascade with page_id passes p.card_id into _appeal_seat_eligible_sql.
        cas_conn = _RecordingConn(ones=[None])
        self.assertEqual(
            paging._cascade(cas_conn, self.CAMPUS_ID, subject_kind=APPEAL_KIND,
                            subject_id=appeal_id, page_id=page_id),
            "none_configured")
        cas_sql = cas_conn.calls[0][0]
        self.assertIn("p.card_id", cas_sql)
        self.assertIn("o_imp.operator_id::pg_catalog.text", cas_sql)
        self.assertIn("p.contact_ref = r.seat_ref", cas_sql)

        # _appeal_page_recipient reuses _appeal_implicated_sql without adding params
        # and keeps ") SELECT o.handle FROM candidate " intact.
        conn = _RecordingConn(ones=[(SEAT_BETA,)])
        chosen = paging._appeal_page_recipient(
            conn, tenant_id=self.CAMPUS_ID, appeal_id=appeal_id, fallback=SEAT_ALPHA)
        self.assertEqual(chosen, SEAT_BETA)
        rec_sql, rec_params = conn.calls[0]
        self.assertIn(") SELECT o.handle FROM candidate ", rec_sql)
        self.assertIn("o_imp.operator_id::pg_catalog.text", rec_sql)
        self.assertIn("pg_catalog.casefold(", rec_sql)
        self.assertIn("ap.created_at", rec_sql)
        self.assertEqual(set(rec_params), {"t", "appeal", "non_contested"})

    def test_console_acknowledge_page_maps_toctou_ineligible_to_flat_403(self):
        """Cure 3 (zero-DB): TOCTOU non-implicated `AppealPageSeatIneligibleError`
        from `acknowledge_page` MUST return flat HTTP 403
        `PAGE_NOT_ADDRESSED_TO_THIS_SEAT`, never HTTP 409 and never reading
        `acked_by`."""
        page_uuid = uuid.uuid4()
        op = WitnessedOperator(
            operator_id=str(uuid.uuid4()),
            tenant_id=self.CAMPUS_ID,
            handle=SEAT_ALPHA,
            display_name="Seat Alpha",
            campus="Fictional Campus",
        )
        conn = _RecordingConn(ones=[(1,)])  # SELECT 1 FROM spine.pages -> exists
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": self.CAMPUS_ID}), \
                mock.patch.object(console_api, "_conn", return_value=conn), \
                mock.patch.object(console_api, "_forbid_shield_seat"), \
                mock.patch.object(console_api, "page_implicates_seat",
                                  return_value=False), \
                mock.patch.object(console_api, "page_addressed_to",
                                  return_value=True), \
                mock.patch.object(
                    console_api, "acknowledge_page",
                    side_effect=paging.AppealPageSeatIneligibleError(
                        "internal reason must not leak")):
            with self.assertRaises(HTTPException) as ctx:
                console_api.console_acknowledge_page(
                    page_id=page_uuid,
                    body=console_api.AckIn(),
                    operator=op)
        self.assertEqual(ctx.exception.status_code, 403)
        self.assertEqual(
            ctx.exception.detail,
            console_api.PAGE_NOT_ADDRESSED_TO_THIS_SEAT)
        # Only the initial existence SELECT ran; acked_by was never queried.
        self.assertEqual(len(conn.calls), 1)
        self.assertNotIn("acked_by", conn.calls[0][0])

    def test_console_acknowledge_page_maps_w63_implicated_and_toctou_to_flat_404(self):
        """Side-Kick R1 [P0-1] (zero-DB): W6-3 implicated seat receives byte-identical
        flat HTTP 404 (`_FLAT_MISS_PAGE`) both on initial check AND on TOCTOU
        `AppealPageSeatImplicatedError`, closing the 403/404 existence oracle."""
        page_uuid = uuid.uuid4()
        op = WitnessedOperator(
            operator_id=str(uuid.uuid4()),
            tenant_id=self.CAMPUS_ID,
            handle=SEAT_ALPHA,
            display_name="Seat Alpha",
            campus="Fictional Campus",
        )
        # (a) Initial visibility check catches W6-3 implication -> 404 _FLAT_MISS_PAGE
        conn_init = _RecordingConn(ones=[(1,)])
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": self.CAMPUS_ID}), \
                mock.patch.object(console_api, "_conn", return_value=conn_init), \
                mock.patch.object(console_api, "_forbid_shield_seat"), \
                mock.patch.object(console_api, "page_implicates_seat",
                                  return_value=True), \
                mock.patch.object(console_api, "page_addressed_to") as pat_mock, \
                mock.patch.object(console_api, "acknowledge_page") as ack_mock:
            with self.assertRaises(HTTPException) as ctx_init:
                console_api.console_acknowledge_page(
                    page_id=page_uuid, body=console_api.AckIn(), operator=op)
        self.assertEqual(ctx_init.exception.status_code, 404)
        self.assertEqual(ctx_init.exception.detail, console_api._FLAT_MISS_PAGE)
        pat_mock.assert_not_called()
        ack_mock.assert_not_called()

        # (b) TOCTOU AppealPageSeatImplicatedError -> 404 _FLAT_MISS_PAGE (never 403/409)
        conn_toctou = _RecordingConn(ones=[(1,)])
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": self.CAMPUS_ID}), \
                mock.patch.object(console_api, "_conn", return_value=conn_toctou), \
                mock.patch.object(console_api, "_forbid_shield_seat"), \
                mock.patch.object(console_api, "page_implicates_seat",
                                  return_value=False), \
                mock.patch.object(console_api, "page_addressed_to",
                                  return_value=True), \
                mock.patch.object(
                    console_api, "acknowledge_page",
                    side_effect=paging.AppealPageSeatImplicatedError(
                        "internal reason must not leak")):
            with self.assertRaises(HTTPException) as ctx_toctou:
                console_api.console_acknowledge_page(
                    page_id=page_uuid, body=console_api.AckIn(), operator=op)
        self.assertEqual(ctx_toctou.exception.status_code, 404)
        self.assertEqual(ctx_toctou.exception.detail, console_api._FLAT_MISS_PAGE)
        self.assertEqual(len(conn_toctou.calls), 1)
        self.assertNotIn("acked_by", conn_toctou.calls[0][0])

    def test_console_acknowledge_page_rechecks_implication_on_micro_toctou(self):
        """Pre-push Attacker [P1-2] (zero-DB): if W6-3 implication commits in the
        micro-window between initial `page_implicates_seat` (False) and
        `page_addressed_to` (False), `console_acknowledge_page` MUST re-check
        `page_implicates_seat` and return flat HTTP 404 (`_FLAT_MISS_PAGE`),
        never HTTP 403."""
        page_uuid = uuid.uuid4()
        op = WitnessedOperator(
            operator_id=str(uuid.uuid4()),
            tenant_id=self.CAMPUS_ID,
            handle=SEAT_ALPHA,
            display_name="Seat Alpha",
            campus="Fictional Campus",
        )
        conn = _RecordingConn(ones=[(1,)])
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": self.CAMPUS_ID}), \
                mock.patch.object(console_api, "_conn", return_value=conn), \
                mock.patch.object(console_api, "_forbid_shield_seat"), \
                mock.patch.object(console_api, "page_implicates_seat",
                                  side_effect=[False, True]) as imp_mock, \
                mock.patch.object(console_api, "page_addressed_to",
                                  return_value=False), \
                mock.patch.object(console_api, "acknowledge_page") as ack_mock:
            with self.assertRaises(HTTPException) as ctx:
                console_api.console_acknowledge_page(
                    page_id=page_uuid, body=console_api.AckIn(), operator=op)
        self.assertEqual(ctx.exception.status_code, 404)
        self.assertEqual(ctx.exception.detail, console_api._FLAT_MISS_PAGE)
        self.assertEqual(imp_mock.call_count, 2)
        ack_mock.assert_not_called()

    def test_page_implicates_seat_checks_non_appeal_pages_by_card_id(self):
        """Pre-push Attacker [P1-3] (zero-DB): `page_implicates_seat` checks
        `p.card_id` for ALL `subject_kind`s (not restricted to `APPEAL_KIND` on
        the outer `spine.pages` filter), plus `ap.card_id` for appeal pages."""
        page_id = str(uuid.uuid4())
        conn = _RecordingConn(ones=[(True,)])
        with mock.patch.object(paging, "assert_session_tenant"):
            self.assertTrue(paging.page_implicates_seat(
                conn, tenant_id=self.CAMPUS_ID, page_id=page_id, seat=SEAT_ALPHA))
        sql = conn.calls[0][0]
        # Outer WHERE on spine.pages must NOT filter by subject_kind = appeal_kind.
        outer_prefix = sql.split("EXISTS (SELECT 1 FROM spine.cards")[0]
        self.assertNotIn("p.subject_kind = %(appeal_kind)s", outer_prefix)
        self.assertIn("SELECT p.card_id AS cid WHERE p.card_id IS NOT NULL", sql)
        self.assertIn("FROM spine.appeals ap_imp", sql)


class AppealPageAckLivePG18Test(unittest.TestCase):
    """Live PG18 + FastAPI HTTP witnesses under restricted `spine_app`."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)

    def setUp(self):
        from packages.spine.intake import damper
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    # ── campus & session helpers ────────────────────────────────────────
    def _campus(self, seats, *, shield_seats=()):
        t = str(uuid.uuid4())
        self.owner.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, %s, 'Fictional 2230 College', true)",
            (t, "ack2230-" + t[:8]))
        self.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
        for handle in seats:
            self.owner.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash) VALUES (%s, %s, %s, crypt(%s, gen_salt('bf')))",
                (t, handle, f"Seat {handle}", PW))
        for handle in shield_seats:
            self.owner.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                "zone, granted_by) VALUES (%s, %s, 'shield_officer', NULL, "
                "'fixture-2230')", (t, handle))
        return t

    def _app_conn(self, tenant):
        conn = psycopg.connect(APP_DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
        return conn

    def _at(self, tenant):
        return mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": APP_DSN,
            "SPINE_TENANT_ID": tenant,
            "SPINE_SESSION_SECRET": "fictional-2230-secret",
        })

    def _as(self, tenant, handle, method, path, body=None):
        with self._at(tenant):
            self.client.cookies.clear()
            login = self.client.post(
                "/api/console/session/login",
                json={"handle": handle, "password": PW})
            self.assertEqual(login.status_code, 200, login.text)
            r = self.client.request(method, path, json=body)
            self.client.cookies.clear()
            return r

    def _roster(self, tenant, desk, primary, backup=None):
        body = {"primary_ref": primary, "primary_endpoint": EP_PRIMARY}
        if backup is not None:
            body.update(backup_ref=backup, backup_endpoint=EP_BACKUP)
        r = self._as(tenant, desk, "PUT", "/api/console/oncall/roster", body)
        self.assertEqual(r.status_code, 200, r.text)

    def _report_and_contest(self, tenant, tag, *, contest_actors=(),
                            elevated_implicated=()):
        with self._at(tenant):
            self.client.cookies.clear()
            rep = self.client.post("/api/reports", json={
                "reporter_ref": f"{tag}@example.edu",
                "content_text": f"Fictional 2230 Hall {tag} fixture report."})
            self.assertEqual(rep.status_code, 200, rep.text)
            mine = rep.json()
        card_id = mine["card_id"]
        if contest_actors:
            # First contested actor closes via public route; additional seats
            # stage handling acts on the card before the contest opens.
            r = self._as(
                tenant, contest_actors[0], "POST",
                f"/api/console/cards/{card_id}/not-campus",
                {"reason": "Fictional: handled before contest."})
            self.assertEqual(r.status_code, 200, r.text)
            for seat in contest_actors[1:]:
                self.owner.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (tenant,))
                self.owner.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, 'notice.approved', "
                    "jsonb_build_object('notice_id', %s, '_actor', "
                    "jsonb_build_object('type', 'human', 'ref', %s)))",
                    (tenant, card_id, str(uuid.uuid4()), seat))
        if elevated_implicated:
            self.owner.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant,))
            self.owner.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND card_id = %s",
                (tenant, card_id))
            self.owner.execute(
                "UPDATE spine.cards SET implicated_refs = %s "
                "WHERE tenant_id = %s AND card_id = %s",
                (list(elevated_implicated), tenant, card_id))
        with self._at(tenant):
            self.client.cookies.clear()
            contest = self.client.post("/api/reports", json={
                "content_text": "This was wrong; nobody answered.",
                "appeal": {"receipt": mine["receipt"]}})
            self.assertEqual(contest.status_code, 200, contest.text)
            return mine, contest.json()

    def _expire_and_page(self, tenant, machine, appeal_id):
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (tenant,))
        self.owner.execute(
            "UPDATE spine.appeal_clocks SET started_at = started_at - "
            "interval '300 minutes' WHERE tenant_id = %s AND appeal_id = %s",
            (tenant, appeal_id))
        escalation.sweep_appeal_clocks(machine, tenant_id=tenant)
        paging.sweep_pages(machine, tenant_id=tenant,
                           window_at=AFTER_HOURS, now=FIXED_NOW)
        wire = _FakeWire()
        page_delivery.beat(
            machine, tenant_id=tenant, wire=wire,
            judgment=page_delivery.Judgment(clock=lambda: 0.0))
        row = self.owner.execute(
            "SELECT page_id::text, contact_ref, acked_at FROM spine.pages "
            "WHERE tenant_id = %s AND subject_kind = %s AND subject_id = %s",
            (tenant, APPEAL_KIND, appeal_id)).fetchone()
        self.assertIsNotNone(row, "appeal page was not created")
        return row[0], row[1], wire

    # ── live witnesses ──────────────────────────────────────────────────
    def test_contested_fallback_contact_ref_cannot_ack_via_http_or_store(self):
        """All active non-shield seats contested -> #1889 writes `seat-alpha`
        into `contact_ref` and `page_delivery` moves to `manual_required`.
        `seat-alpha` MUST be refused (403 on HTTP, False on page_addressed_to,
        ValueError on direct acknowledge_page), leaving `acked_at IS NULL`,
        `manual_required`, and `/dispatch` intact."""
        t = self._campus((SEAT_ALPHA,))
        machine = self._app_conn(t)
        self._roster(t, SEAT_ALPHA, SEAT_ALPHA)
        _mine, contest = self._report_and_contest(
            t, "2230-all-contested", contest_actors=(SEAT_ALPHA,))
        aid = contest["appeal_id"]
        page_id, contact_ref, wire = self._expire_and_page(t, machine, aid)

        self.assertEqual(contact_ref, SEAT_ALPHA)
        self.assertEqual(wire.sent, [], f"contested primary texted: {wire.sent}")
        self.assertEqual(
            self.owner.execute(
                "SELECT phase FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s", (t, page_id)).fetchall(),
            [("manual_required",)])

        # 1. page_addressed_to refuses under restricted spine_app
        self.assertFalse(paging.page_addressed_to(
            machine, tenant_id=t, page_id=page_id, seat=SEAT_ALPHA))

        # 2. HTTP POST /acknowledge refused (403)
        r = self._as(t, SEAT_ALPHA, "POST",
                     f"/api/console/pages/{page_id}/acknowledge", {})
        self.assertEqual(r.status_code, 403, r.text)

        # 3. Direct acknowledge_page() refused cleanly under restricted spine_app
        with self.assertRaises(ValueError):
            paging.acknowledge_page(
                machine, tenant_id=t, page_id=page_id, actor_ref=SEAT_ALPHA)

        # 4. Page remains unacked, manual_required intact, still on /dispatch
        self.assertEqual(
            self.owner.execute(
                "SELECT acked_at, acked_by FROM spine.pages "
                "WHERE tenant_id = %s AND page_id = %s", (t, page_id)).fetchone(),
            (None, None))
        self.assertEqual(
            self.owner.execute(
                "SELECT phase FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s", (t, page_id)).fetchall(),
            [("manual_required",)])
        disp = self._as(t, SEAT_ALPHA, "GET", "/api/console/dispatch")
        self.assertEqual(disp.status_code, 200, disp.text)
        pages = [p for p in disp.json()["pages"] if p["page_id"] == page_id]
        self.assertEqual(len(pages), 1, pages)
        self.assertIsNotNone(pages[0]["manual_required_at"], pages[0])

    def test_shield_seat_fallback_contact_ref_cannot_ack_via_http_or_store(self):
        """Campus with ONLY a shield seat -> `contact_ref` falls back to
        `seat-shield`, `page_delivery` moves to `manual_required`. `seat-shield`
        MUST be refused on `page_addressed_to`, HTTP `/acknowledge`, and direct
        `acknowledge_page`."""
        t = self._campus((SEAT_SHIELD,), shield_seats=(SEAT_SHIELD,))
        machine = self._app_conn(t)
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (t,))
        self.owner.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref, channel) "
            "VALUES (%s, %s, 'seam')", (t, SEAT_SHIELD))
        self.owner.execute(
            "INSERT INTO spine.oncall_roster (tenant_id, revision, slot, seat_ref, "
            "endpoint, set_by) VALUES (%s, 1, 'primary', %s, %s, 'fixture-2230')",
            (t, SEAT_SHIELD, EP_PRIMARY))
        _mine, contest = self._report_and_contest(t, "2230-shield-only")
        aid = contest["appeal_id"]
        page_id, contact_ref, wire = self._expire_and_page(t, machine, aid)

        self.assertEqual(contact_ref, SEAT_SHIELD)
        self.assertEqual(wire.sent, [])
        self.assertEqual(
            self.owner.execute(
                "SELECT phase FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s", (t, page_id)).fetchall(),
            [("manual_required",)])

        self.assertFalse(paging.page_addressed_to(
            machine, tenant_id=t, page_id=page_id, seat=SEAT_SHIELD))
        r = self._as(t, SEAT_SHIELD, "POST",
                     f"/api/console/pages/{page_id}/acknowledge", {})
        self.assertEqual(r.status_code, 403, r.text)
        with self.assertRaises(ValueError):
            paging.acknowledge_page(
                machine, tenant_id=t, page_id=page_id, actor_ref=SEAT_SHIELD)
        self.assertEqual(
            self.owner.execute(
                "SELECT acked_at FROM spine.pages "
                "WHERE tenant_id = %s AND page_id = %s", (t, page_id)).fetchone(),
            (None,))

    def test_w63_implicated_seat_on_elevated_card_cannot_ack_appeal_page(self):
        """W6-3 (`implicated_refs` on an elevated card): an implicated seat
        written into `contact_ref` receives byte-identical flat 404
        (`_FLAT_MISS_PAGE`) on HTTP `/acknowledge` and `AppealPageSeatImplicatedError`
        on direct `acknowledge_page`."""
        t = self._campus((SEAT_ALPHA,))
        machine = self._app_conn(t)
        self._roster(t, SEAT_ALPHA, SEAT_ALPHA)
        _mine, contest = self._report_and_contest(
            t, "2230-w63", elevated_implicated=(SEAT_ALPHA,))
        aid = contest["appeal_id"]
        page_id, contact_ref, wire = self._expire_and_page(t, machine, aid)

        self.assertEqual(contact_ref, SEAT_ALPHA)
        self.assertEqual(wire.sent, [])
        self.assertTrue(paging.page_implicates_seat(
            machine, tenant_id=t, page_id=page_id, seat=SEAT_ALPHA))
        self.assertFalse(paging.page_addressed_to(
            machine, tenant_id=t, page_id=page_id, seat=SEAT_ALPHA))
        miss = self._as(t, SEAT_ALPHA, "POST",
                        f"/api/console/pages/{uuid.uuid4()}/acknowledge", {})
        r = self._as(t, SEAT_ALPHA, "POST",
                     f"/api/console/pages/{page_id}/acknowledge", {})
        self.assertEqual((r.status_code, r.content), (404, miss.content))
        self.assertEqual(r.json()["detail"], console_api._FLAT_MISS_PAGE)
        with self.assertRaises(paging.AppealPageSeatImplicatedError):
            paging.acknowledge_page(
                machine, tenant_id=t, page_id=page_id, actor_ref=SEAT_ALPHA)

    def test_w63_implicated_returns_byte_identical_404_before_ack_after_ack_and_on_toctou(self):
        """Side-Kick R1 [P0-1] (live PG18): W6-3 implicated operator gets
        byte-identical flat 404 (`_FLAT_MISS_PAGE`) before ack, after another
        seat acks, and on concurrent TOCTOU implication."""
        t = self._campus((SEAT_ALPHA, SEAT_BETA))
        machine = self._app_conn(t)
        self._roster(t, SEAT_BETA, SEAT_ALPHA, SEAT_BETA)
        _mine, contest = self._report_and_contest(
            t, "2230-w63-404", elevated_implicated=(SEAT_ALPHA,))
        aid = contest["appeal_id"]
        page_id, contact_ref, _wire = self._expire_and_page(t, machine, aid)
        self.assertEqual(contact_ref, SEAT_BETA)

        miss = self._as(t, SEAT_ALPHA, "POST",
                        f"/api/console/pages/{uuid.uuid4()}/acknowledge", {})
        self.assertEqual(miss.status_code, 404)

        # (1) Before ack: flat 404 byte-identical to missing page_id
        before = self._as(t, SEAT_ALPHA, "POST",
                          f"/api/console/pages/{page_id}/acknowledge", {})
        self.assertEqual((before.status_code, before.content), (404, miss.content))

        # (2) After clean SEAT_BETA acks: STILL flat 404 byte-identical
        acked = self._as(t, SEAT_BETA, "POST",
                         f"/api/console/pages/{page_id}/acknowledge", {})
        self.assertEqual(acked.status_code, 200, acked.text)
        after = self._as(t, SEAT_ALPHA, "POST",
                         f"/api/console/pages/{page_id}/acknowledge", {})
        self.assertEqual((after.status_code, after.content), (404, miss.content))

        # (3) TOCTOU: seat becomes W6-3 implicated after page_addressed_to
        # returned True and before acknowledge_page executes -> flat 404!
        t2 = self._campus((SEAT_ALPHA, SEAT_BETA))
        m2 = self._app_conn(t2)
        self._roster(t2, SEAT_BETA, SEAT_ALPHA, SEAT_BETA)
        mine2, contest2 = self._report_and_contest(
            t2, "2230-w63-toctou", contest_actors=(SEAT_ALPHA,))
        aid2 = contest2["appeal_id"]
        card2 = mine2["card_id"]
        page2, _c2, _w2 = self._expire_and_page(t2, m2, aid2)
        miss2 = self._as(t2, SEAT_BETA, "POST",
                         f"/api/console/pages/{uuid.uuid4()}/acknowledge", {})

        real_pat = console_api.page_addressed_to

        def _race_implicate(conn, *, tenant_id, page_id, seat):
            allowed = real_pat(conn, tenant_id=tenant_id, page_id=page_id, seat=seat)
            self.owner.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            self.owner.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND card_id = %s", (tenant_id, card2))
            self.owner.execute(
                "UPDATE spine.cards SET implicated_refs = %s "
                "WHERE tenant_id = %s AND card_id = %s",
                ([seat], tenant_id, card2))
            return allowed

        with mock.patch.object(console_api, "page_addressed_to",
                               side_effect=_race_implicate):
            r_toctou = self._as(t2, SEAT_BETA, "POST",
                                f"/api/console/pages/{page2}/acknowledge", {})
        self.assertEqual((r_toctou.status_code, r_toctou.content),
                         (404, miss2.content))
        self.assertEqual(
            self.owner.execute(
                "SELECT acked_at FROM spine.pages "
                "WHERE tenant_id = %s AND page_id = %s",
                (t2, page2)).fetchone(),
            (None,))

    def test_w63_all_29_python_isspace_chars_including_fs_gs_rs_us_nel_blocked(self):
        """Side-Kick R1 [P0-2] (live PG18): all 29 Python `str.isspace()` chars
        (including U+001C..U+001F and U+0085 NEL) are trimmed before and after
        wrapper unwrapping, blocking all 4 live bypass shapes."""
        canon_expr = paging._canonical_operator_ref_sql("%(raw)s")
        all_ws = [cp for cp in range(0x110000) if chr(cp).isspace()]
        self.assertEqual(len(all_ws), 29)
        for cp in all_ws:
            ch = chr(cp)
            got = self.owner.execute(
                f"SELECT {canon_expr}",
                {"raw": f"{ch}{SEAT_ALPHA}{ch}"},
            ).fetchone()[0]
            self.assertEqual(got, SEAT_ALPHA, f"U+{cp:04X} not trimmed: {got!r}")

        attacks = (
            ("nel_prefix", lambda _op_id: f"\x85{SEAT_ALPHA}"),
            ("fs_uuid", lambda op_id: f"\x1c{op_id}"),
            ("braced_nel_uuid", lambda op_id: f"{{\x85{op_id}}}"),
            ("us_suffix", lambda _op_id: f"{SEAT_ALPHA}\x1f"),
        )
        for name, make_ref in attacks:
            with self.subTest(attack=name):
                t = self._campus((SEAT_ALPHA,))
                machine = self._app_conn(t)
                self._roster(t, SEAT_ALPHA, SEAT_ALPHA)
                op_id = str(self.owner.execute(
                    "SELECT operator_id FROM spine.operators "
                    "WHERE tenant_id = %s AND handle = %s",
                    (t, SEAT_ALPHA)).fetchone()[0])
                _mine, contest = self._report_and_contest(
                    t, f"2230-ws-{name}", elevated_implicated=(make_ref(op_id),))
                aid = contest["appeal_id"]
                page_id, _contact_ref, wire = self._expire_and_page(t, machine, aid)
                self.assertEqual(wire.sent, [], f"attack {name} texted implicated seat")
                self.assertFalse(paging.page_addressed_to(
                    machine, tenant_id=t, page_id=page_id, seat=SEAT_ALPHA))
                r = self._as(t, SEAT_ALPHA, "POST",
                             f"/api/console/pages/{page_id}/acknowledge", {})
                self.assertEqual(r.status_code, 404, r.text)
                self.assertEqual(r.json()["detail"], console_api._FLAT_MISS_PAGE)
                self.assertEqual(
                    self.owner.execute(
                        "SELECT acked_at FROM spine.pages "
                        "WHERE tenant_id = %s AND page_id = %s",
                        (t, page_id)).fetchone(),
                    (None,))

    def test_non_uuid_urn_prefix_implication_does_not_block_clean_seat(self):
        """Side-Kick R1 [P1-3] (live PG18): wrapper unwrapping applies ONLY when
        the unwrapped result is a valid UUID; implicating `'urn:ops-clean'`
        blocks `'urn:ops-clean'` (404) without blocking clean `'ops-clean'` (200)."""
        clean = "ops-clean"
        prefixed = "urn:ops-clean"
        t = self._campus((clean, prefixed))
        machine = self._app_conn(t)
        self._roster(t, clean, clean)
        _mine, contest = self._report_and_contest(
            t, "2230-urn-non-uuid",
            elevated_implicated=(prefixed, "{ops-clean}", "uuid:ops-clean"))
        aid = contest["appeal_id"]
        page_id, contact_ref, wire = self._expire_and_page(t, machine, aid)

        self.assertEqual(contact_ref, clean)
        self.assertEqual(len(wire.sent), 1, wire.sent)
        self.assertTrue(paging.page_implicates_seat(
            machine, tenant_id=t, page_id=page_id, seat=prefixed))
        self.assertFalse(paging.page_implicates_seat(
            machine, tenant_id=t, page_id=page_id, seat=clean))
        self.assertTrue(paging.page_addressed_to(
            machine, tenant_id=t, page_id=page_id, seat=clean))

        refused = self._as(t, prefixed, "POST",
                           f"/api/console/pages/{page_id}/acknowledge", {})
        self.assertEqual(refused.status_code, 404, refused.text)
        self.assertEqual(refused.json()["detail"], console_api._FLAT_MISS_PAGE)

        acked = self._as(t, clean, "POST",
                         f"/api/console/pages/{page_id}/acknowledge", {})
        self.assertEqual(acked.status_code, 200, acked.text)
        self.assertEqual(
            acked.json(), {"page_id": page_id, "acknowledged_by": clean})

    def test_w63_implicated_unicode_cf_nfkc_casefold_and_uuid_operator_id_blocked(self):
        """Cure 1 (live PG18): W6-3 canonicalization blocks obfuscated handles
        (170 Cf code points, NFKC fullwidth, PG18 casefold `'ß-seat'`/`'AΣ'`/`'İ-seat'`)
        and `operator_id` UUID encodings (`urn:urn:uuid:`, `{...}`, 32-hex)."""
        # Direct PG18 SQL verification of non-ASCII casefold pairs ('AΣ'/'aς',
        # 'İ-seat'/'i\u0307-seat') where 0092 limits spine.operators.handle to ASCII.
        canon_a = paging._canonical_operator_ref_sql("%(lhs)s")
        canon_b = paging._canonical_operator_ref_sql("%(rhs)s")
        for lhs, rhs in (
            ("A\u03a3", "a\u03c2"),
            ("\u0130-seat", "i\u0307-SEAT"),
            ("\u00df-seat", "ss-seat"),
            ("\u200b\U000E0020\uff53\uff45\uff41\uff54\uff0d\uff41\uff4c\uff50\uff48\uff41\u00ad ",
             "seat-alpha"),
        ):
            with self.subTest(pg18_canon=(lhs, rhs)):
                row = self.owner.execute(
                    f"SELECT {canon_a}, {canon_b}",
                    {"lhs": lhs, "rhs": rhs},
                ).fetchone()
                self.assertEqual(row[0], row[1], row)

        # Full end-to-end HTTP + page_addressed_to + acknowledge_page witnesses
        # under restricted spine_app with legal 0092 ASCII handles.
        cases = (
            ("cf_and_nfkc", SEAT_ALPHA,
             lambda _op_id: "\u200b\U000E0020\uff53\uff45\uff41\uff54\uff0d\uff41\uff4c\uff50\uff48\uff41\u00ad "),
            ("casefold_sharp_s", "ss-seat",
             lambda _op_id: "\u00df-SEAT"),
            ("uuid_nested_urn_braces_32hex", SEAT_ALPHA,
             lambda op_id: " { urn:urn:uuid: " + op_id.replace("-", "").upper() + "\u200b } "),
        )
        for name, handle, make_ref in cases:
            with self.subTest(case=name):
                t = self._campus((handle,))
                machine = self._app_conn(t)
                self._roster(t, handle, handle)
                op_id = str(self.owner.execute(
                    "SELECT operator_id FROM spine.operators "
                    "WHERE tenant_id = %s AND handle = %s",
                    (t, handle)).fetchone()[0])
                _mine, contest = self._report_and_contest(
                    t, f"2230-u-{name}", elevated_implicated=(make_ref(op_id),))
                aid = contest["appeal_id"]
                page_id, contact_ref, wire = self._expire_and_page(t, machine, aid)

                self.assertEqual(contact_ref, handle)
                self.assertEqual(wire.sent, [])
                self.assertFalse(paging.page_addressed_to(
                    machine, tenant_id=t, page_id=page_id, seat=handle))
                r = self._as(t, handle, "POST",
                             f"/api/console/pages/{page_id}/acknowledge", {})
                self.assertEqual(r.status_code, 404, r.text)
                self.assertEqual(
                    r.json()["detail"], console_api._FLAT_MISS_PAGE)
                with self.assertRaises(paging.AppealPageSeatImplicatedError):
                    paging.acknowledge_page(
                        machine, tenant_id=t, page_id=page_id, actor_ref=handle)

    def test_w63_dual_card_p_card_id_distinct_or_appeal_card_null_blocked(self):
        """Cure 2 (live PG18): W6-3 checks BOTH `p.card_id` and `ap.card_id`,
        blocking an implicated seat even when `p.card_id <> ap.card_id` or
        `ap.card_id IS NULL`."""
        for mode in ("distinct_p_card", "null_ap_card"):
            with self.subTest(mode=mode):
                t = self._campus((SEAT_ALPHA,))
                machine = self._app_conn(t)
                self._roster(t, SEAT_ALPHA, SEAT_ALPHA)

                # Create an elevated card implicating SEAT_ALPHA via public route.
                with self._at(t):
                    self.client.cookies.clear()
                    elev_rep = self.client.post("/api/reports", json={
                        "reporter_ref": f"elev-{mode}@example.edu",
                        "content_text": f"Fictional 2230 elevated {mode} report."})
                    self.assertEqual(elev_rep.status_code, 200, elev_rep.text)
                    elev_card = elev_rep.json()["card_id"]
                self.owner.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (t,))
                self.owner.execute(
                    "UPDATE spine.reports SET shield_level = 'elevated' "
                    "WHERE tenant_id = %s AND card_id = %s", (t, elev_card))
                self.owner.execute(
                    "UPDATE spine.cards SET implicated_refs = %s "
                    "WHERE tenant_id = %s AND card_id = %s",
                    ([SEAT_ALPHA], t, elev_card))

                if mode == "distinct_p_card":
                    _mine, contest = self._report_and_contest(t, f"2230-dc-{mode}")
                    aid = contest["appeal_id"]
                    page_id, _contact_ref, _wire = self._expire_and_page(t, machine, aid)
                    self.owner.execute(
                        "SELECT set_config('app.tenant_id', %s, false)", (t,))
                    self.owner.execute(
                        "UPDATE spine.pages SET card_id = %s "
                        "WHERE tenant_id = %s AND page_id = %s",
                        (elev_card, t, page_id))
                else:
                    # Un-anchored appeal row with card_id = NULL, page pointing at elev_card.
                    aid = str(self.owner.execute(
                        "INSERT INTO spine.appeals (tenant_id, card_id, "
                        "opened_by, concerns) VALUES (%s, NULL, 'member-2230', "
                        "'{}'::jsonb) RETURNING appeal_id", (t,)).fetchone()[0])
                    page_id = str(self.owner.execute(
                        "INSERT INTO spine.pages (tenant_id, subject_kind, "
                        "subject_id, card_id, contact_ref, channel, ack_deadline) "
                        "VALUES (%s, %s, %s, %s, %s, 'seam', "
                        "now() + interval '15 minutes') RETURNING page_id",
                        (t, APPEAL_KIND, aid, elev_card, SEAT_ALPHA)).fetchone()[0])

                self.assertFalse(paging.page_addressed_to(
                    machine, tenant_id=t, page_id=page_id, seat=SEAT_ALPHA))
                r = self._as(t, SEAT_ALPHA, "POST",
                             f"/api/console/pages/{page_id}/acknowledge", {})
                self.assertEqual(r.status_code, 404, r.text)
                self.assertEqual(
                    r.json()["detail"], console_api._FLAT_MISS_PAGE)
                with self.assertRaises(paging.AppealPageSeatImplicatedError):
                    paging.acknowledge_page(
                        machine, tenant_id=t, page_id=page_id,
                        actor_ref=SEAT_ALPHA)

    def test_toctou_newly_ineligible_seat_gets_flat_403_not_409(self):
        """Cure 3 (live PG18): if a seat becomes ineligible between
        `page_addressed_to` and `acknowledge_page`, HTTP `/acknowledge` returns
        flat 403 `PAGE_NOT_ADDRESSED_TO_THIS_SEAT` (never 409) and writes nothing."""
        t = self._campus((SEAT_ALPHA, SEAT_BETA))
        machine = self._app_conn(t)
        self._roster(t, SEAT_BETA, SEAT_ALPHA, SEAT_BETA)
        _mine, contest = self._report_and_contest(
            t, "2230-toctou", contest_actors=(SEAT_ALPHA,))
        aid = contest["appeal_id"]
        page_id, contact_ref, _wire = self._expire_and_page(t, machine, aid)
        self.assertEqual(contact_ref, SEAT_BETA)

        # Simulate TOCTOU: seat becomes shield_officer right after
        # page_addressed_to returned True, before acknowledge_page executes.
        real_pat = console_api.page_addressed_to

        def _race_grant_shield(conn, *, tenant_id, page_id, seat):
            allowed = real_pat(conn, tenant_id=tenant_id, page_id=page_id, seat=seat)
            self.owner.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            self.owner.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                "zone, granted_by) VALUES (%s, %s, 'shield_officer', NULL, "
                "'fixture-toctou')", (tenant_id, seat))
            return allowed

        with mock.patch.object(console_api, "page_addressed_to",
                               side_effect=_race_grant_shield):
            r = self._as(t, SEAT_BETA, "POST",
                         f"/api/console/pages/{page_id}/acknowledge", {})
        self.assertEqual(r.status_code, 403, r.text)
        self.assertEqual(
            r.json()["detail"],
            console_api.PAGE_NOT_ADDRESSED_TO_THIS_SEAT)
        self.assertEqual(
            self.owner.execute(
                "SELECT acked_at FROM spine.pages "
                "WHERE tenant_id = %s AND page_id = %s",
                (t, page_id)).fetchone(),
            (None,))

    def test_uncontested_non_shield_seat_can_ack_appeal_page(self):
        """An active, non-shield, uncontested seat addressed on an appeal page
        passes `page_addressed_to` and succeeds (`200`) on `/acknowledge`."""
        t = self._campus((SEAT_ALPHA, SEAT_BETA))
        machine = self._app_conn(t)
        self._roster(t, SEAT_BETA, SEAT_ALPHA, SEAT_BETA)
        _mine, contest = self._report_and_contest(
            t, "2230-eligible", contest_actors=(SEAT_ALPHA,))
        aid = contest["appeal_id"]
        page_id, contact_ref, _wire = self._expire_and_page(t, machine, aid)

        self.assertEqual(contact_ref, SEAT_BETA)
        self.assertFalse(paging.page_addressed_to(
            machine, tenant_id=t, page_id=page_id, seat=SEAT_ALPHA))
        self.assertTrue(paging.page_addressed_to(
            machine, tenant_id=t, page_id=page_id, seat=SEAT_BETA))

        refused = self._as(t, SEAT_ALPHA, "POST",
                           f"/api/console/pages/{page_id}/acknowledge", {})
        self.assertEqual(refused.status_code, 403, refused.text)
        acked = self._as(t, SEAT_BETA, "POST",
                         f"/api/console/pages/{page_id}/acknowledge", {})
        self.assertEqual(acked.status_code, 200, acked.text)
        self.assertEqual(
            acked.json(), {"page_id": page_id, "acknowledged_by": SEAT_BETA})

    def test_non_appeal_page_still_acknowledged_by_addressed_seat(self):
        """Non-appeal pages (`escalation_task`) are unaffected by #2230."""
        t = self._campus((SEAT_ALPHA, SEAT_DESK))
        machine = self._app_conn(t)
        self._roster(t, SEAT_DESK, SEAT_ALPHA)
        self.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (t,))
        card_id = str(self.owner.execute(
            "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'received') "
            "RETURNING card_id", (t,)).fetchone()[0])
        self.owner.execute(
            "UPDATE spine.cards SET created_at = now() - interval '300 minutes' "
            "WHERE tenant_id = %s AND card_id = %s", (t, card_id))
        escalation.sweep_stale(machine, tenant_id=t)
        paging.sweep_pages(machine, tenant_id=t,
                           window_at=AFTER_HOURS, now=FIXED_NOW)
        page_id = str(self.owner.execute(
            "SELECT p.page_id FROM spine.pages p "
            "JOIN spine.escalation_tasks e ON e.tenant_id = p.tenant_id "
            "  AND e.task_id = p.subject_id "
            "WHERE p.tenant_id = %s AND e.card_id = %s",
            (t, card_id)).fetchone()[0])

        self.assertTrue(paging.page_addressed_to(
            machine, tenant_id=t, page_id=page_id, seat=SEAT_ALPHA))
        acked = self._as(t, SEAT_ALPHA, "POST",
                         f"/api/console/pages/{page_id}/acknowledge", {})
        self.assertEqual(acked.status_code, 200, acked.text)
        self.assertEqual(
            acked.json(), {"page_id": page_id, "acknowledged_by": SEAT_ALPHA})

    def test_w63_non_appeal_elevated_escalation_page_returns_flat_404(self):
        """Pre-push Attacker [P1-3] (live PG18): a W6-3 implicated operator on an
        elevated non-appeal (`escalation_task`) page receives byte-identical flat
        HTTP 404 (`_FLAT_MISS_PAGE`) whether addressed or unaddressed, and direct
        `acknowledge_page` raises `AppealPageSeatImplicatedError`."""
        for addressed in (True, False):
            with self.subTest(addressed=addressed):
                t = self._campus((SEAT_ALPHA, SEAT_BETA, SEAT_DESK))
                machine = self._app_conn(t)
                primary = SEAT_ALPHA if addressed else SEAT_BETA
                self._roster(t, SEAT_DESK, primary)

                with self._at(t):
                    self.client.cookies.clear()
                    rep = self.client.post("/api/reports", json={
                        "reporter_ref": f"nonapp-{addressed}@example.edu",
                        "content_text": f"Fictional elevated non-appeal {addressed}."})
                    self.assertEqual(rep.status_code, 200, rep.text)
                    card_id = rep.json()["card_id"]
                self.owner.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (t,))
                self.owner.execute(
                    "UPDATE spine.cards SET created_at = now() - interval '300 minutes', "
                    "implicated_refs = %s WHERE tenant_id = %s AND card_id = %s",
                    ([SEAT_ALPHA], t, card_id))
                self.owner.execute(
                    "UPDATE spine.reports SET shield_level = 'elevated' "
                    "WHERE tenant_id = %s AND card_id = %s", (t, card_id))

                escalation.sweep_stale(machine, tenant_id=t)
                paging.sweep_pages(machine, tenant_id=t,
                                   window_at=AFTER_HOURS, now=FIXED_NOW)
                page_id = str(self.owner.execute(
                    "SELECT p.page_id FROM spine.pages p "
                    "JOIN spine.escalation_tasks e ON e.tenant_id = p.tenant_id "
                    "  AND e.task_id = p.subject_id "
                    "WHERE p.tenant_id = %s AND e.card_id = %s",
                    (t, card_id)).fetchone()[0])

                self.assertTrue(paging.page_implicates_seat(
                    machine, tenant_id=t, page_id=page_id, seat=SEAT_ALPHA))
                self.assertFalse(paging.page_addressed_to(
                    machine, tenant_id=t, page_id=page_id, seat=SEAT_ALPHA))

                miss = self._as(t, SEAT_ALPHA, "POST",
                                f"/api/console/pages/{uuid.uuid4()}/acknowledge", {})
                r = self._as(t, SEAT_ALPHA, "POST",
                             f"/api/console/pages/{page_id}/acknowledge", {})
                self.assertEqual((r.status_code, r.content), (404, miss.content))
                self.assertEqual(r.json()["detail"], console_api._FLAT_MISS_PAGE)
                with self.assertRaises(paging.AppealPageSeatImplicatedError):
                    paging.acknowledge_page(
                        machine, tenant_id=t, page_id=page_id,
                        actor_ref=SEAT_ALPHA)
                self.assertEqual(
                    self.owner.execute(
                        "SELECT acked_at FROM spine.pages "
                        "WHERE tenant_id = %s AND page_id = %s",
                        (t, page_id)).fetchone(),
                    (None,))

    def test_w63_non_cf_ignorable_asymmetric_17_deep_braces_and_bidirectional_actor_ref(self):
        """Side-Kick R2 [P0]/[P1] (live PG18):
          1. All 8 non-Cf ignorable/control chars canonicalize to '' (corrupted
             implicated_refs fail closed).
          2. Obfuscated handles & UUIDs (CGJ, Braille Blank, asymmetric '{',
             17-deep braces, embedded NBSP) all match canonical operator ref.
          3. Bidirectional operator join blocks uppercase/padded/ZWSP/UUID
             actor_ref variants on direct acknowledge_page()."""
        canon_expr = paging._canonical_operator_ref_sql("%(raw)s")
        for label, ch in (
            ("braille_blank", "\u2800"),
            ("hangul_filler", "\u3164"),
            ("halfwidth_hangul_filler", "\uFFA0"),
            ("cgj", "\u034F"),
            ("vs16", "\uFE0F"),
            ("esc", "\x1b"),
            ("del", "\x7f"),
            ("hieroglyph_blank", "\U00013441"),
        ):
            with self.subTest(corrupted=label):
                got = self.owner.execute(
                    f"SELECT {canon_expr}", {"raw": ch}
                ).fetchone()[0]
                self.assertEqual(got, "", f"{label} did not canonicalize to '': {got!r}")

        t = self._campus((SEAT_ALPHA, SEAT_DESK))
        machine = self._app_conn(t)
        self._roster(t, SEAT_DESK, SEAT_ALPHA)
        op_id = str(self.owner.execute(
            "SELECT operator_id FROM spine.operators "
            "WHERE tenant_id = %s AND handle = %s",
            (t, SEAT_ALPHA)).fetchone()[0])

        obfuscated = (
            ("cgj_suffix", f"{SEAT_ALPHA}\u034f", SEAT_ALPHA),
            ("embedded_nbsp", f"seat\u00a0-alpha", SEAT_ALPHA),
            ("braille_uuid", f"\u2800{op_id}", op_id),
            ("asymmetric_brace_uuid", "{" + op_id, op_id),
            ("depth_17_braces_uuid", "{" * 17 + op_id + "}" * 17, op_id),
        )
        for label, raw, expected in obfuscated:
            with self.subTest(obfuscated=label):
                got = self.owner.execute(
                    f"SELECT {canon_expr}", {"raw": raw}
                ).fetchone()[0]
                self.assertEqual(got, expected, f"{label}: got {got!r}")

        # Live bidirectional join witness: card implicates op_id UUID, caller
        # passes uppercase/padded/ZWSP handle (or card implicates handle, caller
        # passes UUID) on direct acknowledge_page() -> AppealPageSeatImplicatedError!
        for mode, implicated_val, actor_variants in (
            ("implicated_uuid_vs_dirty_handle", op_id,
             (SEAT_ALPHA.upper(), f"  {SEAT_ALPHA}  ", f"{SEAT_ALPHA}\u200b")),
            ("implicated_handle_vs_uuid_actor", SEAT_ALPHA,
             (op_id, op_id.upper(), "{" + op_id + "}")),
        ):
            with self.subTest(bidir=mode):
                t2 = self._campus((SEAT_ALPHA, SEAT_DESK))
                m2 = self._app_conn(t2)
                self._roster(t2, SEAT_DESK, SEAT_ALPHA)
                op_id2 = str(self.owner.execute(
                    "SELECT operator_id FROM spine.operators "
                    "WHERE tenant_id = %s AND handle = %s",
                    (t2, SEAT_ALPHA)).fetchone()[0])
                imp_ref = op_id2 if implicated_val == op_id else implicated_val
                _mine, contest = self._report_and_contest(
                    t2, f"2230-bidir-{mode}", elevated_implicated=(imp_ref,))
                page_id, _cref, _wire = self._expire_and_page(t2, m2, contest["appeal_id"])
                for raw_actor in actor_variants:
                    actor = raw_actor.replace(op_id, op_id2).replace(op_id.upper(), op_id2.upper())
                    with self.assertRaises(paging.AppealPageSeatImplicatedError):
                        paging.acknowledge_page(
                            m2, tenant_id=t2, page_id=page_id, actor_ref=actor)

    def test_w63_pre_routing_o_sh_exact_shield_match_and_empty_canon_seat_fail_closed(self):
        """Side-Kick R3 [P0] (live PG18): `o_sh` MUST use exact handle matching
        (never casefold/UUID) so a distinct 0092 case-colliding non-shield
        operator (`'Shield-Officer'`) cannot inherit `'shield-officer'`'s
        pre-routing exemption, dirty shield handles fail closed on direct
        `acknowledge_page`, empty-after-canonicalization `actor_ref` fails
        closed on post-routing elevated cards, and genuine exact active
        `'shield-officer'` keeps pre-routing visibility unless implicated or
        corrupted."""
        shield_exact = "shield-officer"
        shield_collide = "Shield-Officer"

        # (1) Pre-routing elevated appeal with implicated_refs = '{}' and NULL
        for label, refs_val in (("empty_array", []), ("null_refs", None)):
            with self.subTest(pre_routing=label):
                t = self._campus(
                    (shield_exact, shield_collide),
                    shield_seats=(shield_exact,),
                )
                machine = self._app_conn(t)
                self._roster(t, shield_collide, shield_collide)
                mine, contest = self._report_and_contest(t, f"2230-r4-{label}")
                card_id = mine["card_id"]
                aid = contest["appeal_id"]
                self.owner.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (t,))
                self.owner.execute(
                    "UPDATE spine.reports SET shield_level = 'elevated' "
                    "WHERE tenant_id = %s AND card_id = %s", (t, card_id))
                self.owner.execute(
                    "UPDATE spine.cards SET implicated_refs = %s "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (refs_val, t, card_id))

                page_id, _cref, wire = self._expire_and_page(t, machine, aid)
                self.assertEqual(
                    wire.sent, [],
                    f"case-colliding non-shield seat texted on pre-routing {label}: {wire.sent}",
                )
                self.assertEqual(
                    self.owner.execute(
                        "SELECT phase FROM spine.page_deliveries "
                        "WHERE tenant_id = %s AND page_id = %s",
                        (t, page_id)).fetchall(),
                    [("manual_required",)],
                )
                self.assertTrue(paging.page_implicates_seat(
                    machine, tenant_id=t, page_id=page_id, seat=shield_collide))
                self.assertFalse(paging.page_addressed_to(
                    machine, tenant_id=t, page_id=page_id, seat=shield_collide))

                miss = self._as(
                    t, shield_collide, "POST",
                    f"/api/console/pages/{uuid.uuid4()}/acknowledge", {})
                r = self._as(
                    t, shield_collide, "POST",
                    f"/api/console/pages/{page_id}/acknowledge", {})
                self.assertEqual((r.status_code, r.content), (404, miss.content))
                self.assertEqual(r.json()["detail"], console_api._FLAT_MISS_PAGE)
                self.assertEqual(
                    self.owner.execute(
                        "SELECT acked_at FROM spine.pages "
                        "WHERE tenant_id = %s AND page_id = %s",
                        (t, page_id)).fetchone(),
                    (None,))

                # Dirty shield handles fail closed on direct acknowledge_page (3/3)
                for dirty_shield in (
                    "SHIELD-OFFICER",
                    "shield\u200b-officer",
                    "  shield-officer  ",
                ):
                    with self.assertRaises(paging.AppealPageSeatImplicatedError):
                        paging.acknowledge_page(
                            machine, tenant_id=t, page_id=page_id,
                            actor_ref=dirty_shield)

        # (2) Post-routing elevated non-appeal page: empty-after-canonicalization
        # actor_ref fails closed via cs_imp.canon_seat = ''
        t_post = self._campus((SEAT_ALPHA, SEAT_DESK))
        m_post = self._app_conn(t_post)
        self._roster(t_post, SEAT_DESK, SEAT_DESK)
        with self._at(t_post):
            self.client.cookies.clear()
            rep = self.client.post("/api/reports", json={
                "reporter_ref": "r4-empty-canon@example.edu",
                "content_text": "Fictional R4 post-routing elevated report."})
            self.assertEqual(rep.status_code, 200, rep.text)
            post_card = rep.json()["card_id"]
        self.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (t_post,))
        self.owner.execute(
            "UPDATE spine.cards SET created_at = now() - interval '300 minutes', "
            "implicated_refs = %s WHERE tenant_id = %s AND card_id = %s",
            ([SEAT_ALPHA], t_post, post_card))
        self.owner.execute(
            "UPDATE spine.reports SET shield_level = 'elevated' "
            "WHERE tenant_id = %s AND card_id = %s", (t_post, post_card))
        escalation.sweep_stale(m_post, tenant_id=t_post)
        paging.sweep_pages(m_post, tenant_id=t_post,
                           window_at=AFTER_HOURS, now=FIXED_NOW)
        post_page = str(self.owner.execute(
            "SELECT p.page_id FROM spine.pages p "
            "JOIN spine.escalation_tasks e ON e.tenant_id = p.tenant_id "
            "  AND e.task_id = p.subject_id "
            "WHERE p.tenant_id = %s AND e.card_id = %s",
            (t_post, post_card)).fetchone()[0])
        for empty_canon_actor in ("\u034f", "\ufe0f", "\U00013441"):
            with self.subTest(empty_canon_actor=repr(empty_canon_actor)):
                with self.assertRaises(paging.AppealPageSeatImplicatedError):
                    paging.acknowledge_page(
                        m_post, tenant_id=t_post, page_id=post_page,
                        actor_ref=empty_canon_actor)

        # (3) Genuine exact active 'shield-officer' gets page_implicates_seat == False
        # on pre-routing elevated non-appeal card, while 'Shield-Officer' gets True;
        # and 'shield-officer' flips to True once implicated or corrupted.
        t_sh = self._campus(
            (shield_exact, shield_collide),
            shield_seats=(shield_exact,),
        )
        m_sh = self._app_conn(t_sh)
        self._roster(t_sh, shield_collide, shield_collide)
        with self._at(t_sh):
            self.client.cookies.clear()
            rep_sh = self.client.post("/api/reports", json={
                "reporter_ref": "r4-pre-shield@example.edu",
                "content_text": "Fictional R4 pre-routing shield check."})
            self.assertEqual(rep_sh.status_code, 200, rep_sh.text)
            sh_card = rep_sh.json()["card_id"]
        self.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (t_sh,))
        self.owner.execute(
            "UPDATE spine.cards SET created_at = now() - interval '300 minutes' "
            "WHERE tenant_id = %s AND card_id = %s", (t_sh, sh_card))
        self.owner.execute(
            "UPDATE spine.reports SET shield_level = 'elevated' "
            "WHERE tenant_id = %s AND card_id = %s", (t_sh, sh_card))
        escalation.sweep_stale(m_sh, tenant_id=t_sh)
        paging.sweep_pages(m_sh, tenant_id=t_sh,
                           window_at=AFTER_HOURS, now=FIXED_NOW)
        sh_page = str(self.owner.execute(
            "SELECT p.page_id FROM spine.pages p "
            "JOIN spine.escalation_tasks e ON e.tenant_id = p.tenant_id "
            "  AND e.task_id = p.subject_id "
            "WHERE p.tenant_id = %s AND e.card_id = %s",
            (t_sh, sh_card)).fetchone()[0])

        self.assertFalse(paging.page_implicates_seat(
            m_sh, tenant_id=t_sh, page_id=sh_page, seat=shield_exact))
        self.assertTrue(paging.page_implicates_seat(
            m_sh, tenant_id=t_sh, page_id=sh_page, seat=shield_collide))

        # Implicating exact 'shield-officer' flips page_implicates_seat to True
        self.owner.execute(
            "UPDATE spine.cards SET implicated_refs = %s "
            "WHERE tenant_id = %s AND card_id = %s",
            ([shield_exact], t_sh, sh_card))
        self.assertTrue(paging.page_implicates_seat(
            m_sh, tenant_id=t_sh, page_id=sh_page, seat=shield_exact))

        # Corrupted implicated_refs on a fresh pre-routing card also fails closed for 'shield-officer'
        with self._at(t_sh):
            self.client.cookies.clear()
            rep_corrupt = self.client.post("/api/reports", json={
                "reporter_ref": "r4-corrupt-shield@example.edu",
                "content_text": "Fictional R4 corrupted implicated_refs check."})
            self.assertEqual(rep_corrupt.status_code, 200, rep_corrupt.text)
            corrupt_card = rep_corrupt.json()["card_id"]
        self.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (t_sh,))
        self.owner.execute(
            "UPDATE spine.cards SET created_at = now() - interval '300 minutes', "
            "implicated_refs = %s WHERE tenant_id = %s AND card_id = %s",
            (["\u2800"], t_sh, corrupt_card))
        self.owner.execute(
            "UPDATE spine.reports SET shield_level = 'elevated' "
            "WHERE tenant_id = %s AND card_id = %s", (t_sh, corrupt_card))
        escalation.sweep_stale(m_sh, tenant_id=t_sh)
        paging.sweep_pages(m_sh, tenant_id=t_sh,
                           window_at=AFTER_HOURS, now=FIXED_NOW)
        corrupt_page = str(self.owner.execute(
            "SELECT p.page_id FROM spine.pages p "
            "JOIN spine.escalation_tasks e ON e.tenant_id = p.tenant_id "
            "  AND e.task_id = p.subject_id "
            "WHERE p.tenant_id = %s AND e.card_id = %s",
            (t_sh, corrupt_card)).fetchone()[0])
        self.assertTrue(paging.page_implicates_seat(
            m_sh, tenant_id=t_sh, page_id=corrupt_page, seat=shield_exact))


if __name__ == "__main__":
    unittest.main()
