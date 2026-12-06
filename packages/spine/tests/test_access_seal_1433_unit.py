"""Zero-DB unit tests for #1433: public-link access-seal restraint.

Drives the real FastAPI app (receipt door, ask door, and console ledger) and
`packages.spine.access.seal_page` against a faithful in-memory PostgreSQL
staging fake with transaction-scoped advisory locking, RLS tenant isolation,
and an injected virtual clock (never wall clock).

Kill table (every failure mode refused by this module):
  K1  GET /r/{receipt} loop (50 fetches) appends a permanent row per fetch
      instead of bounding to PAGE_SEAL_LIMIT (10) while still serving HTTP 200
      for all 50 fetches and sealing each of the first 10 reads.
  K2  GET /ask/{token} loop (50 fetches, pre-scrub with #528 commitment tie)
      appends a permanent row per fetch instead of bounding to PAGE_SEAL_LIMIT
      while serving HTTP 200 and leaking neither token nor words.
  K3  GET /ask/{token} loop after scrub (tie=None, subjects={}, count=0)
      appends a permanent row per fetch instead of bounding to PAGE_SEAL_LIMIT.
  K4  POST /r/{receipt} loop (422 status redisplay) or un-anchored appeal
      GET /r/{appeal_receipt} loop appends unbounded rows, or POST /r/{receipt}
      shares/exhausts GET /r/{receipt}'s bucket.
  K5  Exhausting PAGE_SEAL_LIMIT on one link/subject suppresses sealing for a
      distinct token/subject on the same route.
  K6  Sliding window fails to hold before expiry, fails to re-open after
      PAGE_SEAL_WINDOW_SECONDS elapses on the injected clock, exceeds 24h, or
      is bypassed when prior rows are marked folded=True.
  K7  Authenticated console reads (GET /api/console/cards/{card_id}/ledger)
      are wrongly restrained by the public-link cap.
  K8  Refused/failed fetches (404 bad link, 503 outage, OperationalError during
      seal write, refused route/PII subject) stage rows, withhold the page,
      leak secrets in warnings, or consume cap budget.
  K9  Exhausting the cap on tenant T1 suppresses sealing on tenant T2, or
      _page_seal_under_cap fails to enforce assert_session_tenant.
  K10 Concurrent fetches (30 threads with deliberate check-then-insert overlap)
      exceed PAGE_SEAL_LIMIT without advisory-lock serialization, or leak an
      advisory lock after transaction completion/rollback.
  K11 Unsorted/duplicate subjects fragment into multiple cap buckets, or a
      naive (tz-unaware) clock datetime is accepted silently.
"""
from __future__ import annotations

import contextlib
import json
import os
import re
import threading
import time
import unittest
from datetime import datetime, timedelta, timezone
from importlib import import_module
from unittest.mock import MagicMock, patch

import psycopg
from fastapi.testclient import TestClient

from packages.spine import access, appeal, record_requests
from packages.spine.api import ask_door, receipt_door, session

api = import_module("packages.spine.api.app")

T1 = "00000000-0000-4000-8000-000000001431"
T2 = "00000000-0000-4000-8000-000000001432"
CARD_1 = "00000000-0000-4000-8000-0000000014c1"
CARD_2 = "00000000-0000-4000-8000-0000000014c2"
REPORT_1 = "00000000-0000-4000-8000-0000000014a1"
REPORT_2 = "00000000-0000-4000-8000-0000000014a2"
APPEAL_1 = "00000000-0000-4000-8000-0000000014b1"
REQ_1 = "00000000-0000-4000-8000-0000000014d1"
REQ_2 = "00000000-0000-4000-8000-0000000014d2"
OPERATOR = "00000000-0000-4000-8000-0000000014e1"
HANDLE = "fictional-seat-1433"
ASK_TOKEN_1 = "A" * 43
ASK_TOKEN_2 = "B" * 43
ASK_SALT_1 = b"\x11" * 32
ASK_SALT_2 = b"\x22" * 32
SENTINEL_WORDS = "zq-fictional-words-1433"
BASE_TIME = datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)


class _VirtualClock:
    """Deterministic UTC clock (never wall clock)."""

    def __init__(self, start: datetime = BASE_TIME):
        self.current = start

    def __call__(self) -> datetime:
        return self.current

    def advance(self, seconds: int) -> datetime:
        self.current = self.current + timedelta(seconds=seconds)
        return self.current


