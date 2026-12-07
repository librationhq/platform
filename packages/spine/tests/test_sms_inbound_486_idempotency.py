"""Issue #486 (D-09; F1-005, F4-033): inbound SMS carrier delivery idempotency.

Two test classes:
- `SmsInbound486ContractTest`: zero-DB contract and boundary tests through
  the public HTTP entry point (`POST /webhooks/sms/inbound`), using an
  injected deterministic clock (never wall clock) and an in-memory
  transactional fake PG store implementing RLS, advisory locks, savepoints,
  and retention-window expiry.
- `SmsInbound486LivePg18Test`: live PostgreSQL 18 integration tests through
  `POST /webhooks/sms/inbound` covering replay across all dispositions
  (`admitted`, `queued`, `consent` [STOP/START/STOP ALL], `help` [INFO/HELP],
  emergency/tripwire), distinct deliveries, omitted `message_id`, tenant
  isolation (including `spine_app` RLS), retention expiry & guard trigger
  enforcement (including replica mode), concurrent retry races, and
  mid-transaction failure rollback.
"""
from __future__ import annotations

import json
import logging
import os
import pathlib
import re
import sys
import threading
import tomllib
import unittest
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api import app as api  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[3]
T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000002"
T_A = "00000000-0000-4000-8000-000000000486"
T_B = "00000000-0000-4000-8000-000000000487"
T_RACE = "0000abcd-0000-4000-8000-000000000486"
BASE_NOW = datetime(2026, 10, 1, 12, 0, tzinfo=timezone.utc)


class _FakeDeliveriesDB:
    """In-memory transactional fake of `spine.sms_inbound_deliveries` and
    minimal tenant/contact tables for zero-DB public-entry tests."""

    def __init__(self, now: datetime):
        self.now = now
        self.deliveries: dict[tuple[str, str], dict] = {}
        self.external_deliveries: dict[tuple[str, str], dict] = {}
        self.synthetic_tenants: set[str] = {T1, T2}
        self.contacts: list[dict] = []
        self.suppressions: list[dict] = []
        self.locks_taken: list[tuple[str, str]] = []
        self.inject_delivery_insert_error = False

    def snapshot(self):
        return (
            {k: dict(v) for k, v in self.deliveries.items()},
            [dict(r) for r in self.contacts],
            [dict(r) for r in self.suppressions],
        )

    def restore(self, snap):
        d, c, s = snap
        self.deliveries = {k: dict(v) for k, v in d.items()}
        self.contacts = [dict(r) for r in c]
        self.suppressions = [dict(r) for r in s]


class _FakeCursor:
    def __init__(self, conn: _FakeConn):
        self.connection = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def fetchone(self):
        if not self._rows:
            return None
        return self._rows.pop(0)

    def fetchall(self):
        rows = list(self._rows)
        self._rows.clear()
        return rows

    def execute(self, query: str, params=None):
        q = " ".join(query.split())
        params = tuple(params) if params is not None else ()
        db = self.connection.db
        self._rows = []
        self.rowcount = 0

        if q.startswith("SELECT set_config('app.tenant_id'"):
            self.connection.tenant_guc = str(params[0])
            self._rows = [(self.connection.tenant_guc,)]
            return

        if "spine.current_tenant()" in q or "current_setting('app.tenant_id'" in q:
            self._rows = [(self.connection.tenant_guc or None,)]
            return

        if "pg_advisory_xact_lock" in q:
            assert len(params) == 2, f"unexpected lock params: {params}"
            db.locks_taken.append((str(params[0]), str(params[1])))
            self._rows = [(None,)]
            return

        if "FROM spine.sms_inbound_deliveries" in q:
            tenant_id, msg_id = str(params[0]), str(params[1])
            assert self.connection.tenant_guc == tenant_id, "RLS tenant mismatch"
            row = (db.deliveries.get((tenant_id, msg_id))
                   or db.external_deliveries.get((tenant_id, msg_id)))
            if row is not None and row["expires_at"] > db.now:
                self._rows = [(
                    row["reply"],
                    row["disposition"],
                    row["emergency_redirect"],
                )]
            return

        if q.startswith("INSERT INTO spine.sms_inbound_deliveries"):
            if db.inject_delivery_insert_error:
                raise psycopg.OperationalError("injected delivery insert failure")
            tenant_id, msg_id, reply, disp, redir, delta = params
            tenant_id = str(tenant_id)
            assert self.connection.tenant_guc == tenant_id, "RLS tenant mismatch"
            key = (tenant_id, str(msg_id))
            existing = db.deliveries.get(key) or db.external_deliveries.get(key)
            if existing is None or existing["expires_at"] <= db.now:
                db.deliveries[key] = {
                    "tenant_id": tenant_id,
                    "carrier_message_id": str(msg_id),
                    "reply": reply,
                    "disposition": disp,
                    "emergency_redirect": bool(redir),
                    "recorded_at": db.now,
                    "expires_at": db.now + delta,
                }
                self.rowcount = 1
                self._rows = [(1,)]
            else:
                self.rowcount = 0
                self._rows = []
            return

        if q.startswith("SELECT synthetic FROM spine.tenants"):
            tenant_id = str(params[0])
            self._rows = [(tenant_id in db.synthetic_tenants,)]
            return

        if q.startswith("SELECT EXISTS(SELECT 1 FROM spine.member_contacts"):
            tenant_id, endpoint = str(params[0]), str(params[1])
            matched = any(
                c["tenant_id"] == tenant_id and c["channel"] == "sms"
                and c["endpoint"] == endpoint and c["superseded_at"] is None
                for c in db.contacts
            )
            self._rows = [(matched,)]
            return

        if q.startswith("SELECT DISTINCT member_ref FROM spine.member_contacts"):
            tenant_id, endpoint = str(params[0]), str(params[1])
            refs = sorted({
                c["member_ref"] for c in db.contacts
                if c["tenant_id"] == tenant_id and c["channel"] == "sms"
                and c["endpoint"] == endpoint and c["superseded_at"] is None
            })
            self._rows = [(r,) for r in refs]
            return

        if q.startswith("UPDATE spine.member_contacts SET superseded_at = now()"):
            if "channel IN ('sms','email')" in q:
                tenant_id, member_ref = str(params[0]), str(params[1])
                changed = []
                for c in db.contacts:
                    if (c["tenant_id"] == tenant_id
                            and c["member_ref"] == member_ref
                            and c["channel"] in ("sms", "email")
                            and c["superseded_at"] is None
                            and c["opted_out"] is not True):
                        c["superseded_at"] = db.now
                        changed.append((c["channel"], c["endpoint"]))
                self._rows = changed
                return
            tenant_id, endpoint, opted_out = str(params[0]), str(params[1]), bool(params[2])
            changed = []
            for c in db.contacts:
                if (c["tenant_id"] == tenant_id and c["channel"] == "sms"
                        and c["endpoint"] == endpoint
                        and c["superseded_at"] is None
                        and c["opted_out"] is not opted_out):
                    c["superseded_at"] = db.now
                    changed.append((c["member_ref"], c["endpoint"]))
            self._rows = changed
            return

        if q.startswith("INSERT INTO spine.member_contacts"):
            if "'member_sms_stop_all'" in q:
                tenant_id, member_ref, channel, ep = params
                db.contacts.append({
                    "tenant_id": str(tenant_id), "member_ref": member_ref,
                    "channel": channel, "endpoint": ep,
                    "source": "member_sms_stop_all", "opted_out": True,
                    "superseded_at": None,
                })
                self.rowcount = 1
                return
            tenant_id, member_ref, ep, src, opted_out = params
            db.contacts.append({
                "tenant_id": str(tenant_id), "member_ref": member_ref,
                "channel": "sms", "endpoint": ep, "source": src,
                "opted_out": bool(opted_out), "superseded_at": None,
            })
            self.rowcount = 1
            return

        if "FROM spine.delivery_projections" in q:
            self._rows = []
            return

        raise AssertionError(f"Unhandled SQL in fake cursor: {q!r}")


