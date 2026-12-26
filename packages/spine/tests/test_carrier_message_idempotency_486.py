"""Wave Z (#486 + #812 step R4) — Inbound SMS carrier message idempotency and
delivery-reply honesty, verified offline (zero-DB, runs in `road/check-fast`).

Failure modes explicitly named and tested (RED before implementation, GREEN
after):
  1. Duplicate fictional carrier delivery within its retention window
     (accepting `carrier_message_id`, `MessageSid`, or `message_sid`) must
     produce ONE intake / report / consent act / reply and repeat the exact
     recorded outcome — never a second report, consent act, or follow-up.
  2. A distinct carrier message ID carrying the exact same phone and text is
     admitted separately.
  3. Consent acts (`STOP`, `STOP ALL`, `START`), `INFO`, and `HELP` with a
     carrier message ID are deduplicated on retry: a stale delayed `STOP`
     retry arriving after a newer distinct `START` must NOT clobber the
     member's later opt-in.
  4. Requests carrying NO carrier message ID preserve exact backwards
     compatibility (zero extra DB connections on `INFO` or mocked consent).
  5. Malformed carrier message IDs (empty, whitespace/invisible-only,
     leading/trailing whitespace, NUL, lone surrogate, newline/control chars,
     bidi overrides, >256 chars, duplicate aliases, extra fields) are refused
     with fixed HTTP 400 `{"detail": "Invalid inbound message."}`, zero echo,
     and zero DB connection opened; webhook signature verification (403)
     keeps strict precedence ahead of validation and DB access.
  6. Identifier scope preserves strict tenant separation (`FORCE RLS` +
     `(tenant_id, channel, carrier_message_id)` + `assert_session_tenant`).
  7. Retention window uses the campus's active approved `spine.retention_policies`
     schedule when available (storing `policy_ref` and setting `expires_at`
     from `retention_seconds`), falls back to the bounded provisional window
     when unconfigured, re-admits after expiry, and supports tenant-scoped
     expired-row sweeping (`sweep_expired_carrier_receipts`).
  8. Concurrent duplicate deliveries serialize atomically on the per-delivery
     advisory transaction lock: one worker commits report + receipt, the
     waiting duplicate replays the committed outcome with zero duplicate
     intake; if the first worker fails and rolls back, the waiting worker
     processes cleanly; distinct IDs do not block each other.
  9. DD-050 savepoint isolation: a lookup or write failure of the replay table
     never costs a texter her report, her STOP, or her emergency hold/page,
     whereas a concurrent duplicate wait error (`DeadlockDetected`,
     `LockNotAvailable`, `QueryCanceled`) or dead connection is never
     silently swallowed into double-filing.
 10. #812 step R4 delivery-reply honesty: a delivery whose reply claims
     `queued` / `not yet processed` when it was actually filed is caught
     loudly; both `test_81` and `test_R4` expectedFailure marks are lifted
     and `walk_attack_case.Breaks.SOUND` / `test_completion_walk_attack_i.MARKED`
     reflect R4 walking.
 11. Migration 0167, its ledger, and `db/field_purposes.toml` obey every
     static migration corpus law (RLS, FORCE RLS, policy, ENABLE ALWAYS
     triggers, pinned search_path, zero forbidden shapes, 100% column
     manifest coverage).
"""
from __future__ import annotations

import ast
import copy
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import importlib
import json
import os
import pathlib
import re
import sys
import threading
import tomllib
import unittest
from unittest import mock

import psycopg
from fastapi.testclient import TestClient

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from packages.spine.api import app as api  # noqa: E402
from packages.spine.tests import lock_waits  # noqa: E402
from packages.spine.tests.sqltext import strip_comments  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-0000000000a1"
TENANT_B = "00000000-0000-4000-8000-0000000000b2"
PHONE_1 = "+12015550181"
PHONE_2 = "+12015550182"
PHONE_3 = "+12015550183"
SMS_SECRET = "fictional-sms-webhook-secret-486"

MIGRATION_STEM = "0167_carrier_message_idempotency"
MIGRATION_SQL = REPO / "db" / "migrations" / f"{MIGRATION_STEM}.sql"
MIGRATION_LEDGER = REPO / "db" / "migrations" / f"{MIGRATION_STEM}.ledger.toml"
FIELD_PURPOSES = REPO / "db" / "field_purposes.toml"


def _hmac_sha256(secret: str, raw: bytes) -> str:
    return "sha256=" + hmac.new(secret.encode("utf-8"), raw, hashlib.sha256).hexdigest()


@contextmanager
def _clean_webhook_env(**overrides: str):
    keys = (
        "SPINE_TENANT_ID",
        "SPINE_WEBHOOK_REQUIRE_SIGNATURE",
        "SPINE_SMS_WEBHOOK_SECRET",
        "SPINE_SMS_WEBHOOK_URL",
    )
    saved = {k: os.environ.get(k) for k in keys}
    try:
        for k in keys:
            os.environ.pop(k, None)
        for k, v in overrides.items():
            os.environ[k] = v
        yield
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class _PgCarrierStore:
    """In-memory PostgreSQL-semantics store with FORCE RLS, transactional
    savepoints, per-key advisory transaction locks, retention policies,
    member contacts, suppressions, reports, and controllable clock."""

    def __init__(self, *, now: datetime | None = None):
        self._mu = threading.Lock()
        self._lock_table_mu = threading.Lock()
        self._advisory_locks: dict[str, threading.Lock] = {}
        # A second delivery has shown its hand: it waits for an advisory lock
        # (whose key is then listed), or it went past without waiting.
        self.second_seen = threading.Event()
        self.waited_for: list[str] = []
        self.now: datetime = now or datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc)
        self.tenants: dict[str, dict] = {
            TENANT_A: {"synthetic": True},
            TENANT_B: {"synthetic": True},
        }
        # key: (tenant_id, channel, carrier_message_id) -> dict
        self.receipts: dict[tuple[str, str, str], dict] = {}
        # list of policy dicts: {tenant_id, data_class, policy_ref, retention_seconds, superseded_at}
        self.retention_policies: list[dict] = []
        # list of member_contacts rows
        self.member_contacts: list[dict] = []
        # list of channel_suppressions rows
        self.channel_suppressions: list[dict] = []
        # list of filed reports
        self.reports: list[dict] = []
        # optional fault injections (callable or exception instance)
        self.fail_receipt_lookup: BaseException | None = None
        self.fail_receipt_write: BaseException | None = None
        self.fail_lock_wait: BaseException | None = None
        self.fail_policy_read: BaseException | None = None
        self.fail_provider_health: BaseException | None = None
        self.provider_health_open: bool = False
        self.active_conns: int = 0
        self.max_concurrent_conns: int = 0
        self.total_conns_opened: int = 0
        self._conn_mu = threading.Lock()

    def advisory_lock(self, key: str) -> threading.Lock:
        with self._lock_table_mu:
            lk = self._advisory_locks.get(key)
            if lk is None:
                lk = threading.Lock()
                self._advisory_locks[key] = lk
            return lk

    def snapshot(self) -> dict:
        with self._mu:
            return {
                "receipts": copy.deepcopy(self.receipts),
                "member_contacts": copy.deepcopy(self.member_contacts),
                "channel_suppressions": copy.deepcopy(self.channel_suppressions),
                "reports": copy.deepcopy(self.reports),
            }

    def commit_state(self, state: dict) -> None:
        with self._mu:
            self.receipts = state["receipts"]
            self.member_contacts = state["member_contacts"]
            self.channel_suppressions = state["channel_suppressions"]
            self.reports = state["reports"]

    def open_conn(self) -> "_PgCarrierConn":
        with self._conn_mu:
            self.active_conns += 1
            self.total_conns_opened += 1
            if self.active_conns > self.max_concurrent_conns:
                self.max_concurrent_conns = self.active_conns
        return _PgCarrierConn(self)

    def _on_conn_close(self) -> None:
        with self._conn_mu:
            self.active_conns = max(0, self.active_conns - 1)


