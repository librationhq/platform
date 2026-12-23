"""Adversarial attack witnesses for PR #3836 (0166 counted record-request pages).

Witnesses two blocking defects introduced by PR #3836's live-count delivery
suppression and static dispatch-count reads:

- D1 (`packages/spine/page_delivery.py:1682-1688`, `packages/spine/paging.py:383-426`,
  `packages/spine/page_delivery.py:1034-1220, 1442-1595`): when every record
  request carried by a counted page is answered before delivery (e.g. during a
  send freeze or before an unroutable-roster beat), `page_delivery._attempt`
  suppresses SMS delivery (`live_count == 0`) with zero attempts, yet leaves
  the page unacknowledged so `_stale_arm` seals a false `page.stale_escalated`
  event, `escalate_due` / `expire_backups` promote the never-sent page through
  `backup` (suppressed again) into `manual_required`, and unroutable-roster
  delivery opens `manual_required` immediately without checking live count.
- D2 (`packages/spine/console/dispatch_read.py:75-92, 236-240, 340-352`,
  `packages/spine/api/oncall_roster.py:370-394`,
  `web/src/console/Dispatch.tsx:250-258, 3007-3015`): when some carried
  questions are answered before delivery (2 of 4), `page_delivery` texts
  "2 questions are waiting", yet `open_dispatch` still returns static
  creation-time `item_count = 4`, causing `Dispatch.tsx` to render an untrue
  "4 questions waiting" label contradicting both the SMS and live state.

Every identity, campus, seat, and endpoint here is fictional. All state and
clocks are held open by construction (zero wall-clock timing dependence).
"""
from __future__ import annotations

import contextlib
from datetime import datetime, timedelta, timezone
from enum import Enum
import json
import os
import pathlib
import sys
import types
import unittest
from unittest import mock
import uuid


def _ensure_optional_deps() -> None:
    """Install minimal in-memory stubs ONLY when psycopg/pydantic are absent
    (stdlib-only sandboxes); when real packages are installed they are used."""
    try:
        import psycopg  # noqa: F401
    except ModuleNotFoundError:
        psycopg_mod = types.ModuleType("psycopg")
        pq_mod = types.ModuleType("psycopg.pq")

        class TransactionStatus(Enum):
            IDLE = 0
            ACTIVE = 1
            INTRANS = 2
            INERROR = 3
            UNKNOWN = 4

        class IsolationLevel(Enum):
            READ_UNCOMMITTED = 1
            READ_COMMITTED = 2
            REPEATABLE_READ = 3
            SERIALIZABLE = 4

        class Error(Exception):
            sqlstate = None

        class InterfaceError(Error):
            pass

        class DatabaseError(Error):
            pass

        class OperationalError(DatabaseError):
            pass

        class InternalError(DatabaseError):
            pass

        class DataError(DatabaseError):
            pass

        class IntegrityError(DatabaseError):
            pass

        class ProgrammingError(DatabaseError):
            pass

        class CheckViolation(IntegrityError):
            sqlstate = "23514"

        class UniqueViolation(IntegrityError):
            sqlstate = "23505"

        class InsufficientPrivilege(ProgrammingError):
            sqlstate = "42501"

        errors_mod = types.ModuleType("psycopg.errors")
        for cls in (Error, InterfaceError, DatabaseError, OperationalError,
                    InternalError, DataError, IntegrityError, ProgrammingError,
                    CheckViolation, UniqueViolation, InsufficientPrivilege):
            setattr(errors_mod, cls.__name__, cls)
            setattr(psycopg_mod, cls.__name__, cls)

        pq_mod.TransactionStatus = TransactionStatus
        psycopg_mod.pq = pq_mod
        psycopg_mod.errors = errors_mod
        psycopg_mod.IsolationLevel = IsolationLevel
        sys.modules["psycopg"] = psycopg_mod
        sys.modules["psycopg.pq"] = pq_mod
        sys.modules["psycopg.errors"] = errors_mod

    try:
        import pydantic  # noqa: F401
    except ModuleNotFoundError:
        pyd = types.ModuleType("pydantic")

        class ConfigDict(dict):
            pass

        class BaseModel:
            model_fields: dict = {}

            def __init_subclass__(cls, **kwargs):
                super().__init_subclass__(**kwargs)
                cls.model_fields = dict(getattr(cls, "__annotations__", {}))

            def __init__(self, **kwargs):
                for name in self.model_fields:
                    if name in kwargs:
                        setattr(self, name, kwargs[name])
                    elif hasattr(type(self), name):
                        setattr(self, name, getattr(type(self), name))
                    else:
                        raise ValueError(f"missing field {name}")

            def model_dump(self, mode="python"):
                return {k: getattr(self, k) for k in self.model_fields}

        pyd.BaseModel = BaseModel
        pyd.ConfigDict = ConfigDict
        pyd.field_validator = lambda *a, **kw: (lambda fn: fn)
        pyd.model_validator = lambda *a, **kw: (lambda fn: fn)
        sys.modules["pydantic"] = pyd