class _FakeConn:
    def __init__(self, db: _FakeDeliveriesDB):
        self.db = db
        self.tenant_guc: str | None = None
        self._tx_depth = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def cursor(self):
        return _FakeCursor(self)

    @contextmanager
    def transaction(self):
        snap = self.db.snapshot()
        self._tx_depth += 1
        try:
            yield
        except Exception:
            self.db.restore(snap)
            raise
        finally:
            self._tx_depth -= 1


class SmsInbound486ContractTest(unittest.TestCase):
    """Zero-DB contract tests driven through `POST /webhooks/sms/inbound`."""

    def test_valid_message_id_and_omitted_pass_model_validation(self):
        m_none = api.SmsInboundIn(from_number="+12015550174", body="door jammed")
        self.assertIsNone(m_none.message_id)
        m_null = api.SmsInboundIn(from_number="+12015550174", body="door jammed",
                                  message_id=None)
        self.assertIsNone(m_null.message_id)
        m_ok = api.SmsInboundIn(from_number="+12015550174", body="door jammed",
                                message_id="SM-fictional-0001")
        self.assertEqual(m_ok.message_id, "SM-fictional-0001")
        m_max = api.SmsInboundIn(from_number="+12015550174", body="door jammed",
                                 message_id="S" * 256)
        self.assertEqual(len(m_max.message_id), 256)

    def test_invalid_message_id_refused_fixed_400_without_db_open(self):
        bad_payloads = [
            (json.dumps({"from_number": "+12015550174", "body": "door jammed",
                         "message_id": ""}).encode(), "empty"),
            (json.dumps({"from_number": "+12015550174", "body": "door jammed",
                         "message_id": "   "}).encode(), "spaces"),
            (json.dumps({"from_number": "+12015550174", "body": "door jammed",
                         "message_id": " SM-lead-mark"}).encode(), "SM-lead-mark"),
            (json.dumps({"from_number": "+12015550174", "body": "door jammed",
                         "message_id": "SM-trail-mark "}).encode(), "SM-trail-mark"),
            (json.dumps({"from_number": "+12015550174", "body": "door jammed",
                         "message_id": "SM mid mark"}).encode(), "mid"),
            (json.dumps({"from_number": "+12015550174", "body": "door jammed",
                         "message_id": "SM\ttab-mark"}).encode(), "tab-mark"),
            (json.dumps({"from_number": "+12015550174", "body": "door jammed",
                         "message_id": "SM\nnl-mark"}).encode(), "nl-mark"),
            (json.dumps({"from_number": "+12015550174", "body": "door jammed",
                         "message_id": "SM\rcr-mark"}).encode(), "cr-mark"),
            (json.dumps({"from_number": "+12015550174", "body": "door jammed",
                         "message_id": "SM\u00a0nbsp-mark"}).encode(), "nbsp-mark"),
            (json.dumps({"from_number": "+12015550174", "body": "door jammed",
                         "message_id": "SM\x00nul-mark"}).encode(), "nul-mark"),
            (b'{"from_number":"+12015550174","body":"door jammed",'
             b'"message_id":"SM\xed\xa0\x80sur-raw-mark"}', "sur-raw-mark"),
            (b'{"from_number":"+12015550174","body":"door jammed",'
             b'"message_id":"SM\\ud800sur-esc-mark"}', "sur-esc-mark"),
            (json.dumps({"from_number": "+12015550174", "body": "door jammed",
                         "message_id": "SM\u200bzwsp-mark"}).encode(), "zwsp-mark"),
            (json.dumps({"from_number": "+12015550174", "body": "door jammed",
                         "message_id": "SM\ufeffbom-mark"}).encode(), "bom-mark"),
            (json.dumps({"from_number": "+12015550174", "body": "door jammed",
                         "message_id": "SM\x1besc-mark"}).encode(), "esc-mark"),
            (json.dumps({"from_number": "+12015550174", "body": "door jammed",
                         "message_id": "SM\x7fdel-mark"}).encode(), "del-mark"),
            (json.dumps({"from_number": "+12015550174", "body": "door jammed",
                         "message_id": "S" * 257}).encode(), "S" * 20),
            (json.dumps({"from_number": "+12015550174", "body": "door jammed",
                         "message_id": 99999}).encode(), "99999"),
            (json.dumps({"from_number": "+12015550174", "body": "door jammed",
                         "message_id": True}).encode(), "true"),
        ]
        for root_path in ("", "/spine"):
            client = TestClient(api.app, raise_server_exceptions=False,
                                root_path=root_path)
            for raw, mark in bad_payloads:
                with self.subTest(root_path=root_path, mark=mark):
                    with mock.patch.object(api, "_conn") as conn_mock, \
                            self.assertLogs(level="DEBUG") as logs:
                        logging.getLogger(__name__).debug("probe")
                        r = client.post(
                            root_path + "/webhooks/sms/inbound",
                            content=raw,
                            headers={"content-type": "application/json"},
                        )
                    self.assertEqual(r.status_code, 400, r.text)
                    self.assertEqual(r.json(), {"detail": "Invalid inbound message."})
                    self.assertNotIn(mark, r.text)
                    self.assertNotIn(mark, "\n".join(logs.output))
                    self.assertFalse(conn_mock.called,
                                     "refused message_id opened a DB connection")

    def test_zero_db_idempotency_replay_distinct_expiry_tenant_and_rollback(self):
        db = _FakeDeliveriesDB(BASE_NOW)
        db.contacts.append({
            "tenant_id": T1, "member_ref": "m-486-01", "channel": "sms",
            "endpoint": "+12015550174", "source": "sis.contacts",
            "opted_out": False, "superseded_at": None,
        })
        db.contacts.append({
            "tenant_id": T1, "member_ref": "m-486-01", "channel": "email",
            "endpoint": "m-486-01@example.edu", "source": "sis.contacts",
            "opted_out": False, "superseded_at": None,
        })
        submitted: list[dict] = []
        submitted_tx_depths: list[int] = []
        suppressed_calls: list[tuple] = []
        elevated_flag = [False]
        next_disposition = ["admitted"]
        fail_next_submit = [False]
        fail_next_fictional = [False]

        def fake_submit(conn, **kwargs):
            if fail_next_submit[0]:
                fail_next_submit[0] = False
                raise RuntimeError("injected intake failure")
            submitted.append(dict(kwargs))
            submitted_tx_depths.append(conn._tx_depth)
            return {"disposition": next_disposition[0]}

        def fake_suppression(cur, *, tenant_id, channel, endpoint, suppressed, source):
            suppressed_calls.append((tenant_id, channel, endpoint, suppressed, source))
            db.suppressions.append({
                "tenant_id": tenant_id, "channel": channel, "endpoint": endpoint,
                "suppressed": suppressed, "source": source,
            })

        real_fictional = api.ride_back._fictional

        def fake_fictional(cur, tenant_id, *, lock=False):
            if fail_next_fictional[0]:
                fail_next_fictional[0] = False
                raise psycopg.OperationalError("injected fictional read failure")
            return real_fictional(cur, tenant_id, lock=lock)

        conn_opens = [0]

        @contextmanager
        def fake_conn():
            conn_opens[0] += 1
            yield _FakeConn(db)

        client = TestClient(api.app, raise_server_exceptions=False)

        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T1}), \
                mock.patch.object(api, "_conn", fake_conn), \
                mock.patch.object(api, "submit_report", fake_submit), \
                mock.patch.object(api, "_safety_line_elevated",
                                  lambda _conn=None: elevated_flag[0]), \
                mock.patch.object(api, "record_endpoint_suppression",
                                  fake_suppression), \
                mock.patch.object(api.consent_commands, "record_endpoint_suppression",
                                  fake_suppression), \
                mock.patch.object(api.ride_back, "_fictional", fake_fictional):

            # 1. Same message_id twice within retention -> 1 intake, identical outcome
            #    even after breaker flips and body changes on retry; only 1 DB
            #    connection opened per request (no nested _conn()).
            opens_before = conn_opens[0]
            r1 = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174",
                "body": "Aspen west door is jammed",
                "message_id": "SM-486-zero-1",
            })
            self.assertEqual(r1.status_code, 200, r1.text)
            self.assertEqual(conn_opens[0] - opens_before, 1,
                             "sms_inbound opened a nested DB connection")
            self.assertEqual(len(submitted), 1)
            self.assertGreaterEqual(submitted_tx_depths[-1], 1,
                                    "idempotent intake must run inside outer transaction")
            self.assertIn((T1, "SM-486-zero-1"), db.locks_taken)

            # 1b. Non-canonical UUID forms (whitespace-padded uppercase & 32-hex)
            #     canonicalize to the same advisory lock key and hit the same dedup row.
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": f"  {T_RACE.upper()}  "}):
                rc1 = client.post("/webhooks/sms/inbound", json={
                    "from_number": "+12015550174",
                    "body": "Canonical lock test message",
                    "message_id": "SM-486-canon-1",
                })
                self.assertEqual(rc1.status_code, 200, rc1.text)
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T_RACE.replace("-", "")}):
                rc2 = client.post("/webhooks/sms/inbound", json={
                    "from_number": "+12015550174",
                    "body": "Canonical lock test message",
                    "message_id": "SM-486-canon-1",
                })
                self.assertEqual(rc2.status_code, 200, rc2.text)
            self.assertEqual(rc2.json(), rc1.json())
            self.assertEqual(
                [k for k in db.locks_taken if k[1] == "SM-486-canon-1"],
                [(T_RACE, "SM-486-canon-1"), (T_RACE, "SM-486-canon-1")],
            )
            self.assertEqual(len(submitted), 2)

            # 1c. Concurrent active-row conflict (rowcount == 0 on INSERT)
            #     rolls back the inner savepoint and returns the winning row.
            winning_outcome = {
                "tenant_id": T1,
                "carrier_message_id": "SM-486-conflict-1",
                "reply": "Winning recorded reply.",
                "disposition": "queued",
                "emergency_redirect": True,
                "recorded_at": db.now,
                "expires_at": db.now + timedelta(hours=72),
            }
            orig_fake_submit = fake_submit

            def submit_with_concurrent_winner(conn, **kwargs):
                res = orig_fake_submit(conn, **kwargs)
                # Write a local side effect inside the savepoint to prove it rolls back,
                # and commit a competing active row from another connection.
                db.suppressions.append({"marker": "should-roll-back"})
                db.external_deliveries[(T1, "SM-486-conflict-1")] = dict(winning_outcome)
                return res

            sup_before_conflict = len(db.suppressions)
            with mock.patch.object(api, "submit_report", submit_with_concurrent_winner):
                r_conflict = client.post("/webhooks/sms/inbound", json={
                    "from_number": "+12015550174",
                    "body": "Race loser text",
                    "message_id": "SM-486-conflict-1",
                })
            self.assertEqual(r_conflict.status_code, 200, r_conflict.text)
            self.assertEqual(len(db.suppressions), sup_before_conflict,
                             "conflict savepoint did not roll back duplicate side effect")
            self.assertEqual(r_conflict.json(), {
                "reply": "Winning recorded reply.",
                "disposition": "queued",
                "emergency_redirect": True,
            })
            # Remove helper call count from submitted so downstream counts match
            submitted.pop()
            submitted.pop()

            elevated_flag[0] = True
            r1_retry = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174",
                "body": "there is a fire in Aspen",
                "message_id": "SM-486-zero-1",
            })
            self.assertEqual(r1_retry.status_code, 200, r1_retry.text)
            self.assertEqual(r1_retry.json(), r1.json())
            self.assertEqual(len(submitted), 1,
                             "retry within retention invoked submit_report again")
            elevated_flag[0] = False

            # 2. Distinct message_id with identical text -> admitted separately.
            r2 = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174",
                "body": "Aspen west door is jammed",
                "message_id": "SM-486-zero-2",
            })
            self.assertEqual(r2.status_code, 200, r2.text)
            self.assertEqual(len(submitted), 2)

            # 3. Omitted message_id twice -> backward-compatible, admitted separately.
            for _ in range(2):
                ro = client.post("/webhooks/sms/inbound", json={
                    "from_number": "+12015550174",
                    "body": "Aspen west door is jammed",
                })
                self.assertEqual(ro.status_code, 200, ro.text)
            self.assertEqual(len(submitted), 4)

            # 4. Tenant isolation: same message_id in T2 admits separately and
            #    keeps each tenant's own recorded outcome.
            elevated_flag[0] = True
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T2}):
                rt2 = client.post("/webhooks/sms/inbound", json={
                    "from_number": "+12015550174",
                    "body": "Aspen west door is jammed",
                    "message_id": "SM-486-zero-1",
                })
                self.assertEqual(rt2.status_code, 200, rt2.text)
                self.assertNotEqual(rt2.json()["reply"], r1.json()["reply"])
                self.assertEqual(len(submitted), 5)
                # Retry in T2 gets T2's recorded outcome
                rt2_again = client.post("/webhooks/sms/inbound", json={
                    "from_number": "+12015550174",
                    "body": "Aspen west door is jammed",
                    "message_id": "SM-486-zero-1",
                })
                self.assertEqual(rt2_again.json(), rt2.json())
                self.assertEqual(len(submitted), 5)
            # Retry in T1 still gets T1's recorded outcome
            rt1_again = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174",
                "body": "Aspen west door is jammed",
                "message_id": "SM-486-zero-1",
            })
            self.assertEqual(rt1_again.json(), r1.json())
            self.assertEqual(len(submitted), 5)
            elevated_flag[0] = False

            # 5. Consent (STOP / START / STOP ALL), INFO, HELP, queued all replay
            #    without repeating side effects.
            r_stop = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174", "body": "STOP",
                "message_id": "SM-486-stop-1",
            })
            self.assertEqual(r_stop.status_code, 200)
            self.assertEqual(r_stop.json()["disposition"], "consent")
            sup_count = len(suppressed_calls)
            r_stop_retry = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174", "body": "STOP",
                "message_id": "SM-486-stop-1",
            })
            self.assertEqual(r_stop_retry.json(), r_stop.json())
            self.assertEqual(len(suppressed_calls), sup_count)

            r_start = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174", "body": "START",
                "message_id": "SM-486-start-1",
            })
            self.assertEqual(r_start.json()["disposition"], "consent")
            sup_count = len(suppressed_calls)
            # Delayed retry of old STOP does NOT opt back out
            r_stop_late = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174", "body": "STOP",
                "message_id": "SM-486-stop-1",
            })
            self.assertEqual(r_stop_late.json(), r_stop.json())
            self.assertEqual(len(suppressed_calls), sup_count)

            r_stopall = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174", "body": "STOP ALL",
                "message_id": "SM-486-stopall-1",
            })
            self.assertEqual(r_stopall.json()["reply"], api.SMS_STOP_ALL_REPLY)
            sup_count = len(suppressed_calls)
            r_stopall_retry = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174", "body": "STOP ALL",
                "message_id": "SM-486-stopall-1",
            })
            self.assertEqual(r_stopall_retry.json(), r_stopall.json())
            self.assertEqual(len(suppressed_calls), sup_count)

            r_info = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174", "body": "INFO",
                "message_id": "SM-486-info-1",
            })
            self.assertEqual(r_info.json()["disposition"], "help")
            before_sub = len(submitted)
            r_info_retry = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174", "body": "ordinary report text",
                "message_id": "SM-486-info-1",
            })
            self.assertEqual(r_info_retry.json(), r_info.json())
            self.assertEqual(len(submitted), before_sub)

            next_disposition[0] = "overflowed"
            r_q = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174", "body": "HELP",
                "message_id": "SM-486-help-1",
            })
            self.assertEqual(r_q.json(), {
                "reply": api.SMS_HELP_REPLY, "disposition": "queued",
                "emergency_redirect": True,
            })
            before_sub = len(submitted)
            r_q_retry = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174", "body": "HELP",
                "message_id": "SM-486-help-1",
            })
            self.assertEqual(r_q_retry.json(), r_q.json())
            self.assertEqual(len(submitted), before_sub)
            next_disposition[0] = "admitted"

            # 6. Retention expiry (injected clock == expires_at): admits fresh intake
            #    and records new outcome.
            db.now = BASE_NOW + api.SMS_INBOUND_IDEMPOTENCY_RETENTION
            before_sub = len(submitted)
            r1_expired = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174",
                "body": "there is smoke in Aspen",
                "message_id": "SM-486-zero-1",
            })
            self.assertEqual(r1_expired.status_code, 200, r1_expired.text)
            self.assertEqual(len(submitted), before_sub + 1)
            self.assertTrue(r1_expired.json()["emergency_redirect"])
            self.assertNotEqual(r1_expired.json(), r1.json())
            # Retry within renewed window returns the new outcome without re-submitting
            r1_renewed_retry = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174",
                "body": "something else",
                "message_id": "SM-486-zero-1",
            })
            self.assertEqual(r1_renewed_retry.json(), r1_expired.json())
            self.assertEqual(len(submitted), before_sub + 1)

            # 7. Failure rollback: failed intake leaves no idempotency record,
            #    so retry succeeds cleanly.
            fail_next_submit[0] = True
            r_fail = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174",
                "body": "broken light in hallway",
                "message_id": "SM-486-rollback-1",
            })
            self.assertEqual(r_fail.status_code, 500)
            self.assertNotIn((T1, "SM-486-rollback-1"), db.deliveries)
            r_recover = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174",
                "body": "broken light in hallway",
                "message_id": "SM-486-rollback-1",
            })
            self.assertEqual(r_recover.status_code, 200, r_recover.text)
            self.assertIn((T1, "SM-486-rollback-1"), db.deliveries)

            # 8. Failure on delivery insert rolls back consent write atomically.
            db.inject_delivery_insert_error = True
            before_contacts = len(db.contacts)
            r_fail_ins = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174", "body": "START",
                "message_id": "SM-486-rollback-2",
            })
            db.inject_delivery_insert_error = False
            self.assertEqual(r_fail_ins.status_code, 500)
            self.assertEqual(len(db.contacts), before_contacts)
            self.assertNotIn((T1, "SM-486-rollback-2"), db.deliveries)

            # 9. Savepoint isolation when ride_back._fictional fails on Spanish cry.
            fail_next_fictional[0] = True
            r_es_fallback = client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550174", "body": "ayuda",
                "message_id": "SM-486-es-fallback-1",
            })
            self.assertEqual(r_es_fallback.status_code, 200, r_es_fallback.text)
            self.assertTrue(r_es_fallback.json()["emergency_redirect"])
            self.assertIn((T1, "SM-486-es-fallback-1"), db.deliveries)

    def test_migration_0153_and_ledger_contract(self):
        sql_path = ROOT / "db/migrations/0153_inbound_sms_carrier_idempotency.sql"
        ledger_path = ROOT / "db/migrations/0153_inbound_sms_carrier_idempotency.ledger.toml"
        self.assertTrue(sql_path.is_file(), f"missing {sql_path}")
        self.assertTrue(ledger_path.is_file(), f"missing {ledger_path}")
        sql = sql_path.read_text(encoding="utf-8")
        self.assertIn("CREATE TABLE spine.sms_inbound_deliveries", sql)
        self.assertIn("ALTER TABLE spine.sms_inbound_deliveries ENABLE ROW LEVEL SECURITY;", sql)
        self.assertIn("ALTER TABLE spine.sms_inbound_deliveries FORCE ROW LEVEL SECURITY;", sql)
        self.assertIn("USING (tenant_id = spine.current_tenant())", sql)
        self.assertIn("WITH CHECK (tenant_id = spine.current_tenant())", sql)
        self.assertIn("SET search_path = pg_catalog, pg_temp", sql)
        self.assertIn("spine.is_visible_text(carrier_message_id)", sql)
        self.assertIn("pg_catalog.isfinite(recorded_at)", sql)
        self.assertIn("pg_catalog.isfinite(expires_at)", sql)
        self.assertIn("expires_at > recorded_at", sql)
        self.assertIn("pg_catalog.pg_roles", sql)
        self.assertIn("rolsuper", sql)
        self.assertNotIn("CURRENT_USER = 'spine_app'", sql)
        self.assertEqual(len(re.findall(r"ENABLE ALWAYS TRIGGER", sql)), 2)
        self.assertIn("VALUES ('0153', '(computed by the apply harness at apply time)')", sql)
        self.assertNotIn("standard_conforming_strings", sql)
        self.assertNotIn("U&", sql)
        self.assertNotRegex(sql, r"\bBETWEEN\b")
        ledger = tomllib.loads(ledger_path.read_text(encoding="utf-8"))
        self.assertEqual(ledger, {
            "weakenings": [],
            "always_triggers": 2,
            "enable_rls": 1,
        })


