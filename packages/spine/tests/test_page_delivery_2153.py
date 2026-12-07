"""Issue #2153 witnesses — Floor-2 [P0] manual-fallback seat guards &
`_escalate_one` staging-quarantine exclusion.

Two cross-seam defects on Journeys A & B, plus Attacker round-1 cures:
  1. Contested (#730), shield (#730), W6-3 implicated (0038), and inactive
     seats were able to POST `/api/console/pages/{page_id}/manual-fallback`
     (and call `page_delivery.record_manual_fallback` directly), consuming
     the one-shot `page_manual_fallback_once` unique constraint (0136:248)
     and 409-locking legitimate seats campus-wide.
     - [P0-1]: W6-3 `implicated_refs` canonicalization across all 29 Python
       `str.isspace()` code points, ASCII controls, invisible/zero-width marks,
       lowercasing, and UUID variants (`{...}`, `urn:`, `uuid:`, dashless),
       matched against BOTH `operator.handle` AND `operator.operator_id`.
     - [P0-2]: Global lock order `cards (ORDER BY card_id FOR SHARE) ->
       operators (FOR SHARE) -> appeals (FOR SHARE) -> pages (FOR UPDATE) ->
       page_deliveries (FOR UPDATE)`, preventing AB-BA deadlock with
       `triage/handoff.py::_page_stale` (`cards FOR UPDATE -> pages UPDATE`).
     - [P1]: `#730` read/write parity on `GET /api/console/pages/manual-required`
       so contested holders and shield seats do not see `appeal_unanswered`.
     - [P2-2]: Check BOTH `p.card_id` and `a.card_id` (`IN (p.card_id, a.card_id)`).
  2. `page_delivery._escalate_one` counted every `page.stale_escalated` row
     in `spine.event_staging` without excluding rows quarantined in
     `spine.staging_quarantine`, permanently wedging escalation in
     `stale_seal_not_single` because 0131 forbids deleting staged rows.
     - [P2-1]: Canonicalize `q.staging_row->>'staging_id'` without bare
       `::uuid` casts (safe on NULL/non-UUID rows, matches uppercase/whitespace/
       `{urn:uuid:...}` spellings).

Contains both zero-DB contract tests (runnable without PostgreSQL) and live
PG18 end-to-end tests under the restricted `spine_app` role (FORCE RLS).
Fictional data only (`example.edu`, `555-01xx`, fictional campus seats).
"""
from __future__ import annotations

import contextlib
import json
import os
import pathlib
import re
import sys
import threading
import time
import unicodedata
import unittest
import uuid
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine import page_delivery  # noqa: E402
from packages.spine.api import app as api_app  # noqa: E402
from packages.spine.api import oncall_roster, session  # noqa: E402
from packages.spine.api.console_api import _FLAT_MISS_PAGE  # noqa: E402
from packages.spine.escalation import sweep_stale  # noqa: E402
from packages.spine.paging import sweep_pages  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

TENANT = db_util.TENANT
PW = "meridian-sandbox"
DEAN = "dean-rivera"
OPS = "ops-lead"
OKAFOR = "r-okafor"
SHIELD_OFFICER = "shield-officer"
SHIELD_BACKUP = "shield-backup"
REVOKED = "fictional-revoked-2153"
RACE_SEAT = "fictional-race-2153"
EP_PRIMARY = "+12015550173"
EP_BACKUP = "+12015550174"
AFTER_HOURS = lambda now: "after_hours"  # noqa: E731
BOUND = 30


def _implicated_variants(handle: str, operator_id: str) -> tuple[tuple[str, str], ...]:
    """All seven canonicalization variants pinned by Attacker [P0-1]."""
    return (
        ("upper_handle", handle.upper()),
        ("padded_handle", f" {handle} "),
        ("ascii_ctrl_handle", f"\x1f{handle}\x1f"),
        ("zwsp_handle", f"\u200b{handle}"),
        ("operator_id", operator_id),
        ("urn_uuid_operator_id", f"urn:uuid:{operator_id}"),
        ("braced_urn_uuid_operator_id", f"{{urn:uuid:{operator_id}}}"),
    )


def _to_fullwidth(text: str) -> str:
    """Convert printable ASCII (0x21..0x7E) to fullwidth Unicode (FF01..FF5E)."""
    return "".join(
        chr(ord(ch) + 0xFEE0) if 0x21 <= ord(ch) <= 0x7E else ch
        for ch in text
    )


def _sidekick_r1_variants(handle: str,
                          operator_id: str) -> tuple[tuple[str, str], ...]:
    """All 10 live PG18 bypass variants from Side-Kick Round 1 BLOCK on #2225:
    6 Cf probes [P0-1], 3 fullwidth NFKC probes [P1-2], and nested urn:urn:uuid
    wrapper [P2-4]."""
    half = len(handle) // 2
    uid_half = len(operator_id) // 2
    return (
        ("inner_zwsp_handle", f"{handle[:half]}\u200b{handle[half:]}"),
        ("edge_rlo_handle", f"\u202e{handle}"),
        ("edge_shy_handle", f"\u00ad{handle}"),
        ("edge_lri_pdi_handle", f"\u2066{handle}\u2069"),
        ("inner_zwsp_uuid",
         f"{operator_id[:uid_half]}\u200b{operator_id[uid_half:]}"),
        ("edge_rlo_uuid", f"\u202e{operator_id}"),
        ("fullwidth_handle", _to_fullwidth(handle)),
        ("fullwidth_uuid", _to_fullwidth(operator_id)),
        ("fullwidth_urn_uuid", _to_fullwidth(f"urn:uuid:{operator_id}")),
        ("nested_urn_urn_uuid", f"urn:urn:uuid:{operator_id}"),
        ("nested_braced_urn_urn_uuid", f"{{{{urn:urn:uuid:{{{operator_id}}}}}}}"),
    )


class _FakeWire:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


class _RecordingCursor:
    """Minimal deterministic cursor that records every executed SQL statement
    and returns scripted rows based on SQL predicates."""

    def __init__(self, handler):
        self._handler = handler
        self.executed: list[tuple[str, object]] = []
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        self.executed.append((sql, params))
        res = self._handler(sql, params)
        self._rows = list(res) if res is not None else []

    def fetchone(self):
        return self._rows.pop(0) if self._rows else None

    def fetchall(self):
        rows = list(self._rows)
        self._rows.clear()
        return rows


class _RecordingConn:
    """Minimal autocommit-shaped fake connection for zero-DB contract tests."""

    def __init__(self, handler):
        self.cur = _RecordingCursor(handler)
        self.closed = False
        self.autocommit = True

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    @contextlib.contextmanager
    def transaction(self):
        yield

    def cursor(self):
        return self.cur


