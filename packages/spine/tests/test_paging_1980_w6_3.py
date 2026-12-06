"""Zero-DB failing-first witnesses for Floor-2 P0 #1980 (W6-3 reporter shield
across `paging.py`, `page_delivery.py`, `POST /api/console/pages/{id}/acknowledge`,
`GET /api/console/dispatch`, `GET /api/console/pages/manual-required`, and
`POST /api/console/pages/{id}/manual-fallback`).

Every test drives the real production entry points over an in-memory fake DB
connection/cursor and FastAPI `TestClient` (no Docker/PostgreSQL required;
runs under `road/check-fast`). The companion module
`test_paging_1980_w6_3_live.py` drives the full live-PostgreSQL suite.

Fictional data only: dialable fictional SMS numbers in the 555-01xx range and
fictional seat handles.
"""
from __future__ import annotations

import contextlib
import json
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine import page_delivery, paging  # noqa: E402
from packages.spine.api.app import app  # noqa: E402
from packages.spine.api.console_api import (  # noqa: E402
    PAGE_ALREADY_ACKNOWLEDGED_BY_THIS_SEAT,
    PAGE_NOT_ADDRESSED_TO_THIS_SEAT,
    _FLAT_MISS_PAGE,
)
from packages.spine.api.session import WitnessedOperator, require_operator  # noqa: E402
from packages.spine.console.dispatch_read import open_dispatch  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000001980"
OTHER_TENANT = "00000000-0000-4000-8000-000000001981"

SEAT_PRIMARY = "oncall-alpha"
SEAT_BACKUP = "oncall-beta"
SEAT_DESK = "desk-neutral"
SEAT_UNRELATED = "other-seat"

EP_PRIMARY = "+12025550111"
EP_BACKUP = "+12025550112"

FIXED_NOW = datetime(2026, 12, 6, 3, 15, tzinfo=timezone.utc)
AFTER_HOURS = lambda _now: "after_hours"  # noqa: E731


class _FakeInfo:
    transaction_status = psycopg.pq.TransactionStatus.IDLE


class _FakeWire:
    wire = "fake_w63"

    def __init__(self, *, on_open=None):
        self.sent: list[tuple[str, str, str]] = []
        self.opened: list[tuple[str, str, str]] = []
        self._on_open = on_open

    def open_send(self, *, endpoint, body, client_ref):
        self.opened.append((endpoint, body, client_ref))
        if self._on_open is not None:
            self._on_open(endpoint, body, client_ref)
        wire = self

        class _Open:
            def __init__(self):
                self.closed = False

            def send(self):
                wire.sent.append((endpoint, body, client_ref))
                return f"SM-{client_ref[:8]}"

            def close(self):
                self.closed = True

        return _Open()


class _FakeDb:
    """In-memory relational state for paging, page_delivery, dispatch, and
    console routes. Supports `FOR SHARE` / `FOR UPDATE`, `oncall_contacts`,
    `oncall_roster`, `cards`, `escalation_tasks`, `pages`, `page_deliveries`,
    `page_delivery_attempts`, `page_manual_fallbacks`, `assignment_states`,
    `restore_reach_tasks`, `notices`, `last_inch_holders`, and `event_staging`.
    """

    def __init__(self, tenant_id: str = TENANT, *, now: datetime = FIXED_NOW):
        self.tenant_id = tenant_id
        self.session_tenant = tenant_id
        self.now = now
        self.synthetic = True
        self.frozen_platform = False
        self.frozen_campus = False
        self.ack_minutes = 30
        self.backup_ack_minutes = 30
        self.backup_ack_version = 1

        self.oncall_contact: tuple[str, str] | None = (SEAT_PRIMARY, "seam")
        # list of dicts: revision, slot, seat_ref, endpoint
        self.roster: list[dict] = []
        # card_id -> {"implicated_refs": list[str] | None, "base": str}
        self.cards: dict[str, dict] = {}
        # task_id -> {"card_id": str, "kind": str, "resolved_at": datetime|None}
        self.escalation_tasks: dict[str, dict] = {}
        # quarantine_id -> {"reason": str, "paged_at": datetime|None, "reconciled_at": None}
        self.quarantines: dict[str, dict] = {}
        # page_id -> dict
        self.pages: dict[str, dict] = {}
        # page_id -> dict (spine.page_deliveries)
        self.deliveries: dict[str, dict] = {}
        # attempt_id -> dict (spine.page_delivery_attempts)
        self.attempts: dict[str, dict] = {}
        # page_id -> dict (spine.page_manual_fallbacks)
        self.manual_fallbacks: dict[str, dict] = {}
        # assignment_id -> dict
        self.assignments: dict[str, dict] = {}
        # task_id -> dict (restore_reach_tasks for high-need arm + dispatch follow_ups)
        self.follow_ups: dict[str, dict] = {}
        # appeal_id -> {"card_id": str, "state": str, "escalated": bool}
        self.appeals: dict[str, dict] = {}
        # appeal_id -> set of contested handles (for #730 simulation)
        self.appeal_contested: dict[str, set[str]] = {}
        # handles that are shield seats or inactive operators (for #730 simulation)
        self.shield_seats: set[str] = {"shield_officer", "shield_backup"}
        self.inactive_seats: set[str] = set()
        # list of dicts (event_staging)
        self.staged: list[dict] = []
        # every SQL statement executed against this fake DB (for FOR SHARE lock checks)
        self.queries: list[str] = []

    def is_appeal_seat_eligible(self, seat: str | None, appeal_id: str | None) -> bool:
        if not seat:
            return False
        if seat in self.inactive_seats or seat in self.shield_seats:
            return False
        if appeal_id is not None and seat in self.appeal_contested.get(str(appeal_id), set()):
            return False
        return True

    def set_roster(self, *, revision: int = 1, primary: tuple[str, str] | None = None,
                   backup: tuple[str, str] | None = None):
        if primary is not None:
            self.roster.append({
                "revision": revision, "slot": "primary",
                "seat_ref": primary[0], "endpoint": primary[1],
            })
            self.oncall_contact = (primary[0], "seam")
        if backup is not None:
            self.roster.append({
                "revision": revision, "slot": "backup",
                "seat_ref": backup[0], "endpoint": backup[1],
            })

    def add_card(self, *, implicated_refs: list[str] | None = None,
                 base: str = "received") -> str:
        cid = str(uuid.uuid4())
        self.cards[cid] = {"implicated_refs": implicated_refs, "base": base}
        return cid

    def add_task(self, card_id: str, *, kind: str = "waiting_card") -> str:
        tid = str(uuid.uuid4())
        self.escalation_tasks[tid] = {
            "card_id": card_id, "kind": kind, "resolved_at": None,
        }
        return tid

    def add_page(self, *, card_id: str | None, contact_ref: str,
                 subject_kind: str = "escalation_task",
                 subject_id: str | None = None,
                 acked_at: datetime | None = None,
                 acked_by: str | None = None,
                 stale_sealed_at: datetime | None = None,
                 ack_deadline: datetime | None = None,
                 tenant_id: str | None = None) -> str:
        pid = str(uuid.uuid4())
        self.pages[pid] = {
            "page_id": pid,
            "tenant_id": tenant_id or self.tenant_id,
            "subject_kind": subject_kind,
            "subject_id": subject_id or str(uuid.uuid4()),
            "card_id": card_id,
            "contact_ref": contact_ref,
            "channel": "seam",
            "sent_at": self.now - timedelta(minutes=10),
            "ack_deadline": ack_deadline or (self.now + timedelta(minutes=20)),
            "acked_at": acked_at,
            "acked_by": acked_by,
            "stale_sealed_at": stale_sealed_at,
        }
        return pid

    def latest_roster_rev(self) -> int | None:
        if not self.roster:
            return None
        return max(r["revision"] for r in self.roster)

    def roster_row(self, revision: int, slot: str) -> dict | None:
        for r in self.roster:
            if r["revision"] == revision and r["slot"] == slot:
                return r
        return None

    def conn(self) -> "_FakeConn":
        return _FakeConn(self)


class _FakeConn:
    closed = False
    autocommit = True
    info = _FakeInfo()

    def __init__(self, db: _FakeDb):
        self.db = db

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def cursor(self):
        return _FakeCursor(self.db)

    @contextlib.contextmanager
    def transaction(self):
        yield


