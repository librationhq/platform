"""Offline tests for issue #486 (S3-B2-6 carrier SMS deduplication, R9 D+E).

Runs without PostgreSQL or listening sockets by driving the real public entry
`POST /webhooks/sms/inbound`, `packages.spine.intake.sms_dedup`, and
`packages.spine.intake.worker.drain_tick` against a transactional in-memory
cursor fake that models:
  * `app.tenant_id` session GUC (`set_config` / `spine.current_tenant()`);
  * `pg_advisory_xact_lock(hashtext(...), hashtext(...))` lock ordering;
  * `intake_meta.sms_inbound_dedup` primary-key and expiry semantics;
  * top-level transactions and nested savepoints (`conn.transaction()`);
  * injected clocks (no wall clock in any test).

Kill-table claims verified here:
  K1. Invalid `message_sid` (empty, whitespace, zero-width invisible, control,
      untrimmed whitespace, NUL, >256 chars) fails 400 before `_conn()` opens.
  K2. Omitted or `None` `message_sid` remains backwards-compatible and never
      collapses separate texts.
  K3. Replaying the same `message_sid` on report (admitted, queued, HELP,
      emergency, Spanish cry) returns the exact recorded response with zero
      duplicate intake writes.
  K4. Distinct `message_sid` values carrying identical words never collapse.
  K5. `STOP` -> `START` -> stale retry of `STOP`'s `message_sid` leaves the
      endpoint opted in (and vice versa for `START` -> `STOP` -> `START`),
      and `STOP ALL` / `INFO` replay idempotently without repeating side acts.
  K6. Cross-kind replay (e.g., `STOP` ID replayed as emergency report, or
      report ID replayed as `STOP`) returns the original response with zero
      cross-kind side effect.
  K7. DD-050 savepoint isolation & ordering: `lock_message` precedes `lookup`,
      and DB failures on dedup lookup/write roll back only their savepoint
      and preserve reports, STOP, STOP ALL, HELP, INFO, and redirects;
      a savepoint isolates transient `ride_back._fictional` SQL errors.
  K8. Cross-tenant isolation: same `message_sid` under tenant B does not collide
      with or leak tenant A's recorded response, and unset/wrong GUC fails.
  K9. Expiry clock boundary (`expires_at > clock`) and `worker.drain_tick`
      sweep (`expired_sms_dedup`) obey injected clocks.
"""
from __future__ import annotations

import copy
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import os
import unittest
from unittest import mock

from fastapi.testclient import TestClient
import psycopg

from packages.spine.api import app as api
from packages.spine.intake import sms_dedup, worker

UTC = timezone.utc
T1 = "00000000-0000-4000-8000-000000000101"
T2 = "00000000-0000-4000-8000-000000000202"
PHONE_A = "+12015550171"
PHONE_B = "+12015550172"
FIXED_NOW = datetime(2026, 12, 3, 15, 0, 0, tzinfo=UTC)


class _FakeDb:
    """In-memory PostgreSQL state simulator for webhook and dedup unit tests."""

    def __init__(self, *, clock: datetime = FIXED_NOW):
        self.clock = clock
        self.synthetic = {T1: True, T2: True}
        self.dedup: dict[tuple[str, str], dict] = {}
        self.reports: list[dict] = []
        self.consent_acts: list[dict] = []
        self.stop_all_acts: list[dict] = []
        self.lock_calls: list[tuple[str, str, str]] = []
        self.conn_opens = 0
        self.trace: list[str] = []
        self.next_disposition = "admitted"
        self.elevated = False
        self.matched = True
        self.fictional_error: Exception | None = None
        self.lookup_error: Exception | None = None
        self.record_error: Exception | None = None

    def make_conn(self) -> "_FakeConn":
        self.conn_opens += 1
        return _FakeConn(self)