class _FakeStagingDB:
    """In-memory PostgreSQL fake for `spine.event_staging` + advisory xact locks.

    Enforces:
      - per-connection `app.tenant_id` GUC (local or session)
      - RLS filtering on `spine.event_staging` reads (`tenant_id == session_tenant`)
      - `pg_advisory_xact_lock(hashtextextended(%s, 0))` with real per-key
        `threading.Lock`, released automatically on transaction commit/rollback
      - transactional buffering on INSERT (discarded on rollback)
      - `created_at` stamped from the injected `_VirtualClock`
      - optional fault injection & concurrency hook between SELECT and INSERT
    """

    def __init__(self, clock: _VirtualClock):
        self.clock = clock
        self._meta = threading.Lock()
        self._advisory_locks: dict[str, threading.Lock] = {}
        self.held_advisory: dict[str, int] = {}
        self.lock_acquisitions: list[str] = []
        self.rows: list[dict] = []
        self.fail_on_insert: Exception | None = None
        self.fail_on_select: Exception | None = None
        self.after_select_hook = None
        self.enforce_advisory_locks = True

    def _get_lock(self, key: str) -> threading.Lock:
        with self._meta:
            lock = self._advisory_locks.get(key)
            if lock is None:
                lock = threading.Lock()
                self._advisory_locks[key] = lock
            return lock

    def open_session(self, *_args, **_kwargs) -> "_FakeConn":
        return _FakeConn(self)

    def fold_all(self) -> None:
        with self._meta:
            for row in self.rows:
                row["folded"] = True

    def access_rows(self, *, tenant_id: str | None = None,
                    route: str | None = None) -> list[dict]:
        with self._meta:
            out = list(self.rows)
        if tenant_id is not None:
            out = [r for r in out if r["tenant_id"] == tenant_id]
        if route is not None:
            out = [r for r in out if r["payload"].get("route") == route]
        return out


class _FakeConn:
    def __init__(self, db: _FakeStagingDB):
        self.db = db
        self.session_tenant: str | None = None
        self.tx_tenant: str | None = None
        self.in_tx = False
        self._tx_locks: list[tuple[str, threading.Lock]] = []
        self._tx_pending: list[dict] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.in_tx:
            self._rollback()
        return False

    @contextlib.contextmanager
    def transaction(self):
        self.in_tx = True
        self.tx_tenant = self.session_tenant
        self._tx_locks = []
        self._tx_pending = []
        try:
            yield self
        except BaseException:
            self._rollback()
            raise
        else:
            self._commit()

    def _commit(self):
        try:
            with self.db._meta:
                self.db.rows.extend(self._tx_pending)
            self._tx_pending = []
        finally:
            self._release_locks()
            self.in_tx = False
            self.tx_tenant = None

    def _rollback(self):
        self._tx_pending = []
        self._release_locks()
        self.in_tx = False
        self.tx_tenant = None

    def _release_locks(self):
        for key, lock in reversed(self._tx_locks):
            with self.db._meta:
                self.db.held_advisory[key] = self.db.held_advisory.get(key, 1) - 1
                if self.db.held_advisory[key] <= 0:
                    self.db.held_advisory.pop(key, None)
            lock.release()
        self._tx_locks = []

    def current_tenant(self) -> str | None:
        return self.tx_tenant if self.in_tx else self.session_tenant

    @contextlib.contextmanager
    def cursor(self):
        yield _FakeCursor(self)