class _FakeCursor:
    def __init__(self, db: _FakeDb):
        self.db = db
        self._rows: list[tuple] = []
        self._idx = 0
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def fetchone(self):
        if self._idx >= len(self._rows):
            return None
        row = self._rows[self._idx]
        self._idx += 1
        return row

    def fetchall(self):
        rest = self._rows[self._idx:]
        self._idx = len(self._rows)
        return rest

    def _set(self, rows):
        self._rows = list(rows)
        self._idx = 0
        self.rowcount = len(self._rows)

    def execute(self, sql: str, params=None):
        q = " ".join(sql.split())
        db = self.db
        db.queries.append(q)

        # 1. assert_session_tenant
        if "spine.current_tenant()" in q or "current_setting('app.tenant_id'" in q:
            self._set([(db.session_tenant,)])
            return

        # 2. send_frozen (both platform and campus in one SELECT)
        if "global_send_freeze" in q and "spine.tenant_send_freeze" in q:
            self._set([(db.frozen_platform, db.frozen_campus)])
            return

        # 3. send_policy (ack_minutes / backup_ack)
        if "FROM spine.send_policy" in q:
            if "'oncall_page_ack'" in q:
                self._set([({"minutes": db.ack_minutes},)])
                return
            if "policy_key = %s" in q and params and params[0] == "oncall_backup_ack":
                self._set([({"minutes": db.backup_ack_minutes}, db.backup_ack_version)])
                return
            self._set([])
            return

        # 4. spine.tenants synthetic check
        if "SELECT synthetic FROM spine.tenants" in q:
            self._set([(db.synthetic,)] if params[0] == db.tenant_id else [])
            return

        # 4b. paging._appeal_page_recipient WITH ap AS (...) query (#730)
        if "WITH ap AS (" in q and "SELECT o.handle FROM candidate" in q:
            max_rev = db.latest_roster_rev()
            cands: list[str] = []
            if db.oncall_contact is not None:
                cands.append(db.oncall_contact[0])
            if max_rev is not None:
                br = db.roster_row(max_rev, "backup")
                if br is not None and br["seat_ref"] not in cands:
                    cands.append(br["seat_ref"])
            self._set([(h,) for h in cands])
            return

        # 4c. page_delivery: INSERT INTO spine.page_delivery_attempts (#730 dict params)
        if "INSERT INTO spine.page_delivery_attempts" in q:
            if isinstance(params, dict):
                attempt_id = params["attempt_id"]
                slot = params["slot"]
                try_no = params["try_no"]
                revision = params["revision"]
                client_ref = params["client_ref"]
                wire_name = params["wire_name"]
                lease_token = params["lease_token"]
                lease_td = params["lease"]
                tid = params["t"]
                pid = str(params["page_id"])
            else:
                (attempt_id, slot, try_no, revision, client_ref, wire_name,
                 lease_token, lease_td, tid, pid, _s2, _t2, _s3, _r2) = params
                pid = str(pid)
            p = db.pages.get(pid)
            if not p or p["tenant_id"] != tid or p["acked_at"] is not None:
                self._set([])
                return
            d = db.deliveries.get(pid)
            if slot == "primary":
                if d is not None and not (try_no == 2 and d["phase"] == "backup"):
                    self._set([])
                    return
            else:
                direct_appeal = (
                    p["subject_kind"] == "appeal_unanswered"
                    and d is None
                    and "p.subject_kind = %(appeal_kind)s" in q
                )
                if not direct_appeal and (
                        d is None or d["phase"] not in ("backup", "manual_required")
                        or d["roster_revision"] != revision):
                    self._set([])
                    return
            dup = any(
                a["page_id"] == pid and a["slot"] == slot and a["try_no"] == try_no
                for a in db.attempts.values()
            )
            if dup:
                self._set([])
                return
            aid = str(attempt_id)
            db.attempts[aid] = {
                "attempt_id": aid, "tenant_id": tid, "page_id": pid,
                "slot": slot, "try_no": try_no, "roster_revision": revision,
                "client_ref": str(client_ref), "wire": wire_name,
                "state": "submitting", "lease_token": str(lease_token),
                "lease_until": db.now + lease_td, "created_at": db.now,
                "observed_at": None, "provider_ref": None,
            }
            self._set([(aid,)])
            return

        # 4d. page_delivery._escalate_one page_meta query (#730) & _advance_implicated_locked meta query
        if "SELECT p.subject_kind, p.subject_id," in q and "FROM spine.pages p" in q:
            tid = params["t"]
            pid = str(params["page_id"])
            p = db.pages.get(pid)
            if p and p["tenant_id"] == tid:
                has_backup_try = any(
                    a["page_id"] == pid and a["slot"] == "backup"
                    for a in db.attempts.values()
                )
                max_rev = db.latest_roster_rev()
                br = db.roster_row(max_rev, "backup") if max_rev is not None else None
                appeal_only_contact_check = "AND p.subject_kind = %(appeal_kind)s AND p.contact_ref = r.seat_ref" in q
                contact_is_backup = (
                    br is not None
                    and p["contact_ref"] == br["seat_ref"]
                    and (not appeal_only_contact_check
                         or p["subject_kind"] == params.get("appeal_kind", "appeal_unanswered"))
                )
                contact_is_manual = (
                    "manual_contact" in params
                    and p["contact_ref"] == params["manual_contact"]
                )
                self._set([(
                    p["subject_kind"], p["subject_id"],
                    has_backup_try or contact_is_backup or contact_is_manual,
                )])
            else:
                self._set([])
            return

        if "SELECT p.subject_kind, p.subject_id FROM spine.pages p" in q:
            tid, pid = params[0], str(params[1])
            p = db.pages.get(pid)
            self._set([(p["subject_kind"], p["subject_id"])]
                      if (p and p["tenant_id"] == tid) else [])
            return

        # 5. spine.oncall_contacts
        if "FROM spine.oncall_contacts" in q:
            if params[0] == db.tenant_id and db.oncall_contact is not None:
                self._set([db.oncall_contact])
            else:
                self._set([])
            return

        # 6. spine.cards implicated_refs
        if "SELECT implicated_refs FROM spine.cards" in q:
            tid, cid = params[0], str(params[1])
            if tid == db.tenant_id and cid in db.cards:
                self._set([(db.cards[cid]["implicated_refs"],)])
            else:
                self._set([])
            return

        # 7. spine.oncall_roster queries
        if q.startswith("SELECT ") and "FROM spine.oncall_roster r" in q:
            tid = params["t"] if isinstance(params, dict) else params[0]
            if tid != db.tenant_id or not db.roster:
                self._set([])
                return
            max_rev = db.latest_roster_rev()
            if "SELECT r.revision, r.seat_ref, r.endpoint" in q and "slot = 'primary'" in q:
                row = db.roster_row(max_rev, "primary")
                self._set([(row["revision"], row["seat_ref"], row["endpoint"])] if row else [])
                return
            if "SELECT r.seat_ref, r.endpoint" in q and "r.revision = %s AND r.slot = 'backup'" in q:
                rev = params[1]
                row = db.roster_row(rev, "backup")
                self._set([(row["seat_ref"], row["endpoint"])] if row else [])
                return
            if "SELECT r.revision, r.seat_ref" in q and "slot = 'backup'" in q:
                row = db.roster_row(max_rev, "backup")
                if row and "spine.appeals ap" in q and isinstance(params, dict):
                    if not db.is_appeal_seat_eligible(row["seat_ref"], params.get("appeal")):
                        row = None
                self._set([(row["revision"], row["seat_ref"])] if row else [])
                return
            if "SELECT r.seat_ref" in q and "slot = 'backup'" in q:
                row = db.roster_row(max_rev, "backup")
                if row and isinstance(params, dict):
                    if "spine.appeals ap" in q:
                        if not db.is_appeal_seat_eligible(row["seat_ref"], params.get("appeal")):
                            row = None
                    pid_param = params.get("page_id")
                    if row and pid_param is not None:
                        pid_s = str(pid_param)
                        if "spine.page_deliveries d" in q:
                            d = db.deliveries.get(pid_s)
                            if d and d["phase"] in ("backup", "manual_required"):
                                row = None
                        if row and "spine.page_delivery_attempts a" in q:
                            if any(a["page_id"] == pid_s and a["slot"] == "backup"
                                   for a in db.attempts.values()):
                                row = None
                        if row and "spine.pages p" in q:
                            p = db.pages.get(pid_s)
                            if p:
                                if "p.contact_ref = r.seat_ref" in q and p["contact_ref"] == row["seat_ref"]:
                                    row = None
                                if row and "manual_contact" in params and p["contact_ref"] == params["manual_contact"]:
                                    row = None
                self._set([(row["seat_ref"],)] if row else [])
                return
            if "SELECT 1 FROM spine.oncall_roster" in q and "slot = 'backup'" in q:
                row = db.roster_row(max_rev, "backup")
                self._set([(1,)] if row else [])
                return
            if "SELECT r.revision FROM spine.oncall_roster" in q and "slot = 'backup'" in q:
                row = db.roster_row(max_rev, "backup")
                self._set([(row["revision"],)] if row else [])
                return
            if "SELECT r.slot, r.seat_ref" in q:
                rows = [r for r in db.roster if r["revision"] == max_rev]
                rows.sort(key=lambda r: 0 if r["slot"] == "primary" else 1)
                self._set([(r["slot"], r["seat_ref"]) for r in rows])
                return
            if "SELECT r.seat_ref FROM spine.oncall_roster r" in q and "r.revision = %s" in q:
                tid, rev, slot = params
                row = db.roster_row(rev, slot) if tid == db.tenant_id else None
                self._set([(row["seat_ref"],)] if row else [])
                return

        # 8. page_implicated_for_seat / console_api / oncall_roster page+card check
        if "SELECT 1 FROM spine.pages p LEFT JOIN spine.cards c" in q:
            tid, _tid2, pid = params[0], params[1], str(params[2])
            seat = params[3] if len(params) >= 4 else None
            p = db.pages.get(pid)
            if not (p and p["tenant_id"] == tid):
                self._set([])
                return
            cid = p["card_id"]
            refs = db.cards[cid]["implicated_refs"] if (cid and cid in db.cards) else None
            if seat is not None and refs is not None:
                if "btrim(" in q:
                    # Faithfully model SQL's 7-char btrim(E' \t\r\n\f\v\u00a0')
                    btrim_chars = " \t\r\n\f\v\u00a0"
                    norm_seat = seat.strip(btrim_chars).lower()
                    if norm_seat and any(
                        isinstance(r, str) and r.strip(btrim_chars).lower() == norm_seat
                        for r in (refs if not isinstance(refs, str) else (refs,))
                    ):
                        self._set([])
                        return
                elif paging.seat_is_implicated(seat, refs):
                    self._set([])
                    return
            self._set([(1,)])
            return

        if ("FROM spine.pages p LEFT JOIN spine.cards c" in q
                or "FROM spine.pages p JOIN spine.cards c" in q):
            if "p.page_id = %s" in q:
                pid = str(params[-1])
                tid = params[0]
                p = db.pages.get(pid)
                if p is None or p["tenant_id"] != tid:
                    self._set([])
                    return
                cid = p["card_id"]
                refs = db.cards[cid]["implicated_refs"] if (cid and cid in db.cards) else None
                if "SELECT c.implicated_refs" in q:
                    if "LEFT JOIN" in q:
                        self._set([(refs,)])
                    elif cid is None:
                        self._set([])
                    else:
                        self._set([(refs,)])
                else:
                    self._set([(cid, refs)])
                return

        # 9. Simple SELECT 1 / card_id / acked_by / lock FROM spine.pages
        if "SELECT 1 FROM spine.pages WHERE tenant_id = %s AND page_id = %s" in q:
            tid, pid = params[0], str(params[1])
            p = db.pages.get(pid)
            self._set([(1,)] if (p and p["tenant_id"] == tid) else [])
            return

        if "SELECT card_id FROM spine.pages WHERE tenant_id = %s AND page_id = %s" in q:
            tid, pid = params[0], str(params[1])
            p = db.pages.get(pid)
            self._set([(p["card_id"],)] if (p and p["tenant_id"] == tid) else [])
            return

        if "SELECT acked_by FROM spine.pages WHERE tenant_id = %s AND page_id = %s" in q:
            tid, pid = params[0], str(params[1])
            p = db.pages.get(pid)
            self._set([(p["acked_by"],)] if (p and p["tenant_id"] == tid) else [])
            return

        if "SELECT acked_at, stale_sealed_at FROM spine.pages" in q:
            tid, pid = params[0], str(params[1])
            p = db.pages.get(pid)
            self._set([(p["acked_at"], p["stale_sealed_at"])]
                      if (p and p["tenant_id"] == tid) else [])
            return

        # 10. page_addressed_to EXISTS query
        if "SELECT EXISTS (SELECT 1 FROM spine.pages p" in q and (
                "p.contact_ref = %s" in q or "p.contact_ref = %(seat)s" in q):
            if isinstance(params, dict):
                tid, pid, seat = params["t"], str(params["page_id"]), params["seat"]
            else:
                tid, pid, seat = params[0], str(params[1]), params[2]
            p = db.pages.get(pid)
            matched = False
            if p and p["tenant_id"] == tid:
                blocked_appeal = (
                    p["subject_kind"] == "appeal_unanswered"
                    and p["contact_ref"] != seat
                    and (seat in db.shield_seats
                         or seat in db.appeal_contested.get(str(p["subject_id"]), set()))
                )
                if p["contact_ref"] == seat:
                    matched = True
                if not blocked_appeal:
                    for a in db.attempts.values():
                        if a["page_id"] == pid:
                            rr = db.roster_row(a["roster_revision"], a["slot"])
                            if rr and rr["seat_ref"] == seat:
                                matched = True
                    d = db.deliveries.get(pid)
                    if d and d.get("roster_revision") and d.get("backup_slot"):
                        rr = db.roster_row(d["roster_revision"], d["backup_slot"])
                        if rr and rr["seat_ref"] == seat:
                            matched = True
                    if "spine.page_manual_fallbacks" in q:
                        mf = db.manual_fallbacks.get(pid)
                        if (mf and mf["tenant_id"] == tid
                                and mf["outcome"] == "reached"
                                and (mf["reached_ref"] == seat or mf["actor_ref"] == seat)):
                            matched = True
            self._set([(matched,)])
            return

        # 11. paging.py stale arm SELECT + UPDATE
        if "SELECT page_id, subject_kind, subject_id, card_id, ack_deadline FROM spine.pages" in q:
            tid = params[0]
            rows = [
                (p["page_id"], p["subject_kind"], p["subject_id"], p["card_id"], p["ack_deadline"])
                for p in db.pages.values()
                if p["tenant_id"] == tid and p["acked_at"] is None
                and p["stale_sealed_at"] is None and p["ack_deadline"] < db.now
            ]
            self._set(rows)
            return

        if "UPDATE spine.pages SET stale_sealed_at = now()" in q:
            tid, pid = params[0], str(params[1])
            p = db.pages.get(pid)
            if p and p["tenant_id"] == tid and p["stale_sealed_at"] is None:
                p["stale_sealed_at"] = db.now
                self._set([(pid,)])
            else:
                self._set([])
            return

        # 12. paging.py arms (escalation_tasks, restore_reach, record_requests, appeals, quarantine)
        if "FROM spine.restore_reach_tasks r JOIN spine.notices" in q:
            tid = params[0]
            paged_subjects = {
                p["subject_id"] for p in db.pages.values()
                if p["tenant_id"] == tid
                and p["subject_kind"] == "restore_reach_high_need"
            }
            rows = [
                (task_id, f["card_id"], f["notice_id"])
                for task_id, f in db.follow_ups.items()
                if f.get("high_need") and f.get("resolved_at") is None
                and task_id not in paged_subjects
            ]
            self._set(rows)
            return

        if "SELECT DISTINCT r.handle FROM spine.operator_roles r" in q:
            self._set([("shield-officer",)])
            return

        if "SELECT subject_id::text FROM spine.pages" in q:
            self._set([])
            return

        if "FROM spine.appeal_clocks k" in q:
            tid = params[1]
            paged_subjects = {
                p["subject_id"] for p in db.pages.values()
                if p["tenant_id"] == tid and p["subject_kind"] == params[0]
            }
            rows = [
                (aid, a["card_id"])
                for aid, a in db.appeals.items()
                if a.get("escalated") and a.get("state") != "answered"
                and aid not in paged_subjects
            ]
            self._set(rows)
            return

        if "SELECT 1 FROM spine.appeals WHERE tenant_id = %s" in q:
            aid = str(params[1])
            a = db.appeals.get(aid)
            self._set([(1,)] if (a and a.get("state") != "answered") else [])
            return

        if "FROM spine.record_requests" in q or "FROM spine.role_seats" in q:
            self._set([])
            return

        if "FROM spine.escalation_tasks t" in q:
            tid = params[0]
            paged_subjects = {
                p["subject_id"] for p in db.pages.values()
                if p["tenant_id"] == tid and p["subject_kind"] == "escalation_task"
            }
            rows = [
                (tid_k, t["card_id"], t["kind"])
                for tid_k, t in db.escalation_tasks.items()
                if t["resolved_at"] is None and tid_k not in paged_subjects
            ]
            self._set(rows)
            return

        if "FROM spine.staging_quarantine" in q and "SELECT quarantine_id, reason" in q:
            rows = [
                (qid, qr["reason"])
                for qid, qr in db.quarantines.items()
                if qr["paged_at"] is None and qr["reconciled_at"] is None
            ]
            self._set(rows)
            return

        if "UPDATE spine.staging_quarantine SET paged_at = now()" in q:
            qid = str(params[1])
            if qid in db.quarantines and db.quarantines[qid]["paged_at"] is None:
                db.quarantines[qid]["paged_at"] = db.now
            self._set([])
            return

        # 13. INSERT INTO spine.pages
        if "INSERT INTO spine.pages" in q:
            tid, skind, sid, cid, cref, chan, ack_mins = params
            for p in db.pages.values():
                if (p["tenant_id"] == tid and p["subject_kind"] == skind
                        and p["subject_id"] == str(sid)):
                    self._set([])
                    return
            pid = str(uuid.uuid4())
            deadline = db.now + timedelta(minutes=ack_mins)
            db.pages[pid] = {
                "page_id": pid, "tenant_id": tid, "subject_kind": skind,
                "subject_id": str(sid), "card_id": cid, "contact_ref": cref,
                "channel": chan, "sent_at": db.now, "ack_deadline": deadline,
                "acked_at": None, "acked_by": None, "stale_sealed_at": None,
            }
            self._set([(pid, deadline)])
            return

        # 14. UPDATE spine.pages SET acked_at = now(), acked_by = %s
        if "UPDATE spine.pages SET acked_at = now(), acked_by = %s" in q:
            actor, tid, pid = params[0], params[1], str(params[2])
            p = db.pages.get(pid)
            if p and p["tenant_id"] == tid and p["acked_at"] is None:
                p["acked_at"] = db.now
                p["acked_by"] = actor
                self._set([(p["subject_kind"], p["subject_id"], p["card_id"])])
            else:
                self._set([])
            return

        # 15. INSERT INTO spine.event_staging
        if "INSERT INTO spine.event_staging" in q:
            tid, cid, lit, payload = params
            db.staged.append({
                "tenant_id": tid, "card_id": cid, "literal": lit,
                "payload": json.loads(payload) if isinstance(payload, str) else payload,
            })
            self._set([])
            return

        # 16. page_delivery: stale seal read
        if "SELECT s.payload->>'cascade' FROM spine.event_staging s" in q:
            tid, pid = params[0], str(params[1])
            rows = [
                (s["payload"].get("cascade"),)
                for s in db.staged
                if s["tenant_id"] == tid and s["literal"] == "page.stale_escalated"
                and str(s["payload"].get("page_id")) == pid
            ]
            self._set(rows)
            return

        # 17. page_delivery: escalate_due SELECT
        if ("SELECT p.page_id FROM spine.pages p" in q
                and "p.stale_sealed_at IS NOT NULL" in q):
            tid = params[0]
            rows = [
                (p["page_id"],)
                for p in db.pages.values()
                if p["tenant_id"] == tid and p["acked_at"] is None
                and p["stale_sealed_at"] is not None
                and p["page_id"] not in db.deliveries
            ]
            self._set(rows)
            return

        # 18. page_delivery: implicated primary/backup escalation candidate reads
        if ("FROM spine.pages p" in q and "JOIN spine.cards c" in q
                and "c.implicated_refs IS NOT NULL" in q
                and "NOT EXISTS (SELECT 1 FROM spine.page_deliveries d" in q):
            tid = params[0]
            rows = [
                (p["page_id"], db.cards[p["card_id"]]["implicated_refs"])
                for p in db.pages.values()
                if p["tenant_id"] == tid and p["acked_at"] is None
                and p["page_id"] not in db.deliveries
                and p["card_id"] in db.cards
                and db.cards[p["card_id"]]["implicated_refs"]
            ]
            self._set(rows)
            return

        if ("FROM spine.page_deliveries d" in q and "JOIN spine.cards c" in q
                and "c.implicated_refs IS NOT NULL" in q
                and "d.phase = 'backup'" in q
                and "d.phase = 'manual_required'" not in q):
            tid = params[0]
            rows = []
            for pid, d in db.deliveries.items():
                p = db.pages.get(pid)
                if (p and p["tenant_id"] == tid and p["acked_at"] is None
                        and d["phase"] == "backup"
                        and p["card_id"] in db.cards
                        and db.cards[p["card_id"]]["implicated_refs"]):
                    rr = db.roster_row(d["roster_revision"], "backup")
                    if rr:
                        rows.append((pid, rr["seat_ref"], db.cards[p["card_id"]]["implicated_refs"]))
            self._set(rows)
            return

        # 19. page_delivery: INSERT INTO spine.page_deliveries
        if "INSERT INTO spine.page_deliveries" in q:
            if "'backup', 'backup'" in q:
                if "sealed_cascade, roster_revision, backup_slot, phase" in q and "SELECT p.tenant_id, p.page_id, 'backup'" in q:
                    rev, mins1, mins2, ver, tid, pid = params
                    cascade = "backup"
                else:
                    cascade, rev, mins1, mins2, ver, tid, pid = params
                pid = str(pid)
                p = db.pages.get(pid)
                if p and p["tenant_id"] == tid and p["acked_at"] is None and pid not in db.deliveries:
                    db.deliveries[pid] = {
                        "tenant_id": tid, "page_id": pid,
                        "sealed_cascade": cascade, "roster_revision": rev,
                        "backup_slot": "backup", "phase": "backup",
                        "escalated_at": db.now,
                        "backup_deadline": db.now + timedelta(minutes=mins1),
                        "manual_required_at": None,
                        "ack_minutes": mins2, "ack_policy_version": ver,
                    }
                    self._set([(pid,)])
                else:
                    self._set([])
                return
            else:
                is_upsert = "ON CONFLICT (tenant_id, page_id) DO UPDATE" in q
                if "VALUES (%s, %s, 'none_configured', 'manual_required'" in q:
                    tid, pid = params
                    cascade = "none_configured"
                elif "SELECT p.tenant_id, p.page_id, 'none_configured'" in q:
                    tid, pid = params[0], params[1]
                    cascade = "none_configured"
                else:
                    cascade, tid, pid = params
                pid = str(pid)
                p = db.pages.get(pid)
                if p and p["tenant_id"] == tid and p["acked_at"] is None:
                    if pid not in db.deliveries:
                        db.deliveries[pid] = {
                            "tenant_id": tid, "page_id": pid,
                            "sealed_cascade": cascade, "roster_revision": None,
                            "backup_slot": None, "phase": "manual_required",
                            "escalated_at": db.now, "backup_deadline": None,
                            "manual_required_at": db.now,
                            "ack_minutes": None, "ack_policy_version": None,
                        }
                        self._set([(pid,)])
                    elif is_upsert and db.deliveries[pid]["phase"] == "backup":
                        d = db.deliveries[pid]
                        d["phase"] = "manual_required"
                        d["manual_required_at"] = max(db.now, d["escalated_at"])
                        self._set([(pid,)])
                    else:
                        self._set([])
                else:
                    self._set([])
                return

        # 20. page_delivery: expire_backups & manual transition UPDATE
        if ("SELECT d.page_id FROM spine.page_deliveries d" in q
                and "d.backup_deadline <= clock_timestamp()" in q):
            tid = params[0]
            rows = [
                (pid,)
                for pid, d in db.deliveries.items()
                if d["tenant_id"] == tid and d["phase"] == "backup"
                and d["backup_deadline"] <= db.now
                and db.pages[pid]["acked_at"] is None
            ]
            self._set(rows)
            return

        if "UPDATE spine.page_deliveries" in q and "SET phase = 'manual_required'" in q:
            tid, pid = params[0], str(params[1])
            d = db.deliveries.get(pid)
            p = db.pages.get(pid)
            if d and p and d["tenant_id"] == tid and d["phase"] == "backup" and p["acked_at"] is None:
                if "backup_deadline <= clock_timestamp()" in q and d["backup_deadline"] > db.now:
                    self._set([])
                    return
                d["phase"] = "manual_required"
                d["manual_required_at"] = (
                    d["backup_deadline"] if "manual_required_at = d.backup_deadline" in q
                    or "manual_required_at = backup_deadline" in q
                    else max(db.now, d["escalated_at"])
                )
                self._set([(pid,)])
            else:
                self._set([])
            return

        # 21. page_delivery: deliver_due step 5 (expired leases)
        if "SELECT a.attempt_id FROM spine.page_delivery_attempts a" in q:
            tid = params[0]
            rows = [
                (aid,) for aid, a in db.attempts.items()
                if a["tenant_id"] == tid and a["state"] == "submitting"
                and a["lease_until"] < db.now
            ]
            self._set(rows)
            return

        # 22. page_delivery: deliver_due step 6 (unknown try 1 resends)
        if ("SELECT a.page_id, a.slot, a.roster_revision, a.attempt_id" in q
                and "a.try_no = 1" in q):
            tid = params["t"] if isinstance(params, dict) else params[0]
            rows = []
            for aid, a in db.attempts.items():
                if a["tenant_id"] != tid or a["try_no"] != 1 or a["state"] != "unknown":
                    continue
                p = db.pages[a["page_id"]]
                if p["acked_at"] is not None:
                    continue
                has_try2 = any(
                    b["page_id"] == a["page_id"] and b["slot"] == a["slot"] and b["try_no"] == 2
                    for b in db.attempts.values()
                )
                if has_try2:
                    continue
                d = db.deliveries.get(a["page_id"])
                if a["slot"] == "primary":
                    if d is not None and d["phase"] != "backup":
                        continue
                else:
                    if d is None or d["phase"] not in ("backup", "manual_required"):
                        continue
                rr = db.roster_row(a["roster_revision"], a["slot"])
                if not rr:
                    continue
                if "r.seat_ref" in q:
                    rows.append((a["page_id"], a["slot"], a["roster_revision"], aid, rr["endpoint"], rr["seat_ref"]))
                else:
                    rows.append((a["page_id"], a["slot"], a["roster_revision"], aid, rr["endpoint"]))
            self._set(rows)
            return

        # 23. page_delivery: backup first-try loop
        if ("FROM spine.page_deliveries d" in q and "r.slot = 'backup'" in q
                and "d.phase IN ('backup', 'manual_required')" in q):
            tid = params["t"] if isinstance(params, dict) else params[0]
            rows = []
            for pid, d in db.deliveries.items():
                if d["tenant_id"] != tid or d["phase"] not in ("backup", "manual_required"):
                    continue
                if d["roster_revision"] is None:
                    continue
                p = db.pages[pid]
                if p["acked_at"] is not None:
                    continue
                has_b1 = any(
                    a["page_id"] == pid and a["slot"] == "backup" and a["try_no"] == 1
                    for a in db.attempts.values()
                )
                if has_b1:
                    continue
                rr = db.roster_row(d["roster_revision"], "backup")
                if not rr:
                    continue
                if "r.seat_ref" in q:
                    rows.append((pid, d["roster_revision"], rr["endpoint"], rr["seat_ref"]))
                else:
                    rows.append((pid, d["roster_revision"], rr["endpoint"]))
            self._set(rows)
            return

        # 24. page_delivery: primary first-try loop
        if ("FROM spine.pages p" in q
                and "NOT EXISTS (SELECT 1 FROM spine.page_delivery_attempts a" in q):
            tid = params["t"] if isinstance(params, dict) else params[0]
            rows = []
            for pid, p in db.pages.items():
                if p["tenant_id"] != tid or p["acked_at"] is not None:
                    continue
                if pid in db.deliveries:
                    continue
                has_try1 = any(
                    a["page_id"] == pid and a["try_no"] == 1
                    for a in db.attempts.values()
                )
                if has_try1:
                    continue
                if "SELECT p.page_id, p.subject_kind, p.contact_ref" in q:
                    if p["subject_kind"] == "appeal_unanswered" and isinstance(params, dict):
                        p_elig = db.is_appeal_seat_eligible(
                            params.get("primary_seat"), p["subject_id"])
                        b_elig = (
                            "backup_seat" in params
                            and db.is_appeal_seat_eligible(
                                params.get("backup_seat"), p["subject_id"])
                        )
                    else:
                        p_elig, b_elig = True, False
                    rows.append((pid, p["subject_kind"], p["contact_ref"], p_elig, b_elig))
                else:
                    rows.append((pid,))
            self._set(rows)
            return

        # 25. page_delivery: INSERT INTO spine.page_delivery_attempts
        if "INSERT INTO spine.page_delivery_attempts" in q:
            (attempt_id, slot, try_no, revision, client_ref, wire_name,
             lease_token, lease_td, tid, pid, slot2, try_no2, slot3, rev2) = params
            pid = str(pid)
            p = db.pages.get(pid)
            if not p or p["tenant_id"] != tid or p["acked_at"] is not None:
                self._set([])
                return
            d = db.deliveries.get(pid)
            if slot == "primary":
                if d is not None and not (try_no == 2 and d["phase"] == "backup"):
                    self._set([])
                    return
            else:
                direct_appeal = (
                    p["subject_kind"] == "appeal_unanswered"
                    and d is None
                    and "p.subject_kind = %(appeal_kind)s" in q
                )
                if not direct_appeal and (
                        d is None or d["phase"] not in ("backup", "manual_required")
                        or d["roster_revision"] != revision):
                    self._set([])
                    return
            dup = any(
                a["page_id"] == pid and a["slot"] == slot and a["try_no"] == try_no
                for a in db.attempts.values()
            )
            if dup:
                self._set([])
                return
            aid = str(attempt_id)
            db.attempts[aid] = {
                "attempt_id": aid, "tenant_id": tid, "page_id": pid,
                "slot": slot, "try_no": try_no, "roster_revision": revision,
                "client_ref": str(client_ref), "wire": wire_name,
                "state": "submitting", "lease_token": str(lease_token),
                "lease_until": db.now + lease_td, "created_at": db.now,
                "observed_at": None, "provider_ref": None,
            }
            self._set([(aid,)])
            return

        # 26. page_delivery: _settle UPDATE + SELECT card_id, seat_ref
        if "UPDATE spine.page_delivery_attempts a SET state = %s" in q:
            outcome, pref, tid, aid = params[0], params[1], params[2], str(params[3])
            a = db.attempts.get(aid)
            if not a or a["tenant_id"] != tid or a["state"] != "submitting":
                self._set([])
                return
            if len(params) == 5 and a["lease_token"] != str(params[4]):
                self._set([])
                return
            a["state"] = outcome
            a["provider_ref"] = pref
            a["observed_at"] = db.now
            a["lease_token"] = None
            a["lease_until"] = None
            self._set([(a["page_id"], a["slot"], a["try_no"], a["wire"], a["roster_revision"])])
            return

        if "SELECT p.card_id, r.seat_ref FROM spine.pages p JOIN spine.oncall_roster r" in q:
            rev, slot, tid, _tid2, pid = params
            p = db.pages[str(pid)]
            rr = db.roster_row(rev, slot)
            self._set([(p["card_id"], rr["seat_ref"])])
            return

        # 27. record_manual_fallback SELECT + INSERT
        if "SELECT d.phase, p.acked_at IS NULL, p.card_id" in q:
            tid, _tid2, pid = params[0], params[1], str(params[2])
            d = db.deliveries.get(pid)
            p = db.pages.get(pid)
            if d and p and d["tenant_id"] == tid:
                overdue = bool(d["backup_deadline"] is not None and d["backup_deadline"] <= db.now)
                self._set([(d["phase"], p["acked_at"] is None, p["card_id"], overdue)])
            else:
                self._set([])
            return

        if "INSERT INTO spine.page_manual_fallbacks" in q:
            tid, pid, actor, outcome, reached = params
            pid = str(pid)
            if pid in db.manual_fallbacks:
                self._set([])
                return
            aid = str(uuid.uuid4())
            db.manual_fallbacks[pid] = {
                "action_id": aid, "tenant_id": tid, "page_id": pid,
                "actor_ref": actor, "outcome": outcome, "reached_ref": reached,
            }
            self._set([(aid,)])
            return

        # 28. GET /api/console/pages/manual-required
        if "SELECT d.page_id::text, p.subject_kind, d.escalated_at" in q:
            tid = params[0]
            seat = params[3] if "unnest(c.implicated_refs)" in q else None
            btrim_chars = " \t\r\n\f\v\u00a0"
            selects_refs = "c.implicated_refs" in q.split("FROM")[0]
            rows = []
            for pid, d in db.deliveries.items():
                p = db.pages.get(pid)
                if not p or p["tenant_id"] != tid or p["acked_at"] is not None:
                    continue
                if pid in db.manual_fallbacks:
                    continue
                due = d["phase"] == "manual_required" or (
                    d["phase"] == "backup" and d["backup_deadline"] is not None
                    and d["backup_deadline"] <= db.now
                )
                if not due:
                    continue
                manual_at = d["manual_required_at"] or d["backup_deadline"]
                cid = p["card_id"]
                refs = db.cards[cid]["implicated_refs"] if (cid and cid in db.cards) else None
                if seat is not None and refs is not None:
                    if "btrim(" in q:
                        norm_seat = seat.strip(btrim_chars).lower()
                        if norm_seat and any(
                            isinstance(r, str) and r.strip(btrim_chars).lower() == norm_seat
                            for r in (refs if not isinstance(refs, str) else (refs,))
                        ):
                            continue
                    elif paging.seat_is_implicated(seat, refs):
                        continue
                row = (pid, p["subject_kind"], d["escalated_at"],
                       manual_at, d["sealed_cascade"])
                rows.append(row + (refs,) if selects_refs else row)
            self._set(rows)
            return

        # 29. dispatch_read.py queries
        if "SELECT p.page_id, p.subject_kind, p.subject_id, p.card_id, p.contact_ref" in q:
            tid = params["t"]
            rows = []
            for pid, p in db.pages.items():
                if p["tenant_id"] != tid or p["acked_at"] is not None:
                    continue
                d = db.deliveries.get(pid)
                manual_at = None
                if d and pid not in db.manual_fallbacks:
                    if d["phase"] == "manual_required":
                        manual_at = d["manual_required_at"]
                    elif d["phase"] == "backup" and d["backup_deadline"] <= db.now:
                        manual_at = d["backup_deadline"]
                cid = p["card_id"]
                refs = db.cards[cid]["implicated_refs"] if (cid and cid in db.cards) else None
                base_row = (
                    pid, p["subject_kind"], p["subject_id"], cid,
                    p["contact_ref"], p["channel"], p["sent_at"],
                    p["ack_deadline"], p["stale_sealed_at"], manual_at,
                )
                rows.append(base_row + (refs,) if "c.implicated_refs" in q else base_row)
            self._set(rows)
            return

        if "SELECT a.page_id, a.slot, a.try_no, a.state, r.seat_ref" in q:
            page_ids = {str(x) for x in params["pages"]}
            rows = []
            for a in db.attempts.values():
                if a["page_id"] in page_ids:
                    rr = db.roster_row(a["roster_revision"], a["slot"])
                    rows.append((
                        a["page_id"], a["slot"], a["try_no"], a["state"],
                        rr["seat_ref"] if rr else "", a["created_at"], a["observed_at"],
                    ))
            self._set(rows)
            return

        if "FROM spine.assignment_states a" in q:
            rows = []
            for aid, a in db.assignments.items():
                cid = a["card_id"]
                refs = db.cards[cid]["implicated_refs"] if (cid and cid in db.cards) else None
                base_row = (aid, cid, a["assignee_ref"], a["assigned_at"], a["ack_deadline"])
                rows.append(base_row + (refs,) if "c.implicated_refs" in q else base_row)
            self._set(rows)
            return

        if "FROM spine.restore_reach_tasks t" in q:
            rows = []
            for tid_k, f in db.follow_ups.items():
                cid = f["card_id"]
                refs = db.cards[cid]["implicated_refs"] if (cid and cid in db.cards) else None
                base_row = (
                    tid_k, f["notice_id"], cid, f.get("holding_id"),
                    f.get("held_by"), f.get("held_since"), f.get("ack_due"),
                )
                rows.append(base_row + (refs,) if "c.implicated_refs" in q else base_row)
            self._set(rows)
            return

        raise AssertionError(f"Unhandled SQL in fake cursor: {q!r} params={params!r}")