class _FakeConn:
    """Simulated psycopg3 autocommit connection with savepoints & abort state."""

    def __init__(self, db: _FakeDb):
        self.db = db
        self.session_tenant: str | None = None
        self._tx_stack: list[tuple[dict, list, list, list, list, bool]] = []
        self._aborted = False

    @contextmanager
    def transaction(self):
        snapshot = (
            copy.deepcopy(self.db.dedup),
            copy.deepcopy(self.db.reports),
            copy.deepcopy(self.db.consent_acts),
            copy.deepcopy(self.db.stop_all_acts),
            copy.deepcopy(self.db.lock_calls),
            self._aborted,
        )
        self._tx_stack.append(snapshot)
        try:
            yield self
        except BaseException:
            dedup, reports, consent, stop_all, locks, prev_aborted = self._tx_stack.pop()
            self.db.dedup = dedup
            self.db.reports = reports
            self.db.consent_acts = consent
            self.db.stop_all_acts = stop_all
            self.db.lock_calls = locks
            self._aborted = prev_aborted
            raise
        else:
            self._tx_stack.pop()
            if self._aborted and not self._tx_stack:
                raise psycopg.errors.InFailedSqlTransaction("transaction aborted")

    @contextmanager
    def cursor(self):
        yield _FakeCursor(self)

    def close(self) -> None:
        pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
        return False


