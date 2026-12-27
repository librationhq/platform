"""Issue #2351 — Zero-DB tenancy-guard contract for `_notice_words`, `notice_page`, and `_seal_deflection`.

Zero-database tests (classified `--no-database` by `road/suite.py`; imports no `db_util`)
proving fail-closed tenant verification across all three paths in `packages/spine/api/app.py`:

  1. `_notice_words(conn, tenant_id, delivery_id, notice_state, approved)` calls
     `assert_session_tenant(cur, tenant_id)` at entry, outside every `try:` / `except Exception:`
     block, so an unset, mismatched, or unreadable `app.tenant_id` raises `ValueError` instead of
     reading `spine.tenants` / `_NOTICE_WORDS` or being swallowed into `_Said(withheld="cannot")`.
  2. `_notice_words` guards `row = cur.fetchone(); if row is None:` cleanly so an empty lookup
     never raises `TypeError: cannot unpack non-iterable NoneType object` and never falls into
     the broad `except Exception:` `(read)` arm.
  3. `notice_page(token)` (`GET /n/{token}`) sets `app.tenant_id` without adding an extra
     pre-miss statement on unknown-token misses (preserving `test_W5`'s pinned miss query count),
     while a found delivery still enforces `assert_session_tenant(cur, tenant_id)` in
     `_notice_words` before querying `spine.tenants` or `_NOTICE_WORDS`.
  4. `_seal_deflection(tenant_id, report_id)` (and `POST /api/reports/{report_id}/deflection-rendered`)
     calls `assert_session_tenant(cur, tenant_id)` inside `conn.transaction()` right after
     `set_config('app.tenant_id', ...)` and before locking/querying `spine.reports` / `spine.cards`
     or writing `spine.event_staging`.

Kill table (sabotage -> test that turns red):
  * K1: Move `assert_session_tenant` inside `try:` in `_notice_words`, or remove it ->
        `test_notice_words_raises_on_unset_or_mismatched_session_tenant`,
        `test_notice_words_enforces_tenancy_even_for_non_shown_states`.
  * K2: Remove `if row is None:` guard in `_notice_words` (unpack `cur.fetchone()` directly) ->
        `test_notice_words_guards_none_fetchone_without_type_error`.
  * K3: Add an extra pre-miss statement to `notice_page` or drop `_notice_words`'s tenancy
        check on found deliveries ->
        `test_notice_page_miss_keeps_statement_count_and_hit_guards_via_notice_words`.
  * K4: Remove `assert_session_tenant` in `_seal_deflection` or move it after `FOR UPDATE` ->
        `test_seal_deflection_asserts_session_tenant_inside_tx_before_lock_and_writes`.
  * K5: Stop unwrapping transient `psycopg.Error` in `_seal_deflection` ->
        `test_seal_deflection_preserves_911_on_receipt_contest_and_ask_report_under_db_fault`.
  * K6: Stop catching mid-request `psycopg.Error` (non-`InvalidTextRepresentation`) in `_notice_words` ->
        `test_notice_page_preserves_200_and_911_on_mid_request_query_canceled_in_notice_words`.

Fictional data only: synthetic campus UUIDs and fictional test fixtures.
"""
from __future__ import annotations

import contextlib
from datetime import datetime, timedelta, timezone
import os
import pathlib
import sys
import unittest
import uuid
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import ask_door, receipt_door  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-000000000001"
TENANT_B = "00000000-0000-4000-8000-000000000002"
TENANT_A_MIXED = "0000ABCD-0000-4000-8000-00000000000A"
APP_LOG = "packages.spine.api.app"


class _StubCursor:
    """In-memory DB cursor recording executed SQL and serving canned responses."""

    def __init__(self, conn: "_StubConn"):
        self._conn = conn
        self._next_row = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, query, params=None):
        q = " ".join(str(query).split())
        self._conn.log.append((self._conn.in_tx, q, params))
        if q.startswith("SELECT set_config('app.tenant_id'"):
            if self._conn.honor_set_config and params:
                self._conn.session_tenant = params[0] or None
            self._next_row = (self._conn.session_tenant,)
            return
        if q == "SELECT spine.current_tenant()":
            self._conn.current_tenant_calls += 1
            exc = self._conn.current_tenant_exc
            if callable(exc):
                exc = exc(self._conn.current_tenant_calls)
            if exc is not None:
                raise exc
            self._next_row = (self._conn.session_tenant,)
            return
        for prefix, response in self._conn.responses:
            if prefix in q:
                self._next_row = response
                return
        self._next_row = None

    def fetchone(self):
        return self._next_row