class TestW63ImplicatedSeatMatching(unittest.TestCase):
    """Canonical W6-3 handle matching: exact, case-skewed, whitespace-padded."""

    def test_exact_case_and_padded_matching(self):
        self.assertTrue(paging.seat_is_implicated("oncall-alpha", ["oncall-alpha"]))
        self.assertTrue(paging.seat_is_implicated("oncall-alpha", ["ONCALL-ALPHA"]))
        self.assertTrue(paging.seat_is_implicated("ONCALL-ALPHA", ["  oncall-alpha \t"]))
        self.assertTrue(paging.seat_is_implicated("  OnCall-Alpha ", ["oncall-alpha"]))

    def test_scalar_str_and_non_str_elements_handled_safely_p1_1(self):
        """P1-1: scalar `str` must NOT iterate character-by-character and fail
        open; `bytes` and non-`str` elements must never raise `AttributeError`."""
        self.assertTrue(paging.seat_is_implicated("oncall-alpha", "oncall-alpha"))
        self.assertTrue(paging.seat_is_implicated("oncall-alpha", "  ONCALL-ALPHA "))
        self.assertFalse(paging.seat_is_implicated("oncall-alpha", "oncall-beta"))
        self.assertFalse(paging.seat_is_implicated("oncall-alpha", b"oncall-alpha"))
        self.assertFalse(paging.seat_is_implicated("oncall-alpha", bytearray(b"oncall-alpha")))
        self.assertTrue(paging.seat_is_implicated("oncall-alpha", [123, None, b"x", "oncall-alpha"]))
        self.assertFalse(paging.seat_is_implicated("oncall-alpha", [123, None, b"oncall-alpha"]))
        self.assertFalse(paging.seat_is_implicated(123, ["123"]))
        self.assertFalse(paging.seat_is_implicated(b"oncall-alpha", ["oncall-alpha"]))

    def test_negative_controls_non_implicated_or_empty(self):
        self.assertFalse(paging.seat_is_implicated("oncall-beta", ["oncall-alpha"]))
        self.assertFalse(paging.seat_is_implicated("oncall-alpha", None))
        self.assertFalse(paging.seat_is_implicated("oncall-alpha", []))
        self.assertFalse(paging.seat_is_implicated("   ", ["   "]))
        self.assertFalse(paging.seat_is_implicated(None, ["oncall-alpha"]))


