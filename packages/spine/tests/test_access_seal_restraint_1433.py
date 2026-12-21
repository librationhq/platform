"""Zero-DB witnesses for #1433 — Public Door Per-Read Seal Restraint.

Proves that unwitnessed public-door read seals (`GET /r/{receipt}`,
`POST /r/{receipt}`, `GET /ask/{token}`) are bounded per
`(tenant_id, route, canonical_subjects)` inside PostgreSQL across workers and
restarts, without touching `db/migrations/`, without weakening authenticated
console/operator access seals, and while preserving existing ordinary-read
witnesses (7 lifecycle reads in `test_member_door.py`, 10 reads in
`test_member_throttles_discernment.py`, 2nd-read failure logging in
`test_access_logging.py::test_W11`, and pre-/post-scrub `/ask/{token}` in
`test_access_seal_attack_1105.py::test_3`).

Every identity, campus, token, and text here is fictional.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import pathlib
import re
import threading
import unittest
from datetime import datetime, timedelta, timezone
from importlib import import_module
from types import SimpleNamespace
from unittest import mock

import psycopg
from fastapi.testclient import TestClient

from packages.spine import access, record_requests
from packages.spine.api import ask_door, receipt_door
from packages.spine.tests import test_tenancy_guard

api = import_module("packages.spine.api.app")

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
T1 = "00000000-0000-4000-8000-000000001433"
T2 = "00000000-0000-4000-8000-000000001434"
CARD_1 = "00000000-0000-4000-8000-00000000c001"
CARD_2 = "00000000-0000-4000-8000-00000000c002"
REPORT_1 = "00000000-0000-4000-8000-00000000a001"
REPORT_2 = "00000000-0000-4000-8000-00000000a002"
APPEAL_1 = "00000000-0000-4000-8000-00000000b001"
TOKEN_1 = "A" * 43
TOKEN_2 = "B" * 43
TIE_1 = "hmac-sha256-v1:" + "1" * 64
TIE_2 = "hmac-sha256-v1:" + "2" * 64
SEAT = "dean-rivera"
SESSION_SECRET = "fictional-secret-1433-restraint"
T0 = datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)


def _norm_sql(sql: str) -> str:
    return " ".join(sql.split())


class _FakeStagingStore:
    """In-memory PostgreSQL 18 simulator for `spine.event_staging` +
    transaction-local `pg_advisory_xact_lock` + FORCE RLS + `clock_timestamp()`.

    Strictly validates every SQL statement shape emitted by `packages/spine/access.py`
    so SQL syntax drift, missing transactions around `pg_advisory_xact_lock`, or
    missing tenant context fail loud.
    """

    def __init__(self, *, now: datetime = T0) -> None:
        self.now = now
        self.rows: list[dict] = []
        self.executed: list[tuple[str, tuple]] = []
        self.lock_acquisitions: list[tuple[str, bool]] = []
        self._meta_lock = threading.Lock()
        self._advisory_locks: dict[str, threading.Lock] = {}
        self.fail_on_sql_prefix: tuple[str, Exception] | None = None

    def advance(self, seconds: int) -> None:
        with self._meta_lock:
            self.now = self.now + timedelta(seconds=seconds)

    def mark_all_folded(self) -> None:
        with self._meta_lock:
            for row in self.rows:
                row["folded"] = True

    def open_conn(self, _dsn: str = "", *, autocommit: bool = True) -> "_FakeConn":
        return _FakeConn(self, autocommit=autocommit)

    def _get_advisory_lock(self, key: str) -> threading.Lock:
        with self._meta_lock:
            lock = self._advisory_locks.get(key)
            if lock is None:
                lock = threading.Lock()
                self._advisory_locks[key] = lock
            return lock


class _FakeTransaction:
    def __init__(self, conn: "_FakeConn") -> None:
        self._conn = conn

    def __enter__(self) -> "_FakeTransaction":
        if self._conn.in_tx:
            raise AssertionError("nested transaction not expected")
        self._conn.in_tx = True
        self._conn.tx_staged = []
        return self

    def __exit__(self, exc_type, _exc, _tb) -> bool:
        try:
            if exc_type is None:
                with self._conn.store._meta_lock:
                    self._conn.store.rows.extend(self._conn.tx_staged)
            # Commit or rollback releases every transaction-scoped advisory lock.
            self._conn.tx_staged = []
            self._conn.in_tx = False
        finally:
            while self._conn.held_locks:
                self._conn.held_locks.pop().release()
        return False


class _FakeConn:
    def __init__(self, store: _FakeStagingStore, *, autocommit: bool = True) -> None:
        self.store = store
        self.autocommit = autocommit
        self.session_tenant: str | None = None
        self.in_tx = False
        self.tx_staged: list[dict] = []
        self.held_locks: list[threading.Lock] = []
        self.closed = False

    def __enter__(self) -> "_FakeConn":
        return self

    def __exit__(self, *_args) -> bool:
        self.closed = True
        while self.held_locks:
            self.held_locks.pop().release()
        return False

    def transaction(self) -> _FakeTransaction:
        return _FakeTransaction(self)

    def cursor(self) -> "_FakeCursor":
        return _FakeCursor(self)


class _FakeCursor:
    def __init__(self, conn: _FakeConn) -> None:
        self._conn = conn
        self._result: list[tuple] = []

    def __enter__(self) -> "_FakeCursor":
        return self

    def __exit__(self, *_args) -> bool:
        return False

    def execute(self, sql: str, params: tuple | list = ()) -> "_FakeCursor":
        norm = _norm_sql(sql)
        p_tuple = tuple(params) if params is not None else ()
        with self._conn.store._meta_lock:
            self._conn.store.executed.append((norm, p_tuple))
            fault = self._conn.store.fail_on_sql_prefix
        if fault is not None and norm.startswith(fault[0]):
            raise fault[1]

        if norm == "SELECT set_config('app.tenant_id', %s, false)":
            (tenant,) = p_tuple
            self._conn.session_tenant = tenant
            self._result = [(tenant,)]
            return self

        if norm == "SELECT spine.current_tenant()":
            self._result = [(self._conn.session_tenant,)]
            return self

        if norm == "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))":
            (lock_key,) = p_tuple
            if not self._conn.in_tx:
                raise AssertionError(
                    "pg_advisory_xact_lock executed outside an explicit transaction"
                )
            with self._conn.store._meta_lock:
                self._conn.store.lock_acquisitions.append((lock_key, self._conn.in_tx))
            lock = self._conn.store._get_advisory_lock(lock_key)
            lock.acquire()
            self._conn.held_locks.append(lock)
            self._result = [("",)]
            return self

        if norm.startswith("SELECT 1 FROM spine.event_staging"):
            # Verify FORCE RLS tenant context + exact column/predicate shape.
            expected = (
                "SELECT 1 FROM spine.event_staging "
                "WHERE tenant_id = %s "
                "AND literal = 'access.member_view' "
                "AND card_id IS NULL "
                "AND created_at > clock_timestamp() - make_interval(secs => %s) "
                "AND payload->>'route' = %s "
                "AND payload->'subjects' = %s::jsonb "
                "LIMIT %s"
            )
            if norm != expected:
                raise AssertionError(f"unexpected restraint SELECT SQL: {norm!r}")
            tenant_id, window_secs, route, subjects_json, limit = p_tuple
            want_subjects = json.loads(subjects_json)
            with self._conn.store._meta_lock:
                cutoff = self._conn.store.now - timedelta(seconds=window_secs)
                visible = list(self._conn.store.rows) + list(self._conn.tx_staged)
            matched = []
            for row in visible:
                # FORCE RLS: session tenant must match row tenant_id.
                if self._conn.session_tenant != row["tenant_id"]:
                    continue
                if row["tenant_id"] != tenant_id:
                    continue
                if row["literal"] != "access.member_view":
                    continue
                if row["card_id"] is not None:
                    continue
                if not (row["created_at"] > cutoff):
                    continue
                if row["payload"].get("route") != route:
                    continue
                if row["payload"].get("subjects") != want_subjects:
                    continue
                matched.append((1,))
                if len(matched) >= limit:
                    break
            self._result = matched
            return self

        if norm == (
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, %s, %s)"
        ):
            tenant_id, card_id, literal, body = p_tuple
            if self._conn.session_tenant != tenant_id:
                raise psycopg.errors.InsufficientPrivilege(
                    "new row violates row-level security policy for table event_staging"
                )
            with self._conn.store._meta_lock:
                created_at = self._conn.store.now
            row = {
                "tenant_id": tenant_id,
                "card_id": card_id,
                "literal": literal,
                "payload": json.loads(body),
                "created_at": created_at,
                "folded": False,
            }
            if self._conn.in_tx:
                self._conn.tx_staged.append(row)
            else:
                with self._conn.store._meta_lock:
                    self._conn.store.rows.append(row)
            self._result = []
            return self

        raise AssertionError(f"unexpected SQL in FakeStagingStore: {norm!r}")

    def fetchone(self):
        return self._result[0] if self._result else None

    def fetchall(self):
        return list(self._result)


class PublicDoorSealRestraint1433Test(unittest.TestCase):
    """Fail-first RED -> GREEN tests for #1433 public-door seal restraint."""

    def setUp(self) -> None:
        self.store = _FakeStagingStore(now=T0)
        self.enterContext(
            mock.patch.dict(
                os.environ,
                {
                    "SPINE_TENANT_ID": T1,
                    "SPINE_DATABASE_URL": "postgresql://fictional/spine",
                    "SPINE_SESSION_SECRET": SESSION_SECRET,
                },
            )
        )
        self.client = self.enterContext(
            TestClient(api.app, raise_server_exceptions=False)
        )

    def _rows_for(self, *, tenant_id: str | None = None, route: str | None = None) -> list[dict]:
        out = []
        for row in self.store.rows:
            if tenant_id is not None and row["tenant_id"] != tenant_id:
                continue
            if route is not None and row["payload"].get("route") != route:
                continue
            out.append(row)
        return out

    def _patch_receipt_door(self, *, status_map=None, appeal_map=None):
        read_conn = mock.MagicMock()

        def _status(_conn, _tenant, report_id):
            if status_map is not None:
                return status_map.get(report_id)
            return receipt_door.Status("received", CARD_1, None, None)

        def _appeal(_conn, _tenant, appeal_id):
            if appeal_map is not None:
                return appeal_map.get(appeal_id)
            return "Your appeal is being reviewed."

        return (
            mock.patch.object(api, "_conn", return_value=read_conn),
            mock.patch.object(receipt_door, "status", side_effect=_status),
            mock.patch.object(receipt_door, "appeal_said", side_effect=_appeal),
            mock.patch.object(access.psycopg, "connect", side_effect=self.store.open_conn),
        )

    def _patch_ask_door(self, *, state_map: dict[str, tuple[str, str, str | None]]):
        read_conn = mock.MagicMock()

        def _her_state(_conn, *, tenant_id, token, with_tie=False):
            return state_map.get(token)

        return (
            mock.patch.object(ask_door, "_conn", return_value=read_conn),
            mock.patch.object(record_requests, "fictional", return_value=True),
            mock.patch.object(record_requests, "her_state", side_effect=_her_state),
            mock.patch.object(access.psycopg, "connect", side_effect=self.store.open_conn),
        )

    def test_1_fifty_fetches_of_receipt_door_stage_bounded_rows_and_always_return_200(self):
        receipt = receipt_door.token(T1, REPORT_1)
        p1, p2, p3, p4 = self._patch_receipt_door()
        with p1, p2, p3, p4:
            first = self.client.get(f"/r/{receipt}")
            self.assertEqual(first.status_code, 200)
            for _ in range(49):
                resp = self.client.get(f"/r/{receipt}")
                self.assertEqual(resp.status_code, 200)
                self.assertEqual(resp.content, first.content)
        staged = self._rows_for(tenant_id=T1, route="GET /r/{receipt}")
        self.assertLess(len(staged), 50, f"unbounded per-fetch staging: {len(staged)}")
        self.assertEqual(len(staged), access.PUBLIC_DOOR_SEAL_CAP)
        self.assertEqual(staged[0]["payload"]["subjects"], {"report": [REPORT_1]})
        self.assertEqual(staged[0]["payload"]["_actor"], {"type": "system_job", "ref": "receipt_door"})

    def test_2_fifty_fetches_of_ask_door_stage_bounded_rows_and_always_return_200(self):
        p1, p2, p3, p4 = self._patch_ask_door(
            state_map={TOKEN_1: ("ASK-1433", "waiting", TIE_1)}
        )
        with p1, p2, p3, p4:
            first = self.client.get(f"/ask/{TOKEN_1}")
            self.assertEqual(first.status_code, 200)
            for _ in range(49):
                resp = self.client.get(f"/ask/{TOKEN_1}")
                self.assertEqual(resp.status_code, 200)
                self.assertEqual(resp.content, first.content)
        staged = self._rows_for(tenant_id=T1, route="GET /ask/{token}")
        self.assertLess(len(staged), 50, f"unbounded per-fetch staging: {len(staged)}")
        self.assertEqual(len(staged), access.PUBLIC_DOOR_SEAL_CAP)
        self.assertEqual(staged[0]["payload"]["subjects"], {"record_request": [TIE_1]})
        self.assertEqual(staged[0]["payload"]["_actor"], {"type": "system_job", "ref": "ask_door"})

    def test_3_fifty_fetches_of_appeal_receipt_and_scrubbed_ask_and_post_receipt_are_bounded(self):
        # Un-anchored appeal receipt at GET /r/{receipt}.
        appeal_receipt = receipt_door.token(T1, APPEAL_1, receipt_door.APPEAL_DOMAIN)
        p1, p2, p3, p4 = self._patch_receipt_door()
        with p1, p2, p3, p4:
            for _ in range(50):
                self.assertEqual(self.client.get(f"/r/{appeal_receipt}").status_code, 200)
        appeal_rows = [
            r for r in self._rows_for(tenant_id=T1, route="GET /r/{receipt}")
            if r["payload"]["subjects"] == {"appeal": [APPEAL_1]}
        ]
        self.assertEqual(len(appeal_rows), access.PUBLIC_DOOR_SEAL_CAP)

        # Post-scrub GET /ask/{token} (tie=None -> subjects={}).
        a1, a2, a3, a4 = self._patch_ask_door(
            state_map={TOKEN_1: ("ASK-1433", "waiting", None)}
        )
        with a1, a2, a3, a4:
            for _ in range(50):
                self.assertEqual(self.client.get(f"/ask/{TOKEN_1}").status_code, 200)
        scrubbed_rows = [
            r for r in self._rows_for(tenant_id=T1, route="GET /ask/{token}")
            if r["payload"]["subjects"] == {}
        ]
        self.assertEqual(len(scrubbed_rows), access.PUBLIC_DOOR_SEAL_CAP)

        # POST /r/{receipt} loop (e.g., repeated 422 empty-contest status re-renders).
        receipt = receipt_door.token(T1, REPORT_1)
        p1, p2, p3, p4 = self._patch_receipt_door()
        with p1, p2, p3, p4:
            for _ in range(50):
                resp = self.client.post(f"/r/{receipt}", data={"why": "   "})
                self.assertEqual(resp.status_code, 422)
        post_rows = self._rows_for(tenant_id=T1, route="POST /r/{receipt}")
        self.assertEqual(len(post_rows), access.PUBLIC_DOOR_SEAL_CAP)

    def test_4_distinct_receipts_tokens_routes_scrub_states_and_tenants_do_not_suppress_each_other(self):
        r1 = receipt_door.token(T1, REPORT_1)
        r2 = receipt_door.token(T1, REPORT_2)
        r1_t2 = receipt_door.token(T2, REPORT_1)

        # Exhaust report 1 on T1.
        p1, p2, p3, p4 = self._patch_receipt_door(
            status_map={
                REPORT_1: receipt_door.Status("received", CARD_1, None, None),
                REPORT_2: receipt_door.Status("received", CARD_2, None, None),
            }
        )
        with p1, p2, p3, p4:
            for _ in range(50):
                self.assertEqual(self.client.get(f"/r/{r1}").status_code, 200)
            # Distinct receipt (REPORT_2) on T1 still seals cleanly.
            self.assertEqual(self.client.get(f"/r/{r2}").status_code, 200)
            # Distinct route (POST /r/{receipt}) on REPORT_1 still seals cleanly.
            self.assertEqual(
                self.client.post(f"/r/{r1}", data={"why": "   "}).status_code, 422
            )
            # Distinct tenant (T2) with same REPORT_1 id still seals cleanly.
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T2}):
                self.assertEqual(self.client.get(f"/r/{r1_t2}").status_code, 200)

        self.assertEqual(
            len([r for r in self._rows_for(tenant_id=T1, route="GET /r/{receipt}")
                 if r["payload"]["subjects"] == {"report": [REPORT_1]}]),
            access.PUBLIC_DOOR_SEAL_CAP,
        )
        self.assertEqual(
            len([r for r in self._rows_for(tenant_id=T1, route="GET /r/{receipt}")
                 if r["payload"]["subjects"] == {"report": [REPORT_2]}]),
            1,
        )
        self.assertEqual(
            len(self._rows_for(tenant_id=T1, route="POST /r/{receipt}")),
            1,
        )
        self.assertEqual(
            len(self._rows_for(tenant_id=T2, route="GET /r/{receipt}")),
            1,
        )

        # Exhaust TOKEN_1 on T1, then verify TOKEN_2 and post-scrub TOKEN_1 still seal.
        a1, a2, a3, a4 = self._patch_ask_door(
            state_map={
                TOKEN_1: ("ASK-1", "waiting", TIE_1),
                TOKEN_2: ("ASK-2", "waiting", TIE_2),
            }
        )
        with a1, a2, a3, a4:
            for _ in range(50):
                self.assertEqual(self.client.get(f"/ask/{TOKEN_1}").status_code, 200)
            self.assertEqual(self.client.get(f"/ask/{TOKEN_2}").status_code, 200)

        a1, a2, a3, a4 = self._patch_ask_door(
            state_map={TOKEN_1: ("ASK-1", "waiting", None)}
        )
        with a1, a2, a3, a4:
            self.assertEqual(self.client.get(f"/ask/{TOKEN_1}").status_code, 200)

        ask_t1 = self._rows_for(tenant_id=T1, route="GET /ask/{token}")
        self.assertEqual(
            len([r for r in ask_t1 if r["payload"]["subjects"] == {"record_request": [TIE_1]}]),
            access.PUBLIC_DOOR_SEAL_CAP,
        )
        self.assertEqual(
            len([r for r in ask_t1 if r["payload"]["subjects"] == {"record_request": [TIE_2]}]),
            1,
        )
        self.assertEqual(
            len([r for r in ask_t1 if r["payload"]["subjects"] == {}]),
            1,
        )

    def test_5_folded_rows_still_count_and_window_expiry_allows_fresh_seals(self):
        receipt = receipt_door.token(T1, REPORT_1)
        p1, p2, p3, p4 = self._patch_receipt_door()
        with p1, p2, p3, p4:
            for _ in range(access.PUBLIC_DOOR_SEAL_CAP):
                self.assertEqual(self.client.get(f"/r/{receipt}").status_code, 200)
            self.assertEqual(len(self._rows_for(tenant_id=T1)), access.PUBLIC_DOOR_SEAL_CAP)

            # Worker folds every staged row: folding MUST NOT reset the window cap.
            self.store.mark_all_folded()
            for _ in range(10):
                self.assertEqual(self.client.get(f"/r/{receipt}").status_code, 200)
            self.assertEqual(len(self._rows_for(tenant_id=T1)), access.PUBLIC_DOOR_SEAL_CAP)

            # Still inside the window (window - 1s): still restrained.
            self.store.advance(access.PUBLIC_DOOR_SEAL_WINDOW_SECONDS - 1)
            self.assertEqual(self.client.get(f"/r/{receipt}").status_code, 200)
            self.assertEqual(len(self._rows_for(tenant_id=T1)), access.PUBLIC_DOOR_SEAL_CAP)

            # Once the rolling window expires (+1s more), reads seal cleanly again.
            self.store.advance(1)
            self.assertEqual(self.client.get(f"/r/{receipt}").status_code, 200)
            self.assertEqual(
                len(self._rows_for(tenant_id=T1)),
                access.PUBLIC_DOOR_SEAL_CAP + 1,
            )

    def test_6_authenticated_console_operator_seals_are_completely_untouched(self):
        seat = SimpleNamespace(handle=SEAT)
        with self.store.open_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                for i in range(25):
                    access.seal(
                        cur,
                        "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=T1,
                        seat=seat,
                        subjects={"card": [CARD_1]},
                    )
                access.seal(
                    cur,
                    "GET /api/console/cards/{card_id}/export",
                    tenant_id=T1,
                    seat=seat,
                    card_id=CARD_1,
                    subjects={"card": [CARD_1]},
                    extra={"tenant": T1, "events": 3, "as_of": "cp-1"},
                )
        self.assertEqual(len(self.store.rows), 26)
        self.assertEqual(self.store.lock_acquisitions, [])
        self.assertFalse(
            any(
                sql.startswith("SELECT 1 FROM spine.event_staging")
                for sql, _ in self.store.executed
            ),
            "console access.seal must never query public-door restraint",
        )

    def test_7_concurrent_multi_worker_burst_is_serialized_with_zero_overshoot(self):
        workers = 25
        barrier = threading.Barrier(workers)
        errors: list[BaseException] = []

        def _hit():
            try:
                barrier.wait(timeout=5)
                access.seal_page(
                    "GET /r/{receipt}",
                    tenant_id=T1,
                    subjects={"report": [REPORT_1]},
                )
            except BaseException as exc:  # noqa: BLE001
                errors.append(exc)

        with (
            mock.patch.object(access.psycopg, "connect", side_effect=self.store.open_conn),
            self.assertNoLogs("packages.spine.access", level="WARNING"),
        ):
            threads = [threading.Thread(target=_hit) for _ in range(workers)]
            for t in threads:
                t.start()
            for t in threads:
                t.join(timeout=10)
                self.assertFalse(t.is_alive())

        self.assertEqual(errors, [])
        self.assertEqual(len(self.store.rows), access.PUBLIC_DOOR_SEAL_CAP)
        self.assertEqual(len(self.store.lock_acquisitions), workers)
        self.assertTrue(all(in_tx for _key, in_tx in self.store.lock_acquisitions))
        # Lock key must be opaque (hashed) and never expose raw subject UUIDs.
        for lock_key, _in_tx in self.store.lock_acquisitions:
            self.assertNotIn(REPORT_1, lock_key)
            self.assertTrue(lock_key.startswith("access.seal_page:"))

        # Verify ordering: every restraint SELECT occurs AFTER pg_advisory_xact_lock.
        lock_indices = [
            i for i, (sql, _) in enumerate(self.store.executed)
            if sql.startswith("SELECT pg_advisory_xact_lock(")
        ]
        select_indices = [
            i for i, (sql, _) in enumerate(self.store.executed)
            if sql.startswith("SELECT 1 FROM spine.event_staging")
        ]
        self.assertEqual(len(lock_indices), workers)
        self.assertEqual(len(select_indices), workers)
        self.assertLess(min(lock_indices), min(select_indices))

    def test_8_db_fault_fails_open_without_leaking_tokens_and_bad_subjects_fail_before_sql(self):
        receipt = receipt_door.token(T1, REPORT_1)
        self.store.fail_on_sql_prefix = (
            "SELECT pg_advisory_xact_lock(",
            psycopg.OperationalError("fictional lock outage"),
        )
        p1, p2, p3, p4 = self._patch_receipt_door()
        with p1, p2, p3, p4, self.assertLogs("packages.spine.access", level="WARNING") as logs:
            resp = self.client.get(f"/r/{receipt}")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(self.store.rows, [])
        self.assertEqual(len(logs.output), 1)
        self.assertIn("OperationalError", logs.output[0])
        self.assertIn("GET /r/{receipt}", logs.output[0])
        self.assertNotIn(receipt, logs.output[0])
        self.assertNotIn(REPORT_1, logs.output[0])

        # Non-fictional PII in subjects (bare 10-digit number) is refused before lock/SELECT/INSERT.
        self.store.fail_on_sql_prefix = None
        self.store.executed.clear()
        ten_digit = "23456" + "78901"
        with (
            mock.patch.object(access.psycopg, "connect", side_effect=self.store.open_conn),
            self.assertLogs("packages.spine.access", level="WARNING") as pii_logs,
        ):
            access.seal_page(
                "GET /r/{receipt}",
                tenant_id=T1,
                subjects={"report": [ten_digit]},
            )
        self.assertEqual(self.store.rows, [])
        self.assertIn("Refused", pii_logs.output[0])
        self.assertNotIn(ten_digit, pii_logs.output[0])
        self.assertFalse(
            any("pg_advisory_xact_lock" in sql or "event_staging" in sql
                for sql, _ in self.store.executed),
            "PII subject must be refused before lock or staging query",
        )

    def test_9_pg18_schema_indexes_grants_tenancy_and_actor_pin_verify_statically(self):
        # 1. Verify referenced table, columns, index, and spine_app grants exist in migrations.
        m0002 = (REPO_ROOT / "db/migrations/0002_sealed_store.sql").read_text(encoding="utf-8")
        m0013 = (REPO_ROOT / "db/migrations/0013_triage_floor.sql").read_text(encoding="utf-8")
        m0116 = (REPO_ROOT / "db/migrations/0116_the_role_that_rls_binds.sql").read_text(encoding="utf-8")
        m0131 = (REPO_ROOT / "db/migrations/0131_a_staged_event_is_kept.sql").read_text(encoding="utf-8")

        self.assertIn("CREATE TABLE spine.event_staging", m0002)
        for col in ("tenant_id", "card_id", "literal", "payload", "created_at", "folded"):
            self.assertRegex(m0002, rf"\b{col}\b")
        self.assertIn("ON spine.event_staging (tenant_id, literal, card_id)", m0013)
        self.assertIn("GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA spine TO spine_app;", m0116)
        self.assertIn("CREATE TRIGGER staging_rows_are_kept", m0131)

        # 2. Verify test_tenancy_guard static teeth on packages/spine/access.py.
        access_src = (REPO_ROOT / "packages/spine/access.py").read_text(encoding="utf-8")
        self.assertEqual(
            test_tenancy_guard._unscoped_statements(access_src, "access.py"),
            [],
        )
        self.assertIn("assert_session_tenant(cur, tenant_id)", access_src)

        # Verify Tooth 3: no private GUC/current_tenant reads in non-docstring SQL strings.
        tree = ast.parse(access_src)
        docs = {
            ast.get_docstring(n, clean=False)
            for n in ast.walk(tree)
            if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
        }
        non_doc_strings = [
            n.value for n in ast.walk(tree)
            if isinstance(n, ast.Constant)
            and isinstance(n.value, str)
            and n.value not in docs
        ]
        self.assertFalse(
            any("current_setting('app.tenant_id'" in s or "spine.current_tenant()" in s
                for s in non_doc_strings)
        )
        # Verify test_human_act_actor exact "human" mention count pin (2) for access.py.
        self.assertEqual(
            sum(1 for s in non_doc_strings if s == "human"),
            2,
        )

        # 3. Verify cap & window constants stay strictly positive and within <= 24h & < 50.
        self.assertIs(type(access.PUBLIC_DOOR_SEAL_CAP), int)
        self.assertIs(type(access.PUBLIC_DOOR_SEAL_WINDOW_SECONDS), int)
        self.assertGreaterEqual(access.PUBLIC_DOOR_SEAL_CAP, 10)
        self.assertLess(access.PUBLIC_DOOR_SEAL_CAP, 50)
        self.assertGreater(access.PUBLIC_DOOR_SEAL_WINDOW_SECONDS, 0)
        self.assertLessEqual(access.PUBLIC_DOOR_SEAL_WINDOW_SECONDS, 86_400)


if __name__ == "__main__":
    unittest.main()