class _FakeCursor:
    def __init__(self, conn: _FakeConn):
        self.conn = conn
        self._result: list[tuple] = []

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        self._result = []
        if q.startswith("SELECT set_config('app.tenant_id'"):
            tenant_id = params[0]
            if ", true)" in q and self.conn.in_tx:
                self.conn.tx_tenant = tenant_id
            else:
                self.conn.session_tenant = tenant_id
                if self.conn.in_tx:
                    self.conn.tx_tenant = tenant_id
            self._result = [(tenant_id,)]
            return
        if q == "SELECT spine.current_tenant()":
            self._result = [(self.conn.current_tenant(),)]
            return
        if "pg_advisory_xact_lock(" in q:
            if not self.conn.in_tx:
                raise AssertionError("pg_advisory_xact_lock must run inside a transaction")
            key = str(params[0])
            with self.conn.db._meta:
                self.conn.db.lock_acquisitions.append(key)
            if self.conn.db.enforce_advisory_locks:
                lock = self.conn.db._get_lock(key)
                lock.acquire()
                with self.conn.db._meta:
                    self.conn.db.held_advisory[key] = self.conn.db.held_advisory.get(key, 0) + 1
                self.conn._tx_locks.append((key, lock))
            self._result = [(None,)]
            return
        if q.startswith("SELECT 1 FROM spine.event_staging"):
            if self.conn.db.fail_on_select is not None:
                raise self.conn.db.fail_on_select
            tenant_id, literal, route, subjects_json, now_param, window_secs, limit = params
            want_subjects = json.loads(subjects_json)
            eff_now = now_param if now_param is not None else self.conn.db.clock()
            cutoff = eff_now - timedelta(seconds=window_secs)
            session_tenant = self.conn.current_tenant()
            with self.conn.db._meta:
                snapshot = list(self.conn.db.rows) + list(self.conn._tx_pending)
            matched = []
            for row in snapshot:
                # FORCE RLS: session tenant must match row tenant.
                if session_tenant is None or row["tenant_id"] != session_tenant:
                    continue
                if (row["tenant_id"] == tenant_id
                        and row["literal"] == literal
                        and row["card_id"] is None
                        and row["payload"].get("route") == route
                        and row["payload"].get("subjects") == want_subjects
                        and row["created_at"] >= cutoff):
                    matched.append((1,))
                    if len(matched) >= limit:
                        break
            self._result = matched
            hook = self.conn.db.after_select_hook
            if hook is not None:
                hook()
            return
        if q.startswith("INSERT INTO spine.event_staging"):
            if self.conn.db.fail_on_insert is not None:
                raise self.conn.db.fail_on_insert
            tenant_id, card_id, literal, body = params
            row = {
                "tenant_id": tenant_id,
                "card_id": card_id,
                "literal": literal,
                "payload": json.loads(body),
                "created_at": self.conn.db.clock(),
                "folded": False,
            }
            if self.conn.in_tx:
                self.conn._tx_pending.append(row)
            else:
                with self.conn.db._meta:
                    self.conn.db.rows.append(row)
            return
        raise AssertionError(f"unexpected SQL in fake staging DB: {q}")

    def fetchone(self):
        return self._result[0] if self._result else None

    def fetchall(self):
        return list(self._result)


