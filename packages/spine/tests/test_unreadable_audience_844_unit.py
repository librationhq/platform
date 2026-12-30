"""Zero-DB fail-first unit tests for #844: clock-ended dispatch (`dispatch_expired`)
whose signed audience or need trace the record cannot read.

Classified ``--no-database`` by ``road/suite.py`` (no ``db_util`` import).
All fixtures use fictional data only (``@example.edu``, ``555-01xx``,
synthetic UUIDs, fixed UTC timestamps).

Verifies every leg of the cure:
  1. Exact #844 scenario (`snapshot_id = "ex1r2-not-a-snapshot"`):
     - `unreadable_dispatch_expired_holds` / `evaluate_dispatch_expired_unreadable_holds`
       names the notice with bounded code `signed_audience_unreadable`.
     - `read_holds` (both `IDLE` `REPEATABLE READ READ ONLY` and `INTRANS`
       single-CTE mode) names the notice on `unreadable_audience_holds` while
       keeping `in_flight == []` and zero PII / zero raw artifact strings.
     - `dispose_not_campus` (`early_not_campus` / `/not-campus`) refuses under
       the card lock with `ActionRefused(..., ("unreadable_audience",))`, zero
       DB writes, clean savepoint commit preserving outer card locks (#3163),
       and zero UUID reflection in 409 detail.
     - `derive_unreached` reports `signed_audience_unreadable` in `errors`
       without leaking raw artifact text or starving sibling readable notices.
  2. Exhaustive corrupt/unreadable matrix (missing/cross-card approval,
     non-object artifact, missing/non-UUID/urn:uuid:/whitespace snapshot_id,
     missing/cross-card snapshot, bad recipient_count, bad inclusion_traces,
     bad/empty/non-UUID reason_refs, deleted/partial mirror rows, ghost
     delivery recipients, missing/non-boolean high_need) — all fail closed
     without ever triggering PG 22P02 inside an active transaction.
  3. Negative/clean controls: readable `dispatch_expired` notices (including
     revoked declarations, zero-recipient notices, and proven-at-end reach)
     and non-`dispatch_expired` notices are NOT held and close normally.
  4. All terminal transitions in `route/apply.py::commit_action` and
     `worker._terminal` (`early_not_campus`, `late_not_campus`, `merge`,
     `resolve_pending_proof`, `seal_proof`, `close_unverified`, `reterminalize`)
     are blocked under card lock; non-closing actions still proceed; cards with
     no `dispatch_expired` notices run zero extra SQL.
  5. Strict tenancy (`assert_session_tenant`, `EvilStr`/`EvilUUID`/`HostileRepr`),
     `spine_app` RLS SQL predicates, Pydantic `extra="forbid"`, `Holds.tsx`
     wire-contract parity, and lifting of `#844`'s `EXPECTED_FAILURE` mark.
"""
from __future__ import annotations

import ast
import json
import pathlib
import re
import shutil
import tempfile
import unittest
from contextlib import contextmanager
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock
from uuid import UUID

from psycopg.pq import TransactionStatus
from pydantic import ValidationError

from packages.spine import worker
from packages.spine.api import console_api
from packages.spine.console import holds as holds_mod
from packages.spine.console.holds import CardHolds, read_holds
from packages.spine.notify import restore_reach as rr
from packages.spine.route import apply as apply_mod
from packages.spine.route.apply import ActionRefused
from packages.spine.statespec.model import (
    Aud,
    Base,
    CardState,
    Notice,
    NoticeObj,
    Overlay,
    Protect,
    Resolve,
)
from packages.spine.triage import ratify as ratify_mod


REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]

T1 = "00000000-0000-4000-8000-000000000844"
T2 = "00000000-0000-4000-8000-000000000845"
CARD_1 = "11111111-1111-4111-8111-111111110844"
CARD_2 = "22222222-2222-4222-8222-222222220844"
NOTICE_BAD = "aaaa0001-0000-4000-8000-000000000844"
NOTICE_GOOD = "aaaa0002-0000-4000-8000-000000000844"
NOTICE_OTHER = "aaaa0003-0000-4000-8000-000000000844"
APPROVAL_BAD = "bbbb0001-0000-4000-8000-000000000844"
APPROVAL_GOOD = "bbbb0002-0000-4000-8000-000000000844"
SNAP_GOOD = "cccc0001-0000-4000-8000-000000000844"
SNAP_BAD = "cccc0002-0000-4000-8000-000000000844"
SNAP_MISSING = "cccc0003-0000-4000-8000-000000000844"
REF_A = "dddd0001-0000-4000-8000-000000000844"
REF_B = "dddd0002-0000-4000-8000-000000000844"
REF_DEP = "dddd0003-0000-4000-8000-000000000844"
REF_MISSING = "dddd0004-0000-4000-8000-000000000844"
DELIV_1 = "eeee0001-0000-4000-8000-000000000844"
DELIV_2 = "eeee0002-0000-4000-8000-000000000844"

SECRET_ARTIFACT_MARKER = "secret-marker-844-never-leak"
MEMBER_A = "alex.chen@example.edu"
MEMBER_B = "priya.patel@example.edu"
MEMBER_GHOST = "jordan.ghost@example.edu"
FIXED_NOW = datetime(2026, 12, 21, 9, 0, tzinfo=timezone.utc)

_STRICT_UUID_RE = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)
_POLICY_ROWS = [
    ("channel_timeout_sms", {"minutes": 30}),
    ("channel_timeout_email", {"minutes": 60}),
    ("restore_reach_opens_at_timeout", {"immediate": True}),
    ("high_need_pages_at_timeout", {"immediate": True}),
]


class _EvilStr(str):
    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, first)
        obj._first = first
        obj._second = second
        obj._reads = 0
        return obj

    def __str__(self) -> str:
        self._reads += 1
        return self._first if self._reads == 1 else self._second


class _EvilUUID(UUID):
    def __init__(self, first: str, second: str):
        super().__init__(first)
        object.__setattr__(self, "_first", first)
        object.__setattr__(self, "_second", second)
        object.__setattr__(self, "_reads", 0)

    def __str__(self) -> str:
        n = object.__getattribute__(self, "_reads") + 1
        object.__setattr__(self, "_reads", n)
        return (
            object.__getattribute__(self, "_first")
            if n == 1
            else object.__getattribute__(self, "_second")
        )


class _HostileReprStr(str):
    def __repr__(self) -> str:
        raise AssertionError("__repr__ must never be invoked on untrusted input")


def _check_pg_uuid(value: object, *, label: str) -> str:
    """Emulate PostgreSQL uuid_in: raise RuntimeError (simulating 22P02) on invalid text."""
    if not isinstance(value, str) or not _STRICT_UUID_RE.match(value):
        raise RuntimeError(f"simulated PG 22P02 invalid input syntax for type uuid ({label}): {value!r}")
    return value.lower()


class _WorldState:
    """In-memory relational emulator for cards, notices, approvals, snapshots,
    mirror tables, delivery_projections, and notice.expired seals."""

    def __init__(
        self,
        *,
        session_tenant: str | None = T1,
        card_state: CardState | None = None,
        card_id: str = CARD_1,
        notices: list[dict] | None = None,
        approvals: dict[str, dict] | None = None,
        snapshots: dict[str, dict] | None = None,
        memberships: dict[str, tuple[str, str]] | None = None,
        declared_deps: dict[str, tuple[str, str, bool]] | None = None,
        deliveries: list[dict] | None = None,
        proven_delivery_ids: dict[str, set[str]] | None = None,
        ask_state: str | None = None,
    ):
        self.session_tenant = session_tenant
        self.card_id = card_id
        self.card_state = card_state or CardState(
            base=Base.TRIAGED,
            audiences=(Aud.SERVED,),
            notices=(NoticeObj(Notice.DISPATCH_EXPIRED, 0),),
        )
        # Each notice dict: {tenant_id, notice_id, card_id, audience_idx, state, approval_id}
        self.notices = list(notices or [])
        # approval_id -> {tenant_id, card_id, approver_ref, artifact}
        self.approvals = dict(approvals or {})
        # snapshot_id -> {tenant_id, card_id, recipient_count, inclusion_traces}
        self.snapshots = dict(snapshots or {})
        # membership_id -> (tenant_id, member_ref)
        self.memberships = dict(memberships or {})
        # dep_id -> (tenant_id, member_ref, revoked)
        self.declared_deps = dict(declared_deps or {})
        # Each delivery dict: {tenant_id, delivery_id, notice_id, recipient_ref, channel, state, detail}
        self.deliveries = list(deliveries or [])
        # notice_id -> set[delivery_id] listed in notice.expired.reached_at_end
        self.proven_delivery_ids = {
            k: set(v) for k, v in (proven_delivery_ids or {}).items()
        }
        self.ask_state = ask_state
        self.queries: list[tuple[str, object]] = []
        self.writes: list[tuple[str, object]] = []
        self.set_tx: list[str] = []


class _FakeConn:
    """psycopg3-like connection enforcing PG transaction states, nested savepoint
    lock semantics, and strict PG 22P02 failure on unvalidated ::uuid casts."""

    def __init__(
        self,
        world: _WorldState,
        *,
        autocommit: bool = False,
        initial_status: TransactionStatus = TransactionStatus.IDLE,
        closed: bool = False,
    ):
        self.world = world
        self.autocommit = autocommit
        self.closed = closed
        self.broken = False
        self.info = SimpleNamespace(transaction_status=initial_status)
        self.tx_depth = 0
        self.tx_events: list[str] = []
        self.card_lock_held = False

    @contextmanager
    def transaction(self):
        is_savepoint = self.tx_depth > 0 or (
            self.info.transaction_status == TransactionStatus.INTRANS
        )
        prev_status = self.info.transaction_status
        lock_before = self.card_lock_held
        label = "savepoint" if is_savepoint else "outer"
        self.tx_depth += 1
        self.info.transaction_status = TransactionStatus.INTRANS
        self.tx_events.append(f"enter:{label}")
        try:
            yield
        except BaseException:
            self.card_lock_held = lock_before
            self.tx_events.append(f"rollback:{label}")
            raise
        else:
            self.tx_events.append(f"commit:{label}")
        finally:
            self.tx_depth -= 1
            if self.tx_depth == 0 and prev_status == TransactionStatus.IDLE:
                self.card_lock_held = False
                self.info.transaction_status = TransactionStatus.IDLE

    def cursor(self):
        return _FakeCursor(self)