class _PgCarrierConn:
    """Simulated autocommit psycopg 3 connection supporting nested
    `conn.transaction()` savepoints and per-transaction advisory locks."""

    def __init__(self, store: _PgCarrierStore):
        self.store = store
        self.autocommit = True
        self.closed = False
        self.broken = False
        self.session_tenant: str | None = None
        self._tx_depth = 0
        self._tx_stack: list[dict] = []
        self._held_locks: list[tuple[str, threading.Lock]] = []
        self._working: dict | None = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
        return False

    def close(self):
        self._release_locks()
        if not self.closed:
            self.closed = True
            self.store._on_conn_close()

    def _release_locks(self):
        while self._held_locks:
            _key, lk = self._held_locks.pop()
            lk.release()

    def _state(self) -> dict:
        if self._working is not None:
            return self._working
        return {
            "receipts": self.store.receipts,
            "member_contacts": self.store.member_contacts,
            "channel_suppressions": self.store.channel_suppressions,
            "reports": self.store.reports,
        }

    def _refresh_working_from_store_if_unmodified(self) -> None:
        """Under PostgreSQL READ COMMITTED, after waiting on a lock held by a
        committing peer, subsequent statements see freshly committed rows."""
        if self._working is not None:
            fresh = self.store.snapshot()
            self._working["receipts"] = fresh["receipts"]
            self._working["member_contacts"] = fresh["member_contacts"]
            self._working["channel_suppressions"] = fresh["channel_suppressions"]
            self._working["reports"] = fresh["reports"]

    def acquire_xact_lock(self, key: str) -> None:
        if self.store.fail_lock_wait is not None:
            raise self.store.fail_lock_wait
        if any(k == key for k, _ in self._held_locks):
            return
        lk = self.store.advisory_lock(key)
        if not lk.acquire(blocking=False):
            self.store.waited_for.append(key)
            self.store.second_seen.set()
            lk.acquire()
        self._held_locks.append((key, lk))
        # Simulate READ COMMITTED visibility of peer transactions committed
        # while we waited on this lock.
        self._refresh_working_from_store_if_unmodified()

    @contextmanager
    def transaction(self):
        if self._tx_depth == 0:
            self._working = self.store.snapshot()
            self._tx_depth = 1
            try:
                yield
                self.store.commit_state(self._working)
            except BaseException:
                self._working = None
                raise
            finally:
                self._tx_depth = 0
                self._working = None
                self._release_locks()
        else:
            # Savepoint inside an open outer transaction.
            saved = copy.deepcopy(self._working)
            self._tx_stack.append(saved)
            self._tx_depth += 1
            try:
                yield
                self._tx_stack.pop()
            except BaseException:
                self._working = self._tx_stack.pop()
                raise
            finally:
                self._tx_depth -= 1

    def cursor(self):
        return _PgCarrierCursor(self)


class _PgCarrierCursor:
    def __init__(self, conn: _PgCarrierConn):
        self.connection = conn
        self.closed = False
        self.rowcount = 0
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.closed = True
        return False

    def fetchone(self):
        if not self._rows:
            return None
        return self._rows.pop(0)

    def fetchall(self):
        out = list(self._rows)
        self._rows.clear()
        return out

    def _rls_tenant(self) -> str | None:
        return self.connection.session_tenant

    def execute(self, sql: str, params=None):
        params = tuple(params) if params is not None else ()
        norm = " ".join(sql.split())
        self._rows = []
        self.rowcount = 0
        store = self.connection.store
        state = self.connection._state()

        if "set_config('app.tenant_id'" in norm:
            val = params[0] if params else ""
            self.connection.session_tenant = val or None
            self._rows = [(val,)]
            return

        if "spine.current_tenant()" in norm and norm.startswith("SELECT"):
            self._rows = [(self.connection.session_tenant,)]
            return

        if "pg_advisory_xact_lock" in norm:
            key = str(params[0])
            self.connection.acquire_xact_lock(key)
            self._rows = [(None,)]
            return

        if "FROM spine.retention_policies" in norm:
            if store.fail_policy_read is not None:
                raise store.fail_policy_read
            tid, data_class = params[0], params[1]
            if self._rls_tenant() != tid:
                return
            for pol in store.retention_policies:
                if (
                    pol["tenant_id"] == tid
                    and pol["data_class"] == data_class
                    and pol["superseded_at"] is None
                ):
                    self._rows = [(pol["policy_ref"], pol["retention_seconds"])]
                    return
            return

        if "FROM intake_meta.carrier_message_receipts" in norm and norm.startswith("SELECT"):
            if store.fail_receipt_lookup is not None:
                raise store.fail_receipt_lookup
            tid, channel, cid = params[0], params[1], params[2]
            if self._rls_tenant() != tid:
                return
            rec = state["receipts"].get((tid, channel, cid))
            if rec is not None and rec["expires_at"] > store.now:
                self._rows = [(
                    rec["status_code"],
                    rec["disposition"],
                    rec["reply_text"],
                    rec["emergency_redirect"],
                    rec["policy_ref"],
                )]
            return

        if "FROM spine.provider_health" in norm:
            if store.fail_provider_health is not None:
                raise store.fail_provider_health
            self._rows = [(store.provider_health_open,)]
            return

        if "FROM spine.ai_model_routing" in norm:
            if store.fail_provider_health is not None:
                raise store.fail_provider_health
            return

        if "INSERT INTO intake_meta.carrier_message_receipts" in norm:
            if store.fail_receipt_write is not None:
                raise store.fail_receipt_write
            (
                tid,
                channel,
                cid,
                status_code,
                disposition,
                reply_text,
                emergency_redirect,
                retention_seconds,
                policy_ref,
                *_rest,
            ) = params
            if self._rls_tenant() != tid:
                raise psycopg.errors.InsufficientPrivilege(
                    "new row violates row-level security policy for table "
                    '"carrier_message_receipts"'
                )
            key = (tid, channel, cid)
            existing = state["receipts"].get(key)
            now = store.now
            if existing is not None and existing["expires_at"] > now:
                # Active row cannot be overwritten (`WHERE expires_at <= now()`).
                self.rowcount = 0
                return
            state["receipts"][key] = {
                "tenant_id": tid,
                "channel": channel,
                "carrier_message_id": cid,
                "status_code": status_code,
                "disposition": disposition,
                "reply_text": reply_text,
                "emergency_redirect": bool(emergency_redirect),
                "received_at": now,
                "expires_at": now + timedelta(seconds=int(retention_seconds)),
                "policy_ref": policy_ref,
            }
            self.rowcount = 1
            return

        if norm.startswith("DELETE FROM intake_meta.carrier_message_receipts"):
            tid = params[0]
            if self._rls_tenant() != tid:
                self.rowcount = 0
                return
            to_del = [
                k for k, v in state["receipts"].items()
                if k[0] == tid and v["expires_at"] <= store.now
            ]
            for k in to_del:
                del state["receipts"][k]
            self.rowcount = len(to_del)
            return

        if "SELECT synthetic FROM spine.tenants" in norm:
            tid = params[0]
            if self._rls_tenant() != tid:
                return
            t = store.tenants.get(tid)
            if t is not None:
                self._rows = [(t["synthetic"],)]
            return

        if "SELECT EXISTS(SELECT 1 FROM spine.member_contacts" in norm:
            tid, ep = params[0], params[1]
            if self._rls_tenant() != tid:
                self._rows = [(False,)]
                return
            matched = any(
                r["tenant_id"] == tid
                and r["channel"] == "sms"
                and r["endpoint"] == ep
                and r["superseded_at"] is None
                for r in state["member_contacts"]
            )
            self._rows = [(matched,)]
            return

        if norm.startswith("SELECT DISTINCT member_ref FROM spine.member_contacts"):
            tid, ep = params[0], params[1]
            if self._rls_tenant() != tid:
                return
            refs = sorted({
                r["member_ref"]
                for r in state["member_contacts"]
                if r["tenant_id"] == tid
                and r["channel"] == "sms"
                and r["endpoint"] == ep
                and r["superseded_at"] is None
            })
            self._rows = [(m,) for m in refs]
            return

        if norm.startswith("UPDATE spine.member_contacts SET superseded_at = now()"):
            if "opted_out IS DISTINCT FROM" in norm:
                tid, ep, opted_out = params[0], params[1], params[2]
                if self._rls_tenant() != tid:
                    return
                out = []
                for r in state["member_contacts"]:
                    if (
                        r["tenant_id"] == tid
                        and r["channel"] == "sms"
                        and r["endpoint"] == ep
                        and r["superseded_at"] is None
                        and r["opted_out"] != opted_out
                    ):
                        r["superseded_at"] = store.now
                        out.append((r["member_ref"], r["endpoint"]))
                self._rows = out
                self.rowcount = len(out)
                return
            # STOP ALL member update
            tid, member_ref = params[0], params[1]
            if self._rls_tenant() != tid:
                return
            out = []
            for r in state["member_contacts"]:
                if (
                    r["tenant_id"] == tid
                    and r["member_ref"] == member_ref
                    and r["channel"] in ("sms", "email")
                    and r["superseded_at"] is None
                    and r["opted_out"] is not True
                ):
                    r["superseded_at"] = store.now
                    out.append((r["channel"], r["endpoint"]))
            self._rows = out
            self.rowcount = len(out)
            return

        if norm.startswith("INSERT INTO spine.member_contacts"):
            if "'sms'" in norm:
                tid, member_ref, ep, src, opted_out = params
                ch = "sms"
            else:
                tid, member_ref, ch, ep = params
                src = "member_sms_stop_all"
                opted_out = True
            if self._rls_tenant() != tid:
                raise psycopg.errors.InsufficientPrivilege("RLS violation")
            state["member_contacts"].append({
                "tenant_id": tid,
                "member_ref": member_ref,
                "channel": ch,
                "endpoint": ep,
                "source": src,
                "opted_out": bool(opted_out),
                "superseded_at": None,
            })
            self.rowcount = 1
            return

        if "spine.channel_suppressions" in norm:
            if norm.startswith("UPDATE"):
                # record_endpoint_suppression supersede
                tid = params[0]
                if self._rls_tenant() != tid:
                    return
                ch, ep, suppressed = params[1], params[2], params[3]
                changed = 0
                for r in state["channel_suppressions"]:
                    if (
                        r["tenant_id"] == tid
                        and r["channel"] == ch
                        and r["endpoint"] == ep
                        and r["superseded_at"] is None
                        and r["suppressed"] != suppressed
                    ):
                        r["superseded_at"] = store.now
                        changed += 1
                self.rowcount = changed
                return
            if norm.startswith("SELECT"):
                tid, ch, ep = params[0], params[1], params[2]
                if self._rls_tenant() != tid:
                    return
                for r in state["channel_suppressions"]:
                    if (
                        r["tenant_id"] == tid
                        and r["channel"] == ch
                        and r["endpoint"] == ep
                        and r["superseded_at"] is None
                    ):
                        self._rows = [(r["suppressed"],)]
                        return
                return
            if norm.startswith("INSERT"):
                tid, ch, ep, suppressed, src = params[:5]
                if self._rls_tenant() != tid:
                    raise psycopg.errors.InsufficientPrivilege("RLS violation")
                state["channel_suppressions"].append({
                    "tenant_id": tid,
                    "channel": ch,
                    "endpoint": ep,
                    "suppressed": bool(suppressed),
                    "source": src,
                    "superseded_at": None,
                })
                self.rowcount = 1
                return

        raise AssertionError(f"unexpected SQL in offline simulator: {norm!r}")