class _StubConn:
    """In-memory DB connection tracking transactions and cursor statements."""

    def __init__(
        self,
        *,
        session_tenant: str | None,
        honor_set_config: bool = False,
        current_tenant_exc: Exception | None = None,
        responses: list[tuple[str, object]] | None = None,
    ):
        self.session_tenant = session_tenant
        self.honor_set_config = honor_set_config
        self.current_tenant_exc = current_tenant_exc
        self.current_tenant_calls = 0
        self.responses = list(responses or [])
        self.log: list[tuple[bool, str, object]] = []
        self.in_tx = False
        self.tx_started = 0
        self.tx_rolled_back = 0

    def cursor(self):
        return _StubCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        self.tx_started += 1
        prev = self.in_tx
        self.in_tx = True
        try:
            yield
        except BaseException:
            self.tx_rolled_back += 1
            raise
        finally:
            self.in_tx = prev


class NoticeWordsTenancyContract(unittest.TestCase):
    """Zero-DB fail-closed tenancy contract for Issue #2351."""

    def test_notice_words_raises_on_unset_or_mismatched_session_tenant(self):
        delivery_id = str(uuid.uuid4())
        for label, session_val, exc_in_guc, expected_phrase in (
            ("unset", None, None, "app.tenant_id"),
            ("mismatched", TENANT_B, None, "different campus"),
            ("unreadable", None, RuntimeError("invalid input syntax for type uuid"), "not a readable tenant id"),
        ):
            with self.subTest(case=label):
                conn = _StubConn(
                    session_tenant=session_val,
                    current_tenant_exc=exc_in_guc,
                    responses=[
                        ("FROM spine.tenants", (True,)),
                        ("FROM spine.delivery_projections", None),
                    ],
                )
                with self.assertRaises(ValueError) as caught:
                    app_mod._notice_words(conn, TENANT_A, delivery_id, "approved", True)
                self.assertIn(expected_phrase, str(caught.exception))
                sql_run = [q for _, q, _ in conn.log]
                self.assertEqual(sql_run, ["SELECT spine.current_tenant()"])

    def test_notice_words_enforces_tenancy_even_for_non_shown_states(self):
        delivery_id = str(uuid.uuid4())
        for state in ("withdrawn", "rejected", "unknown_future_state"):
            with self.subTest(state=state):
                conn = _StubConn(
                    session_tenant=TENANT_B,
                    responses=[("FROM spine.tenants", (True,))],
                )
                with self.assertRaises(ValueError) as caught:
                    app_mod._notice_words(conn, TENANT_A, delivery_id, state, False)
                self.assertIn("different campus", str(caught.exception))
                self.assertEqual(
                    [q for _, q, _ in conn.log],
                    ["SELECT spine.current_tenant()"],
                )

    def test_notice_words_guards_none_fetchone_without_type_error(self):
        delivery_id = str(uuid.uuid4())
        conn = _StubConn(
            session_tenant=TENANT_A_MIXED.lower(),
            responses=[
                ("FROM spine.tenants", (True,)),
                ("FROM spine.delivery_projections", None),
            ],
        )
        with self.assertLogs(APP_LOG, "ERROR") as logged:
            said = app_mod._notice_words(
                conn, TENANT_A_MIXED, delivery_id, "approved", True
            )
        self.assertIsNone(said.words)
        self.assertEqual(said.withheld, "cannot")
        self.assertTrue(said.fictional)
        self.assertEqual(len(logged.records), 1, logged.output)
        rec = logged.records[0]
        self.assertIsNone(rec.exc_info)
        msg = rec.getMessage()
        self.assertIn(delivery_id, msg)
        self.assertIn("(missing)", msg)
        self.assertNotIn("(read)", msg)

    def test_notice_page_miss_keeps_statement_count_and_hit_guards_via_notice_words(self):
        token = uuid.uuid4()
        delivery_id = str(uuid.uuid4())
        card_id = str(uuid.uuid4())
        now = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
        expiry = now + timedelta(days=2)

        # 1. Unknown-token miss runs ONLY set_config + delivery_projections before ride_back.page
        #    (no extra pre-miss current_tenant() query, preserving test_W5's miss budget).
        miss_conn = _StubConn(session_tenant=None, honor_set_config=True)

        @contextlib.contextmanager
        def _fake_miss_conn():
            yield miss_conn

        client = TestClient(app_mod.app, raise_server_exceptions=True)
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
            mock.patch.object(app_mod, "_conn", _fake_miss_conn),
            mock.patch.object(app_mod.ride_back, "page", return_value=None) as rb_page,
        ):
            resp = client.get(f"/n/{token}")
        self.assertEqual(resp.status_code, 404)
        sql_run = [q for _, q, _ in miss_conn.log]
        self.assertEqual(len(sql_run), 2, sql_run)
        self.assertEqual(sql_run[0], "SELECT set_config('app.tenant_id', %s, false)")
        self.assertIn("FROM spine.delivery_projections", sql_run[1])
        rb_page.assert_called_once()

        # 2. Found delivery with mismatched session tenant STILL fails closed with ValueError
        #    inside _notice_words BEFORE reading spine.tenants or _NOTICE_WORDS.
        bad_conn = _StubConn(
            session_tenant=TENANT_B,
            honor_set_config=False,
            responses=[
                (
                    "FROM spine.delivery_projections",
                    (delivery_id, "Campus Ops", expiry, "notice_active", "Dean Rivera", now, card_id),
                ),
                ("FROM spine.tenants", (True,)),
            ],
        )

        @contextlib.contextmanager
        def _fake_bad_conn():
            yield bad_conn

        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
            mock.patch.object(app_mod, "_conn", _fake_bad_conn),
        ):
            with self.assertRaises(ValueError) as caught:
                client.get(f"/n/{token}")
        self.assertIn("different campus", str(caught.exception))
        bad_sql = [q for _, q, _ in bad_conn.log]
        self.assertEqual(len(bad_sql), 3, bad_sql)
        self.assertEqual(bad_sql[0], "SELECT set_config('app.tenant_id', %s, false)")
        self.assertIn("FROM spine.delivery_projections", bad_sql[1])
        self.assertEqual(bad_sql[2], "SELECT spine.current_tenant()")

    def test_seal_deflection_asserts_session_tenant_inside_tx_before_lock_and_writes(self):
        report_id = uuid.uuid4()
        secret = "test-2351-render-secret"

        # Mismatched session tenant through public POST /api/reports/{id}/deflection-rendered.
        bad_conn = _StubConn(session_tenant=TENANT_B, honor_set_config=False)

        @contextlib.contextmanager
        def _fake_bad_conn():
            yield bad_conn

        client = TestClient(app_mod.app, raise_server_exceptions=True)
        with mock.patch.dict(
            os.environ,
            {"SPINE_TENANT_ID": TENANT_A, "SPINE_SESSION_SECRET": secret},
        ):
            render_token = receipt_door.token(
                TENANT_A, str(report_id), domain=app_mod._RENDER_DOMAIN
            )
            with mock.patch.object(app_mod, "_conn", _fake_bad_conn):
                with self.assertRaises(ValueError) as caught:
                    client.post(
                        f"/api/reports/{report_id}/deflection-rendered",
                        json={"render_token": render_token},
                    )
        self.assertIn("different campus", str(caught.exception))
        self.assertEqual(bad_conn.tx_started, 1)
        self.assertEqual(bad_conn.tx_rolled_back, 1)
        self.assertEqual(
            [(in_tx, q) for in_tx, q, _ in bad_conn.log],
            [
                (True, "SELECT set_config('app.tenant_id', %s, false)"),
                (True, "SELECT spine.current_tenant()"),
            ],
        )

        # Matching session tenant: set_config + assert_session_tenant run inside tx BEFORE FOR UPDATE.
        good_conn = _StubConn(
            session_tenant=None,
            honor_set_config=True,
            responses=[("FROM spine.reports", None)],
        )

        @contextlib.contextmanager
        def _fake_good_conn():
            yield good_conn

        with mock.patch.dict(
            os.environ,
            {"SPINE_TENANT_ID": TENANT_A, "SPINE_SESSION_SECRET": secret},
        ):
            render_token = receipt_door.token(
                TENANT_A, str(report_id), domain=app_mod._RENDER_DOMAIN
            )
            with mock.patch.object(app_mod, "_conn", _fake_good_conn):
                resp = client.post(
                    f"/api/reports/{report_id}/deflection-rendered",
                    json={"render_token": render_token},
                )
        self.assertEqual(resp.status_code, 404)
        self.assertEqual(good_conn.tx_started, 1)
        self.assertEqual(good_conn.tx_rolled_back, 1)  # HTTPException 404 aborts tx
        self.assertGreaterEqual(len(good_conn.log), 3)
        self.assertEqual(
            good_conn.log[0][:2],
            (True, "SELECT set_config('app.tenant_id', %s, false)"),
        )
        self.assertEqual(good_conn.log[1][:2], (True, "SELECT spine.current_tenant()"))
        self.assertTrue(good_conn.log[2][0])
        self.assertIn("FOR UPDATE OF c", good_conn.log[2][1])

    def test_seal_deflection_preserves_911_on_receipt_contest_and_ask_report_under_db_fault(self):
        report_id = str(uuid.uuid4())
        card_id = str(uuid.uuid4())
        secret = "test-2351-life-safety-secret"

        # 1. POST /r/{receipt} emergency contest: OperationalError on _seal_deflection's
        #    SELECT spine.current_tenant() must unwrap to psycopg.Error so _contest_from_page
        #    catches it and returns HTTP 200 with 911 guidance (never HTTP 500).
        contest_conn = _StubConn(session_tenant=None, honor_set_config=True)
        seal_conn = _StubConn(
            session_tenant=TENANT_A,
            honor_set_config=True,
            current_tenant_exc=psycopg.OperationalError("connection closed"),
        )
        conns = iter([contest_conn, seal_conn])

        @contextlib.contextmanager
        def _two_conns():
            yield next(conns)

        client = TestClient(app_mod.app, raise_server_exceptions=False)
        with mock.patch.dict(
            os.environ,
            {"SPINE_TENANT_ID": TENANT_A, "SPINE_SESSION_SECRET": secret},
        ):
            receipt = receipt_door.token(TENANT_A, report_id)
            fake_status = SimpleNamespace(card_id=card_id)
            with (
                mock.patch.object(app_mod, "_conn", _two_conns),
                mock.patch.object(
                    app_mod.appeal,
                    "submit_appeal",
                    return_value={"disposition": "admitted"},
                ),
                mock.patch.object(receipt_door, "status", return_value=fake_status),
            ):
                resp = client.post(
                    f"/r/{receipt}",
                    content="why=There+is+a+fire+in+the+hall+right+now",
                    headers={"content-type": "application/x-www-form-urlencoded"},
                )
        self.assertEqual(resp.status_code, 200, resp.text)
        self.assertIn("911", resp.text)
        self.assertEqual(
            [q for _, q, _ in seal_conn.log],
            [
                "SELECT set_config('app.tenant_id', %s, false)",
                "SELECT spine.current_tenant()",
            ],
        )

        # 2. POST /ask/report emergency report: OperationalError on _seal_deflection's
        #    SELECT spine.current_tenant() must unwrap to psycopg.Error so ask_door catches
        #    it and returns HTTP 200 with 911 guidance (never HTTP 500).
        ask_conn = _StubConn(
            session_tenant=TENANT_A,
            honor_set_config=True,
            responses=[("SELECT overlay FROM spine.cards", ("engaged",))],
        )
        ask_seal_conn = _StubConn(
            session_tenant=TENANT_A,
            honor_set_config=True,
            current_tenant_exc=psycopg.OperationalError("connection lost"),
        )

        @contextlib.contextmanager
        def _fake_ask_conn(_tenant_id):
            yield ask_conn

        @contextlib.contextmanager
        def _fake_seal_conn():
            yield ask_seal_conn

        with mock.patch.dict(
            os.environ,
            {"SPINE_TENANT_ID": TENANT_A, "SPINE_SESSION_SECRET": secret},
        ):
            with (
                mock.patch.object(ask_door, "_conn", _fake_ask_conn),
                mock.patch.object(ask_door.record_requests, "fictional", return_value=True),
                mock.patch.object(
                    app_mod,
                    "submit_report",
                    return_value={
                        "disposition": "admitted",
                        "card_id": card_id,
                        "report_id": uuid.UUID(report_id),
                    },
                ),
                mock.patch.object(app_mod, "_conn", _fake_seal_conn),
            ):
                ask_resp = client.post(
                    "/ask/report",
                    content="words=There+is+a+fire+in+the+hall+right+now",
                    headers={"content-type": "application/x-www-form-urlencoded"},
                )
        self.assertEqual(ask_resp.status_code, 200, ask_resp.text)
        self.assertIn("911", ask_resp.text)
        self.assertEqual(
            [q for _, q, _ in ask_seal_conn.log],
            [
                "SELECT set_config('app.tenant_id', %s, false)",
                "SELECT spine.current_tenant()",
            ],
        )

        # 3. Malformed UUID (InvalidTextRepresentation) in _seal_deflection STILL fails
        #    closed with ValueError (never unwrapped as a transient DB outage).
        bad_uuid_conn = _StubConn(
            session_tenant=TENANT_A,
            honor_set_config=True,
            current_tenant_exc=psycopg.errors.InvalidTextRepresentation("bad uuid"),
        )

        @contextlib.contextmanager
        def _fake_bad_uuid_conn():
            yield bad_uuid_conn

        with mock.patch.object(app_mod, "_conn", _fake_bad_uuid_conn):
            with self.assertRaises(ValueError) as caught:
                app_mod._seal_deflection(TENANT_A, uuid.UUID(report_id))
        self.assertIn("not a readable tenant id", str(caught.exception))

    def test_notice_page_preserves_200_and_911_on_mid_request_query_canceled_in_notice_words(self):
        token = uuid.uuid4()
        delivery_id = str(uuid.uuid4())
        card_id = str(uuid.uuid4())
        now = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
        expiry = now + timedelta(days=2)

        # _notice_words's SELECT spine.current_tenant() hits mid-request QueryCanceled ->
        # must return HTTP 200 with 911 line, withheld words, fictional=False (no unseated
        # draft), and log (read).
        page_conn = _StubConn(
            session_tenant=None,
            honor_set_config=True,
            current_tenant_exc=psycopg.errors.QueryCanceled("statement timeout"),
            responses=[
                (
                    "FROM spine.delivery_projections",
                    (delivery_id, "Campus Ops", expiry, "notice_active", "Dean Rivera", now, card_id),
                ),
            ],
        )

        @contextlib.contextmanager
        def _fake_page_conn():
            yield page_conn

        client = TestClient(app_mod.app, raise_server_exceptions=True)
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
            mock.patch.object(app_mod, "_conn", _fake_page_conn),
            mock.patch.object(app_mod, "_record_fetch", return_value=False),
            self.assertLogs(APP_LOG, "ERROR") as logged,
        ):
            resp = client.get(f"/n/{token}")
        self.assertEqual(resp.status_code, 200, resp.text)
        self.assertIn("911", resp.text)
        self.assertNotIn("<blockquote", resp.text)
        self.assertNotIn("DRAFT", resp.text)
        # The approval on the row is neither shown nor denied.
        self.assertIn("<p>Owner: Campus Ops.</p>"
                      "<p>This notice was valid until ", resp.text)
        self.assertEqual(len(logged.records), 1, logged.output)
        self.assertIn(delivery_id, logged.records[0].getMessage())
        self.assertIn("(read)", logged.records[0].getMessage())
        # Zero queries to spine.tenants or _NOTICE_WORDS ran after the failed guard.
        self.assertEqual(
            [q for _, q, _ in page_conn.log][2:],
            ["SELECT spine.current_tenant()"],
        )

        # Malformed UUID (InvalidTextRepresentation) in _notice_words STILL raises ValueError.
        bad_uuid_conn = _StubConn(
            session_tenant=None,
            current_tenant_exc=psycopg.errors.InvalidTextRepresentation("bad uuid"),
        )
        with self.assertRaises(ValueError) as caught:
            app_mod._notice_words(bad_uuid_conn, TENANT_A, delivery_id, "notice_active", True)
        self.assertIn("not a readable tenant id", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