class _FakeCursor:
    def __init__(self, conn: _FakeConn):
        self.conn = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def _lookup_approval(self, notice: dict, *, require_card_match: bool) -> dict | None:
        aid = notice.get("approval_id")
        if not aid:
            return None
        ap = self.conn.world.approvals.get(aid)
        if ap is None or ap["tenant_id"] != notice["tenant_id"]:
            return None
        if require_card_match and ap["card_id"] != notice["card_id"]:
            return None
        return ap

    def _build_holds_notice_rows(self, tenant_id: str, card_id: str, states: list[str]) -> list[tuple]:
        w = self.conn.world
        out = []
        for n in w.notices:
            if n["tenant_id"] != tenant_id or n["card_id"] != card_id:
                continue
            if n["state"] not in states:
                continue
            ap = self._lookup_approval(n, require_card_match=True)
            approver_ref = ap["approver_ref"] if ap else None
            artifact = ap["artifact"] if ap else None
            out.append((
                n["notice_id"],
                n["audience_idx"],
                n["state"],
                approver_ref,
                artifact,
                False,
                None,
                None,
                0,
            ))
        return out

    def execute(self, sql: str, params=None):
        norm = " ".join(sql.split())
        w = self.conn.world
        w.queries.append((norm, params))
        self._rows = []
        self.rowcount = 0

        if norm.startswith("SET TRANSACTION"):
            w.set_tx.append(norm)
            return
        if norm == "SELECT spine.current_tenant()":
            self._rows = [(w.session_tenant,)]
            return
        if norm.startswith("SELECT policy_key, value FROM spine.send_policy"):
            self._rows = list(_POLICY_ROWS)
            return

        # ── holds.py: _HOLDS_INTRANS_CTE ──
        if norm.startswith("WITH card_row AS") and "unserved_json" in norm:
            t = _check_pg_uuid(params["t"], label="t")
            c = _check_pg_uuid(params["c"], label="c")
            if t != w.session_tenant or c != w.card_id:
                self._rows = []
                return
            cs = w.card_state
            unserved_json = [
                {"audience_idx": idx, "status": a.value}
                for idx, a in enumerate(cs.audiences)
                if a is Aud.UNSERVED
            ]
            notice_rows = self._build_holds_notice_rows(t, c, list(params["states"]))
            in_flight_json = [
                {
                    "notice_id": r[0],
                    "audience_idx": r[1],
                    "state": r[2],
                    "approver_ref": r[3],
                    "artifact": r[4],
                    "verified_harm_correction": r[5],
                    "aggregate_cap_hold_raw": r[6],
                    "outbox_state": r[7],
                    "queued_count": r[8],
                }
                for r in notice_rows
            ]
            self._rows = [(
                cs.overlay.value,
                cs.base.value,
                unserved_json,
                in_flight_json,
                [],
                False,
                0,
            )]
            return

        # ── holds.py: single_tx_snapshot direct queries ──
        if norm == "SELECT overlay, base FROM spine.cards WHERE tenant_id = %s AND card_id = %s":
            t, c = _check_pg_uuid(params[0], label="t"), _check_pg_uuid(params[1], label="c")
            if t == w.session_tenant and c == w.card_id:
                self._rows = [(w.card_state.overlay.value, w.card_state.base.value)]
            return
        if norm.startswith("SELECT audience_idx, status FROM spine.audiences") and "status = 'unserved'" in norm:
            self._rows = [
                (idx, a.value)
                for idx, a in enumerate(w.card_state.audiences)
                if a is Aud.UNSERVED
            ]
            return
        if "OUTBOX" in norm.upper() or (
            "FROM spine.notices n" in norm and "n.state = ANY(%(states)s)" in norm
        ):
            t = _check_pg_uuid(params["t"], label="t")
            c = _check_pg_uuid(params["c"], label="c")
            self._rows = self._build_holds_notice_rows(t, c, list(params["states"]))
            return
        if norm.startswith("SELECT task_id, kind, opened_at FROM spine.escalation_tasks"):
            self._rows = []
            return
        if norm.startswith("SELECT EXISTS(SELECT 1 FROM spine.event_staging a"):
            self._rows = [(False,)]
            return
        if norm.startswith("SELECT COUNT(*) FROM spine.event_staging"):
            self._rows = [(0,)]
            return

        # ── unreadable_dispatch_expired_holds card query ──
        if (
            "FROM spine.notices n" in norm
            and "n.state = 'dispatch_expired'" in norm
            and "n.card_id =" in norm
        ):
            if isinstance(params, dict):
                t = _check_pg_uuid(params["t"], label="t")
                c = _check_pg_uuid(params["c"], label="c")
            else:
                t = _check_pg_uuid(params[0], label="t")
                c = _check_pg_uuid(params[1], label="c")
            require_card = "a.card_id = n.card_id" in norm
            rows = []
            for n in w.notices:
                if n["tenant_id"] != t or n["card_id"] != c:
                    continue
                if n["state"] != "dispatch_expired":
                    continue
                ap = self._lookup_approval(n, require_card_match=require_card)
                rows.append((
                    n["notice_id"],
                    n["audience_idx"],
                    ap["artifact"] if ap else None,
                ))
            self._rows = rows
            return

        # ── spine.impact_snapshots lookup ──
        if "FROM spine.impact_snapshots" in norm:
            if "AND card_id =" in norm:
                t = _check_pg_uuid(params[0], label="t")
                c = _check_pg_uuid(params[1], label="c")
                sid = _check_pg_uuid(params[2], label="snapshot_id")
                snap = w.snapshots.get(sid)
                if snap is not None and snap["tenant_id"] == t and snap["card_id"] == c:
                    if "recipient_count" in norm:
                        self._rows = [(snap["recipient_count"], snap["inclusion_traces"])]
                    else:
                        self._rows = [(snap["inclusion_traces"],)]
                return
            t = _check_pg_uuid(params[0], label="t")
            sid = _check_pg_uuid(params[1], label="snapshot_id")
            snap = w.snapshots.get(sid)
            if snap is not None and snap["tenant_id"] == t:
                if "card_id::text" in norm or "card_id," in norm:
                    self._rows = [(snap["card_id"], snap["recipient_count"], snap["inclusion_traces"])]
                elif "recipient_count" in norm:
                    self._rows = [(snap["recipient_count"], snap["inclusion_traces"])]
                else:
                    self._rows = [(snap["inclusion_traces"],)]
            return

        # ── derive_unreached _high_need query (check BEFORE generic memberships/deps match!) ──
        if "FROM spine.notices n" in norm and "jsonb_array_elements(s.inclusion_traces)" in norm:
            if isinstance(params["n"], list):
                # every notice of a sweep in one statement: each one's rows, led by its id
                # (each is recorded by itself too, for the assertions that look for one notice)
                together = []
                for one in params["n"]:
                    self.execute(sql, {**params, "n": one})
                    together += [(one, *row) for row in self._rows]
                self._rows = together
                return
            t = _check_pg_uuid(params["t"], label="t")
            nid = _check_pg_uuid(params["n"], label="n")
            notice = next(
                (r for r in w.notices if r["tenant_id"] == t and r["notice_id"] == nid),
                None,
            )
            if notice is None:
                self._rows = []
                return
            ap = self._lookup_approval(notice, require_card_match=False)
            art = ap["artifact"] if ap else None
            snap_id = _check_pg_uuid(
                art.get("snapshot_id") if isinstance(art, dict) else None,
                label="high_need_snap",
            )
            snap = w.snapshots.get(snap_id)
            if snap is None or snap["tenant_id"] != t:
                self._rows = []
                return
            strict_bool = "jsonb_typeof(t->'high_need') = 'boolean'" in norm
            by_ref: dict[str, tuple[bool, bool]] = {}
            for trace in snap["inclusion_traces"]:
                has_key = "high_need" in trace
                val = trace.get("high_need")
                if strict_bool:
                    is_bool = type(val) is bool
                    bval = val if is_bool else False
                    keyed = is_bool
                else:
                    if has_key and val is not None:
                        if type(val) is bool:
                            bval = val
                        elif type(val) is int and val in (0, 1):
                            bval = bool(val)
                        elif isinstance(val, str) and val.lower() in ("true", "false", "0", "1"):
                            bval = val.lower() in ("true", "1")
                        else:
                            raise RuntimeError(f"simulated PG 22P02 invalid input syntax for type boolean: {val!r}")
                    else:
                        bval = False
                    keyed = has_key
                for r in trace.get("reason_refs") or ():
                    rid = _check_pg_uuid(r, label="high_need_ref")
                    mref = None
                    if rid in w.memberships and w.memberships[rid][0] == t:
                        mref = w.memberships[rid][1]
                    elif rid in w.declared_deps and w.declared_deps[rid][0] == t:
                        mref = w.declared_deps[rid][1]
                    if mref is not None:
                        prev_high, prev_keyed = by_ref.get(mref, (False, True))
                        by_ref[mref] = (prev_high or bval, prev_keyed and keyed)
            self._rows = [(m, h, k) for m, (h, k) in sorted(by_ref.items())]
            return

        # ── mirror resolution (memberships UNION declared_dependencies) ──
        if "FROM spine.memberships" in norm and "spine.declared_dependencies" in norm:
            t1 = _check_pg_uuid(params[0], label="t1")
            refs1 = [_check_pg_uuid(r, label="ref1") for r in params[1]]
            t2 = _check_pg_uuid(params[2], label="t2")
            refs2 = [_check_pg_uuid(r, label="ref2") for r in params[3]]
            if "ref_id::text" in norm or "AS ref_id" in norm:
                rows = []
                for rid in refs1:
                    m = w.memberships.get(rid)
                    if m is not None and m[0] == t1:
                        rows.append((rid, m[1], False))
                for rid in refs2:
                    d = w.declared_deps.get(rid)
                    if d is not None and d[0] == t2:
                        rows.append((rid, d[1], d[2]))
                self._rows = rows
                return
            # send.py::_signed_audience shape
            only_live = "revoked_at IS NULL" in norm
            found = set()
            for rid in refs1:
                m = w.memberships.get(rid)
                if m is not None and m[0] == t1:
                    found.add(m[1])
            for rid in refs2:
                d = w.declared_deps.get(rid)
                if d is not None and d[0] == t2:
                    if not only_live or not d[2]:
                        found.add(d[1])
            self._rows = [(m,) for m in sorted(found)]
            return

        # ── delivery_projections ghost / proven-at-end check ──
        if norm.startswith("SELECT EXISTS ( SELECT 1 FROM spine.delivery_projections") or (
            norm.startswith("SELECT EXISTS (SELECT 1 FROM spine.delivery_projections")
        ):
            t = _check_pg_uuid(params[0], label="t")
            n = _check_pg_uuid(params[1], label="n")
            exists = any(
                d["tenant_id"] == t and d["notice_id"] == n
                for d in w.deliveries
            )
            self._rows = [(exists,)]
            return

        if "FROM spine.delivery_projections d" in norm and "AS proven_at_end" in norm:
            t = _check_pg_uuid(params["t"], label="t")
            n = _check_pg_uuid(params["n"], label="n")
            reached_states = set(params["reached"])
            proven_ids = w.proven_delivery_ids.get(n, set())
            selects_supps = "AS suppressions" in norm
            by_ref: dict[str, bool] = {}
            supps_by_ref: dict[str, set[str]] = {}
            for d in w.deliveries:
                if d["tenant_id"] != t or d["notice_id"] != n:
                    continue
                is_proven = (
                    d["state"] in reached_states
                    and d["delivery_id"] in proven_ids
                )
                ref = d["recipient_ref"]
                by_ref[ref] = by_ref.get(ref, False) or is_proven
                if d["state"] == "endpoint_suppressed":
                    supps_by_ref.setdefault(ref, set()).add(
                        "" if d["detail"] is None else d["detail"]
                    )
            if selects_supps:
                self._rows = [
                    (ref, proven, sorted(supps_by_ref[ref]) if ref in supps_by_ref else None)
                    for ref, proven in sorted(by_ref.items())
                ]
            else:
                self._rows = sorted(by_ref.items())
            return

        # ── derive_unreached queries ──
        if "GROUP BY d.notice_id, d.recipient_ref" in norm and "FROM spine.delivery_projections d" in norm:
            t = _check_pg_uuid(params["t"], label="t")
            only_n = params["n"]
            if only_n is not None:
                only_n = _check_pg_uuid(only_n, label="n")
            by_key: dict[tuple[str, str], list[dict]] = {}
            for d in w.deliveries:
                if d["tenant_id"] != t:
                    continue
                if only_n is not None and d["notice_id"] != only_n:
                    continue
                by_key.setdefault((d["notice_id"], d["recipient_ref"]), []).append(d)
            rows = []
            for (nid, ref), ds in sorted(by_key.items()):
                supps = sorted({
                    "" if d["detail"] is None else d["detail"]
                    for d in ds
                    if d["state"] == "endpoint_suppressed"
                }) or None
                rows.append((nid, ref, False, False, False, False, False, supps, None, True, False, False))
            self._rows = rows
            return

        if "FROM spine.notices n" in norm and "n.state = 'dispatch_expired'" in norm:
            t = _check_pg_uuid(params["t"], label="t")
            only_n = params["n"]
            if only_n is not None:
                only_n = _check_pg_uuid(only_n, label="n")
            reached_states = set(params["reached"])
            require_card = "a.card_id = n.card_id" in norm
            select_head = norm.split("FROM spine.notices n")[0]
            selects_card = "n.card_id" in select_head
            selects_deliv_refs = select_head.count("ARRAY(SELECT DISTINCT d.recipient_ref") >= 2
            rows = []
            for n in sorted(w.notices, key=lambda r: r["notice_id"]):
                if n["tenant_id"] != t or n["state"] != "dispatch_expired":
                    continue
                if only_n is not None and n["notice_id"] != only_n:
                    continue
                ap = self._lookup_approval(n, require_card_match=require_card)
                art = ap["artifact"] if ap else None
                snap_ref = art.get("snapshot_id") if isinstance(art, dict) else None
                proven_ids = w.proven_delivery_ids.get(n["notice_id"], set())
                proven_refs = sorted({
                    d["recipient_ref"]
                    for d in w.deliveries
                    if d["tenant_id"] == t
                    and d["notice_id"] == n["notice_id"]
                    and d["state"] in reached_states
                    and d["delivery_id"] in proven_ids
                })
                all_deliv_refs = sorted({
                    d["recipient_ref"]
                    for d in w.deliveries
                    if d["tenant_id"] == t
                    and d["notice_id"] == n["notice_id"]
                })
                if selects_deliv_refs:
                    rows.append((n["notice_id"], n["card_id"], snap_ref, proven_refs, all_deliv_refs))
                elif selects_card:
                    rows.append((n["notice_id"], n["card_id"], snap_ref, proven_refs))
                else:
                    rows.append((n["notice_id"], snap_ref, proven_refs))
            self._rows = rows
            return

        # ── ratify.py / apply.py / worker._terminal card queries ──
        if norm == "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s":
            t, c = _check_pg_uuid(params[0], label="t"), _check_pg_uuid(params[1], label="c")
            if t == w.session_tenant and c == w.card_id:
                self._rows = [(w.card_state.base.value,)]
            return
        if norm.startswith("SELECT card_id::text, base FROM spine.cards WHERE tenant_id = %s"):
            cs = w.card_state
            if (
                cs.base in (Base.ACTIVE, Base.RESOLVED_PENDING_PROOF)
                and cs.resolve is Resolve.VERIFIED_RESOLVED
                and cs.protect is Protect.PROTECT_COMPLETE
            ):
                self._rows = [(w.card_id, cs.base.value)]
            return
        if norm.startswith("SELECT base, resolve, protect, overlay, prior_terminal, stale_pending FROM spine.cards"):
            self.conn.card_lock_held = True
            cs = w.card_state
            self._rows = [(
                cs.base.value,
                cs.resolve.value,
                cs.protect.value,
                cs.overlay.value,
                cs.prior_terminal.value if cs.prior_terminal else None,
                cs.stale_pending,
            )]
            return
        if norm.startswith("SELECT audience_idx, status FROM spine.audiences"):
            self._rows = [(i, a.value) for i, a in enumerate(w.card_state.audiences)]
            return
        if norm.startswith("SELECT state, audience_idx FROM spine.notices"):
            self._rows = [(n.state.value, n.audience) for n in w.card_state.notices]
            return
        if norm.startswith("SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks"):
            self._rows = [(w.card_state.stale_pending,)]
            return
        if norm.startswith("SELECT pg_try_advisory_xact_lock_shared("):
            self._rows = [(True,)]
            return
        if norm.startswith("SELECT EXISTS (SELECT 1 FROM spine.intake_overflow"):
            self._rows = [(False,)]
            return
        if norm.startswith("SELECT overlay FROM spine.cards"):
            self._rows = [(w.card_state.overlay.value,)]
            return
        if norm.startswith("SELECT 1 FROM spine.reports"):
            self._rows = []
            return
        if norm.startswith("SELECT (EXISTS (SELECT 1 FROM spine.cards"):
            self._rows = [(False,)]
            return
        if norm.startswith("SELECT c.card_id::text, n.ask_id::text FROM spine.cards c JOIN LATERAL"):
            if (
                w.ask_state == "lapsed"
                and w.card_state.base is Base.ACTIVE
                and w.card_state.resolve is Resolve.WORK_DONE
                and w.card_state.protect is Protect.PROTECT_COMPLETE
            ):
                self._rows = [(w.card_id, "ffff0001-0000-4000-8000-000000000844")]
            return
        if norm.startswith("SELECT a.ask_id, a.card_id, a.report_id") and "FROM spine.ride_back_asks" in norm:
            if w.ask_state is not None:
                self._rows = [(
                    "ffff0001-0000-4000-8000-000000000844",
                    w.card_id,
                    w.card_id,
                    w.card_id,
                    "access.entrance",
                    w.ask_state,
                    None,
                    None,
                    FIXED_NOW,
                    FIXED_NOW,
                    "fake",
                    "token",
                )]
            return
        if norm.startswith("SELECT synthetic FROM spine.tenants"):
            self._rows = [(True,)]
            return
        if norm.startswith("SELECT enclosure_mode FROM spine.tenants"):
            self._rows = [("fictional",)]
            return
        if norm.startswith("WITH sealed_unconfessed AS ("):
            self._rows = [("quarantined", None, 0, None, 0)]
            return
        if norm.startswith("SELECT CASE WHEN payload->>'leaf_source' = 'machine'"):
            self._rows = []
            return
        if norm.startswith("SELECT payload->>'selection' FROM"):
            self._rows = []
            return
        if norm.startswith("UPDATE spine.cards SET") or norm.startswith("INSERT INTO spine.event_staging"):
            w.writes.append((norm, params))
            self.rowcount = 1
            if norm.startswith("UPDATE spine.cards SET base = %s"):
                w.card_state = CardState(
                    base=Base(params[0]),
                    resolve=Resolve(params[1]),
                    protect=Protect(params[2]),
                    overlay=Overlay(params[3]),
                    prior_terminal=Base(params[4]) if params[4] else None,
                    audiences=w.card_state.audiences,
                    notices=w.card_state.notices,
                    stale_pending=w.card_state.stale_pending,
                )
            return
        raise AssertionError(f"Unexpected SQL in _FakeCursor: {norm}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


def _mock_other_holds_helpers():
    return (
        mock.patch("packages.spine.console.holds.rest_holds", return_value=[]),
        mock.patch("packages.spine.console.holds.active_correction_holds", return_value=[]),
        mock.patch("packages.spine.console.holds.correction_holds", return_value=([], [])),
        mock.patch("packages.spine.console.holds.holds_rows", return_value=[]),
        mock.patch("packages.spine.console.holds.sms_only", return_value=False),
        mock.patch("packages.spine.console.holds.web_unrendered", return_value=None),
        mock.patch("packages.spine.console.holds.bare_appeal", return_value=False),
        mock.patch("packages.spine.console.holds.waiting_alarm_holds", return_value=False),
    )


def _unreadable_844_world(
    *,
    snapshot_value: object = "ex1r2-not-a-snapshot",
    base: Base = Base.TRIAGED,
    resolve: Resolve = Resolve.NONE,
    protect: Protect = Protect.NONE,
    prior_terminal: Base | None = None,
    ask_state: str | None = None,
) -> _WorldState:
    return _WorldState(
        card_state=CardState(
            base=base,
            resolve=resolve,
            protect=protect,
            prior_terminal=prior_terminal,
            audiences=(Aud.SERVED,),
            notices=(NoticeObj(Notice.DISPATCH_EXPIRED, 0),),
        ),
        notices=[{
            "tenant_id": T1,
            "notice_id": NOTICE_BAD,
            "card_id": CARD_1,
            "audience_idx": 0,
            "state": "dispatch_expired",
            "approval_id": APPROVAL_BAD,
        }],
        approvals={
            APPROVAL_BAD: {
                "tenant_id": T1,
                "card_id": CARD_1,
                "approver_ref": "dean-rivera",
                "artifact": {
                    "snapshot_id": snapshot_value,
                    "note": SECRET_ARTIFACT_MARKER,
                },
            },
        },
        deliveries=[{
            "tenant_id": T1,
            "delivery_id": DELIV_1,
            "notice_id": NOTICE_BAD,
            "recipient_ref": MEMBER_A,
            "channel": "sms",
            "state": "sending",
            "detail": None,
        }],
        ask_state=ask_state,
    )


def _readable_world(
    *,
    base: Base = Base.TRIAGED,
    resolve: Resolve = Resolve.NONE,
    protect: Protect = Protect.NONE,
    revoked_dep: bool = False,
    proven_reached: bool = False,
) -> _WorldState:
    return _WorldState(
        card_state=CardState(
            base=base,
            resolve=resolve,
            protect=protect,
            audiences=(Aud.SERVED,),
            notices=(NoticeObj(Notice.DISPATCH_EXPIRED, 0),),
        ),
        notices=[{
            "tenant_id": T1,
            "notice_id": NOTICE_GOOD,
            "card_id": CARD_1,
            "audience_idx": 0,
            "state": "dispatch_expired",
            "approval_id": APPROVAL_GOOD,
        }],
        approvals={
            APPROVAL_GOOD: {
                "tenant_id": T1,
                "card_id": CARD_1,
                "approver_ref": "dean-rivera",
                "artifact": {"snapshot_id": SNAP_GOOD},
            },
        },
        snapshots={
            SNAP_GOOD: {
                "tenant_id": T1,
                "card_id": CARD_1,
                "recipient_count": 1,
                "inclusion_traces": [
                    {"reason_refs": [REF_DEP if revoked_dep else REF_A], "high_need": revoked_dep},
                ],
            },
        },
        memberships={REF_A: (T1, MEMBER_A)},
        declared_deps={REF_DEP: (T1, MEMBER_B, revoked_dep)},
        deliveries=[{
            "tenant_id": T1,
            "delivery_id": DELIV_1,
            "notice_id": NOTICE_GOOD,
            "recipient_ref": MEMBER_B if revoked_dep else MEMBER_A,
            "channel": "sms",
            "state": "gateway_accepted" if proven_reached else "sending",
            "detail": None,
        }],
        proven_delivery_ids={NOTICE_GOOD: {DELIV_1}} if proven_reached else {},
    )


class Issue844ExactScenarioTest(unittest.TestCase):
    """Exact #844 scenario: clock-ended dispatch with `ex1r2-not-a-snapshot`."""

    def test_unreadable_dispatch_expired_is_named_on_holds_in_both_idle_and_intrans(self):
        for label, tx_status in (
            ("IDLE_repeatable_read", TransactionStatus.IDLE),
            ("INTRANS_single_cte", TransactionStatus.INTRANS),
        ):
            with self.subTest(mode=label):
                world = _unreadable_844_world()
                conn = _FakeConn(world, autocommit=False, initial_status=tx_status)
                patches = _mock_other_holds_helpers()
                for p in patches:
                    p.start()
                try:
                    got = read_holds(conn, tenant_id=T1, card_id=CARD_1)
                finally:
                    for p in patches:
                        p.stop()

                self.assertEqual(got.unserved, [])
                self.assertEqual(got.in_flight, [])
                self.assertEqual(len(got.unreadable_audience_holds), 1)
                h = got.unreadable_audience_holds[0]
                self.assertEqual(h.notice_id, NOTICE_BAD)
                self.assertEqual(h.audience_idx, 0)
                self.assertEqual(h.state, "dispatch_expired")
                self.assertEqual(h.reason, "signed_audience_unreadable")

                wire = json.dumps(got.model_dump(mode="json"))
                self.assertIn(NOTICE_BAD, wire)
                # Zero PII and zero raw artifact text in holds wire payload.
                self.assertNotIn("ex1r2-not-a-snapshot", wire)
                self.assertNotIn(SECRET_ARTIFACT_MARKER, wire)
                self.assertNotIn(MEMBER_A, wire)

                if tx_status is TransactionStatus.IDLE:
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                    self.assertEqual(
                        world.set_tx,
                        ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"],
                    )
                else:
                    # Bad snapshot pointer short-circuits in Python: 1 atomic CTE statement!
                    domain_sql = [
                        q for q, _ in world.queries
                        if "spine.current_tenant()" not in q
                    ]
                    self.assertEqual(len(domain_sql), 1)

    def test_dispose_not_campus_refuses_under_lock_preserves_nested_savepoint_and_leaks_no_uuid(self):
        world = _unreadable_844_world()
        conn = _FakeConn(world, autocommit=False, initial_status=TransactionStatus.IDLE)
        with conn.transaction():
            with self.assertRaises(ActionRefused) as caught:
                ratify_mod.dispose_not_campus(
                    conn,
                    tenant_id=T1,
                    card_id=CARD_1,
                    actor_ref="dean-rivera",
                    reason="a contractor's line, not ours",
                )
            # No-write savepoint must commit cleanly so outer card lock survives (#3163).
            self.assertTrue(conn.card_lock_held)
            self.assertIn("commit:savepoint", conn.tx_events)
            self.assertNotIn("rollback:savepoint", conn.tx_events)

        self.assertEqual(world.writes, [])
        self.assertEqual(world.card_state.base, Base.TRIAGED)
        self.assertEqual(caught.exception.holds, ("unreadable_audience",))
        msg = str(caught.exception)
        self.assertIn("signed_audience_unreadable", msg)
        for forbidden in (CARD_1, NOTICE_BAD, APPROVAL_BAD, "ex1r2-not-a-snapshot", SECRET_ARTIFACT_MARKER, MEMBER_A):
            self.assertNotIn(forbidden, msg)
        detail = console_api._a_refusal(caught.exception)
        self.assertIn("signed_audience_unreadable", detail)
        for forbidden in (CARD_1, NOTICE_BAD, APPROVAL_BAD, "ex1r2-not-a-snapshot", SECRET_ARTIFACT_MARKER, MEMBER_A):
            self.assertNotIn(forbidden, detail)

    def test_derive_unreached_records_error_without_leaking_artifact_and_sweeps_clean_sibling(self):
        world = _unreadable_844_world()
        world.notices.append({
            "tenant_id": T1,
            "notice_id": NOTICE_GOOD,
            "card_id": CARD_2,
            "audience_idx": 0,
            "state": "dispatch_expired",
            "approval_id": APPROVAL_GOOD,
        })
        world.approvals[APPROVAL_GOOD] = {
            "tenant_id": T1,
            "card_id": CARD_2,
            "approver_ref": "dean-rivera",
            "artifact": {"snapshot_id": SNAP_GOOD},
        }
        world.snapshots[SNAP_GOOD] = {
            "tenant_id": T1,
            "card_id": CARD_2,
            "recipient_count": 1,
            "inclusion_traces": [{"reason_refs": [REF_B], "high_need": False}],
        }
        world.memberships[REF_B] = (T1, MEMBER_B)
        conn = _FakeConn(world, autocommit=True)
        errors: list[dict] = []
        with self.assertLogs("packages.spine.notify.restore_reach", "ERROR") as logs:
            unreached = rr.derive_unreached(conn, tenant_id=T1, errors=errors)
        self.assertEqual(errors, [{"notice_id": NOTICE_BAD, "code": "signed_audience_unreadable"}])
        self.assertEqual(
            unreached,
            [{
                "notice_id": NOTICE_GOOD,
                "member_ref": MEMBER_B,
                "reason": "dispatch_expired",
                "high_need": False,
                "refused": None,
            }],
        )
        joined = "\n".join(logs.output)
        self.assertIn(NOTICE_BAD, joined)
        self.assertNotIn("ex1r2-not-a-snapshot", joined)
        self.assertNotIn(SECRET_ARTIFACT_MARKER, joined)


class Issue844ExhaustiveUnreadableMatrixTest(unittest.TestCase):
    """Every unreadable signed-audience and high_need shape fails closed with
    zero PG 22P02 cast errors."""

    def _assert_held(self, world: _WorldState, *, expected_reason: str, expect_no_snapshot_sql: bool = False):
        conn = _FakeConn(world, autocommit=False, initial_status=TransactionStatus.IDLE)
        with conn.cursor() as cur:
            got = rr.unreadable_dispatch_expired_holds(cur, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(
            got,
            [{
                "notice_id": NOTICE_BAD,
                "audience_idx": 0,
                "state": "dispatch_expired",
                "reason": expected_reason,
            }],
        )
        if expect_no_snapshot_sql:
            snap_sql = [q for q, _ in world.queries if "spine.impact_snapshots" in q]
            self.assertEqual(snap_sql, [])

        # Also verify read_holds surfaces the exact same hold.
        conn2 = _FakeConn(world, autocommit=False, initial_status=TransactionStatus.IDLE)
        patches = _mock_other_holds_helpers()
        for p in patches:
            p.start()
        try:
            ch = read_holds(conn2, tenant_id=T1, card_id=CARD_1)
        finally:
            for p in patches:
                p.stop()
        self.assertEqual(len(ch.unreadable_audience_holds), 1)
        self.assertEqual(ch.unreadable_audience_holds[0].notice_id, NOTICE_BAD)
        self.assertEqual(ch.unreadable_audience_holds[0].reason, expected_reason)

    def test_approval_and_snapshot_pointer_failure_modes(self):
        # 1. approval_id IS NULL
        w = _unreadable_844_world()
        w.notices[0]["approval_id"] = None
        self._assert_held(w, expected_reason="signed_audience_unreadable", expect_no_snapshot_sql=True)

        # 2. Missing approval row
        w = _unreadable_844_world()
        w.approvals.clear()
        self._assert_held(w, expected_reason="signed_audience_unreadable", expect_no_snapshot_sql=True)

        # 3. Cross-card approval splice (a.card_id != n.card_id)
        w = _unreadable_844_world(snapshot_value=SNAP_GOOD)
        w.approvals[APPROVAL_BAD]["card_id"] = CARD_2
        w.snapshots[SNAP_GOOD] = {
            "tenant_id": T1, "card_id": CARD_1, "recipient_count": 1,
            "inclusion_traces": [{"reason_refs": [REF_A], "high_need": False}],
        }
        w.memberships[REF_A] = (T1, MEMBER_A)
        self._assert_held(w, expected_reason="signed_audience_unreadable", expect_no_snapshot_sql=True)

        # 4. Non-object artifacts
        for bad_art in (None, [], "not-a-dict", 42, True):
            with self.subTest(artifact=bad_art):
                w = _unreadable_844_world()
                w.approvals[APPROVAL_BAD]["artifact"] = bad_art
                self._assert_held(w, expected_reason="signed_audience_unreadable", expect_no_snapshot_sql=True)

        # 5. Bad snapshot_id values (including urn:uuid:, whitespace, non-string, missing)
        for label, bad_sid in (
            ("missing_key", object()),
            ("none", None),
            ("empty", ""),
            ("garbage", "private-rr-fex-badread"),
            ("urn_uuid", f"urn:uuid:{SNAP_GOOD}"),
            ("whitespace_padded", f" {SNAP_GOOD} "),
            ("int_value", 12345),
            ("list_value", [SNAP_GOOD]),
        ):
            with self.subTest(snapshot_id=label):
                w = _unreadable_844_world()
                if label == "missing_key":
                    w.approvals[APPROVAL_BAD]["artifact"] = {"note": SECRET_ARTIFACT_MARKER}
                else:
                    w.approvals[APPROVAL_BAD]["artifact"] = {"snapshot_id": bad_sid}
                self._assert_held(w, expected_reason="signed_audience_unreadable", expect_no_snapshot_sql=True)

    def test_snapshot_row_traces_mirror_and_ghost_failure_modes(self):
        # 1. Missing impact_snapshots row
        w = _unreadable_844_world(snapshot_value=SNAP_MISSING)
        self._assert_held(w, expected_reason="signed_audience_unreadable")

        # 2. Cross-card impact_snapshots row
        w = _unreadable_844_world(snapshot_value=SNAP_BAD)
        w.snapshots[SNAP_BAD] = {
            "tenant_id": T1, "card_id": CARD_2, "recipient_count": 1,
            "inclusion_traces": [{"reason_refs": [REF_A], "high_need": False}],
        }
        w.memberships[REF_A] = (T1, MEMBER_A)
        self._assert_held(w, expected_reason="signed_audience_unreadable")

        # 3. Bad recipient_count or inclusion_traces shapes
        bad_snaps = [
            ("none_count", None, []),
            ("neg_count", -1, []),
            ("bool_count", True, []),
            ("traces_none", 1, None),
            ("traces_dict", 1, {"reason_refs": [REF_A]}),
            ("traces_empty_nonzero_count", 1, []),
            ("trace_not_dict", 1, ["bad"]),
            ("trace_null", 1, [None]),
            ("reason_refs_missing", 1, [{"high_need": False}]),
            ("reason_refs_null", 1, [{"reason_refs": None, "high_need": False}]),
            ("reason_refs_str", 1, [{"reason_refs": REF_A, "high_need": False}]),
            ("reason_refs_empty", 1, [{"reason_refs": [], "high_need": False}]),
            ("reason_refs_bad_uuid", 1, [{"reason_refs": ["not-a-uuid"], "high_need": False}]),
            ("reason_refs_urn_uuid", 1, [{"reason_refs": [f"urn:uuid:{REF_A}"], "high_need": False}]),
            ("reason_refs_non_str", 1, [{"reason_refs": [123], "high_need": False}]),
        ]
        for label, rcount, traces in bad_snaps:
            with self.subTest(shape=label):
                w = _unreadable_844_world(snapshot_value=SNAP_BAD)
                w.snapshots[SNAP_BAD] = {
                    "tenant_id": T1, "card_id": CARD_1,
                    "recipient_count": rcount, "inclusion_traces": traces,
                }
                self._assert_held(w, expected_reason="signed_audience_unreadable")

        # 4. Missing mirror row (all missing)
        w = _unreadable_844_world(snapshot_value=SNAP_BAD)
        w.snapshots[SNAP_BAD] = {
            "tenant_id": T1, "card_id": CARD_1, "recipient_count": 1,
            "inclusion_traces": [{"reason_refs": [REF_MISSING], "high_need": False}],
        }
        self._assert_held(w, expected_reason="signed_audience_unreadable")

        # 5. Partial mirror loss (2 signed people, only 1 membership survives)
        w = _unreadable_844_world(snapshot_value=SNAP_BAD)
        w.snapshots[SNAP_BAD] = {
            "tenant_id": T1, "card_id": CARD_1, "recipient_count": 2,
            "inclusion_traces": [
                {"reason_refs": [REF_A], "high_need": False},
                {"reason_refs": [REF_MISSING], "high_need": False},
            ],
        }
        w.memberships[REF_A] = (T1, MEMBER_A)
        self._assert_held(w, expected_reason="signed_audience_unreadable")

        # 6. Mirror row in OTHER tenant (tenant_id = T2)
        w = _unreadable_844_world(snapshot_value=SNAP_BAD)
        w.snapshots[SNAP_BAD] = {
            "tenant_id": T1, "card_id": CARD_1, "recipient_count": 1,
            "inclusion_traces": [{"reason_refs": [REF_A], "high_need": False}],
        }
        w.memberships[REF_A] = (T2, MEMBER_A)
        self._assert_held(w, expected_reason="signed_audience_unreadable")

        # 7. Ghost delivery row on 0-recipient snapshot
        w = _unreadable_844_world(snapshot_value=SNAP_BAD)
        w.snapshots[SNAP_BAD] = {
            "tenant_id": T1, "card_id": CARD_1, "recipient_count": 0,
            "inclusion_traces": [],
        }
        self._assert_held(w, expected_reason="signed_audience_unreadable")

        # 8. Ghost delivery row alongside valid signed person
        w = _unreadable_844_world(snapshot_value=SNAP_BAD)
        w.snapshots[SNAP_BAD] = {
            "tenant_id": T1, "card_id": CARD_1, "recipient_count": 1,
            "inclusion_traces": [{"reason_refs": [REF_A], "high_need": False}],
        }
        w.memberships[REF_A] = (T1, MEMBER_A)
        w.deliveries.append({
            "tenant_id": T1, "delivery_id": DELIV_2, "notice_id": NOTICE_BAD,
            "recipient_ref": MEMBER_GHOST, "channel": "sms", "state": "sending", "detail": None,
        })
        self._assert_held(w, expected_reason="signed_audience_unreadable")

    def test_high_need_unreadable_failure_modes(self):
        for label, trace in (
            ("bad_boolean_string", {"reason_refs": [REF_A], "high_need": "private-rr-fex-badbool"}),
            ("missing_high_need", {"reason_refs": [REF_A]}),
            ("null_high_need", {"reason_refs": [REF_A], "high_need": None}),
            ("int_high_need", {"reason_refs": [REF_A], "high_need": 1}),
            ("string_true_high_need", {"reason_refs": [REF_A], "high_need": "true"}),
        ):
            with self.subTest(high_need=label):
                w = _unreadable_844_world(snapshot_value=SNAP_BAD)
                w.snapshots[SNAP_BAD] = {
                    "tenant_id": T1, "card_id": CARD_1, "recipient_count": 1,
                    "inclusion_traces": [trace],
                }
                w.memberships[REF_A] = (T1, MEMBER_A)
                self._assert_held(w, expected_reason="high_need_unreadable")


class Issue844CleanNegativeControlsTest(unittest.TestCase):
    """Readable `dispatch_expired` notices and non-`dispatch_expired` notices
    must NEVER be falsely held."""

    def test_readable_dispatch_expired_not_held_and_not_campus_succeeds(self):
        for label, kw in (
            ("unreached_ordinary", {"revoked_dep": False, "proven_reached": False}),
            ("revoked_declared_dep", {"revoked_dep": True, "proven_reached": False}),
            ("proven_reached_at_end", {"revoked_dep": False, "proven_reached": True}),
        ):
            with self.subTest(case=label):
                w = _readable_world(**kw)
                conn = _FakeConn(w, autocommit=False, initial_status=TransactionStatus.IDLE)
                patches = _mock_other_holds_helpers()
                for p in patches:
                    p.start()
                try:
                    got = read_holds(conn, tenant_id=T1, card_id=CARD_1)
                finally:
                    for p in patches:
                        p.stop()
                self.assertEqual(got.unreadable_audience_holds, [])
                self.assertEqual(got.in_flight, [])

                conn2 = _FakeConn(w, autocommit=False, initial_status=TransactionStatus.IDLE)
                ratify_mod.dispose_not_campus(
                    conn2,
                    tenant_id=T1,
                    card_id=CARD_1,
                    actor_ref="dean-rivera",
                    reason="not campus property",
                )
                self.assertEqual(w.card_state.base, Base.CLOSED_NOT_CAMPUS)
                self.assertEqual(len(w.writes), 2)

    def test_legitimate_zero_recipient_dispatch_expired_is_readable(self):
        w = _WorldState(
            card_state=CardState(
                base=Base.TRIAGED,
                audiences=(Aud.SERVED,),
                notices=(NoticeObj(Notice.DISPATCH_EXPIRED, 0),),
            ),
            notices=[{
                "tenant_id": T1, "notice_id": NOTICE_GOOD, "card_id": CARD_1,
                "audience_idx": 0, "state": "dispatch_expired", "approval_id": APPROVAL_GOOD,
            }],
            approvals={
                APPROVAL_GOOD: {
                    "tenant_id": T1, "card_id": CARD_1,
                    "approver_ref": "dean-rivera", "artifact": {"snapshot_id": SNAP_GOOD},
                },
            },
            snapshots={
                SNAP_GOOD: {
                    "tenant_id": T1, "card_id": CARD_1,
                    "recipient_count": 0, "inclusion_traces": [],
                },
            },
            deliveries=[],
        )
        conn = _FakeConn(w, autocommit=False, initial_status=TransactionStatus.IDLE)
        with conn.cursor() as cur:
            self.assertEqual(
                rr.unreadable_dispatch_expired_holds(cur, tenant_id=T1, card_id=CARD_1),
                [],
            )

    def test_non_dispatch_expired_states_not_flagged_by_unreadable_audience_holds(self):
        for state in (
            "draft", "pending_approval", "approved", "dispatching",
            "notice_active", "withdrawn", "rejected", "notice_resolved", "expired",
        ):
            with self.subTest(state=state):
                w = _WorldState(
                    card_state=CardState(base=Base.ACTIVE),
                    notices=[{
                        "tenant_id": T1, "notice_id": NOTICE_OTHER, "card_id": CARD_1,
                        "audience_idx": 0, "state": state, "approval_id": None,
                    }],
                )
                conn = _FakeConn(w, autocommit=False, initial_status=TransactionStatus.IDLE)
                with conn.cursor() as cur:
                    self.assertEqual(
                        rr.unreadable_dispatch_expired_holds(cur, tenant_id=T1, card_id=CARD_1),
                        [],
                    )

    def test_mixed_readable_and_unreadable_dispatch_expired_names_only_unreadable(self):
        w = _unreadable_844_world()
        w.card_state = CardState(
            base=Base.TRIAGED,
            audiences=(Aud.SERVED, Aud.SERVED),
            notices=(
                NoticeObj(Notice.DISPATCH_EXPIRED, 0),
                NoticeObj(Notice.DISPATCH_EXPIRED, 1),
            ),
        )
        w.notices.append({
            "tenant_id": T1, "notice_id": NOTICE_GOOD, "card_id": CARD_1,
            "audience_idx": 1, "state": "dispatch_expired", "approval_id": APPROVAL_GOOD,
        })
        w.approvals[APPROVAL_GOOD] = {
            "tenant_id": T1, "card_id": CARD_1,
            "approver_ref": "dean-rivera", "artifact": {"snapshot_id": SNAP_GOOD},
        }
        w.snapshots[SNAP_GOOD] = {
            "tenant_id": T1, "card_id": CARD_1, "recipient_count": 1,
            "inclusion_traces": [{"reason_refs": [REF_B], "high_need": False}],
        }
        w.memberships[REF_B] = (T1, MEMBER_B)
        conn = _FakeConn(w, autocommit=False, initial_status=TransactionStatus.IDLE)
        patches = _mock_other_holds_helpers()
        for p in patches:
            p.start()
        try:
            got = read_holds(conn, tenant_id=T1, card_id=CARD_1)
        finally:
            for p in patches:
                p.stop()
        self.assertEqual([h.notice_id for h in got.unreadable_audience_holds], [NOTICE_BAD])


class Issue844AllTerminalPathsAndWorkerTest(unittest.TestCase):
    """Every terminal transition in `route/apply.py` and `worker._terminal` is
    blocked under card lock when an unreadable `dispatch_expired` notice stands;
    non-closing transitions and cards with no `dispatch_expired` notices stay
    unaffected."""

    def test_every_terminal_action_in_commit_action_is_refused_without_calling_payload(self):
        cases = [
            ("early_not_campus", Base.TRIAGED, Resolve.NONE, Protect.NONE, None),
            ("late_not_campus", Base.ACTIVE, Resolve.OWNER_ASSIGNED, Protect.GUIDING, None),
            ("merge", Base.ACTIVE, Resolve.OWNER_ASSIGNED, Protect.GUIDING, None),
            ("resolve_pending_proof", Base.ACTIVE, Resolve.VERIFIED_RESOLVED, Protect.PROTECT_COMPLETE, None),
            ("seal_proof", Base.RESOLVED_PENDING_PROOF, Resolve.VERIFIED_RESOLVED, Protect.PROTECT_COMPLETE, None),
            ("close_unverified", Base.ACTIVE, Resolve.WORK_DONE, Protect.PROTECT_COMPLETE, None),
            ("reterminalize", Base.REOPENED_FOR_CORRECTION, Resolve.VERIFIED_RESOLVED, Protect.PROTECT_COMPLETE, Base.RESOLVED),
        ]
        for action, base, resolve, protect, prior in cases:
            with self.subTest(action=action):
                w = _unreadable_844_world(
                    base=base, resolve=resolve, protect=protect, prior_terminal=prior,
                )
                conn = _FakeConn(w, autocommit=False, initial_status=TransactionStatus.IDLE)
                payload_called = []

                def _boom_payload(_card):
                    payload_called.append(True)
                    return {"_actor": {"type": "human", "ref": "dean-rivera"}}

                with self.assertRaises(ActionRefused) as caught:
                    apply_mod.commit_action(
                        conn, T1, CARD_1, action,
                        None if action == "resolve_pending_proof" else _boom_payload,
                    )
                self.assertEqual(caught.exception.holds, ("unreadable_audience",))
                self.assertEqual(w.writes, [])
                self.assertEqual(payload_called, [])

    def test_non_closing_actions_remain_allowed_and_cards_without_dispatch_expired_skip_sql(self):
        # Non-closing action on card WITH unreadable dispatch_expired still succeeds!
        w = _unreadable_844_world(base=Base.TRIAGED)
        conn = _FakeConn(w, autocommit=False, initial_status=TransactionStatus.IDLE)
        after = apply_mod.commit_action(
            conn, T1, CARD_1, "operator_ratify",
            {"_actor": {"type": "human", "ref": "dean-rivera"}},
            expect_base="triaged",
            literal="claim.ratified",
        )
        self.assertEqual(after.base, Base.TRIAGED)
        self.assertEqual(len(w.writes), 2)
        # Zero unreadable-audience lookup SQL ran for non-closing action!
        self.assertFalse(any("dispatch_expired" in q for q, _ in w.queries))

        # Closing action on card WITHOUT any dispatch_expired notice runs zero extra SQL!
        w_clean = _WorldState(
            card_state=CardState(base=Base.TRIAGED, audiences=(), notices=()),
        )
        conn_clean = _FakeConn(w_clean, autocommit=False, initial_status=TransactionStatus.IDLE)
        after_clean = apply_mod.commit_action(
            conn_clean, T1, CARD_1, "early_not_campus",
            {"_actor": {"type": "human", "ref": "dean-rivera"}},
            expect_base="triaged",
        )
        self.assertEqual(after_clean.base, Base.CLOSED_NOT_CAMPUS)
        self.assertFalse(any("dispatch_expired" in q for q, _ in w_clean.queries))

    @classmethod
    def _ca_pem(cls) -> bytes:
        if not hasattr(cls, "_cached_ca_pem"):
            from packages.spine.tests.local_tsa import (
                _generate_local_tsa,
            )
            tsa_dir = tempfile.mkdtemp(prefix="libration-844-")
            cls.addClassCleanup(shutil.rmtree, tsa_dir, True)
            _generate_local_tsa(tsa_dir)
            cls._cached_ca_pem = pathlib.Path(tsa_dir, "ca.crt").read_bytes()
        return cls._cached_ca_pem

    def test_worker_terminal_holds_unreadable_dispatch_expired_on_all_three_paths(self):
        for label, base, resolve, ask_state in (
            ("resolve_pending_proof", Base.ACTIVE, Resolve.VERIFIED_RESOLVED, None),
            ("seal_proof", Base.RESOLVED_PENDING_PROOF, Resolve.VERIFIED_RESOLVED, None),
            ("close_unverified", Base.ACTIVE, Resolve.WORK_DONE, "lapsed"),
        ):
            with self.subTest(path=label):
                w = _unreadable_844_world(
                    base=base, resolve=resolve, protect=Protect.PROTECT_COMPLETE,
                    ask_state=ask_state,
                )
                conn = _FakeConn(w, autocommit=False, initial_status=TransactionStatus.IDLE)
                with (
                    mock.patch.object(worker, "complete_recalls", return_value=0),
                    mock.patch.object(worker, "_corrected", return_value={}),
                    mock.patch.object(worker, "_verdict_errors", return_value=[]),
                    mock.patch.object(worker, "rest_holds", return_value=[]),
                    mock.patch.object(worker, "_seal", return_value={}),
                    mock.patch.object(
                        worker,
                        "verify_export_for_terminal_seal",
                        return_value=(worker.VerifyResult(True, None, "GREEN"), "0" * 64, set()),
                    ),
                    mock.patch.object(worker, "_checkpoint_over", return_value="fictional-cp"),
                ):
                    out = worker._terminal(
                        conn, tenant_id=T1, sign=lambda v: v, trusted_ca_pem=self._ca_pem(),
                    )
                self.assertEqual(out["resolved"], 0)
                self.assertEqual(out.get("closed", 0), 0)
                self.assertEqual(w.writes, [])
                self.assertEqual(len(out["held"]), 1)
                self.assertEqual(out["held"][0]["card_id"], CARD_1)
                self.assertEqual(out["held"][0]["layer"], "unreadable_audience")
                self.assertIn("signed_audience_unreadable", out["held"][0]["detail"])


class Issue844SecurityTenancySchemaAndMarkTest(unittest.TestCase):
    """Strict tenancy, RLS SQL predicates, Pydantic schema, Holds.tsx parity,
    and #844 EXPECTED_FAILURE mark removal."""

    def test_tenancy_and_hostile_input_hardening(self):
        # Cross-tenant session mismatch refused before reading notices!
        w_mismatch = _unreadable_844_world()
        w_mismatch.session_tenant = T2
        conn = _FakeConn(w_mismatch, autocommit=False, initial_status=TransactionStatus.IDLE)
        with conn.cursor() as cur:
            with self.assertRaises(ValueError):
                rr.unreadable_dispatch_expired_holds(cur, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(
            [q for q, _ in w_mismatch.queries],
            ["SELECT spine.current_tenant()"],
        )

        # EvilStr / EvilUUID / HostileRepr / urn:uuid: rejected without invoking __repr__!
        w_ok = _unreadable_844_world()
        conn2 = _FakeConn(w_ok, autocommit=False, initial_status=TransactionStatus.IDLE)
        with conn2.cursor() as cur:
            for bad_t in (_EvilStr(T1, T2), _EvilUUID(T1, T2), _HostileReprStr(T1), f"urn:uuid:{T1}"):
                with self.assertRaises(ValueError):
                    rr.unreadable_dispatch_expired_holds(cur, tenant_id=bad_t, card_id=CARD_1)
            for bad_c in (_EvilStr(CARD_1, CARD_2), _EvilUUID(CARD_1, CARD_2), _HostileReprStr(CARD_1), f"urn:uuid:{CARD_1}"):
                with self.assertRaises(ValueError):
                    rr.unreadable_dispatch_expired_holds(cur, tenant_id=T1, card_id=bad_c)

    def test_every_sql_query_is_tenant_scoped_and_spine_app_rls_safe(self):
        # Drive full deep path (valid snapshot -> mirror -> deliveries) so every SQL runs.
        w = _readable_world()
        conn = _FakeConn(w, autocommit=False, initial_status=TransactionStatus.IDLE)
        with conn.cursor() as cur:
            self.assertEqual(
                rr.unreadable_dispatch_expired_holds(cur, tenant_id=T1, card_id=CARD_1),
                [],
            )
        domain_sql = [q for q, _ in w.queries if "spine.current_tenant()" not in q]
        self.assertGreaterEqual(len(domain_sql), 4)
        for q in domain_sql:
            low = q.lower()
            self.assertIn("tenant_id", low, f"Missing tenant_id predicate: {q}")
            self.assertNotIn("pg_catalog", low)
            self.assertNotIn("pg_stat", low)
            if "spine.approvals" in low:
                self.assertIn("a.card_id = n.card_id", low)

    def test_pydantic_models_forbid_extra_and_default_empty(self):
        h = CardHolds(card_id=CARD_1, overlay="none", unserved=[], in_flight=[], open_tasks=[])
        self.assertEqual(h.unreadable_audience_holds, [])
        with self.assertRaises(ValidationError):
            holds_mod.UnreadableAudienceHold(
                notice_id=NOTICE_BAD,
                audience_idx=0,
                state="dispatch_expired",
                reason="signed_audience_unreadable",
                member_ref=MEMBER_A,
            )

    def test_holds_tsx_validates_and_renders_unreadable_audience_holds_and_silences_calm(self):
        src = (REPO_ROOT / "web/src/console/Holds.tsx").read_text(encoding="utf-8")
        self.assertIn("export type UnreadableAudienceHold", src)
        self.assertIn("unreadable_audience_holds?: UnreadableAudienceHold[]", src)
        self.assertIn("function isUnreadableAudienceHold", src)
        self.assertIn("got.unreadable_audience_holds", src)
        self.assertIn("unreadableHolds.length === 0", src)
        self.assertIn("UnreadableAudienceHoldRow", src)

    def test_require_canonical_uuid_safe_rejects_uninitialized_uuid(self):
        import uuid as _uuid
        from packages.spine.notify import restore_reach as _rr
        forged = object.__new__(_uuid.UUID)
        with self.assertRaises(ValueError):
            _rr._require_canonical_uuid_safe(forged, field="notice_id")

    def test_issue_844_expected_failure_mark_is_lifted(self):
        target = REPO_ROOT / "packages/spine/tests/test_dispatch_expiry_reach_attack_r2.py"
        src = target.read_text(encoding="utf-8")
        tree = ast.parse(src, filename=str(target))
        method = None
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                for item in node.body:
                    if (
                        isinstance(item, ast.FunctionDef)
                        and item.name
                        == "test_an_unreadable_signed_audience_is_not_closed_over_with_nobody_tasked_and_nobody_told"
                    ):
                        method = item
                        break
        self.assertIsNotNone(method, "Expected #844 witness method to exist")
        assert method is not None
        decorators = [ast.unparse(d) for d in method.decorator_list]
        self.assertFalse(
            any("expectedFailure" in d for d in decorators),
            f"#844 @unittest.expectedFailure mark must be lifted: {decorators}",
        )
        doc = ast.get_docstring(method) or ""
        self.assertNotIn("EXPECTED_FAILURE:", doc)
        self.assertNotIn("EXPECTED_FAILURE_PATH:", doc)


class Issue844Round3ParityAndGuardTest(unittest.TestCase):
    """Round 3 red-first zero-DB unit tests for #844 parity & guard precision."""

    def test_unknown_suppression_reason_in_unreadable_audience_reasons(self):
        self.assertIn("unknown_suppression_reason", rr.UNREADABLE_AUDIENCE_REASONS)

    def test_evaluate_holds_flags_unknown_and_null_suppression_on_unreached_signed(self):
        for label, detail in (("unknown_word", "unknown_word"), ("coalesced_null", None)):
            with self.subTest(detail=label):
                w = _readable_world()
                w.deliveries = [{
                    "tenant_id": T1,
                    "delivery_id": DELIV_1,
                    "notice_id": NOTICE_GOOD,
                    "recipient_ref": MEMBER_A,
                    "channel": "sms",
                    "state": "endpoint_suppressed",
                    "detail": detail,
                }]
                conn = _FakeConn(w, autocommit=False, initial_status=TransactionStatus.IDLE)
                with conn.cursor() as cur:
                    holds = rr.evaluate_dispatch_expired_unreadable_holds(
                        cur,
                        tenant_id=T1,
                        card_id=CARD_1,
                        expired_notices=[(NOTICE_GOOD, 0, {"snapshot_id": SNAP_GOOD})],
                    )
                self.assertEqual(
                    holds,
                    [{
                        "notice_id": NOTICE_GOOD,
                        "audience_idx": 0,
                        "state": "dispatch_expired",
                        "reason": "unknown_suppression_reason",
                    }],
                )

    def test_unknown_suppression_precedence_and_reached_or_withdrawn_exemption(self):
        # 1. Both unknown suppression on unreached_signed AND invalid high_need ->
        #    unknown_suppression_reason wins (matching derive_unreached).
        w_both = _readable_world()
        w_both.snapshots[SNAP_GOOD]["inclusion_traces"] = [
            {"reason_refs": [REF_A], "high_need": "corrupt-bool"},
        ]
        w_both.deliveries = [{
            "tenant_id": T1,
            "delivery_id": DELIV_1,
            "notice_id": NOTICE_GOOD,
            "recipient_ref": MEMBER_A,
            "channel": "sms",
            "state": "endpoint_suppressed",
            "detail": "unknown_word",
        }]
        conn_both = _FakeConn(w_both, autocommit=False, initial_status=TransactionStatus.IDLE)
        with conn_both.cursor() as cur:
            holds_both = rr.evaluate_dispatch_expired_unreadable_holds(
                cur,
                tenant_id=T1,
                card_id=CARD_1,
                expired_notices=[(NOTICE_GOOD, 0, {"snapshot_id": SNAP_GOOD})],
            )
        self.assertEqual(
            holds_both,
            [{
                "notice_id": NOTICE_GOOD,
                "audience_idx": 0,
                "state": "dispatch_expired",
                "reason": "unknown_suppression_reason",
            }],
        )

        # 2. Only reached_at_end recipient has unknown suppression -> NO hold.
        w_reached = _readable_world(proven_reached=True)
        w_reached.deliveries.append({
            "tenant_id": T1,
            "delivery_id": DELIV_2,
            "notice_id": NOTICE_GOOD,
            "recipient_ref": MEMBER_A,
            "channel": "email",
            "state": "endpoint_suppressed",
            "detail": "unknown_word",
        })
        conn_reached = _FakeConn(w_reached, autocommit=False, initial_status=TransactionStatus.IDLE)
        with conn_reached.cursor() as cur:
            self.assertEqual(
                rr.evaluate_dispatch_expired_unreadable_holds(
                    cur,
                    tenant_id=T1,
                    card_id=CARD_1,
                    expired_notices=[(NOTICE_GOOD, 0, {"snapshot_id": SNAP_GOOD})],
                ),
                [],
            )

        # 3. Only withdrawn (revoked dep) recipient has unknown suppression -> NO hold.
        w_withdrawn = _readable_world(revoked_dep=True)
        w_withdrawn.deliveries = [{
            "tenant_id": T1,
            "delivery_id": DELIV_1,
            "notice_id": NOTICE_GOOD,
            "recipient_ref": MEMBER_B,
            "channel": "sms",
            "state": "endpoint_suppressed",
            "detail": "unknown_word",
        }]
        conn_withdrawn = _FakeConn(w_withdrawn, autocommit=False, initial_status=TransactionStatus.IDLE)
        with conn_withdrawn.cursor() as cur:
            self.assertEqual(
                rr.evaluate_dispatch_expired_unreadable_holds(
                    cur,
                    tenant_id=T1,
                    card_id=CARD_1,
                    expired_notices=[(NOTICE_GOOD, 0, {"snapshot_id": SNAP_GOOD})],
                ),
                [],
            )

    def test_derive_unreached_rejects_non_boolean_high_need_before_high_need_sql(self):
        for label, bad_hn in (
            ("none", None),
            ("str_true", "true"),
            ("str_false", "false"),
            ("int_0", 0),
            ("int_1", 1),
            ("corrupt_bool", "corrupt-bool"),
        ):
            with self.subTest(high_need=label):
                w = _unreadable_844_world(snapshot_value=SNAP_BAD)
                w.snapshots[SNAP_BAD] = {
                    "tenant_id": T1,
                    "card_id": CARD_1,
                    "recipient_count": 1,
                    "inclusion_traces": [{"reason_refs": [REF_A], "high_need": bad_hn}],
                }
                w.memberships[REF_A] = (T1, MEMBER_A)
                w.notices.append({
                    "tenant_id": T1,
                    "notice_id": NOTICE_GOOD,
                    "card_id": CARD_2,
                    "audience_idx": 0,
                    "state": "dispatch_expired",
                    "approval_id": APPROVAL_GOOD,
                })
                w.approvals[APPROVAL_GOOD] = {
                    "tenant_id": T1,
                    "card_id": CARD_2,
                    "approver_ref": "dean-rivera",
                    "artifact": {"snapshot_id": SNAP_GOOD},
                }
                w.snapshots[SNAP_GOOD] = {
                    "tenant_id": T1,
                    "card_id": CARD_2,
                    "recipient_count": 1,
                    "inclusion_traces": [{"reason_refs": [REF_B], "high_need": False}],
                }
                w.memberships[REF_B] = (T1, MEMBER_B)

                # Single-notice call: raises UnclassifiablePerson BEFORE _high_need SQL.
                conn_single = _FakeConn(w, autocommit=False, initial_status=TransactionStatus.IDLE)
                with self.assertRaises(rr.UnclassifiablePerson):
                    rr.derive_unreached(conn_single, tenant_id=T1, notice_id=NOTICE_BAD)
                high_need_sql_single = [
                    q for q, p in w.queries
                    if "jsonb_array_elements(s.inclusion_traces)" in q
                    and isinstance(p, dict) and p.get("n") == NOTICE_BAD
                ]
                self.assertEqual(high_need_sql_single, [])

                # Campus sweep: records code=high_need_unreadable, refuses candidates
                # without touching _high_need SQL for NOTICE_BAD, returns clean sibling.
                w.queries.clear()
                conn_sweep = _FakeConn(w, autocommit=False, initial_status=TransactionStatus.IDLE)
                errors: list[dict] = []
                with self.assertLogs("packages.spine.notify.restore_reach", "ERROR"):
                    out = rr.derive_unreached(conn_sweep, tenant_id=T1, errors=errors)
                self.assertEqual(errors, [{"notice_id": NOTICE_BAD, "code": "high_need_unreadable"}])
                by_notice = {row["notice_id"]: row for row in out}
                self.assertIn(NOTICE_BAD, by_notice)
                self.assertIsNone(by_notice[NOTICE_BAD]["reason"])
                self.assertIsNone(by_notice[NOTICE_BAD]["high_need"])
                self.assertIsNotNone(by_notice[NOTICE_BAD]["refused"])
                self.assertEqual(
                    by_notice[NOTICE_GOOD],
                    {
                        "notice_id": NOTICE_GOOD,
                        "member_ref": MEMBER_B,
                        "reason": "dispatch_expired",
                        "high_need": False,
                        "refused": None,
                    },
                )
                high_need_sql_bad = [
                    q for q, p in w.queries
                    if "jsonb_array_elements(s.inclusion_traces)" in q
                    and isinstance(p, dict) and p.get("n") == NOTICE_BAD
                ]
                self.assertEqual(high_need_sql_bad, [])

    def test_derive_unreached_emits_signed_audience_unreadable_for_per_trace_and_ghosts(self):
        # (a) Per-trace unresolvable ref (len(signed) == recipient_count == 1,
        #     but second trace resolves to nobody).
        w_trace = _unreadable_844_world(snapshot_value=SNAP_BAD)
        w_trace.snapshots[SNAP_BAD] = {
            "tenant_id": T1,
            "card_id": CARD_1,
            "recipient_count": 1,
            "inclusion_traces": [
                {"reason_refs": [REF_A], "high_need": False},
                {"reason_refs": [REF_MISSING], "high_need": False},
            ],
        }
        w_trace.memberships[REF_A] = (T1, MEMBER_A)

        # (b) 0-recipient ghost delivery row.
        w_zero_ghost = _unreadable_844_world(snapshot_value=SNAP_BAD)
        w_zero_ghost.snapshots[SNAP_BAD] = {
            "tenant_id": T1,
            "card_id": CARD_1,
            "recipient_count": 0,
            "inclusion_traces": [],
        }

        # (c) Unsigned-recipient ghost delivery row alongside valid signed person.
        w_unsigned_ghost = _unreadable_844_world(snapshot_value=SNAP_BAD)
        w_unsigned_ghost.snapshots[SNAP_BAD] = {
            "tenant_id": T1,
            "card_id": CARD_1,
            "recipient_count": 1,
            "inclusion_traces": [{"reason_refs": [REF_A], "high_need": False}],
        }
        w_unsigned_ghost.memberships[REF_A] = (T1, MEMBER_A)
        w_unsigned_ghost.deliveries.append({
            "tenant_id": T1,
            "delivery_id": DELIV_2,
            "notice_id": NOTICE_BAD,
            "recipient_ref": MEMBER_GHOST,
            "channel": "sms",
            "state": "sending",
            "detail": None,
        })

        for label, world in (
            ("per_trace_unresolvable", w_trace),
            ("zero_recipient_ghost", w_zero_ghost),
            ("unsigned_recipient_ghost", w_unsigned_ghost),
        ):
            with self.subTest(case=label):
                conn = _FakeConn(world, autocommit=True)
                errors: list[dict] = []
                with self.assertLogs("packages.spine.notify.restore_reach", "ERROR"):
                    out = rr.derive_unreached(conn, tenant_id=T1, errors=errors)
                self.assertEqual(
                    errors,
                    [{"notice_id": NOTICE_BAD, "code": "signed_audience_unreadable"}],
                )
                self.assertEqual(out, [])

    def test_overlay_engage_on_resolved_pending_proof_with_unreadable_dispatch_expired_allowed(self):
        w = _unreadable_844_world(
            base=Base.RESOLVED_PENDING_PROOF,
            resolve=Resolve.VERIFIED_RESOLVED,
            protect=Protect.PROTECT_COMPLETE,
        )
        conn = _FakeConn(w, autocommit=False, initial_status=TransactionStatus.IDLE)
        after = apply_mod.commit_action(
            conn,
            T1,
            CARD_1,
            "overlay_engage",
            {"_actor": {"type": "system_job", "ref": "tripwire"}},
            expect_base="resolved_pending_proof",
        )
        self.assertEqual(after.base, Base.RESOLVED_PENDING_PROOF)
        self.assertEqual(after.overlay, Overlay.ENGAGED)
        self.assertEqual(len(w.writes), 2)
        self.assertFalse(any("dispatch_expired" in q for q, _ in w.queries))

    def test_direct_high_need_uses_jsonb_typeof_boolean_guard_without_22p02(self):
        for label, bad_hn in (
            ("none", None),
            ("str_true", "true"),
            ("str_false", "false"),
            ("int_0", 0),
            ("int_1", 1),
            ("corrupt_bool", "corrupt-bool"),
        ):
            with self.subTest(high_need=label):
                w = _unreadable_844_world(snapshot_value=SNAP_BAD)
                w.notices[0]["state"] = "notice_active"
                w.snapshots[SNAP_BAD] = {
                    "tenant_id": T1,
                    "card_id": CARD_1,
                    "recipient_count": 1,
                    "inclusion_traces": [{"reason_refs": [REF_A], "high_need": bad_hn}],
                }
                w.memberships[REF_A] = (T1, MEMBER_A)
                conn = _FakeConn(w, autocommit=False, initial_status=TransactionStatus.INTRANS)
                with conn.cursor() as cur:
                    with self.assertRaises(rr.UnclassifiablePerson):
                        rr._high_need(cur, T1, NOTICE_BAD, {MEMBER_A})
                self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)
                self.assertTrue(
                    any("jsonb_typeof(t->'high_need') = 'boolean'" in q for q, _ in w.queries),
                    "Expected _high_need SQL to guard casts with jsonb_typeof = 'boolean'",
                )

    def test_derive_unreached_preserves_send_seam_boundary_between_reads(self):
        import sys
        import types
        from unittest import mock
        from packages.spine.notify import send as send_mod

        w = _unreadable_844_world(snapshot_value=SNAP_BAD)
        w.snapshots[SNAP_BAD] = {
            "tenant_id": T1,
            "card_id": CARD_1,
            "recipient_count": 1,
            "inclusion_traces": [{"reason_refs": [REF_A], "high_need": False}],
        }
        w.memberships[REF_A] = (T1, MEMBER_A)
        queries_at_seam: list[str] = []

        class _SendSeam(types.ModuleType):
            def __init__(self, real):
                super().__init__(real.__name__)
                self._real = real
                self._fired = False

            def __getattr__(self, name):
                if name == "_signed_audience" and not self._fired:
                    self._fired = True
                    queries_at_seam.extend(q for q, _ in w.queries)
                return getattr(self._real, name)

        seam = _SendSeam(send_mod)
        conn = _FakeConn(w, autocommit=True)
        with mock.patch.dict(sys.modules, {"packages.spine.notify.send": seam}):
            rr.derive_unreached(conn, tenant_id=T1)

        self.assertTrue(
            seam._fired,
            "derive_unreached must resolve packages.spine.notify.send._signed_audience "
            "between read-1 and read-2 so test_dispatch_expiry_attack_r6._SendSeam fires",
        )
        self.assertTrue(
            any("FROM spine.delivery_projections d" in q and "GROUP BY d.notice_id, d.recipient_ref" in q for q in queries_at_seam),
            f"Expected read-1 before _SendSeam, got {queries_at_seam!r}",
        )
        self.assertFalse(
            any("n.state = 'dispatch_expired'" in q for q in queries_at_seam),
            f"Expected read-2 strictly after _SendSeam, got {queries_at_seam!r}",
        )
        self.assertTrue(
            any("n.state = 'dispatch_expired'" in q for q, _ in w.queries),
            "Expected read-2 to execute after _SendSeam",
        )


if __name__ == "__main__":
    unittest.main()