class PublicLinkSealRestraintTests(unittest.TestCase):
    def setUp(self):
        self.clock = _VirtualClock(BASE_TIME)
        self.db = _FakeStagingDB(self.clock)
        self.enterContext(patch.dict(os.environ, {
            "SPINE_TENANT_ID": T1,
            "SPINE_DATABASE_URL": "fictional-db-1433",
            "SPINE_SESSION_SECRET": "fictional-secret-1433",
        }))
        self.enterContext(patch.object(
            access.psycopg, "connect", side_effect=self.db.open_session))
        self.client = self.enterContext(
            TestClient(api.app, raise_server_exceptions=False))

    def _patch_receipt_read(self, *, status_map=None, appeal_map=None):
        status_map = status_map or {}
        appeal_map = appeal_map or {}
        fake_read_conn = MagicMock()
        read_cm = patch.object(api, "_conn")
        self.enterContext(read_cm).return_value.__enter__.return_value = fake_read_conn
        self.enterContext(patch.object(
            receipt_door, "status",
            side_effect=lambda _conn, _t, rid: status_map.get(rid)))
        self.enterContext(patch.object(
            receipt_door, "appeal_said",
            side_effect=lambda _conn, _t, aid: appeal_map.get(aid)))

    def _patch_ask_read(self, state_map: dict):
        fake_ask_conn = MagicMock()
        ask_cm = patch.object(ask_door, "_conn")
        self.enterContext(ask_cm).return_value.__enter__.return_value = fake_ask_conn
        self.enterContext(patch.object(
            record_requests, "fictional", return_value=True))
        self.enterContext(patch.object(
            record_requests, "her_state",
            side_effect=lambda _conn, *, tenant_id, token, with_tie=False: state_map.get(token)))

    # ── K1 · receipt door loop bound ────────────────────────────────────────
    def test_K1_receipt_fetch_loop_bounds_permanent_rows_and_serves_every_fetch(self):
        receipt = receipt_door.token(T1, REPORT_1)
        self._patch_receipt_read(status_map={
            REPORT_1: receipt_door.Status("received", CARD_1, None, None),
        })
        first_body = None
        seen_counts = []
        for i in range(1, 51):
            r = self.client.get(f"/r/{receipt}")
            self.assertEqual(r.status_code, 200, f"fetch {i} was withheld")
            if first_body is None:
                first_body = r.content
            else:
                self.assertEqual(r.content, first_body)
            seen_counts.append(
                len(self.db.access_rows(tenant_id=T1, route="GET /r/{receipt}")))
        rows = self.db.access_rows(tenant_id=T1, route="GET /r/{receipt}")
        self.assertLess(len(rows), 50,
                        f"one permanent row per fetch on GET /r/{{receipt}}: {len(rows)}")
        self.assertEqual(len(rows), access.PAGE_SEAL_LIMIT)
        self.assertEqual(
            seen_counts, [min(i, access.PAGE_SEAL_LIMIT) for i in range(1, 51)])
        for row in rows:
            self.assertEqual(row["literal"], access.MEMBER_VIEW)
            self.assertIsNone(row["card_id"])
            self.assertEqual(row["payload"]["subjects"], {"report": [REPORT_1]})
            self.assertEqual(row["payload"]["count"], 1)
            self.assertIsNone(row["payload"]["seat"])
            self.assertEqual(row["payload"]["_actor"],
                             {"type": "system_job", "ref": "receipt_door"})
            self.assertNotIn(receipt, json.dumps(row["payload"]))

    # ── K2 · ask door pre-scrub loop bound ──────────────────────────────────
    def test_K2_ask_fetch_loop_bounds_permanent_rows_and_preserves_commitment_only(self):
        tie = record_requests.seal_ref(ASK_SALT_1, T1, REQ_1)
        self._patch_ask_read({
            ASK_TOKEN_1: ("REQ-1433", "waiting", tie),
        })
        seen_counts = []
        for i in range(1, 51):
            r = self.client.get(f"/ask/{ASK_TOKEN_1}")
            self.assertEqual(r.status_code, 200, f"ask fetch {i} failed")
            seen_counts.append(
                len(self.db.access_rows(tenant_id=T1, route="GET /ask/{token}")))
        rows = self.db.access_rows(tenant_id=T1, route="GET /ask/{token}")
        self.assertLess(len(rows), 50,
                        f"one permanent row per fetch on GET /ask/{{token}}: {len(rows)}")
        self.assertEqual(len(rows), access.PAGE_SEAL_LIMIT)
        self.assertEqual(
            seen_counts, [min(i, access.PAGE_SEAL_LIMIT) for i in range(1, 51)])
        for row in rows:
            raw = json.dumps(row["payload"])
            self.assertEqual(row["payload"]["subjects"], {"record_request": [tie]})
            self.assertEqual(row["payload"]["count"], 1)
            self.assertEqual(row["payload"]["_actor"],
                             {"type": "system_job", "ref": "ask_door"})
            self.assertNotIn(ASK_TOKEN_1, raw)
            self.assertNotIn(REQ_1, raw)
            self.assertNotIn(SENTINEL_WORDS, raw)

    # ── K3 · ask door post-scrub loop bound ─────────────────────────────────
    def test_K3_scrubbed_ask_fetch_loop_bounds_permanent_rows_without_retying(self):
        self._patch_ask_read({
            ASK_TOKEN_1: ("REQ-1433", "waiting", None),
        })
        for _ in range(50):
            self.assertEqual(self.client.get(f"/ask/{ASK_TOKEN_1}").status_code, 200)
        rows = self.db.access_rows(tenant_id=T1, route="GET /ask/{token}")
        self.assertEqual(len(rows), access.PAGE_SEAL_LIMIT)
        for row in rows:
            self.assertEqual(row["payload"]["subjects"], {})
            self.assertEqual(row["payload"]["count"], 0)
            self.assertNotIn(ASK_TOKEN_1, json.dumps(row["payload"]))

    # ── K4 · POST /r/{receipt} and appeal receipt loops ─────────────────────
    def test_K4_post_receipt_and_appeal_receipt_loops_are_bounded_and_route_isolated(self):
        receipt = receipt_door.token(T1, REPORT_1)
        appeal_receipt = receipt_door.token(T1, APPEAL_1, receipt_door.APPEAL_DOMAIN)
        self._patch_receipt_read(
            status_map={REPORT_1: receipt_door.Status("received", CARD_1, None, None)},
            appeal_map={APPEAL_1: appeal.HELD},
        )
        # Exhaust GET /r/{receipt} first.
        for _ in range(25):
            self.assertEqual(self.client.get(f"/r/{receipt}").status_code, 200)
        self.assertEqual(len(self.db.access_rows(tenant_id=T1, route="GET /r/{receipt}")),
                         access.PAGE_SEAL_LIMIT)

        # POST /r/{receipt} (422 status redisplay) has its own route bucket and is bounded.
        for _ in range(25):
            r = self.client.post(f"/r/{receipt}", data={"why": "   "})
            self.assertEqual(r.status_code, 422)
        self.assertEqual(len(self.db.access_rows(tenant_id=T1, route="POST /r/{receipt}")),
                         access.PAGE_SEAL_LIMIT)

        # Un-anchored appeal GET /r/{appeal_receipt} has its own subject bucket and is bounded.
        for _ in range(25):
            self.assertEqual(self.client.get(f"/r/{appeal_receipt}").status_code, 200)
        appeal_rows = [
            r for r in self.db.access_rows(tenant_id=T1, route="GET /r/{receipt}")
            if r["payload"]["subjects"] == {"appeal": [APPEAL_1]}
        ]
        self.assertEqual(len(appeal_rows), access.PAGE_SEAL_LIMIT)

    # ── K5 · distinct tokens/subjects do not starve each other ──────────────
    def test_K5_distinct_tokens_have_independent_seal_caps(self):
        receipt_1 = receipt_door.token(T1, REPORT_1)
        receipt_2 = receipt_door.token(T1, REPORT_2)
        self._patch_receipt_read(status_map={
            REPORT_1: receipt_door.Status("received", CARD_1, None, None),
            REPORT_2: receipt_door.Status("received", CARD_2, None, None),
        })
        for _ in range(30):
            self.assertEqual(self.client.get(f"/r/{receipt_1}").status_code, 200)
        # Second receipt must still seal its full PAGE_SEAL_LIMIT.
        for _ in range(30):
            self.assertEqual(self.client.get(f"/r/{receipt_2}").status_code, 200)
        r1_rows = [
            r for r in self.db.access_rows(tenant_id=T1, route="GET /r/{receipt}")
            if r["payload"]["subjects"] == {"report": [REPORT_1]}
        ]
        r2_rows = [
            r for r in self.db.access_rows(tenant_id=T1, route="GET /r/{receipt}")
            if r["payload"]["subjects"] == {"report": [REPORT_2]}
        ]
        self.assertEqual(len(r1_rows), access.PAGE_SEAL_LIMIT)
        self.assertEqual(len(r2_rows), access.PAGE_SEAL_LIMIT)

        # Same independence for distinct /ask/{token} commitments.
        tie_1 = record_requests.seal_ref(ASK_SALT_1, T1, REQ_1)
        tie_2 = record_requests.seal_ref(ASK_SALT_2, T1, REQ_2)
        self._patch_ask_read({
            ASK_TOKEN_1: ("REQ-1", "waiting", tie_1),
            ASK_TOKEN_2: ("REQ-2", "waiting", tie_2),
        })
        for _ in range(20):
            self.assertEqual(self.client.get(f"/ask/{ASK_TOKEN_1}").status_code, 200)
        for _ in range(20):
            self.assertEqual(self.client.get(f"/ask/{ASK_TOKEN_2}").status_code, 200)
        q1_rows = [
            r for r in self.db.access_rows(tenant_id=T1, route="GET /ask/{token}")
            if r["payload"]["subjects"] == {"record_request": [tie_1]}
        ]
        q2_rows = [
            r for r in self.db.access_rows(tenant_id=T1, route="GET /ask/{token}")
            if r["payload"]["subjects"] == {"record_request": [tie_2]}
        ]
        self.assertEqual(len(q1_rows), access.PAGE_SEAL_LIMIT)
        self.assertEqual(len(q2_rows), access.PAGE_SEAL_LIMIT)

    # ── K6 · sliding window expiry & folded-row persistence (injected clock) ─
    def test_K6_window_holds_until_expiry_survives_folding_and_expires_within_24h(self):
        self.assertEqual(access.PAGE_SEAL_LIMIT, 10)
        self.assertGreater(access.PAGE_SEAL_WINDOW_SECONDS, 0)
        self.assertLessEqual(access.PAGE_SEAL_WINDOW_SECONDS, 24 * 60 * 60)

        for i in range(15):
            sealed = access.seal_page(
                "GET /r/{receipt}", tenant_id=T1,
                subjects={"report": [REPORT_1]}, now=self.clock())
            self.assertEqual(sealed, i < access.PAGE_SEAL_LIMIT)
        self.assertEqual(len(self.db.access_rows(tenant_id=T1)), access.PAGE_SEAL_LIMIT)

        # Folding staging rows must NOT reset the window cap (event_staging keeps rows).
        self.db.fold_all()
        self.assertFalse(access.seal_page(
            "GET /r/{receipt}", tenant_id=T1,
            subjects={"report": [REPORT_1]}, now=self.clock()))

        # One second before window expiry: still restrained (exact boundary >= cutoff).
        self.clock.advance(access.PAGE_SEAL_WINDOW_SECONDS - 1)
        self.assertFalse(access.seal_page(
            "GET /r/{receipt}", tenant_id=T1,
            subjects={"report": [REPORT_1]}, now=self.clock()))
        self.assertEqual(len(self.db.access_rows(tenant_id=T1)), access.PAGE_SEAL_LIMIT)

        # At exact boundary (elapsed == PAGE_SEAL_WINDOW_SECONDS): created_at >= cutoff holds.
        self.clock.advance(1)
        self.assertFalse(access.seal_page(
            "GET /r/{receipt}", tenant_id=T1,
            subjects={"report": [REPORT_1]}, now=self.clock()))

        # One second past window expiry: window re-opens and seals again.
        self.clock.advance(1)
        self.assertTrue(access.seal_page(
            "GET /r/{receipt}", tenant_id=T1,
            subjects={"report": [REPORT_1]}, now=self.clock()))
        rows = self.db.access_rows(tenant_id=T1)
        self.assertEqual(len(rows), access.PAGE_SEAL_LIMIT + 1)
        self.assertEqual(rows[-1]["payload"]["at"], self.clock().isoformat())

    # ── K7 · authenticated console reads are never restrained ───────────────
    def test_K7_authenticated_console_reads_always_seal_without_public_cap(self):
        from packages.spine.console.queue import Backlog, QueuePage
        queue_page = QueuePage(
            rows=[], total=0,
            backlog=Backlog(waiting=0, waiting_tripwire=0,
                            oldest_enqueued_at=None, waiting_deferred=0))
        directory = MagicMock()
        dcur = directory.cursor.return_value.__enter__.return_value
        dcur.fetchone.side_effect = lambda: (
            (OPERATOR, HANDLE, "Fictional Seat", "Fictional Campus")
            if dcur.execute.call_args.args[0].startswith("SELECT o.operator_id")
            else None if "operator_session_ends" in dcur.execute.call_args.args[0]
            else (T1,))
        scoped = self.enterContext(patch.object(session, "_conn"))
        scoped.return_value.__enter__.return_value = directory

        store_cm = self.enterContext(patch.object(api, "_conn"))
        store_cm.side_effect = lambda: self.db.open_session()
        self.enterContext(patch.object(api, "read_queue", return_value=queue_page))

        self.client.cookies.set(
            session.SESSION_COOKIE, session.mint_token(OPERATOR, T1))
        for _ in range(25):
            r = self.client.get("/api/console/queue")
            self.assertEqual(r.status_code, 200, r.text)
        rows = self.db.access_rows(
            tenant_id=T1, route="GET /api/console/queue")
        self.assertEqual(len(rows), 25)
        self.assertTrue(all(r["payload"]["seat"] == HANDLE for r in rows))

    # ── K8 · failed/refused fetches stage nothing and consume no budget ─────
    def test_K8_refused_and_failed_fetches_stage_nothing_and_consume_no_budget(self):
        receipt = receipt_door.token(T1, REPORT_1)
        self._patch_receipt_read(status_map={
            REPORT_1: receipt_door.Status("received", CARD_1, None, None),
        })
        # Bad/unsigned receipt and bad ask token: 404, 0 staged rows.
        for _ in range(15):
            self.assertEqual(self.client.get("/r/not-a-valid-receipt").status_code, 404)
        self._patch_ask_read({})
        for _ in range(15):
            self.assertEqual(self.client.get(f"/ask/{ASK_TOKEN_1}").status_code, 404)
        self.assertEqual(self.db.access_rows(), [])

        # Outage on status read: 503, 0 staged rows.
        with patch.object(receipt_door, "status",
                          side_effect=psycopg.OperationalError("fictional outage")):
            self.assertEqual(self.client.get(f"/r/{receipt}").status_code, 503)
        self.assertEqual(self.db.access_rows(), [])

        # Storage failure during seal_page write: page still serves 200, logs
        # warning with class + route only (no secret), rolls back, consumes no cap.
        self.db.fail_on_insert = psycopg.OperationalError(
            f"failed for {receipt} {REPORT_1}")
        with self.assertLogs("packages.spine.access", level="WARNING") as logs:
            failed = self.client.get(f"/r/{receipt}")
        self.assertEqual(failed.status_code, 200)
        self.assertEqual(len(logs.output), 1)
        self.assertIn("OperationalError", logs.output[0])
        self.assertIn("GET /r/{receipt}", logs.output[0])
        self.assertNotIn(receipt, logs.output[0])
        self.assertNotIn(REPORT_1, logs.output[0])
        self.assertEqual(self.db.access_rows(tenant_id=T1), [])
        self.assertEqual(self.db.held_advisory, {})

        # Recovering from the failure still grants the full PAGE_SEAL_LIMIT.
        self.db.fail_on_insert = None
        for _ in range(access.PAGE_SEAL_LIMIT):
            ok = self.client.get(f"/r/{receipt}")
            self.assertEqual(ok.status_code, 200)
            self.assertEqual(ok.content, failed.content)
        self.assertEqual(len(self.db.access_rows(tenant_id=T1)), access.PAGE_SEAL_LIMIT)

        # Refused route and PII subject never stage and never leak values in logs.
        bad_email = "ops@" + "realcampus.org"
        with self.assertLogs("packages.spine.access", level="WARNING") as logs:
            self.assertFalse(access.seal_page(
                "GET /healthz", tenant_id=T1, subjects={"report": [REPORT_1]}))
            self.assertFalse(access.seal_page(
                "GET /r/{receipt}", tenant_id=T1, subjects={"report": [bad_email]}))
        self.assertEqual(len(logs.output), 2)
        for line in logs.output:
            self.assertIn("Refused", line)
            self.assertNotIn(bad_email, line)

    # ── K9 · tenant isolation & session tenant guard ────────────────────────
    def test_K9_tenant_boundaries_and_session_tenant_guard_are_enforced(self):
        # Exhaust T1 on scrubbed ask subject ({}) and report subject.
        for _ in range(20):
            access.seal_page("GET /ask/{token}", tenant_id=T1, subjects={},
                             now=self.clock())
            access.seal_page("GET /r/{receipt}", tenant_id=T1,
                             subjects={"report": [REPORT_1]}, now=self.clock())
        self.assertEqual(len(self.db.access_rows(tenant_id=T1, route="GET /ask/{token}")),
                         access.PAGE_SEAL_LIMIT)

        # T2 must be completely unaffected even for identical route + subjects.
        for i in range(15):
            sealed = access.seal_page(
                "GET /ask/{token}", tenant_id=T2, subjects={}, now=self.clock())
            self.assertEqual(sealed, i < access.PAGE_SEAL_LIMIT)
        self.assertEqual(len(self.db.access_rows(tenant_id=T2, route="GET /ask/{token}")),
                         access.PAGE_SEAL_LIMIT)

        # Direct call to _page_seal_under_cap with unset or wrong session tenant refuses.
        for session_tenant in (None, T2):
            with self.subTest(session_tenant=session_tenant):
                with self.db.open_session() as conn:
                    with conn.transaction(), conn.cursor() as cur:
                        if session_tenant is not None:
                            cur.execute(
                                "SELECT set_config('app.tenant_id', %s, true)",
                                (session_tenant,))
                        with self.assertRaises(access.Refused):
                            access._page_seal_under_cap(
                                cur, "GET /r/{receipt}", tenant_id=T1,
                                subjects_json=json.dumps({"report": [REPORT_1]}),
                                lock_key="access.page:test-guard",
                                now=self.clock())

    # ── K10 · concurrency / race safety via advisory xact lock ──────────────
    def test_K10_concurrent_fetches_never_exceed_cap_and_release_all_locks(self):
        # First demonstrate the hazard: with advisory locking disabled and a
        # deliberate yield between SELECT and INSERT, 30 threads race past cap.
        racy_db = _FakeStagingDB(self.clock)
        racy_db.enforce_advisory_locks = False
        barrier = threading.Barrier(20)

        def race_yield():
            try:
                barrier.wait(timeout=2.0)
            except threading.BrokenBarrierError:
                pass

        racy_db.after_select_hook = race_yield
        with patch.object(access.psycopg, "connect", side_effect=racy_db.open_session):
            threads = [
                threading.Thread(
                    target=access.seal_page,
                    args=("GET /r/{receipt}",),
                    kwargs={"tenant_id": T1, "subjects": {"report": [REPORT_1]},
                            "now": self.clock()},
                )
                for _ in range(20)
            ]
            for t in threads:
                t.start()
            for t in threads:
                t.join(timeout=5.0)
        self.assertGreater(
            len(racy_db.access_rows(tenant_id=T1)), access.PAGE_SEAL_LIMIT,
            "control failed: race fixture did not trigger overlap without lock")

        # Now with real per-key advisory xact locking enabled: 30 concurrent
        # threads with a delay between SELECT and INSERT must stage EXACTLY cap.
        self.db.after_select_hook = lambda: time.sleep(0.002)
        results: list[bool] = []
        res_lock = threading.Lock()

        def worker():
            ok = access.seal_page(
                "GET /r/{receipt}", tenant_id=T1,
                subjects={"report": [REPORT_1]}, now=self.clock())
            with res_lock:
                results.append(ok)

        threads = [threading.Thread(target=worker) for _ in range(30)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10.0)

        self.assertEqual(len(results), 30)
        self.assertEqual(sum(results), access.PAGE_SEAL_LIMIT)
        self.assertEqual(len(self.db.access_rows(tenant_id=T1)), access.PAGE_SEAL_LIMIT)
        self.assertEqual(self.db.held_advisory, {},
                         "advisory lock leaked after transaction completion")

        # Distinct subjects produce distinct advisory lock keys (no cross-link blocking).
        key_1 = access._page_seal_lock_key(
            T1, "GET /r/{receipt}", json.dumps({"report": [REPORT_1]}, sort_keys=True))
        key_2 = access._page_seal_lock_key(
            T1, "GET /r/{receipt}", json.dumps({"report": [REPORT_2]}, sort_keys=True))
        self.assertNotEqual(key_1, key_2)
        self.assertNotIn(REPORT_1, key_1)
        self.assertTrue(re.fullmatch(r"access\.page:[0-9a-f]{64}", key_1))

    # ── K11 · canonical subject normalization & naive clock rejection ───────
    def test_K11_canonical_subjects_share_one_bucket_and_naive_clock_refuses(self):
        # Equivalent dicts with duplicates / reversed order share ONE bucket.
        for i in range(6):
            self.assertTrue(access.seal_page(
                "GET /r/{receipt}", tenant_id=T1,
                subjects={"report": [REPORT_2, REPORT_1, REPORT_1]},
                now=self.clock()))
        for i in range(6):
            sealed = access.seal_page(
                "GET /r/{receipt}", tenant_id=T1,
                subjects={"report": [REPORT_1, REPORT_2]},
                now=self.clock())
            self.assertEqual(sealed, i < access.PAGE_SEAL_LIMIT - 6)
        self.assertEqual(len(self.db.access_rows(tenant_id=T1)), access.PAGE_SEAL_LIMIT)

        # Naive datetime (missing tzinfo) is refused cleanly.
        naive = datetime(2026, 12, 1, 12, 0, 0)
        with self.assertLogs("packages.spine.access", level="WARNING") as logs:
            self.assertFalse(access.seal_page(
                "GET /r/{receipt}", tenant_id=T1,
                subjects={"report": [REPORT_2]}, now=naive))
        self.assertIn("ValueError", logs.output[0])
        self.assertEqual(
            [r for r in self.db.access_rows(tenant_id=T1)
             if r["payload"]["subjects"] == {"report": [REPORT_2]}],
            [],
        )


if __name__ == "__main__":
    unittest.main()
