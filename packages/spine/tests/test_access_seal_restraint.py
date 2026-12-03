"""No-DB witnesses for the public-door per-read access seal restraint (#1433).

Drives `GET /r/{receipt}`, `POST /r/{receipt}`, `GET /ask/{token}`, and
`access.seal_page` against a stateful in-memory PostgreSQL staging fake with an
explicit virtual clock (never wall clock). Every identifier and word here is
fictional.
"""
from datetime import datetime, timedelta, timezone
from importlib import import_module
import json
import os
import pathlib
import re
import unittest
from unittest.mock import MagicMock, patch

import psycopg
from fastapi.testclient import TestClient

from packages.spine import access, record_requests
from packages.spine.api import ask_door, receipt_door
from packages.spine.tenancy import _canonical as _canonical_tenant
from packages.spine.tests import test_tenancy_guard

api = import_module("packages.spine.api.app")

TENANT_A = "00000000-0000-4000-8000-000000001433"
TENANT_B = "00000000-0000-4000-8000-000000001434"
CARD_A = "00000000-0000-4000-8000-000000002433"
REPORT_1 = "00000000-0000-4000-8000-000000003433"
REPORT_2 = "00000000-0000-4000-8000-000000003434"
ASK_TOKEN = "A" * 43
TIE_1 = "tie:00000000000000000000000000001433"
T0 = datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)

_INTERVAL_RE = re.compile(r"^\s*(\d+)\s+(second|minute|hour|day)s?\s*$")


def _parse_interval(spec: str) -> timedelta:
    match = _INTERVAL_RE.match(spec)
    if not match:
        raise ValueError(f"unsupported interval literal: {spec!r}")
    amount = int(match.group(1))
    unit = match.group(2)
    return {
        "second": timedelta(seconds=amount),
        "minute": timedelta(minutes=amount),
        "hour": timedelta(hours=amount),
        "day": timedelta(days=amount),
    }[unit]


class _FakeStagingStore:
    """In-memory model of `spine.event_staging` + transaction-local tenant GUC
    + `pg_advisory_xact_lock`, driven by an explicit virtual clock."""

    def __init__(self, *, now: datetime = T0):
        self.now = now
        self.rows: list[dict] = []
        self.locks: list[tuple[str, str]] = []
        self.set_config_calls: list[tuple[str, bool]] = []
        self.select_queries: list[tuple[str, tuple]] = []
        self.fail_on_select: Exception | None = None
        self.fail_on_lock: Exception | None = None

    def connect(self, _dsn: str, *, autocommit: bool = False):
        return _FakeConn(self, autocommit=autocommit)


class _FakeConn:
    def __init__(self, store: _FakeStagingStore, *, autocommit: bool):
        self.store = store
        self.autocommit = autocommit
        self.in_tx = False
        self.tenant_id: str | None = None
        self._tx_rows: list[dict] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def transaction(self):
        return _FakeTx(self)

    def cursor(self):
        return _FakeCursor(self)


class _FakeTx:
    def __init__(self, conn: _FakeConn):
        self.conn = conn

    def __enter__(self):
        self.conn.in_tx = True
        self.conn._tx_rows = []
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is None:
            self.conn.store.rows.extend(self.conn._tx_rows)
        self.conn._tx_rows = []
        self.conn.tenant_id = None
        self.conn.in_tx = False
        return False