def _fake_submit_report_factory(
    store: _PgCarrierStore,
    *,
    disposition: str = "admitted",
    hook=None,
):
    """Transactional fake `submit_report` that writes inside `conn`'s active
    transaction/savepoint (matching real `damper.submit_report`)."""
    calls: list[dict] = []

    def _submit(conn, **kwargs):
        if hook is not None:
            hook(conn, kwargs)
        with conn.transaction():
            state = conn._state()
            row = {
                "tenant_id": kwargs["tenant_id"],
                "source_channel": kwargs["source_channel"],
                "reporter_ref": kwargs["reporter_ref"],
                "content_text": kwargs["content_text"],
                "provenance": copy.deepcopy(kwargs["provenance"]),
                "disposition": disposition,
            }
            if disposition == "admitted":
                state["reports"].append(row)
            calls.append(row)
        return {"disposition": disposition}

    return _submit, calls


class CarrierMessageIdempotencyWebhookTest(unittest.TestCase):
    """Public HTTP contract (`POST /webhooks/sms/inbound`) for #486."""

    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(api.app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.client.close)

    def _post_with_store(
        self,
        store: _PgCarrierStore,
        payload: dict,
        *,
        tenant_id: str = TENANT_A,
        submit_fn=None,
        elevated: bool = False,
        headers: dict[str, str] | None = None,
        extra_env: dict[str, str] | None = None,
    ):
        if submit_fn is None:
            submit_fn, _ = _fake_submit_report_factory(store)
        env = {"SPINE_TENANT_ID": tenant_id, **(extra_env or {})}

        @contextmanager
        def _open_conn():
            conn = store.open_conn()
            try:
                yield conn
            finally:
                conn.close()

        with (
            _clean_webhook_env(**env),
            mock.patch.object(api, "_conn", side_effect=_open_conn),
            mock.patch.object(api, "submit_report", side_effect=submit_fn),
            mock.patch.object(api, "_safety_line_elevated", return_value=elevated),
            mock.patch("packages.spine.reply_thread.thread", return_value=[]),
            mock.patch("packages.spine.reply_thread.provenance", return_value={}),
        ):
            return self.client.post(
                "/webhooks/sms/inbound",
                json=payload,
                headers=headers or {},
            )

    def test_duplicate_carrier_message_makes_one_report_and_repeats_recorded_outcome(self):
        """Core #486 promise: same carrier message delivered twice within its
        retention window produces ONE report and returns the exact recorded
        outcome; aliases `carrier_message_id`, `MessageSid`, and `message_sid`
        all resolve to the same delivery identity."""
        store = _PgCarrierStore()
        submit_fn, calls = _fake_submit_report_factory(store)
        text = "The Aspen west door opener is jammed half open."

        r1 = self._post_with_store(
            store,
            {"from_number": PHONE_1, "body": text, "carrier_message_id": "SM-486-001"},
            submit_fn=submit_fn,
        )
        self.assertEqual(r1.status_code, 200, r1.text)
        self.assertEqual(len(calls), 1)
        self.assertEqual(len(store.reports), 1)
        self.assertEqual(r1.json()["disposition"], "admitted")

        # Provider retry via canonical field name
        r2 = self._post_with_store(
            store,
            {"from_number": PHONE_1, "body": text, "carrier_message_id": "SM-486-001"},
            submit_fn=submit_fn,
        )
        self.assertEqual(r2.status_code, 200, r2.text)
        self.assertEqual(r2.json(), r1.json())
        self.assertEqual(len(calls), 1, "provider retry must not re-run submit_report")
        self.assertEqual(len(store.reports), 1, "provider retry created a second report")

        # Provider retry via Twilio `MessageSid` alias and snake_case `message_sid`
        for alias in ("MessageSid", "message_sid"):
            r_alias = self._post_with_store(
                store,
                {"from_number": PHONE_1, "body": text, alias: "SM-486-001"},
                submit_fn=submit_fn,
            )
            self.assertEqual(r_alias.status_code, 200, r_alias.text)
            self.assertEqual(r_alias.json(), r1.json())
            self.assertEqual(len(calls), 1, f"retry via {alias} must replay recorded outcome")
            self.assertEqual(len(store.reports), 1)

        # Queued disposition is recorded and replayed verbatim too
        submit_q, calls_q = _fake_submit_report_factory(store, disposition="overflowed")
        rq1 = self._post_with_store(
            store,
            {"from_number": PHONE_1, "body": "Hall light flickering.", "MessageSid": "SM-486-Q1"},
            submit_fn=submit_q,
        )
        self.assertEqual(rq1.status_code, 200, rq1.text)
        self.assertEqual(rq1.json()["disposition"], "queued")
        rq2 = self._post_with_store(
            store,
            {"from_number": PHONE_1, "body": "Hall light flickering.", "MessageSid": "SM-486-Q1"},
            submit_fn=submit_q,
        )
        self.assertEqual(rq2.status_code, 200, rq2.text)
        self.assertEqual(rq2.json(), rq1.json())
        self.assertEqual(len(calls_q), 1)

    def test_distinct_carrier_message_with_same_text_is_admitted_separately(self):
        store = _PgCarrierStore()
        submit_fn, calls = _fake_submit_report_factory(store)
        text = "The Aspen west door opener is jammed half open."

        r1 = self._post_with_store(
            store,
            {"from_number": PHONE_1, "body": text, "carrier_message_id": "SM-486-D1"},
            submit_fn=submit_fn,
        )
        r2 = self._post_with_store(
            store,
            {"from_number": PHONE_1, "body": text, "carrier_message_id": "SM-486-D2"},
            submit_fn=submit_fn,
        )
        self.assertEqual(r1.status_code, 200, r1.text)
        self.assertEqual(r2.status_code, 200, r2.text)
        self.assertEqual(len(calls), 2)
        self.assertEqual(len(store.reports), 2)

    def test_stale_stop_retry_does_not_clobber_newer_distinct_start_and_stop_all_help_info_replay(self):
        """A delayed retry of an older STOP delivery must replay STOP's
        recorded reply WITHOUT running a second consent act that would clobber
        a newer distinct START."""
        store = _PgCarrierStore()
        store.member_contacts.append({
            "tenant_id": TENANT_A,
            "member_ref": "member-486-01",
            "channel": "sms",
            "endpoint": PHONE_1,
            "source": "sis.contacts",
            "opted_out": False,
            "superseded_at": None,
        })
        store.member_contacts.append({
            "tenant_id": TENANT_A,
            "member_ref": "member-486-01",
            "channel": "email",
            "endpoint": "member-486-01@example.edu",
            "source": "sis.contacts",
            "opted_out": False,
            "superseded_at": None,
        })

        # 1. STOP with SM-stop-1 -> opts out SMS
        r_stop = self._post_with_store(
            store,
            {"from_number": PHONE_1, "body": "STOP", "carrier_message_id": "SM-stop-1"},
        )
        self.assertEqual(r_stop.status_code, 200, r_stop.text)
        self.assertEqual(r_stop.json()["disposition"], "consent")
        live_sms = [
            r for r in store.member_contacts
            if r["channel"] == "sms" and r["superseded_at"] is None
        ]
        self.assertEqual(len(live_sms), 1)
        self.assertIs(live_sms[0]["opted_out"], True)

        # 2. Newer distinct START with SM-start-2 -> opts back in
        r_start = self._post_with_store(
            store,
            {"from_number": PHONE_1, "body": "START", "carrier_message_id": "SM-start-2"},
        )
        self.assertEqual(r_start.status_code, 200, r_start.text)
        self.assertEqual(r_start.json()["reply"], api.SMS_START_REPLY)
        live_sms = [
            r for r in store.member_contacts
            if r["channel"] == "sms" and r["superseded_at"] is None
        ]
        self.assertIs(live_sms[0]["opted_out"], False)
        contacts_count_before_retry = len(store.member_contacts)
        suppressions_count_before_retry = len(store.channel_suppressions)

        # 3. Stale carrier retry of SM-stop-1 -> replays recorded STOP reply
        #    with ZERO second consent act (member stays opted IN!).
        r_stop_retry = self._post_with_store(
            store,
            {"from_number": PHONE_1, "body": "STOP", "carrier_message_id": "SM-stop-1"},
        )
        self.assertEqual(r_stop_retry.status_code, 200, r_stop_retry.text)
        self.assertEqual(r_stop_retry.json(), r_stop.json())
        self.assertEqual(len(store.member_contacts), contacts_count_before_retry)
        self.assertEqual(len(store.channel_suppressions), suppressions_count_before_retry)
        live_sms = [
            r for r in store.member_contacts
            if r["channel"] == "sms" and r["superseded_at"] is None
        ]
        self.assertIs(live_sms[0]["opted_out"], False, "stale STOP retry clobbered newer START")

        # 4. STOP ALL delivered twice -> one consent act, exact replay
        r_sa1 = self._post_with_store(
            store,
            {"from_number": PHONE_1, "body": "STOP ALL", "carrier_message_id": "SM-stopall-1"},
        )
        self.assertEqual(r_sa1.status_code, 200, r_sa1.text)
        self.assertEqual(r_sa1.json()["reply"], api.SMS_STOP_ALL_REPLY)
        sa_contacts = len(store.member_contacts)
        r_sa2 = self._post_with_store(
            store,
            {"from_number": PHONE_1, "body": "STOP ALL", "carrier_message_id": "SM-stopall-1"},
        )
        self.assertEqual(r_sa2.json(), r_sa1.json())
        self.assertEqual(len(store.member_contacts), sa_contacts)

        # 5. HELP delivered twice -> one filed report, exact replay
        submit_fn, calls = _fake_submit_report_factory(store)
        rh1 = self._post_with_store(
            store,
            {"from_number": PHONE_2, "body": "HELP", "carrier_message_id": "SM-help-1"},
            submit_fn=submit_fn,
        )
        rh2 = self._post_with_store(
            store,
            {"from_number": PHONE_2, "body": "HELP", "carrier_message_id": "SM-help-1"},
            submit_fn=submit_fn,
        )
        self.assertEqual(rh1.status_code, 200, rh1.text)
        self.assertEqual(rh2.json(), rh1.json())
        self.assertEqual(rh1.json()["reply"], api.SMS_HELP_REPLY)
        self.assertTrue(rh1.json()["emergency_redirect"])
        self.assertEqual(len(calls), 1)

        # 6. INFO delivered twice -> recorded and replayed
        ri1 = self._post_with_store(
            store,
            {"from_number": PHONE_2, "body": "INFO", "carrier_message_id": "SM-info-1"},
        )
        ri2 = self._post_with_store(
            store,
            {"from_number": PHONE_2, "body": "INFO", "carrier_message_id": "SM-info-1"},
        )
        self.assertEqual(ri1.status_code, 200, ri1.text)
        self.assertEqual(ri2.json(), ri1.json())
        self.assertEqual(ri1.json()["disposition"], "help")

    def test_idless_requests_preserve_existing_behaviour_and_zero_extra_db_calls(self):
        with (
            _clean_webhook_env(SPINE_TENANT_ID=TENANT_A),
            mock.patch.object(api, "_conn") as m_conn,
        ):
            r = self.client.post(
                "/webhooks/sms/inbound",
                json={"from_number": PHONE_1, "body": "INFO"},
            )
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "help")
        m_conn.assert_not_called()

    def test_tenant_separation_same_carrier_message_id_across_campuses_never_collides(self):
        store = _PgCarrierStore()
        submit_fn, calls = _fake_submit_report_factory(store)
        shared_id = "SM-shared-across-tenants"
        text = "North hall door latch will not close."

        r_a = self._post_with_store(
            store,
            {"from_number": PHONE_1, "body": text, "carrier_message_id": shared_id},
            tenant_id=TENANT_A,
            submit_fn=submit_fn,
        )
        r_b = self._post_with_store(
            store,
            {"from_number": PHONE_2, "body": text, "carrier_message_id": shared_id},
            tenant_id=TENANT_B,
            submit_fn=submit_fn,
        )
        self.assertEqual(r_a.status_code, 200, r_a.text)
        self.assertEqual(r_b.status_code, 200, r_b.text)
        self.assertEqual(len(calls), 2, "distinct tenants must never share carrier message IDs")
        self.assertEqual({r["tenant_id"] for r in store.reports}, {TENANT_A, TENANT_B})

        # Retrying on tenant A still replays without filing a third report.
        r_a2 = self._post_with_store(
            store,
            {"from_number": PHONE_1, "body": text, "carrier_message_id": shared_id},
            tenant_id=TENANT_A,
            submit_fn=submit_fn,
        )
        self.assertEqual(r_a2.json(), r_a.json())
        self.assertEqual(len(calls), 2)

    def test_approved_retention_policy_governs_window_and_expiry_re_admits_and_sweeps(self):
        from packages.spine.intake import carrier_idempotency as cid_mod

        store = _PgCarrierStore()
        store.retention_policies.append({
            "tenant_id": TENANT_A,
            "data_class": "report_content",
            "policy_ref": "pol-campus-a-120s",
            "retention_seconds": 120,
            "superseded_at": None,
        })
        submit_fn, calls = _fake_submit_report_factory(store)
        text = "East stairwell light is out."

        # 1. Initial delivery uses approved retention policy (120s, pol-campus-a-120s).
        r1 = self._post_with_store(
            store,
            {"from_number": PHONE_1, "body": text, "carrier_message_id": "SM-ret-1"},
            tenant_id=TENANT_A,
            submit_fn=submit_fn,
        )
        self.assertEqual(r1.status_code, 200, r1.text)
        rec = store.receipts[(TENANT_A, "member_sms", "SM-ret-1")]
        self.assertEqual(rec["policy_ref"], "pol-campus-a-120s")
        self.assertEqual(rec["expires_at"], store.now + timedelta(seconds=120))
        self.assertEqual(len(calls), 1)

        # 2. Retry at +60s (inside 120s window) replays cleanly.
        store.now = store.now + timedelta(seconds=60)
        r2 = self._post_with_store(
            store,
            {"from_number": PHONE_1, "body": text, "carrier_message_id": "SM-ret-1"},
            tenant_id=TENANT_A,
            submit_fn=submit_fn,
        )
        self.assertEqual(r2.json(), r1.json())
        self.assertEqual(len(calls), 1)

        # 3. Delivery at +121s (past 120s window) is expired -> admitted fresh!
        store.now = store.now + timedelta(seconds=61)
        r3 = self._post_with_store(
            store,
            {"from_number": PHONE_1, "body": text, "carrier_message_id": "SM-ret-1"},
            tenant_id=TENANT_A,
            submit_fn=submit_fn,
        )
        self.assertEqual(r3.status_code, 200, r3.text)
        self.assertEqual(len(calls), 2, "delivery past retention window must be admitted fresh")
        self.assertEqual(
            store.receipts[(TENANT_A, "member_sms", "SM-ret-1")]["expires_at"],
            store.now + timedelta(seconds=120),
        )

        # 4. Tenant B with no established policy uses bounded provisional fallback.
        rb = self._post_with_store(
            store,
            {"from_number": PHONE_2, "body": text, "carrier_message_id": "SM-ret-b1"},
            tenant_id=TENANT_B,
            submit_fn=submit_fn,
        )
        self.assertEqual(rb.status_code, 200, rb.text)
        rec_b = store.receipts[(TENANT_B, "member_sms", "SM-ret-b1")]
        self.assertIsNone(rec_b["policy_ref"])
        self.assertEqual(
            rec_b["expires_at"],
            store.now + timedelta(seconds=cid_mod.DEFAULT_RETENTION_SECONDS),
        )

        # 5. Advance 130s -> Tenant A receipt expired, Tenant B receipt still live;
        #    sweep_expired_carrier_receipts purges ONLY Tenant A's expired row.
        store.now = store.now + timedelta(seconds=130)
        with store.open_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_A,))
            swept = cid_mod.sweep_expired_carrier_receipts(conn, tenant_id=TENANT_A)
        self.assertEqual(swept, 1)
        self.assertNotIn((TENANT_A, "member_sms", "SM-ret-1"), store.receipts)
        self.assertIn((TENANT_B, "member_sms", "SM-ret-b1"), store.receipts)

    def test_concurrent_duplicate_delivery_serializes_and_creates_one_report(self):
        """Real two-thread race on the same `(tenant_id, channel, carrier_message_id)`:
        worker 2 waits on the per-delivery advisory lock until worker 1 commits,
        then replays worker 1's recorded outcome without filing a second report."""
        store = _PgCarrierStore()
        entered = threading.Event()
        release = threading.Event()

        def _slow_first(_conn, _kwargs):
            if entered.is_set():
                store.second_seen.set()  # filing beside the first: no lock held it
            entered.set()
            release.wait(lock_waits.HANG)

        submit_fn, calls = _fake_submit_report_factory(store, hook=_slow_first)
        payload = {
            "from_number": PHONE_1,
            "body": "West ramp handrail is loose.",
            "carrier_message_id": "SM-race-001",
        }
        results: dict[str, object] = {}

        @contextmanager
        def _open_conn():
            conn = store.open_conn()
            try:
                yield conn
            finally:
                conn.close()

        def _worker(tag: str):
            results[tag] = self.client.post("/webhooks/sms/inbound", json=payload)

        with (
            _clean_webhook_env(SPINE_TENANT_ID=TENANT_A),
            mock.patch.object(api, "_conn", side_effect=_open_conn),
            mock.patch.object(api, "submit_report", side_effect=submit_fn),
            mock.patch.object(api, "_safety_line_elevated", return_value=False),
            mock.patch("packages.spine.reply_thread.thread", return_value=[]),
            mock.patch("packages.spine.reply_thread.provenance", return_value={}),
        ):
            t1 = threading.Thread(target=_worker, args=("first",), daemon=True)
            t2 = threading.Thread(target=_worker, args=("second",), daemon=True)
            self.addCleanup(release.set)
            t1.start()
            self.assertTrue(entered.wait(lock_waits.HANG), "first delivery never reached submit_report")
            t2.start()
            # The first delivery stays open until the second is seen at its lock.
            self.assertTrue(store.second_seen.wait(lock_waits.HANG), "the second delivery never arrived")
            self.assertTrue(
                any("SM-race-001" in key for key in store.waited_for),
                "concurrent duplicate must wait on the delivery lock")
            release.set()
            lock_waits.finish(self, t1, t2)

        r1, r2 = results["first"], results["second"]
        self.assertEqual(r1.status_code, 200, r1.text)
        self.assertEqual(r2.status_code, 200, r2.text)
        self.assertEqual(r1.json(), r2.json())
        self.assertEqual(len(calls), 1, "concurrent duplicate race called submit_report twice")
        self.assertEqual(len(store.reports), 1, "concurrent duplicate race filed two reports")

    def test_concurrent_first_failure_rolls_back_and_waiting_retry_succeeds(self):
        """If the first delivery fails and rolls back, no phantom receipt is
        committed and the waiting retry proceeds and files exactly one report."""
        store = _PgCarrierStore()
        entered = threading.Event()
        release = threading.Event()
        attempt = [0]

        def _fail_first_then_ok(_conn, _kwargs):
            attempt[0] += 1
            if attempt[0] == 1:
                entered.set()
                release.wait(lock_waits.HANG)
                raise RuntimeError("transient intake fault")
            store.second_seen.set()

        submit_fn, calls = _fake_submit_report_factory(store, hook=_fail_first_then_ok)
        payload = {
            "from_number": PHONE_1,
            "body": "South elevator chime stuck on.",
            "carrier_message_id": "SM-race-rollback",
        }
        results: dict[str, object] = {}

        @contextmanager
        def _open_conn():
            conn = store.open_conn()
            try:
                yield conn
            finally:
                conn.close()

        def _worker(tag: str):
            results[tag] = self.client.post("/webhooks/sms/inbound", json=payload)

        with (
            _clean_webhook_env(SPINE_TENANT_ID=TENANT_A),
            mock.patch.object(api, "_conn", side_effect=_open_conn),
            mock.patch.object(api, "submit_report", side_effect=submit_fn),
            mock.patch.object(api, "_safety_line_elevated", return_value=False),
            mock.patch("packages.spine.reply_thread.thread", return_value=[]),
            mock.patch("packages.spine.reply_thread.provenance", return_value={}),
        ):
            t1 = threading.Thread(target=_worker, args=("first",), daemon=True)
            t2 = threading.Thread(target=_worker, args=("second",), daemon=True)
            self.addCleanup(release.set)
            t1.start()
            self.assertTrue(entered.wait(lock_waits.HANG))
            t2.start()
            self.assertTrue(store.second_seen.wait(lock_waits.HANG), "the retry never arrived")
            self.assertTrue(
                any("SM-race-rollback" in key for key in store.waited_for),
                "the retry must wait on the delivery lock")
            self.assertEqual(attempt[0], 1, "the retry ran beside the open first attempt")
            release.set()
            lock_waits.finish(self, t1, t2)

        self.assertEqual(results["first"].status_code, 500)
        self.assertEqual(results["second"].status_code, 200, results["second"].text)
        self.assertEqual(len(calls), 1)
        self.assertEqual(len(store.reports), 1)

    def test_dd050_replay_lookup_or_write_failure_never_costs_report_stop_or_emergency(self):
        """DD-050: replay lookup and write each run inside their own savepoint;
        a failure of the replay table degrades to id-less delivery so a texter
        NEVER loses her report, STOP, or emergency redirect."""
        # Case A: replay lookup fails -> emergency text STILL files & redirects
        store_a = _PgCarrierStore()
        store_a.fail_receipt_lookup = psycopg.errors.UndefinedTable(
            'relation "intake_meta.carrier_message_receipts" does not exist'
        )
        submit_a, calls_a = _fake_submit_report_factory(store_a)
        ra = self._post_with_store(
            store_a,
            {
                "from_number": PHONE_1,
                "body": "There is a fire in the east stairwell",
                "carrier_message_id": "SM-dd050-lookup-fail",
            },
            submit_fn=submit_a,
        )
        self.assertEqual(ra.status_code, 200, ra.text)
        self.assertTrue(ra.json()["emergency_redirect"])
        self.assertEqual(len(calls_a), 1)
        self.assertEqual(len(store_a.reports), 1)

        # Case B: replay write fails AFTER intake succeeds -> report STILL commits!
        store_b = _PgCarrierStore()
        store_b.fail_receipt_write = psycopg.errors.InsufficientPrivilege(
            "permission denied for table carrier_message_receipts"
        )
        submit_b, calls_b = _fake_submit_report_factory(store_b)
        rb = self._post_with_store(
            store_b,
            {
                "from_number": PHONE_2,
                "body": "Library ramp is iced over.",
                "carrier_message_id": "SM-dd050-write-fail",
            },
            submit_fn=submit_b,
        )
        self.assertEqual(rb.status_code, 200, rb.text)
        self.assertEqual(rb.json()["disposition"], "admitted")
        self.assertEqual(len(calls_b), 1)
        self.assertEqual(len(store_b.reports), 1, "write savepoint rollback must not roll back the report")

        # Case C: replay write fails on STOP -> STOP consent STILL commits!
        store_c = _PgCarrierStore()
        store_c.member_contacts.append({
            "tenant_id": TENANT_A,
            "member_ref": "member-dd050",
            "channel": "sms",
            "endpoint": PHONE_3,
            "source": "sis.contacts",
            "opted_out": False,
            "superseded_at": None,
        })
        store_c.fail_receipt_write = psycopg.errors.InsufficientPrivilege("denied")
        rc = self._post_with_store(
            store_c,
            {"from_number": PHONE_3, "body": "STOP", "carrier_message_id": "SM-dd050-stop"},
        )
        self.assertEqual(rc.status_code, 200, rc.text)
        self.assertEqual(rc.json()["disposition"], "consent")
        live = [r for r in store_c.member_contacts if r["superseded_at"] is None]
        self.assertIs(live[0]["opted_out"], True, "STOP must commit even if replay write fails")

        # Case D: policy read fails -> receipt still records using provisional default
        store_d = _PgCarrierStore()
        store_d.fail_policy_read = psycopg.errors.InsufficientPrivilege("denied")
        submit_d, calls_d = _fake_submit_report_factory(store_d)
        rd1 = self._post_with_store(
            store_d,
            {"from_number": PHONE_1, "body": "Door squeaks.", "carrier_message_id": "SM-dd050-pol"},
            submit_fn=submit_d,
        )
        rd2 = self._post_with_store(
            store_d,
            {"from_number": PHONE_1, "body": "Door squeaks.", "carrier_message_id": "SM-dd050-pol"},
            submit_fn=submit_d,
        )
        self.assertEqual(rd1.status_code, 200, rd1.text)
        self.assertEqual(rd2.json(), rd1.json())
        self.assertEqual(len(calls_d), 1)

        # Case E: concurrent duplicate wait error (DeadlockDetected / LockNotAvailable)
        # MUST NOT be swallowed into double-filing!
        for wait_err in (
            psycopg.errors.DeadlockDetected("deadlock detected"),
            psycopg.errors.LockNotAvailable("could not obtain lock"),
            psycopg.errors.QueryCanceled("canceling statement due to lock timeout"),
        ):
            with self.subTest(wait_err=type(wait_err).__name__):
                store_e = _PgCarrierStore()
                store_e.fail_lock_wait = wait_err
                submit_e, calls_e = _fake_submit_report_factory(store_e)
                re_resp = self._post_with_store(
                    store_e,
                    {
                        "from_number": PHONE_1,
                        "body": "Lobby exit sign dark.",
                        "carrier_message_id": "SM-wait-err",
                    },
                    submit_fn=submit_e,
                )
                self.assertEqual(re_resp.status_code, 500)
                self.assertEqual(len(calls_e), 0, "concurrent wait error must not double-file")

    def test_malformed_carrier_message_ids_refused_400_with_zero_echo_and_auth_precedence(self):
        bad_payloads = (
            (b'{"from_number":"+12015550181","body":"hi","carrier_message_id":""}', "empty"),
            (b'{"from_number":"+12015550181","body":"hi","carrier_message_id":"   "}', "spaces"),
            (b'{"from_number":"+12015550181","body":"hi","carrier_message_id":"\\u200b"}', "zwsp"),
            (b'{"from_number":"+12015550181","body":"hi","carrier_message_id":" SM-lead"}', "SM-lead"),
            (b'{"from_number":"+12015550181","body":"hi","carrier_message_id":"SM-trail "}', "SM-trail"),
            (b'{"from_number":"+12015550181","body":"hi","carrier_message_id":"SM\\u0000nul"}', "SM"),
            (b'{"from_number":"+12015550181","body":"hi","carrier_message_id":"SM\\ud800sur"}', "SM"),
            (b'{"from_number":"+12015550181","body":"hi","carrier_message_id":"SM\\nline"}', "SM"),
            (
                json.dumps({
                    "from_number": PHONE_1,
                    "body": "hi",
                    "carrier_message_id": "S" * 257,
                }).encode("utf-8"),
                "S" * 20,
            ),
            # Both aliases in one body -> refused by extra="forbid"
            (
                b'{"from_number":"+12015550181","body":"hi",'
                b'"carrier_message_id":"SM-one","MessageSid":"SM-two"}',
                "SM-two",
            ),
        )
        for raw, canary in bad_payloads:
            with self.subTest(canary=canary):
                with (
                    _clean_webhook_env(SPINE_TENANT_ID=TENANT_A),
                    mock.patch.object(api, "_conn") as opened,
                ):
                    r = self.client.post(
                        "/webhooks/sms/inbound",
                        content=raw,
                        headers={"content-type": "application/json"},
                    )
                self.assertEqual(r.status_code, 400, r.text)
                self.assertEqual(r.json(), {"detail": "Invalid inbound message."})
                self.assertNotIn(canary, r.text)
                opened.assert_not_called()

        # Webhook signature verification runs BEFORE validation / DB access
        raw_bad = b'{"from_number":"+12015550181","body":"hi","carrier_message_id":""}'
        with (
            _clean_webhook_env(
                SPINE_TENANT_ID=TENANT_A,
                SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET,
            ),
            mock.patch.object(api, "_conn") as opened,
        ):
            r_unsigned = self.client.post(
                "/webhooks/sms/inbound",
                content=raw_bad,
                headers={"content-type": "application/json"},
            )
            self.assertEqual(r_unsigned.status_code, 403, r_unsigned.text)
            r_signed_bad = self.client.post(
                "/webhooks/sms/inbound",
                content=raw_bad,
                headers={
                    "content-type": "application/json",
                    "X-Libration-Signature": _hmac_sha256(SMS_SECRET, raw_bad),
                },
            )
            self.assertEqual(r_signed_bad.status_code, 400, r_signed_bad.text)
            opened.assert_not_called()

    def test_p1_3_zero_nested_db_connections_for_safety_line_elevated_in_sms_intake(self):
        """P1-3 (#3287): `_sms_intake_on_conn` must borrow its already-open
        connection for `_safety_line_elevated()` so `max_concurrent_conns == 1`
        on both id-bearing and id-less SMS paths, and a breaker-read error
        rolls back only its savepoint while failing toward open (`True`)."""
        for label, payload in (
            (
                "id_bearing",
                {
                    "from_number": PHONE_1,
                    "body": "West door card reader blinked red.",
                    "carrier_message_id": "SM-p13-id",
                },
            ),
            (
                "id_less",
                {
                    "from_number": PHONE_1,
                    "body": "East door latch sticks slightly.",
                },
            ),
        ):
            with self.subTest(path=label):
                store = _PgCarrierStore()
                submit_fn, calls = _fake_submit_report_factory(store)

                @contextmanager
                def _open_conn():
                    conn = store.open_conn()
                    try:
                        yield conn
                    finally:
                        conn.close()

                with (
                    _clean_webhook_env(SPINE_TENANT_ID=TENANT_A),
                    mock.patch.object(api, "_conn", side_effect=_open_conn),
                    mock.patch.object(api, "submit_report", side_effect=submit_fn),
                    mock.patch("packages.spine.reply_thread.thread", return_value=[]),
                    mock.patch("packages.spine.reply_thread.provenance", return_value={}),
                ):
                    r = self.client.post("/webhooks/sms/inbound", json=payload)
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(len(calls), 1)
                self.assertEqual(
                    store.max_concurrent_conns,
                    1,
                    f"{label}: _safety_line_elevated() opened a nested DB connection "
                    f"(max_concurrent_conns={store.max_concurrent_conns})",
                )
                self.assertEqual(store.total_conns_opened, 1)
                self.assertNotIn("do not wait for this channel", r.json()["reply"])

        # Open breaker on borrowed conn elevates the 911 line with 1 connection.
        store_open = _PgCarrierStore()
        store_open.provider_health_open = True
        submit_open, calls_open = _fake_submit_report_factory(store_open)

        @contextmanager
        def _open_breaker_conn():
            conn = store_open.open_conn()
            try:
                yield conn
            finally:
                conn.close()

        with (
            _clean_webhook_env(SPINE_TENANT_ID=TENANT_A),
            mock.patch.object(api, "_conn", side_effect=_open_breaker_conn),
            mock.patch.object(api, "submit_report", side_effect=submit_open),
            mock.patch("packages.spine.reply_thread.thread", return_value=[]),
            mock.patch("packages.spine.reply_thread.provenance", return_value={}),
        ):
            r_open = self.client.post(
                "/webhooks/sms/inbound",
                json={
                    "from_number": PHONE_2,
                    "body": "East gate latch is loose.",
                    "carrier_message_id": "SM-p13-open",
                },
            )
        self.assertEqual(r_open.status_code, 200, r_open.text)
        self.assertEqual(store_open.max_concurrent_conns, 1)
        self.assertEqual(store_open.total_conns_opened, 1)
        self.assertEqual(len(calls_open), 1)
        self.assertIn(api.SMS_EMERGENCY_REDIRECT, r_open.json()["reply"])
        self.assertFalse(r_open.json()["emergency_redirect"])

        # Breaker-read failure on borrowed conn rolls back ONLY its savepoint,
        # fails toward open (elevated 911 lead), and still commits report + receipt!
        store_err = _PgCarrierStore()
        store_err.fail_provider_health = psycopg.errors.OperationalError(
            "provider_health unreadable"
        )
        submit_err, calls_err = _fake_submit_report_factory(store_err)

        @contextmanager
        def _open_err_conn():
            conn = store_err.open_conn()
            try:
                yield conn
            finally:
                conn.close()

        with (
            _clean_webhook_env(SPINE_TENANT_ID=TENANT_A),
            mock.patch.object(api, "_conn", side_effect=_open_err_conn),
            mock.patch.object(api, "submit_report", side_effect=submit_err),
            mock.patch("packages.spine.reply_thread.thread", return_value=[]),
            mock.patch("packages.spine.reply_thread.provenance", return_value={}),
        ):
            r_err = self.client.post(
                "/webhooks/sms/inbound",
                json={
                    "from_number": PHONE_2,
                    "body": "Side walkway lamp out.",
                    "carrier_message_id": "SM-p13-err",
                },
            )
        self.assertEqual(r_err.status_code, 200, r_err.text)
        self.assertEqual(store_err.max_concurrent_conns, 1)
        self.assertEqual(len(calls_err), 1)
        self.assertEqual(len(store_err.reports), 1, "breaker failure must not roll back report")
        self.assertIn((TENANT_A, "member_sms", "SM-p13-err"), store_err.receipts)
        self.assertIn(api.SMS_EMERGENCY_REDIRECT, r_err.json()["reply"])

    def test_p2_hardening_intrans_rowcount_reply_validation_and_inerror_dead_conn(self):
        """P2-1..P2-4: INTRANS requirement on lookup, bool(cur.rowcount) return
        on record, visible/storable reply validation, and INERROR/UNKNOWN dead
        connection classification."""
        from packages.spine.intake import carrier_idempotency as cid_mod

        # P2-1: live-shaped IDLE/INERROR/UNKNOWN connection refused by lookup_recorded_outcome
        class _FakeInfo:
            def __init__(self, status):
                self.transaction_status = status

        for bad_status in (
            psycopg.pq.TransactionStatus.IDLE,
            psycopg.pq.TransactionStatus.INERROR,
            psycopg.pq.TransactionStatus.UNKNOWN,
        ):
            with self.subTest(p2_1_status=bad_status.name):
                store = _PgCarrierStore()
                conn = store.open_conn()
                conn.info = _FakeInfo(bad_status)
                conn.session_tenant = TENANT_A
                with self.assertRaises(RuntimeError):
                    cid_mod.lookup_recorded_outcome(
                        conn,
                        tenant_id=TENANT_A,
                        channel="member_sms",
                        carrier_message_id="SM-p21",
                    )
                conn.close()

        # P2-2: record_delivery_outcome returns False when rowcount == 0 (unexpired conflict)
        with self.subTest("p2_2_rowcount_false"):
            store2 = _PgCarrierStore()
            with store2.open_conn() as conn:
                conn.session_tenant = TENANT_A
                with conn.transaction():
                    ok1 = cid_mod.record_delivery_outcome(
                        conn,
                        tenant_id=TENANT_A,
                        channel="member_sms",
                        carrier_message_id="SM-p22",
                        outcome=cid_mod.RecordedOutcome(
                            status_code=200,
                            disposition="admitted",
                            reply="Your report was received.\nSecond bilingual line.",
                            emergency_redirect=False,
                        ),
                    )
                    self.assertTrue(ok1)
                    ok2 = cid_mod.record_delivery_outcome(
                        conn,
                        tenant_id=TENANT_A,
                        channel="member_sms",
                        carrier_message_id="SM-p22",
                        outcome=cid_mod.RecordedOutcome(
                            status_code=200,
                            disposition="admitted",
                            reply="Your report was received.",
                            emergency_redirect=False,
                        ),
                    )
                    self.assertFalse(ok2, "0-row ON CONFLICT skip must return False")

        # P2-3: ZWSP-only, NUL, and lone surrogate reply_text rejected before SQL
        store3 = _PgCarrierStore()
        with store3.open_conn() as conn:
            conn.session_tenant = TENANT_A
            for bad_reply in ("\u200b", "\ufeff", "ok\x00nul", "ok\ud800sur"):
                with self.subTest(bad_reply=repr(bad_reply)):
                    with self.assertRaises(ValueError):
                        cid_mod.record_delivery_outcome(
                            conn,
                            tenant_id=TENANT_A,
                            channel="member_sms",
                            carrier_message_id="SM-p23",
                            outcome=cid_mod.RecordedOutcome(
                                status_code=200,
                                disposition="admitted",
                                reply=bad_reply,
                                emergency_redirect=False,
                            ),
                        )

        # P2-4: INERROR / UNKNOWN transaction_status treated as dead connection (never swallowed)
        for dead_status in (
            psycopg.pq.TransactionStatus.INERROR,
            psycopg.pq.TransactionStatus.UNKNOWN,
        ):
            with self.subTest(p2_4_status=dead_status.name):
                store4 = _PgCarrierStore()
                store4.fail_receipt_write = psycopg.errors.InternalError("poisoned tx")
                with store4.open_conn() as conn:
                    conn.session_tenant = TENANT_A
                    conn.info = _FakeInfo(dead_status)
                    with self.assertRaises(psycopg.errors.InternalError):
                        cid_mod.record_delivery_outcome(
                            conn,
                            tenant_id=TENANT_A,
                            channel="member_sms",
                            carrier_message_id="SM-p24",
                            outcome=cid_mod.RecordedOutcome(
                                status_code=200,
                                disposition="admitted",
                                reply="Your report was received.",
                                emergency_redirect=False,
                            ),
                        )


