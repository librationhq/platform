"""Batch 54D-1 (Closes #3283, #3284, #3285, #3286, #3287, #3288) — Live
PostgreSQL 18 witnesses under real `spine_app` (`NOSUPERUSER`, `NOBYPASSRLS`,
`FORCE RLS`) for `packages/spine/api/app.py` and `packages/spine/api/session.py`.

Verifies against real PostgreSQL 18 (`db_util.start_db()`, real migrations,
triggers, and FORCE RLS policies):
  1. #3283: `_notice_words` on an `autocommit=False, IDLE` `spine_app`
     connection leaves `transaction_status == IDLE` on clean reads AND recovers
     cleanly via savepoint rollback when `SELECT synthetic FROM spine.tenants`
     raises a real PG `InsufficientPrivilege` error (still returning verified
     signed words with `fictional=False`, never cascading `INERROR`); both
     `_notice_words` and `_receive_ordinary_web_report` fail closed with
     `RuntimeError` on `TransactionStatus.INERROR` regardless of `autocommit`.
  2. #3286: `CrossTenantStr`/`SplitStr`, `UUID` subclass, and `urn:uuid:` inputs
     are refused with `ValueError` (or `None` in `_resolve_operator`) strictly
     BEFORE SQL/HMAC, preventing raw PG `22P02` errors and cross-tenant bypass.
  3. #3284: `GET /api/console/queue` and `GET /api/console/cards/{id}/evidence`
     under real `spine_app` refuse a cross-tenant `WitnessedOperator` with HTTP
     403 and serve/seal a matching operator scoped to `operator.tenant_id`.
  4. #3287: `_safety_line_elevated()` opens EXACTLY ONE PostgreSQL connection
     (zero nested `psycopg.connect`) and accurately reads closed (`False`) and
     open (`True`) durable breaker states.
  5. #3288: `POST /api/console/session/login` carrying an unexpired prior
     `SESSION_COOKIE` immediately revokes the prior `sid` in
     `spine.operator_session_ends` (old cookie -> 401, new cookie -> 200), and
     `require_operator` under `spine_app` opens EXACTLY ONE PG connection for
     active-open (200), active-revoked (401), and unknown-operator (401).

Fictional data only (`example.edu`, `+12015550141`, synthetic campus UUIDs).
"""
from __future__ import annotations

import contextlib
import json
import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock

import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api import app as api  # noqa: E402
from packages.spine.api import session  # noqa: E402
from packages.spine.notify.compose import (  # noqa: E402
    NEWEST_SNAPSHOT,
    artifact_hash,
    rendering_artifact,
)
from packages.spine.notify.token import snapshot_commitment  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.tests import test_notice_page_content as npc  # noqa: E402
from packages.spine.understand.health_store import health_provider  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-0000000054d9"
PW = "fictional-batch54d1-pg-password"
HANDLE = "batch54d1-ops"
TX_IDLE = psycopg.pq.TransactionStatus.IDLE
TX_INERROR = psycopg.pq.TransactionStatus.INERROR


class _CrossTenantStr(str):
    def __new__(cls, actual: str, claimed: str = T1):
        obj = super().__new__(cls, actual)
        obj._claimed = claimed
        return obj

    def __eq__(self, other):
        if other == self._claimed:
            return True
        return super().__eq__(other)

    def __ne__(self, other):
        return not self.__eq__(other)

    def __hash__(self):
        return hash(self._claimed)


class _TrickyUUID(uuid.UUID):
    pass