_ensure_optional_deps()

_REPO_ROOT = os.environ.get("SPINE_REPO_ROOT")
if _REPO_ROOT:
    sys.path.insert(0, _REPO_ROOT)
else:
    _here = pathlib.Path(__file__).resolve()
    if len(_here.parents) >= 4 and (_here.parents[3] / "packages").is_dir():
        sys.path.insert(0, str(_here.parents[3]))

import psycopg  # noqa: E402
from packages.spine import page_delivery, paging  # noqa: E402
from packages.spine.console import dispatch_read  # noqa: E402


TENANT = "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"
ONCALL = "oncall-seat"
BACKUP = "backup-seat"
SHIELD = "shield-officer"
EP_PRIMARY = "+12015550101"
EP_BACKUP = "+12015550102"
AFTER_HOURS = lambda _dt: "after_hours"


class _SpineState:
    """Deterministic in-memory model of the spine tables touched by PR #3836."""

    def __init__(self):
        self.now = datetime(2026, 12, 22, 2, 0, 0, tzinfo=timezone.utc)
        self.tenant = TENANT
        self.frozen_platform = False
        self.frozen_campus = False
        self.oncall_contacts = {TENANT: (ONCALL, "seam")}
        self.operators = {
            (TENANT, ONCALL): True,
            (TENANT, BACKUP): True,
            (TENANT, SHIELD): True,
        }
        self.operator_roles = [(TENANT, SHIELD, "shield_officer", None)]
        self.roster = [
            (TENANT, 1, "primary", ONCALL, EP_PRIMARY),
            (TENANT, 1, "backup", BACKUP, EP_BACKUP),
        ]
        self.record_requests: dict[str, dict] = {}
        self.pages: dict[str, dict] = {}
        self.record_request_page_items: list[dict] = []
        self.page_deliveries: dict[str, dict] = {}
        self.page_delivery_attempts: list[dict] = []
        self.page_manual_fallbacks: set[tuple[str, str]] = set()
        self.event_staging: list[dict] = []

    def add_overdue_request(self) -> str:
        rid = str(uuid.uuid4())
        self.record_requests[rid] = {
            "tenant_id": TENANT,
            "request_id": rid,
            "seal_salt": os.urandom(32),
            "escalated_at": self.now - timedelta(hours=5),
            "created_at": self.now - timedelta(hours=5),
            "interim_class": None,
            "final_class": None,
            "flood_of": None,
            "flood_opens": False,
            "flood_closed_at": None,
        }
        return rid

    def answer(self, rid: str, final_class: str = "not_proved") -> None:
        self.record_requests[rid]["final_class"] = final_class

    def seat_eligible(self, tenant_id: str, handle: str) -> bool:
        if not self.operators.get((tenant_id, handle), False):
            return False
        shields = {
            h for (t, h, role, _z) in self.operator_roles
            if t == tenant_id and role in ("shield_officer", "shield_backup")
        }
        return handle not in shields


class _FakeInfo:
    def __init__(self):
        self.transaction_status = psycopg.pq.TransactionStatus.IDLE


class _FakeConn:
    def __init__(self, state: _SpineState):
        self.state = state
        self.closed = False
        self.broken = False
        self.autocommit = True
        self.isolation_level = psycopg.IsolationLevel.READ_COMMITTED
        self.info = _FakeInfo()
        self._depth = 0

    @contextlib.contextmanager
    def transaction(self):
        self._depth += 1
        self.info.transaction_status = psycopg.pq.TransactionStatus.INTRANS
        try:
            yield self
        finally:
            self._depth -= 1
            if self._depth == 0:
                self.info.transaction_status = psycopg.pq.TransactionStatus.IDLE

    def cursor(self):
        return _FakeCursor(self)


