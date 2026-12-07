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
  3. `notice_page(token)` (`GET /n/{token}`) calls `assert_session_tenant(cur, tenant_id)` right
     after `set_config('app.tenant_id', ...)` and before querying `spine.delivery_projections`,
     `ride_back.page`, `_notice_words`, or `_record_fetch`.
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
  * K3: Remove `assert_session_tenant` in `notice_page` or move it after the delivery SELECT ->
        `test_notice_page_asserts_session_tenant_before_delivery_query`.
  * K4: Remove `assert_session_tenant` in `_seal_deflection` or move it after `FOR UPDATE` ->
        `test_seal_deflection_asserts_session_tenant_inside_tx_before_lock_and_writes`.

Fictional data only: synthetic campus UUIDs and fictional test fixtures.
"""
from __future__ import annotations

import contextlib
import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402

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
            if self._conn.current_tenant_exc is not None:
                raise self._conn.current_tenant_exc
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

    def test_notice_page_asserts_session_tenant_before_delivery_query(self):
        token = uuid.uuid4()
        # Mismatched session tenant: must fail closed BEFORE delivery_projections / ride_back / _notice_words.
        bad_conn = _StubConn(session_tenant=TENANT_B, honor_set_config=False)

        @contextlib.contextmanager
        def _fake_bad_conn():
            yield bad_conn

        client = TestClient(app_mod.app, raise_server_exceptions=True)
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
            mock.patch.object(app_mod, "_conn", _fake_bad_conn),
            mock.patch.object(app_mod.ride_back, "page") as rb_page,
            mock.patch.object(app_mod, "_notice_words") as nw,
        ):
            with self.assertRaises(ValueError) as caught:
                client.get(f"/n/{token}")
        self.assertIn("different campus", str(caught.exception))
        sql_run = [q for _, q, _ in bad_conn.log]
        self.assertEqual(
            sql_run,
            [
                "SELECT set_config('app.tenant_id', %s, false)",
                "SELECT spine.current_tenant()",
            ],
        )
        rb_page.assert_not_called()
        nw.assert_not_called()

        # Matching session tenant: set_config -> assert_session_tenant -> delivery_projections -> 404.
        good_conn = _StubConn(session_tenant=None, honor_set_config=True)

        @contextlib.contextmanager
        def _fake_good_conn():
            yield good_conn

        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
            mock.patch.object(app_mod, "_conn", _fake_good_conn),
            mock.patch.object(app_mod.ride_back, "page", return_value=None) as rb_page,
        ):
            resp = client.get(f"/n/{token}")
        self.assertEqual(resp.status_code, 404)
        sql_run = [q for _, q, _ in good_conn.log]
        self.assertGreaterEqual(len(sql_run), 3)
        self.assertEqual(sql_run[0], "SELECT set_config('app.tenant_id', %s, false)")
        self.assertEqual(sql_run[1], "SELECT spine.current_tenant()")
        self.assertIn("FROM spine.delivery_projections", sql_run[2])
        rb_page.assert_called_once()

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


if __name__ == "__main__":
    unittest.main()