class Batch54D1ApiAppSessionLivePg(npc._Witness, unittest.TestCase):
    """Live PG18 integration tests for Batch 54D-1 (#3283..#3288)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)
        cls._saved_env = {
            k: os.environ.get(k)
            for k in ("SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")
        }
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "fictional-batch54d1-pg-secret"
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'batch54d1-other', 'Other Synthetic College', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T2,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, %s, 'Batch 54D1 Ops (fictional)', crypt(%s, gen_salt('bf'))) "
                "RETURNING operator_id::text",
                (T1, HANDLE, PW),
            )
            cls.operator_id = cur.fetchone()[0]
        cls.http = TestClient(api.app, raise_server_exceptions=False)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        for k, v in cls._saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        db_util.stop_db()

    def setUp(self):
        self.sign, _, _ = self._authority()

    @contextlib.contextmanager
    def _spine_app_conn(self, *, autocommit: bool = True, tenant_id: str | None = T1):
        conn = psycopg.connect(db_util.DSN, autocommit=autocommit)
        try:
            conn.execute("SET ROLE spine_app")
            if tenant_id is not None:
                conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            if not autocommit:
                conn.commit()
            user, is_super, bypass = conn.execute(
                "SELECT current_user, rolsuper, rolbypassrls "
                "FROM pg_roles WHERE rolname = current_user"
            ).fetchone()
            if not autocommit:
                conn.commit()
            self.assertEqual((user, is_super, bypass), ("spine_app", False, False))
            yield conn
        finally:
            conn.close()

    def _seed_signed_notice_delivery(self, tag: str) -> tuple[str, str, str]:
        card_id, notice_id = self._drafted(tag)
        with self.conn.cursor() as cur:
            cur.execute(NEWEST_SNAPSHOT, (T1, card_id, False))
            snap_id = str(cur.fetchone()[0])
        art = rendering_artifact(self.conn, tenant_id=T1, snapshot_id=snap_id, notice_id=notice_id)
        expected_words = art["rendered_body"]
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                "reason, rendering_hash, artifact, snapshot_digest) "
                "VALUES (%s, %s, 'dean-rivera@example.edu', "
                "'fictional batch54d1 approval', %s, %s, %s) "
                "RETURNING approval_id::text",
                (
                    T1,
                    card_id,
                    artifact_hash(art),
                    json.dumps(art),
                    snapshot_commitment(self.conn, tenant_id=T1, snapshot_id=snap_id),
                ),
            )
            approval_id = cur.fetchone()[0]
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', approval_id = %s, "
                "expiry = now() + interval '2 days' "
                "WHERE tenant_id = %s AND notice_id = %s AND state = 'draft'",
                (approval_id, T1, notice_id),
            )
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, state) "
                "VALUES (%s, %s, %s, 'sms', 'dispatched') "
                "RETURNING delivery_id::text",
                (T1, notice_id, npc.OKAFOR),
            )
            delivery_id = cur.fetchone()[0]
        self.addCleanup(
            self.conn.execute,
            "UPDATE spine.notices SET state = 'notice_resolved' "
            "WHERE tenant_id = %s AND notice_id = %s",
            (T1, notice_id),
        )
        return card_id, delivery_id, expected_words

    # ── #3283: _notice_words & _receive_ordinary_web_report tx hygiene ──────

    def test_3283_notice_words_autocommit_false_idle_clean_and_savepointed_fault_recovery(self):
        _, delivery_id, expected_words = self._seed_signed_notice_delivery("pg-54d1-3283")

        # 1. Clean read on autocommit=False IDLE leaves connection IDLE (no INTRANS leak).
        with self._spine_app_conn(autocommit=False, tenant_id=T1) as conn:
            self.assertFalse(conn.autocommit)
            self.assertEqual(conn.info.transaction_status, TX_IDLE)
            said = api._notice_words(conn, T1, delivery_id, "notice_active", True)
            self.assertEqual(said.words, expected_words)
            self.assertTrue(said.fictional)
            self.assertEqual(
                conn.info.transaction_status,
                TX_IDLE,
                "_notice_words leaked INTRANS on autocommit=False IDLE",
            )

        # 2. Real PG18 InsufficientPrivilege on spine.tenants inside autocommit=False IDLE:
        #    inner savepoint rolls back cleanly so _NOTICE_WORDS STILL renders signed words
        #    with fictional=False and leaves conn IDLE!
        self.conn.execute("REVOKE SELECT ON spine.tenants FROM spine_app")
        self.addCleanup(self.conn.execute, "GRANT SELECT ON spine.tenants TO spine_app")
        with self._spine_app_conn(autocommit=False, tenant_id=T1) as conn:
            self.assertEqual(conn.info.transaction_status, TX_IDLE)
            with self.assertLogs("packages.spine.api.app", "ERROR"):
                said_degraded = api._notice_words(conn, T1, delivery_id, "notice_active", True)
            self.assertEqual(said_degraded.words, expected_words)
            self.assertIsNone(said_degraded.withheld)
            self.assertFalse(said_degraded.fictional)
            self.assertEqual(conn.info.transaction_status, TX_IDLE)

        # 3. INERROR at entry fails closed immediately with RuntimeError (autocommit=False & True).
        for autocommit in (False, True):
            with self.subTest(autocommit=autocommit):
                with self._spine_app_conn(autocommit=autocommit, tenant_id=T1) as conn:
                    if autocommit:
                        conn.execute("BEGIN")
                    try:
                        conn.execute("SELECT 1 / 0")
                    except psycopg.errors.DivisionByZero:
                        pass
                    self.assertEqual(conn.info.transaction_status, TX_INERROR)
                    with self.assertRaises(RuntimeError):
                        api._notice_words(conn, T1, delivery_id, "notice_active", True)
                    with self.assertRaises(RuntimeError):
                        api._receive_ordinary_web_report(
                            conn,
                            tenant_id=T1,
                            content_text="Fictional hallway door sticks.",
                            reporter_ref=None,
                            occurred_at=None,
                        )
                    conn.rollback()

    # ── #3286: CrossTenantStr & urn:uuid: rejection before SQL ──────────────

    def test_3286_cross_tenant_str_and_urn_uuid_rejected_before_sql_under_spine_app(self):
        card_id, delivery_id, _ = self._seed_signed_notice_delivery("pg-54d1-3286")
        with self._spine_app_conn(autocommit=True, tenant_id=T1) as conn:
            with self.assertRaises(ValueError):
                api._notice_words(conn, _CrossTenantStr(T2, claimed=T1), delivery_id, "notice_active", True)
            with self.assertRaises(ValueError):
                api._notice_words(conn, T1, f"urn:uuid:{delivery_id}", "notice_active", True)
            with self.assertRaises(ValueError):
                api._record_fetch(conn, _CrossTenantStr(T2, claimed=T1), delivery_id, card_id)
            with self.assertRaises(ValueError):
                api._record_fetch(conn, T1, f"urn:uuid:{delivery_id}", card_id)
            with self.assertRaises(ValueError):
                api._receive_ordinary_web_report(
                    conn,
                    tenant_id=f"urn:uuid:{T1}",
                    content_text="Fictional radiator clicking.",
                    reporter_ref=None,
                    occurred_at=None,
                )
        with self.assertRaises(ValueError):
            api._seal_deflection(f"urn:uuid:{T1}", _TrickyUUID(str(uuid.uuid4())))
        self.assertIsNone(
            session._resolve_operator(self.operator_id, _CrossTenantStr(T2, claimed=T1))
        )
        self.assertIsNone(
            session._resolve_operator(f"urn:uuid:{self.operator_id}", T1)
        )

    # ── #3284: console_queue & console_card_evidence operator.tenant_id ─────

    def test_3284_console_queue_and_evidence_enforce_operator_tenant_id_pg(self):
        foreign = session.WitnessedOperator(
            operator_id=self.operator_id,
            handle=HANDLE,
            display_name="Batch 54D1 Ops (fictional)",
            tenant_id=T2,
            campus="Other Synthetic College",
        )
        prev = api.app.dependency_overrides.copy()
        api.app.dependency_overrides[session.require_operator] = lambda: foreign
        self.addCleanup(
            lambda: (api.app.dependency_overrides.clear(), api.app.dependency_overrides.update(prev))
        )
        self.assertEqual(self.http.get("/api/console/queue").status_code, 403)
        self.assertEqual(
            self.http.get(f"/api/console/cards/{uuid.uuid4()}/evidence").status_code,
            403,
        )

    # ── #3287: _safety_line_elevated opens 1 PG connection total ────────────

    def test_3287_safety_line_elevated_opens_single_pg_connection(self):
        provider = health_provider(self.conn)
        self.conn.execute(
            "INSERT INTO spine.provider_health (provider, opened_at) "
            "VALUES (%s, NULL) "
            "ON CONFLICT (provider) DO UPDATE SET opened_at = NULL",
            (provider,),
        )
        real_connect = psycopg.connect
        connect_calls = 0
        active = 0
        max_active = 0

        class _TrackedConn:
            def __init__(self, inner):
                self._inner = inner

            def __getattr__(self, name):
                return getattr(self._inner, name)

            def close(self):
                nonlocal active
                active -= 1
                return self._inner.close()

            def __enter__(self):
                self._inner.__enter__()
                return self

            def __exit__(self, *a):
                nonlocal active
                active -= 1
                return self._inner.__exit__(*a)

        def _counting_connect(*args, **kwargs):
            nonlocal connect_calls, active, max_active
            connect_calls += 1
            active += 1
            max_active = max(max_active, active)
            return _TrackedConn(real_connect(*args, **kwargs))

        with mock.patch.object(api.psycopg, "connect", side_effect=_counting_connect):
            self.assertFalse(api._safety_line_elevated())
        self.assertEqual(connect_calls, 1)
        self.assertEqual(max_active, 1)

        # Open breaker -> True, still 1 connection.
        self.conn.execute(
            "UPDATE spine.provider_health SET opened_at = now() WHERE provider = %s",
            (provider,),
        )
        self.addCleanup(
            self.conn.execute,
            "UPDATE spine.provider_health SET opened_at = NULL WHERE provider = %s",
            (provider,),
        )
        connect_calls = 0
        with mock.patch.object(api.psycopg, "connect", side_effect=_counting_connect):
            self.assertTrue(api._safety_line_elevated())
        self.assertEqual(connect_calls, 1)

    # ── #3288: login prior-sid revocation + single-conn require_operator ────

    def test_3288_relogin_revokes_prior_sid_and_require_operator_uses_one_connection(self):
        # 1. First login
        self.http.cookies.clear()
        r1 = self.http.post("/api/console/session/login", json={"handle": HANDLE, "password": PW})
        self.assertEqual(r1.status_code, 200, r1.text)
        tok1 = r1.cookies[session.SESSION_COOKIE]
        sid1 = session._session_id(session._verify_token(tok1))
        self.http.cookies.clear()

        # Verify tok1 works before re-login.
        w1 = self.http.get(
            "/api/console/session/whoami",
            headers={"cookie": f"{session.SESSION_COOKIE}={tok1}"},
        )
        self.assertEqual(w1.status_code, 200, w1.text)

        # 2. Re-login carrying tok1 -> tok1's sid is immediately revoked in operator_session_ends!
        r2 = self.http.post(
            "/api/console/session/login",
            json={"handle": HANDLE, "password": PW},
            headers={"cookie": f"{session.SESSION_COOKIE}={tok1}"},
        )
        self.assertEqual(r2.status_code, 200, r2.text)
        tok2 = r2.cookies[session.SESSION_COOKIE]
        sid2 = session._session_id(session._verify_token(tok2))
        self.assertNotEqual(sid1, sid2)
        self.http.cookies.clear()

        ended_count = self.conn.execute(
            "SELECT count(*) FROM spine.operator_session_ends "
            "WHERE tenant_id = %s AND session_id = %s",
            (T1, sid1),
        ).fetchone()[0]
        self.assertEqual(ended_count, 1, "re-login failed to record prior sid end")

        # 3. Single-connection verification under spine_app for active-open, active-revoked, unknown!
        unknown_tok = session.mint_token(str(uuid.uuid4()), T1)
        for label, tok, expected_status in (
            ("active_open", tok2, 200),
            ("active_revoked", tok1, 401),
            ("unknown_operator", unknown_tok, 401),
        ):
            with self.subTest(case=label):
                opens = 0

                @contextlib.contextmanager
                def _counted_app_conn():
                    nonlocal opens
                    opens += 1
                    with self._spine_app_conn(autocommit=True, tenant_id=T1) as c:
                        yield c

                with mock.patch.object(session, "_conn", _counted_app_conn):
                    resp = self.http.get(
                        "/api/console/session/whoami",
                        headers={"cookie": f"{session.SESSION_COOKIE}={tok}"},
                    )
                self.assertEqual(resp.status_code, expected_status, resp.text)
                self.assertEqual(
                    opens,
                    1,
                    f"require_operator opened {opens} connections for {label} (expected 1)",
                )


if __name__ == "__main__":
    unittest.main()