class _FakeCursor:
    def __init__(self, conn: _FakeConn):
        self.conn = conn
        self.connection = conn
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)

    def execute(self, sql: str, params=None):
        st = self.conn.state
        q = " ".join(sql.split())
        self._rows = []

        if q.startswith("SET TRANSACTION ISOLATION LEVEL") or q.startswith("LOCK TABLE"):
            return
        if q in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
            self._rows = [("read committed",)]
            return
        if q == "SELECT spine.current_tenant()":
            self._rows = [(st.tenant,)]
            return
        if "SELECT pg_advisory_xact_lock(" in q:
            self._rows = [(None,)]
            return
        if "policy_key = 'oncall_page_ack'" in q:
            self._rows = [({"minutes": 30},)]
            return
        if "SELECT value, version FROM spine.send_policy" in q:
            self._rows = [({"minutes": 15}, 1)]
            return
        if "global_send_freeze" in q:
            self._rows = [(st.frozen_platform, st.frozen_campus)]
            return
        if q.startswith("SELECT synthetic FROM spine.tenants"):
            self._rows = [(True,)]
            return
        if "FROM spine.oncall_contacts" in q:
            c = st.oncall_contacts.get(params[0])
            self._rows = [c] if c else []
            return
        if "FROM spine.operator_roles r JOIN spine.operators o" in q:
            tid = params[0]
            self._rows = sorted({
                (role, h) for t, h, role, z in st.operator_roles
                if t == tid and z is None
                and role in ("shield_officer", "shield_backup")
                and st.operators.get((t, h))
            })
            return
        if q.startswith("SELECT o.operator_id FROM spine.operators o"):
            return
        if ("FROM spine.cards" in q and "FOR SHARE" in q) or (
                "FROM spine.reports" in q and "FOR SHARE" in q):
            return
        if q.startswith("SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id,") and "FROM spine.pages p LEFT JOIN spine.appeals ap" in q:
            _kind, tid, pid = params
            p = st.pages.get(pid)
            if p and p["tenant_id"] == tid:
                self._rows = [(p["subject_kind"], p["subject_id"], p["card_id"], None, None)]
            return
        if q.startswith("SELECT EXISTS (SELECT 1 FROM spine.pages p") and "implicated_refs" in q:
            self._rows = [(False,)]
            return
        if q.startswith("SELECT NOT (EXISTS (SELECT 1 FROM spine.cards c_imp"):
            self._rows = [(True,)]
            return
        if "FROM spine.oncall_roster r WHERE r.tenant_id = %s AND r.slot = 'primary'" in q:
            cands = [r for r in st.roster if r[0] == params[0] and r[2] == "primary"]
            if cands:
                r = max(cands, key=lambda x: x[1])
                self._rows = [(r[1], r[3], r[4])]
            return
        if "FROM spine.oncall_roster r WHERE r.tenant_id = %s AND r.revision = %s AND r.slot = 'backup'" in q:
            tid, rev = params
            cands = [r for r in st.roster if r[0] == tid and r[1] == rev and r[2] == "backup"]
            if cands:
                self._rows = [(cands[0][3], cands[0][4])]
            return
        if q.startswith("SELECT 1 FROM spine.oncall_roster r") and "r.slot = 'backup'" in q:
            tid = params["t"]
            cands = [r for r in st.roster if r[0] == tid and r[2] == "backup"]
            if cands:
                r = max(cands, key=lambda x: x[1])
                if st.seat_eligible(tid, r[3]):
                    self._rows = [(1,)]
            return
        if q.startswith("SELECT r.revision, r.endpoint FROM spine.pages p JOIN spine.oncall_roster r"):
            tid, pid = params["t"], params["page_id"]
            cands = [r for r in st.roster if r[0] == tid and r[2] == "backup"]
            if cands:
                r = max(cands, key=lambda x: x[1])
                tried = any(a["page_id"] == pid and a["slot"] == "backup"
                            for a in st.page_delivery_attempts)
                if not tried and st.seat_eligible(tid, r[3]):
                    self._rows = [(r[1], r[4])]
            return

        # Empty auxiliary arms
        if (q.startswith("SELECT r.task_id, n.card_id, r.notice_id FROM spine.restore_reach_tasks")
                or q.startswith("SELECT t.task_id, t.notice_id,")
                or q.startswith("SELECT observer_run_id")
                or q.startswith("SELECT t.task_id, t.card_id, t.kind FROM spine.escalation_tasks")
                or q.startswith("SELECT k.appeal_id, a.card_id FROM spine.appeal_clocks")
                or q.startswith("SELECT quarantine_id, reason FROM spine.staging_quarantine")
                or q.startswith("SELECT a.assignment_id, a.card_id,")
                or q.startswith("SELECT a.attempt_id FROM spine.page_delivery_attempts")):
            return

        # Stale arm SELECT (supports both 5-column and 6-column with item_count)
        if ("FROM spine.pages" in q and "acked_at IS NULL" in q
                and "stale_sealed_at IS NULL" in q and "ack_deadline < now()" in q):
            tid = params[0]
            with_count = "item_count" in q.split("FROM")[0]
            for p in st.pages.values():
                if (p["tenant_id"] == tid and p["acked_at"] is None
                        and p["stale_sealed_at"] is None and p["ack_deadline"] < st.now):
                    row = (p["page_id"], p["subject_kind"], p["subject_id"],
                           p["card_id"], p["ack_deadline"])
                    self._rows.append(row + (p["item_count"],) if with_count else row)
            return

        if q.startswith("UPDATE spine.pages SET stale_sealed_at = now()"):
            tid, pid = params
            p = st.pages.get(pid)
            if p and p["tenant_id"] == tid and p["stale_sealed_at"] is None:
                p["stale_sealed_at"] = st.now
                self._rows = [(pid,)]
            return

        if q.startswith("SELECT r.request_id, r.seal_salt FROM spine.record_requests r"):
            tid = params[0]
            if "r.flood_opens AND r.flood_closed_at IS NULL" in q:
                return
            out = []
            for r in st.record_requests.values():
                if r["tenant_id"] != tid or r["seal_salt"] is None:
                    continue
                if "r.final_class IS NULL" in q and r["final_class"] is not None:
                    continue
                if "r.interim_class IS NULL" in q and r["interim_class"] is not None:
                    continue
                if "r.escalated_at IS NOT NULL" in q and r["escalated_at"] is None:
                    continue
                out.append(r)
            out.sort(key=lambda x: (x["escalated_at"] or x["created_at"], x["created_at"], x["request_id"]))
            self._rows = [(r["request_id"], r["seal_salt"]) for r in out]
            return

        if q.startswith("SELECT r.request_id::text FROM spine.record_requests r"):
            tid, rids, interim_too = params
            rid_set = set(rids)
            out = [
                r["request_id"] for r in st.record_requests.values()
                if r["tenant_id"] == tid and r["request_id"] in rid_set
                and r["final_class"] is None and r["seal_salt"] is not None
                and (interim_too or (r["interim_class"] is None and r["escalated_at"] is not None))
            ]
            self._rows = [(rid,) for rid in sorted(out)]
            return

        if ("FROM spine.record_request_page_items" in q and "UNION" in q
                and "FROM spine.pages" in q):
            tid1, s1, tid2, kind, s2 = params
            found = {
                it["subject_id"] for it in st.record_request_page_items
                if it["tenant_id"] == tid1 and it["subject_id"] in set(s1)
            } | {
                p["subject_id"] for p in st.pages.values()
                if p["tenant_id"] == tid2 and p["subject_kind"] == kind
                and p["subject_id"] in set(s2)
            }
            self._rows = [(s,) for s in sorted(found)]
            return

        if q == "SELECT subject_id::text FROM spine.record_request_page_items WHERE tenant_id = %s AND page_id = %s":
            tid, pid = params
            self._rows = [
                (it["subject_id"],) for it in st.record_request_page_items
                if it["tenant_id"] == tid and it["page_id"] == pid
            ]
            return

        if ("FROM spine.record_request_page_items" in q and "page_id = ANY(" in q):
            tid = params["t"] if isinstance(params, dict) else params[0]
            pids = set(params["pages"] if isinstance(params, dict) else params[1])
            self._rows = [
                (it["page_id"], it["subject_id"]) for it in st.record_request_page_items
                if it["tenant_id"] == tid and it["page_id"] in pids
            ]
            return

        if q.startswith("INSERT INTO spine.pages"):
            tid, kind, subj, card_id, contact_ref, channel, ack_minutes, item_count = params
            if item_count is not None and (kind != "record_request_unanswered" or item_count < 1):
                raise psycopg.errors.CheckViolation("pages_item_count_is_positive")
            for p in st.pages.values():
                if p["tenant_id"] == tid and p["subject_kind"] == kind and p["subject_id"] == subj:
                    return
            pid = str(uuid.uuid4())
            deadline = st.now + timedelta(minutes=ack_minutes)
            st.pages[pid] = {
                "page_id": pid, "tenant_id": tid, "subject_kind": kind,
                "subject_id": subj, "card_id": card_id, "contact_ref": contact_ref,
                "channel": channel, "sent_at": st.now, "ack_deadline": deadline,
                "acked_at": None, "acked_by": None, "stale_sealed_at": None,
                "item_count": item_count,
            }
            self._rows = [(pid, deadline)]
            return

        if q.startswith("INSERT INTO spine.record_request_page_items"):
            tid, pid, subjs = params
            p = st.pages.get(pid)
            if not p or p["subject_kind"] != "record_request_unanswered" or p["item_count"] is None:
                raise psycopg.errors.CheckViolation("a_record_request_page_item_is_kept")
            for s in subjs:
                st.record_request_page_items.append({
                    "tenant_id": tid, "page_id": pid, "subject_id": s, "created_at": st.now,
                })
            return

        if q.startswith("INSERT INTO spine.event_staging"):
            tid, card_id, literal, payload = params
            st.event_staging.append({
                "tenant_id": tid, "card_id": card_id,
                "literal": literal, "payload": json.loads(payload),
            })
            return

        if "FROM spine.pages p WHERE p.tenant_id = %s AND p.acked_at IS NULL AND p.stale_sealed_at IS NOT NULL" in q:
            tid = params[0]
            with_meta = "subject_kind" in q.split("FROM")[0]
            for p in st.pages.values():
                if (p["tenant_id"] == tid and p["acked_at"] is None
                        and p["stale_sealed_at"] is not None
                        and p["page_id"] not in st.page_deliveries):
                    self._rows.append(
                        (p["page_id"], p["subject_kind"], p["item_count"])
                        if with_meta else (p["page_id"],)
                    )
            return

        if q == "SELECT acked_at, stale_sealed_at FROM spine.pages WHERE tenant_id = %s AND page_id = %s FOR UPDATE":
            tid, pid = params
            p = st.pages.get(pid)
            if p and p["tenant_id"] == tid:
                self._rows = [(p["acked_at"], p["stale_sealed_at"])]
            return

        if "SELECT s.payload->>'cascade' FROM spine.event_staging s" in q:
            tid, pid = params
            self._rows = [
                (ev["payload"]["cascade"],) for ev in st.event_staging
                if ev["tenant_id"] == tid and ev["literal"] == "page.stale_escalated"
                and ev["payload"].get("page_id") == str(pid)
            ]
            return

        if q.startswith("INSERT INTO spine.page_deliveries"):
            if "'backup', 'backup'" in q:
                cascade, rev, minutes, _m2, _ver, tid, pid = params
                p = st.pages.get(pid)
                if p and p["acked_at"] is None and pid not in st.page_deliveries:
                    st.page_deliveries[pid] = {
                        "tenant_id": tid, "page_id": pid, "sealed_cascade": cascade,
                        "roster_revision": rev, "phase": "backup", "escalated_at": st.now,
                        "backup_deadline": st.now + timedelta(minutes=minutes),
                        "manual_required_at": None,
                    }
                    self._rows = [(pid,)]
                return
            if "'none_configured', 'manual_required'" in q:
                tid, pid, _t2 = params
                p = st.pages.get(pid)
                has_t1 = any(a["page_id"] == pid and a["try_no"] == 1
                             for a in st.page_delivery_attempts)
                if p and p["acked_at"] is None and not has_t1 and pid not in st.page_deliveries:
                    st.page_deliveries[pid] = {
                        "tenant_id": tid, "page_id": pid, "sealed_cascade": "none_configured",
                        "roster_revision": None, "phase": "manual_required",
                        "escalated_at": st.now, "backup_deadline": None,
                        "manual_required_at": st.now,
                    }
                    self._rows = [(pid,)]
                return
            cascade, tid, pid = params
            p = st.pages.get(pid)
            if p and p["acked_at"] is None and pid not in st.page_deliveries:
                st.page_deliveries[pid] = {
                    "tenant_id": tid, "page_id": pid, "sealed_cascade": cascade,
                    "roster_revision": None, "phase": "manual_required",
                    "escalated_at": st.now, "backup_deadline": None,
                    "manual_required_at": st.now,
                }
                self._rows = [(pid,)]
            return

        if "FROM spine.page_deliveries d JOIN spine.pages p" in q and "d.phase = 'backup'" in q:
            if "r.slot = d.backup_slot" in q or isinstance(params, dict):
                return
            tid = params[0]
            with_meta = "subject_kind" in q.split("FROM")[0]
            for d in st.page_deliveries.values():
                p = st.pages[d["page_id"]]
                if (d["tenant_id"] == tid and d["phase"] == "backup"
                        and d["backup_deadline"] <= st.now and p["acked_at"] is None):
                    self._rows.append(
                        (d["page_id"], p["subject_kind"], p["item_count"])
                        if with_meta else (d["page_id"],)
                    )
            return

        if q.startswith("UPDATE spine.page_deliveries d SET phase = 'manual_required'"):
            tid, pid = params[0], params[1]
            d = st.page_deliveries.get(pid)
            if d and d["tenant_id"] == tid and d["phase"] == "backup" and st.pages[pid]["acked_at"] is None:
                d["phase"] = "manual_required"
                d["manual_required_at"] = d["backup_deadline"] or st.now
                self._rows = [(pid,)]
            return

        if q.startswith("SELECT a.page_id, a.slot, a.roster_revision, a.attempt_id, r.endpoint, p.subject_kind, p.item_count FROM spine.page_delivery_attempts a"):
            return

        if q.startswith("SELECT d.page_id, d.roster_revision, r.endpoint, p.subject_kind, p.item_count FROM spine.page_deliveries d"):
            tid = params["t"]
            for d in st.page_deliveries.values():
                p = st.pages[d["page_id"]]
                if d["tenant_id"] != tid or d["phase"] not in ("backup", "manual_required") or p["acked_at"] is not None:
                    continue
                if d["roster_revision"] is None or any(
                    a["page_id"] == d["page_id"] and a["slot"] == "backup" and a["try_no"] == 1
                    for a in st.page_delivery_attempts
                ):
                    continue
                r = next((x for x in st.roster if x[0] == tid and x[1] == d["roster_revision"] and x[2] == "backup"), None)
                if r and st.seat_eligible(tid, r[3]):
                    self._rows.append((d["page_id"], d["roster_revision"], r[4], p["subject_kind"], p["item_count"]))
            return

        if q.startswith("SELECT p.page_id, p.subject_kind, p.contact_ref, p.item_count,"):
            tid = params["t"]
            p_elig = st.seat_eligible(tid, params["primary_seat"])
            b_elig = st.seat_eligible(tid, params["backup_seat"]) if params.get("backup_seat") else False
            for p in st.pages.values():
                if p["tenant_id"] != tid or p["acked_at"] is not None:
                    continue
                if p["page_id"] in st.page_deliveries:
                    continue
                if any(a["page_id"] == p["page_id"] and a["try_no"] == 1 for a in st.page_delivery_attempts):
                    continue
                self._rows.append((p["page_id"], p["subject_kind"], p["contact_ref"], p["item_count"], p_elig, b_elig))
            return

        if q.startswith("INSERT INTO spine.page_delivery_attempts"):
            tid, pid, slot, try_no = params["t"], params["page_id"], params["slot"], params["try_no"]
            if any(a["page_id"] == pid and a["slot"] == slot and a["try_no"] == try_no for a in st.page_delivery_attempts):
                return
            st.page_delivery_attempts.append({
                "tenant_id": tid, "attempt_id": params["attempt_id"], "page_id": pid,
                "slot": slot, "try_no": try_no, "roster_revision": params["revision"],
                "state": "submitting", "lease_token": params["lease_token"],
                "created_at": st.now, "observed_at": None,
            })
            self._rows = [(params["attempt_id"],)]
            return

        if q.startswith("UPDATE spine.page_delivery_attempts a SET state = %s"):
            outcome, _pref, _tid, aid, lease = params[:5]
            for a in st.page_delivery_attempts:
                if a["attempt_id"] == aid and a["state"] == "submitting" and a["lease_token"] == lease:
                    a["state"] = outcome
                    a["observed_at"] = st.now
                    self._rows = [(a["page_id"], a["slot"], a["try_no"], "fake", a["roster_revision"])]
                    return
            return

        if q.startswith("SELECT p.card_id, r.seat_ref FROM spine.pages p"):
            rev, slot, tid, _t2, pid = params
            p = st.pages.get(pid)
            r = next((x for x in st.roster if x[0] == tid and x[1] == rev and x[2] == slot), None)
            if p and r:
                self._rows = [(p["card_id"], r[3])]
            return

        if q.startswith("SELECT p.page_id, p.subject_kind, p.subject_id, p.card_id, p.contact_ref,"):
            tid = params["t"]
            for p in st.pages.values():
                if p["tenant_id"] != tid or p["acked_at"] is not None:
                    continue
                d = st.page_deliveries.get(p["page_id"])
                manual_at = None
                if d and (tid, p["page_id"]) not in st.page_manual_fallbacks:
                    if d["phase"] == "manual_required" or (d["phase"] == "backup" and d["backup_deadline"] <= st.now):
                        manual_at = d["manual_required_at"] or d["backup_deadline"]
                self._rows.append((
                    p["page_id"], p["subject_kind"], p["subject_id"], p["card_id"],
                    p["contact_ref"], p["channel"], p["sent_at"], p["ack_deadline"],
                    p["stale_sealed_at"], manual_at, p["item_count"],
                ))
            return

        if q.startswith("SELECT a.page_id, a.slot, a.try_no, a.state, r.seat_ref, a.created_at, a.observed_at FROM spine.page_delivery_attempts"):
            tid, pids = params["t"], set(params["pages"])
            for a in st.page_delivery_attempts:
                if a["tenant_id"] == tid and a["page_id"] in pids:
                    seat = next(x[3] for x in st.roster if x[0] == tid and x[1] == a["roster_revision"] and x[2] == a["slot"])
                    self._rows.append((a["page_id"], a["slot"], a["try_no"], a["state"], seat, a["created_at"], a["observed_at"]))
            return

        raise AssertionError(f"Unhandled SQL in witness fixture: {q}")