class _FakeCursor:
    def __init__(self, conn: _FakeConn):
        self.conn = conn
        self._result: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=()):
        norm = " ".join(sql.split())
        if norm.startswith("SELECT set_config('app.tenant_id',"):
            is_local = "true)" in norm
            if is_local and not self.conn.in_tx:
                raise RuntimeError("transaction-local set_config outside transaction")
            self.conn.tenant_id = params[0]
            self.conn.store.set_config_calls.append((params[0], is_local))
            self._result = [(params[0],)]
            return
        if norm == "SELECT spine.current_tenant()":
            self._result = [(self.conn.tenant_id,)]
            return
        if "pg_advisory_xact_lock" in norm:
            if not self.conn.in_tx:
                raise RuntimeError("pg_advisory_xact_lock requires an active transaction")
            if self.conn.store.fail_on_lock is not None:
                raise self.conn.store.fail_on_lock
            self.conn.store.locks.append((params[0], params[1]))
            self._result = [(None,)]
            return
        if norm.startswith("SELECT ") and "FROM spine.event_staging" in norm:
            if not self.conn.in_tx:
                raise RuntimeError("restraint read must share transaction with advisory lock")
            if self.conn.store.fail_on_select is not None:
                raise self.conn.store.fail_on_select
            self.conn.store.select_queries.append((norm, tuple(params)))
            (tenant_id, literal, window_spec, route,
             subjects_json, limit) = params
            cutoff = self.conn.store.now - _parse_interval(window_spec)
            want_subjects = json.loads(subjects_json)
            visible = self.conn.store.rows + self.conn._tx_rows
            matched = [
                row for row in visible
                if _canonical_tenant(row["tenant_id"]) == _canonical_tenant(tenant_id)
                and row["literal"] == literal
                and row["card_id"] is None
                and row["created_at"] >= cutoff
                and row["payload"].get("route") == route
                and row["payload"].get("subjects") == want_subjects
            ]
            if norm.startswith("SELECT count(*)"):
                self._result = [(min(len(matched), limit),)]
            else:
                self._result = [(1,) for _ in matched[:limit]]
            return
        if norm.startswith("INSERT INTO spine.event_staging"):
            tenant_id, card_id, literal, body = params
            row = {
                "tenant_id": tenant_id,
                "card_id": card_id,
                "literal": literal,
                "payload": json.loads(body),
                "created_at": self.conn.store.now,
            }
            if self.conn.in_tx:
                self.conn._tx_rows.append(row)
            else:
                self.conn.store.rows.append(row)
            self._result = []
            return
        raise AssertionError(f"unexpected SQL in fake staging store: {norm}")

    def fetchone(self):
        return self._result[0] if self._result else None

    def fetchall(self):
        return list(self._result)