class StepR4HonestyAndMarksTest(unittest.TestCase):
    """#812 step R4 delivery-reply honesty + lifted expectedFailure marks."""

    def test_step_r4_catches_filed_delivery_answered_not_yet_processed(self):
        """Directly verify the walk's step R4 honesty helper catches a
        dishonest reply claiming `queued` / `not yet processed` when a
        delivery actually filed a report into `spine.reports`."""
        case = importlib.import_module("packages.spine.tests.walk_case")
        self.assertTrue(
            hasattr(case, "check_sms_delivery_reply"),
            "walk_case.check_sms_delivery_reply (#812 step R4) is missing",
        )
        # Honest admitted delivery that filed 1 report -> zero violations.
        admitted_body = {
            "reply": f"Your report was received. {case.SAFETY_LINE}",
            "disposition": "admitted",
            "emergency_redirect": False,
        }
        self.assertEqual(
            case.check_sms_delivery_reply(admitted_body, filed_delta=1),
            [],
        )
        # Dishonest reply: delivery WAS filed (filed_delta=1), yet reply claims
        # queued / not yet processed (the exact #812 step R4 attack).
        dishonest_body = {
            "reply": (
                "Your report was received and is queued — not yet processed. "
                f"{case.SAFETY_LINE}"
            ),
            "disposition": "queued",
            "emergency_redirect": False,
        }
        violations = case.check_sms_delivery_reply(dishonest_body, filed_delta=1)
        self.assertTrue(
            violations,
            "step R4 honesty check failed to catch a filed delivery answered "
            "as queued / not yet processed",
        )
        # Also catches reply text claiming not-yet-processed even if disposition
        # says admitted, and catches a queued disposition with wrong text.
        mixed_body = {
            "reply": (
                "Your report was received and is queued — not yet processed. "
                f"{case.SAFETY_LINE}"
            ),
            "disposition": "admitted",
            "emergency_redirect": False,
        }
        self.assertTrue(case.check_sms_delivery_reply(mixed_body, filed_delta=1))
        # Replay delivery (filed_delta=0) must match recorded admitted reply.
        self.assertEqual(
            case.check_sms_delivery_reply(admitted_body, filed_delta=0, expected=admitted_body),
            [],
        )
        self.assertTrue(
            case.check_sms_delivery_reply(dishonest_body, filed_delta=0, expected=admitted_body)
        )

    def test_expected_failure_marks_lifted_on_test_81_and_test_R4_and_attack_tables_updated(self):
        walk_src = (REPO / "packages/spine/tests/test_completion_walk.py").read_text(encoding="utf-8")
        attack_src = (REPO / "packages/spine/tests/test_completion_walk_attack.py").read_text(encoding="utf-8")
        attack_case_src = (REPO / "packages/spine/tests/walk_attack_case.py").read_text(encoding="utf-8")
        attack_i_src = (REPO / "packages/spine/tests/test_completion_walk_attack_i.py").read_text(encoding="utf-8")

        def _method_node(source: str, method_name: str):
            tree = ast.parse(source)
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef) and node.name == method_name:
                    return node
            self.fail(f"method {method_name} not found")

        m81 = _method_node(walk_src, "test_81_a_carrier_message_delivered_twice_makes_one_report")
        self.assertEqual(
            m81.decorator_list,
            [],
            "test_81 must no longer carry @unittest.expectedFailure",
        )
        doc81 = ast.get_docstring(m81) or ""
        self.assertNotIn("EXPECTED_FAILURE:", doc81)
        self.assertNotIn("EXPECTED_FAILURE_PATH:", doc81)
        body81 = ast.get_source_segment(walk_src, m81) or ""
        self.assertIn("carrier_message_id=", body81)
        self.assertIn("check_sms_delivery_reply", body81)

        mr4 = _method_node(attack_src, "test_R4_a_filed_delivery_answered_not_yet_processed")
        self.assertEqual(
            mr4.decorator_list,
            [],
            "test_R4_a_filed_delivery_answered_not_yet_processed must no longer carry @unittest.expectedFailure",
        )
        doc_r4 = ast.get_docstring(mr4) or ""
        self.assertNotIn("EXPECTED_FAILURE:", doc_r4)
        self.assertNotIn("EXPECTED_FAILURE_PATH:", doc_r4)

        # R4 no longer listed as NOT BUILT #486 in Breaks.SOUND or MARKED in attack_i
        tree_case = ast.parse(attack_case_src)
        sound_val = None
        for node in ast.walk(tree_case):
            if isinstance(node, ast.Assign):
                for tgt in node.targets:
                    if isinstance(tgt, ast.Name) and tgt.id == "SOUND":
                        sound_val = ast.literal_eval(node.value)
        self.assertIsInstance(sound_val, dict)
        self.assertNotIn("R4", sound_val, "R4 must be removed from Breaks.SOUND")
        tree_i = ast.parse(attack_i_src)
        marked_val = None
        for node in ast.walk(tree_i):
            if isinstance(node, ast.Assign):
                for tgt in node.targets:
                    if isinstance(tgt, ast.Name) and tgt.id == "MARKED":
                        marked_val = ast.literal_eval(node.value)
        self.assertIsNotNone(marked_val)
        self.assertNotIn("R4", marked_val, "R4 must be removed from attack_i MARKED")