class _FakeWire:
    wire = "fake"

    def __init__(self):
        self.sent: list[tuple[str, str, str]] = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        return f"fake-ref-{len(self.sent)}"


class CountedRecordPagesAttackR1(unittest.TestCase):

    def test_D1_all_answered_suppressed_page_never_stale_seals_or_reaches_manual_required(self):
        """D1 (BLOCKING): When all 4 carried record requests are answered
        before delivery (e.g. during a send freeze), `page_delivery` suppresses
        SMS delivery (`live_count == 0`, zero attempts). Advancing past
        `ack_deadline` and `backup_deadline` MUST NOT seal a false
        `page.stale_escalated` event, escalate to backup, or promote the
        never-sent page to `manual_required`."""
        st = _SpineState()
        st.frozen_campus = True
        conn = _FakeConn(st)
        rids = [st.add_overdue_request() for _ in range(4)]

        quiet_hr = {
            "harm_risk_pages": 0,
            "harm_risk_resolved": 0,
            "harm_risk_unpaged": 0,
            "harm_risk_suppressed": 0,
            "harm_risk_roster_unconfigured": False,
            "detector_errors": {},
        }
        with mock.patch(
            "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
            return_value=quiet_hr,
        ):
            sweep1 = paging.sweep_pages(conn, tenant_id=TENANT, window_at=AFTER_HOURS)
            self.assertEqual(sweep1["pages_sent"], 1)
            for rid in rids:
                st.answer(rid)
            st.frozen_campus = False

            wire = _FakeWire()
            beat1 = page_delivery.beat(conn, tenant_id=TENANT, wire=wire)
            self.assertEqual(wire.sent, [])
            self.assertEqual(beat1["sent"], 0)
            self.assertEqual(st.page_delivery_attempts, [])

            # Advance past ack_deadline (31m) and backup_deadline (+16m):
            # a page suppressed with zero waiting questions must never stale-seal
            # or escalate to backup/manual_required.
            st.now += timedelta(minutes=31)
            sweep2 = paging.sweep_pages(conn, tenant_id=TENANT, window_at=AFTER_HOURS)
        beat2 = page_delivery.beat(conn, tenant_id=TENANT, wire=wire)
        st.now += timedelta(minutes=16)
        beat3 = page_delivery.beat(conn, tenant_id=TENANT, wire=wire)

        stale_events = [e for e in st.event_staging if e["literal"] == "page.stale_escalated"]
        self.assertEqual(
            sweep2["stale_pages"], 0,
            "suppressed zero-waiting counted page was falsely stale-sealed",
        )
        self.assertEqual(
            stale_events, [],
            "proof chain sealed page.stale_escalated for a never-sent zero-waiting page",
        )
        self.assertEqual(
            beat2["escalated"], 0,
            "suppressed zero-waiting counted page falsely escalated to backup",
        )
        self.assertEqual(
            beat2["manual"] + beat3["manual"], 0,
            "suppressed zero-waiting counted page falsely escalated to manual_required",
        )
        self.assertEqual(
            st.page_deliveries, {},
            "spine.page_deliveries gained a phantom escalation row for 0 waiting questions",
        )

    def test_D1b_unroutable_roster_with_zero_waiting_questions_never_opens_manual_required(self):
        """D1b (BLOCKING): When all 4 carried record requests are already
        answered before delivery and the campus roster has no routable
        endpoint, `page_delivery.beat` must check live waiting count before
        opening `manual_required`, never raising a phantom manual emergency."""
        st = _SpineState()
        st.roster = [(TENANT, 1, "primary", ONCALL, "   ")]  # blank endpoint, no backup
        conn = _FakeConn(st)
        rids = [st.add_overdue_request() for _ in range(4)]

        with mock.patch(
            "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
            return_value={
                "harm_risk_pages": 0,
                "harm_risk_resolved": 0,
                "harm_risk_unpaged": 0,
                "harm_risk_suppressed": 0,
                "harm_risk_roster_unconfigured": False,
                "detector_errors": {},
            },
        ):
            self.assertEqual(
                paging.sweep_pages(conn, tenant_id=TENANT, window_at=AFTER_HOURS)["pages_sent"],
                1,
            )
        for rid in rids:
            st.answer(rid)

        wire = _FakeWire()
        beat = page_delivery.beat(conn, tenant_id=TENANT, wire=wire)
        self.assertEqual(wire.sent, [])
        self.assertEqual(
            beat["manual"], 0,
            "unroutable-roster branch bypassed live_count == 0 and opened manual_required",
        )
        self.assertEqual(st.page_deliveries, {})

    def test_D2_open_dispatch_matches_live_waiting_count_sent_in_sms(self):
        """D2 (BLOCKING): When 2 of 4 carried record requests are answered
        during a send freeze before delivery, `page_delivery.beat` sends an SMS
        saying '2 questions are waiting'. `dispatch_read.open_dispatch` MUST
        report `item_count == 2` so `Dispatch.tsx` renders '2 questions waiting'
        rather than the stale creation-time '4 questions waiting'."""
        st = _SpineState()
        st.frozen_campus = True
        conn = _FakeConn(st)
        rids = [st.add_overdue_request() for _ in range(4)]

        with mock.patch(
            "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
            return_value={
                "harm_risk_pages": 0,
                "harm_risk_resolved": 0,
                "harm_risk_unpaged": 0,
                "harm_risk_suppressed": 0,
                "harm_risk_roster_unconfigured": False,
                "detector_errors": {},
            },
        ):
            self.assertEqual(
                paging.sweep_pages(conn, tenant_id=TENANT, window_at=AFTER_HOURS)["pages_sent"],
                1,
            )
        st.answer(rids[0])
        st.answer(rids[1])
        st.frozen_campus = False

        wire = _FakeWire()
        beat = page_delivery.beat(conn, tenant_id=TENANT, wire=wire)
        self.assertEqual(beat["sent"], 1)
        self.assertEqual(len(wire.sent), 1)
        self.assertIn("2 questions are waiting", wire.sent[0][1])

        disp = dispatch_read.open_dispatch(conn, tenant_id=TENANT)
        self.assertEqual(len(disp.pages), 1)
        self.assertEqual(
            disp.pages[0].item_count, 2,
            f"SMS said '2 questions are waiting' while open_dispatch reported "
            f"item_count={disp.pages[0].item_count!r} (Dispatch.tsx renders "
            f"'{disp.pages[0].item_count} questions waiting')",
        )


if __name__ == "__main__":
    unittest.main()