class TestManualFallbackAndQuarantineZeroDB(unittest.TestCase):
    """Zero-DB contract witnesses driving the real FastAPI routes and
    `page_delivery` functions without Docker."""

    OPERATOR_ID = "00000000-0000-4000-8000-000000002153"
    PAGE_ID = "00000000-0000-4000-8000-000000002154"
    APPEAL_ID = "00000000-0000-4000-8000-000000002155"
    CARD_ID = "00000000-0000-4000-8000-000000002156"
    APPEAL_CARD_ID = "00000000-0000-4000-8000-000000002158"
    ACTION_ID = "00000000-0000-4000-8000-000000002157"

    def _client_for(self, handle: str,
                    operator_id: str | None = None) -> TestClient:
        op_id = operator_id or self.OPERATOR_ID
        directory = MagicMock()
        cur = directory.cursor.return_value.__enter__.return_value
        cur.fetchone.side_effect = lambda: (
            (op_id, handle, f"Seat {handle}", "Fictional Campus")
            if cur.execute.call_args.args[0].startswith("SELECT o.operator_id")
            else None
            if "operator_session_ends" in cur.execute.call_args.args[0]
            else (TENANT,))
        self.enterContext(
            patch.dict(os.environ, {
                "SPINE_TENANT_ID": TENANT,
                "SPINE_DATABASE_URL": "fictional-db",
                "SPINE_SESSION_SECRET": "fictional-test-secret-2153",
            }))
        scoped = self.enterContext(patch.object(session, "_conn"))
        scoped.return_value.__enter__.return_value = directory
        client = self.enterContext(
            TestClient(api_app.app, raise_server_exceptions=False))
        client.cookies.set(
            session.SESSION_COOKIE,
            session.mint_token(op_id, TENANT))
        return client

    def _make_handler(self, *, handle=OKAFOR, operator_id=None,
                      card_rows=None, active=True, appeal_eligible=True,
                      subject_kind="appeal_unanswered",
                      phase="manual_required",
                      a_card_id=None):
        op_id = operator_id or self.OPERATOR_ID
        if card_rows is None:
            card_rows = [(self.CARD_ID, None, False)]
        appeal_card = self.CARD_ID if a_card_id is None else a_card_id

        def handler(sql, params):
            if "spine.current_tenant()" in sql:
                return [(TENANT,)]
            if sql.startswith("SELECT 1 FROM spine.pages"):
                return [(1,)]
            if "SELECT p.subject_kind, p.subject_id" in sql:
                return [(subject_kind, self.APPEAL_ID, self.CARD_ID,
                         appeal_card)]
            if "FROM spine.cards c" in sql and "FOR SHARE" in sql:
                return list(card_rows)
            if "FROM spine.appeals a" in sql and "FOR SHARE" in sql:
                return [(appeal_eligible,)]
            if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                return [(
                    page_delivery._canonical_ref(op_id),
                    page_delivery._canonical_ref(handle),
                    handle,
                    active,
                    page_delivery._canonical_ref(params["actor_ref"])
                    if isinstance(params, dict) and "actor_ref" in params
                    else page_delivery._canonical_ref(handle),
                )]
            if "SELECT acked_at, stale_sealed_at FROM spine.pages" in sql:
                return [(None, datetime(2026, 12, 1, tzinfo=timezone.utc))]
            if "FROM spine.page_deliveries" in sql and "FOR UPDATE" in sql:
                return [(phase, True, self.CARD_ID, False)]
            if "INSERT INTO spine.page_manual_fallbacks" in sql:
                return [(self.ACTION_ID,)]
            if "INSERT INTO spine.event_staging" in sql:
                return []
            raise AssertionError(f"unexpected SQL in zero-DB fixture: {sql}")
        return handler

    @staticmethod
    def _writes(conn: _RecordingConn) -> list[str]:
        return [sql for sql, _ in conn.cur.executed
                if sql.lstrip().startswith(("INSERT", "UPDATE"))]

    def test_canonical_ref_handles_all_29_isspace_controls_zwsp_and_uuids(self):
        all_ws = [chr(i) for i in range(0x110000) if chr(i).isspace()]
        self.assertEqual(len(all_ws), 29)
        for ch in all_ws:
            self.assertEqual(
                page_delivery._canonical_ref(f"{ch}DEAN-RIVERA{ch}"),
                "dean-rivera", f"failed on U+{ord(ch):04X}")
        for ch in ("\x01", "\x1c", "\x1f", "\x7f",
                   "\u200b", "\u200c", "\u200d", "\u200e", "\u200f",
                   "\u2060", "\ufeff"):
            self.assertEqual(
                page_delivery._canonical_ref(f"{ch}Dean-Rivera{ch}"),
                "dean-rivera", f"failed on U+{ord(ch):04X}")
        raw_id = self.OPERATOR_ID
        for spelling in (
                raw_id,
                raw_id.upper(),
                raw_id.replace("-", "").upper(),
                f"urn:uuid:{raw_id.upper()}",
                f"{{urn:uuid:{raw_id.upper()}}}",
                f"{{{raw_id}}}",
                f"\u200b {{ urn:uuid:{raw_id} }} \x1f"):
            self.assertEqual(page_delivery._canonical_ref(spelling), raw_id,
                             spelling)
        self.assertEqual(page_delivery._canonical_ref("not-a-uuid"),
                         "not-a-uuid")
        self.assertIsNone(page_delivery._canonical_ref(None))

    def test_canonical_ref_strips_all_170_cf_globally_nfkc_casefold_and_nested_urn(self):  # noqa: E501
        # [P0-1]: Exact 170/170 Unicode 16.0 Cf coverage in BOTH Python and
        # SQL regex `_CF_POSIX_RE`, stripped globally (edges AND interior)
        # BEFORE NFKC so `e\u200b\u0301` composes cleanly to `\u00e9`.
        cf_points = [
            cp for cp in range(0x110000)
            if unicodedata.category(chr(cp)) == "Cf"
        ]
        self.assertEqual(len(cf_points), 170)
        cf_re = re.compile(page_delivery._CF_POSIX_RE)
        matched = [cp for cp in range(0x110000) if cf_re.match(chr(cp))]
        self.assertEqual(matched, cf_points)
        for cp in cf_points:
            ch = chr(cp)
            self.assertEqual(
                page_delivery._canonical_ref(f"{ch}dean-{ch}rivera{ch}"),
                "dean-rivera", f"Cf U+{cp:04X} not stripped globally")
        self.assertEqual(
            page_delivery._canonical_ref("e\u200b\u0301"), "\u00e9")

        # [P1-2]: NFKC fullwidth ASCII handle, UUID, and urn:uuid:.
        self.assertEqual(
            page_delivery._canonical_ref(_to_fullwidth(DEAN)), DEAN)
        self.assertEqual(
            page_delivery._canonical_ref(_to_fullwidth(self.OPERATOR_ID)),
            self.OPERATOR_ID)
        self.assertEqual(
            page_delivery._canonical_ref(
                _to_fullwidth(f"urn:uuid:{self.OPERATOR_ID}")),
            self.OPERATOR_ID)

        # [P1-3]: Unicode 16.0 casefold parity (`AΣ == aσ == aς`,
        # `İ-seat == i\u0307-seat != i-seat`, `ß-seat == ss-seat`).
        self.assertEqual(
            page_delivery._canonical_ref("A\u03a3"),
            page_delivery._canonical_ref("a\u03c3"))
        self.assertEqual(
            page_delivery._canonical_ref("a\u03c2"),
            page_delivery._canonical_ref("a\u03c3"))
        self.assertEqual(
            page_delivery._canonical_ref("\u0130-seat"), "i\u0307-seat")
        self.assertNotEqual(
            page_delivery._canonical_ref("\u0130-seat"),
            page_delivery._canonical_ref("i-seat"))
        self.assertEqual(
            page_delivery._canonical_ref("\u00df-seat"),
            page_delivery._canonical_ref("ss-seat"))

        # [P2-4]: Nested UUID wrappers unwrapped to fixed point.
        for nested in (
                f"urn:urn:uuid:{self.OPERATOR_ID}",
                f"urn:uuid:urn:uuid:{self.OPERATOR_ID}",
                f"{{{{urn:urn:uuid:{{{self.OPERATOR_ID}}}}}}}"):
            self.assertEqual(
                page_delivery._canonical_ref(nested), self.OPERATOR_ID, nested)

        # Verify SQL generator uses PG18 Unicode 16.0 primitives cleanly.
        sql = page_delivery._canonical_ref_sql("x.ref")
        for token in (
                "pg_catalog.regexp_replace",
                "%(cf_re)s",
                "pg_catalog.normalize",
                "'NFKC'",
                "pg_catalog.btrim",
                "pg_catalog.casefold",
                'pg_catalog."pg_unicode_fast"',
                'pg_catalog."default"',
                "OPERATOR(pg_catalog.~)",
                "WITH RECURSIVE"):
            self.assertIn(token, sql)

    def test_route_blocks_all_sidekick_r1_cf_nfkc_and_nested_urn_variants(self):
        for label, ref in _sidekick_r1_variants(DEAN, self.OPERATOR_ID):
            with self.subTest(variant=label):
                client = self._client_for(DEAN, self.OPERATOR_ID)
                fake = _RecordingConn(self._make_handler(
                    handle=DEAN, operator_id=self.OPERATOR_ID,
                    card_rows=[(self.CARD_ID, [ref], True)]))
                with patch.object(oncall_roster, "_conn", return_value=fake):
                    resp = client.post(
                        f"/api/console/pages/{self.PAGE_ID}/manual-fallback",
                        json={"outcome": "attempted"})
                self.assertEqual(resp.status_code, 404, resp.text)
                self.assertEqual(resp.json(), {"detail": _FLAT_MISS_PAGE})
                self.assertEqual(self._writes(fake), [])

        # Confirm POST SQL passes `cf_re` and evaluates `_canonical_ref_sql` on
        # both `spine.cards` (`implicated_refs`) and `spine.operators`.
        client = self._client_for(OKAFOR, self.OPERATOR_ID)
        good = _RecordingConn(self._make_handler(handle=OKAFOR))
        with patch.object(oncall_roster, "_conn", return_value=good):
            resp = client.post(
                f"/api/console/pages/{self.PAGE_ID}/manual-fallback",
                json={"outcome": "attempted"})
        self.assertEqual(resp.status_code, 200, resp.text)
        card_calls = [(s, p) for s, p in good.cur.executed
                      if "FROM spine.cards c" in s and "FOR SHARE" in s]
        self.assertEqual(len(card_calls), 1)
        self.assertIn("pg_catalog.casefold", card_calls[0][0])
        self.assertIn("cf_re", card_calls[0][1])
        op_calls = [(s, p) for s, p in good.cur.executed
                    if "FROM spine.operators o" in s
                    and "ORDER BY o.operator_id FOR SHARE" in s]
        self.assertEqual(len(op_calls), 1)
        self.assertIn("pg_catalog.casefold", op_calls[0][0])
        self.assertIn("cf_re", op_calls[0][1])

    def test_route_maps_w6_3_implicated_all_variants_to_flat_404_never_consumes_slot(self):  # noqa: E501
        for label, ref in _implicated_variants(DEAN, self.OPERATOR_ID):
            with self.subTest(variant=label):
                client = self._client_for(DEAN, self.OPERATOR_ID)
                fake = _RecordingConn(self._make_handler(
                    handle=DEAN, operator_id=self.OPERATOR_ID,
                    card_rows=[(self.CARD_ID, [ref], True)]))
                with patch.object(oncall_roster, "_conn", return_value=fake):
                    resp = client.post(
                        f"/api/console/pages/{self.PAGE_ID}/manual-fallback",
                        json={"outcome": "attempted"})
                self.assertEqual(resp.status_code, 404, resp.text)
                self.assertEqual(resp.json(), {"detail": _FLAT_MISS_PAGE})
                self.assertEqual(self._writes(fake), [])

        # Distinct p.card_id (non-elevated) + a.card_id (elevated implicated)
        # still returns flat 404 ([P2-2]).
        with self.subTest(variant="distinct_appeal_card_elevated"):
            client = self._client_for(DEAN, self.OPERATOR_ID)
            fake = _RecordingConn(self._make_handler(
                handle=DEAN, operator_id=self.OPERATOR_ID,
                a_card_id=self.APPEAL_CARD_ID,
                card_rows=[
                    (self.CARD_ID, None, False),
                    (self.APPEAL_CARD_ID, [f"{{urn:uuid:{self.OPERATOR_ID}}}"],
                     True),
                ]))
            with patch.object(oncall_roster, "_conn", return_value=fake):
                resp = client.post(
                    f"/api/console/pages/{self.PAGE_ID}/manual-fallback",
                    json={"outcome": "attempted"})
            self.assertEqual(resp.status_code, 404, resp.text)
            self.assertEqual(resp.json(), {"detail": _FLAT_MISS_PAGE})
            self.assertEqual(self._writes(fake), [])
            card_params = [
                p for sql, p in fake.cur.executed
                if "FROM spine.cards c" in sql and "FOR SHARE" in sql
            ][0]
            self.assertEqual(
                card_params["card_ids"],
                sorted([self.CARD_ID, self.APPEAL_CARD_ID]))

        # W6-3 flat 404 strictly beats inactive 403.
        with self.subTest(variant="implicated_inactive_still_404"):
            fake = _RecordingConn(self._make_handler(
                handle=DEAN, operator_id=self.OPERATOR_ID, active=False,
                card_rows=[(self.CARD_ID, [f"urn:uuid:{self.OPERATOR_ID}"],
                            True)]))
            with self.assertRaises(page_delivery.ManualFallbackHidden):
                page_delivery.record_manual_fallback(
                    fake, tenant_id=TENANT, page_id=self.PAGE_ID,
                    actor_ref=DEAN, outcome="attempted")
            self.assertEqual(self._writes(fake), [])

    def test_route_maps_contested_shield_inactive_to_403_then_legitimate_succeeds(self):  # noqa: E501
        for label, handle, kwargs in (
                ("contested", OPS, {"handle": OPS, "appeal_eligible": False}),
                ("shield", SHIELD_OFFICER,
                 {"handle": SHIELD_OFFICER, "appeal_eligible": False}),
                ("inactive_race", REVOKED,
                 {"handle": REVOKED, "active": False})):
            with self.subTest(case=label):
                client = self._client_for(handle)
                fake = _RecordingConn(self._make_handler(**kwargs))
                with patch.object(oncall_roster, "_conn", return_value=fake):
                    resp = client.post(
                        f"/api/console/pages/{self.PAGE_ID}/manual-fallback",
                        json={"outcome": "attempted"})
                self.assertEqual(resp.status_code, 403, resp.text)
                self.assertEqual(
                    resp.json(),
                    {"detail": oncall_roster.MANUAL_FALLBACK_SEAT_REFUSED})
                self.assertEqual(self._writes(fake), [])

        # Immediately afterwards, a legitimate seat succeeds and writes once.
        client = self._client_for(OKAFOR)
        good = _RecordingConn(self._make_handler(handle=OKAFOR))
        with patch.object(oncall_roster, "_conn", return_value=good):
            resp = client.post(
                f"/api/console/pages/{self.PAGE_ID}/manual-fallback",
                json={"outcome": "attempted"})
        self.assertEqual(resp.status_code, 200, resp.text)
        self.assertEqual(
            resp.json(),
            {"page_id": self.PAGE_ID, "outcome": "attempted",
             "recorded_by": OKAFOR})
        writes = self._writes(good)
        self.assertEqual(len(writes), 2)
        self.assertIn("INSERT INTO spine.page_manual_fallbacks", writes[0])
        self.assertIn("INSERT INTO spine.event_staging", writes[1])

    def test_record_manual_fallback_global_lock_order_and_no_alias_shadowing(self):  # noqa: E501
        fake = _RecordingConn(self._make_handler(handle=OKAFOR))
        page_delivery.record_manual_fallback(
            fake, tenant_id=TENANT, page_id=self.PAGE_ID,
            actor_ref=OKAFOR, outcome="attempted")
        sqls = [sql for sql, _ in fake.cur.executed]

        def idx(needle):
            for i, s in enumerate(sqls):
                if needle in s:
                    return i
            self.fail(f"expected SQL containing {needle!r}; got:\n"
                      + "\n".join(sqls))

        i_meta = idx("SELECT p.subject_kind, p.subject_id")
        i_card = idx("FROM spine.cards c")
        i_op = idx("FROM spine.operators o")
        i_appeal = idx("FROM spine.appeals a WHERE a.tenant_id")
        i_page = idx("SELECT acked_at, stale_sealed_at FROM spine.pages")
        i_deliv = idx("FOR UPDATE OF d, p")
        i_ins = idx("INSERT INTO spine.page_manual_fallbacks")

        # Global lock order [P0-2]: unlocked meta -> cards -> operators ->
        # appeals -> pages -> page_deliveries -> insert.
        self.assertLess(i_meta, i_card)
        self.assertLess(i_card, i_op)
        self.assertLess(i_op, i_appeal)
        self.assertLess(i_appeal, i_page)
        self.assertLess(i_page, i_deliv)
        self.assertLess(i_deliv, i_ins)

        self.assertNotIn("FOR UPDATE", sqls[i_meta])
        self.assertNotIn("FOR SHARE", sqls[i_meta])
        self.assertIn("ORDER BY c.card_id FOR SHARE", sqls[i_card])
        self.assertIn("shield_level = 'elevated'", sqls[i_card])
        self.assertIn("FOR SHARE", sqls[i_op])
        self.assertIn("o.operator_id::text", sqls[i_op])
        self.assertIn("FOR SHARE", sqls[i_appeal])
        # Outer appeals table uses alias `a` and binds `%(appeal)s::uuid` so
        # it never shadows the inner `ap` alias in `_appeal_seat_eligible_sql`.
        normalized_appeal_sql = " ".join(sqls[i_appeal].split())
        self.assertIn(") FROM spine.appeals a WHERE a.tenant_id",
                      normalized_appeal_sql)
        self.assertNotIn("ap.appeal_id = ap.appeal_id", normalized_appeal_sql)

    def test_manual_required_get_applies_w6_3_canonical_both_cards_and_730_parity(self):  # noqa: E501
        client = self._client_for(DEAN, self.OPERATOR_ID)
        now = datetime(2026, 12, 1, tzinfo=timezone.utc)

        def handler(sql, params):
            if "spine.current_tenant()" in sql:
                return [(TENANT,)]
            if "FROM spine.page_deliveries" in sql:
                return [(self.PAGE_ID, "appeal_unanswered", now, now,
                         "none_configured")]
            raise AssertionError(f"unexpected SQL: {sql}")

        fake = _RecordingConn(handler)
        with patch.object(oncall_roster, "_conn", return_value=fake):
            resp = client.get("/api/console/pages/manual-required")
        self.assertEqual(resp.status_code, 200, resp.text)
        list_sql, list_params = fake.cur.executed[-1]
        # [P0-1]/[P1-2]/[P1-3]: canonicalized unnest(implicated_refs) matched
        # in SQL against BOTH canonicalized handle and operator_id using
        # Unicode 16.0 Cf strip + NFKC + PG18 casefold.
        self.assertIn("unnest(c.implicated_refs)", list_sql)
        self.assertIn("shield_level = 'elevated'", list_sql)
        self.assertIn("pg_catalog.btrim(", list_sql)
        self.assertIn("pg_catalog.normalize(", list_sql)
        self.assertIn("pg_catalog.casefold(", list_sql)
        self.assertIn("pg_catalog.regexp_replace(", list_sql)
        self.assertIsInstance(list_params, dict)
        self.assertEqual(list_params["actor_handle"], DEAN)
        self.assertEqual(list_params["actor_operator_id"], self.OPERATOR_ID)
        self.assertEqual(list_params["cf_re"], page_delivery._CF_POSIX_RE)
        # [P2-2]: checks both p.card_id and a.card_id.
        self.assertIn("c.card_id IN (p.card_id, a.card_id)", list_sql)
        # [P1]: #730 read/write parity on appeal_unanswered.
        self.assertIn("p.subject_kind <> %(appeal_kind)s", list_sql)
        self.assertIn("spine.operator_roles", list_sql)
        self.assertIn("non_contested", list_params)
        self.assertEqual(list_params["actor_handle"], DEAN)

    def test_escalate_one_excludes_canonicalized_staging_quarantine_and_keeps_duplicates(self):  # noqa: E501
        for label, seals_returned, expected in (
                ("single_clean", [("none_configured",)], "manual"),
                ("zero_only_quarantined", [], "stale_seal_not_single"),
                ("true_duplicate", [("none_configured",), ("none_configured",)],
                 "stale_seal_not_single")):
            with self.subTest(case=label):
                def handler(sql, params):
                    if "spine.current_tenant()" in sql:
                        return [(TENANT,)]
                    if "SELECT acked_at, stale_sealed_at FROM spine.pages" in sql:
                        return [(None, datetime(2026, 12, 1, tzinfo=timezone.utc))]
                    if "FROM spine.event_staging" in sql:
                        return list(seals_returned)
                    if "INSERT INTO spine.page_deliveries" in sql:
                        return [(self.PAGE_ID,)]
                    raise AssertionError(f"unexpected SQL: {sql}")

                cur = _RecordingCursor(handler)
                moved = page_delivery._escalate_one(cur, TENANT, self.PAGE_ID)
                self.assertEqual(moved, expected)
                staging_calls = [(sql, params) for sql, params in cur.executed
                                 if "FROM spine.event_staging" in sql]
                self.assertEqual(len(staging_calls), 1)
                staging_sql, staging_params = staging_calls[0]
                self.assertIn("spine.staging_quarantine", staging_sql)
                self.assertIn("q.staging_row->>'staging_id'", staging_sql)
                # [P2-1]: canonicalized without bare ::uuid cast.
                self.assertIn("pg_catalog.btrim(", staging_sql)
                self.assertIn("pg_catalog.casefold(", staging_sql)
                self.assertNotIn("(q.staging_row->>'staging_id')::uuid",
                                 staging_sql)
                self.assertIn("trim_chars", staging_params)
                self.assertIn("cf_re", staging_params)