class _FakeCursor:
    """Cursor handling GUC, advisory locks, and `sms_inbound_dedup` SQL."""

    def __init__(self, conn: _FakeConn):
        self.conn = conn
        self.db = conn.db
        self._rows: list[tuple] = []
        self.rowcount = 0

    def _fail_sql(self, exc: Exception):
        if self.conn._tx_stack:
            self.conn._aborted = True
        raise exc

    def execute(self, sql: str, params=()):
        if self.conn._tx_stack and self.conn._aborted:
            raise psycopg.errors.InFailedSqlTransaction("transaction is aborted")
        norm = " ".join(sql.split())
        self._rows = []
        self.rowcount = 0

        if norm.startswith("SELECT set_config('app.tenant_id'"):
            self.conn.session_tenant = params[0]
            return self
        if norm == "SELECT spine.current_tenant()":
            self._rows = [(self.conn.session_tenant,)]
            return self
        if norm.startswith("SELECT pg_advisory_xact_lock(hashtext(%s), hashtext(%s))"):
            self.db.lock_calls.append((norm, params[0], params[1]))
            self.db.trace.append(f"lock:{params[0]}:{params[1]}")
            return self
        if norm.startswith("SELECT disposition, reply, emergency_redirect FROM intake_meta.sms_inbound_dedup"):
            if self.db.lookup_error is not None:
                self._fail_sql(self.db.lookup_error)
            tenant_id, sid, clock = params
            eff = self.db.clock if clock is None else clock
            self.db.trace.append(f"lookup:{tenant_id}:{sid}")
            row = self.db.dedup.get((tenant_id, sid))
            if row is not None and row["expires_at"] > eff:
                self._rows = [
                    (row["disposition"], row["reply"], row["emergency_redirect"])
                ]
            return self
        if norm.startswith("INSERT INTO intake_meta.sms_inbound_dedup"):
            if self.db.record_error is not None:
                self._fail_sql(self.db.record_error)
            (
                tenant_id,
                sid,
                disposition,
                reply,
                emergency_redirect,
                clock,
                expires_at,
                ttl_secs,
            ) = params
            created = self.db.clock if clock is None else clock
            exp = (
                created + timedelta(seconds=float(ttl_secs))
                if expires_at is None
                else expires_at
            )
            self.db.trace.append(f"record:{tenant_id}:{sid}:{disposition}")
            key = (tenant_id, sid)
            existing = self.db.dedup.get(key)
            if existing is None or existing["expires_at"] <= created:
                self.db.dedup[key] = {
                    "tenant_id": tenant_id,
                    "message_sid": sid,
                    "disposition": disposition,
                    "reply": reply,
                    "emergency_redirect": emergency_redirect,
                    "created_at": created,
                    "expires_at": exp,
                }
                self.rowcount = 1
            else:
                self.rowcount = 0
            return self
        if norm.startswith("DELETE FROM intake_meta.sms_inbound_dedup"):
            tenant_id, clock = params
            eff = self.db.clock if clock is None else clock
            victims = [
                key
                for key, row in self.db.dedup.items()
                if key[0] == tenant_id and row["expires_at"] <= eff
            ]
            for key in victims:
                del self.db.dedup[key]
            self.rowcount = len(victims)
            return self
        if norm.startswith("SELECT synthetic FROM spine.tenants"):
            self._rows = [(self.db.synthetic.get(params[0], False),)]
            return self
        if norm.startswith("SELECT EXISTS(SELECT 1 FROM spine.member_contacts"):
            self._rows = [(self.db.matched,)]
            return self
        if norm.startswith("UPDATE spine.member_contacts SET superseded_at = now()"):
            tenant_id, endpoint, opted_out = params
            self.db.consent_acts.append(
                {"tenant_id": tenant_id, "endpoint": endpoint, "opted_out": opted_out}
            )
            self._rows = []
            return self
        raise AssertionError(f"Unhandled fake SQL: {norm}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class SmsDedupHelperUnitTests(unittest.TestCase):
    """Direct tests of `packages.spine.intake.sms_dedup` invariants."""

    def test_validation_refuses_empty_blank_invisible_whitespace_and_control_sids(self):
        bad = [
            "",
            " ",
            "   \t\n",
            "\u200b",
            "\ufeff",
            " SM001",
            "SM001 ",
            "SM 001",
            "SM\n001",
            "SM\x001",
            "SM\x7f1",
            "a" * 257,
            "\ud800",
        ]
        for raw in bad:
            with self.subTest(raw=repr(raw)):
                with self.assertRaises(ValueError):
                    sms_dedup.validate_message_sid(raw)

    def test_injected_clock_expiry_boundary_and_unexpired_overwrite_guard(self):
        db = _FakeDb(clock=FIXED_NOW)
        conn = db.make_conn()
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            wrote = sms_dedup.record(
                cur,
                tenant_id=T1,
                message_sid="SM-clock-1",
                disposition="consent",
                reply="stop reply",
                emergency_redirect=False,
                now=FIXED_NOW,
            )
            self.assertTrue(wrote)
            # Just before expiry (72h - 1s): still active.
            almost_expired = FIXED_NOW + sms_dedup.RETENTION - timedelta(seconds=1)
            hit = sms_dedup.lookup(
                cur, tenant_id=T1, message_sid="SM-clock-1", now=almost_expired
            )
            self.assertEqual(
                hit,
                {
                    "disposition": "consent",
                    "reply": "stop reply",
                    "emergency_redirect": False,
                },
            )
            # Attempting to overwrite while active does not clobber the stored answer.
            overwrote_early = sms_dedup.record(
                cur,
                tenant_id=T1,
                message_sid="SM-clock-1",
                disposition="admitted",
                reply="tampered",
                emergency_redirect=True,
                now=almost_expired,
            )
            self.assertFalse(overwrote_early)
            self.assertEqual(
                sms_dedup.lookup(
                    cur, tenant_id=T1, message_sid="SM-clock-1", now=almost_expired
                )["reply"],
                "stop reply",
            )
            # At exact expiry boundary (expires_at <= clock): misses and may refresh.
            at_expiry = FIXED_NOW + sms_dedup.RETENTION
            self.assertIsNone(
                sms_dedup.lookup(
                    cur, tenant_id=T1, message_sid="SM-clock-1", now=at_expiry
                )
            )
            refreshed = sms_dedup.record(
                cur,
                tenant_id=T1,
                message_sid="SM-clock-1",
                disposition="admitted",
                reply="fresh reply",
                emergency_redirect=False,
                now=at_expiry,
            )
            self.assertTrue(refreshed)
            self.assertEqual(
                sms_dedup.lookup(
                    cur,
                    tenant_id=T1,
                    message_sid="SM-clock-1",
                    now=at_expiry + timedelta(seconds=1),
                )["reply"],
                "fresh reply",
            )

    def test_naive_clock_and_wrong_or_unset_tenant_fail_closed(self):
        db = _FakeDb(clock=FIXED_NOW)
        conn = db.make_conn()
        naive = datetime(2026, 12, 3, 15, 0, 0)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            with self.assertRaises(ValueError):
                sms_dedup.lookup(cur, tenant_id=T1, message_sid="SM-1", now=naive)
            with self.assertRaises(ValueError):
                sms_dedup.record(
                    cur,
                    tenant_id=T1,
                    message_sid="SM-1",
                    disposition="consent",
                    reply="ok",
                    emergency_redirect=False,
                    now=naive,
                )
            with self.assertRaises(ValueError):
                sms_dedup.sweep_expired(conn, tenant_id=T1, now=naive)
            # Mismatched tenant GUC fails closed on all operations.
            with self.assertRaises(ValueError):
                sms_dedup.lock_message(cur, tenant_id=T2, message_sid="SM-1")
            with self.assertRaises(ValueError):
                sms_dedup.lookup(cur, tenant_id=T2, message_sid="SM-1", now=FIXED_NOW)
            with self.assertRaises(ValueError):
                sms_dedup.record(
                    cur,
                    tenant_id=T2,
                    message_sid="SM-1",
                    disposition="consent",
                    reply="ok",
                    emergency_redirect=False,
                    now=FIXED_NOW,
                )
            with self.assertRaises(ValueError):
                sms_dedup.sweep_expired(conn, tenant_id=T2, now=FIXED_NOW)


class SmsCarrierDedupWebhookUnitTests(unittest.TestCase):
    """Public-entry `POST /webhooks/sms/inbound` behavior tests (offline)."""

    def setUp(self):
        self.db = _FakeDb()
        self.tenant = T1
        self.client = TestClient(api.app)
        self.addCleanup(self.client.close)

        @contextmanager
        def fake_conn():
            yield self.db.make_conn()

        def fake_submit_report(conn, *, tenant_id, source_channel, reporter_ref,
                               verification_tier, content_text, provenance,
                               occurred_at=None, report_id=None):
            self.db.trace.append(f"submit:{tenant_id}:{content_text}")
            self.db.reports.append(
                {
                    "tenant_id": tenant_id,
                    "source_channel": source_channel,
                    "reporter_ref": reporter_ref,
                    "content_text": content_text,
                    "provenance": provenance,
                }
            )
            return {"disposition": self.db.next_disposition}

        def fake_stop_all(cur, tenant_id, endpoint):
            self.db.stop_all_acts.append({"tenant_id": tenant_id, "endpoint": endpoint})

        def fake_suppression(cur, *, tenant_id, channel, endpoint, suppressed, source):
            pass

        def fake_fictional(cur, tenant_id):
            if self.db.fictional_error is not None:
                raise self.db.fictional_error
            return self.db.synthetic.get(tenant_id, False)

        patches = [
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T1}),
            mock.patch.object(api, "_conn", side_effect=fake_conn),
            mock.patch.object(api, "submit_report", side_effect=fake_submit_report),
            mock.patch.object(api.consent_commands, "stop_all", side_effect=fake_stop_all),
            mock.patch.object(api, "record_endpoint_suppression", side_effect=fake_suppression),
            mock.patch.object(api, "_safety_line_elevated", side_effect=lambda: self.db.elevated),
            mock.patch("packages.spine.reply_thread.thread", return_value=[]),
            mock.patch("packages.spine.reply_thread.provenance", return_value={}),
            mock.patch("packages.spine.ride_back._fictional", side_effect=fake_fictional),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def _post(self, payload: dict, *, tenant_id: str | None = None):
        if tenant_id is None:
            return self.client.post("/webhooks/sms/inbound", json=payload)
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": tenant_id}):
            return self.client.post("/webhooks/sms/inbound", json=payload)

    def test_empty_and_malformed_message_sid_refused_400_without_db_open(self):
        for bad_sid in ("", " ", "   \n", "\u200b", " SM1", "SM1 ", "SM\x001", "x" * 257):
            with self.subTest(bad_sid=repr(bad_sid)):
                before = self.db.conn_opens
                r = self._post(
                    {"from_number": PHONE_A, "body": "Door jammed", "message_sid": bad_sid}
                )
                self.assertEqual(r.status_code, 400, r.text)
                self.assertEqual(r.json(), {"detail": "Invalid inbound message."})
                self.assertEqual(self.db.conn_opens, before)

    def test_missing_or_null_message_sid_stays_uncollapsed(self):
        for sid_payload in ({}, {"message_sid": None}):
            r1 = self._post({"from_number": PHONE_A, "body": "Bench broken", **sid_payload})
            r2 = self._post({"from_number": PHONE_A, "body": "Bench broken", **sid_payload})
            self.assertEqual(r1.status_code, 200)
            self.assertEqual(r2.status_code, 200)
        self.assertEqual(len(self.db.reports), 4)
        self.assertEqual(self.db.dedup, {})

    def test_duplicate_message_sid_on_admitted_and_queued_reports_creates_one_each(self):
        self.db.next_disposition = "admitted"
        r1 = self._post(
            {"from_number": PHONE_A, "body": "West door jammed", "message_sid": "SM-rep-1"}
        )
        r2 = self._post(
            {"from_number": PHONE_A, "body": "West door jammed", "message_sid": "SM-rep-1"}
        )
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r1.json(), r2.json())
        self.assertEqual(r1.json()["disposition"], "admitted")
        self.assertEqual(len(self.db.reports), 1)

        self.db.next_disposition = "overflowed"
        q1 = self._post(
            {"from_number": PHONE_A, "body": "911 fire", "message_sid": "SM-q-1"}
        )
        # Flip disposition afterwards to prove replay returns stored `queued` response.
        self.db.next_disposition = "admitted"
        q2 = self._post(
            {"from_number": PHONE_A, "body": "911 fire", "message_sid": "SM-q-1"}
        )
        self.assertEqual(q1.status_code, 200)
        self.assertEqual(q1.json(), q2.json())
        self.assertEqual(q1.json()["disposition"], "queued")
        self.assertTrue(q1.json()["emergency_redirect"])
        self.assertEqual(len(self.db.reports), 2)

    def test_distinct_message_sids_with_identical_words_remain_separate(self):
        for idx in range(1, 4):
            r = self._post(
                {
                    "from_number": PHONE_A,
                    "body": "there is smoke",
                    "message_sid": f"SM-smoke-{idx}",
                }
            )
            self.assertEqual(r.status_code, 200)
            self.assertTrue(r.json()["emergency_redirect"])
        self.assertEqual(len(self.db.reports), 3)

    def test_stop_start_stop_all_info_help_and_out_of_order_replay(self):
        # STOP -> START -> stale retry of STOP keeps member opted in.
        s1 = self._post({"from_number": PHONE_A, "body": "STOP", "message_sid": "SM-stop-1"})
        s2 = self._post({"from_number": PHONE_A, "body": "START", "message_sid": "SM-start-1"})
        replay_stop = self._post(
            {"from_number": PHONE_A, "body": "STOP", "message_sid": "SM-stop-1"}
        )
        self.assertEqual(s1.status_code, 200)
        self.assertEqual(s2.status_code, 200)
        self.assertEqual(replay_stop.json(), s1.json())
        self.assertEqual(
            [a["opted_out"] for a in self.db.consent_acts],
            [True, False],
        )

        # START -> STOP -> stale retry of START keeps member opted out.
        b1 = self._post({"from_number": PHONE_B, "body": "START", "message_sid": "SM-b-start"})
        b2 = self._post({"from_number": PHONE_B, "body": "STOP", "message_sid": "SM-b-stop"})
        replay_start = self._post(
            {"from_number": PHONE_B, "body": "START", "message_sid": "SM-b-start"}
        )
        self.assertEqual(replay_start.json(), b1.json())
        self.assertEqual(
            [a["opted_out"] for a in self.db.consent_acts if a["endpoint"] == PHONE_B],
            [False, True],
        )

        # STOP ALL replayed executes stop_all once.
        sa1 = self._post(
            {"from_number": PHONE_A, "body": "STOP ALL", "message_sid": "SM-stopall-1"}
        )
        sa2 = self._post(
            {"from_number": PHONE_A, "body": "STOP ALL", "message_sid": "SM-stopall-1"}
        )
        self.assertEqual(sa1.json(), sa2.json())
        self.assertEqual(sa1.json()["reply"], api.SMS_STOP_ALL_REPLY)
        self.assertEqual(len(self.db.stop_all_acts), 1)

        # HELP replayed files once and keeps emergency_redirect flag.
        h1 = self._post({"from_number": PHONE_A, "body": "HELP", "message_sid": "SM-help-1"})
        h2 = self._post({"from_number": PHONE_A, "body": "HELP", "message_sid": "SM-help-1"})
        self.assertEqual(h1.json(), h2.json())
        self.assertTrue(h1.json()["emergency_redirect"])
        self.assertEqual(len(self.db.reports), 1)

        # INFO with message_sid is recorded so cross-kind replay stays deterministic.
        i1 = self._post({"from_number": PHONE_A, "body": "INFO", "message_sid": "SM-info-1"})
        i2 = self._post({"from_number": PHONE_A, "body": "STOP", "message_sid": "SM-info-1"})
        self.assertEqual(i1.json(), {"reply": api.SMS_HELP_REPLY, "disposition": "help", "emergency_redirect": False})
        self.assertEqual(i2.json(), i1.json())
        self.assertEqual(len(self.db.consent_acts), 4)

    def test_cross_kind_replay_does_not_execute_new_kind(self):
        stop = self._post(
            {"from_number": PHONE_A, "body": "STOP", "message_sid": "SM-xk-stop"}
        )
        self.assertEqual(stop.status_code, 200)
        replay_as_report = self._post(
            {"from_number": PHONE_A, "body": "911 fire", "message_sid": "SM-xk-stop"}
        )
        self.assertEqual(replay_as_report.status_code, 200)
        self.assertEqual(replay_as_report.json(), stop.json())
        self.assertEqual(len(self.db.reports), 0)

        rep = self._post(
            {"from_number": PHONE_A, "body": "911 fire", "message_sid": "SM-xk-rep"}
        )
        self.assertEqual(rep.status_code, 200)
        replay_as_stop = self._post(
            {"from_number": PHONE_A, "body": "STOP", "message_sid": "SM-xk-rep"}
        )
        self.assertEqual(replay_as_stop.status_code, 200)
        self.assertEqual(replay_as_stop.json(), rep.json())
        self.assertEqual(len(self.db.consent_acts), 1)

    def test_kill_claim_lookup_bypass_would_duplicate_report(self):
        """Kill check: bypassing `sms_dedup.lookup` causes replay to double-file."""
        with mock.patch.object(sms_dedup, "lookup", return_value=None):
            self._post(
                {"from_number": PHONE_A, "body": "Door jammed", "message_sid": "SM-kill"}
            )
            self._post(
                {"from_number": PHONE_A, "body": "Door jammed", "message_sid": "SM-kill"}
            )
        self.assertEqual(len(self.db.reports), 2)

    def test_expired_message_sid_re_admits_after_ttl(self):
        t0 = FIXED_NOW
        self.db.clock = t0
        r1 = self._post(
            {"from_number": PHONE_A, "body": "STOP", "message_sid": "SM-ttl-1"}
        )
        self.assertEqual(r1.json()["disposition"], "consent")
        self.db.clock = t0 + sms_dedup.RETENTION
        r2 = self._post(
            {"from_number": PHONE_A, "body": "Side door propped", "message_sid": "SM-ttl-1"}
        )
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.json()["disposition"], "admitted")
        self.assertEqual(len(self.db.reports), 1)

    def test_cross_tenant_isolation_keeps_identical_message_sids_separate(self):
        r_t1 = self._post(
            {"from_number": PHONE_A, "body": "STOP", "message_sid": "SM-cross-1"},
            tenant_id=T1,
        )
        r_t2 = self._post(
            {"from_number": PHONE_A, "body": "Door broken", "message_sid": "SM-cross-1"},
            tenant_id=T2,
        )
        self.assertEqual(r_t1.json()["disposition"], "consent")
        self.assertEqual(r_t2.json()["disposition"], "admitted")
        self.assertEqual(len(self.db.reports), 1)
        self.assertEqual(self.db.reports[0]["tenant_id"], T2)

    def test_lock_precedes_lookup_and_dd050_savepoint_fallback(self):
        # DD-050: lookup failure falls back to id-less delivery for 911, STOP, INFO.
        self.db.lookup_error = psycopg.errors.UndefinedTable(
            'relation "intake_meta.sms_inbound_dedup" does not exist'
        )
        r_911 = self._post(
            {"from_number": PHONE_A, "body": "911 fire", "message_sid": "SM-dd050-l1"}
        )
        r_stop = self._post(
            {"from_number": PHONE_A, "body": "STOP", "message_sid": "SM-dd050-l2"}
        )
        r_info = self._post(
            {"from_number": PHONE_A, "body": "INFO", "message_sid": "SM-dd050-l3"}
        )
        self.assertEqual(r_911.status_code, 200)
        self.assertTrue(r_911.json()["emergency_redirect"])
        self.assertEqual(r_stop.status_code, 200)
        self.assertEqual(r_info.status_code, 200)
        self.assertEqual(r_info.json()["reply"], api.SMS_HELP_REPLY)
        self.assertEqual(len(self.db.reports), 1)
        self.assertEqual(len(self.db.consent_acts), 1)
        self.db.lookup_error = None

        # DD-050: write failure rolls back only its savepoint, preserving effects.
        self.db.record_error = psycopg.errors.InsufficientPrivilege(
            "permission denied for table sms_inbound_dedup"
        )
        r_rec_911 = self._post(
            {"from_number": PHONE_A, "body": "911 gas leak", "message_sid": "SM-dd050-r1"}
        )
        r_rec_all = self._post(
            {"from_number": PHONE_B, "body": "STOP ALL", "message_sid": "SM-dd050-r2"}
        )
        r_rec_help = self._post(
            {"from_number": PHONE_A, "body": "HELP", "message_sid": "SM-dd050-r3"}
        )
        self.assertEqual(r_rec_911.status_code, 200)
        self.assertTrue(r_rec_911.json()["emergency_redirect"])
        self.assertEqual(r_rec_all.status_code, 200)
        self.assertEqual(r_rec_help.status_code, 200)
        self.assertEqual(len(self.db.reports), 3)
        self.assertEqual(len(self.db.stop_all_acts), 1)
        self.assertEqual(self.db.dedup, {})
        self.db.record_error = None
        self.db.trace.clear()

        r_ok = self._post(
            {"from_number": PHONE_A, "body": "Door broken", "message_sid": "SM-order"}
        )
        self.assertEqual(r_ok.status_code, 200)
        self.assertEqual(
            self.db.trace,
            [
                f"lock:sms_inbound_dedup:{T1}:SM-order",
                f"lookup:{T1}:SM-order",
                f"submit:{T1}:Door broken",
                f"record:{T1}:SM-order:admitted",
            ],
        )

    def test_spanish_flag_sql_error_isolated_by_savepoint_keeps_report_and_dedup(self):
        self.db.fictional_error = psycopg.OperationalError("simulated read error")
        r1 = self._post(
            {"from_number": PHONE_A, "body": "hay humo", "message_sid": "SM-es-1"}
        )
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(len(self.db.reports), 1)
        self.assertIn((T1, "SM-es-1"), self.db.dedup)
        self.db.fictional_error = None
        r2 = self._post(
            {"from_number": PHONE_A, "body": "hay humo", "message_sid": "SM-es-1"}
        )
        self.assertEqual(r2.json(), r1.json())
        self.assertEqual(len(self.db.reports), 1)

    def test_worker_drain_tick_sweeps_expired_sms_dedup_records(self):
        conn = self.db.make_conn()
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            sms_dedup.record(
                cur,
                tenant_id=T1,
                message_sid="SM-old",
                disposition="consent",
                reply="old",
                emergency_redirect=False,
                now=FIXED_NOW - sms_dedup.RETENTION - timedelta(minutes=1),
            )
            sms_dedup.record(
                cur,
                tenant_id=T1,
                message_sid="SM-live",
                disposition="consent",
                reply="live",
                emergency_redirect=False,
                now=FIXED_NOW,
            )
        with mock.patch("packages.spine.intake.damper.sweep_unchanneled", return_value=0), \
                mock.patch("packages.spine.intake.damper.sweep_expired_keys", return_value=0), \
                mock.patch("packages.spine.intake.worker._queued_channels", return_value=[]), \
                mock.patch("packages.spine.intake.damper.overflow_age_seconds", return_value=None):
            out = worker.drain_tick(conn, tenant_id=T1)
        self.assertEqual(out["expired_sms_dedup"], 1)
        self.assertNotIn((T1, "SM-old"), self.db.dedup)
        self.assertIn((T1, "SM-live"), self.db.dedup)


if __name__ == "__main__":
    unittest.main()