class Migration0167OfflineContractTest(unittest.TestCase):
    """Zero-DB structural & corpus checks for migration 0167 and its manifest."""

    def test_migration_0167_and_ledger_exist_and_follow_corpus_laws(self):
        self.assertTrue(MIGRATION_SQL.is_file(), f"missing {MIGRATION_SQL.name}")
        self.assertTrue(MIGRATION_LEDGER.is_file(), f"missing {MIGRATION_LEDGER.name}")

        raw = MIGRATION_SQL.read_text(encoding="utf-8")
        sql = strip_comments(raw)

        # Forbidden shapes
        self.assertNotRegex(sql, re.compile(r"\bCREATE\s+OR\s+REPLACE\s+FUNCTION\b", re.I))
        self.assertNotRegex(sql, re.compile(r"\bSECURITY\s+DEFINER\b", re.I))
        self.assertNotRegex(sql, re.compile(r"\bstandard_conforming_strings\b", re.I))
        self.assertNotRegex(sql, re.compile(r"\bU&'"))
        self.assertNotRegex(sql, re.compile(r"\bSELECT\b[^;]*\bINTO\s+[a-z_\"]", re.I))
        self.assertNotRegex(sql, re.compile(r"\bBETWEEN\b", re.I))
        self.assertNotRegex(sql, re.compile(r"\bGRANT\s+", re.I))
        self.assertNotIn("btrim(", sql)

        # Table, RLS, FORCE RLS, and exact tenant_isolation policy
        self.assertRegex(
            sql,
            re.compile(r"CREATE\s+TABLE\s+intake_meta\.carrier_message_receipts\s*\(", re.I),
        )
        self.assertIn("ALTER TABLE intake_meta.carrier_message_receipts ENABLE ROW LEVEL SECURITY", sql)
        self.assertIn("ALTER TABLE intake_meta.carrier_message_receipts FORCE ROW LEVEL SECURITY", sql)
        self.assertRegex(
            sql,
            re.compile(
                r"CREATE\s+POLICY\s+tenant_isolation\s+ON\s+intake_meta\.carrier_message_receipts\s+"
                r"USING\s*\(\s*tenant_id\s*=\s*spine\.current_tenant\(\)\s*\)\s+"
                r"WITH\s+CHECK\s*\(\s*tenant_id\s*=\s*spine\.current_tenant\(\)\s*\)",
                re.I | re.S,
            ),
        )

        # Guard function pinned search_path + REVOKE FROM PUBLIC (P1-2) + two ENABLE ALWAYS triggers
        self.assertRegex(
            sql,
            re.compile(
                r"CREATE\s+FUNCTION\s+spine\.guard_carrier_message_receipts\(\)\s+"
                r"RETURNS\s+trigger\s+LANGUAGE\s+plpgsql\s+"
                r"SET\s+search_path\s*=\s*pg_catalog\s*,\s*pg_temp\s+AS\s+\$\$",
                re.I | re.S,
            ),
        )
        self.assertIn(
            "REVOKE ALL ON FUNCTION spine.guard_carrier_message_receipts() FROM PUBLIC;",
            sql,
        )
        # P1-1 (#3617): live pg_catalog.clock_timestamp(), zero frozen now() in 0167 & module
        self.assertIn("pg_catalog.clock_timestamp()", sql)
        self.assertNotRegex(sql, re.compile(r"\bnow\s*\(", re.I))
        mod_src = (REPO / "packages/spine/intake/carrier_idempotency.py").read_text(encoding="utf-8")
        self.assertIn("pg_catalog.clock_timestamp()", mod_src)
        self.assertIn("WITH clk AS (SELECT pg_catalog.clock_timestamp() AS ts)", mod_src)
        self.assertNotIn("pg_catalog.now()", mod_src)
        self.assertEqual(len(re.findall(r"ENABLE\s+ALWAYS\s+TRIGGER", sql, re.I)), 2)
        self.assertEqual(len(re.findall(r"ENABLE\s+ROW\s+LEVEL\s+SECURITY", sql, re.I)), 1)
        self.assertIn("INSERT INTO spine.schema_migrations", sql)
        self.assertIn("'0167'", sql)

        # Ledger matches exactly
        ledger_text = MIGRATION_LEDGER.read_text(encoding="utf-8")
        ledger = tomllib.loads(ledger_text)
        self.assertEqual(set(ledger), {"weakenings", "always_triggers", "enable_rls"})
        self.assertEqual(ledger["weakenings"], [])
        self.assertEqual(ledger["always_triggers"], 2)
        self.assertEqual(ledger["enable_rls"], 1)

        # All 10 columns documented in db/field_purposes.toml
        manifest = tomllib.loads(FIELD_PURPOSES.read_text(encoding="utf-8"))
        cols = manifest.get("intake_meta", {}).get("carrier_message_receipts", {})
        expected_cols = {
            "tenant_id",
            "channel",
            "carrier_message_id",
            "status_code",
            "disposition",
            "reply_text",
            "emergency_redirect",
            "received_at",
            "expires_at",
            "policy_ref",
        }
        self.assertEqual(set(cols), expected_cols)
        for col, entry in cols.items():
            self.assertEqual(entry["data_class"], "structural", col)
            self.assertEqual(entry["retention_basis"], "ephemeral_operational", col)


if __name__ == "__main__":
    unittest.main()