class PublicDoorSealRestraintTest(unittest.TestCase):
    def setUp(self):
        self.store = _FakeStagingStore(now=T0)
        self.read_conn = MagicMock()
        self.enterContext(patch.dict(os.environ, {
            "SPINE_TENANT_ID": TENANT_A,
            "SPINE_DATABASE_URL": "fictional-db",
            "SPINE_SESSION_SECRET": "fictional-test-seed-1433",
        }))
        self.enterContext(patch.object(
            access.psycopg, "connect", side_effect=self.store.connect))
        self.client = self.enterContext(
            TestClient(api.app, raise_server_exceptions=False))

    def test_public_doors_cap_repeated_fetches_under_fifty_and_keep_lifecycle_fetches_sealed(self):
        # Must stay >= 7 so a reporter's 7-step report-to-close receipt
        # lifecycle (test_member_door) seals every step, and < 50 so a
        # 50-fetch loop (test_access_seal_attack_1105::test_7) is bounded.
        self.assertGreaterEqual(access.PUBLIC_READ_SEAL_LIMIT, 7)
        self.assertLess(access.PUBLIC_READ_SEAL_LIMIT, 50)
        receipt = receipt_door.token(TENANT_A, REPORT_1)
        status = receipt_door.Status("received", CARD_A, None, None)

        with (patch.object(api, "_conn") as receipt_conn,
              patch.object(receipt_door, "status", return_value=status),
              patch.object(ask_door, "_conn") as ask_conn,
              patch.object(record_requests, "fictional", return_value=True),
              patch.object(record_requests, "her_state",
                           return_value=("REF-1433", "waiting", TIE_1))):
            receipt_conn.return_value.__enter__.return_value = self.read_conn
            ask_conn.return_value.__enter__.return_value = self.read_conn

            for i in range(50):
                resp = self.client.get(f"/r/{receipt}")
                self.assertEqual(resp.status_code, 200)
                if i < access.PUBLIC_READ_SEAL_LIMIT:
                    self.assertEqual(len(self.store.rows), i + 1)
                else:
                    self.assertEqual(len(self.store.rows),
                                     access.PUBLIC_READ_SEAL_LIMIT)

            receipt_rows = len(self.store.rows)
            for _ in range(50):
                resp = self.client.get(f"/ask/{ASK_TOKEN}")
                self.assertEqual(resp.status_code, 200)
            ask_rows = len(self.store.rows) - receipt_rows

        self.assertEqual(receipt_rows, access.PUBLIC_READ_SEAL_LIMIT)
        self.assertEqual(ask_rows, access.PUBLIC_READ_SEAL_LIMIT)
        self.assertEqual(len(self.store.locks), 100)
        self.assertTrue(all(is_local for _t, is_local in self.store.set_config_calls),
                        "set_config must be transaction-local (true)")

    def test_seven_step_lifecycle_seals_every_fetch_and_eleventh_fetch_skips(self):
        receipt = receipt_door.token(TENANT_A, REPORT_1)
        status = receipt_door.Status("received", CARD_A, None, None)
        with (patch.object(api, "_conn") as receipt_conn,
              patch.object(receipt_door, "status", return_value=status)):
            receipt_conn.return_value.__enter__.return_value = self.read_conn
            for step in range(1, 11):
                before = len(self.store.rows)
                resp = self.client.get(f"/r/{receipt}")
                self.assertEqual(resp.status_code, 200)
                self.assertEqual(len(self.store.rows) - before, 1,
                                 f"fetch #{step} should still stage one access seal")
            before_eleventh = len(self.store.rows)
            resp = self.client.get(f"/r/{receipt}")
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(len(self.store.rows), before_eleventh,
                             "fetch #11 should skip staging after reaching limit 10")

    def test_canonical_tenant_uuid_forms_share_one_advisory_lock_and_cap(self):
        hyphenated = TENANT_A
        uppercase = TENANT_A.upper()
        hyphenless = TENANT_A.replace("-", "")
        variants = (hyphenated, uppercase, hyphenless)
        for idx in range(access.PUBLIC_READ_SEAL_LIMIT + 3):
            access.seal_page("GET /r/{receipt}",
                             tenant_id=variants[idx % len(variants)],
                             subjects={"report": [REPORT_1]})
        self.assertEqual(len(self.store.rows), access.PUBLIC_READ_SEAL_LIMIT)
        self.assertEqual(len(set(self.store.locks)), 1,
                         f"UUID format variants produced distinct locks: {self.store.locks}")

    def test_second_fetch_still_reaches_stage_and_fails_open_like_W11(self):
        receipt = receipt_door.token(TENANT_A, REPORT_1)
        status = receipt_door.Status("received", CARD_A, None, None)
        with (patch.object(api, "_conn") as receipt_conn,
              patch.object(receipt_door, "status", return_value=status)):
            receipt_conn.return_value.__enter__.return_value = self.read_conn
            first = self.client.get(f"/r/{receipt}")
            self.assertEqual(first.status_code, 200)
            self.assertEqual(len(self.store.rows), 1)
            with (patch.object(access, "stage",
                               side_effect=psycopg.OperationalError("fictional")),
                  self.assertLogs("packages.spine.access", level="WARNING") as logs):
                second = self.client.get(f"/r/{receipt}")
        self.assertEqual((second.status_code, second.content),
                         (first.status_code, first.content))
        self.assertEqual(len(self.store.rows), 1)
        self.assertEqual(len(logs.output), 1)
        self.assertIn("OperationalError", logs.output[0])
        for secret in (receipt, REPORT_1, TENANT_A):
            self.assertNotIn(secret, logs.output[0])

    def test_different_subject_route_or_tenant_is_not_blocked_by_cap(self):
        for _ in range(access.PUBLIC_READ_SEAL_LIMIT + 3):
            access.seal_page("GET /r/{receipt}", tenant_id=TENANT_A,
                             subjects={"report": [REPORT_1]})
        self.assertEqual(len(self.store.rows), access.PUBLIC_READ_SEAL_LIMIT)

        # Different report subject on same route still seals.
        access.seal_page("GET /r/{receipt}", tenant_id=TENANT_A,
                         subjects={"report": [REPORT_2]})
        self.assertEqual(len(self.store.rows), access.PUBLIC_READ_SEAL_LIMIT + 1)

        # Different route (POST /r/{receipt}) on same report still seals.
        access.seal_page("POST /r/{receipt}", tenant_id=TENANT_A,
                         subjects={"report": [REPORT_1]})
        self.assertEqual(len(self.store.rows), access.PUBLIC_READ_SEAL_LIMIT + 2)

        # Different tenant on same route + subject still seals.
        access.seal_page("GET /r/{receipt}", tenant_id=TENANT_B,
                         subjects={"report": [REPORT_1]})
        self.assertEqual(len(self.store.rows), access.PUBLIC_READ_SEAL_LIMIT + 3)

    def test_non_canonical_subject_ordering_and_duplicates_share_cap_and_lock(self):
        variants = (
            {"report": [REPORT_2, REPORT_1], "notice": ["n-2", "n-1"]},
            {"notice": ["n-1", "n-2", "n-1"], "report": [REPORT_1, REPORT_2]},
            {"report": [REPORT_1, REPORT_1, REPORT_2], "notice": ["n-2", "n-1"]},
        )
        for idx in range(access.PUBLIC_READ_SEAL_LIMIT + 4):
            access.seal_page("GET /r/{receipt}", tenant_id=TENANT_A,
                             subjects=variants[idx % len(variants)])
        self.assertEqual(len(self.store.rows), access.PUBLIC_READ_SEAL_LIMIT)
        self.assertEqual(len(set(self.store.locks)), 1,
                         f"non-canonical shapes produced distinct locks: {self.store.locks}")

    def test_scrubbed_empty_subjects_are_bounded_independently_of_active_ties(self):
        for _ in range(access.PUBLIC_READ_SEAL_LIMIT + 5):
            access.seal_page("GET /ask/{token}", tenant_id=TENANT_A,
                             subjects={})
        self.assertEqual(len(self.store.rows), access.PUBLIC_READ_SEAL_LIMIT)
        access.seal_page("GET /ask/{token}", tenant_id=TENANT_A,
                         subjects={"record_request": [TIE_1]})
        self.assertEqual(len(self.store.rows), access.PUBLIC_READ_SEAL_LIMIT + 1)

    def test_window_expiry_allows_sealing_again_after_window_passes(self):
        for _ in range(access.PUBLIC_READ_SEAL_LIMIT + 2):
            access.seal_page("GET /r/{receipt}", tenant_id=TENANT_A,
                             subjects={"report": [REPORT_1]})
        self.assertEqual(len(self.store.rows), access.PUBLIC_READ_SEAL_LIMIT)

        # Still inside the 1-hour window: suppressed.
        self.store.now = T0 + timedelta(minutes=59)
        access.seal_page("GET /r/{receipt}", tenant_id=TENANT_A,
                         subjects={"report": [REPORT_1]})
        self.assertEqual(len(self.store.rows), access.PUBLIC_READ_SEAL_LIMIT)

        # Past the 1-hour window: sealing resumes.
        self.store.now = T0 + timedelta(minutes=61)
        access.seal_page("GET /r/{receipt}", tenant_id=TENANT_A,
                         subjects={"report": [REPORT_1]})
        self.assertEqual(len(self.store.rows), access.PUBLIC_READ_SEAL_LIMIT + 1)

    def test_fail_open_when_restraint_query_or_lock_fails(self):
        receipt = receipt_door.token(TENANT_A, REPORT_1)
        status = receipt_door.Status("received", CARD_A, None, None)
        with (patch.object(api, "_conn") as receipt_conn,
              patch.object(receipt_door, "status", return_value=status)):
            receipt_conn.return_value.__enter__.return_value = self.read_conn
            baseline = self.client.get(f"/r/{receipt}")
            self.assertEqual(baseline.status_code, 200)

            for attr in ("fail_on_select", "fail_on_lock"):
                with self.subTest(fault=attr):
                    setattr(self.store, attr,
                            psycopg.OperationalError("fictional restraint outage"))
                    try:
                        with self.assertLogs("packages.spine.access",
                                             level="WARNING") as logs:
                            resp = self.client.get(f"/r/{receipt}")
                    finally:
                        setattr(self.store, attr, None)
                    self.assertEqual((resp.status_code, resp.content),
                                     (baseline.status_code, baseline.content))
                    self.assertEqual(len(logs.output), 1)
                    self.assertEqual(
                        logs.records[0].getMessage(),
                        "access seal failed (OperationalError) on GET /r/{receipt}")
                    for secret in (receipt, REPORT_1, TENANT_A):
                        self.assertNotIn(secret, logs.output[0])

    def test_unclassified_route_refuses_and_logs_without_staging(self):
        with self.assertLogs("packages.spine.access", level="WARNING") as logs:
            access.seal_page("GET /healthz", tenant_id=TENANT_A,
                             subjects={"report": [REPORT_1]})
        self.assertEqual(self.store.rows, [])
        self.assertEqual(self.store.locks, [])
        self.assertEqual(
            logs.records[0].getMessage(),
            "access seal failed (Refused) on GET /healthz")

    def test_tenancy_guard_static_checks_accept_access_module(self):
        access_path = (pathlib.Path(__file__).resolve().parents[1]
                       / "access.py")
        src = access_path.read_text(encoding="utf-8")
        self.assertEqual(
            test_tenancy_guard._unscoped_statements(src, "access.py"), [],
            "packages/spine/access.py must not contain any unscoped tenant SQL")
        self.assertIn("assert_session_tenant(cur, tenant_id)", src)


if __name__ == "__main__":
    unittest.main()