class TestManualFallbackAndQuarantineLivePG18(unittest.TestCase):
    """Live PG18 end-to-end witnesses under the restricted `spine_app` role
    (NOSUPERUSER NOBYPASSRLS, FORCE RLS bound)."""

    @classmethod
    def setUpClass(cls):
        env = patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret-2153",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.owner.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (TENANT,))
        with cls.owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash, active) VALUES "
                "(%s, %s, 'Fictional Revoked Seat', "
                " crypt(%s, gen_salt('bf')), false), "
                "(%s, %s, 'Fictional Race Seat', "
                " crypt(%s, gen_salt('bf')), true), "
                "(%s, 'i-seat', 'Fictional I Seat', "
                " crypt(%s, gen_salt('bf')), true), "
                "(%s, 'ss-seat', 'Fictional SS Seat', "
                " crypt(%s, gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (TENANT, REVOKED, PW, TENANT, RACE_SEAT, PW,
                 TENANT, PW, TENANT, PW))
            cur.execute(
                "SELECT operator_id::text FROM spine.operators "
                "WHERE tenant_id = %s AND handle = %s",
                (TENANT, DEAN))
            cls.dean_operator_id = cur.fetchone()[0]
        cls.client = TestClient(api_app.app)
        cls.addClassCleanup(cls.client.close)

    @staticmethod
    @contextlib.contextmanager
    def _app_conn(tenant_id: str = TENANT):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            with conn.cursor() as cur:
                cur.execute("SET ROLE spine_app")
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (tenant_id,))
            yield conn
        finally:
            conn.close()

    def _login(self, handle: str) -> None:
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _set_roster(self, primary_ref: str,
                    backup_ref: str | None = None) -> None:
        self._login(DEAN)
        body = {"primary_ref": primary_ref, "primary_endpoint": EP_PRIMARY}
        if backup_ref is not None:
            body["backup_ref"] = backup_ref
            body["backup_endpoint"] = EP_BACKUP
        r = self.client.put("/api/console/oncall/roster", json=body)
        self.assertEqual(r.status_code, 200, r.text)

    def _create_manual_appeal_page(self, tag: str) -> tuple[str, str, str]:
        """Creates a real report closed by `ops-lead` (making `ops-lead`
        contested), opens an anchored contest, runs the appeal clock + page
        lane + page_delivery under a contested primary-only roster so the
        `appeal_unanswered` page lands in `manual_required`.
        Returns (page_id, card_id, appeal_id)."""
        from packages.spine import worker

        self._set_roster(OPS)
        self.client.cookies.clear()
        r = self.client.post("/api/reports", json={
            "reporter_ref": f"{tag}@example.edu",
            "content_text": f"The fictional Loop Hall {tag} lights are out.",
        })
        self.assertEqual(r.status_code, 200, r.text)
        mine = r.json()
        self.assertEqual(mine["disposition"], "admitted", mine)
        card_id = mine["card_id"]
        # Close as ops-lead -> ops-lead is now contested on this card.
        self._login(OPS)
        closed = self.client.post(
            f"/api/console/cards/{card_id}/not-campus",
            json={"reason": f"Fictional closure for {tag}"})
        self.assertEqual(closed.status_code, 200, closed.text)
        # Member contests with her receipt.
        self.client.cookies.clear()
        contest = self.client.post("/api/reports", json={
            "content_text": f"This was wrong; nobody told me ({tag}).",
            "appeal": {"receipt": mine["receipt"]},
        })
        self.assertEqual(contest.status_code, 200, contest.text)
        self.assertEqual(contest.json()["disposition"], "appealed",
                         contest.json())
        aid = contest.json()["appeal_id"]
        # Move the appeal clock past due and beat after hours.
        with self.owner.cursor() as cur:
            cur.execute(
                "UPDATE spine.appeal_clocks "
                "SET started_at = started_at - interval '300 minutes' "
                "WHERE tenant_id = %s AND appeal_id = %s",
                (TENANT, aid))
        out = worker.beat(self.owner, tenant_id=TENANT, adapter=_FakeWire(),
                          window_at=AFTER_HOURS)
        for organ in ("appeal_clock", "page", "page_delivery"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        with self._app_conn() as app_conn, app_conn.cursor() as cur:
            cur.execute(
                "SELECT p.page_id::text, d.phase "
                "FROM spine.pages p "
                "JOIN spine.page_deliveries d "
                "  ON d.tenant_id = p.tenant_id AND d.page_id = p.page_id "
                "WHERE p.tenant_id = %s "
                "  AND p.subject_kind = 'appeal_unanswered' "
                "  AND p.subject_id = %s",
                (TENANT, aid))
            row = cur.fetchone()
        self.assertIsNotNone(row)
        page_id, phase = row
        self.assertEqual(phase, "manual_required")
        return page_id, card_id, aid

    def _fallback_rows(self, page_id: str) -> list[tuple]:
        with self.owner.cursor() as cur:
            cur.execute(
                "SELECT actor_ref, outcome FROM spine.page_manual_fallbacks "
                "WHERE tenant_id = %s AND page_id = %s",
                (TENANT, page_id))
            return cur.fetchall()

    def _fallback_seals(self, page_id: str) -> list[tuple]:
        with self.owner.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.event_staging "
                "WHERE tenant_id = %s "
                "  AND literal = 'page.manual_fallback_recorded' "
                "  AND payload->>'page_id' = %s",
                (TENANT, page_id))
            return cur.fetchall()

    def test_non_elevated_appeal_manual_fallback_and_read_parity_preserve_slot(self):  # noqa: E501
        page_id, _card_id, _aid = self._create_manual_appeal_page("non-elev")

        with patch.object(oncall_roster, "_conn", self._app_conn):
            # [P1]: Contested holder and both shield seats see 0 matching
            # appeal_unanswered pages on GET /manual-required AND get 403 on
            # POST /manual-fallback without writing anything.
            for blocked in (OPS, SHIELD_OFFICER, SHIELD_BACKUP):
                with self.subTest(blocked=blocked):
                    self._login(blocked)
                    listed = self.client.get(
                        "/api/console/pages/manual-required")
                    self.assertEqual(listed.status_code, 200, listed.text)
                    self.assertNotIn(
                        page_id,
                        [p["page_id"] for p in listed.json()["pages"]])
                    r = self.client.post(
                        f"/api/console/pages/{page_id}/manual-fallback",
                        json={"outcome": "attempted"})
                    self.assertEqual(r.status_code, 403, r.text)
                    self.assertEqual(
                        r.json(),
                        {"detail": oncall_roster.MANUAL_FALLBACK_SEAT_REFUSED})

            # Inactive/revoked seat via direct store under spine_app ->
            # ManualFallbackSeatRefused, writes nothing.
            with self._app_conn() as app_conn:
                with self.assertRaises(page_delivery.ManualFallbackSeatRefused):
                    page_delivery.record_manual_fallback(
                        app_conn, tenant_id=TENANT, page_id=page_id,
                        actor_ref=REVOKED, outcome="attempted")

            # Slot is still unconsumed!
            self.assertEqual(self._fallback_rows(page_id), [])
            self.assertEqual(self._fallback_seals(page_id), [])

            # Legitimate active uncontested non-shield seat sees it on GET and
            # succeeds on POST -> 200!
            self._login(OKAFOR)
            listed_ok = self.client.get("/api/console/pages/manual-required")
            self.assertEqual(listed_ok.status_code, 200, listed_ok.text)
            self.assertIn(
                page_id, [p["page_id"] for p in listed_ok.json()["pages"]])
            ok = self.client.post(
                f"/api/console/pages/{page_id}/manual-fallback",
                json={"outcome": "reached", "reached_ref": "desk-oncall"})
            self.assertEqual(ok.status_code, 200, ok.text)
            self.assertEqual(
                ok.json(),
                {"page_id": page_id, "outcome": "reached",
                 "recorded_by": OKAFOR, "reached_ref": "desk-oncall"})
            self.assertEqual(self._fallback_rows(page_id),
                             [(OKAFOR, "reached")])
            self.assertEqual(len(self._fallback_seals(page_id)), 1)

    def test_elevated_appeal_w6_3_all_canonical_variants_flat_404_and_730_parity(self):  # noqa: E501
        page_id, card_id, _aid = self._create_manual_appeal_page("elevated")
        with self.owner.cursor() as cur:
            cur.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT, card_id))

        with patch.object(oncall_roster, "_conn", self._app_conn):
            self._login(DEAN)
            missing = self.client.post(
                f"/api/console/pages/{uuid.uuid4()}/manual-fallback",
                json={"outcome": "attempted"})

            # [P0-1]: Every canonicalized handle & operator_id UUID spelling
            # in `implicated_refs` must hide the page on GET /manual-required
            # and answer byte-identical flat 404 on POST /manual-fallback.
            for label, ref in _implicated_variants(DEAN, self.dean_operator_id):
                with self.subTest(variant=label):
                    with self.owner.cursor() as cur:
                        cur.execute(
                            "UPDATE spine.cards "
                            "SET implicated_refs = ARRAY[%s]::text[] "
                            "WHERE tenant_id = %s AND card_id = %s",
                            (ref, TENANT, card_id))
                    self._login(DEAN)
                    listed = self.client.get(
                        "/api/console/pages/manual-required")
                    self.assertEqual(listed.status_code, 200, listed.text)
                    self.assertNotIn(
                        page_id,
                        [p["page_id"] for p in listed.json()["pages"]])

                    hidden = self.client.post(
                        f"/api/console/pages/{page_id}/manual-fallback",
                        json={"outcome": "attempted"})
                    self.assertEqual(hidden.status_code, 404, hidden.text)
                    self.assertEqual(hidden.json(), {"detail": _FLAT_MISS_PAGE})
                    self.assertEqual(
                        (hidden.status_code, hidden.json()),
                        (missing.status_code, missing.json()))

                    with self._app_conn() as app_conn:
                        with self.assertRaises(
                                page_delivery.ManualFallbackHidden):
                            page_delivery.record_manual_fallback(
                                app_conn, tenant_id=TENANT, page_id=page_id,
                                actor_ref=DEAN, outcome="attempted")

            # Contested non-implicated seat and shield seats: hidden on GET
            # (#730 parity) and 403 on POST.
            for seat in (OPS, SHIELD_OFFICER, SHIELD_BACKUP):
                self._login(seat)
                listed = self.client.get("/api/console/pages/manual-required")
                self.assertEqual(listed.status_code, 200, listed.text)
                self.assertNotIn(
                    page_id, [p["page_id"] for p in listed.json()["pages"]])
                r = self.client.post(
                    f"/api/console/pages/{page_id}/manual-fallback",
                    json={"outcome": "attempted"})
                self.assertEqual(r.status_code, 403, r.text)

            # Inactive seat -> ManualFallbackSeatRefused.
            with self._app_conn() as app_conn:
                with self.assertRaises(page_delivery.ManualFallbackSeatRefused):
                    page_delivery.record_manual_fallback(
                        app_conn, tenant_id=TENANT, page_id=page_id,
                        actor_ref=REVOKED, outcome="attempted")

            # One-shot slot untouched.
            self.assertEqual(self._fallback_rows(page_id), [])

            # Legitimate un-implicated uncontested active seat sees & records.
            self._login(OKAFOR)
            listed_ok = self.client.get("/api/console/pages/manual-required")
            self.assertEqual(listed_ok.status_code, 200, listed_ok.text)
            self.assertIn(
                page_id, [p["page_id"] for p in listed_ok.json()["pages"]])
            ok = self.client.post(
                f"/api/console/pages/{page_id}/manual-fallback",
                json={"outcome": "unreachable"})
            self.assertEqual(ok.status_code, 200, ok.text)
            self.assertEqual(self._fallback_rows(page_id),
                             [(OKAFOR, "unreachable")])

            # Even after recording, W6-3 implicated seat still gets flat 404
            # (never 409, zero existence oracle).
            self._login(DEAN)
            after = self.client.post(
                f"/api/console/pages/{page_id}/manual-fallback",
                json={"outcome": "attempted"})
            self.assertEqual(after.status_code, 404, after.text)
            self.assertEqual(after.json(), {"detail": _FLAT_MISS_PAGE})

    def test_sidekick_r1_cf_nfkc_casefold_parity_and_nested_urn_live_pg18(self):  # noqa: E501
        # 1. Verify PG18 `_canonical_ref_sql` == Python `_canonical_ref` byte
        #    for byte across Cf, NFKC, Unicode 16.0 casefold, and nested UUIDs.
        parity_samples = [
            "A\u03a3",
            "a\u03c3",
            "a\u03c2",
            "\u0130-seat",
            "i\u0307-seat",
            "i-seat",
            "\u00df-seat",
            "ss-seat",
            "e\u200b\u0301",
            *(val for _lbl, val in _sidekick_r1_variants(
                DEAN, self.dean_operator_id)),
        ]
        with self._app_conn() as app_conn, app_conn.cursor() as cur:
            for sample in parity_samples:
                cur.execute(
                    "SELECT " + page_delivery._canonical_ref_sql("%(s)s::text"),
                    {"s": sample, "trim_chars": page_delivery._TRIM_CHARS,
                     "cf_re": page_delivery._CF_POSIX_RE})
                got_sql = cur.fetchone()[0]
                got_py = page_delivery._canonical_ref(sample)
                self.assertEqual(got_sql, got_py, f"divergence on {sample!r}")

        # 2. All 11 Side-Kick Round-1 bypass variants (6 Cf + 3 fullwidth NFKC
        #    + 2 nested urn:urn:uuid) hide on GET /manual-required, return flat
        #    404 on POST /manual-fallback, and leave the slot open for OKAFOR.
        page_id, card_id, _aid = self._create_manual_appeal_page("sk-r1")
        with self.owner.cursor() as cur:
            cur.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT, card_id))
        with patch.object(oncall_roster, "_conn", self._app_conn):
            for label, ref in _sidekick_r1_variants(DEAN, self.dean_operator_id):
                with self.subTest(variant=label):
                    with self.owner.cursor() as cur:
                        cur.execute(
                            "UPDATE spine.cards "
                            "SET implicated_refs = ARRAY[%s]::text[] "
                            "WHERE tenant_id = %s AND card_id = %s",
                            (ref, TENANT, card_id))
                    self._login(DEAN)
                    listed = self.client.get(
                        "/api/console/pages/manual-required")
                    self.assertEqual(listed.status_code, 200, listed.text)
                    self.assertNotIn(
                        page_id,
                        [p["page_id"] for p in listed.json()["pages"]])
                    hidden = self.client.post(
                        f"/api/console/pages/{page_id}/manual-fallback",
                        json={"outcome": "attempted"})
                    self.assertEqual(hidden.status_code, 404, hidden.text)
                    self.assertEqual(hidden.json(), {"detail": _FLAT_MISS_PAGE})
                    self.assertEqual(self._fallback_rows(page_id), [])

            # Legitimate seat still succeeds (200) after all 11 probes!
            self._login(OKAFOR)
            ok = self.client.post(
                f"/api/console/pages/{page_id}/manual-fallback",
                json={"outcome": "attempted"})
            self.assertEqual(ok.status_code, 200, ok.text)
            self.assertEqual(self._fallback_rows(page_id),
                             [(OKAFOR, "attempted")])

        # 3. [P1-3] Live PG18 GET-vs-POST casefold parity:
        #    - `ss-seat` vs `implicated_refs=['ß-seat']`: BOTH GET & POST block!
        #    - `i-seat` vs `implicated_refs=['İ-seat']`: BOTH GET & POST agree
        #      (no split-brain: Unicode 16.0 casefold('İ-seat') == 'i\u0307-seat'
        #      != 'i-seat', so both GET and POST admit `i-seat`).
        page_cf, card_cf, _aid_cf = self._create_manual_appeal_page("sk-cf")
        with self.owner.cursor() as cur:
            cur.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT, card_cf))
            cur.execute(
                "UPDATE spine.cards "
                "SET implicated_refs = ARRAY[%s, %s]::text[] "
                "WHERE tenant_id = %s AND card_id = %s",
                ("\u00df-seat", "\u0130-seat", TENANT, card_cf))
        with patch.object(oncall_roster, "_conn", self._app_conn):
            # ss-seat matches ß-seat under PG18 casefold on BOTH GET & POST.
            self._login("ss-seat")
            ss_get = self.client.get("/api/console/pages/manual-required")
            self.assertEqual(ss_get.status_code, 200, ss_get.text)
            self.assertNotIn(
                page_cf, [p["page_id"] for p in ss_get.json()["pages"]])
            ss_post = self.client.post(
                f"/api/console/pages/{page_cf}/manual-fallback",
                json={"outcome": "attempted"})
            self.assertEqual(ss_post.status_code, 404, ss_post.text)
            self.assertEqual(ss_post.json(), {"detail": _FLAT_MISS_PAGE})

            # i-seat vs İ-seat: GET and POST agree (no split-brain!).
            self._login("i-seat")
            i_get = self.client.get("/api/console/pages/manual-required")
            self.assertEqual(i_get.status_code, 200, i_get.text)
            i_listed = page_cf in [p["page_id"] for p in i_get.json()["pages"]]
            self.assertTrue(i_listed)
            i_post = self.client.post(
                f"/api/console/pages/{page_cf}/manual-fallback",
                json={"outcome": "attempted"})
            self.assertEqual(i_post.status_code, 200, i_post.text)
            self.assertEqual(self._fallback_rows(page_cf),
                             [("i-seat", "attempted")])

    def test_distinct_page_card_and_appeal_card_both_checked_for_w6_3(self):
        # [P2-2]: p.card_id is a non-elevated card while a.card_id IS elevated
        # and implicates DEAN. Both GET /manual-required and POST
        # /manual-fallback must evaluate c.card_id IN (p.card_id, a.card_id).
        page_id, appeal_card_id, _aid = self._create_manual_appeal_page(
            "distinct-card")
        with self.owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) "
                "VALUES (%s, 'received') RETURNING card_id",
                (TENANT,))
            other_card_id = str(cur.fetchone()[0])
            cur.execute(
                "UPDATE spine.pages SET card_id = %s "
                "WHERE tenant_id = %s AND page_id = %s",
                (other_card_id, TENANT, page_id))
            cur.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT, appeal_card_id))
            cur.execute(
                "UPDATE spine.cards SET implicated_refs = ARRAY[%s]::text[] "
                "WHERE tenant_id = %s AND card_id = %s",
                (f"{{urn:uuid:{self.dean_operator_id}}}", TENANT,
                 appeal_card_id))

        with patch.object(oncall_roster, "_conn", self._app_conn):
            self._login(DEAN)
            listed = self.client.get("/api/console/pages/manual-required")
            self.assertEqual(listed.status_code, 200, listed.text)
            self.assertNotIn(
                page_id, [p["page_id"] for p in listed.json()["pages"]])
            hidden = self.client.post(
                f"/api/console/pages/{page_id}/manual-fallback",
                json={"outcome": "attempted"})
            self.assertEqual(hidden.status_code, 404, hidden.text)
            self.assertEqual(hidden.json(), {"detail": _FLAT_MISS_PAGE})
            self.assertEqual(self._fallback_rows(page_id), [])

    def test_concurrent_handoff_cards_to_pages_lock_order_has_zero_deadlock(self):  # noqa: E501
        # [P0-2]: Session 1 mirrors `triage/handoff.py::_page_stale`
        # (locks `spine.cards FOR UPDATE`, then `UPDATE spine.pages`).
        # Thread 2 calls `record_manual_fallback` under `spine_app`.
        # Because `record_manual_fallback` locks `cards FOR SHARE` BEFORE
        # `pages FOR UPDATE`, Thread 2 waits on `spine.cards`, Session 1
        # acquires `spine.pages` without AB-BA deadlock (`40P01`), commits,
        # and Thread 2 succeeds cleanly.
        page_id, card_id, _aid = self._create_manual_appeal_page("no-deadlock")
        handoff_holder = psycopg.connect(db_util.DSN, autocommit=False)
        self.addCleanup(handoff_holder.close)
        handoff_holder.execute("SELECT set_config('app.tenant_id', %s, false)",
                               (TENANT,))
        handoff_holder.commit()
        handoff_holder.execute(
            "SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id = %s "
            "FOR UPDATE", (TENANT, card_id))

        outcome: dict = {}

        def fallback_worker():
            try:
                with self._app_conn() as app_conn:
                    page_delivery.record_manual_fallback(
                        app_conn, tenant_id=TENANT, page_id=page_id,
                        actor_ref=OKAFOR, outcome="attempted")
                outcome["ok"] = True
            except BaseException as exc:  # noqa: BLE001
                outcome["exc"] = exc

        t = threading.Thread(target=fallback_worker, daemon=True)
        t.start()
        waited_on_card = False
        try:
            deadline = time.monotonic() + BOUND
            while not waited_on_card and time.monotonic() < deadline:
                with self.owner.cursor() as cur:
                    cur.execute(
                        "SELECT count(*) FROM pg_stat_activity a "
                        "WHERE a.pid <> %s AND a.pid <> pg_backend_pid() "
                        "  AND a.wait_event_type = 'Lock' "
                        "  AND %s = ANY(pg_blocking_pids(a.pid))",
                        (handoff_holder.info.backend_pid,
                         handoff_holder.info.backend_pid))
                    waited_on_card = cur.fetchone()[0] > 0
                if not waited_on_card:
                    time.sleep(0.02)
            # Now acquire the page lock AFTER the card lock (would trigger
            # 40P01 deadlock if fallback_worker had locked pages first!).
            handoff_holder.execute(
                "UPDATE spine.pages SET stale_sealed_at = stale_sealed_at "
                "WHERE tenant_id = %s AND page_id = %s",
                (TENANT, page_id))
        finally:
            handoff_holder.commit()
            t.join(BOUND)
        self.assertFalse(t.is_alive())
        self.assertTrue(waited_on_card,
                        "record_manual_fallback did not lock spine.cards "
                        "before spine.pages")
        self.assertIsNone(outcome.get("exc"), outcome.get("exc"))
        self.assertTrue(outcome.get("ok"))
        self.assertEqual(self._fallback_rows(page_id), [(OKAFOR, "attempted")])

    def test_concurrent_deactivation_and_contested_race_under_locks(self):
        page_id, _card_id, _aid = self._create_manual_appeal_page("race")

        # (a) Concurrent operator deactivation serializes on operators FOR SHARE
        # so an operator deactivated mid-flight cannot consume the one-shot slot.
        deactivator = psycopg.connect(db_util.DSN, autocommit=False)
        self.addCleanup(deactivator.close)
        deactivator.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (TENANT,))
        deactivator.commit()
        deactivator.execute(
            "UPDATE spine.operators SET active = false "
            "WHERE tenant_id = %s AND handle = %s",
            (TENANT, RACE_SEAT))

        outcome: dict = {}

        def attempt_as_racing_seat():
            try:
                with self._app_conn() as app_conn:
                    page_delivery.record_manual_fallback(
                        app_conn, tenant_id=TENANT, page_id=page_id,
                        actor_ref=RACE_SEAT, outcome="attempted")
                outcome["ok"] = True
            except BaseException as exc:  # noqa: BLE001
                outcome["exc"] = exc

        t = threading.Thread(target=attempt_as_racing_seat, daemon=True)
        t.start()
        waited = False
        try:
            deadline = time.monotonic() + BOUND
            while not waited and time.monotonic() < deadline:
                with self.owner.cursor() as cur:
                    cur.execute(
                        "SELECT count(*) FROM pg_stat_activity a "
                        "WHERE a.pid <> %s AND a.pid <> pg_backend_pid() "
                        "  AND a.wait_event_type = 'Lock' "
                        "  AND %s = ANY(pg_blocking_pids(a.pid))",
                        (deactivator.info.backend_pid,
                         deactivator.info.backend_pid))
                    waited = cur.fetchone()[0] > 0
                if not waited:
                    time.sleep(0.02)
        finally:
            deactivator.commit()
            t.join(BOUND)
        self.assertFalse(t.is_alive())
        self.assertTrue(waited, "record_manual_fallback did not wait on "
                                "spine.operators FOR SHARE")
        self.assertIsInstance(outcome.get("exc"),
                              page_delivery.ManualFallbackSeatRefused)
        self.assertEqual(self._fallback_rows(page_id), [])

        # (b) Concurrent race between contested seat and legitimate seat on the
        # same page: no deadlock, contested refused, legitimate wins the slot.
        barrier = threading.Barrier(2)
        results: dict = {}

        def worker_call(name, handle):
            try:
                barrier.wait(timeout=BOUND)
                with self._app_conn() as app_conn:
                    page_delivery.record_manual_fallback(
                        app_conn, tenant_id=TENANT, page_id=page_id,
                        actor_ref=handle, outcome="attempted")
                results[name] = "ok"
            except BaseException as exc:  # noqa: BLE001
                results[name] = exc

        t1 = threading.Thread(target=worker_call, args=("contested", OPS),
                              daemon=True)
        t2 = threading.Thread(target=worker_call, args=("legit", OKAFOR),
                              daemon=True)
        t1.start()
        t2.start()
        t1.join(BOUND)
        t2.join(BOUND)
        self.assertFalse(t1.is_alive())
        self.assertFalse(t2.is_alive())
        self.assertIsInstance(results["contested"],
                              page_delivery.ManualFallbackSeatRefused)
        self.assertEqual(results["legit"], "ok")
        self.assertEqual(self._fallback_rows(page_id), [(OKAFOR, "attempted")])

    def _new_overdue_breach_page(self) -> tuple[str, str]:
        self._set_roster(OKAFOR)
        with self.owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) "
                "VALUES (%s, 'received') RETURNING card_id",
                (TENANT,))
            card_id = str(cur.fetchone()[0])
            cur.execute(
                "UPDATE spine.cards SET created_at = now() - interval '300 minutes' "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT, card_id))
        sweep_stale(self.owner, tenant_id=TENANT)
        sweep_pages(self.owner, tenant_id=TENANT, window_at=AFTER_HOURS)
        with self.owner.cursor() as cur:
            cur.execute(
                "SELECT p.page_id::text FROM spine.pages p "
                "JOIN spine.escalation_tasks t "
                "  ON t.tenant_id = p.tenant_id AND t.task_id = p.subject_id "
                "WHERE p.tenant_id = %s AND t.tenant_id = %s "
                "  AND t.card_id = %s",
                (TENANT, TENANT, card_id))
            page_id = cur.fetchone()[0]
            cur.execute(
                "UPDATE spine.pages "
                "SET ack_deadline = now() - interval '1 minute' "
                "WHERE tenant_id = %s AND page_id = %s",
                (TENANT, page_id))
        return page_id, card_id

    def test_escalate_one_quarantine_exclusion_canonical_and_true_duplicate_guard(self):  # noqa: E501
        # (a) Mixed event_staging + staging_quarantine: a quarantined poison
        #     `page.stale_escalated` row alongside the 1 valid seal must NOT
        #     permanently wedge `_escalate_one` in `stale_seal_not_single`.
        page_mixed, card_mixed = self._new_overdue_breach_page()
        sweep_pages(self.owner, tenant_id=TENANT, window_at=AFTER_HOURS)
        with self.owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'page.stale_escalated', %s) "
                "RETURNING staging_id::text",
                (TENANT, card_mixed, json.dumps({
                    "page_id": page_mixed, "cascade": "backup",
                    "_actor": {"type": "system_job", "ref": "paging.sweep",
                               "extra": "poison"},
                })))
            poison_id = cur.fetchone()[0]
        fold_out = fold_staging(self.owner, tenant_id=TENANT)
        self.assertGreaterEqual(fold_out["quarantined"], 1)
        with self.owner.cursor() as cur:
            # Also seed a non-UUID/NULL staging_id quarantine row to prove
            # canonicalization never crashes on malformed staging_row JSON.
            cur.execute(
                "INSERT INTO spine.staging_quarantine "
                "(tenant_id, staging_row, reason) VALUES "
                "(%s, %s, 'non-uuid staging_id witness'), "
                "(%s, %s, 'null staging_id witness')",
                (TENANT, json.dumps({"staging_id": "not-a-uuid-at-all"}),
                 TENANT, json.dumps({"literal": "page.stale_escalated"})))
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'page.stale_escalated' "
                "  AND payload->>'page_id' = %s",
                (TENANT, page_mixed))
            self.assertEqual(cur.fetchone()[0], 2)
            cur.execute(
                "SELECT count(*) FROM spine.staging_quarantine "
                "WHERE tenant_id = %s AND staging_row->>'staging_id' = %s",
                (TENANT, poison_id))
            self.assertEqual(cur.fetchone()[0], 1)

        with self._app_conn() as app_conn:
            out = page_delivery.escalate_due(app_conn, tenant_id=TENANT)
        self.assertEqual(out["failed"], {}, out)
        self.assertGreaterEqual(out["manual"], 1, out)
        with self.owner.cursor() as cur:
            cur.execute(
                "SELECT phase, sealed_cascade FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s",
                (TENANT, page_mixed))
            self.assertEqual(cur.fetchall(),
                             [("manual_required", "none_configured")])

        # (a2) [P2-1]: Non-canonical staging_id spelling in staging_quarantine
        #      (`{urn:uuid:<UPPER>}` with whitespace) still excludes the
        #      quarantined row cleanly.
        page_canon, card_canon = self._new_overdue_breach_page()
        sweep_pages(self.owner, tenant_id=TENANT, window_at=AFTER_HOURS)
        with self.owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'page.stale_escalated', %s) "
                "RETURNING staging_id::text",
                (TENANT, card_canon, json.dumps({
                    "page_id": page_canon, "cascade": "backup"})))
            noncanon_poison_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.staging_quarantine "
                "(tenant_id, staging_row, reason) VALUES (%s, %s, %s)",
                (TENANT, json.dumps({
                    "staging_id": f" \u200b{{urn:uuid:{noncanon_poison_id.upper()}}}\x1f ",
                    "literal": "page.stale_escalated",
                }), "canonical staging_id witness"))
        with self._app_conn() as app_conn:
            with app_conn.transaction(), app_conn.cursor() as cur:
                moved_canon = page_delivery._escalate_one(
                    cur, TENANT, page_canon)
        self.assertEqual(moved_canon, "manual")

        # (b) Only a quarantined poison stale seal (0 valid seals): must NOT
        #     trust the quarantined row; refuses as stale_seal_not_single.
        page_only_q, card_only_q = self._new_overdue_breach_page()
        with self.owner.cursor() as cur:
            cur.execute(
                "UPDATE spine.pages SET stale_sealed_at = now() "
                "WHERE tenant_id = %s AND page_id = %s",
                (TENANT, page_only_q))
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'page.stale_escalated', %s)",
                (TENANT, card_only_q, json.dumps({
                    "page_id": page_only_q, "cascade": "none_configured",
                    "_actor": {"type": "system_job", "ref": "paging.sweep",
                               "extra": "poison"},
                })))
        fold_only_q = fold_staging(self.owner, tenant_id=TENANT)
        self.assertGreaterEqual(fold_only_q["quarantined"], 1)
        with self._app_conn() as app_conn:
            with app_conn.transaction(), app_conn.cursor() as cur:
                moved = page_delivery._escalate_one(cur, TENANT, page_only_q)
        self.assertEqual(moved, "stale_seal_not_single")
        with self.owner.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s",
                (TENANT, page_only_q))
            self.assertIsNone(cur.fetchone())

        # (c) True duplicate (2 valid non-quarantined stale seals): must still
        #     refuse as stale_seal_not_single.
        page_dup, card_dup = self._new_overdue_breach_page()
        sweep_pages(self.owner, tenant_id=TENANT, window_at=AFTER_HOURS)
        with self.owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'page.stale_escalated', %s)",
                (TENANT, card_dup, json.dumps({
                    "page_id": page_dup,
                    "cascade": "none_configured",
                    "_actor": {"type": "system_job", "ref": "paging.sweep"},
                })))
        fold_staging(self.owner, tenant_id=TENANT)
        with self._app_conn() as app_conn:
            with app_conn.transaction(), app_conn.cursor() as cur:
                moved = page_delivery._escalate_one(cur, TENANT, page_dup)
        self.assertEqual(moved, "stale_seal_not_single")
        with self.owner.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s",
                (TENANT, page_dup))
            self.assertIsNone(cur.fetchone())


if __name__ == "__main__":
    unittest.main()