class SmsInbound486LivePg18Test(unittest.TestCase):
    """Live PostgreSQL 18 integration tests for Issue #486."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._prev_dsn = os.environ.get("SPINE_DATABASE_URL")
        cls._prev_tenant = os.environ.get("SPINE_TENANT_ID")
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T_A
        cls.client = TestClient(api.app, raise_server_exceptions=False)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            for tid, slug, name in (
                (T_A, "fictional-north-486", "Fictional North 486"),
                (T_B, "fictional-west-486", "Fictional West 486"),
                (T_RACE, "fictional-race-486", "Fictional Race 486"),
            ):
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                    "VALUES (%s, %s, %s, true) "
                    "ON CONFLICT (tenant_id) DO NOTHING",
                    (tid, slug, name))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_A,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        if cls._prev_dsn is None:
            os.environ.pop("SPINE_DATABASE_URL", None)
        else:
            os.environ["SPINE_DATABASE_URL"] = cls._prev_dsn
        if cls._prev_tenant is None:
            os.environ.pop("SPINE_TENANT_ID", None)
        else:
            os.environ["SPINE_TENANT_ID"] = cls._prev_tenant

    def _post(self, from_number: str, body: str, message_id: str | None = None,
              *, tenant_id: str = T_A):
        payload = {"from_number": from_number, "body": body}
        if message_id is not None:
            payload["message_id"] = message_id
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": tenant_id}):
            return self.client.post("/webhooks/sms/inbound", json=payload)

    def _report_count(self, tenant_id: str, reporter_ref: str) -> int:
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "SELECT count(*) FROM spine.reports "
                "WHERE tenant_id = %s AND reporter_ref = %s",
                (tenant_id, reporter_ref))
            return cur.fetchone()[0]

    def _overflow_count(self, tenant_id: str, reporter_ref: str) -> int:
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "SELECT count(*) FROM spine.intake_overflow "
                "WHERE tenant_id = %s AND payload->>'reporter_ref' = %s",
                (tenant_id, reporter_ref))
            return cur.fetchone()[0]

    def _contact_count(self, tenant_id: str, member_ref: str) -> int:
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "SELECT count(*) FROM spine.member_contacts "
                "WHERE tenant_id = %s AND member_ref = %s",
                (tenant_id, member_ref))
            return cur.fetchone()[0]

    def _suppression_count(self, tenant_id: str, endpoint: str) -> int:
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "SELECT count(*) FROM spine.channel_suppressions "
                "WHERE tenant_id = %s AND channel = 'sms' AND endpoint = %s",
                (tenant_id, endpoint))
            return cur.fetchone()[0]

    def test_same_message_id_delivered_twice_creates_one_report_and_repeats_outcome(self):
        num = "+12015550161"
        msg_id = "SM-486-live-report-01"
        first = self._post(num, "The south gate latch is stuck open.", msg_id)
        self.assertEqual(first.status_code, 200, first.text)
        self.assertEqual(first.json()["disposition"], "admitted")
        self.assertEqual(self._report_count(T_A, num), 1)

        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_A,))
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'report.received' "
                "AND payload->'_actor'->>'ref' = %s", (T_A, num))
            staged_before = cur.fetchone()[0]
        self.assertEqual(staged_before, 1)

        # Retry with same message_id even after breaker flips open and body alters
        with mock.patch.object(api, "_safety_line_elevated", return_value=True):
            again = self._post(num, "there is a fire in the south gate", msg_id)
        self.assertEqual(again.status_code, 200, again.text)
        self.assertEqual(again.json(), first.json())
        self.assertEqual(self._report_count(T_A, num), 1)
        self.assertEqual(self._overflow_count(T_A, num), 0)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_A,))
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'report.received' "
                "AND payload->'_actor'->>'ref' = %s", (T_A, num))
            self.assertEqual(cur.fetchone()[0], 1)

    def test_distinct_message_ids_with_identical_text_admit_separately(self):
        num = "+12015550162"
        body = "The cedar hallway exit light is out."
        r1 = self._post(num, body, "SM-486-live-distinct-01")
        r2 = self._post(num, body, "SM-486-live-distinct-02")
        self.assertEqual(r1.status_code, 200, r1.text)
        self.assertEqual(r2.status_code, 200, r2.text)
        self.assertEqual(self._report_count(T_A, num), 2)

    def test_omitted_message_id_preserves_existing_behavior(self):
        num = "+12015550163"
        body = "The oak north ramp railing is loose."
        r1 = self._post(num, body, None)
        r2 = self._post(num, body, None)
        self.assertEqual(r1.status_code, 200, r1.text)
        self.assertEqual(r2.status_code, 200, r2.text)
        self.assertEqual(self._report_count(T_A, num), 2)

    def test_consent_help_info_and_emergency_retries_write_once(self):
        num = "+12015550164"
        member = "m-486-consent-01"
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_A,))
            for ch, ep in (("sms", num), ("email", f"{member}@example.edu")):
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                    "channel, endpoint, source, as_of, mirrored_at) VALUES "
                    "(%s, %s, %s, %s, 'sis.contacts', now() - interval '1 hour', now())",
                    (T_A, member, ch, ep))

        # STOP -> START -> delayed retry of STOP must NOT re-opt-out or write rows
        r_stop = self._post(num, "STOP", "SM-486-live-stop-01")
        self.assertEqual(r_stop.status_code, 200, r_stop.text)
        self.assertEqual(r_stop.json()["disposition"], "consent")
        r_start = self._post(num, "START", "SM-486-live-start-01")
        self.assertEqual(r_start.status_code, 200, r_start.text)
        self.assertEqual(r_start.json()["disposition"], "consent")

        contacts_after_start = self._contact_count(T_A, member)
        sup_after_start = self._suppression_count(T_A, num)

        r_stop_retry = self._post(num, "STOP", "SM-486-live-stop-01")
        self.assertEqual(r_stop_retry.status_code, 200, r_stop_retry.text)
        self.assertEqual(r_stop_retry.json(), r_stop.json())
        self.assertEqual(self._contact_count(T_A, member), contacts_after_start)
        self.assertEqual(self._suppression_count(T_A, num), sup_after_start)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_A,))
            cur.execute(
                "SELECT opted_out FROM spine.member_contacts "
                "WHERE tenant_id = %s AND member_ref = %s AND channel = 'sms' "
                "AND superseded_at IS NULL", (T_A, member))
            self.assertEqual(cur.fetchone()[0], False,
                             "delayed STOP retry re-opted out a member who sent START")

        # STOP ALL + retry
        r_stop_all = self._post(num, "STOP ALL", "SM-486-live-stopall-01")
        self.assertEqual(r_stop_all.status_code, 200, r_stop_all.text)
        self.assertEqual(r_stop_all.json()["reply"], api.SMS_STOP_ALL_REPLY)
        c_after = self._contact_count(T_A, member)
        s_after = self._suppression_count(T_A, num)
        r_stop_all_retry = self._post(num, "STOP ALL", "SM-486-live-stopall-01")
        self.assertEqual(r_stop_all_retry.json(), r_stop_all.json())
        self.assertEqual(self._contact_count(T_A, member), c_after)
        self.assertEqual(self._suppression_count(T_A, num), s_after)

        # INFO + retry with report body -> still help, 0 reports
        info_num = "+12015550165"
        r_info = self._post(info_num, "INFO", "SM-486-live-info-01")
        self.assertEqual(r_info.status_code, 200, r_info.text)
        self.assertEqual(r_info.json()["disposition"], "help")
        r_info_retry = self._post(info_num, "water leak in room 202",
                                  "SM-486-live-info-01")
        self.assertEqual(r_info_retry.json(), r_info.json())
        self.assertEqual(self._report_count(T_A, info_num), 0)

        # HELP + retry -> 1 report, identical HELP reply
        help_num = "+12015550166"
        r_help = self._post(help_num, "HELP", "SM-486-live-help-01")
        self.assertEqual(r_help.status_code, 200, r_help.text)
        self.assertEqual(r_help.json()["reply"], api.SMS_HELP_REPLY)
        self.assertTrue(r_help.json()["emergency_redirect"])
        self.assertEqual(self._report_count(T_A, help_num), 1)
        r_help_retry = self._post(help_num, "HELP", "SM-486-live-help-01")
        self.assertEqual(r_help_retry.json(), r_help.json())
        self.assertEqual(self._report_count(T_A, help_num), 1)

        # Emergency/tripwire + retry -> 1 report, identical redirect reply
        em_num = "+12015550167"
        r_em = self._post(em_num, "there is a fire in the stairwell",
                          "SM-486-live-em-01")
        self.assertEqual(r_em.status_code, 200, r_em.text)
        self.assertTrue(r_em.json()["emergency_redirect"])
        self.assertEqual(self._report_count(T_A, em_num), 1)
        r_em_retry = self._post(em_num, "there is a fire in the stairwell",
                                "SM-486-live-em-01")
        self.assertEqual(r_em_retry.json(), r_em.json())
        self.assertEqual(self._report_count(T_A, em_num), 1)

    def test_queued_overflow_retry_creates_one_overflow_row(self):
        num = "+12015550168"
        body = "The maple east bench slat is cracked."
        # Trigger burst collapse on identical text (tolerance is 2 -> 3rd queues).
        self._post(num, body, "SM-486-live-q-seed-1")
        self._post(num, body, "SM-486-live-q-seed-2")
        r_q = self._post(num, body, "SM-486-live-q-01")
        self.assertEqual(r_q.status_code, 200, r_q.text)
        self.assertEqual(r_q.json()["disposition"], "queued")
        self.assertEqual(self._overflow_count(T_A, num), 1)

        r_q_retry = self._post(num, body, "SM-486-live-q-01")
        self.assertEqual(r_q_retry.status_code, 200, r_q_retry.text)
        self.assertEqual(r_q_retry.json(), r_q.json())
        self.assertEqual(self._overflow_count(T_A, num), 1)

    def test_tenant_isolation_and_spine_app_rls(self):
        shared_id = "SM-486-live-shared-tenant-id"
        num_a = "+12015550169"
        num_b = "+12015550170"
        ra = self._post(num_a, "Birch hall door closer is squeaking.",
                        shared_id, tenant_id=T_A)
        rb = self._post(num_b, "there is smoke in Birch hall",
                        shared_id, tenant_id=T_B)
        self.assertEqual(ra.status_code, 200, ra.text)
        self.assertEqual(rb.status_code, 200, rb.text)
        self.assertFalse(ra.json()["emergency_redirect"])
        self.assertTrue(rb.json()["emergency_redirect"])
        self.assertEqual(self._report_count(T_A, num_a), 1)
        self.assertEqual(self._report_count(T_B, num_b), 1)

        # Retries in each tenant get that tenant's own recorded outcome
        self.assertEqual(
            self._post(num_a, "changed", shared_id, tenant_id=T_A).json(),
            ra.json())
        self.assertEqual(
            self._post(num_b, "changed", shared_id, tenant_id=T_B).json(),
            rb.json())
        self.assertEqual(self._report_count(T_A, num_a), 1)
        self.assertEqual(self._report_count(T_B, num_b), 1)

        # Verify spine_app (NOBYPASSRLS) sees only its own tenant's row,
        # sees zero rows when app.tenant_id is unset, and cannot DELETE.
        with psycopg.connect(db_util.DSN) as c:
            with c.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_app")
                cur.execute("SELECT set_config('app.tenant_id', '', true)")
                cur.execute(
                    "SELECT tenant_id::text FROM spine.sms_inbound_deliveries "
                    "WHERE carrier_message_id = %s", (shared_id,))
                self.assertEqual(cur.fetchall(), [])
                cur.execute("SELECT set_config('app.tenant_id', %s, true)", (T_A,))
                cur.execute(
                    "SELECT tenant_id::text, emergency_redirect "
                    "FROM spine.sms_inbound_deliveries "
                    "WHERE carrier_message_id = %s", (shared_id,))
                self.assertEqual(cur.fetchall(), [(T_A, False)])
                with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                    cur.execute(
                        "DELETE FROM spine.sms_inbound_deliveries "
                        "WHERE tenant_id = %s AND carrier_message_id = %s",
                        (T_A, shared_id))
            c.rollback()

    def test_retention_expiry_admits_fresh_intake_and_guard_trigger_holds(self):
        num = "+12015550177"
        msg_id = "SM-486-live-expire-01"
        r1 = self._post(num, "First message before retention expiry.", msg_id)
        self.assertEqual(r1.status_code, 200, r1.text)
        self.assertEqual(self._report_count(T_A, num), 1)

        # (a) Non-superuser roles (spine_app and any inherited NOSUPERUSER role)
        # cannot UPDATE an active row at all — blocking both 1-step outcome
        # tampering and the 2-step clock-backdate + overwrite bypass.
        with psycopg.connect(db_util.DSN) as c:
            with c.cursor() as cur:
                for bad_app_sql in (
                    "UPDATE spine.sms_inbound_deliveries SET reply = 'tampered' "
                    "WHERE tenant_id = %s AND carrier_message_id = %s",
                    "UPDATE spine.sms_inbound_deliveries "
                    "SET expires_at = now() - interval '1 second' "
                    "WHERE tenant_id = %s AND carrier_message_id = %s",
                    "UPDATE spine.sms_inbound_deliveries "
                    "SET recorded_at = now() - interval '73 hours', "
                    "expires_at = now() - interval '1 second' "
                    "WHERE tenant_id = %s AND carrier_message_id = %s",
                ):
                    cur.execute("SET LOCAL ROLE spine_app")
                    cur.execute("SELECT set_config('app.tenant_id', %s, true)", (T_A,))
                    with self.assertRaises(psycopg.errors.CheckViolation):
                        cur.execute(bad_app_sql, (T_A, msg_id))
                    c.rollback()
                # Inherited NOSUPERUSER role (not named spine_app) is also refused.
                cur.execute("CREATE ROLE probe_486_nosuper NOLOGIN NOSUPERUSER "
                            "NOBYPASSRLS IN ROLE spine_app")
                cur.execute("SET LOCAL ROLE probe_486_nosuper")
                cur.execute("SELECT set_config('app.tenant_id', %s, true)", (T_A,))
                with self.assertRaises(psycopg.errors.CheckViolation):
                    cur.execute(
                        "UPDATE spine.sms_inbound_deliveries "
                        "SET recorded_at = now() - interval '73 hours', "
                        "expires_at = now() - interval '1 second' "
                        "WHERE tenant_id = %s AND carrier_message_id = %s",
                        (T_A, msg_id))
                c.rollback()

        # (b) Infinite timestamps, non-ordered windows (expires_at <= recorded_at),
        # and invisible/bidi carrier_message_ids are refused at SQL CHECK boundary.
        with psycopg.connect(db_util.DSN) as c:
            with c.cursor() as cur:
                for bad_window_sql, params in (
                    ("INSERT INTO spine.sms_inbound_deliveries "
                     "(tenant_id, carrier_message_id, reply, disposition, "
                     "emergency_redirect, recorded_at, expires_at) "
                     "VALUES (%s, 'SM-486-inf-1', 'ok', 'admitted', false, "
                     "now(), 'infinity'::timestamptz)", (T_A,)),
                    ("INSERT INTO spine.sms_inbound_deliveries "
                     "(tenant_id, carrier_message_id, reply, disposition, "
                     "emergency_redirect, recorded_at, expires_at) "
                     "VALUES (%s, 'SM-486-rev-1', 'ok', 'admitted', false, "
                     "now(), now() - interval '1 second')", (T_A,)),
                    ("INSERT INTO spine.sms_inbound_deliveries "
                     "(tenant_id, carrier_message_id, reply, disposition, "
                     "emergency_redirect, recorded_at, expires_at) "
                     "VALUES (%s, %s, 'ok', 'admitted', false, "
                     "now(), now() + interval '1 hour')", (T_A, "\u200b")),
                    ("INSERT INTO spine.sms_inbound_deliveries "
                     "(tenant_id, carrier_message_id, reply, disposition, "
                     "emergency_redirect, recorded_at, expires_at) "
                     "VALUES (%s, %s, 'ok', 'admitted', false, "
                     "now(), now() + interval '1 hour')", (T_A, "SM\u202e486")),
                    ("UPDATE spine.sms_inbound_deliveries "
                     "SET expires_at = now() - interval '1 second' "
                     "WHERE tenant_id = %s AND carrier_message_id = %s",
                     (T_A, msg_id)),
                ):
                    cur.execute("SELECT set_config('app.tenant_id', %s, true)", (T_A,))
                    with self.assertRaises(psycopg.errors.CheckViolation):
                        cur.execute(bad_window_sql, params)
                    c.rollback()

        # While active, guard trigger refuses outcome rewrite, clock extension,
        # active DELETE, and TRUNCATE (even under session_replication_role=replica).
        for replica in (False, True):
            with psycopg.connect(db_util.DSN) as c:
                with c.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, true)", (T_A,))
                    if replica:
                        cur.execute("SET LOCAL session_replication_role = replica")
                    for bad_sql in (
                        "UPDATE spine.sms_inbound_deliveries SET reply = 'tampered' "
                        "WHERE tenant_id = %s AND carrier_message_id = %s",
                        "UPDATE spine.sms_inbound_deliveries "
                        "SET expires_at = expires_at + interval '1 hour' "
                        "WHERE tenant_id = %s AND carrier_message_id = %s",
                        "DELETE FROM spine.sms_inbound_deliveries "
                        "WHERE tenant_id = %s AND carrier_message_id = %s",
                    ):
                        with self.assertRaises(psycopg.errors.CheckViolation):
                            cur.execute(bad_sql, (T_A, msg_id))
                        c.rollback()
                        cur.execute("SELECT set_config('app.tenant_id', %s, true)", (T_A,))
                        if replica:
                            cur.execute("SET LOCAL session_replication_role = replica")
                    with self.assertRaises(psycopg.errors.CheckViolation):
                        cur.execute("TRUNCATE spine.sms_inbound_deliveries")
                    c.rollback()

        # (c) Owner test fixture shifts both recorded_at and expires_at earlier
        # together (keeping expires_at > recorded_at) to reach post-expiry renewal.
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_A,))
            cur.execute(
                "UPDATE spine.sms_inbound_deliveries "
                "SET recorded_at = now() - interval '73 hours', "
                "expires_at = now() - interval '1 second' "
                "WHERE tenant_id = %s AND carrier_message_id = %s",
                (T_A, msg_id))

        # Reused message_id after expiry admits fresh intake and renews outcome
        r2 = self._post(num, "there is a fire in the east stairwell", msg_id)
        self.assertEqual(r2.status_code, 200, r2.text)
        self.assertTrue(r2.json()["emergency_redirect"])
        self.assertNotEqual(r2.json(), r1.json())
        self.assertEqual(self._report_count(T_A, num), 2)

        # Subsequent retry within the renewed window returns the new outcome
        r3 = self._post(num, "ordinary text after renewal", msg_id)
        self.assertEqual(r3.status_code, 200, r3.text)
        self.assertEqual(r3.json(), r2.json())
        self.assertEqual(self._report_count(T_A, num), 2)

    def test_concurrent_retry_race_creates_exactly_one_report(self):
        num = "+12015550178"
        msg_id = "SM-486-live-race-01"
        body = "Concurrent carrier retry on south elevator."
        barrier = threading.Barrier(2)
        results: list = [None, None]
        errors: list = []

        def worker(idx: int):
            try:
                client = TestClient(api.app, raise_server_exceptions=False)
                barrier.wait(timeout=10)
                results[idx] = client.post("/webhooks/sms/inbound", json={
                    "from_number": num, "body": body, "message_id": msg_id,
                })
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        t1 = threading.Thread(target=worker, args=(0,))
        t2 = threading.Thread(target=worker, args=(1,))
        t1.start()
        t2.start()
        t1.join(timeout=30)
        t2.join(timeout=30)
        self.assertEqual(errors, [])
        self.assertEqual(results[0].status_code, 200, results[0].text)
        self.assertEqual(results[1].status_code, 200, results[1].text)
        self.assertEqual(results[0].json(), results[1].json())
        self.assertEqual(self._report_count(T_A, num), 1)

    def test_concurrent_retry_race_across_noncanonical_uuid_formats_creates_one_report(self):
        """Two concurrent threads presenting different UUID spellings of the
        same tenant (uppercase hyphenated vs 32-hex) + identical message_id
        must serialize on the same canonical advisory lock and commit 1 report."""
        num = "+12015550181"
        msg_id = "SM-486-live-race-uuid-01"
        body = "Concurrent carrier retry with mixed UUID spellings."
        variants = (T_RACE.upper(), T_RACE.replace("-", ""))
        self.assertNotEqual(variants[0], T_RACE)
        self.assertNotEqual(variants[1], T_RACE)
        barrier = threading.Barrier(2)
        results: list = [None, None]
        errors: list = []
        assigned = iter(variants)
        assign_lock = threading.Lock()
        seen_variants: list[str] = []
        real_environ = api.os.environ

        class _PerRequestTenantEnv:
            def __getitem__(self, key):
                if key == "SPINE_TENANT_ID":
                    with assign_lock:
                        val = next(assigned)
                        seen_variants.append(val)
                        return val
                return real_environ[key]

            def get(self, key, default=None):
                if key == "SPINE_TENANT_ID":
                    return self[key]
                return real_environ.get(key, default)

        def worker(idx: int):
            try:
                client = TestClient(api.app, raise_server_exceptions=False)
                barrier.wait(timeout=10)
                results[idx] = client.post("/webhooks/sms/inbound", json={
                    "from_number": num, "body": body, "message_id": msg_id,
                })
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        with mock.patch.object(api.os, "environ", _PerRequestTenantEnv()):
            t1 = threading.Thread(target=worker, args=(0,))
            t2 = threading.Thread(target=worker, args=(1,))
            t1.start()
            t2.start()
            t1.join(timeout=30)
            t2.join(timeout=30)
        self.assertEqual(errors, [])
        self.assertEqual(sorted(seen_variants), sorted(variants))
        self.assertEqual(results[0].status_code, 200, results[0].text)
        self.assertEqual(results[1].status_code, 200, results[1].text)
        self.assertEqual(results[0].json(), results[1].json())
        self.assertEqual(self._report_count(T_RACE, num), 1)

    def test_failure_rollback_leaves_no_stale_idempotency_record(self):
        # Case A: submit_report fails mid-transaction -> nothing committed, retry succeeds.
        num_a = "+12015550179"
        msg_a = "SM-486-live-fail-a"
        with mock.patch.object(api, "submit_report",
                               side_effect=RuntimeError("injected mid-tx failure")):
            r_fail = self._post(num_a, "Stairwell rail is loose.", msg_a)
        self.assertEqual(r_fail.status_code, 500)
        self.assertEqual(self._report_count(T_A, num_a), 0)
        r_ok = self._post(num_a, "Stairwell rail is loose.", msg_a)
        self.assertEqual(r_ok.status_code, 200, r_ok.text)
        self.assertEqual(self._report_count(T_A, num_a), 1)

        # Case B: delivery-table INSERT fails after submit_report -> report rolled back too.
        num_b = "+12015550180"
        msg_b = "SM-486-live-fail-b"
        real_execute = psycopg.Cursor.execute

        def fail_on_delivery_insert(cur, query, params=None, **kw):
            if isinstance(query, str) and "INSERT INTO spine.sms_inbound_deliveries" in query:
                raise psycopg.OperationalError("injected delivery insert crash")
            return real_execute(cur, query, params, **kw)

        with mock.patch.object(psycopg.Cursor, "execute", fail_on_delivery_insert):
            r_fail_b = self._post(num_b, "Lobby door hinge is bent.", msg_b)
        self.assertEqual(r_fail_b.status_code, 500)
        self.assertEqual(self._report_count(T_A, num_b), 0,
                         "report committed despite failed idempotency insert")
        r_ok_b = self._post(num_b, "Lobby door hinge is bent.", msg_b)
        self.assertEqual(r_ok_b.status_code, 200, r_ok_b.text)
        self.assertEqual(self._report_count(T_A, num_b), 1)


if __name__ == "__main__":
    unittest.main()