class TestPagingSelectionW63(unittest.TestCase):
    """`paging.sweep_pages` / `_page` must NEVER page an implicated seat."""

    def test_primary_implicated_advances_to_non_implicated_backup(self):
        for variant in (SEAT_PRIMARY, SEAT_PRIMARY.upper(), f"  {SEAT_PRIMARY.title()}  "):
            with self.subTest(implicated_variant=variant):
                db = _FakeDb()
                db.set_roster(revision=1, primary=(SEAT_PRIMARY, EP_PRIMARY),
                              backup=(SEAT_BACKUP, EP_BACKUP))
                card = db.add_card(implicated_refs=[variant])
                task = db.add_task(card)

                out = paging.sweep_pages(db.conn(), tenant_id=TENANT,
                                         window_at=AFTER_HOURS, now=FIXED_NOW)
                self.assertEqual(out["pages_sent"], 1, out)
                self.assertEqual(len(db.pages), 1)
                page = next(iter(db.pages.values()))
                self.assertEqual(page["contact_ref"], SEAT_BACKUP)
                self.assertEqual(page["subject_id"], task)
                sent = [s for s in db.staged if s["literal"] == "page.sent"]
                self.assertEqual(len(sent), 1)
                self.assertEqual(sent[0]["payload"]["contact"], SEAT_BACKUP)
                # M04: card_implicated_refs in _page acquires FOR SHARE before INSERT
                card_locks = [
                    i for i, q in enumerate(db.queries)
                    if "SELECT implicated_refs FROM spine.cards" in q
                    and "FOR SHARE" in q
                ]
                page_inserts = [
                    i for i, q in enumerate(db.queries)
                    if "INSERT INTO spine.pages" in q
                ]
                self.assertTrue(card_locks, "expected FOR SHARE lock on spine.cards in _page")
                self.assertLess(card_locks[0], page_inserts[0])

    def test_all_oncall_seats_implicated_surfaces_manual_required_without_implicated_contact_p0_3(self):
        """P0-3: when every configured on-call seat is implicated, never drop
        the breach silently and never name/dial an implicated seat — record
        under MANUAL_REQUIRED_CONTACT with phase='manual_required'."""
        db = _FakeDb()
        db.set_roster(revision=1, primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        card = db.add_card(implicated_refs=[f" {SEAT_PRIMARY.upper()} ", SEAT_BACKUP])
        task = db.add_task(card)

        out = paging.sweep_pages(db.conn(), tenant_id=TENANT,
                                 window_at=AFTER_HOURS, now=FIXED_NOW)
        self.assertEqual(out["pages_sent"], 1, out)
        self.assertEqual(out.get("manual_required_pages"), 1, out)
        self.assertEqual(len(db.pages), 1)
        page = next(iter(db.pages.values()))
        pid = page["page_id"]
        self.assertEqual(page["subject_id"], task)
        self.assertEqual(page["contact_ref"], paging.MANUAL_REQUIRED_CONTACT)
        self.assertNotIn(page["contact_ref"], (SEAT_PRIMARY, SEAT_BACKUP))
        self.assertEqual(db.deliveries[pid]["phase"], "manual_required")
        self.assertEqual(db.deliveries[pid]["sealed_cascade"], "none_configured")
        self.assertIsNone(db.deliveries[pid]["roster_revision"])
        sent = [s for s in db.staged if s["literal"] == "page.sent"]
        self.assertEqual(len(sent), 1)
        self.assertEqual(sent[0]["payload"]["contact"], paging.MANUAL_REQUIRED_CONTACT)

        # Delivery organ dials ZERO phones for this exhausted-roster page
        wire = _FakeWire()
        d_out = page_delivery.beat(db.conn(), tenant_id=TENANT, wire=wire)
        self.assertEqual(d_out["sent"], 0, d_out)
        self.assertEqual(wire.sent, [])
        self.assertEqual(wire.opened, [])

    def test_primary_implicated_no_backup_surfaces_manual_required_p0_3(self):
        db = _FakeDb()
        db.set_roster(revision=1, primary=(SEAT_PRIMARY, EP_PRIMARY), backup=None)
        card = db.add_card(implicated_refs=[SEAT_PRIMARY])
        db.add_task(card)

        out = paging.sweep_pages(db.conn(), tenant_id=TENANT,
                                 window_at=AFTER_HOURS, now=FIXED_NOW)
        self.assertEqual(out["pages_sent"], 1, out)
        self.assertEqual(out.get("manual_required_pages"), 1, out)
        page = next(iter(db.pages.values()))
        self.assertEqual(page["contact_ref"], paging.MANUAL_REQUIRED_CONTACT)
        self.assertEqual(db.deliveries[page["page_id"]]["phase"], "manual_required")

    def test_high_need_and_appeal_arms_skip_implicated_and_surface_manual_required_p0_3(self):
        """P0-3: high-need restore-reach and unanswered-appeal arms must also
        skip implicated primaries (to backup) and surface exhausted rosters
        directly to manual_required without silent drops."""
        db = _FakeDb()
        db.set_roster(revision=1, primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        # High-need card where ALL seats are implicated -> direct manual_required
        card_hn = db.add_card(implicated_refs=[SEAT_PRIMARY, SEAT_BACKUP])
        hn_tid = str(uuid.uuid4())
        db.follow_ups[hn_tid] = {
            "card_id": card_hn, "notice_id": str(uuid.uuid4()),
            "high_need": True, "resolved_at": None,
        }
        # Appeal card where only primary is implicated -> advances to backup
        card_ap = db.add_card(implicated_refs=[f" {SEAT_PRIMARY.upper()} "])
        ap_id = str(uuid.uuid4())
        db.appeals[ap_id] = {"card_id": card_ap, "state": "open", "escalated": True}
        # Appeal card where ALL seats are implicated -> direct manual_required
        card_ap_ex = db.add_card(implicated_refs=[SEAT_PRIMARY, SEAT_BACKUP])
        ap_ex_id = str(uuid.uuid4())
        db.appeals[ap_ex_id] = {"card_id": card_ap_ex, "state": "open", "escalated": True}

        out = paging.sweep_pages(db.conn(), tenant_id=TENANT,
                                 window_at=AFTER_HOURS, now=FIXED_NOW)
        self.assertEqual(out["high_need_pages"], 1, out)
        self.assertEqual(out["pages_sent"], 2, out)
        self.assertEqual(out.get("manual_required_pages"), 2, out)

        by_subject = {p["subject_id"]: p for p in db.pages.values()}
        self.assertEqual(by_subject[hn_tid]["contact_ref"], paging.MANUAL_REQUIRED_CONTACT)
        self.assertEqual(db.deliveries[by_subject[hn_tid]["page_id"]]["phase"], "manual_required")
        self.assertEqual(by_subject[ap_id]["contact_ref"], SEAT_BACKUP)
        self.assertEqual(by_subject[ap_ex_id]["contact_ref"], paging.MANUAL_REQUIRED_CONTACT)
        self.assertEqual(db.deliveries[by_subject[ap_ex_id]["page_id"]]["phase"], "manual_required")

        # Emergency handoff: 0127 trigger binds contact_ref to oncall_contacts,
        # so _page refuses (returns 0) rather than naming an implicated seat.
        eh_card = db.add_card(implicated_refs=[SEAT_PRIMARY])
        eh_sent = paging._page(
            db.conn(), tenant_id=TENANT, subject_kind="emergency_handoff",
            subject_id=str(uuid.uuid4()), card_id=eh_card,
            contact_ref=SEAT_PRIMARY, channel="seam", ack_minutes=30, extra={})
        self.assertEqual(eh_sent, 0)

    def test_appeal_page_recipient_skips_implicated_seats(self):
        """#1889 + #1980: `_appeal_page_recipient` skips any seat implicated
        on the appeal's card (case-skewed/padded), choosing the next eligible
        non-implicated candidate, and returns None when every candidate and
        fallback are implicated so `_page` routes to `MANUAL_REQUIRED_CONTACT`."""
        db = _FakeDb()
        db.set_roster(revision=1, primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        ap_id = str(uuid.uuid4())
        with db.conn().cursor() as cur:
            # Primary implicated -> skips primary, selects backup
            chosen = paging._appeal_page_recipient(
                cur, tenant_id=TENANT, appeal_id=ap_id,
                fallback=SEAT_PRIMARY,
                implicated_refs=[f"  {SEAT_PRIMARY.upper()}  "])
            self.assertEqual(chosen, SEAT_BACKUP)
            # Both primary and backup implicated -> returns None (not implicated fallback)
            exhausted = paging._appeal_page_recipient(
                cur, tenant_id=TENANT, appeal_id=ap_id,
                fallback=SEAT_PRIMARY,
                implicated_refs=[SEAT_PRIMARY, SEAT_BACKUP])
            self.assertIsNone(exhausted)
            # Neither implicated -> chooses primary as before (#730)
            normal = paging._appeal_page_recipient(
                cur, tenant_id=TENANT, appeal_id=ap_id,
                fallback=SEAT_PRIMARY,
                implicated_refs=[SEAT_UNRELATED])
            self.assertEqual(normal, SEAT_PRIMARY)

    def test_card_implicated_refs_for_share_flag_m04(self):
        """M04: `card_implicated_refs` must emit `FOR SHARE` iff `lock_share=True`."""
        db = _FakeDb()
        card = db.add_card(implicated_refs=[SEAT_PRIMARY])
        with db.conn().cursor() as cur:
            self.assertEqual(
                paging.card_implicated_refs(cur, tenant_id=TENANT, card_id=card, lock_share=False),
                (SEAT_PRIMARY,))
            self.assertEqual(
                paging.card_implicated_refs(cur, tenant_id=TENANT, card_id=card, lock_share=True),
                (SEAT_PRIMARY,))
        self.assertNotIn("FOR SHARE", db.queries[0])
        self.assertIn("FOR SHARE", db.queries[1])

    def test_stale_cascade_omits_implicated_backup(self):
        db = _FakeDb()
        db.set_roster(revision=1, primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        card = db.add_card(implicated_refs=[f"  {SEAT_BACKUP.upper()}  "])
        pid = db.add_page(card_id=card, contact_ref=SEAT_PRIMARY,
                          ack_deadline=FIXED_NOW - timedelta(minutes=5))

        out = paging.sweep_pages(db.conn(), tenant_id=TENANT,
                                 window_at=AFTER_HOURS, now=FIXED_NOW)
        self.assertEqual(out["stale_pages"], 1, out)
        stale = [s for s in db.staged if s["literal"] == "page.stale_escalated"]
        self.assertEqual(len(stale), 1)
        self.assertEqual(stale[0]["payload"]["page_id"], pid)
        self.assertEqual(stale[0]["payload"]["cascade"], "none_configured")

    def test_negative_controls_non_implicated_cards_page_primary_normally(self):
        db = _FakeDb()
        db.set_roster(revision=1, primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        card_plain = db.add_card(implicated_refs=None)
        card_other = db.add_card(implicated_refs=[SEAT_UNRELATED])
        db.add_task(card_plain)
        db.add_task(card_other)

        out = paging.sweep_pages(db.conn(), tenant_id=TENANT,
                                 window_at=AFTER_HOURS, now=FIXED_NOW)
        self.assertEqual(out["pages_sent"], 2, out)
        self.assertNotIn("manual_required_pages", out)
        self.assertEqual([p["contact_ref"] for p in db.pages.values()],
                         [SEAT_PRIMARY, SEAT_PRIMARY])


class TestPageDeliveryDefenseInDepthW63(unittest.TestCase):
    """`page_delivery.py` refuses to SMS-text any implicated seat and escalates cleanly."""

    def test_preexisting_page_for_implicated_primary_skips_sms_and_escalates_to_backup(self):
        db = _FakeDb()
        db.set_roster(revision=1, primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        card = db.add_card(implicated_refs=[f" {SEAT_PRIMARY.upper()} "])
        # Page row queued BEFORE implicated_refs was recorded!
        pid = db.add_page(card_id=card, contact_ref=SEAT_PRIMARY)

        wire = _FakeWire()
        out = page_delivery.beat(db.conn(), tenant_id=TENANT, wire=wire)

        self.assertEqual(out["escalated"], 1, out)
        self.assertEqual(out["sent"], 1, out)
        self.assertEqual(out["accepted"], 1, out)
        self.assertEqual(out["manual"], 0, out)
        self.assertEqual([ep for ep, _b, _c in wire.sent], [EP_BACKUP])
        self.assertNotIn(EP_PRIMARY, [ep for ep, _b, _c in wire.opened])
        self.assertEqual(db.deliveries[pid]["phase"], "backup")
        self.assertEqual([a["slot"] for a in db.attempts.values()], ["backup"])

    def test_preexisting_page_when_both_primary_and_backup_implicated_moves_to_manual_required(self):
        db = _FakeDb()
        db.set_roster(revision=1, primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        card = db.add_card(implicated_refs=[SEAT_PRIMARY, f"  {SEAT_BACKUP.upper()} "])
        pid = db.add_page(card_id=card, contact_ref=SEAT_PRIMARY)

        wire = _FakeWire()
        out = page_delivery.beat(db.conn(), tenant_id=TENANT, wire=wire)

        self.assertEqual(out["manual"], 1, out)
        self.assertEqual(out["sent"], 0, out)
        self.assertEqual(wire.sent, [])
        self.assertEqual(wire.opened, [])
        self.assertEqual(db.attempts, {})
        self.assertEqual(db.deliveries[pid]["phase"], "manual_required")
        self.assertIsNone(db.deliveries[pid]["roster_revision"])

    def test_race_implication_during_attempt_open_aborts_send_without_tripping_judgment(self):
        """Even if `implicated_refs` commits AFTER pre-open check and BEFORE
        `_attempt_open` locks the card/page, `_attempt_open` refuses to insert
        an attempt row or call `send()`, does not trip `Judgment`, and advances
        the page cleanly."""
        db = _FakeDb()
        db.set_roster(revision=1, primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        card = db.add_card(implicated_refs=None)
        pid = db.add_page(card_id=card, contact_ref=SEAT_PRIMARY)

        def _commit_implication_mid_open(_ep, _body, _cref):
            # Simulates a concurrent route_card committing implicated_refs
            # right after the wire opened and before the intent transaction.
            db.cards[card]["implicated_refs"] = [SEAT_PRIMARY]

        wire = _FakeWire(on_open=_commit_implication_mid_open)
        ticks = iter([0.0, 1.0, 1.0, 1.0])
        judgment = page_delivery.Judgment(clock=lambda: next(ticks, 1.0))

        out = page_delivery.deliver_due(
            db.conn(), tenant_id=TENANT, wire=wire, judgment=judgment)

        self.assertEqual(wire.sent, [], "MUST NOT send SMS to implicated seat after race")
        self.assertEqual(db.attempts, {}, "MUST NOT insert attempt row for implicated seat")
        self.assertFalse(judgment.found, "W6-3 refusal must NOT trip provider outage Judgment")
        self.assertEqual(db.deliveries[pid]["phase"], "backup")
        self.assertEqual(out["escalated"], 1, out)

    def test_backup_implicated_mid_backup_phase_moves_to_manual_without_sms(self):
        db = _FakeDb()
        db.set_roster(revision=1, primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        card = db.add_card(implicated_refs=[SEAT_BACKUP])
        pid = db.add_page(card_id=card, contact_ref=SEAT_PRIMARY,
                          stale_sealed_at=FIXED_NOW - timedelta(minutes=2))
        # Page already escalated to backup BEFORE backup was implicated.
        db.deliveries[pid] = {
            "tenant_id": TENANT, "page_id": pid, "sealed_cascade": "backup",
            "roster_revision": 1, "backup_slot": "backup", "phase": "backup",
            "escalated_at": FIXED_NOW - timedelta(minutes=2),
            "backup_deadline": FIXED_NOW + timedelta(minutes=28),
            "manual_required_at": None, "ack_minutes": 30, "ack_policy_version": 1,
        }

        wire = _FakeWire()
        out = page_delivery.beat(db.conn(), tenant_id=TENANT, wire=wire)

        self.assertEqual(out["manual"], 1, out)
        self.assertEqual(out["sent"], 0, out)
        self.assertEqual(wire.sent, [])
        self.assertEqual(db.deliveries[pid]["phase"], "manual_required")

    def test_unknown_retry_never_redials_newly_implicated_seat(self):
        db = _FakeDb()
        db.set_roster(revision=1, primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        card = db.add_card(implicated_refs=[SEAT_PRIMARY])
        pid = db.add_page(card_id=card, contact_ref=SEAT_PRIMARY)
        aid = str(uuid.uuid4())
        # Try 1 landed unknown BEFORE card was implicated.
        db.attempts[aid] = {
            "attempt_id": aid, "tenant_id": TENANT, "page_id": pid,
            "slot": "primary", "try_no": 1, "roster_revision": 1,
            "client_ref": aid, "wire": "fake_w63", "state": "unknown",
            "lease_token": None, "lease_until": None,
            "created_at": FIXED_NOW - timedelta(minutes=5),
            "observed_at": FIXED_NOW - timedelta(minutes=4),
            "provider_ref": None,
        }

        wire = _FakeWire()
        out = page_delivery.beat(db.conn(), tenant_id=TENANT, wire=wire)

        self.assertEqual([ep for ep, _b, _c in wire.sent], [EP_BACKUP])
        self.assertEqual(out["escalated"], 1, out)
        self.assertEqual(out["accepted"], 1, out)

    def test_escalate_one_skips_implicated_backup_even_when_stale_seal_said_backup(self):
        db = _FakeDb()
        db.set_roster(revision=1, primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        card = db.add_card(implicated_refs=[SEAT_BACKUP])
        pid = db.add_page(card_id=card, contact_ref=SEAT_PRIMARY,
                          stale_sealed_at=FIXED_NOW - timedelta(minutes=1))
        db.staged.append({
            "tenant_id": TENANT, "card_id": card,
            "literal": "page.stale_escalated",
            "payload": {"page_id": pid, "cascade": "backup"},
        })

        out = page_delivery.escalate_due(db.conn(), tenant_id=TENANT)
        self.assertEqual(out["manual"], 1, out)
        self.assertEqual(out["escalated"], 0, out)
        self.assertEqual(db.deliveries[pid]["phase"], "manual_required")
        self.assertIsNone(db.deliveries[pid]["roster_revision"])
        # M04: _escalate_one locks spine.cards FOR SHARE before spine.pages FOR UPDATE
        card_locks = [
            i for i, q in enumerate(db.queries)
            if "SELECT implicated_refs FROM spine.cards" in q and "FOR SHARE" in q
        ]
        page_locks = [
            i for i, q in enumerate(db.queries)
            if "SELECT acked_at, stale_sealed_at FROM spine.pages" in q
            and "FOR UPDATE" in q
        ]
        self.assertTrue(card_locks and page_locks)
        self.assertLess(card_locks[0], page_locks[0])

    def test_escalate_due_and_beat_without_wire_advance_implicated_backup_m15(self):
        """M15: `escalate_due()` and `beat(wire=None)` must advance an
        implicated `backup`-phase delivery to `manual_required` even with no
        SMS wire configured."""
        for mode in ("escalate_due", "beat_wire_none"):
            with self.subTest(mode=mode):
                db = _FakeDb()
                db.set_roster(revision=1, primary=(SEAT_PRIMARY, EP_PRIMARY),
                              backup=(SEAT_BACKUP, EP_BACKUP))
                card = db.add_card(implicated_refs=[f" {SEAT_BACKUP.upper()} "])
                pid = db.add_page(card_id=card, contact_ref=SEAT_PRIMARY,
                                  stale_sealed_at=FIXED_NOW - timedelta(minutes=2))
                db.deliveries[pid] = {
                    "tenant_id": TENANT, "page_id": pid,
                    "sealed_cascade": "backup", "roster_revision": 1,
                    "backup_slot": "backup", "phase": "backup",
                    "escalated_at": FIXED_NOW - timedelta(minutes=2),
                    "backup_deadline": FIXED_NOW + timedelta(minutes=28),
                    "manual_required_at": None, "ack_minutes": 30,
                    "ack_policy_version": 1,
                }
                if mode == "escalate_due":
                    out = page_delivery.escalate_due(db.conn(), tenant_id=TENANT)
                else:
                    out = page_delivery.beat(db.conn(), tenant_id=TENANT, wire=None)
                self.assertEqual(out["manual"], 1, out)
                self.assertEqual(db.deliveries[pid]["phase"], "manual_required")
                self.assertIsNotNone(db.deliveries[pid]["manual_required_at"])

    def test_direct_deliver_due_on_unescalated_implicated_primary_m18(self):
        """M18: calling `deliver_due()` directly (bypassing `beat()`) on an
        unescalated implicated primary escalates to backup and dials ONLY
        backup on the same pass."""
        db = _FakeDb()
        db.set_roster(revision=1, primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        card = db.add_card(implicated_refs=[SEAT_PRIMARY])
        pid = db.add_page(card_id=card, contact_ref=SEAT_PRIMARY)

        wire = _FakeWire()
        out = page_delivery.deliver_due(db.conn(), tenant_id=TENANT, wire=wire)
        self.assertEqual(out["escalated"], 1, out)
        self.assertEqual(out["sent"], 1, out)
        self.assertEqual(out["accepted"], 1, out)
        self.assertEqual([ep for ep, _b, _c in wire.sent], [EP_BACKUP])
        self.assertNotIn(EP_PRIMARY, [ep for ep, _b, _c in wire.opened])
        self.assertEqual(db.deliveries[pid]["phase"], "backup")

    def test_negative_control_non_implicated_primary_delivers_normally(self):
        db = _FakeDb()
        db.set_roster(revision=1, primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        card = db.add_card(implicated_refs=[SEAT_UNRELATED])
        db.add_page(card_id=card, contact_ref=SEAT_PRIMARY)

        wire = _FakeWire()
        out = page_delivery.beat(db.conn(), tenant_id=TENANT, wire=wire)
        self.assertEqual(out["sent"], 1, out)
        self.assertEqual(out["accepted"], 1, out)
        self.assertEqual([ep for ep, _b, _c in wire.sent], [EP_PRIMARY])


class TestPageAckAndConsoleRoutesW63(unittest.TestCase):
    """Flat 404 (no 403/409 oracle, no state mutation) on acknowledge,
    manual-fallback, manual-required, and dispatch reads."""

    def _client_as(self, db: _FakeDb, handle: str):
        op = WitnessedOperator(
            operator_id=str(uuid.uuid4()),
            handle=handle,
            display_name=f"Seat {handle}",
            tenant_id=TENANT,
            campus="fictional-w63",
        )
        app.dependency_overrides[require_operator] = lambda: op
        self.addCleanup(app.dependency_overrides.clear)
        env = mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT})
        c1 = mock.patch("packages.spine.api.console_api._conn",
                        side_effect=lambda: db.conn())
        c2 = mock.patch("packages.spine.api.oncall_roster._conn",
                        side_effect=lambda: db.conn())
        client = TestClient(app)
        self.addCleanup(client.close)
        return env, c1, c2, client

    def test_store_acknowledge_and_addressed_refuse_implicated_seat(self):
        db = _FakeDb()
        card = db.add_card(implicated_refs=[f"  {SEAT_PRIMARY.upper()} "])
        pid = db.add_page(card_id=card, contact_ref=SEAT_PRIMARY)

        self.assertFalse(paging.page_addressed_to(
            db.conn(), tenant_id=TENANT, page_id=pid, seat=SEAT_PRIMARY))

        with self.assertRaises(paging.PageImplicatedRefused):
            paging.acknowledge_page(
                db.conn(), tenant_id=TENANT, page_id=pid, actor_ref=SEAT_PRIMARY)
        self.assertIsNone(db.pages[pid]["acked_at"])
        self.assertIsNone(db.pages[pid]["acked_by"])
        self.assertEqual(db.staged, [])
        # M04: acknowledge_page locks spine.cards FOR SHARE before UPDATE spine.pages
        self.assertTrue(
            any("SELECT implicated_refs FROM spine.cards" in q and "FOR SHARE" in q
                for q in db.queries),
            "acknowledge_page must lock spine.cards FOR SHARE")

    def test_http_acknowledge_returns_flat_404_across_every_page_state_no_oracle(self):
        db = _FakeDb()
        db.set_roster(revision=1, primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        card = db.add_card(implicated_refs=[f" {SEAT_PRIMARY.upper()} "])

        p_addressed = db.add_page(card_id=card, contact_ref=SEAT_PRIMARY)
        p_other_seat = db.add_page(card_id=card, contact_ref=SEAT_BACKUP)
        p_already_acked = db.add_page(
            card_id=card, contact_ref=SEAT_PRIMARY,
            acked_at=FIXED_NOW - timedelta(minutes=1), acked_by=SEAT_BACKUP)
        p_expired = db.add_page(
            card_id=card, contact_ref=SEAT_BACKUP,
            ack_deadline=FIXED_NOW - timedelta(minutes=5),
            stale_sealed_at=FIXED_NOW - timedelta(minutes=2))
        p_missing = str(uuid.uuid4())

        env, c1, c2, client = self._client_as(db, SEAT_PRIMARY)
        with env, c1, c2:
            responses = {}
            for label, pid in (
                ("addressed_pending", p_addressed),
                ("other_seat_pending", p_other_seat),
                ("already_acked", p_already_acked),
                ("expired_stale", p_expired),
                ("missing_uuid", p_missing),
            ):
                r = client.post(f"/api/console/pages/{pid}/acknowledge", json={})
                responses[label] = (r.status_code, r.json())

        expected = (404, {"detail": _FLAT_MISS_PAGE})
        for label, got in responses.items():
            with self.subTest(case=label):
                self.assertEqual(got, expected,
                                 f"{label} leaked oracle status/body: {got}")

        # Zero mutations across all pages and event_staging
        self.assertIsNone(db.pages[p_addressed]["acked_at"])
        self.assertIsNone(db.pages[p_other_seat]["acked_at"])
        self.assertEqual(db.pages[p_already_acked]["acked_by"], SEAT_BACKUP)
        self.assertEqual(db.staged, [])

    def test_http_acknowledge_race_in_store_still_maps_to_flat_404(self):
        db = _FakeDb()
        card = db.add_card(implicated_refs=None)
        pid = db.add_page(card_id=card, contact_ref=SEAT_PRIMARY)

        env, c1, c2, client = self._client_as(db, SEAT_PRIMARY)
        with env, c1, c2, mock.patch(
            "packages.spine.api.console_api.acknowledge_page",
            side_effect=paging.PageImplicatedRefused("raced"),
        ):
            r = client.post(f"/api/console/pages/{pid}/acknowledge", json={})
        self.assertEqual((r.status_code, r.json()),
                         (404, {"detail": _FLAT_MISS_PAGE}))

    def test_http_acknowledge_concurrent_implication_between_precheck_and_addressed_returns_flat_404_p0_1(self):
        """P0-1: if `implicated_refs` is written concurrently between the
        route's pre-check SELECT and `page_addressed_to`, the route MUST return
        flat 404 (`_FLAT_MISS_PAGE`), NEVER 403 existence oracle."""
        db = _FakeDb()
        card = db.add_card(implicated_refs=None)
        pid = db.add_page(card_id=card, contact_ref=SEAT_PRIMARY)

        real_addressed = paging.page_addressed_to

        def _implicate_then_check(conn, *, tenant_id, page_id, seat):
            db.cards[card]["implicated_refs"] = [SEAT_PRIMARY]
            return real_addressed(conn, tenant_id=tenant_id,
                                  page_id=page_id, seat=seat)

        env, c1, c2, client = self._client_as(db, SEAT_PRIMARY)
        with env, c1, c2, mock.patch(
            "packages.spine.api.console_api.page_addressed_to",
            side_effect=_implicate_then_check,
        ):
            r = client.post(f"/api/console/pages/{pid}/acknowledge", json={})
        self.assertEqual((r.status_code, r.json()),
                         (404, {"detail": _FLAT_MISS_PAGE}))
        self.assertIsNone(db.pages[pid]["acked_at"])
        self.assertEqual(db.staged, [])

    def test_http_acknowledge_negative_controls_non_implicated_seats_work(self):
        db = _FakeDb()
        card = db.add_card(implicated_refs=[SEAT_PRIMARY])
        pid = db.add_page(card_id=card, contact_ref=SEAT_BACKUP)

        # Unaddressed non-implicated seat -> 403
        env, c1, c2, client = self._client_as(db, SEAT_DESK)
        with env, c1, c2:
            r403 = client.post(f"/api/console/pages/{pid}/acknowledge", json={})
        self.assertEqual((r403.status_code, r403.json()),
                         (403, {"detail": PAGE_NOT_ADDRESSED_TO_THIS_SEAT}))

        # Addressed non-implicated backup -> 200, then repeat -> 409
        env, c1, c2, client = self._client_as(db, SEAT_BACKUP)
        with env, c1, c2:
            r200 = client.post(f"/api/console/pages/{pid}/acknowledge", json={})
            r409 = client.post(f"/api/console/pages/{pid}/acknowledge", json={})
        self.assertEqual((r200.status_code, r200.json()),
                         (200, {"page_id": pid, "acknowledged_by": SEAT_BACKUP}))
        self.assertEqual((r409.status_code, r409.json()),
                         (409, {"detail": PAGE_ALREADY_ACKNOWLEDGED_BY_THIS_SEAT}))

    def test_dispatch_and_manual_routes_withhold_implicated_pages_and_flat_404_fallback(self):
        db = _FakeDb()
        db.set_roster(revision=1, primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        card_imp = db.add_card(implicated_refs=[f" {SEAT_PRIMARY.upper()} "])
        card_ok = db.add_card(implicated_refs=None)

        p_imp = db.add_page(card_id=card_imp, contact_ref=SEAT_BACKUP)
        p_imp_pending = db.add_page(card_id=card_imp, contact_ref=SEAT_BACKUP)
        p_ok = db.add_page(card_id=card_ok, contact_ref=SEAT_BACKUP)
        for pid in (p_imp, p_ok):
            db.deliveries[pid] = {
                "tenant_id": TENANT, "page_id": pid,
                "sealed_cascade": "none_configured", "roster_revision": None,
                "backup_slot": None, "phase": "manual_required",
                "escalated_at": FIXED_NOW - timedelta(minutes=5),
                "backup_deadline": None,
                "manual_required_at": FIXED_NOW - timedelta(minutes=5),
                "ack_minutes": None, "ack_policy_version": None,
            }
            # M31: populate attempts for both implicated and non-implicated pages
            att_id = str(uuid.uuid4())
            db.attempts[att_id] = {
                "attempt_id": att_id, "tenant_id": TENANT, "page_id": pid,
                "slot": "backup", "try_no": 1, "roster_revision": 1,
                "client_ref": att_id, "wire": "fake_w63", "state": "accepted",
                "lease_token": None, "lease_until": None,
                "created_at": FIXED_NOW - timedelta(minutes=6),
                "observed_at": FIXED_NOW - timedelta(minutes=5),
                "provider_ref": "SM-12345678",
            }
        aid_imp = str(uuid.uuid4())
        aid_ok = str(uuid.uuid4())
        db.assignments[aid_imp] = {
            "card_id": card_imp, "assignee_ref": SEAT_BACKUP,
            "assigned_at": FIXED_NOW - timedelta(minutes=5),
            "ack_deadline": FIXED_NOW + timedelta(minutes=25),
        }
        db.assignments[aid_ok] = {
            "card_id": card_ok, "assignee_ref": SEAT_BACKUP,
            "assigned_at": FIXED_NOW - timedelta(minutes=5),
            "ack_deadline": FIXED_NOW + timedelta(minutes=25),
        }
        # M31: populate follow_ups for both implicated and non-implicated cards
        fu_imp = str(uuid.uuid4())
        fu_ok = str(uuid.uuid4())
        db.follow_ups[fu_imp] = {
            "card_id": card_imp, "notice_id": str(uuid.uuid4()),
            "holding_id": str(uuid.uuid4()), "held_by": SEAT_BACKUP,
            "held_since": FIXED_NOW - timedelta(minutes=4),
            "ack_due": FIXED_NOW + timedelta(minutes=26),
        }
        db.follow_ups[fu_ok] = {
            "card_id": card_ok, "notice_id": str(uuid.uuid4()),
            "holding_id": str(uuid.uuid4()), "held_by": SEAT_BACKUP,
            "held_since": FIXED_NOW - timedelta(minutes=4),
            "ack_due": FIXED_NOW + timedelta(minutes=26),
        }

        # 1. Implicated seat sees ONLY non-implicated rows on /dispatch & /manual-required
        #    and gets flat 404 on /manual-fallback across BOTH manual_required and
        #    non-waiting states (M27, no 409 oracle!).
        env, c1, c2, client = self._client_as(db, SEAT_PRIMARY)
        with env, c1, c2:
            r_disp = client.get("/api/console/dispatch")
            r_man = client.get("/api/console/pages/manual-required")
            r_fb_waiting = client.post(
                f"/api/console/pages/{p_imp}/manual-fallback",
                json={"outcome": "attempted"},
            )
            r_fb_not_waiting = client.post(
                f"/api/console/pages/{p_imp_pending}/manual-fallback",
                json={"outcome": "attempted"},
            )
            r_fb_missing = client.post(
                f"/api/console/pages/{uuid.uuid4()}/manual-fallback",
                json={"outcome": "attempted"},
            )
        self.assertEqual(r_disp.status_code, 200, r_disp.text)
        disp_body = r_disp.json()
        self.assertEqual([p["page_id"] for p in disp_body["pages"]], [p_ok])
        self.assertEqual(len(disp_body["pages"][0]["attempts"]), 1)
        self.assertEqual([a["assignment_id"] for a in disp_body["assignments"]], [aid_ok])
        self.assertEqual([f["task_id"] for f in disp_body["follow_ups"]], [fu_ok])
        self.assertEqual(r_man.status_code, 200, r_man.text)
        self.assertEqual([p["page_id"] for p in r_man.json()["pages"]], [p_ok])
        expected_404 = (404, {"detail": _FLAT_MISS_PAGE})
        self.assertEqual((r_fb_waiting.status_code, r_fb_waiting.json()), expected_404)
        self.assertEqual((r_fb_not_waiting.status_code, r_fb_not_waiting.json()), expected_404)
        self.assertEqual((r_fb_missing.status_code, r_fb_missing.json()), expected_404)
        self.assertNotIn(p_imp, db.manual_fallbacks)

        # Direct store call also refuses implicated actor
        with self.assertRaises(paging.PageImplicatedRefused):
            page_delivery.record_manual_fallback(
                db.conn(), tenant_id=TENANT, page_id=p_imp,
                actor_ref=SEAT_PRIMARY, outcome="attempted")

        # 2. Non-implicated seat sees ALL pages (with attempts), assignments, and follow_ups
        env, c1, c2, client = self._client_as(db, SEAT_DESK)
        with env, c1, c2:
            r_disp2 = client.get("/api/console/dispatch")
            r_man2 = client.get("/api/console/pages/manual-required")
            r_fb2 = client.post(
                f"/api/console/pages/{p_imp}/manual-fallback",
                json={"outcome": "reached", "reached_ref": SEAT_BACKUP},
            )
        disp2 = r_disp2.json()
        self.assertEqual(sorted(p["page_id"] for p in disp2["pages"]),
                         sorted([p_imp, p_imp_pending, p_ok]))
        attempts_by_page = {p["page_id"]: len(p["attempts"]) for p in disp2["pages"]}
        self.assertEqual(attempts_by_page[p_imp], 1)
        self.assertEqual(attempts_by_page[p_ok], 1)
        self.assertEqual(sorted(f["task_id"] for f in disp2["follow_ups"]),
                         sorted([fu_imp, fu_ok]))
        self.assertEqual(sorted(p["page_id"] for p in r_man2.json()["pages"]),
                         sorted([p_imp, p_ok]))
        self.assertEqual(r_fb2.status_code, 200, r_fb2.text)
        self.assertIn(p_imp, db.manual_fallbacks)

        # 3. Direct open_dispatch without reader_seat keeps legacy fail-direction
        direct = open_dispatch(db.conn(), tenant_id=TENANT)
        self.assertEqual(sorted(p.page_id for p in direct.pages),
                         sorted([p_imp, p_imp_pending, p_ok]))
        self.assertEqual(sorted(f.task_id for f in direct.follow_ups),
                         sorted([fu_imp, fu_ok]))

    def test_manual_fallback_concurrent_race_maps_to_flat_404_m28(self):
        """M28: if `implicated_refs` commits between `oncall_roster.py`'s
        pre-check SELECT and `record_manual_fallback`, the route catches
        `PageImplicatedRefused` and returns flat 404 (never 500 or 409)."""
        db = _FakeDb()
        card = db.add_card(implicated_refs=None)
        pid = db.add_page(card_id=card, contact_ref=SEAT_BACKUP)
        db.deliveries[pid] = {
            "tenant_id": TENANT, "page_id": pid,
            "sealed_cascade": "none_configured", "roster_revision": None,
            "backup_slot": None, "phase": "manual_required",
            "escalated_at": FIXED_NOW - timedelta(minutes=5),
            "backup_deadline": None,
            "manual_required_at": FIXED_NOW - timedelta(minutes=5),
            "ack_minutes": None, "ack_policy_version": None,
        }

        real_record = page_delivery.record_manual_fallback

        def _implicate_then_record(conn, **kwargs):
            db.cards[card]["implicated_refs"] = [SEAT_PRIMARY]
            return real_record(conn, **kwargs)

        env, c1, c2, client = self._client_as(db, SEAT_PRIMARY)
        with env, c1, c2, mock.patch(
            "packages.spine.api.oncall_roster.record",
            side_effect=_implicate_then_record,
        ):
            r = client.post(
                f"/api/console/pages/{pid}/manual-fallback",
                json={"outcome": "attempted"},
            )
        self.assertEqual((r.status_code, r.json()),
                         (404, {"detail": _FLAT_MISS_PAGE}))
        self.assertNotIn(pid, db.manual_fallbacks)
        self.assertEqual(db.staged, [])


class TestPaging1980Round2SideKickCures(unittest.TestCase):
    """Failing-first witnesses for all Round-2 Side-Kick [P1] findings:
    P1-1: manual-fallback reached admits DESK & reached_ref ack (still 403 for
          strangers/non-reached/blocked appeal seats, still flat 404 for implicated).
    P1-2: appeal_unanswered + W6-3 delivery paths (2a, 2b, 2c).
    P1-3: honest stale cascade on non-appeal pages + no duplicate backup escalation.
    P1-4: full Unicode whitespace parity on /manual-required & /manual-fallback.
    """

    def _client_as(self, db: _FakeDb, handle: str):
        op = WitnessedOperator(
            operator_id=str(uuid.uuid4()),
            handle=handle,
            display_name=f"Seat {handle}",
            tenant_id=db.tenant_id,
            campus="fictional-w63",
        )
        app.dependency_overrides[require_operator] = lambda: op
        self.addCleanup(app.dependency_overrides.clear)
        env = mock.patch.dict(os.environ, {"SPINE_TENANT_ID": db.tenant_id})
        c1 = mock.patch("packages.spine.api.console_api._conn",
                        side_effect=lambda: db.conn())
        c2 = mock.patch("packages.spine.api.oncall_roster._conn",
                        side_effect=lambda: db.conn())
        client = TestClient(app)
        self.addCleanup(client.close)
        return env, c1, c2, client

    def _make_all_implicated_manual_page(self, db: _FakeDb, *,
                                         subject_kind: str = "escalation_task",
                                         subject_id: str | None = None) -> str:
        card = db.add_card(implicated_refs=[SEAT_PRIMARY, SEAT_BACKUP])
        pid = db.add_page(
            card_id=card,
            contact_ref=paging.MANUAL_REQUIRED_CONTACT,
            subject_kind=subject_kind,
            subject_id=subject_id,
        )
        db.deliveries[pid] = {
            "tenant_id": db.tenant_id, "page_id": pid,
            "sealed_cascade": "none_configured", "roster_revision": None,
            "backup_slot": None, "phase": "manual_required",
            "escalated_at": FIXED_NOW - timedelta(minutes=5),
            "backup_deadline": None,
            "manual_required_at": FIXED_NOW - timedelta(minutes=5),
            "ack_minutes": None, "ack_policy_version": None,
        }
        return pid

    def test_p1_1_manual_fallback_reached_admits_desk_and_reached_ref_ack(self):
        """P1-1: after manual-fallback(outcome='reached', reached_ref=OTHER),
        both OTHER and DESK can acknowledge (200), unrelated THIRD still gets
        403, non-reached outcomes still get 403, contested/shield appeal seats
        still get 403, and implicated seats still get flat 404."""
        db = _FakeDb()
        db.set_roster(primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        third = "third-unrelated-seat"

        # Page 1: before fallback -> 403 for DESK & OTHER, 404 for PRIMARY;
        # after outcome='reached' -> 403 for THIRD, 404 for PRIMARY, 200 for OTHER.
        p1 = self._make_all_implicated_manual_page(db)
        for handle, expected in ((SEAT_DESK, 403), (SEAT_UNRELATED, 403),
                                 (SEAT_PRIMARY, 404)):
            env, c1, c2, client = self._client_as(db, handle)
            with env, c1, c2:
                r = client.post(f"/api/console/pages/{p1}/acknowledge", json={})
            self.assertEqual(r.status_code, expected, (handle, r.text))

        env, c1, c2, client = self._client_as(db, SEAT_DESK)
        with env, c1, c2:
            r_fb = client.post(
                f"/api/console/pages/{p1}/manual-fallback",
                json={"outcome": "reached", "reached_ref": SEAT_UNRELATED},
            )
        self.assertEqual(r_fb.status_code, 200, r_fb.text)

        # Unrelated third -> 403; implicated primary -> flat 404
        env, c1, c2, client = self._client_as(db, third)
        with env, c1, c2:
            r_third = client.post(f"/api/console/pages/{p1}/acknowledge", json={})
        self.assertEqual((r_third.status_code, r_third.json()),
                         (403, {"detail": PAGE_NOT_ADDRESSED_TO_THIS_SEAT}))

        env, c1, c2, client = self._client_as(db, SEAT_PRIMARY)
        with env, c1, c2:
            r_imp = client.post(f"/api/console/pages/{p1}/acknowledge", json={})
        self.assertEqual((r_imp.status_code, r_imp.json()),
                         (404, {"detail": _FLAT_MISS_PAGE}))

        # Reached seat OTHER -> 200 OK
        env, c1, c2, client = self._client_as(db, SEAT_UNRELATED)
        with env, c1, c2:
            r_other = client.post(f"/api/console/pages/{p1}/acknowledge", json={})
        self.assertEqual((r_other.status_code, r_other.json()),
                         (200, {"page_id": p1, "acknowledged_by": SEAT_UNRELATED}))

        # Page 2: actor_ref DESK -> 200 OK after recording outcome='reached'
        p2 = self._make_all_implicated_manual_page(db)
        env, c1, c2, client = self._client_as(db, SEAT_DESK)
        with env, c1, c2:
            self.assertEqual(
                client.post(
                    f"/api/console/pages/{p2}/manual-fallback",
                    json={"outcome": "reached", "reached_ref": SEAT_UNRELATED},
                ).status_code,
                200,
            )
            r_desk = client.post(f"/api/console/pages/{p2}/acknowledge", json={})
        self.assertEqual((r_desk.status_code, r_desk.json()),
                         (200, {"page_id": p2, "acknowledged_by": SEAT_DESK}))

        # Page 3 & 4: non-reached outcomes ('attempted', 'unreachable') -> still 403
        for outcome in ("attempted", "unreachable"):
            px = self._make_all_implicated_manual_page(db)
            env, c1, c2, client = self._client_as(db, SEAT_DESK)
            with env, c1, c2:
                self.assertEqual(
                    client.post(
                        f"/api/console/pages/{px}/manual-fallback",
                        json={"outcome": outcome},
                    ).status_code,
                    200,
                )
                r_non = client.post(f"/api/console/pages/{px}/acknowledge", json={})
            self.assertEqual((r_non.status_code, r_non.json()),
                             (403, {"detail": PAGE_NOT_ADDRESSED_TO_THIS_SEAT}),
                             outcome)

        # Page 5: appeal page where reached_ref is contested -> 403; DESK -> 200
        appeal_id = str(uuid.uuid4())
        db.appeal_contested[appeal_id] = {SEAT_UNRELATED}
        p_ap = self._make_all_implicated_manual_page(
            db, subject_kind="appeal_unanswered", subject_id=appeal_id)
        env, c1, c2, client = self._client_as(db, SEAT_DESK)
        with env, c1, c2:
            self.assertEqual(
                client.post(
                    f"/api/console/pages/{p_ap}/manual-fallback",
                    json={"outcome": "reached", "reached_ref": SEAT_UNRELATED},
                ).status_code,
                200,
            )
        env, c1, c2, client = self._client_as(db, SEAT_UNRELATED)
        with env, c1, c2:
            r_con = client.post(f"/api/console/pages/{p_ap}/acknowledge", json={})
        self.assertEqual((r_con.status_code, r_con.json()),
                         (403, {"detail": PAGE_NOT_ADDRESSED_TO_THIS_SEAT}))
        env, c1, c2, client = self._client_as(db, SEAT_DESK)
        with env, c1, c2:
            r_ap_desk = client.post(f"/api/console/pages/{p_ap}/acknowledge", json={})
        self.assertEqual((r_ap_desk.status_code, r_ap_desk.json()),
                         (200, {"page_id": p_ap, "acknowledged_by": SEAT_DESK}))

    def test_p1_2a_appeal_eligible_primary_implicated_backup_contact_is_backup(self):
        """P1-2a: on an appeal page whose contact_ref == backup_seat, when
        primary is eligible & non-implicated and backup is IMPLICATED,
        deliver_due routes try 1 to primary instead of stranding in limbo."""
        db = _FakeDb()
        db.set_roster(primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        card = db.add_card(implicated_refs=[SEAT_BACKUP])
        aid = str(uuid.uuid4())
        pid = db.add_page(
            card_id=card, contact_ref=SEAT_BACKUP,
            subject_kind="appeal_unanswered", subject_id=aid,
        )
        wire = _FakeWire()
        out = page_delivery.beat(
            db.conn(), tenant_id=TENANT, wire=wire,
            judgment=page_delivery.Judgment(clock=lambda: 0.0),
        )
        self.assertEqual((out["sent"], out["accepted"], out["manual"]),
                         (1, 1, 0), out)
        self.assertEqual([ep for ep, _b, _c in wire.sent], [EP_PRIMARY])
        self.assertNotIn(pid, db.deliveries)

    def test_p1_2b_appeal_contested_primary_implicated_backup_reaches_manual(self):
        """P1-2b: contested non-implicated primary + implicated non-contested
        backup transitions directly to manual_required both through beat() and
        under a concurrent race hitting _advance_implicated_locked(slot='backup')
        with no pre-existing page_deliveries row."""
        # Part 1: beat() path
        db = _FakeDb()
        db.set_roster(primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        card = db.add_card(implicated_refs=[SEAT_BACKUP])
        aid = str(uuid.uuid4())
        db.appeal_contested[aid] = {SEAT_PRIMARY}
        pid = db.add_page(
            card_id=card, contact_ref=SEAT_BACKUP,
            subject_kind="appeal_unanswered", subject_id=aid,
        )
        wire = _FakeWire()
        out = page_delivery.beat(
            db.conn(), tenant_id=TENANT, wire=wire,
            judgment=page_delivery.Judgment(clock=lambda: 0.0),
        )
        self.assertEqual((out["sent"], out["manual"]), (0, 1), out)
        self.assertEqual(wire.sent, [])
        self.assertEqual(db.deliveries[pid]["phase"], "manual_required")
        # Idempotent on second beat
        out2 = page_delivery.beat(
            db.conn(), tenant_id=TENANT, wire=wire,
            judgment=page_delivery.Judgment(clock=lambda: 0.0),
        )
        self.assertEqual((out2["sent"], out2["manual"]), (0, 0), out2)

        # Part 2: direct _advance_implicated_locked(slot='backup') with NO
        # page_deliveries row (concurrent implication race after due SELECT)
        db2 = _FakeDb()
        db2.set_roster(primary=(SEAT_PRIMARY, EP_PRIMARY),
                       backup=(SEAT_BACKUP, EP_BACKUP))
        card2 = db2.add_card(implicated_refs=[SEAT_BACKUP])
        pid2 = db2.add_page(
            card_id=card2, contact_ref=SEAT_BACKUP,
            subject_kind="appeal_unanswered", subject_id=str(uuid.uuid4()),
        )
        with db2.conn().cursor() as cur:
            moved = page_delivery._advance_implicated_locked(
                cur, TENANT, pid2, "backup", (SEAT_BACKUP,))
            self.assertEqual(moved, "manual")
            self.assertEqual(db2.deliveries[pid2]["phase"], "manual_required")
            first_ts = db2.deliveries[pid2]["manual_required_at"]
            # Re-running on an already-manual row is idempotent and returns None
            db2.now = FIXED_NOW + timedelta(minutes=5)
            moved_again = page_delivery._advance_implicated_locked(
                cur, TENANT, pid2, "backup", (SEAT_BACKUP,))
            self.assertIsNone(moved_again)
            self.assertEqual(db2.deliveries[pid2]["manual_required_at"], first_ts)

        # Part 3: already-acked page with no deliveries row returns None
        pid_acked = db2.add_page(
            card_id=card2, contact_ref=SEAT_BACKUP,
            subject_kind="appeal_unanswered", subject_id=str(uuid.uuid4()),
            acked_at=FIXED_NOW, acked_by=SEAT_DESK,
        )
        with db2.conn().cursor() as cur:
            self.assertIsNone(page_delivery._advance_implicated_locked(
                cur, TENANT, pid_acked, "backup", (SEAT_BACKUP,)))
            self.assertNotIn(pid_acked, db2.deliveries)

    def test_p1_2c_appeal_implicated_primary_ineligible_backup_straight_to_manual(self):
        """P1-2c: on an appeal page with implicated primary and a backup that
        is contested, shield, or inactive (not implicated), _advance_implicated_locked
        moves straight to manual_required rather than a 30-min dead backup phase."""
        for kind, backup_seat in (("contested", SEAT_BACKUP),
                                  ("shield", "shield_officer"),
                                  ("inactive", SEAT_BACKUP)):
            with self.subTest(kind=kind):
                db = _FakeDb()
                db.set_roster(primary=(SEAT_PRIMARY, EP_PRIMARY),
                              backup=(backup_seat, EP_BACKUP))
                card = db.add_card(implicated_refs=[SEAT_PRIMARY])
                aid = str(uuid.uuid4())
                if kind == "contested":
                    db.appeal_contested[aid] = {backup_seat}
                elif kind == "inactive":
                    db.inactive_seats.add(backup_seat)
                pid = db.add_page(
                    card_id=card, contact_ref=SEAT_DESK,
                    subject_kind="appeal_unanswered", subject_id=aid,
                )
                wire = _FakeWire()
                out = page_delivery.beat(
                    db.conn(), tenant_id=TENANT, wire=wire,
                    judgment=page_delivery.Judgment(clock=lambda: 0.0),
                )
                self.assertEqual((out["escalated"], out["manual"], out["sent"]),
                                 (0, 1, 0), (kind, out))
                self.assertEqual(wire.sent, [])
                self.assertEqual(db.deliveries[pid]["phase"], "manual_required")
                self.assertIsNone(db.deliveries[pid]["roster_revision"])

    def test_p1_3_stale_cascade_honesty_and_no_duplicate_backup_escalation(self):
        """P1-3a/3b/3c: non-appeal pages already in backup/manual_required or
        already addressed to backup_seat / MANUAL_REQUIRED_CONTACT seal
        cascade='none_configured' (never false 'backup'), and _escalate_one
        never re-enters a duplicate backup phase on a non-appeal page whose
        contact_ref already equals backup_seat."""
        # 3a: page already in manual_required (or backup) -> cascade='none_configured'
        for existing_phase in ("backup", "manual_required"):
            with self.subTest(case=f"3a_existing_{existing_phase}"):
                db = _FakeDb()
                db.set_roster(primary=(SEAT_PRIMARY, EP_PRIMARY),
                              backup=(SEAT_BACKUP, EP_BACKUP))
                card = db.add_card(implicated_refs=[SEAT_PRIMARY])
                pid = db.add_page(
                    card_id=card, contact_ref=SEAT_PRIMARY,
                    ack_deadline=FIXED_NOW - timedelta(minutes=1),
                )
                db.deliveries[pid] = {
                    "tenant_id": TENANT, "page_id": pid,
                    "sealed_cascade": "backup" if existing_phase == "backup" else "none_configured",
                    "roster_revision": 1 if existing_phase == "backup" else None,
                    "backup_slot": "backup" if existing_phase == "backup" else None,
                    "phase": existing_phase,
                    "escalated_at": FIXED_NOW - timedelta(minutes=5),
                    "backup_deadline": (FIXED_NOW + timedelta(minutes=25)) if existing_phase == "backup" else None,
                    "manual_required_at": None if existing_phase == "backup" else (FIXED_NOW - timedelta(minutes=5)),
                    "ack_minutes": 30 if existing_phase == "backup" else None,
                    "ack_policy_version": 1 if existing_phase == "backup" else None,
                }
                out = paging.sweep_pages(
                    db.conn(), tenant_id=TENANT,
                    window_at=AFTER_HOURS, now=FIXED_NOW,
                )
                self.assertEqual(out["stale_pages"], 1, out)
                stale_events = [
                    e for e in db.staged
                    if e["literal"] == "page.stale_escalated"
                    and e["payload"]["page_id"] == pid
                ]
                self.assertEqual(len(stale_events), 1)
                self.assertEqual(stale_events[0]["payload"]["cascade"],
                                 "none_configured")

        # 3b: non-appeal page skipped primary at _page time (contact_ref == SEAT_BACKUP),
        # no page_deliveries row yet -> stale sweep seals cascade='none_configured'
        with self.subTest(case="3b_non_appeal_contact_already_backup"):
            db = _FakeDb()
            db.set_roster(primary=(SEAT_PRIMARY, EP_PRIMARY),
                          backup=(SEAT_BACKUP, EP_BACKUP))
            card = db.add_card(implicated_refs=[SEAT_PRIMARY])
            pid = db.add_page(
                card_id=card, contact_ref=SEAT_BACKUP,
                ack_deadline=FIXED_NOW - timedelta(minutes=1),
            )
            out = paging.sweep_pages(
                db.conn(), tenant_id=TENANT,
                window_at=AFTER_HOURS, now=FIXED_NOW,
            )
            self.assertEqual(out["stale_pages"], 1, out)
            stale_events = [
                e for e in db.staged
                if e["literal"] == "page.stale_escalated"
                and e["payload"]["page_id"] == pid
            ]
            self.assertEqual(len(stale_events), 1)
            self.assertEqual(stale_events[0]["payload"]["cascade"],
                             "none_configured")

        # 3b-ii: contact_ref == MANUAL_REQUIRED_CONTACT even without deliveries row
        with self.subTest(case="3b_manual_contact_sentinel"):
            db = _FakeDb()
            db.set_roster(primary=(SEAT_PRIMARY, EP_PRIMARY),
                          backup=(SEAT_BACKUP, EP_BACKUP))
            card = db.add_card(implicated_refs=None)
            pid = db.add_page(
                card_id=card, contact_ref=paging.MANUAL_REQUIRED_CONTACT,
                ack_deadline=FIXED_NOW - timedelta(minutes=1),
            )
            out = paging.sweep_pages(
                db.conn(), tenant_id=TENANT,
                window_at=AFTER_HOURS, now=FIXED_NOW,
            )
            self.assertEqual(out["stale_pages"], 1, out)
            stale_events = [
                e for e in db.staged
                if e["literal"] == "page.stale_escalated"
                and e["payload"]["page_id"] == pid
            ]
            self.assertEqual(stale_events[0]["payload"]["cascade"],
                             "none_configured")

        # 3c: _escalate_one with non-appeal page whose contact_ref == SEAT_BACKUP
        # and a pre-existing stale seal saying cascade='backup' -> manual_required,
        # never duplicate backup phase!
        with self.subTest(case="3c_escalate_one_no_duplicate_backup"):
            db = _FakeDb()
            db.set_roster(primary=(SEAT_PRIMARY, EP_PRIMARY),
                          backup=(SEAT_BACKUP, EP_BACKUP))
            card = db.add_card(implicated_refs=[SEAT_PRIMARY])
            pid = db.add_page(
                card_id=card, contact_ref=SEAT_BACKUP,
                stale_sealed_at=FIXED_NOW - timedelta(minutes=1),
            )
            db.staged.append({
                "tenant_id": TENANT, "card_id": card,
                "literal": "page.stale_escalated",
                "payload": {"page_id": pid, "cascade": "backup"},
            })
            out = page_delivery.escalate_due(db.conn(), tenant_id=TENANT)
            self.assertEqual((out["escalated"], out["manual"]), (0, 1), out)
            self.assertEqual(db.deliveries[pid]["phase"], "manual_required")
            self.assertIsNone(db.deliveries[pid]["roster_revision"])

    def test_p1_4_manual_required_and_fallback_unicode_whitespace_parity(self):
        """P1-4: GET /api/console/pages/manual-required and POST
        /api/console/pages/{id}/manual-fallback use Python seat_is_implicated
        across all Unicode whitespace wrappers (U+3000, U+2003, U+202F,
        U+2028, U+0085), and /manual-required never leaks implicated_refs."""
        wrappers = ("\u3000", "\u2003", "\u202f", "\u2028", "\u0085")
        db = _FakeDb()
        db.set_roster(primary=(SEAT_PRIMARY, EP_PRIMARY),
                      backup=(SEAT_BACKUP, EP_BACKUP))
        pids: list[tuple[str, str]] = []
        for ws in wrappers:
            card = db.add_card(implicated_refs=[f"{ws}{SEAT_PRIMARY.upper()}{ws}"])
            pid = db.add_page(card_id=card, contact_ref=SEAT_BACKUP)
            db.deliveries[pid] = {
                "tenant_id": TENANT, "page_id": pid,
                "sealed_cascade": "none_configured", "roster_revision": None,
                "backup_slot": None, "phase": "manual_required",
                "escalated_at": FIXED_NOW - timedelta(minutes=5),
                "backup_deadline": None,
                "manual_required_at": FIXED_NOW - timedelta(minutes=5),
                "ack_minutes": None, "ack_policy_version": None,
            }
            pids.append((repr(ws), pid))

        # Implicated seat sees ZERO of them and gets flat 404 on manual-fallback
        env, c1, c2, client = self._client_as(db, SEAT_PRIMARY)
        with env, c1, c2:
            r_man = client.get("/api/console/pages/manual-required")
            self.assertEqual(r_man.status_code, 200, r_man.text)
            self.assertEqual(r_man.json()["pages"], [],
                             f"implicated seat saw Unicode-wrapped pages: {r_man.json()}")
            for label, pid in pids:
                r_fb = client.post(
                    f"/api/console/pages/{pid}/manual-fallback",
                    json={"outcome": "attempted"},
                )
                self.assertEqual(
                    (r_fb.status_code, r_fb.json()),
                    (404, {"detail": _FLAT_MISS_PAGE}),
                    label,
                )

        # Non-implicated DESK sees ALL 5 and no response item leaks implicated_refs
        env, c1, c2, client = self._client_as(db, SEAT_DESK)
        with env, c1, c2:
            r_desk = client.get("/api/console/pages/manual-required")
        self.assertEqual(r_desk.status_code, 200, r_desk.text)
        pages = r_desk.json()["pages"]
        self.assertEqual(sorted(p["page_id"] for p in pages),
                         sorted(pid for _lbl, pid in pids))
        for item in pages:
            self.assertEqual(
                set(item),
                {"page_id", "subject_kind", "escalated_at",
                 "manual_required_at", "cascade"},
            )


if __name__ == "__main__":
    unittest.main()
