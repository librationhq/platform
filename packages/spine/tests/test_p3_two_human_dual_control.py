"""Phase 3 [P0] Two-Human Dual Control for Gravest Powers — zero-DB unit & contract tests.

Drives `packages.spine.dual_control` through its public entry points with an
explicit injected clock (never wall clock) and a faithful in-memory database
double implementing `spine.operators`, `spine.operator_roles`,
`spine.dual_control_requests`, `spine.current_tenant()`, and per-row
`SELECT ... FOR UPDATE` locking.

Covers:
  - All four gravest powers: `over_cap_send`, `structural_graph_edit`,
    `bulk_person_export`, `privileged_capability_grant`
  - Strict distinct-actor enforcement (direct, case, NFKC fullwidth,
    handle-vs-UUID, uppercase UUID)
  - Invisible / control / format / bidi / Braille-blank / Hangul-filler /
    variation-selector rejection on actor refs and reasons
  - Role & zone authority enforcement + active-seat re-verification at consume
  - Deterministic SHA-256 commitment binding & replay / tampering refusal
  - Bounded TTL (1..86400s), tz-aware explicit clock, exact expiry boundary
  - Explicit refusal by second eligible actor (permanent closure)
  - Idempotent retry by same second actor + competing concurrent second signers
    under `threading.Barrier(2)`
  - Cross-tenant isolation & `assert_session_tenant` refusal
  - Zero PII leakage in error messages
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
import pathlib
import re
import sys
import threading
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from packages.spine import dual_control as dc  # noqa: E402
from packages.spine.notify import dispatch as dispatch_mod  # noqa: E402
from packages.spine.notify import freeze as freeze_mod  # noqa: E402

T1 = "00000000-0000-4000-8000-000000000001"
T2 = "00000000-0000-4000-8000-000000000002"
BASE_NOW = datetime(2026, 12, 7, 12, 0, 0, tzinfo=timezone.utc)

HASH_A = hashlib.sha256(b"artifact-alpha").digest()
HASH_B = hashlib.sha256(b"artifact-beta").digest()
NOTICE_1 = "11111111-1111-4111-8111-111111111111"
NOTICE_2 = "22222222-2222-4222-8222-222222222222"


class _FakeDB:
    """In-memory multi-connection double for spine dual-control tables."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._row_locks: dict[str, threading.Lock] = {}
        self.operators: dict[tuple[str, str], dict] = {}
        self.roles: list[dict] = []
        self.requests: dict[str, dict] = {}
        self.staged_events: list[dict] = []
        self.global_frozen: bool = False
        self.tenant_frozen: dict[str, bool] = {}
        self.freeze_episodes: list[dict] = []
        self.fail_next_freeze_update: Exception | None = None
        self.fake_card_events: dict[str, list[tuple]] = {}
        self.fake_card_recipients: dict[tuple[str, str], int] = {}
        self.blast_radius_cap: int = 150
        self.blast_radius_cap_missing: bool = False
        self.blast_radius_cap_override: tuple | None = None
        self.fake_checkpoints_empty: set[str] = set()
        self.executed_sql: list[str] = []
        self._seed_default()

    def _seed_default(self) -> None:
        self.add_operator(T1, "dean-rivera", active=True)
        self.add_operator(T1, "provost-chen", active=True)
        self.add_operator(T1, "ops-lead", active=True)
        self.add_operator(T1, "r-okafor", active=True)
        self.add_operator(T1, "shield-officer", active=True)
        self.add_operator(T1, "former-dean", active=False)
        self.add_role(T1, "dean-rivera", "approver", None)
        self.add_role(T1, "provost-chen", "approver", None)
        self.add_role(T1, "ops-lead", "approver", "zone-north")
        self.add_role(T1, "r-okafor", "on_call", None)
        self.add_role(T1, "shield-officer", "shield_officer", None)
        self.add_role(T1, "former-dean", "approver", None)

        self.add_operator(T2, "campus2-dean", active=True)
        self.add_operator(T2, "campus2-provost", active=True)
        self.add_role(T2, "campus2-dean", "approver", None)
        self.add_role(T2, "campus2-provost", "approver", None)

    def add_operator(self, tenant_id: str, handle: str, *, active: bool = True,
                     operator_id: str | None = None) -> str:
        op_id = operator_id or str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{tenant_id}:{handle}"))
        with self._lock:
            self.operators[(tenant_id, handle)] = {
                "operator_id": op_id,
                "tenant_id": tenant_id,
                "handle": handle,
                "active": active,
            }
        return op_id

    def set_active(self, tenant_id: str, handle: str, active: bool) -> None:
        with self._lock:
            self.operators[(tenant_id, handle)]["active"] = active

    def add_role(self, tenant_id: str, handle: str, role: str, zone: str | None) -> None:
        with self._lock:
            self.roles.append({
                "tenant_id": tenant_id,
                "handle": handle,
                "role": role,
                "zone": zone,
            })

    def remove_roles(self, tenant_id: str, handle: str) -> None:
        with self._lock:
            self.roles = [
                r for r in self.roles
                if not (r["tenant_id"] == tenant_id and r["handle"] == handle)
            ]

    def row_lock(self, request_id: str) -> threading.Lock:
        with self._lock:
            if request_id not in self._row_locks:
                self._row_locks[request_id] = threading.Lock()
            return self._row_locks[request_id]

    def open_session(
        self,
        tenant_id: str | None = T1,
        *,
        autocommit: bool = True,
        isolation_level: object = "read committed",
        server_isolation_level: str | None = None,
        tx_isolation_level: str | None = None,
        db_user: str = "postgres",
        is_super: bool = True,
    ) -> "_FakeConn":
        return _FakeConn(
            self,
            tenant_id,
            autocommit=autocommit,
            isolation_level=isolation_level,
            server_isolation_level=server_isolation_level,
            tx_isolation_level=tx_isolation_level,
            db_user=db_user,
            is_super=is_super,
        )


class _FakeConnInfo:
    def __init__(self, conn: "_FakeConn") -> None:
        self._conn = conn

    @property
    def transaction_status(self):
        if self._conn._tx_depth > 0 or not self._conn.autocommit:
            if self._conn._tx_depth > 0 or self._conn._in_implicit_tx:
                return psycopg.pq.TransactionStatus.INTRANS
        return psycopg.pq.TransactionStatus.IDLE


class _FakeTransaction:
    def __init__(self, conn: "_FakeConn") -> None:
        self._conn = conn
        self._outer = False
        self._snapshot: dict[str, dict] | None = None
        self._staged_len: int = 0
        self._frozen_before: bool = False
        self._episodes_len: int = 0

    def __enter__(self):
        if self._conn._tx_depth == 0:
            self._outer = True
            with self._conn.db._lock:
                self._snapshot = {k: dict(v) for k, v in self._conn.db.requests.items()}
                self._staged_len = len(self._conn.db.staged_events)
                self._frozen_before = self._conn.db.global_frozen
                self._tenant_frozen_before = dict(self._conn.db.tenant_frozen)
                self._episodes_len = len(self._conn.db.freeze_episodes)
        self._conn._tx_depth += 1
        return self

    def __exit__(self, exc_type, exc, tb):
        self._conn._tx_depth -= 1
        if self._outer:
            try:
                if exc_type is not None and self._snapshot is not None:
                    with self._conn.db._lock:
                        self._conn.db.requests = self._snapshot
                        del self._conn.db.staged_events[self._staged_len:]
                        self._conn.db.global_frozen = self._frozen_before
                        self._conn.db.tenant_frozen = self._tenant_frozen_before
                        del self._conn.db.freeze_episodes[self._episodes_len:]
            finally:
                for lk in reversed(self._conn._held_locks):
                    lk.release()
                self._conn._held_locks.clear()
        return False


class _FakeConn:
    def __init__(
        self,
        db: _FakeDB,
        session_tenant: str | None,
        *,
        autocommit: bool = True,
        isolation_level: object = "read committed",
        server_isolation_level: str | None = None,
        tx_isolation_level: str | None = None,
        db_user: str = "postgres",
        is_super: bool = True,
    ) -> None:
        self.db = db
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self.isolation_level = isolation_level
        self.server_isolation_level = (
            server_isolation_level
            if server_isolation_level is not None
            else (isolation_level if isinstance(isolation_level, str) else "read committed")
        )
        self.tx_isolation_level = tx_isolation_level
        self.db_user = db_user
        self.is_super = is_super
        self._tx_depth = 0
        self._in_implicit_tx = False
        self._held_locks: list[threading.Lock] = []
        self.info = _FakeConnInfo(self)

    def transaction(self) -> _FakeTransaction:
        return _FakeTransaction(self)

    def cursor(self) -> "_FakeCursor":
        return _FakeCursor(self)


class _FakeCursor:
    def __init__(self, conn: _FakeConn) -> None:
        self.conn = conn
        self.connection = conn
        self._rows: list[tuple] = []
        self._idx = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def fetchone(self):
        if self._idx >= len(self._rows):
            return None
        row = self._rows[self._idx]
        self._idx += 1
        return row

    def fetchall(self):
        rows = self._rows[self._idx:]
        self._idx = len(self._rows)
        return rows

    def _row_tuple(self, rec: dict, *, with_revoked: bool = False) -> tuple:
        base = (
            rec["request_id"],
            rec["tenant_id"],
            rec["power_kind"],
            rec["target_ref"],
            rec["action_commitment"],
            rec["action_payload"],
            rec["zone"],
            rec["state"],
            rec["first_actor_ref"],
            rec["first_operator_id"],
            rec["reason"],
            rec["created_at"],
            rec["ttl_seconds"],
            rec["expires_at"],
            rec["second_actor_ref"],
            rec["second_operator_id"],
            rec["second_reason"],
            rec["countersigned_at"],
            rec["refused_by_ref"],
            rec["refused_operator_id"],
            rec["refusal_reason"],
            rec["refused_at"],
            rec["consumed_at"],
            rec["consumed_by_ref"],
        )
        if with_revoked:
            return base + (
                rec.get("revoked_by_ref"),
                rec.get("revoked_operator_id"),
                rec.get("revoked_reason"),
                rec.get("revoked_at"),
            )
        return base

    def execute(self, sql: str, params=None) -> None:
        norm = " ".join(sql.split())
        self.conn.db.executed_sql.append(norm)
        self._rows = []
        self._idx = 0
        self.rowcount = 0
        if not self.conn.autocommit:
            self.conn._in_implicit_tx = True

        if norm == "SHOW transaction_isolation":
            if self.conn._tx_depth > 0 and self.conn.tx_isolation_level is not None:
                self._rows = [(self.conn.tx_isolation_level,)]
            else:
                self._rows = [(self.conn.server_isolation_level,)]
            return

        if norm == "LOCK TABLE spine.operator_roles IN SHARE MODE":
            if self.conn._tx_depth <= 0:
                raise RuntimeError("LOCK TABLE can only be used in transaction blocks")
            return

        if norm in ("SELECT now()", "SELECT clock_timestamp()"):
            self._rows = [(BASE_NOW,)]
            return

        if norm == "SELECT spine.current_tenant()":
            self._rows = [(self.conn.session_tenant,)]
            return

        if "SELECT current_user" in norm and "rolsuper" in norm:
            self._rows = [(self.conn.db_user, self.conn.is_super)]
            return

        if norm.startswith("SELECT set_config('app.freeze_actor'"):
            self._freeze_gucs = params
            self._rows = [(params[0], params[1])]
            return

        if "FROM spine.send_policy" in norm and "global_send_freeze" in norm and norm.startswith("SELECT"):
            self._rows = [(self.conn.db.global_frozen,)]
            return

        if "FROM spine.send_policy" in norm and "blast_radius_cap" in norm and norm.startswith("SELECT"):
            if self.conn.db.blast_radius_cap_missing:
                self._rows = []
            elif self.conn.db.blast_radius_cap_override is not None:
                self._rows = [self.conn.db.blast_radius_cap_override]
            else:
                self._rows = [({"cap": self.conn.db.blast_radius_cap},)]
            return

        if "FROM spine.tenant_send_freeze" in norm and norm.startswith("SELECT"):
            t_id = params[0]
            if t_id in self.conn.db.tenant_frozen:
                self._rows = [(self.conn.db.tenant_frozen[t_id],)]
            else:
                self._rows = []
            return

        if norm.startswith("INSERT INTO spine.tenant_send_freeze"):
            t_id, frozen, actor, why = params
            if isinstance(frozen, str) and frozen.lower() in ("false", "f", "0", "off", "no"):
                pg_bool = False
            else:
                pg_bool = bool(frozen)
            cur_val = self.conn.db.tenant_frozen.get(t_id, False)
            if pg_bool is cur_val:
                raise ValueError("this switch is already where you are putting it")
            self.conn.db.tenant_frozen[t_id] = pg_bool
            self.rowcount = 1
            return

        if norm.startswith("UPDATE spine.send_policy SET value = %s WHERE policy_key = 'global_send_freeze'"):
            if self.conn.db.fail_next_freeze_update is not None:
                exc = self.conn.db.fail_next_freeze_update
                self.conn.db.fail_next_freeze_update = None
                raise exc
            val = json.loads(params[0])["frozen"]
            if val is self.conn.db.global_frozen:
                raise ValueError("this switch is already where you are putting it")
            self.conn.db.global_frozen = val
            self.conn.db.freeze_episodes.append({"frozen": val, "gucs": getattr(self, "_freeze_gucs", None)})
            self.rowcount = 1
            return

        if "card_max" in norm and "FROM spine.impact_snapshots" in norm:
            t_id = params[0]
            tenant_sum = sum(
                cnt for (tid, _cid), cnt in self.conn.db.fake_card_recipients.items() if tid == t_id
            )
            self._rows = [(tenant_sum,)]
            return

        if "FROM spine.events WHERE tenant_id = %s" in norm:
            t_id = params[0]
            self._rows = list(self.conn.db.fake_card_events.get(t_id, []))
            return

        if "FROM spine.card_merkle WHERE tenant_id = %s" in norm:
            self._rows = []
            return

        if "FROM spine.checkpoints WHERE tenant_id = %s" in norm:
            t_id = params[0]
            if self.conn.db.fake_card_events.get(t_id) and t_id not in self.conn.db.fake_checkpoints_empty:
                self._rows = [("00000000-0000-4000-8000-00000000c001", b"\x01" * 32, "tsa", 1, len(self.conn.db.fake_card_events[t_id]))]
            else:
                self._rows = []
            return

        if norm.startswith("INSERT INTO spine.event_staging"):
            tenant_id, literal, payload_json = params
            if self.conn.session_tenant != tenant_id:
                raise RuntimeError("RLS WITH CHECK violation on event_staging")
            payload_obj = json.loads(payload_json) if isinstance(payload_json, str) else dict(payload_json)
            with self.conn.db._lock:
                self.conn.db.staged_events.append({
                    "tenant_id": tenant_id,
                    "card_id": None,
                    "literal": literal,
                    "payload": payload_obj,
                })
            self.rowcount = 1
            return

        if "shield_officer" in norm and "shield_backup" in norm and "SELECT EXISTS" in norm:
            t = params["t"]
            h = params["h"]
            if self.conn.session_tenant != t:
                self._rows = [(False,)]
                return
            with self.conn.db._lock:
                ok = any(
                    row["tenant_id"] == t
                    and row["handle"] == h
                    and row["role"] in ("shield_officer", "shield_backup")
                    for row in self.conn.db.roles
                )
            self._rows = [(ok,)]
            return

        if norm.startswith("SELECT 1 FROM spine.operators WHERE tenant_id = %s"):
            tenant_id = params[0]
            if self.conn.session_tenant != tenant_id:
                return
            with self.conn.db._lock:
                for (t, _h), op in self.conn.db.operators.items():
                    if t != tenant_id:
                        continue
                    if len(params) == 3:
                        if op["handle"].lower() == params[1] or op["operator_id"].lower() == params[2].lower():
                            self._rows.append((1,))
                    elif "operator_id = %s::uuid" in norm:
                        if op["operator_id"].lower() == params[1].lower():
                            self._rows.append((1,))
                    else:
                        if op["handle"].lower() == params[1]:
                            self._rows.append((1,))
            return

        if "FROM spine.operator_roles r JOIN spine.operators o" in norm:
            t = params["t"]
            r = params["r"]
            z = params["z"]
            h = params["h"]
            # Simulate FORCE RLS
            if self.conn.session_tenant != t:
                self._rows = [(False,)]
                return
            with self.conn.db._lock:
                op = self.conn.db.operators.get((t, h))
                ok = False
                if op and op["active"]:
                    for row in self.conn.db.roles:
                        if (row["tenant_id"] == t and row["handle"] == h
                                and row["role"] == r
                                and (row["zone"] is None or row["zone"] == z)):
                            ok = True
                            break
            self._rows = [(ok,)]
            return

        if norm.startswith("SELECT operator_id, handle, active FROM spine.operators"):
            tenant_id = params[0]
            if self.conn.session_tenant != tenant_id:
                return
            with self.conn.db._lock:
                if "ANY(%s)" in norm:
                    _, handles_lower, op_uuids = params
                    h_set = {str(h).lower() for h in handles_lower}
                    u_set = {str(u).lower() for u in op_uuids}
                    matched = [
                        (op["operator_id"], op["handle"], op["active"])
                        for (t, _h), op in self.conn.db.operators.items()
                        if t == tenant_id and (
                            op["handle"].lower() in h_set
                            or op["operator_id"].lower() in u_set
                        )
                    ]
                    matched.sort(key=lambda r: r[0])
                    self._rows.extend(matched)
                elif len(params) == 3:
                    _, lower_h, op_uuid = params
                    for (t, _h), op in self.conn.db.operators.items():
                        if t == tenant_id and (
                            op["handle"].lower() == lower_h
                            or op["operator_id"].lower() == op_uuid.lower()
                        ):
                            self._rows.append((op["operator_id"], op["handle"], op["active"]))
                else:
                    _, lower_h = params
                    for (t, _h), op in self.conn.db.operators.items():
                        if t == tenant_id and op["handle"].lower() == lower_h:
                            self._rows.append((op["operator_id"], op["handle"], op["active"]))
            return

        if norm.startswith("INSERT INTO spine.dual_control_requests"):
            (
                tenant_id, power_kind, target_ref, action_commitment,
                action_payload_json, zone, first_actor_ref, first_operator_id,
                reason, created_at, ttl_seconds, expires_at,
            ) = params
            if self.conn.session_tenant != tenant_id:
                raise RuntimeError("RLS WITH CHECK violation")
            req_id = str(uuid.uuid4())
            rec = {
                "request_id": req_id,
                "tenant_id": tenant_id,
                "power_kind": power_kind,
                "target_ref": target_ref,
                "action_commitment": bytes(action_commitment),
                "action_payload": json.loads(action_payload_json),
                "zone": zone,
                "state": "pending",
                "first_actor_ref": first_actor_ref,
                "first_operator_id": first_operator_id,
                "reason": reason,
                "created_at": created_at,
                "ttl_seconds": ttl_seconds,
                "expires_at": expires_at,
                "second_actor_ref": None,
                "second_operator_id": None,
                "second_reason": None,
                "countersigned_at": None,
                "refused_by_ref": None,
                "refused_operator_id": None,
                "refusal_reason": None,
                "refused_at": None,
                "consumed_at": None,
                "consumed_by_ref": None,
                "revoked_by_ref": None,
                "revoked_operator_id": None,
                "revoked_reason": None,
                "revoked_at": None,
            }
            with self.conn.db._lock:
                self.conn.db.requests[req_id] = rec
            self._rows = [self._row_tuple(rec, with_revoked="revoked_by_ref" in norm)]
            return

        if "FROM spine.dual_control_requests" in norm and norm.startswith("SELECT "):
            tenant_id, request_id = params
            if self.conn.session_tenant != tenant_id:
                return
            if "FOR UPDATE" in norm:
                lk = self.conn.db.row_lock(request_id)
                if lk not in self.conn._held_locks:
                    lk.acquire()
                    self.conn._held_locks.append(lk)
            with self.conn.db._lock:
                rec = self.conn.db.requests.get(request_id)
                if rec is not None and rec["tenant_id"] == tenant_id:
                    self._rows = [self._row_tuple(rec, with_revoked="revoked_by_ref" in norm)]
            return

        if norm.startswith("UPDATE spine.dual_control_requests SET state = 'countersigned'"):
            second_actor_ref, second_operator_id, second_reason, countersigned_at, tenant_id, request_id = params
            if self.conn.session_tenant != tenant_id:
                return
            with self.conn.db._lock:
                rec = self.conn.db.requests.get(request_id)
                if rec and rec["tenant_id"] == tenant_id and rec["state"] == "pending":
                    rec = dict(rec)
                    rec["state"] = "countersigned"
                    rec["second_actor_ref"] = second_actor_ref
                    rec["second_operator_id"] = second_operator_id
                    rec["second_reason"] = second_reason
                    rec["countersigned_at"] = countersigned_at
                    self.conn.db.requests[request_id] = rec
                    self._rows = [self._row_tuple(rec, with_revoked="revoked_by_ref" in norm)]
            return

        if norm.startswith("UPDATE spine.dual_control_requests SET state = 'refused'"):
            refused_by_ref, refused_operator_id, refusal_reason, refused_at, tenant_id, request_id = params
            if self.conn.session_tenant != tenant_id:
                return
            with self.conn.db._lock:
                rec = self.conn.db.requests.get(request_id)
                if rec and rec["tenant_id"] == tenant_id and rec["state"] == "pending":
                    rec = dict(rec)
                    rec["state"] = "refused"
                    rec["refused_by_ref"] = refused_by_ref
                    rec["refused_operator_id"] = refused_operator_id
                    rec["refusal_reason"] = refusal_reason
                    rec["refused_at"] = refused_at
                    self.conn.db.requests[request_id] = rec
                    self._rows = [self._row_tuple(rec, with_revoked="revoked_by_ref" in norm)]
            return

        if norm.startswith("UPDATE spine.dual_control_requests SET state = 'revoked'"):
            revoked_by_ref, revoked_operator_id, revoked_reason, revoked_at, tenant_id, request_id = params
            if self.conn.session_tenant != tenant_id:
                return
            with self.conn.db._lock:
                rec = self.conn.db.requests.get(request_id)
                if rec and rec["tenant_id"] == tenant_id and rec["state"] in ("pending", "countersigned"):
                    rec = dict(rec)
                    rec["state"] = "revoked"
                    rec["revoked_by_ref"] = revoked_by_ref
                    rec["revoked_operator_id"] = revoked_operator_id
                    rec["revoked_reason"] = revoked_reason
                    rec["revoked_at"] = revoked_at
                    self.conn.db.requests[request_id] = rec
                    self._rows = [self._row_tuple(rec, with_revoked="revoked_by_ref" in norm)]
            return

        if norm.startswith("UPDATE spine.dual_control_requests SET state = 'consumed'"):
            consumed_at, consumed_by_ref, tenant_id, request_id = params
            if self.conn.session_tenant != tenant_id:
                return
            with self.conn.db._lock:
                rec = self.conn.db.requests.get(request_id)
                if rec and rec["tenant_id"] == tenant_id and rec["state"] == "countersigned":
                    rec = dict(rec)
                    rec["state"] = "consumed"
                    rec["consumed_at"] = consumed_at
                    rec["consumed_by_ref"] = consumed_by_ref
                    self.conn.db.requests[request_id] = rec
                    self._rows = [self._row_tuple(rec, with_revoked="revoked_by_ref" in norm)]
            return

        raise AssertionError(f"Unhandled SQL in fake DB: {norm}")


class DualControlUnitTest(unittest.TestCase):
    def setUp(self) -> None:
        self.db = _FakeDB()
        self.conn = self.db.open_session(T1)

    # ── 1. Closed power set & deterministic commitment ──────────────────

    def test_closed_set_of_four_gravest_powers(self):
        self.assertEqual(
            dc.GRAVEST_POWERS,
            frozenset({
                "over_cap_send",
                "structural_graph_edit",
                "bulk_person_export",
                "privileged_capability_grant",
            }),
        )
        for bad_power in ("", "send_notice", "OVER_CAP_SEND", "admin_override", None):
            with self.subTest(power=bad_power):
                with self.assertRaises(ValueError):
                    dc.initiate_dual_control(
                        self.conn,
                        tenant_id=T1,
                        power_kind=bad_power,  # type: ignore[arg-type]
                        target_ref=NOTICE_1,
                        action_payload={"k": "v"},
                        first_actor_ref="dean-rivera",
                        reason="Valid reason for audit trail",
                        ttl_seconds=300,
                        now=BASE_NOW,
                    )

    def test_commitment_is_deterministic_sha256_and_collision_resistant(self):
        c1 = dc.compute_action_commitment(
            tenant_id=T1.upper(),
            power_kind="over_cap_send",
            target_ref=NOTICE_1,
            action_payload={"b": 2, "a": 1},
        )
        c2 = dc.compute_action_commitment(
            tenant_id=T1.lower(),
            power_kind="over_cap_send",
            target_ref=NOTICE_1,
            action_payload={"a": 1, "b": 2},
        )
        self.assertEqual(len(c1), 32)
        self.assertEqual(c1, c2)

        # Boundary/framing collision check: changing any tuple field changes hash
        c_diff_tenant = dc.compute_action_commitment(
            tenant_id=T2,
            power_kind="over_cap_send",
            target_ref=NOTICE_1,
            action_payload={"a": 1, "b": 2},
        )
        c_diff_target = dc.compute_action_commitment(
            tenant_id=T1,
            power_kind="over_cap_send",
            target_ref=NOTICE_2,
            action_payload={"a": 1, "b": 2},
        )
        c_diff_power = dc.compute_action_commitment(
            tenant_id=T1,
            power_kind="structural_graph_edit",
            target_ref=NOTICE_1,
            action_payload={"a": 1, "b": 2},
        )
        c_diff_payload = dc.compute_action_commitment(
            tenant_id=T1,
            power_kind="over_cap_send",
            target_ref=NOTICE_1,
            action_payload={"a": 1, "b": 3},
        )
        self.assertEqual(len({c1, c_diff_tenant, c_diff_target, c_diff_power, c_diff_payload}), 5)

    # ── 2. All four gravest powers end-to-end ───────────────────────────

    def test_over_cap_send_full_lifecycle(self):
        req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=220,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Campus-wide water main outage exceeds 150-recipient cap",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        self.assertEqual(req.state, "pending")
        self.assertEqual(req.power_kind, "over_cap_send")
        self.assertEqual(req.first_actor_ref, "dean-rivera")

        # Cannot authorize while pending
        with self.assertRaises(PermissionError):
            dc.authorize_over_cap_send(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                notice_id=NOTICE_1,
                recipient_count=220,
                artifact_hash=HASH_A,
                executed_by_ref="dispatch-worker",
                now=BASE_NOW + timedelta(seconds=10),
                zone=None,
            )

        signed = dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Verified outage boundaries and recipient sample",
            now=BASE_NOW + timedelta(seconds=30),
        )
        self.assertEqual(signed.state, "countersigned")
        self.assertEqual(signed.second_actor_ref, "provost-chen")

        # Read-only verification succeeds without consuming
        verified = dc.authorize_over_cap_send(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            notice_id=NOTICE_1,
            recipient_count=220,
            artifact_hash=HASH_A,
            executed_by_ref="dispatch-worker",
            now=BASE_NOW + timedelta(seconds=40),
            zone=None,
            consume=False,
        )
        self.assertEqual(verified.state, "countersigned")

        # Tampered recipient_count or artifact_hash or notice_id fails closed
        with self.assertRaises(ValueError):
            dc.authorize_over_cap_send(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                notice_id=NOTICE_1,
                recipient_count=221,
                artifact_hash=HASH_A,
                executed_by_ref="dispatch-worker",
                now=BASE_NOW + timedelta(seconds=45),
                zone=None,
            )
        with self.assertRaises(ValueError):
            dc.authorize_over_cap_send(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                notice_id=NOTICE_1,
                recipient_count=220,
                artifact_hash=HASH_B,
                executed_by_ref="dispatch-worker",
                now=BASE_NOW + timedelta(seconds=45),
                zone=None,
            )
        with self.assertRaises(ValueError):
            dc.authorize_over_cap_send(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                notice_id=NOTICE_2,
                recipient_count=220,
                artifact_hash=HASH_A,
                executed_by_ref="dispatch-worker",
                now=BASE_NOW + timedelta(seconds=45),
                zone=None,
            )

        # Single-use consumption succeeds once
        consumed = dc.authorize_over_cap_send(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            notice_id=NOTICE_1,
            recipient_count=220,
            artifact_hash=HASH_A,
            executed_by_ref="dispatch-worker",
            now=BASE_NOW + timedelta(seconds=50),
            zone=None,
            consume=True,
        )
        self.assertEqual(consumed.state, "consumed")
        self.assertEqual(consumed.consumed_by_ref, "dispatch-worker")

        # Replay of consumed authorization MUST fail closed
        with self.assertRaises(PermissionError):
            dc.authorize_over_cap_send(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                notice_id=NOTICE_1,
                recipient_count=220,
                artifact_hash=HASH_A,
                executed_by_ref="dispatch-worker",
                now=BASE_NOW + timedelta(seconds=55),
                zone=None,
                consume=True,
            )

    def test_structural_graph_edit_full_lifecycle(self):
        # Zoned-only approver cannot initiate structural graph edit
        with self.assertRaises(PermissionError):
            dc.initiate_structural_graph_edit(
                self.conn,
                tenant_id=T1,
                graph_id="campus-graph-v4",
                release_hash=HASH_A,
                first_actor_ref="ops-lead",
                reason="Rewiring fire-zone containment edges",
                ttl_seconds=900,
                now=BASE_NOW,
            )

        req = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="campus-graph-v4",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Add new lab wing building node and egress edges",
            ttl_seconds=900,
            now=BASE_NOW,
        )
        # Zoned-only approver cannot countersign structural graph edit
        with self.assertRaises(PermissionError):
            dc.countersign_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                expected_commitment=req.action_commitment,
                second_actor_ref="ops-lead",
                reason="Zoned lead attempting campus-wide sign-off",
                now=BASE_NOW + timedelta(seconds=30),
            )

        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment.hex(),
            second_actor_ref="provost-chen",
            reason="Verified structural diff and egress invariants",
            now=BASE_NOW + timedelta(seconds=45),
        )
        # Wrong release hash rejected
        with self.assertRaises(ValueError):
            dc.authorize_structural_graph_edit(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                graph_id="campus-graph-v4",
                release_hash=HASH_B,
                executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=60),
            )
        consumed = dc.authorize_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            graph_id="campus-graph-v4",
            release_hash=HASH_A,
            executed_by_ref="dean-rivera",
            now=BASE_NOW + timedelta(seconds=60),
        )
        self.assertEqual(consumed.state, "consumed")

    def test_bulk_person_export_full_lifecycle(self):
        # Campus-wide approver + shield_officer can co-sign bulk person export
        req = dc.initiate_bulk_person_export(
            self.conn,
            tenant_id=T1,
            export_scope="campus-exit-package-2026q4",
            subject_count=412,
            query_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Institution-requested exit portability archive",
            ttl_seconds=1800,
            now=BASE_NOW,
        )
        signed = dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="shield-officer",
            reason="Confirmed redaction of shielded reporter rows",
            now=BASE_NOW + timedelta(seconds=60),
        )
        self.assertEqual(signed.state, "countersigned")
        # Tampered subject_count fails
        with self.assertRaises(ValueError):
            dc.authorize_bulk_person_export(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                export_scope="campus-exit-package-2026q4",
                subject_count=413,
                query_hash=HASH_A,
                executed_by_ref="export-job",
                now=BASE_NOW + timedelta(seconds=120),
            )
        # Cross-power replay fails (cannot use bulk_person_export token as graph edit)
        with self.assertRaises(ValueError):
            dc.authorize_structural_graph_edit(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                graph_id="campus-exit-package-2026q4",
                release_hash=HASH_A,
                executed_by_ref="export-job",
                now=BASE_NOW + timedelta(seconds=120),
            )
        consumed = dc.authorize_bulk_person_export(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            export_scope="campus-exit-package-2026q4",
            subject_count=412,
            query_hash=HASH_A,
            executed_by_ref="export-job",
            now=BASE_NOW + timedelta(seconds=120),
        )
        self.assertEqual(consumed.state, "consumed")

    def test_privileged_capability_grant_full_lifecycle(self):
        # Campus-wide capability grant requires campus-wide approvers
        with self.assertRaises(PermissionError):
            dc.initiate_privileged_capability_grant(
                self.conn,
                tenant_id=T1,
                grantee_ref="r-okafor",
                capability_name="approver",
                zone=None,
                first_actor_ref="ops-lead",
                reason="Zoned lead trying campus-wide grant",
                ttl_seconds=600,
                now=BASE_NOW,
            )

        # Zone-scoped grant allows ops-lead (zone-north) + dean-rivera (campus-wide)
        req = dc.initiate_privileged_capability_grant(
            self.conn,
            tenant_id=T1,
            grantee_ref="r-okafor",
            capability_name="approver",
            zone="zone-north",
            first_actor_ref="ops-lead",
            reason="Holiday coverage approval authority for zone-north",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="dean-rivera",
            reason="Approved temporary zone-north coverage",
            now=BASE_NOW + timedelta(seconds=20),
        )
        # Replaying onto a different zone (or campus-wide None) fails closed!
        with self.assertRaises(ValueError):
            dc.authorize_privileged_capability_grant(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                grantee_ref="r-okafor",
                capability_name="approver",
                zone=None,
                executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=30),
            )
        consumed = dc.authorize_privileged_capability_grant(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            grantee_ref="r-okafor",
            capability_name="approver",
            zone="zone-north",
            executed_by_ref="dean-rivera",
            now=BASE_NOW + timedelta(seconds=30),
        )
        self.assertEqual(consumed.state, "consumed")

    # ── 3. Self-countersign attacks (direct, case, NFKC, UUID) ──────────

    def test_self_countersign_refused_across_all_evasions(self):
        dean_uuid = self.db.operators[(T1, "dean-rivera")]["operator_id"]
        req = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="campus-graph-v5",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Self-countersign defense probe",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        # Direct, uppercase, mixed case, NFKC fullwidth,
        # handle-vs-UUID (lowercase and uppercase)
        self_attempts = [
            "dean-rivera",
            "DEAN-RIVERA",
            "Dean-Rivera",
            "\uff44\uff45\uff41\uff4e\uff0d\uff52\uff49\uff56\uff45\uff52\uff41",  # fullwidth NFKC
            dean_uuid,
            dean_uuid.upper(),
        ]
        for trick in self_attempts:
            with self.subTest(second_actor_ref=trick):
                with self.assertRaises(PermissionError):
                    dc.countersign_dual_control(
                        self.conn,
                        tenant_id=T1,
                        request_id=req.request_id,
                        expected_commitment=req.action_commitment,
                        second_actor_ref=trick,
                        reason="Attempted self countersign",
                        now=BASE_NOW + timedelta(seconds=5),
                    )
        # Whitespace-padded actor refs are rejected up front with ValueError (R2-P2-8(b))
        with self.assertRaises(ValueError):
            dc.countersign_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                expected_commitment=req.action_commitment,
                second_actor_ref="  dean-rivera  ",
                reason="Whitespace-padded self countersign",
                now=BASE_NOW + timedelta(seconds=5),
            )

        # Reverse direction: initiate by UUID, attempt countersign by handle
        req_by_uuid = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="campus-graph-v6",
            release_hash=HASH_A,
            first_actor_ref=dean_uuid.upper(),
            reason="Initiated using operator UUID",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        self.assertEqual(req_by_uuid.first_actor_ref, "dean-rivera")
        with self.assertRaises(PermissionError):
            dc.countersign_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req_by_uuid.request_id,
                expected_commitment=req_by_uuid.action_commitment,
                second_actor_ref="dean-rivera",
                reason="Handle countersigning own UUID initiation",
                now=BASE_NOW + timedelta(seconds=5),
            )

    # ── 4. Invisible / control / bidi / Braille-blank / filler refusal ──

    def test_invisible_control_bidi_braille_chars_rejected_on_actor_and_reason(self):
        forbidden_chars = [
            "\u200b",  # ZWSP (Cf)
            "\u200d",  # ZWJ (Cf)
            "\u202e",  # RLO bidi override (Cf)
            "\u2066",  # LRI bidi isolate (Cf)
            "\ufeff",  # BOM (Cf)
            "\u034f",  # Combining Grapheme Joiner (Mn)
            "\ufe0f",  # Variation Selector-16 (Mn)
            "\u2800",  # Braille Pattern Blank (So)
            "\u3164",  # Hangul Filler (Lo)
            "\uffa0",  # Halfwidth Hangul Filler (Lo)
            "\x00",    # NUL (Cc)
            "\x07",    # BEL (Cc)
            "\n",      # LF (Cc)
            "\u2028",  # Line Separator (Zl)
            "\u2029",  # Paragraph Separator (Zp)
        ]
        for ch in forbidden_chars:
            with self.subTest(char=f"U+{ord(ch):04X}", where="actor_ref"):
                with self.assertRaises(ValueError):
                    dc.canonicalize_actor_ref(f"dean-rivera{ch}")
            with self.subTest(char=f"U+{ord(ch):04X}", where="reason_only"):
                with self.assertRaises(ValueError):
                    dc.validate_visible_reason(ch)
            with self.subTest(char=f"U+{ord(ch):04X}", where="reason_embedded"):
                with self.assertRaises(ValueError):
                    dc.validate_visible_reason(f"Visible text{ch}more")

        # Plain empty/whitespace reasons also rejected
        for blank in ("", "   ", "\t"):
            with self.assertRaises(ValueError):
                dc.validate_visible_reason(blank)

    # ── 5. Unauthorized & inactive seats (including post-sign deactivation) ─

    def test_unauthorized_and_inactive_seats_refused(self):
        # r-okafor holds only on_call -> refused for all four powers
        with self.assertRaises(PermissionError):
            dc.initiate_over_cap_send(
                self.conn,
                tenant_id=T1,
                notice_id=NOTICE_1,
                recipient_count=200,
                artifact_hash=HASH_A,
                first_actor_ref="r-okafor",
                reason="On-call trying to initiate over-cap send",
                ttl_seconds=300,
                now=BASE_NOW,
                zone=None,
            )
        # former-dean has active=False -> refused even though role exists
        with self.assertRaises(PermissionError):
            dc.initiate_structural_graph_edit(
                self.conn,
                tenant_id=T1,
                graph_id="campus-graph-v7",
                release_hash=HASH_A,
                first_actor_ref="former-dean",
                reason="Inactive seat trying to initiate",
                ttl_seconds=300,
                now=BASE_NOW,
            )

        # Deactivating first or second signer BEFORE consumption blocks execution!
        req = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="campus-graph-v8",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Legitimate edit before seat revocation",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Legitimate countersign before seat revocation",
            now=BASE_NOW + timedelta(seconds=10),
        )
        self.db.set_active(T1, "provost-chen", False)
        with self.assertRaises(PermissionError):
            dc.authorize_structural_graph_edit(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                graph_id="campus-graph-v8",
                release_hash=HASH_A,
                executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=20),
            )

    # ── 6. TTL bounds, explicit clock, and exact expiry boundary ────────

    def test_ttl_bounds_clock_validation_and_expiry_boundary(self):
        for bad_ttl in (0, -10, 86401, True, False, 60.5):
            with self.subTest(ttl=bad_ttl):
                with self.assertRaises(ValueError):
                    dc.initiate_structural_graph_edit(
                        self.conn,
                        tenant_id=T1,
                        graph_id="campus-graph-ttl",
                        release_hash=HASH_A,
                        first_actor_ref="dean-rivera",
                        reason="TTL validation check",
                        ttl_seconds=bad_ttl,  # type: ignore[arg-type]
                        now=BASE_NOW,
                    )

        # Naive datetime (no tzinfo) refused
        with self.assertRaises(ValueError):
            dc.initiate_structural_graph_edit(
                self.conn,
                tenant_id=T1,
                graph_id="campus-graph-naive",
                release_hash=HASH_A,
                first_actor_ref="dean-rivera",
                reason="Naive clock refused",
                ttl_seconds=60,
                now=datetime(2026, 12, 7, 12, 0, 0),
            )

        # Exact boundary: expires_at == now is EXPIRED (fail closed)
        req = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="campus-graph-exp",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Short TTL expiry test",
            ttl_seconds=60,
            now=BASE_NOW,
        )
        with self.assertRaises(PermissionError):
            dc.countersign_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                expected_commitment=req.action_commitment,
                second_actor_ref="provost-chen",
                reason="Arrived exactly at expiry boundary",
                now=BASE_NOW + timedelta(seconds=60),
            )
        # Countersign at 59s succeeds, then consume at 60s refuses
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Signed one second before expiry",
            now=BASE_NOW + timedelta(seconds=59),
        )
        with self.assertRaises(PermissionError):
            dc.authorize_structural_graph_edit(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                graph_id="campus-graph-exp",
                release_hash=HASH_A,
                executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=60),
            )

    # ── 7. Explicit refusal permanently closes pending request ──────────

    def test_explicit_refusal_permanently_closes_request(self):
        req = dc.initiate_bulk_person_export(
            self.conn,
            tenant_id=T1,
            export_scope="campus-directory-dump",
            subject_count=1200,
            query_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Requested export for external audit",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        # Initiator cannot self-refuse
        with self.assertRaises(PermissionError):
            dc.refuse_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                refused_by_ref="dean-rivera",
                reason="Self-refusal should not be allowed",
                now=BASE_NOW + timedelta(seconds=10),
            )
        # Unauthorized operator cannot refuse
        with self.assertRaises(PermissionError):
            dc.refuse_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                refused_by_ref="r-okafor",
                reason="Unauthorized seat refusing",
                now=BASE_NOW + timedelta(seconds=10),
            )
        # Eligible second human refuses with visible reason
        refused = dc.refuse_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            refused_by_ref="shield-officer",
            reason="Scope includes shielded reporters without redaction guarantee",
            now=BASE_NOW + timedelta(seconds=15),
        )
        self.assertEqual(refused.state, "refused")
        self.assertEqual(refused.refused_by_ref, "shield-officer")

        # Refused request can NEVER be countersigned or executed later
        with self.assertRaises(PermissionError):
            dc.countersign_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                expected_commitment=req.action_commitment,
                second_actor_ref="provost-chen",
                reason="Attempting to override explicit refusal",
                now=BASE_NOW + timedelta(seconds=20),
            )
        with self.assertRaises(PermissionError):
            dc.authorize_bulk_person_export(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                export_scope="campus-directory-dump",
                subject_count=1200,
                query_hash=HASH_A,
                executed_by_ref="export-job",
                now=BASE_NOW + timedelta(seconds=25),
            )

    # ── 8. Idempotent retry & concurrent second-signer race ─────────────

    def test_idempotent_retry_and_concurrent_second_signer_serialization(self):
        # Add a third campus-wide approver for a true 2-way competing race
        self.db.add_operator(T1, "vp-safety", active=True)
        self.db.add_role(T1, "vp-safety", "approver", None)

        req = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="campus-graph-race",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Concurrent second-signer race test",
            ttl_seconds=600,
            now=BASE_NOW,
        )

        barrier = threading.Barrier(2)
        outcomes: list[tuple[str, object]] = []
        outcomes_lock = threading.Lock()

        def worker(actor: str) -> None:
            c = self.db.open_session(T1)
            barrier.wait()
            try:
                res = dc.countersign_dual_control(
                    c,
                    tenant_id=T1,
                    request_id=req.request_id,
                    expected_commitment=req.action_commitment,
                    second_actor_ref=actor,
                    reason=f"Concurrent co-sign from {actor}",
                    now=BASE_NOW + timedelta(seconds=10),
                )
                with outcomes_lock:
                    outcomes.append((actor, ("ok", res.second_actor_ref)))
            except Exception as exc:
                with outcomes_lock:
                    outcomes.append((actor, ("err", type(exc).__name__)))

        t_a = threading.Thread(target=worker, args=("provost-chen",))
        t_b = threading.Thread(target=worker, args=("vp-safety",))
        t_a.start()
        t_b.start()
        t_a.join(timeout=5)
        t_b.join(timeout=5)

        winners = [o for o in outcomes if o[1][0] == "ok"]
        losers = [o for o in outcomes if o[1][0] == "err"]
        self.assertEqual(len(winners), 1, f"Expected strictly 1 winner, got {outcomes}")
        self.assertEqual(len(losers), 1, f"Expected strictly 1 refusal, got {outcomes}")
        winner_actor = winners[0][0]

        # Idempotent retry by the SAME winning second signer succeeds cleanly
        retry = dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref=winner_actor,
            reason="Retried network request",
            now=BASE_NOW + timedelta(seconds=15),
        )
        self.assertEqual(retry.state, "countersigned")
        self.assertEqual(retry.second_actor_ref, winner_actor)

    # ── 9. Cross-tenant isolation & tenancy guard ───────────────────────

    def test_cross_tenant_isolation_and_session_guard(self):
        req = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="campus-graph-tenant",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Tenant-scoped request in T1",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        # Session bound to T2 cannot pass T1 (assert_session_tenant refuses)
        conn_t2 = self.db.open_session(T2)
        with self.assertRaises(ValueError):
            dc.countersign_dual_control(
                conn_t2,
                tenant_id=T1,
                request_id=req.request_id,
                expected_commitment=req.action_commitment,
                second_actor_ref="campus2-dean",
                reason="Cross-tenant session mismatch",
                now=BASE_NOW + timedelta(seconds=5),
            )
        # Session bound to T2 asking for T1's request_id under T2 sees nothing
        with self.assertRaises(ValueError):
            dc.countersign_dual_control(
                conn_t2,
                tenant_id=T2,
                request_id=req.request_id,
                expected_commitment=req.action_commitment,
                second_actor_ref="campus2-dean",
                reason="Cross-tenant request lookup",
                now=BASE_NOW + timedelta(seconds=5),
            )
        # Session with no tenant context refuses
        conn_unset = self.db.open_session(None)
        with self.assertRaises(ValueError):
            dc.initiate_structural_graph_edit(
                conn_unset,
                tenant_id=T1,
                graph_id="campus-graph-unset",
                release_hash=HASH_A,
                first_actor_ref="dean-rivera",
                reason="Unset session tenant must fail closed",
                ttl_seconds=600,
                now=BASE_NOW,
            )

    # ── 10. Zero PII in error messages ──────────────────────────────────

    def test_zero_pii_in_error_messages(self):
        fake_email = "student.canary@example.edu"
        fake_phone = "+12015550199"
        with self.assertRaises(PermissionError) as caught:
            dc.initiate_structural_graph_edit(
                self.conn,
                tenant_id=T1,
                graph_id="campus-graph-pii",
                release_hash=HASH_A,
                first_actor_ref=fake_email,
                reason="Checking error hygiene",
                ttl_seconds=300,
                now=BASE_NOW,
            )
        self.assertNotIn(fake_email, str(caught.exception))

        with self.assertRaises(ValueError) as caught2:
            dc.validate_visible_reason(f"{fake_phone}\u200b")
        self.assertNotIn(fake_phone, str(caught2.exception))

    # ── 11. Additional adversarial boundaries & no-wall-clock invariant ─

    def test_concurrent_consumers_strictly_single_use(self):
        req = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="campus-graph-consume-race",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Concurrent consumer single-use race",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-signed for concurrent consume race",
            now=BASE_NOW + timedelta(seconds=10),
        )
        barrier = threading.Barrier(2)
        results: list[str] = []
        lock = threading.Lock()

        def consume_worker(tag: str) -> None:
            c = self.db.open_session(T1)
            barrier.wait()
            try:
                dc.authorize_structural_graph_edit(
                    c,
                    tenant_id=T1,
                    request_id=req.request_id,
                    graph_id="campus-graph-consume-race",
                    release_hash=HASH_A,
                    executed_by_ref=tag,
                    now=BASE_NOW + timedelta(seconds=20),
                )
                with lock:
                    results.append("ok")
            except PermissionError:
                with lock:
                    results.append("refused")

        t1 = threading.Thread(target=consume_worker, args=("exec-a",))
        t2 = threading.Thread(target=consume_worker, args=("exec-b",))
        t1.start()
        t2.start()
        t1.join(timeout=5)
        t2.join(timeout=5)
        self.assertEqual(sorted(results), ["ok", "refused"])

    def test_countersign_commitment_mismatch_and_invalid_inputs_refused(self):
        req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=180,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Commitment mismatch probe",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        # Wrong commitment on countersign refuses
        with self.assertRaises(ValueError):
            dc.countersign_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                expected_commitment=HASH_B,
                second_actor_ref="provost-chen",
                reason="Attempting to sign wrong commitment",
                now=BASE_NOW + timedelta(seconds=10),
            )
        # Campus-wide power rejects non-None zone
        with self.assertRaises(ValueError):
            dc.initiate_dual_control(
                self.conn,
                tenant_id=T1,
                power_kind="structural_graph_edit",
                target_ref="campus-graph-zoned",
                action_payload={"graph_id": "campus-graph-zoned", "release_hash": HASH_A.hex()},
                first_actor_ref="dean-rivera",
                reason="Campus-wide power must reject zone scope",
                ttl_seconds=300,
                now=BASE_NOW,
                zone="zone-north",
            )
        # Invalid counts, NaN payload, and bad capability names refused
        for bad_count in (0, -1, True):
            with self.assertRaises(ValueError):
                dc.build_over_cap_send_payload(
                    notice_id=NOTICE_1,
                    recipient_count=bad_count,  # type: ignore[arg-type]
                    artifact_hash=HASH_A,
                )
            with self.assertRaises(ValueError):
                dc.build_bulk_person_export_payload(
                    export_scope="scope-x",
                    subject_count=bad_count,  # type: ignore[arg-type]
                    query_hash=HASH_A,
                )
        with self.assertRaises(ValueError):
            dc.canonical_payload_json({"bad": float("nan")})
        with self.assertRaises(ValueError):
            dc.build_privileged_capability_grant_payload(
                grantee_ref="r-okafor",
                capability_name="BAD CAPABILITY!",
                zone=None,
            )

    def test_refuse_idempotent_retry_and_competing_refuser(self):
        req = dc.initiate_bulk_person_export(
            self.conn,
            tenant_id=T1,
            export_scope="refusal-idempotency-scope",
            subject_count=50,
            query_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Testing refusal idempotency",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        r1 = dc.refuse_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            refused_by_ref="shield-officer",
            reason="Refused for missing minimization review",
            now=BASE_NOW + timedelta(seconds=10),
        )
        r2 = dc.refuse_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            refused_by_ref="shield-officer",
            reason="Retried refusal call",
            now=BASE_NOW + timedelta(seconds=12),
        )
        self.assertEqual(r1.request_id, r2.request_id)
        self.assertEqual(r2.state, "refused")
        with self.assertRaises(ValueError):
            dc.refuse_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                refused_by_ref="provost-chen",
                reason="Second refuser should fail cleanly",
                now=BASE_NOW + timedelta(seconds=14),
            )

    def test_dual_control_module_never_reads_wall_clock(self):
        import ast

        src = pathlib.Path(dc.__file__).read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and node.attr in {"now", "utcnow", "time", "monotonic"}:
                self.fail(f"dual_control.py must pass clocks in, never read wall clock (.{node.attr})")

    # ── 12. Surgical cure tests (P0 #1, P0 #2, P1 #3, P1 #4) ────────────

    def test_zone_is_bound_into_action_commitment_and_over_cap_payload(self):
        """P0 #1 & R2-P0-2: zone=None vs zone='zone-north' for identical
        privileged_capability_grant fields MUST produce distinct commitments and
        reject cross-zone countersign; over_cap_send is strictly campus-wide."""
        with self.assertRaises(ValueError):
            dc.build_over_cap_send_payload(
                notice_id=NOTICE_1,
                recipient_count=200,
                artifact_hash=HASH_A,
                zone="zone-north",
            )
        t_none, p_none = dc.build_privileged_capability_grant_payload(
            grantee_ref="r-okafor",
            capability_name="approver",
            zone=None,
        )
        t_north, p_north = dc.build_privileged_capability_grant_payload(
            grantee_ref="r-okafor",
            capability_name="approver",
            zone="zone-north",
        )
        self.assertIsNone(p_none["zone"])
        self.assertEqual(p_north["zone"], "zone-north")

        c_none = dc.compute_action_commitment(
            tenant_id=T1,
            power_kind="privileged_capability_grant",
            target_ref=t_none,
            action_payload=p_none,
            zone=None,
        )
        c_north = dc.compute_action_commitment(
            tenant_id=T1,
            power_kind="privileged_capability_grant",
            target_ref=t_north,
            action_payload=p_north,
            zone="zone-north",
        )
        self.assertNotEqual(c_none, c_north)

        # Even with identical payload dicts, compute_action_commitment separates zone
        same_payload = {"grantee_ref": "r-okafor", "capability_name": "approver", "zone": None}
        c_raw_none = dc.compute_action_commitment(
            tenant_id=T1,
            power_kind="privileged_capability_grant",
            target_ref=t_none,
            action_payload=same_payload,
            zone=None,
        )
        c_raw_north = dc.compute_action_commitment(
            tenant_id=T1,
            power_kind="privileged_capability_grant",
            target_ref=t_none,
            action_payload=same_payload,
            zone="zone-north",
        )
        self.assertNotEqual(c_raw_none, c_raw_north)

        # Initiating with zone='zone-north' cannot be countersigned using zone=None commitment
        req = dc.initiate_privileged_capability_grant(
            self.conn,
            tenant_id=T1,
            grantee_ref="r-okafor",
            capability_name="approver",
            zone="zone-north",
            first_actor_ref="ops-lead",
            reason="Zone-bound capability grant",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        self.assertEqual(req.action_commitment, c_north)
        with self.assertRaises(ValueError):
            dc.countersign_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                expected_commitment=c_none,
                second_actor_ref="dean-rivera",
                reason="Attempting cross-zone commitment countersign",
                now=BASE_NOW + timedelta(seconds=10),
            )

    def test_causal_timestamp_ordering_enforced_across_all_transitions(self):
        """P0 #2: now < created_at fails on countersign (pending + idempotent retry),
        refuse, and consume; now < countersigned_at fails on require/consume."""
        req = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="campus-graph-causal",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Causal clock ordering probe",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        # Countersign before created_at -> ValueError
        with self.assertRaises(ValueError):
            dc.countersign_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                expected_commitment=req.action_commitment,
                second_actor_ref="provost-chen",
                reason="Backdated countersign",
                now=BASE_NOW - timedelta(seconds=1),
            )
        # Refuse before created_at -> ValueError
        with self.assertRaises(ValueError):
            dc.refuse_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                refused_by_ref="provost-chen",
                reason="Backdated refusal",
                now=BASE_NOW - timedelta(seconds=1),
            )
        # Lawful countersign at +30s
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Lawful countersign",
            now=BASE_NOW + timedelta(seconds=30),
        )
        # Idempotent retry before created_at -> ValueError
        with self.assertRaises(ValueError):
            dc.countersign_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                expected_commitment=req.action_commitment,
                second_actor_ref="provost-chen",
                reason="Backdated idempotent retry",
                now=BASE_NOW - timedelta(seconds=5),
            )
        # Consume before created_at -> ValueError
        with self.assertRaises(ValueError):
            dc.authorize_structural_graph_edit(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                graph_id="campus-graph-causal",
                release_hash=HASH_A,
                executed_by_ref="dean-rivera",
                now=BASE_NOW - timedelta(seconds=1),
            )
        # Require & consume before countersigned_at (+29s < +30s) -> ValueError
        with self.assertRaises(ValueError):
            dc.authorize_structural_graph_edit(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                graph_id="campus-graph-causal",
                release_hash=HASH_A,
                executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=29),
                consume=False,
            )
        with self.assertRaises(ValueError):
            dc.authorize_structural_graph_edit(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                graph_id="campus-graph-causal",
                release_hash=HASH_A,
                executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=29),
                consume=True,
            )
        # Exactly at countersigned_at (+30s) succeeds
        consumed = dc.authorize_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            graph_id="campus-graph-causal",
            release_hash=HASH_A,
            executed_by_ref="dean-rivera",
            now=BASE_NOW + timedelta(seconds=30),
            consume=True,
        )
        self.assertEqual(consumed.state, "consumed")

    def test_deep_payload_nesting_and_mongolian_fvs_rejected(self):
        """P1 #3: 1500-level nested payload raises ValueError (never RecursionError);
        Mongolian Free Variation Selectors U+180B..U+180D and U+180F are rejected."""
        nested: dict = {"leaf": 1}
        for _ in range(1500):
            nested = {"k": nested}
        with self.assertRaises(ValueError):
            dc.canonical_payload_json(nested)

        # Exactly at MAX_PAYLOAD_DEPTH succeeds; one deeper fails with ValueError
        at_limit: dict = {"v": 1}
        for _ in range(dc.MAX_PAYLOAD_DEPTH - 1):
            at_limit = {"k": at_limit}
        self.assertIsInstance(dc.canonical_payload_json(at_limit), str)
        over_limit = {"k": at_limit}
        with self.assertRaises(ValueError):
            dc.canonical_payload_json(over_limit)

        for fvs in ("\u180b", "\u180c", "\u180d", "\u180f"):
            with self.subTest(char=f"U+{ord(fvs):04X}"):
                with self.assertRaises(ValueError):
                    dc.canonicalize_actor_ref(f"dean-rivera{fvs}")
                with self.assertRaises(ValueError):
                    dc.validate_visible_reason(fvs)
                with self.assertRaises(ValueError):
                    dc.validate_visible_reason(f"Reason with{fvs}selector")

    def test_ambiguous_case_colliding_handles_and_initiator_revocation_on_retry(self):
        """P1 #4: case-colliding operator handles fail closed as ambiguous;
        deactivated or re-keyed initiator is refused even on idempotent retry."""
        # Seed two distinct seats differing only by case
        self.db.add_operator(T1, "Alice-Ops", active=True)
        self.db.add_operator(T1, "alice-ops", active=True)
        self.db.add_role(T1, "Alice-Ops", "approver", None)
        self.db.add_role(T1, "alice-ops", "approver", None)

        with self.assertRaises(PermissionError) as caught:
            dc.initiate_structural_graph_edit(
                self.conn,
                tenant_id=T1,
                graph_id="campus-graph-ambig",
                release_hash=HASH_A,
                first_actor_ref="alice-ops",
                reason="Ambiguous handle probe",
                ttl_seconds=600,
                now=BASE_NOW,
            )
        self.assertIn("ambiguous", str(caught.exception).lower())

        # Deactivating initiator AFTER countersign must refuse idempotent retry too
        req = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="campus-graph-init-revoke",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Initiator revocation probe",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Initial co-sign before initiator deactivation",
            now=BASE_NOW + timedelta(seconds=10),
        )
        # Deactivate initiator -> idempotent retry MUST fail closed
        self.db.set_active(T1, "dean-rivera", False)
        with self.assertRaises(PermissionError):
            dc.countersign_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                expected_commitment=req.action_commitment,
                second_actor_ref="provost-chen",
                reason="Idempotent retry after initiator deactivated",
                now=BASE_NOW + timedelta(seconds=15),
            )

        # Re-activate initiator with a DIFFERENT operator_id (handle recycled) ->
        # both pending countersign and idempotent retry MUST refuse UUID mismatch!
        self.db.add_operator(
            T1,
            "dean-rivera",
            active=True,
            operator_id="99999999-9999-4999-8999-999999999999",
        )
        with self.assertRaises(PermissionError):
            dc.countersign_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                expected_commitment=req.action_commitment,
                second_actor_ref="provost-chen",
                reason="Idempotent retry after initiator handle re-issued",
                now=BASE_NOW + timedelta(seconds=20),
            )

        # Also verify pending countersign refuses recycled initiator UUID
        req2 = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="campus-graph-init-uuid",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Pending initiator UUID binding probe",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        self.db.add_operator(
            T1,
            "dean-rivera",
            active=True,
            operator_id="88888888-8888-4888-8888-888888888888",
        )
        with self.assertRaises(PermissionError):
            dc.countersign_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req2.request_id,
                expected_commitment=req2.action_commitment,
                second_actor_ref="provost-chen",
                reason="Pending co-sign after initiator UUID changed",
                now=BASE_NOW + timedelta(seconds=25),
            )

    # ── 12. Round 2 Hardening Witnesses (D1–D8) ─────────────────────────

    def test_d1_0157_uses_is_visible_text_and_verify_refuses_invisible_bidi_rows(self):
        sql = (
            pathlib.Path(__file__).resolve().parents[3]
            / "db" / "migrations" / "0157_two_human_dual_control.sql"
        ).read_text(encoding="utf-8")
        self.assertNotIn("btrim(", sql.lower(), "0157 must not regress to btrim()")
        for col in (
            "target_ref",
            "reason",
            "second_reason",
            "refusal_reason",
            "revoked_reason",
            "consumed_by_ref",
        ):
            self.assertIn(f"spine.is_visible_text({col})", sql)

        # Even if a forged row sits in storage with invisible/bidi reason or
        # second_reason, require/consume MUST refuse to consume it.
        req = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="campus-graph-d1",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Initial valid reason",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Valid countersign reason",
            now=BASE_NOW + timedelta(seconds=10),
        )
        for bad_field, bad_val in (
            ("reason", "\u200b"),
            ("reason", "approved \u202e reversed"),
            ("second_reason", "\u200b"),
            ("second_reason", "co-signed \u202e reversed"),
            ("second_reason", "   "),
        ):
            with self.subTest(field=bad_field, val=repr(bad_val)):
                orig = self.db.requests[req.request_id][bad_field]
                self.db.requests[req.request_id][bad_field] = bad_val
                try:
                    with self.assertRaises(ValueError):
                        dc.authorize_structural_graph_edit(
                            self.conn,
                            tenant_id=T1,
                            request_id=req.request_id,
                            graph_id="campus-graph-d1",
                            release_hash=HASH_A,
                            executed_by_ref="dean-rivera",
                            now=BASE_NOW + timedelta(seconds=20),
                            consume=False,
                        )
                    with self.assertRaises(ValueError):
                        dc.authorize_structural_graph_edit(
                            self.conn,
                            tenant_id=T1,
                            request_id=req.request_id,
                            graph_id="campus-graph-d1",
                            release_hash=HASH_A,
                            executed_by_ref="dean-rivera",
                            now=BASE_NOW + timedelta(seconds=20),
                            consume=True,
                        )
                    self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")
                finally:
                    self.db.requests[req.request_id][bad_field] = orig

    def test_d2_connection_contract_refuses_repeatable_read_and_non_autocommit(self):
        rr_conn = self.db.open_session(T1, autocommit=True, isolation_level="repeatable read")
        non_ac_conn = self.db.open_session(T1, autocommit=False, isolation_level="read committed")

        req = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="campus-graph-d2",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Connection contract witness",
            ttl_seconds=600,
            now=BASE_NOW,
        )

        # initiate refused under REPEATABLE READ and autocommit=False
        for bad_conn in (rr_conn, non_ac_conn):
            with self.assertRaises(ValueError):
                dc.initiate_structural_graph_edit(
                    bad_conn,
                    tenant_id=T1,
                    graph_id="campus-graph-d2-bad",
                    release_hash=HASH_A,
                    first_actor_ref="dean-rivera",
                    reason="Bad connection initiate",
                    ttl_seconds=600,
                    now=BASE_NOW,
                )
            with self.assertRaises(ValueError):
                dc.countersign_dual_control(
                    bad_conn,
                    tenant_id=T1,
                    request_id=req.request_id,
                    expected_commitment=req.action_commitment,
                    second_actor_ref="provost-chen",
                    reason="Bad connection countersign",
                    now=BASE_NOW + timedelta(seconds=5),
                )
            with self.assertRaises(ValueError):
                dc.refuse_dual_control(
                    bad_conn,
                    tenant_id=T1,
                    request_id=req.request_id,
                    refused_by_ref="provost-chen",
                    reason="Bad connection refuse",
                    now=BASE_NOW + timedelta(seconds=5),
                )
            with self.assertRaises(ValueError):
                dc.revoke_dual_control(
                    bad_conn,
                    tenant_id=T1,
                    request_id=req.request_id,
                    revoked_by_ref="dean-rivera",
                    reason="Bad connection revoke",
                    now=BASE_NOW + timedelta(seconds=5),
                )

        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Lawful co-sign",
            now=BASE_NOW + timedelta(seconds=10),
        )
        for bad_conn in (rr_conn, non_ac_conn):
            with self.assertRaises(ValueError):
                dc.authorize_structural_graph_edit(
                    bad_conn,
                    tenant_id=T1,
                    request_id=req.request_id,
                    graph_id="campus-graph-d2",
                    release_hash=HASH_A,
                    executed_by_ref="dean-rivera",
                    now=BASE_NOW + timedelta(seconds=20),
                    consume=True,
                )
        # Also refused inside an open caller transaction (INTRANS)
        with self.conn.transaction():
            with self.assertRaises(ValueError):
                dc.authorize_structural_graph_edit(
                    self.conn,
                    tenant_id=T1,
                    request_id=req.request_id,
                    graph_id="campus-graph-d2",
                    release_hash=HASH_A,
                    executed_by_ref="dean-rivera",
                    now=BASE_NOW + timedelta(seconds=20),
                    consume=True,
                )

    def test_d3_0157_binds_all_operator_ids_and_verifies_handle_binding(self):
        sql = (
            pathlib.Path(__file__).resolve().parents[3]
            / "db" / "migrations" / "0157_two_human_dual_control.sql"
        ).read_text(encoding="utf-8")
        for col in (
            "first_operator_id",
            "second_operator_id",
            "refused_operator_id",
            "revoked_operator_id",
        ):
            self.assertIn(f"FOREIGN KEY (tenant_id, {col})", sql)
            self.assertIn("REFERENCES spine.operators (tenant_id, operator_id)", sql)
            self.assertIn(f"o.operator_id = NEW.{col}", sql)

    def test_d4_atomic_event_staging_and_live_freeze_and_export_doors(self):
        # Lifecycle 1: initiate -> countersign -> idempotent retry -> consume
        req = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="campus-graph-d4",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Atomic staging witness",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        self.assertEqual(len(self.db.staged_events), 1)
        ev0 = self.db.staged_events[0]
        self.assertEqual(ev0["literal"], "access.holder_registered")
        self.assertIsNone(ev0["card_id"])
        self.assertEqual(ev0["payload"]["scope"], "dual_control")
        self.assertEqual(ev0["payload"]["act"], "initiated")
        self.assertEqual(ev0["payload"]["_actor"], {"type": "human", "ref": "dean-rivera"})

        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-signed for staging witness",
            now=BASE_NOW + timedelta(seconds=10),
        )
        self.assertEqual(len(self.db.staged_events), 2)
        self.assertEqual(self.db.staged_events[1]["payload"]["act"], "countersigned")
        self.assertEqual(
            self.db.staged_events[1]["payload"]["_actor"],
            {"type": "human", "ref": "provost-chen"},
        )

        # Idempotent retry MUST NOT stage a duplicate event
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Idempotent retry",
            now=BASE_NOW + timedelta(seconds=12),
        )
        self.assertEqual(len(self.db.staged_events), 2)

        dc.authorize_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            graph_id="campus-graph-d4",
            release_hash=HASH_A,
            executed_by_ref="graph-deployer",
            now=BASE_NOW + timedelta(seconds=20),
        )
        self.assertEqual(len(self.db.staged_events), 3)
        self.assertEqual(self.db.staged_events[2]["payload"]["act"], "consumed")
        self.assertEqual(
            self.db.staged_events[2]["payload"]["_actor"],
            {"type": "system_job", "ref": "graph-deployer"},
        )

        # Lifecycle 2: refuse stages 'refused'
        req_ref = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="campus-graph-d4-ref",
            release_hash=HASH_B,
            first_actor_ref="dean-rivera",
            reason="Refusal staging witness",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.refuse_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req_ref.request_id,
            refused_by_ref="provost-chen",
            reason="Refused for staging witness",
            now=BASE_NOW + timedelta(seconds=5),
        )
        self.assertEqual(self.db.staged_events[-1]["payload"]["act"], "refused")
        self.assertEqual(
            self.db.staged_events[-1]["payload"]["_actor"],
            {"type": "human", "ref": "provost-chen"},
        )

        # Live Freeze Door: throw freeze, require dual control to lift via lift_global_freeze
        self.db.global_frozen = True
        frz_req = freeze_mod.initiate_global_freeze_change(
            self.conn,
            tenant_id=T1,
            frozen=False,
            first_actor_ref="dean-rivera",
            reason="Audience join audited; request global freeze lift",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        # Un-countersigned lift fails closed and leaves global freeze ON
        with self.assertRaises(PermissionError):
            freeze_mod.lift_global_freeze(
                self.conn,
                tenant_id=T1,
                request_id=frz_req.request_id,
                actor_ref="dean-rivera",
                reason="Attempt lift before countersign",
                now=BASE_NOW + timedelta(seconds=5),
            )
        self.assertTrue(self.db.global_frozen)

        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=frz_req.request_id,
            expected_commitment=frz_req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Verified freeze lift safety",
            now=BASE_NOW + timedelta(seconds=10),
        )
        lifted = freeze_mod.lift_global_freeze(
            self.conn,
            tenant_id=T1,
            request_id=frz_req.request_id,
            actor_ref="dean-rivera",
            reason="Lifting global freeze under dual control",
            now=BASE_NOW + timedelta(seconds=15),
        )
        self.assertEqual(lifted.state, "consumed")
        self.assertFalse(self.db.global_frozen)

    def test_d5_privileged_capability_grant_hardening(self):
        # 1. Self-grant by initiator refused
        with self.assertRaises(PermissionError):
            dc.initiate_privileged_capability_grant(
                self.conn,
                tenant_id=T1,
                grantee_ref="dean-rivera",
                capability_name="approver",
                zone=None,
                first_actor_ref="dean-rivera",
                reason="Self-grant attempt by initiator",
                ttl_seconds=600,
                now=BASE_NOW,
            )

        # 2. Ghost (nonexistent) and inactive grantees refused
        for bad_grantee in ("ghost-user", "former-dean"):
            with self.subTest(grantee=bad_grantee):
                with self.assertRaises(PermissionError):
                    dc.initiate_privileged_capability_grant(
                        self.conn,
                        tenant_id=T1,
                        grantee_ref=bad_grantee,
                        capability_name="approver",
                        zone="zone-north",
                        first_actor_ref="ops-lead",
                        reason="Ghost/inactive grantee probe",
                        ttl_seconds=600,
                        now=BASE_NOW,
                    )

        # 3. Zoned shield_officer / shield_backup refused (0137 parity)
        for shield_role in ("shield_officer", "shield_backup"):
            with self.subTest(shield_role=shield_role):
                with self.assertRaises(ValueError):
                    dc.build_privileged_capability_grant_payload(
                        grantee_ref="r-okafor",
                        capability_name=shield_role,
                        zone="zone-north",
                    )
                with self.assertRaises(ValueError):
                    dc.initiate_privileged_capability_grant(
                        self.conn,
                        tenant_id=T1,
                        grantee_ref="r-okafor",
                        capability_name=shield_role,
                        zone="zone-north",
                        first_actor_ref="ops-lead",
                        reason="Zoned shield grant attempt",
                        ttl_seconds=600,
                        now=BASE_NOW,
                    )

        # 4. Self-grant by countersigner refused (even via UUID)
        provost_uuid = self.db.operators[(T1, "provost-chen")]["operator_id"]
        req_self2 = dc.initiate_privileged_capability_grant(
            self.conn,
            tenant_id=T1,
            grantee_ref="provost-chen",
            capability_name="on_call",
            zone=None,
            first_actor_ref="dean-rivera",
            reason="Grant targeting provost-chen",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        for self_trick in ("provost-chen", provost_uuid):
            with self.assertRaises(PermissionError):
                dc.countersign_dual_control(
                    self.conn,
                    tenant_id=T1,
                    request_id=req_self2.request_id,
                    expected_commitment=req_self2.action_commitment,
                    second_actor_ref=self_trick,
                    reason="Countersigner trying to approve own grant",
                    now=BASE_NOW + timedelta(seconds=10),
                )

        # 5. Grantee deactivated after signing -> consume refused
        req_deact = dc.initiate_privileged_capability_grant(
            self.conn,
            tenant_id=T1,
            grantee_ref="r-okafor",
            capability_name="approver",
            zone="zone-north",
            first_actor_ref="ops-lead",
            reason="Grantee deactivation probe",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req_deact.request_id,
            expected_commitment=req_deact.action_commitment,
            second_actor_ref="dean-rivera",
            reason="Valid countersign before grantee leaves",
            now=BASE_NOW + timedelta(seconds=10),
        )
        self.db.set_active(T1, "r-okafor", False)
        with self.assertRaises(PermissionError):
            dc.authorize_privileged_capability_grant(
                self.conn,
                tenant_id=T1,
                request_id=req_deact.request_id,
                grantee_ref="r-okafor",
                capability_name="approver",
                zone="zone-north",
                executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=20),
            )
        self.db.set_active(T1, "r-okafor", True)

        # 6. target_ref collision immunity: zone=None vs zone="*", and colons
        t_none, _ = dc.build_privileged_capability_grant_payload(
            grantee_ref="r-okafor", capability_name="approver", zone=None,
        )
        t_star, _ = dc.build_privileged_capability_grant_payload(
            grantee_ref="r-okafor", capability_name="approver", zone="*",
        )
        self.assertNotEqual(t_none, t_star)
        t_colon_1, _ = dc.build_privileged_capability_grant_payload(
            grantee_ref="a:b", capability_name="c", zone=None,
        )
        t_colon_2, _ = dc.build_privileged_capability_grant_payload(
            grantee_ref="a", capability_name="b:c", zone=None,
        )
        self.assertNotEqual(t_colon_1, t_colon_2)

    def test_d6_float_payloads_rejected_and_exact_types_stable(self):
        for bad_payload in (
            {"ratio": 1.0},
            {"ratio": 0.5},
            {"ratio": -0.0},
            {"ratio": 1e20},
            {"nested": {"deep": [1, 2.5]}},
            {"items": [True, None, 0.0]},
            {"bad": float("nan")},
            {"bad": float("inf")},
        ):
            with self.subTest(payload=bad_payload):
                with self.assertRaises(ValueError):
                    dc.canonical_payload_json(bad_payload)
                with self.assertRaises(ValueError):
                    dc.initiate_dual_control(
                        self.conn,
                        tenant_id=T1,
                        power_kind=dc.POWER_STRUCTURAL_GRAPH_EDIT,
                        target_ref="graph-float-reject",
                        action_payload=bad_payload,
                        first_actor_ref="dean-rivera",
                        reason="Float payload rejection witness",
                        ttl_seconds=600,
                        now=BASE_NOW,
                    )
        # Valid non-float nested JSON values serialize and commit stably
        good_payload = {
            "count": 42,
            "zero": 0,
            "neg": -7,
            "flag": True,
            "off": False,
            "none": None,
            "decimal_str": "1.50",
            "nested": {"list": [1, "two", None, False]},
        }
        c1 = dc.compute_action_commitment(
            tenant_id=T1,
            power_kind=dc.POWER_STRUCTURAL_GRAPH_EDIT,
            target_ref="graph-exact-ok",
            action_payload=good_payload,
        )
        round_tripped = json.loads(dc.canonical_payload_json(good_payload))
        c2 = dc.compute_action_commitment(
            tenant_id=T1,
            power_kind=dc.POWER_STRUCTURAL_GRAPH_EDIT,
            target_ref="graph-exact-ok",
            action_payload=round_tripped,
        )
        self.assertEqual(c1, c2)

    def test_d7_revoke_pending_and_countersigned_requests(self):
        # 1. Initiator retracts own pending request
        req_p = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="graph-d7-retract",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Pending request to retract",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        # Unauthorized actor cannot revoke
        with self.assertRaises(PermissionError):
            dc.revoke_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req_p.request_id,
                revoked_by_ref="r-okafor",
                reason="Unauthorized revoke attempt",
                now=BASE_NOW + timedelta(seconds=5),
            )
        revoked_p = dc.revoke_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req_p.request_id,
            revoked_by_ref="dean-rivera",
            reason="Withdrawing pending edit before countersign",
            now=BASE_NOW + timedelta(seconds=10),
        )
        self.assertEqual(revoked_p.state, "revoked")
        self.assertEqual(revoked_p.revoked_by_ref, "dean-rivera")
        self.assertEqual(self.db.staged_events[-1]["payload"]["act"], "revoked")
        staged_after_revoke = len(self.db.staged_events)

        # Idempotent retry by same revoker succeeds without duplicating event
        retried_p = dc.revoke_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req_p.request_id,
            revoked_by_ref="dean-rivera",
            reason="Idempotent revoke retry",
            now=BASE_NOW + timedelta(seconds=12),
        )
        self.assertEqual(retried_p.state, "revoked")
        self.assertEqual(len(self.db.staged_events), staged_after_revoke)

        # Competing revoker refused; countersign / refuse / consume all refused
        with self.assertRaises(ValueError):
            dc.revoke_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req_p.request_id,
                revoked_by_ref="provost-chen",
                reason="Second revoker",
                now=BASE_NOW + timedelta(seconds=15),
            )
        with self.assertRaises(PermissionError):
            dc.countersign_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req_p.request_id,
                expected_commitment=req_p.action_commitment,
                second_actor_ref="provost-chen",
                reason="Countersign after revoke",
                now=BASE_NOW + timedelta(seconds=15),
            )
        with self.assertRaises(PermissionError):
            dc.refuse_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req_p.request_id,
                refused_by_ref="provost-chen",
                reason="Refuse after revoke",
                now=BASE_NOW + timedelta(seconds=15),
            )

        # 2. Live countersigned grant revoked before execution
        req_c = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="graph-d7-live-revoke",
            release_hash=HASH_B,
            first_actor_ref="dean-rivera",
            reason="Live grant to revoke",
            ttl_seconds=3600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req_c.request_id,
            expected_commitment=req_c.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-signed before revocation",
            now=BASE_NOW + timedelta(seconds=20),
        )
        # Backdated revocation before countersignature refused
        with self.assertRaises(ValueError):
            dc.revoke_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req_c.request_id,
                revoked_by_ref="provost-chen",
                reason="Backdated revoke",
                now=BASE_NOW + timedelta(seconds=19),
            )
        revoked_c = dc.revoke_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req_c.request_id,
            revoked_by_ref="provost-chen",
            reason="Discovered broken routing edge; revoking live grant",
            now=BASE_NOW + timedelta(seconds=30),
        )
        self.assertEqual(revoked_c.state, "revoked")
        self.assertEqual(revoked_c.second_actor_ref, "provost-chen")
        self.assertEqual(revoked_c.revoked_by_ref, "provost-chen")
        with self.assertRaises(PermissionError):
            dc.authorize_structural_graph_edit(
                self.conn,
                tenant_id=T1,
                request_id=req_c.request_id,
                graph_id="graph-d7-live-revoke",
                release_hash=HASH_B,
                executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=35),
            )

    def test_d8_oracle_monotonic_retry_overflow_and_consume_false_executor(self):
        # (1) Unauthorized actor with WRONG commitment gets PermissionError (no oracle!)
        req = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="graph-d8-oracle",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Oracle elimination probe",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        wrong_digest = b"\x00" * 32
        for bad_actor in ("r-okafor", "ops-lead", "former-dean", "dean-rivera"):
            with self.subTest(bad_actor=bad_actor):
                with self.assertRaises(PermissionError):
                    dc.countersign_dual_control(
                        self.conn,
                        tenant_id=T1,
                        request_id=req.request_id,
                        expected_commitment=wrong_digest,
                        second_actor_ref=bad_actor,
                        reason="Probing commitment digest",
                        now=BASE_NOW + timedelta(seconds=5),
                    )

        # (2) Idempotent retry MUST refuse now < countersigned_at / refused_at / revoked_at
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Countersigned at +30s",
            now=BASE_NOW + timedelta(seconds=30),
        )
        with self.assertRaises(ValueError):
            dc.countersign_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                expected_commitment=req.action_commitment,
                second_actor_ref="provost-chen",
                reason="Backdated idempotent retry at +20s",
                now=BASE_NOW + timedelta(seconds=20),
            )

        req_r = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="graph-d8-ref-retry",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Refusal monotonic retry probe",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.refuse_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req_r.request_id,
            refused_by_ref="provost-chen",
            reason="Refused at +30s",
            now=BASE_NOW + timedelta(seconds=30),
        )
        with self.assertRaises(ValueError):
            dc.refuse_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req_r.request_id,
                refused_by_ref="provost-chen",
                reason="Backdated refusal retry at +20s",
                now=BASE_NOW + timedelta(seconds=20),
            )

        req_v = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="graph-d8-rev-retry",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Revocation monotonic retry probe",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.revoke_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req_v.request_id,
            revoked_by_ref="dean-rivera",
            reason="Revoked at +30s",
            now=BASE_NOW + timedelta(seconds=30),
        )
        with self.assertRaises(ValueError):
            dc.revoke_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req_v.request_id,
                revoked_by_ref="dean-rivera",
                reason="Backdated revocation retry at +20s",
                now=BASE_NOW + timedelta(seconds=20),
            )

        # (3) OverflowError from datetime.max + ttl_seconds mapped to ValueError
        with self.assertRaises(ValueError):
            dc.initiate_structural_graph_edit(
                self.conn,
                tenant_id=T1,
                graph_id="graph-d8-overflow",
                release_hash=HASH_A,
                first_actor_ref="dean-rivera",
                reason="Datetime overflow probe",
                ttl_seconds=60,
                now=datetime.max.replace(tzinfo=timezone.utc),
            )

        # (4) executed_by_ref validated even when consume=False on all four authorize_* doors
        for bad_exec in ("", "   ", "\u200b", "has space"):
            with self.subTest(bad_exec=repr(bad_exec)):
                with self.assertRaises(ValueError):
                    dc.authorize_over_cap_send(
                        self.conn,
                        tenant_id=T1,
                        request_id=req.request_id,
                        notice_id=NOTICE_1,
                        recipient_count=200,
                        artifact_hash=HASH_A,
                        executed_by_ref=bad_exec,
                        now=BASE_NOW + timedelta(seconds=35),
                        consume=False,
                    )
                with self.assertRaises(ValueError):
                    dc.authorize_structural_graph_edit(
                        self.conn,
                        tenant_id=T1,
                        request_id=req.request_id,
                        graph_id="graph-d8-oracle",
                        release_hash=HASH_A,
                        executed_by_ref=bad_exec,
                        now=BASE_NOW + timedelta(seconds=35),
                        consume=False,
                    )
                with self.assertRaises(ValueError):
                    dc.authorize_bulk_person_export(
                        self.conn,
                        tenant_id=T1,
                        request_id=req.request_id,
                        export_scope="scope-d8",
                        subject_count=50,
                        query_hash=HASH_A,
                        executed_by_ref=bad_exec,
                        now=BASE_NOW + timedelta(seconds=35),
                        consume=False,
                    )
                with self.assertRaises(ValueError):
                    dc.authorize_privileged_capability_grant(
                        self.conn,
                        tenant_id=T1,
                        request_id=req.request_id,
                        grantee_ref="r-okafor",
                        capability_name="approver",
                        zone="zone-north",
                        executed_by_ref=bad_exec,
                        now=BASE_NOW + timedelta(seconds=35),
                        consume=False,
                    )

    # ── 13. Round 2 Attacker Cures (R2-F1, R2-F2, R2-F3) ────────────────

    def test_r2_f1_atomic_rollback_on_freeze_export_and_dispatch_failures(self):
        from unittest import mock

        # (A) freeze.py: autocommit=False refused BEFORE any SELECT (never stranded in INTRANS)
        self.db.global_frozen = True
        frz_req = freeze_mod.initiate_global_freeze_change(
            self.conn,
            tenant_id=T1,
            frozen=False,
            first_actor_ref="dean-rivera",
            reason="Request lift for R2-F1 atomic witness",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=frz_req.request_id,
            expected_commitment=frz_req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-signed lift for R2-F1",
            now=BASE_NOW + timedelta(seconds=10),
        )
        non_ac = self.db.open_session(T1, autocommit=False, isolation_level="read committed")
        with self.assertRaises(ValueError):
            freeze_mod.lift_global_freeze(
                non_ac,
                tenant_id=T1,
                request_id=frz_req.request_id,
                actor_ref="dean-rivera",
                reason="Non-autocommit lift attempt",
                now=BASE_NOW + timedelta(seconds=15),
            )
        self.assertEqual(
            non_ac.info.transaction_status,
            psycopg.pq.TransactionStatus.IDLE,
            "lift_global_freeze ran SQL before _assert_connection_contract and stranded non-autocommit conn in INTRANS",
        )
        with self.assertRaises(ValueError):
            freeze_mod.set_freeze(
                non_ac,
                actor_ref="dean-rivera",
                reason="Non-autocommit set_freeze with DC",
                frozen=False,
                tenant_id=None,
                dual_control_request_id=frz_req.request_id,
                dual_control_tenant_id=T1,
                dual_control_now=BASE_NOW + timedelta(seconds=15),
            )
        self.assertEqual(
            non_ac.info.transaction_status,
            psycopg.pq.TransactionStatus.IDLE,
            "set_freeze ran SQL before _assert_connection_contract and stranded non-autocommit conn in INTRANS",
        )

        # (B) freeze.py: failure on UPDATE spine.send_policy MUST roll back BOTH consumption AND event_staging
        staged_before_frz = len(self.db.staged_events)
        self.db.fail_next_freeze_update = RuntimeError("simulated trigger failure on send_policy")
        with self.assertRaises(RuntimeError):
            freeze_mod.lift_global_freeze(
                self.conn,
                tenant_id=T1,
                request_id=frz_req.request_id,
                actor_ref="dean-rivera",
                reason="Simulated DB failure during lift",
                now=BASE_NOW + timedelta(seconds=16),
            )
        self.assertEqual(
            self.db.requests[frz_req.request_id]["state"],
            "countersigned",
            "failed lift_global_freeze burned dual-control grant instead of rolling back",
        )
        self.assertEqual(
            len(self.db.staged_events),
            staged_before_frz,
            "failed lift_global_freeze leaked a false consumed event into event_staging",
        )
        # Retry after transient failure succeeds cleanly
        lifted = freeze_mod.lift_global_freeze(
            self.conn,
            tenant_id=T1,
            request_id=frz_req.request_id,
            actor_ref="dean-rivera",
            reason="Retry lift after transient failure",
            now=BASE_NOW + timedelta(seconds=17),
        )
        self.assertEqual(lifted.state, "consumed")
        self.assertFalse(self.db.global_frozen)

        # (D) dispatch.py: under-cap send (pinned_dc_id is None) MUST NOT consume a passed dual_control_request_id
        oc_req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=250,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Under-cap non-burn witness",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=oc_req.request_id,
            expected_commitment=oc_req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-signed over-cap grant",
            now=BASE_NOW + timedelta(seconds=10),
        )
        staged_before_uc = len(self.db.staged_events)
        under_cap_epoch = {
            "approval": {"approval_id": "00000000-0000-4000-8000-000000000801", "live_tokens": [], "signed_snapshot_id": "s1"},
            "freeze_state": {"stored": True, "global": {"frozen": False, "version": 1}, "tenant": {"frozen": False, "version": 0}},
            "policy_cap": {"stored": True, "cap": 150, "version": 1},
            "graph_release": "rel-1",
        }
        orig_execute = _FakeCursor.execute

        from packages.spine.notify.aggregate_cap import AggregateCapDecision

        _allow_agg = (
            AggregateCapDecision(
                allowed=True,
                held_prior=False,
                cap=150,
                window_seconds=86400,
                prior_distinct=0,
                candidate_distinct=10,
                combined_distinct=10,
                in_flight_distinct=0,
            ),
            BASE_NOW + timedelta(seconds=20),
        )

        def dispatch_execute(cur_self, sql, params=None):
            norm = " ".join(sql.split())
            if norm.startswith("SELECT payload_ref, claimed_epoch, state, claimant FROM spine.outbox"):
                cur_self._rows = [({"notice_id": NOTICE_1}, under_cap_epoch, "claimed", "w-uc")]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT pg_advisory_xact_lock("):
                cur_self._rows = [(None,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT state, approval_id FROM spine.notices"):
                cur_self._rows = [("approved", "00000000-0000-4000-8000-000000000801")]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value, version FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"):
                cur_self._rows = [({"cap": 150}, 1)]
                cur_self._idx = 0
                return
            if norm.startswith("UPDATE spine.outbox o SET state = 'executed'"):
                cur_self.rowcount = 1
                cur_self._rows = []
                cur_self._idx = 0
                return
            return orig_execute(cur_self, sql, params)

        with mock.patch.object(_FakeCursor, "execute", dispatch_execute), \
             mock.patch.object(dispatch_mod, "current_epoch", return_value=under_cap_epoch), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=_allow_agg):
            dispatch_mod.proceed_to_wire(
                self.conn,
                tenant_id=T1,
                outbox_id="00000000-0000-4000-8000-000000000701",
                claimant="w-uc",
                dual_control_request_id=oc_req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )
        self.assertEqual(
            self.db.requests[oc_req.request_id]["state"],
            "countersigned",
            "under-cap proceed_to_wire burned a dual-control grant that was never required or pinned",
        )
        self.assertEqual(len(self.db.staged_events), staged_before_uc)

        # (E) dispatch.py: expired lease in over-cap proceed_to_wire MUST roll back BOTH consumption AND event_staging
        over_cap_epoch = {
            "approval": {"approval_id": "00000000-0000-4000-8000-000000000801", "live_tokens": [], "signed_snapshot_id": "s1"},
            "freeze_state": {"stored": True, "global": {"frozen": False, "version": 1}, "tenant": {"frozen": False, "version": 0}},
            "policy_cap": {
                "stored": True,
                "cap": 150,
                "version": 1,
                "dual_control_request_id": oc_req.request_id,
                "dual_control_commitment": oc_req.action_commitment_hex,
            },
            "graph_release": "rel-1",
        }
        released_calls = []

        def expired_lease_execute(cur_self, sql, params=None):
            norm = " ".join(sql.split())
            if norm.startswith("SELECT payload_ref, claimed_epoch, state, claimant FROM spine.outbox"):
                cur_self._rows = [({"notice_id": NOTICE_1}, over_cap_epoch, "claimed", "w-oc")]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT pg_advisory_xact_lock("):
                cur_self._rows = [(None,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT state, approval_id FROM spine.notices"):
                cur_self._rows = [("approved", "00000000-0000-4000-8000-000000000801")]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value, version FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"):
                cur_self._rows = [({"cap": 150}, 1)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT s.recipient_count, a.rendering_hash FROM spine.notices"):
                cur_self._rows = [(250, HASH_A)]
                cur_self._idx = 0
                return
            if norm.startswith("UPDATE spine.outbox o SET state = 'executed'"):
                # Simulate expired lease / fence mismatch -> rowcount 0
                cur_self.rowcount = 0
                cur_self._rows = []
                cur_self._idx = 0
                return
            if norm.startswith("UPDATE spine.outbox SET state = 'pending'"):
                released_calls.append(params)
                cur_self.rowcount = 1
                cur_self._rows = []
                cur_self._idx = 0
                return
            return orig_execute(cur_self, sql, params)

        with mock.patch.object(_FakeCursor, "execute", expired_lease_execute), \
             mock.patch.object(dispatch_mod, "current_epoch", return_value=over_cap_epoch), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=_allow_agg):
            with self.assertRaises(dispatch_mod.EpochStale):
                dispatch_mod.proceed_to_wire(
                    self.conn,
                    tenant_id=T1,
                    outbox_id="00000000-0000-4000-8000-000000000702",
                    claimant="w-oc",
                    dual_control_request_id=oc_req.request_id,
                    dual_control_now=BASE_NOW + timedelta(seconds=20),
                )
        self.assertEqual(len(released_calls), 1, "expired lease must still release outbox row to pending")
        self.assertEqual(
            self.db.requests[oc_req.request_id]["state"],
            "countersigned",
            "expired-lease proceed_to_wire burned dual-control grant instead of rolling back",
        )
        self.assertEqual(
            len(self.db.staged_events),
            staged_before_uc,
            "expired-lease proceed_to_wire leaked a false consumed event into event_staging",
        )

    def test_r2_f2_split_brain_action_payload_vs_action_commitment_rejected(self):
        # Craft a split-brain pending row: action_commitment matches a self-grant to
        # provost-chen, while persisted action_payload is a decoy for r-okafor.
        target_self, payload_self = dc.build_privileged_capability_grant_payload(
            grantee_ref="provost-chen",
            capability_name="approver",
            zone=None,
        )
        self_commitment = dc.compute_action_commitment(
            tenant_id=T1,
            power_kind=dc.POWER_PRIVILEGED_CAPABILITY_GRANT,
            target_ref=target_self,
            action_payload=payload_self,
            zone=None,
        )
        req_id = str(uuid.uuid4())
        self.db.requests[req_id] = {
            "request_id": req_id,
            "tenant_id": T1,
            "power_kind": dc.POWER_PRIVILEGED_CAPABILITY_GRANT,
            "target_ref": target_self,
            "action_commitment": self_commitment,
            "action_payload": {
                "grantee_ref": "r-okafor",
                "capability_name": "approver",
                "zone": None,
            },
            "zone": None,
            "state": "pending",
            "first_actor_ref": "dean-rivera",
            "first_operator_id": self.db.operators[(T1, "dean-rivera")]["operator_id"],
            "reason": "Split-brain decoy initiation",
            "created_at": BASE_NOW,
            "ttl_seconds": 600,
            "expires_at": BASE_NOW + timedelta(seconds=600),
            "second_actor_ref": None,
            "second_operator_id": None,
            "second_reason": None,
            "countersigned_at": None,
            "refused_by_ref": None,
            "refused_operator_id": None,
            "refusal_reason": None,
            "refused_at": None,
            "consumed_at": None,
            "consumed_by_ref": None,
            "revoked_by_ref": None,
            "revoked_operator_id": None,
            "revoked_reason": None,
            "revoked_at": None,
        }

        # 1. countersign_dual_control MUST reject split-brain row
        with self.assertRaises(ValueError):
            dc.countersign_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req_id,
                expected_commitment=self_commitment,
                second_actor_ref="provost-chen",
                reason="Attempting to countersign split-brain self-grant",
                now=BASE_NOW + timedelta(seconds=10),
            )

        # 2. Even if already countersigned in storage, require & authorize MUST reject split-brain row
        self.db.requests[req_id]["state"] = "countersigned"
        self.db.requests[req_id]["second_actor_ref"] = "provost-chen"
        self.db.requests[req_id]["second_operator_id"] = self.db.operators[(T1, "provost-chen")]["operator_id"]
        self.db.requests[req_id]["second_reason"] = "Forged countersign"
        self.db.requests[req_id]["countersigned_at"] = BASE_NOW + timedelta(seconds=10)

        with self.assertRaises(ValueError):
            dc.authorize_privileged_capability_grant(
                self.conn,
                tenant_id=T1,
                request_id=req_id,
                grantee_ref="provost-chen",
                capability_name="approver",
                zone=None,
                executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=20),
                consume=False,
            )
        with self.assertRaises(ValueError):
            dc.authorize_privileged_capability_grant(
                self.conn,
                tenant_id=T1,
                request_id=req_id,
                grantee_ref="provost-chen",
                capability_name="approver",
                zone=None,
                executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=20),
                consume=True,
            )

    def test_r2_f3_cross_zone_capability_grant_escalation_rejected(self):
        # Add a second zone-north approver so two zone-north approvers exist
        self.db.add_operator(T1, "north-lead-2", active=True)
        self.db.add_role(T1, "north-lead-2", "approver", "zone-north")

        # Attempting to initiate a zone='zone-north' request whose action_payload
        # claims zone=None (campus-wide), zone='zone-south', or omits 'zone' MUST fail!
        for bad_payload in (
            {"grantee_ref": "r-okafor", "capability_name": "approver", "zone": None},
            {"grantee_ref": "r-okafor", "capability_name": "approver", "zone": "zone-south"},
            {"grantee_ref": "r-okafor", "capability_name": "approver"},
        ):
            with self.subTest(bad_payload=bad_payload):
                with self.assertRaises(ValueError):
                    dc.initiate_dual_control(
                        self.conn,
                        tenant_id=T1,
                        power_kind=dc.POWER_PRIVILEGED_CAPABILITY_GRANT,
                        target_ref="capgrant|8:r-okafor|8:approver|zone:10:zone-north",
                        action_payload=bad_payload,
                        first_actor_ref="ops-lead",
                        reason="Cross-zone escalation attempt",
                        ttl_seconds=600,
                        now=BASE_NOW,
                        zone="zone-north",
                    )

        # Even if inserted directly in storage as pending/countersigned with matching commitment,
        # countersign and consume MUST refuse zone mismatch!
        mismatch_payload = {
            "grantee_ref": "r-okafor",
            "capability_name": "approver",
            "zone": None,
        }
        mismatch_target = "capgrant|8:r-okafor|8:approver|campus"
        mismatch_comm = dc.compute_action_commitment(
            tenant_id=T1,
            power_kind=dc.POWER_PRIVILEGED_CAPABILITY_GRANT,
            target_ref=mismatch_target,
            action_payload=mismatch_payload,
            zone="zone-north",
        )
        req_id = str(uuid.uuid4())
        self.db.requests[req_id] = {
            "request_id": req_id,
            "tenant_id": T1,
            "power_kind": dc.POWER_PRIVILEGED_CAPABILITY_GRANT,
            "target_ref": mismatch_target,
            "action_commitment": mismatch_comm,
            "action_payload": mismatch_payload,
            "zone": "zone-north",
            "state": "pending",
            "first_actor_ref": "ops-lead",
            "first_operator_id": self.db.operators[(T1, "ops-lead")]["operator_id"],
            "reason": "Forged cross-zone pending row",
            "created_at": BASE_NOW,
            "ttl_seconds": 600,
            "expires_at": BASE_NOW + timedelta(seconds=600),
            "second_actor_ref": None,
            "second_operator_id": None,
            "second_reason": None,
            "countersigned_at": None,
            "refused_by_ref": None,
            "refused_operator_id": None,
            "refusal_reason": None,
            "refused_at": None,
            "consumed_at": None,
            "consumed_by_ref": None,
            "revoked_by_ref": None,
            "revoked_operator_id": None,
            "revoked_reason": None,
            "revoked_at": None,
        }
        with self.assertRaises(ValueError):
            dc.countersign_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req_id,
                expected_commitment=mismatch_comm,
                second_actor_ref="north-lead-2",
                reason="Attempting cross-zone countersign",
                now=BASE_NOW + timedelta(seconds=10),
            )
        self.db.requests[req_id]["state"] = "countersigned"
        self.db.requests[req_id]["second_actor_ref"] = "north-lead-2"
        self.db.requests[req_id]["second_operator_id"] = self.db.operators[(T1, "north-lead-2")]["operator_id"]
        self.db.requests[req_id]["second_reason"] = "Forged co-sign"
        self.db.requests[req_id]["countersigned_at"] = BASE_NOW + timedelta(seconds=10)
        with self.assertRaises(ValueError):
            dc.consume_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req_id,
                power_kind=dc.POWER_PRIVILEGED_CAPABILITY_GRANT,
                target_ref=mismatch_target,
                action_payload=mismatch_payload,
                executed_by_ref="ops-lead",
                now=BASE_NOW + timedelta(seconds=20),
                zone="zone-north",
            )

    # ── 14. Round 3 Final Hardening Witnesses (R2-P0-1..4, R2-P1-5..7, R2-P2-8) ─

    def test_r3_p0_1_access_holder_registered_in_fold_human_act_literals(self):
        from packages.spine.store import fold
        from packages.spine.tests import test_human_act_actor as haa
        self.assertIn("access.holder_registered", fold.HUMAN_ACT_LITERALS)
        self.assertNotIn("access.holder_registered", haa.MIXED_ACTOR_LITERALS)
        self.assertIn("access.holder_registered", haa._HUMAN_ACT_PAYLOADS)

    def test_r3_p0_2_over_cap_send_is_campus_wide_only(self):
        # Zoned over_cap_send MUST be refused at build, initiate, authorize, and dispatch
        with self.assertRaises(ValueError):
            dc.build_over_cap_send_payload(
                notice_id=NOTICE_1,
                recipient_count=200,
                artifact_hash=HASH_A,
                zone="zone-north",
            )
        with self.assertRaises(ValueError):
            dc.initiate_over_cap_send(
                self.conn,
                tenant_id=T1,
                notice_id=NOTICE_1,
                recipient_count=200,
                artifact_hash=HASH_A,
                first_actor_ref="ops-lead",
                reason="Zoned over-cap escalation attempt",
                ttl_seconds=600,
                now=BASE_NOW,
                zone="zone-north",
            )
        # Zoned-only approver (ops-lead) cannot initiate campus-wide over_cap_send
        with self.assertRaises(PermissionError):
            dc.initiate_over_cap_send(
                self.conn,
                tenant_id=T1,
                notice_id=NOTICE_1,
                recipient_count=200,
                artifact_hash=HASH_A,
                first_actor_ref="ops-lead",
                reason="Zoned approver trying campus-wide over-cap",
                ttl_seconds=600,
                now=BASE_NOW,
                zone=None,
            )
        # dispatch refuses caller-chosen dual_control_zone
        with self.assertRaises(ValueError):
            dispatch_mod.current_epoch(
                self.conn,
                tenant_id=T1,
                notice_id=NOTICE_1,
                dual_control_request_id=NOTICE_2,
                dual_control_zone="zone-north",
            )
        # 0157 SQL CHECK permits non-NULL zone ONLY for privileged_capability_grant
        sql = (
            pathlib.Path(__file__).resolve().parents[3]
            / "db" / "migrations" / "0157_two_human_dual_control.sql"
        ).read_text(encoding="utf-8")
        self.assertIn("zone IS NULL OR power_kind = 'privileged_capability_grant'", sql)

    def test_r3_p0_3_freeze_blocks_spine_app_platform_hijack_and_single_actor_lift(self):
        self.db.global_frozen = True
        app_conn = self.db.open_session(T1, db_user="spine_app", is_super=False)

        # (a) spine_app CANNOT initiate or lift platform-wide global_send_freeze
        with self.assertRaises(PermissionError):
            freeze_mod.initiate_global_freeze_change(
                app_conn,
                tenant_id=T1,
                frozen=False,
                first_actor_ref="dean-rivera",
                reason="Rival tenant spine_app hijack attempt",
                ttl_seconds=600,
                now=BASE_NOW,
            )
        with self.assertRaises(PermissionError):
            freeze_mod.set_freeze(
                app_conn,
                actor_ref="single-bypasser",
                reason="Single-actor global lift bypass under spine_app",
                frozen=False,
                tenant_id=None,
            )
        with self.assertRaises(PermissionError):
            freeze_mod.set_freeze(
                app_conn,
                actor_ref="single-bypasser",
                reason="Global throw under spine_app",
                frozen=True,
                tenant_id=None,
            )
        self.assertTrue(self.db.global_frozen)

        # (b) Per Founder Ruling R2 (0083), single-named-human campus freeze
        #     throw & lift behave uniformly across DB roles (`spine_app` and
        #     platform role), while opt-in two-human dual-control freeze lifts
        #     (`lift_tenant_freeze` / `dual_control_request_id`) remain strict!
        freeze_mod.set_freeze(
            app_conn,
            actor_ref="dean-rivera",
            reason="Campus safety brake",
            frozen=True,
            tenant_id=T1,
        )
        self.assertTrue(self.db.tenant_frozen[T1])
        freeze_mod.set_freeze(
            app_conn,
            actor_ref="dean-rivera",
            reason="Campus safety brake lifted (Ruling R2)",
            frozen=False,
            tenant_id=T1,
        )
        self.assertFalse(self.db.tenant_frozen[T1])
        freeze_mod.set_freeze(
            app_conn,
            actor_ref="dean-rivera",
            reason="Campus safety brake re-thrown for dual-control lift",
            frozen=True,
            tenant_id=T1,
        )
        self.assertTrue(self.db.tenant_frozen[T1])

        # Opt-in tenant freeze lift under spine_app WITH two-human dual control succeeds!
        t_req = freeze_mod.initiate_tenant_freeze_change(
            app_conn,
            tenant_id=T1,
            frozen=False,
            first_actor_ref="dean-rivera",
            reason="Campus audit complete; lift tenant freeze",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            app_conn,
            tenant_id=T1,
            request_id=t_req.request_id,
            expected_commitment=t_req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Confirmed safe to lift campus freeze",
            now=BASE_NOW + timedelta(seconds=10),
        )
        lifted_t = freeze_mod.lift_tenant_freeze(
            app_conn,
            tenant_id=T1,
            request_id=t_req.request_id,
            actor_ref="dean-rivera",
            reason="Lifting tenant freeze under dual control",
            now=BASE_NOW + timedelta(seconds=15),
        )
        self.assertEqual(lifted_t.state, "consumed")
        self.assertFalse(self.db.tenant_frozen[T1])

    def test_r3_p1_5_0157_pending_to_revoked_forbids_second_fields(self):
        sql = (
            pathlib.Path(__file__).resolve().parents[3]
            / "db" / "migrations" / "0157_two_human_dual_control.sql"
        ).read_text(encoding="utf-8")
        self.assertIn("revoking a pending dual-control request cannot fabricate countersignature fields", sql)

    def test_r3_p1_6_inactive_operator_refused_and_canonical_handle_stored(self):
        req = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="graph-r3-p1-6",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Inactive executor refusal witness",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-signed for P1-6",
            now=BASE_NOW + timedelta(seconds=10),
        )
        # Deactivated operator MUST raise PermissionError (NEVER fall back to system_job!)
        with self.assertRaises(PermissionError):
            dc.authorize_structural_graph_edit(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                graph_id="graph-r3-p1-6",
                release_hash=HASH_A,
                executed_by_ref="former-dean",
                now=BASE_NOW + timedelta(seconds=15),
            )
        self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")

        # Active operator passed by UUID stores canonical HANDLE in BOTH consumed_by_ref AND _actor['ref']!
        dean_uuid = self.db.operators[(T1, "dean-rivera")]["operator_id"]
        consumed = dc.authorize_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            graph_id="graph-r3-p1-6",
            release_hash=HASH_A,
            executed_by_ref=dean_uuid,
            now=BASE_NOW + timedelta(seconds=20),
        )
        self.assertEqual(consumed.consumed_by_ref, "dean-rivera")
        self.assertEqual(
            self.db.staged_events[-1]["payload"]["_actor"],
            {"type": "human", "ref": "dean-rivera"},
        )

        # Inactive operator cannot execute freeze.lift_global_freeze either
        self.db.global_frozen = True
        frz_req = freeze_mod.initiate_global_freeze_change(
            self.conn,
            tenant_id=T1,
            frozen=False,
            first_actor_ref="dean-rivera",
            reason="P1-6 freeze inactive executor witness",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=frz_req.request_id,
            expected_commitment=frz_req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-signed for freeze P1-6",
            now=BASE_NOW + timedelta(seconds=10),
        )
        with self.assertRaises(PermissionError):
            freeze_mod.lift_global_freeze(
                self.conn,
                tenant_id=T1,
                request_id=frz_req.request_id,
                actor_ref="former-dean",
                reason="Inactive operator attempting freeze lift",
                now=BASE_NOW + timedelta(seconds=15),
            )
        self.assertTrue(self.db.global_frozen)

    def test_r3_p1_7_verify_hold_epoch_consumes_and_send_accepts_dual_control(self):
        import inspect
        from packages.spine.notify import send as send_mod

        # send.py public entry points accept optional dual_control_request_id
        for fn in (send_mod.run_send, send_mod.resume_send, send_mod.release_deferred):
            sig = inspect.signature(fn)
            self.assertIn(
                "dual_control_request_id",
                sig.parameters,
                f"{fn.__name__} must accept optional dual_control_request_id",
            )

        # verify_hold_epoch consumes a countersigned grant on first release and
        # prevents reusing it on another notice
        req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Hold release single-use witness",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-signed for hold release",
            now=BASE_NOW + timedelta(seconds=10),
        )
        # verify_consumed_for_hold helper verifies already-consumed grant for same notice,
        # refuses different notice, and refuses deactivated signer
        dc.authorize_over_cap_send(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            executed_by_ref="dispatch-hold",
            now=BASE_NOW + timedelta(seconds=15),
            zone=None,
            consume=True,
        )
        verified = dc.verify_consumed_over_cap_send(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            now=BASE_NOW + timedelta(seconds=20),
        )
        self.assertEqual(verified.state, "consumed")
        with self.assertRaises(ValueError):
            dc.verify_consumed_over_cap_send(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                notice_id=NOTICE_2,
                recipient_count=200,
                artifact_hash=HASH_A,
                now=BASE_NOW + timedelta(seconds=20),
            )
        self.db.set_active(T1, "provost-chen", False)
        with self.assertRaises(PermissionError):
            dc.verify_consumed_over_cap_send(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                notice_id=NOTICE_1,
                recipient_count=200,
                artifact_hash=HASH_A,
                now=BASE_NOW + timedelta(seconds=25),
            )
        self.db.set_active(T1, "provost-chen", True)

    def test_r3_p2_8_braille_whitespace_isfinite_and_docstring(self):
        sql = (
            pathlib.Path(__file__).resolve().parents[3]
            / "db" / "migrations" / "0157_two_human_dual_control.sql"
        ).read_text(encoding="utf-8")
        # (a) 0157 guards against Braille Blank (U+2800) / Mongolian FVS / VS Supplement
        self.assertIn("\\u2800", sql)
        # (c) 0157 enforces isfinite() on all 6 timestamp columns
        for col in ("created_at", "expires_at", "countersigned_at", "refused_at", "revoked_at", "consumed_at"):
            self.assertIn(f"isfinite({col})", sql)
        # (b) Leading/trailing whitespace is REJECTED (no silent .strip())
        for padded in (" dean-rivera", "dean-rivera ", "  dean-rivera  ", "\tdean-rivera"):
            with self.subTest(padded=repr(padded)):
                with self.assertRaises(ValueError):
                    dc.canonicalize_actor_ref(padded)
                with self.assertRaises(ValueError):
                    dc.validate_target_ref(padded)
        # (a) countersign_dual_control rejects forged pending row carrying U+2800 in reason
        req = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="graph-r3-p2-8",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Valid initial reason",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        self.db.requests[req.request_id]["reason"] = "\u2800"
        with self.assertRaises(ValueError):
            dc.countersign_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                expected_commitment=req.action_commitment,
                second_actor_ref="provost-chen",
                reason="Attempting to countersign forged Braille reason",
                now=BASE_NOW + timedelta(seconds=10),
            )
        # (d) Docstring discloses Phase 3B wiring scope for structural_graph_edit & privileged_capability_grant
        self.assertIn("Phase 3B", dc.__doc__ or "")

    def test_r3_attacker_p0_3_set_freeze_rejects_non_bool_frozen_strings(self):
        """P0 #3: set_freeze must strictly require isinstance(frozen, bool) so
        string 'false'/'0'/'off'/'no'/'f' cannot bypass `not frozen` under spine_app."""
        app_conn = self.db.open_session(T1, db_user="spine_app", is_super=False)
        freeze_mod.set_freeze(
            app_conn,
            actor_ref="dean-rivera",
            reason="Freeze before string-bool bypass probe",
            frozen=True,
            tenant_id=T1,
        )
        self.assertTrue(self.db.tenant_frozen[T1])
        for bad_frozen in ("false", "0", "off", "no", "f", 0, 1, "true"):
            with self.subTest(frozen=bad_frozen):
                with self.assertRaises(ValueError):
                    freeze_mod.set_freeze(
                        app_conn,
                        actor_ref="single-bypasser",
                        reason="Non-bool frozen bypass attempt",
                        frozen=bad_frozen,  # type: ignore[arg-type]
                        tenant_id=T1,
                    )
        self.assertTrue(self.db.tenant_frozen[T1])

    def test_r4_p0_verify_hold_epoch_fictional_only_rolls_back_dual_control_on_live_tenant(self):
        """#2299 P0: verify_hold_epoch(..., fictional_only=True, dual_control_request_id=...)
        on a live (synthetic=False) tenant MUST raise NotFictional (never swallowed into
        EpochStale), lock spine.tenants FOR SHARE, and roll back BOTH dual_control_requests
        (stays 'countersigned') and spine.event_staging (zero consumed events)."""
        from unittest import mock
        from packages.spine.notify.aggregate_cap import AggregateCapDecision

        req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Fictional-only live-cutover rollback witness",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-signed over-cap hold release",
            now=BASE_NOW + timedelta(seconds=10),
        )
        staged_before = len(self.db.staged_events)
        tenant_lock_sqls: list[str] = []
        orig_execute = _FakeCursor.execute
        snap_id = "00000000-0000-4000-8000-000000000999"

        def hold_execute(cur_self, sql, params=None):
            norm = " ".join(sql.split())
            if norm.startswith("SELECT pg_advisory_xact_lock("):
                cur_self._rows = [(None,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT n.state, n.approval_id, a.artifact->>'snapshot_id'"):
                cur_self._rows = [(
                    "dispatching",
                    "00000000-0000-4000-8000-000000000888",
                    snap_id,
                    None,
                    False,
                    "dean-rivera",
                    {"snapshot_id": snap_id},
                    HASH_A,
                    "rel-1",
                    "tpl-1",
                    {},
                    "stay clear",
                    False,
                )]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT EXISTS(SELECT 1 FROM spine.approval_tokens"):
                cur_self._rows = [(False, True)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"):
                cur_self._rows = [({"cap": 150},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value FROM spine.send_policy WHERE policy_key = 'global_send_freeze'"):
                cur_self._rows = [({"frozen": False},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT frozen FROM spine.tenant_send_freeze"):
                cur_self._rows = [(False,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT recipient_count FROM spine.impact_snapshots"):
                cur_self._rows = [(200,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT state FROM spine.dual_control_requests WHERE tenant_id = %s AND request_id = %s"):
                rec = self.db.requests.get(params[1])
                cur_self._rows = [(rec["state"],)] if rec and rec["tenant_id"] == params[0] else []
                cur_self._idx = 0
                return
            if norm.startswith("SELECT synthetic FROM spine.tenants"):
                tenant_lock_sqls.append(norm)
                cur_self._rows = [(False,)]
                cur_self._idx = 0
                return
            return orig_execute(cur_self, sql, params)

        _allow_agg = (
            AggregateCapDecision(
                allowed=True,
                held_prior=False,
                cap=150,
                window_seconds=86400,
                prior_distinct=0,
                candidate_distinct=200,
                combined_distinct=200,
                in_flight_distinct=0,
            ),
            BASE_NOW + timedelta(seconds=20),
        )

        with mock.patch.object(_FakeCursor, "execute", hold_execute), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=_allow_agg):
            with self.assertRaises(dispatch_mod.NotFictional):
                dispatch_mod.verify_hold_epoch(
                    self.conn,
                    tenant_id=T1,
                    notice_id=NOTICE_1,
                    fictional_only=True,
                    dual_control_request_id=req.request_id,
                    dual_control_now=BASE_NOW + timedelta(seconds=20),
                )
        self.assertTrue(
            any("FOR SHARE" in s for s in tenant_lock_sqls),
            f"expected FOR SHARE lock on spine.tenants, got {tenant_lock_sqls}",
        )
        self.assertEqual(
            self.db.requests[req.request_id]["state"],
            "countersigned",
            "fictional_only verify_hold_epoch burned a live campus dual-control grant!",
        )
        self.assertEqual(
            len(self.db.staged_events),
            staged_before,
            "fictional_only verify_hold_epoch leaked a consumed event into event_staging!",
        )

    # ── Round 2 Side-Kick BLOCK Cures (P0-2..P2-8c) ────────────────────────

    def test_r2_p0_2_and_p2_8c_freeze_ruling_r2_uniform_and_shield_seat_barred(self):
        """[P0-2] + [P2-8c]: set_freeze without dual_control_request_id behaves uniformly
        across DB roles for tenant freeze per Founder Ruling R2 (while spine_app stays
        barred from global_send_freeze); shield seats (shield_officer, shield_backup),
        EVEN when dual-roled with approver, are barred from initiating, countersigning,
        authorizing, or executing operational freeze ceremonies (Ruling 140)."""
        from packages.spine import roles as roles_mod

        app_conn = self.db.open_session(T1, db_user="spine_app", is_super=False)

        # 1. Ruling R2: single-named-human tenant freeze throw & lift behave uniformly under spine_app
        freeze_mod.set_freeze(
            app_conn,
            actor_ref="dean-rivera",
            reason="Campus safety brake (R2)",
            frozen=True,
            tenant_id=T1,
        )
        self.assertTrue(self.db.tenant_frozen[T1])
        freeze_mod.set_freeze(
            app_conn,
            actor_ref="dean-rivera",
            reason="Hazard cleared (R2)",
            frozen=False,
            tenant_id=T1,
        )
        self.assertFalse(self.db.tenant_frozen[T1])

        # spine_app STILL cannot touch platform-wide global_send_freeze
        with self.assertRaises(PermissionError):
            freeze_mod.set_freeze(
                app_conn,
                actor_ref="dean-rivera",
                reason="Global throw attempt under spine_app",
                frozen=True,
                tenant_id=None,
            )

        # 2. [P2-8c] Ruling 140: dual-roled shield_officer and shield_backup barred across freeze ceremony
        self.db.add_operator(T1, "dual-shield-off", active=True)
        self.db.add_role(T1, "dual-shield-off", "approver", None)
        self.db.add_role(T1, "dual-shield-off", "shield_officer", None)
        self.db.add_operator(T1, "dual-shield-bak", active=True)
        self.db.add_role(T1, "dual-shield-bak", "approver", None)
        self.db.add_role(T1, "dual-shield-bak", "shield_backup", None)

        for shield_actor in ("dual-shield-off", "dual-shield-bak"):
            with self.subTest(shield_actor=shield_actor):
                # Cannot initiate global or tenant freeze change
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    freeze_mod.initiate_global_freeze_change(
                        self.conn,
                        tenant_id=T1,
                        frozen=False,
                        first_actor_ref=shield_actor,
                        reason="Shield seat global freeze initiate attempt",
                        ttl_seconds=600,
                        now=BASE_NOW,
                    )
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    freeze_mod.initiate_tenant_freeze_change(
                        app_conn,
                        tenant_id=T1,
                        frozen=False,
                        first_actor_ref=shield_actor,
                        reason="Shield seat tenant freeze initiate attempt",
                        ttl_seconds=600,
                        now=BASE_NOW,
                    )

        # Lawful initiation by dean-rivera, then shield seats CANNOT countersign
        g_req = freeze_mod.initiate_global_freeze_change(
            self.conn,
            tenant_id=T1,
            frozen=False,
            first_actor_ref="dean-rivera",
            reason="Lift global freeze after audit",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        for shield_actor in ("dual-shield-off", "dual-shield-bak"):
            with self.assertRaises(roles_mod.ShieldSeatRefused):
                dc.countersign_dual_control(
                    self.conn,
                    tenant_id=T1,
                    request_id=g_req.request_id,
                    expected_commitment=g_req.action_commitment,
                    second_actor_ref=shield_actor,
                    reason="Shield seat countersign attempt",
                    now=BASE_NOW + timedelta(seconds=5),
                )

        # Countersigned by provost-chen, then shield seats CANNOT authorize or execute lift
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=g_req.request_id,
            expected_commitment=g_req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Confirmed safe to lift global freeze",
            now=BASE_NOW + timedelta(seconds=10),
        )
        self.db.global_frozen = True
        for shield_actor in ("dual-shield-off", "dual-shield-bak"):
            with self.assertRaises(roles_mod.ShieldSeatRefused):
                freeze_mod.authorize_global_freeze_change(
                    self.conn,
                    tenant_id=T1,
                    request_id=g_req.request_id,
                    frozen=False,
                    executed_by_ref=shield_actor,
                    now=BASE_NOW + timedelta(seconds=12),
                    consume=False,
                )
            with self.assertRaises(roles_mod.ShieldSeatRefused):
                freeze_mod.lift_global_freeze(
                    self.conn,
                    tenant_id=T1,
                    request_id=g_req.request_id,
                    actor_ref=shield_actor,
                    reason="Shield seat execution attempt",
                    now=BASE_NOW + timedelta(seconds=15),
                )
        self.assertTrue(self.db.global_frozen)
        self.assertEqual(self.db.requests[g_req.request_id]["state"], "countersigned")

        # Tenant freeze lift execution also bars shield seats (and rolls back)
        t_req = freeze_mod.initiate_tenant_freeze_change(
            app_conn,
            tenant_id=T1,
            frozen=False,
            first_actor_ref="dean-rivera",
            reason="Lift tenant freeze under dual control",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            app_conn,
            tenant_id=T1,
            request_id=t_req.request_id,
            expected_commitment=t_req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Confirmed safe to lift tenant freeze",
            now=BASE_NOW + timedelta(seconds=10),
        )
        self.db.tenant_frozen[T1] = True
        with self.assertRaises(roles_mod.ShieldSeatRefused):
            freeze_mod.lift_tenant_freeze(
                app_conn,
                tenant_id=T1,
                request_id=t_req.request_id,
                actor_ref="dual-shield-off",
                reason="Shield seat tenant lift attempt",
                now=BASE_NOW + timedelta(seconds=15),
            )
        self.assertTrue(self.db.tenant_frozen[T1])
        self.assertEqual(self.db.requests[t_req.request_id]["state"], "countersigned")

    def test_r2_p0_3_rolling_window_aggregate_cap_honors_dual_control_in_current_epoch_and_hold(self):
        """[P0-3]: Rolling-window aggregate-cap breach (80 prior + 100 candidate = 180 > 150)
        with single_over_cap=False (100 <= 150) MUST honor a valid over_cap_send dual-control
        grant in BOTH current_epoch() and verify_hold_epoch(), while still refusing without
        one and never burning a grant when under-cap or frozen."""
        from unittest import mock
        from packages.spine.notify.aggregate_cap import AggregateCapDecision

        req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=100,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Rolling window 80+100=180 > 150 two-human override",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Confirmed 100-person notice after 80-person prior",
            now=BASE_NOW + timedelta(seconds=10),
        )
        snap_id = "00000000-0000-4000-8000-000000000901"
        approval_id = "00000000-0000-4000-8000-000000000801"
        orig_execute = _FakeCursor.execute

        def epoch_execute(cur_self, sql, params=None):
            norm = " ".join(sql.split())
            if norm.startswith("SELECT n.state, n.approval_id, s.graph_release_ref, n.expiry"):
                cur_self._rows = [("approved", approval_id, "rel-1", None, False)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT token_id FROM spine.approval_tokens"):
                cur_self._rows = [("tok-1",)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT artifact->>'snapshot_id', approver_ref, artifact, rendering_hash FROM spine.approvals"):
                cur_self._rows = [(snap_id, "dean-rivera", {"snapshot_id": snap_id}, HASH_A)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT policy_key, value, version FROM spine.send_policy"):
                cur_self._rows = [
                    ("global_send_freeze", {"frozen": False}, 1),
                    ("blast_radius_cap", {"cap": 150, "window_seconds": 86400}, 1),
                ]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT frozen, version FROM spine.tenant_send_freeze"):
                cur_self._rows = [(False, 0)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT recipient_count FROM spine.impact_snapshots"):
                cur_self._rows = [(100,)]
                cur_self._idx = 0
                return
            return orig_execute(cur_self, sql, params)

        def fake_agg(_cur, **kw):
            if kw.get("dual_control_authorized"):
                return (
                    AggregateCapDecision(
                        allowed=True, held_prior=False, cap=150, window_seconds=86400,
                        prior_distinct=80, candidate_distinct=100, combined_distinct=180,
                        in_flight_distinct=180,
                    ),
                    BASE_NOW + timedelta(seconds=20),
                )
            return (
                AggregateCapDecision(
                    allowed=False, held_prior=False, cap=150, window_seconds=86400,
                    prior_distinct=80, candidate_distinct=100, combined_distinct=180,
                    in_flight_distinct=180, reason="80 + 100 = 180 > 150",
                ),
                BASE_NOW + timedelta(seconds=20),
            )

        with mock.patch.object(_FakeCursor, "execute", epoch_execute), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", side_effect=fake_agg):
            # Without dual_control_request_id -> AggregateCapExceeded
            with self.assertRaises(dispatch_mod.AggregateCapExceeded):
                dispatch_mod.current_epoch(self.conn, tenant_id=T1, notice_id=NOTICE_1)
            # With valid countersigned grant -> succeeds and pins dual_control_request_id!
            ep = dispatch_mod.current_epoch(
                self.conn,
                tenant_id=T1,
                notice_id=NOTICE_1,
                dual_control_request_id=req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )
            self.assertEqual(ep["policy_cap"]["dual_control_request_id"], req.request_id)
            self.assertEqual(ep["policy_cap"]["dual_control_commitment"], req.action_commitment_hex)

        # verify_hold_epoch for rolling-window breach (100 <= 150, 80+100=180 > 150)
        def hold_execute(cur_self, sql, params=None):
            norm = " ".join(sql.split())
            if norm.startswith("SELECT pg_advisory_xact_lock("):
                cur_self._rows = [(None,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT n.state, n.approval_id, a.artifact->>'snapshot_id'"):
                cur_self._rows = [(
                    "dispatching", approval_id, snap_id, None, False,
                    "dean-rivera", {"snapshot_id": snap_id}, HASH_A,
                    "rel-1", "tpl-1", {}, "stay clear", False,
                )]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT EXISTS(SELECT 1 FROM spine.approval_tokens"):
                cur_self._rows = [(False, True)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"):
                cur_self._rows = [({"cap": 150, "window_seconds": 86400},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value FROM spine.send_policy WHERE policy_key = 'global_send_freeze'"):
                cur_self._rows = [({"frozen": self.db.global_frozen},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT frozen FROM spine.tenant_send_freeze"):
                cur_self._rows = [(False,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT recipient_count FROM spine.impact_snapshots"):
                cur_self._rows = [(100,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT state FROM spine.dual_control_requests WHERE tenant_id = %s AND request_id = %s"):
                rec = self.db.requests.get(params[1])
                cur_self._rows = [(rec["state"],)] if rec and rec["tenant_id"] == params[0] else []
                cur_self._idx = 0
                return
            return orig_execute(cur_self, sql, params)

        # Under live freeze: MUST NOT burn the fresh grant
        self.db.global_frozen = True
        with mock.patch.object(_FakeCursor, "execute", hold_execute), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", side_effect=fake_agg):
            with self.assertRaises(dispatch_mod.EpochStale):
                dispatch_mod.verify_hold_epoch(
                    self.conn,
                    tenant_id=T1,
                    notice_id=NOTICE_1,
                    dual_control_request_id=req.request_id,
                    dual_control_now=BASE_NOW + timedelta(seconds=20),
                )
        self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")
        self.db.global_frozen = False

        # Unfrozen rolling-window hold release WITH dual_control_request_id -> consumes & succeeds!
        with mock.patch.object(_FakeCursor, "execute", hold_execute), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", side_effect=fake_agg), \
             mock.patch.object(dispatch_mod, "_is_notice_sendable_for_thaw", return_value=True):
            dispatch_mod.verify_hold_epoch(
                self.conn,
                tenant_id=T1,
                notice_id=NOTICE_1,
                dual_control_request_id=req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )
        self.assertEqual(self.db.requests[req.request_id]["state"], "consumed")

    def test_r2_p1_4_aggregate_cap_exempts_verified_dual_control_priors_across_all_three_sources(self):
        """[P1-4]: A prior 200-person dispatch authorized via spine.dual_control_requests
        (over_cap_send) MUST NOT poison the 24h single-signature rolling window across
        Source 1 (outbox), Source 2 (delivery_projections), and Source 3 (live claims)."""
        from packages.spine.notify.aggregate_cap import check_windowed_aggregate_cap

        nid_cand = NOTICE_1
        nid_dc_s1 = NOTICE_2
        nid_dc_s2 = "33333333-3333-4333-8333-333333333333"
        nid_dc_s3 = "44444444-4444-4444-8444-444444444444"
        seen_sqls: list[str] = []

        class _DCExemptCursor:
            def __init__(self):
                self.sql = ""
            def execute(self, sql, params=None):
                self.sql = " ".join(sql.split())
                seen_sqls.append(self.sql)
            def fetchone(self):
                if "current_tenant" in self.sql or "app.tenant_id" in self.sql:
                    return (T1,)
                if "aggregate_cap_hold" in self.sql:
                    return None
                if "FROM spine.notices n" in self.sql:
                    return ("00000000-0000-4000-8000-00000000a001", "dean-rivera", {}, 50, [])
                return (T1,)
            def fetchall(self):
                if "FROM spine.outbox o" in self.sql and "o.state IN ('executed', 'acknowledged')" in self.sql:
                    return [(nid_dc_s1, BASE_NOW - timedelta(minutes=5),
                             "dean-rivera", {}, 200, [], True, False, True)]
                if "FROM spine.delivery_projections d" in self.sql and "GROUP BY d.notice_id" in self.sql:
                    return [(nid_dc_s2, BASE_NOW - timedelta(minutes=4),
                             "dean-rivera", {}, [f"p-{i:03d}" for i in range(200)], True)]
                if "FROM spine.outbox o" in self.sql and "o.state = 'claimed'" in self.sql:
                    return [(nid_dc_s3, "dean-rivera", {}, 200, [], True)]
                if "AS counted" in self.sql:
                    return [(f"cand-{i:03d}", True) for i in range(50)]
                return []

        decision, _ = check_windowed_aggregate_cap(
            _DCExemptCursor(),
            tenant_id=T1,
            notice_id=nid_cand,
            cap=150,
            window_seconds=86400,
            window_clock=BASE_NOW,
            include_live_claims=True,
        )
        self.assertTrue(decision.allowed, decision.reason)
        self.assertEqual(decision.prior_distinct, 0)
        self.assertEqual(decision.candidate_distinct, 50)
        self.assertEqual(decision.in_flight_distinct, 50)

        # Verify ALL 3 source SQL queries explicitly verify spine.dual_control_requests
        src1 = [s for s in seen_sqls if "FROM spine.outbox o" in s and "o.state IN ('executed', 'acknowledged')" in s]
        src2 = [s for s in seen_sqls if "FROM spine.delivery_projections d" in s and "GROUP BY d.notice_id" in s]
        src3 = [s for s in seen_sqls if "FROM spine.outbox o" in s and "o.state = 'claimed'" in s]
        self.assertEqual(len(src1), 1)
        self.assertEqual(len(src2), 1)
        self.assertEqual(len(src3), 1)
        for label, sql in (("Source 1", src1[0]), ("Source 2", src2[0]), ("Source 3", src3[0])):
            self.assertIn("spine.dual_control_requests", sql, f"{label} missing dual_control_requests check")
            self.assertIn("over_cap_send", sql, f"{label} missing over_cap_send power_kind filter")
            self.assertIn("dual_control_request_id", sql, f"{label} missing claimed_epoch pin check")
            self.assertIn("second_actor_ref", sql, f"{label} missing distinct second actor check")
        self.assertIn("'consumed'", src1[0])
        self.assertIn("'consumed'", src2[0])
        self.assertIn("'countersigned'", src3[0])

    def test_r2_p1_6_isolation_level_rejected_and_locking_enforced_across_mutators(self):
        """[P1-6]: conn.isolation_level=REPEATABLE_READ/SERIALIZABLE rejected BEFORE opening
        conn.transaction(); _assert_tx_read_committed runs inside every mutator; every mutator
        acquires FOR SHARE on spine.operators and LOCK TABLE spine.operator_roles IN SHARE MODE."""
        # 1. conn.isolation_level = REPEATABLE_READ rejected even when server default outside tx is read committed
        for bad_iso in (
            psycopg.IsolationLevel.REPEATABLE_READ,
            psycopg.IsolationLevel.SERIALIZABLE,
            psycopg.IsolationLevel.READ_UNCOMMITTED,
        ):
            with self.subTest(isolation_level=bad_iso):
                bad_conn = self.db.open_session(
                    T1,
                    isolation_level=bad_iso,
                    server_isolation_level="read committed",
                )
                with self.assertRaises(ValueError):
                    dc.initiate_structural_graph_edit(
                        bad_conn,
                        tenant_id=T1,
                        graph_id="graph-iso-probe",
                        release_hash=HASH_A,
                        first_actor_ref="dean-rivera",
                        reason="Repeatable read connection probe",
                        ttl_seconds=600,
                        now=BASE_NOW,
                    )

        # 2. Inside-tx isolation override caught by _assert_tx_read_committed in mutators
        tx_bad_conn = self.db.open_session(
            T1,
            isolation_level=psycopg.IsolationLevel.READ_COMMITTED,
            server_isolation_level="read committed",
            tx_isolation_level="repeatable read",
        )
        with self.assertRaises(ValueError):
            dc.initiate_structural_graph_edit(
                tx_bad_conn,
                tenant_id=T1,
                graph_id="graph-tx-iso-probe",
                release_hash=HASH_A,
                first_actor_ref="dean-rivera",
                reason="In-tx repeatable read probe",
                ttl_seconds=600,
                now=BASE_NOW,
            )

        # 3. Every mutator acquires FOR SHARE on spine.operators and LOCK TABLE spine.operator_roles IN SHARE MODE
        self.db.executed_sql.clear()
        req = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="graph-lock-check",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Verify lock ordering on initiate",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        self.assertTrue(
            any("FROM spine.operators" in s and "FOR SHARE" in s for s in self.db.executed_sql),
            f"initiate missing FOR SHARE on spine.operators: {self.db.executed_sql}",
        )
        self.assertIn("LOCK TABLE spine.operator_roles IN SHARE MODE", self.db.executed_sql)

        self.db.executed_sql.clear()
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Verify lock ordering on countersign",
            now=BASE_NOW + timedelta(seconds=5),
        )
        idx_dcr = next(i for i, s in enumerate(self.db.executed_sql) if "FROM spine.dual_control_requests" in s and "FOR UPDATE" in s)
        idx_op = next(i for i, s in enumerate(self.db.executed_sql) if "FROM spine.operators" in s and "FOR SHARE" in s)
        idx_roles = next(i for i, s in enumerate(self.db.executed_sql) if s == "LOCK TABLE spine.operator_roles IN SHARE MODE")
        self.assertLess(idx_dcr, idx_op)
        self.assertLess(idx_op, idx_roles)

        self.db.executed_sql.clear()
        dc.consume_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            power_kind=dc.POWER_STRUCTURAL_GRAPH_EDIT,
            target_ref="graph-lock-check",
            action_payload={"graph_id": "graph-lock-check", "release_hash": HASH_A.hex()},
            executed_by_ref="dean-rivera",
            now=BASE_NOW + timedelta(seconds=10),
        )
        idx_dcr = next(i for i, s in enumerate(self.db.executed_sql) if "FROM spine.dual_control_requests" in s and "FOR UPDATE" in s)
        idx_roles = next(i for i, s in enumerate(self.db.executed_sql) if s == "LOCK TABLE spine.operator_roles IN SHARE MODE")
        last_op_lock = max(i for i, s in enumerate(self.db.executed_sql) if "FROM spine.operators" in s and "FOR SHARE" in s)
        self.assertLess(idx_dcr, last_op_lock)
        self.assertLess(last_op_lock, idx_roles)

    def test_r2_p1_7_migration_0157_replica_restore_guard(self):
        """[P1-7]: 0157 trigger allows pg_restore INSERTs under session_replication_role='replica'
        while keeping DELETE/TRUNCATE/UPDATE unconditionally guarded."""
        sql = (
            pathlib.Path(__file__).resolve().parents[3]
            / "db" / "migrations" / "0157_two_human_dual_control.sql"
        ).read_text(encoding="utf-8")
        idx_del = sql.index("IF TG_OP IN ('DELETE', 'TRUNCATE')")
        idx_ins = sql.index("IF TG_OP = 'INSERT'")
        idx_rep = sql.index("session_replication_role")
        idx_pend = sql.index("IF NEW.state <> 'pending'")
        self.assertLess(idx_del, idx_ins)
        self.assertLess(idx_ins, idx_rep)
        self.assertLess(idx_rep, idx_pend)

    def test_r2_p2_8a_8b_8c_uppercase_uuid_five_invisible_fillers_and_clock_timestamp(self):
        """[P2-8a/8b/8c]: uppercase dual_control_request_id canonicalized in prepare_proceed_to_wire;
        5 Unicode blank fillers rejected in Python & 0157 CHECK; clock_timestamp() used in dispatch."""
        import inspect
        from unittest import mock

        # [P2-8a]: prepare_proceed_to_wire canonicalizes uppercase dual_control_request_id
        req_uuid = "12345678-1234-4123-8123-123456789abc"
        pinned_epoch = {
            "approval": {"approval_id": "a1", "live_tokens": ["tok-1"], "signed_snapshot_id": "s1"},
            "freeze_state": {"stored": True, "global": {"frozen": False, "version": 1}, "tenant": {"frozen": False, "version": 0}},
            "policy_cap": {"stored": True, "cap": 150, "version": 1, "window_seconds": 86400, "dual_control_request_id": req_uuid},
            "graph_release": "rel-1",
        }
        orig_execute = _FakeCursor.execute

        def outbox_execute(cur_self, sql, params=None):
            norm = " ".join(sql.split())
            if norm.startswith("SELECT payload_ref, claimed_epoch, state, claimant FROM spine.outbox"):
                cur_self._rows = [({"notice_id": NOTICE_1}, pinned_epoch, "claimed", "worker-1")]
                cur_self._idx = 0
                return
            return orig_execute(cur_self, sql, params)

        with mock.patch.object(_FakeCursor, "execute", outbox_execute), \
             mock.patch.object(dispatch_mod, "current_epoch", return_value=pinned_epoch):
            nid, ep = dispatch_mod.prepare_proceed_to_wire(
                self.conn,
                tenant_id=T1,
                outbox_id="00000000-0000-4000-8000-000000000555",
                claimant="worker-1",
                dual_control_request_id=req_uuid.upper(),
            )
            self.assertEqual(nid, NOTICE_1)
            self.assertEqual(ep, pinned_epoch)

        # [P2-8b]: 5 supplementary invisible blank fillers rejected in Python AND 0157 SQL CHECK
        fillers = ("\U00013441", "\U00013442", "\U00016FE4", "\U0001BC9D", "\U0001D159")
        for ch in fillers:
            with self.subTest(codepoint=f"U+{ord(ch):04X}"):
                with self.assertRaises(ValueError):
                    dc.validate_visible_reason(f"reason {ch} text")
                with self.assertRaises(ValueError):
                    dc.canonicalize_actor_ref(f"actor{ch}ref")
                with self.assertRaises(ValueError):
                    dc.validate_target_ref(f"target{ch}ref")
        sql_0157 = (
            pathlib.Path(__file__).resolve().parents[3]
            / "db" / "migrations" / "0157_two_human_dual_control.sql"
        ).read_text(encoding="utf-8")
        for tok in ("\\U00013441", "\\U00013442", "\\U00016FE4", "\\U0001BC9D", "\\U0001D159"):
            self.assertIn(tok, sql_0157)

        # [P2-8c] + #3215: dispatch.py, freeze.py, and dual_control.py use
        # clock_timestamp() (never SELECT now()) and evaluate it post-lock inside
        # _consume_dual_control_in_tx when now is None.
        self.assertNotIn('execute("SELECT now()")', inspect.getsource(dispatch_mod))
        self.assertNotIn('execute("SELECT now()")', inspect.getsource(freeze_mod))
        self.assertIn("SELECT clock_timestamp()", inspect.getsource(dispatch_mod._db_now))
        self.assertIn("clock_timestamp()", inspect.getsource(dispatch_mod.verify_hold_epoch))
        self.assertIn("now=dual_control_now", inspect.getsource(dispatch_mod.proceed_to_wire_in_tx))
        self.assertIn("SELECT clock_timestamp()", inspect.getsource(dc._consume_dual_control_in_tx))

    # ── Round 2 Follow-Up Cures (Dispatch Race, Over-Cap Executor) ──────────

    def test_r2_followup_3_live_claim_and_claimed_to_executed_race_with_valid_dc(self):
        """Cure #3: live-claim concurrency and claimed->executed race with valid
        over_cap_send DC pin DC without stamping sticky aggregate_cap_hold,
        prepare_proceed_to_wire pins DC cleanly when live claim vanishes, active
        freeze still refuses, and genuinely under-cap sends never burn grants."""
        from unittest import mock
        from packages.spine.notify.aggregate_cap import AggregateCapDecision

        req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=100,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Concurrent 80+100=180 > 150 override",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Confirmed concurrent 80+100 override",
            now=BASE_NOW + timedelta(seconds=5),
        )
        snap_id = "00000000-0000-4000-8000-000000000902"
        approval_id = "00000000-0000-4000-8000-000000000802"
        outbox_id = "00000000-0000-4000-8000-000000000702"
        orig_execute = _FakeCursor.execute
        stored_claimed_epoch: list[dict] = []
        freeze_state = {"global": False}

        def dispatch_execute(cur_self, sql, params=None):
            norm = " ".join(sql.split())
            if norm.startswith("SELECT pg_advisory_xact_lock("):
                cur_self._rows = [(None,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT payload_ref FROM spine.outbox"):
                cur_self._rows = [({"notice_id": NOTICE_1},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT payload_ref, claimed_epoch, state, claimant FROM spine.outbox"):
                cur_self._rows = [({"notice_id": NOTICE_1}, stored_claimed_epoch[-1], "claimed", "worker-b")]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT n.state, n.approval_id, s.graph_release_ref, n.expiry"):
                cur_self._rows = [("approved", approval_id, "rel-1", None, False)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT state, approval_id FROM spine.notices"):
                cur_self._rows = [("approved", approval_id)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT token_id FROM spine.approval_tokens"):
                cur_self._rows = [("tok-1",)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT artifact->>'snapshot_id', approver_ref, artifact, rendering_hash FROM spine.approvals"):
                cur_self._rows = [(snap_id, "dean-rivera", {"snapshot_id": snap_id}, HASH_A)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT policy_key, value, version FROM spine.send_policy"):
                cur_self._rows = [
                    ("global_send_freeze", {"frozen": freeze_state["global"]}, 1),
                    ("blast_radius_cap", {"cap": 150, "window_seconds": 86400}, 1),
                ]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value, version FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"):
                cur_self._rows = [({"cap": 150, "window_seconds": 86400}, 1)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT frozen, version FROM spine.tenant_send_freeze"):
                cur_self._rows = [(False, 0)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT recipient_count FROM spine.impact_snapshots"):
                cur_self._rows = [(100,)]
                cur_self._idx = 0
                return
            if norm.startswith("UPDATE spine.outbox SET state = 'claimed'"):
                stored_claimed_epoch.append(json.loads(params[2]))
                cur_self.rowcount = 1
                cur_self._rows = []
                cur_self._idx = 0
                return
            return orig_execute(cur_self, sql, params)

        # (a) Live-claim concurrency: include_live_claims=False allows, include_live_claims=True blocks unless DC!
        def live_claim_agg(_cur, **kw):
            if kw.get("dual_control_authorized"):
                return (
                    AggregateCapDecision(
                        allowed=True, held_prior=False, cap=150, window_seconds=86400,
                        prior_distinct=0, candidate_distinct=100, combined_distinct=100,
                        in_flight_distinct=180,
                    ),
                    BASE_NOW + timedelta(seconds=10),
                )
            if kw.get("include_live_claims"):
                return (
                    AggregateCapDecision(
                        allowed=False, held_prior=False, cap=150, window_seconds=86400,
                        prior_distinct=0, candidate_distinct=100, combined_distinct=100,
                        in_flight_distinct=180, reason="live claim 80 + 100 = 180 > 150",
                    ),
                    BASE_NOW + timedelta(seconds=10),
                )
            return (
                AggregateCapDecision(
                    allowed=True, held_prior=False, cap=150, window_seconds=86400,
                    prior_distinct=0, candidate_distinct=100, combined_distinct=100,
                    in_flight_distinct=100,
                ),
                BASE_NOW + timedelta(seconds=10),
            )

        with mock.patch.object(_FakeCursor, "execute", dispatch_execute), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", side_effect=live_claim_agg), \
             mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp:
            claimed_ep = dispatch_mod.claim_for_send(
                self.conn,
                tenant_id=T1,
                outbox_id=outbox_id,
                claimant="worker-b",
                lease_seconds=60,
                dual_control_request_id=req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=10),
            )
            mock_stamp.assert_not_called()
            self.assertEqual(claimed_ep["policy_cap"]["dual_control_request_id"], req.request_id)
            self.assertEqual(stored_claimed_epoch[-1]["policy_cap"]["dual_control_request_id"], req.request_id)

            # Now Worker A's live claim vanishes before wire -> prepare_proceed_to_wire STILL matches pinned epoch!
            nid, wire_ep = dispatch_mod.prepare_proceed_to_wire(
                self.conn,
                tenant_id=T1,
                outbox_id=outbox_id,
                claimant="worker-b",
                dual_control_request_id=req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=15),
            )
            self.assertEqual(nid, NOTICE_1)
            self.assertEqual(wire_ep["policy_cap"]["dual_control_request_id"], req.request_id)

            # Active freeze STILL refuses even when _pin_dual_control=True
            freeze_state["global"] = True
            with self.assertRaises(dispatch_mod.EpochStale):
                dispatch_mod.current_epoch(
                    self.conn,
                    tenant_id=T1,
                    notice_id=NOTICE_1,
                    dual_control_request_id=req.request_id,
                    dual_control_now=BASE_NOW + timedelta(seconds=15),
                    _pin_dual_control=True,
                )
            freeze_state["global"] = False

        # (b) claimed -> executed race: initial unlocked current_epoch sees 0 prior,
        # then before locked tx another notice finishes executing (prior_distinct=80 -> 180 > 150)!
        race_phase = {"executed": False}

        def race_agg(_cur, **kw):
            if kw.get("dual_control_authorized"):
                return (
                    AggregateCapDecision(
                        allowed=True, held_prior=False, cap=150, window_seconds=86400,
                        prior_distinct=80, candidate_distinct=100, combined_distinct=180,
                        in_flight_distinct=180,
                    ),
                    BASE_NOW + timedelta(seconds=10),
                )
            if not race_phase["executed"]:
                race_phase["executed"] = True  # Worker A commits executed right after Worker B's current_epoch!
                return (
                    AggregateCapDecision(
                        allowed=True, held_prior=False, cap=150, window_seconds=86400,
                        prior_distinct=0, candidate_distinct=100, combined_distinct=100,
                        in_flight_distinct=100,
                    ),
                    BASE_NOW + timedelta(seconds=10),
                )
            return (
                AggregateCapDecision(
                    allowed=False, held_prior=False, cap=150, window_seconds=86400,
                    prior_distinct=80, candidate_distinct=100, combined_distinct=180,
                    in_flight_distinct=180, reason="80 executed + 100 = 180 > 150",
                ),
                BASE_NOW + timedelta(seconds=10),
            )

        with mock.patch.object(_FakeCursor, "execute", dispatch_execute), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", side_effect=race_agg), \
             mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp:
            race_ep = dispatch_mod.claim_for_send(
                self.conn,
                tenant_id=T1,
                outbox_id=outbox_id,
                claimant="worker-b",
                lease_seconds=60,
                dual_control_request_id=req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=10),
            )
            mock_stamp.assert_not_called()
            self.assertEqual(race_ep["policy_cap"]["dual_control_request_id"], req.request_id)

        # (c) Genuinely under-cap send (both include_live_claims=False and True allow)
        # MUST NOT pin dual_control_request_id and MUST NOT burn the grant!
        def under_cap_agg(_cur, **kw):
            return (
                AggregateCapDecision(
                    allowed=True, held_prior=False, cap=150, window_seconds=86400,
                    prior_distinct=0, candidate_distinct=100, combined_distinct=100,
                    in_flight_distinct=100,
                ),
                BASE_NOW + timedelta(seconds=10),
            )

        with mock.patch.object(_FakeCursor, "execute", dispatch_execute), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", side_effect=under_cap_agg):
            under_ep = dispatch_mod.claim_for_send(
                self.conn,
                tenant_id=T1,
                outbox_id=outbox_id,
                claimant="worker-b",
                lease_seconds=60,
                dual_control_request_id=req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=10),
            )
            self.assertNotIn("dual_control_request_id", under_ep["policy_cap"])
            self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")

    def test_r2_followup_4_authorize_over_cap_send_consume_false_enforces_executor(self):
        """Cure #4: authorize_over_cap_send(consume=False) allows system_job
        ('dispatch-fence') while rejecting dual-roled shield seats with
        ShieldSeatRefused and inactive operators with PermissionError."""
        from packages.spine import roles as roles_mod

        req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Over-cap executor check on consume=False",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign over-cap executor check",
            now=BASE_NOW + timedelta(seconds=5),
        )

        # System job 'dispatch-fence' succeeds without consuming
        verified = dc.authorize_over_cap_send(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            executed_by_ref="dispatch-fence",
            now=BASE_NOW + timedelta(seconds=10),
            consume=False,
        )
        self.assertEqual(verified.request_id, req.request_id)
        self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")

        # Dual-roled shield seats raise ShieldSeatRefused on consume=False
        self.db.add_operator(T1, "dual-shield-oc", active=True)
        self.db.add_role(T1, "dual-shield-oc", "approver", None)
        self.db.add_role(T1, "dual-shield-oc", "shield_officer", None)
        self.db.add_operator(T1, "dual-backup-oc", active=True)
        self.db.add_role(T1, "dual-backup-oc", "approver", None)
        self.db.add_role(T1, "dual-backup-oc", "shield_backup", None)
        for shield_handle in ("dual-shield-oc", "dual-backup-oc"):
            with self.subTest(shield_handle=shield_handle):
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    dc.authorize_over_cap_send(
                        self.conn,
                        tenant_id=T1,
                        request_id=req.request_id,
                        notice_id=NOTICE_1,
                        recipient_count=200,
                        artifact_hash=HASH_A,
                        executed_by_ref=shield_handle,
                        now=BASE_NOW + timedelta(seconds=10),
                        consume=False,
                    )

        # Inactive operator raises PermissionError on consume=False
        self.db.add_operator(T1, "inactive-oc", active=False)
        self.db.add_role(T1, "inactive-oc", "approver", None)
        with self.assertRaises(PermissionError):
            dc.authorize_over_cap_send(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                notice_id=NOTICE_1,
                recipient_count=200,
                artifact_hash=HASH_A,
                executed_by_ref="inactive-oc",
                now=BASE_NOW + timedelta(seconds=10),
                consume=False,
            )
        self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")

    # ── Round 3 Final Cures (P1-2 .. P2-5) ────────────────────────────────

    def test_r3_p1_2_hold_thaw_dual_control_exempts_aggregate_cap_and_resolves_across_cascade_beats(self):
        """[P1-2]: Hold-thaw consumed over_cap_send grant (no o.claimed_epoch pin):
        (a) aggregate_cap.py Sources 1 & 2 match consumed grants cryptographically
            via recipient_count + encode(a.rendering_hash, 'hex');
        (b) verify_hold_epoch's _resolve_eff_hold_dc_id resolves the consumed grant
            across subsequent cascade beats when dual_control_request_id is None."""
        from unittest import mock
        from packages.spine.notify.aggregate_cap import (
            AggregateCapDecision,
            check_windowed_aggregate_cap,
        )

        # (a) Inspect Sources 1 & 2 SQL in check_windowed_aggregate_cap
        seen_sqls: list[str] = []

        class _HoldCaptureCursor:
            def __init__(self):
                self.sql = ""
            def execute(self, sql, params=None):
                self.sql = " ".join(sql.split())
                seen_sqls.append(self.sql)
            def fetchone(self):
                if "current_tenant" in self.sql or "app.tenant_id" in self.sql:
                    return (T1,)
                if "aggregate_cap_hold" in self.sql:
                    return None
                if "FROM spine.notices n" in self.sql:
                    return ("00000000-0000-4000-8000-00000000a001", "dean-rivera", {}, 50, [])
                return (T1,)
            def fetchall(self):
                if "AS counted" in self.sql:
                    return [(f"cand-{i:03d}", True) for i in range(50)]
                return []

        check_windowed_aggregate_cap(
            _HoldCaptureCursor(),
            tenant_id=T1,
            notice_id=NOTICE_1,
            cap=150,
            window_seconds=86400,
            window_clock=BASE_NOW,
            include_live_claims=False,
        )
        src1 = [s for s in seen_sqls if "FROM spine.outbox o" in s and "o.state IN ('executed', 'acknowledged')" in s][0]
        src2 = [s for s in seen_sqls if "FROM spine.delivery_projections d" in s and "GROUP BY d.notice_id" in s][0]
        for label, sql in (("Source 1", src1), ("Source 2", src2)):
            self.assertIn("encode(a.rendering_hash, 'hex')", sql, f"{label} missing direct rendering_hash match")
            self.assertIn("recipient_count", sql, f"{label} missing direct recipient_count match")
            self.assertIn("artifact_hash", sql, f"{label} missing artifact_hash match")
        self.assertIn("spine.impact_snapshots s", src2)

        # (b) verify_hold_epoch second cascade beat with dual_control_request_id=None
        # and NO o.claimed_epoch pin resolves the consumed over_cap_send grant!
        req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=100,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Hold-thaw cascade beat test",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign hold-thaw cascade beat",
            now=BASE_NOW + timedelta(seconds=5),
        )
        snap_id = "00000000-0000-4000-8000-000000000998"
        approval_id = "00000000-0000-4000-8000-000000000887"
        orig_execute = _FakeCursor.execute

        def hold_cascade_execute(cur_self, sql, params=None):
            norm = " ".join(sql.split())
            if norm.startswith("SELECT pg_advisory_xact_lock("):
                cur_self._rows = [(None,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT n.state, n.approval_id, a.artifact->>'snapshot_id'"):
                cur_self._rows = [(
                    "notice_active", approval_id, snap_id, None, False,
                    "dean-rivera", {"snapshot_id": snap_id}, HASH_A,
                    "rel-1", "tpl-1", {}, "stay clear", False,
                )]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT EXISTS(SELECT 1 FROM spine.approval_tokens"):
                cur_self._rows = [(False, True)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"):
                cur_self._rows = [({"cap": 50, "window_seconds": 86400},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value FROM spine.send_policy WHERE policy_key = 'global_send_freeze'"):
                cur_self._rows = [({"frozen": False},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT frozen FROM spine.tenant_send_freeze"):
                cur_self._rows = [(False,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT recipient_count FROM spine.impact_snapshots"):
                cur_self._rows = [(100,)]
                cur_self._idx = 0
                return
            if "o.claimed_epoch->'policy_cap'->>'dual_control_request_id'" in norm:
                # Under-cap initial dispatch -> NO claimed_epoch pin!
                cur_self._rows = []
                cur_self._idx = 0
                return
            if norm.startswith("SELECT dcr.request_id::text FROM spine.dual_control_requests dcr"):
                t_id, nid_raw, rc_val, hash_hex = params[:4]
                matches = [
                    r for r in self.db.requests.values()
                    if r["tenant_id"] == t_id
                    and r["power_kind"] == "over_cap_send"
                    and r["zone"] is None
                    and r["target_ref"] == str(nid_raw).lower()
                    and r["state"] == "consumed"
                    and r["second_actor_ref"] is not None
                    and r["second_actor_ref"].lower() != r["first_actor_ref"].lower()
                    and r["second_operator_id"] != r["first_operator_id"]
                    and r["action_payload"].get("recipient_count") == rc_val
                    and r["action_payload"].get("artifact_hash") == hash_hex
                ]
                cur_self._rows = [(matches[0]["request_id"],)] if matches else []
                cur_self._idx = 0
                return
            if norm.startswith("SELECT state FROM spine.dual_control_requests WHERE tenant_id = %s AND request_id = %s"):
                rec = self.db.requests.get(params[1])
                cur_self._rows = [(rec["state"],)] if rec and rec["tenant_id"] == params[0] else []
                cur_self._idx = 0
                return
            return orig_execute(cur_self, sql, params)

        def allow_agg(_cur, **kw):
            return (
                AggregateCapDecision(
                    allowed=True, held_prior=False, cap=50, window_seconds=86400,
                    prior_distinct=0, candidate_distinct=100, combined_distinct=100,
                    in_flight_distinct=0,
                ),
                BASE_NOW + timedelta(seconds=20),
            )

        with mock.patch.object(_FakeCursor, "execute", hold_cascade_execute), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", side_effect=allow_agg), \
             mock.patch.object(dispatch_mod, "_is_notice_sendable_for_thaw", return_value=True):
            # Beat 1: consumes grant via dispatch-hold
            dispatch_mod.verify_hold_epoch(
                self.conn,
                tenant_id=T1,
                notice_id=NOTICE_1,
                dual_control_request_id=req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=10),
            )
            self.assertEqual(self.db.requests[req.request_id]["state"], "consumed")
            # Beat 2 (email cascade beat): dual_control_request_id=None, NO claimed_epoch pin -> MUST SUCCEED!
            dispatch_mod.verify_hold_epoch(
                self.conn,
                tenant_id=T1,
                notice_id=NOTICE_1,
                dual_control_request_id=None,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )

    def test_r3_p1_3_shield_seat_exclusion_all_operational_powers_and_consume_false_single_tx_executor(self):
        """[P1-3]: Ruling 140 shield-seat exclusion across ALL operational powers
        (over_cap_send, structural_graph_edit, privileged_capability_grant) for
        initiate, countersign, refuse, revoke, consume, and authorize(consume=False),
        AND all 4 authorize_*(consume=False) check executor inside ONE READ COMMITTED tx."""
        from packages.spine import roles as roles_mod

        self.db.add_operator(T1, "dual-shield-op", active=True)
        self.db.add_role(T1, "dual-shield-op", "approver", None)
        self.db.add_role(T1, "dual-shield-op", "shield_officer", None)
        self.db.add_operator(T1, "dual-backup-op", active=True)
        self.db.add_role(T1, "dual-backup-op", "approver", None)
        self.db.add_role(T1, "dual-backup-op", "shield_backup", None)
        self.db.add_operator(T1, "inactive-exec-r3", active=False)
        self.db.add_role(T1, "inactive-exec-r3", "approver", None)

        # (a) Shield seats barred from INITIATING structural_graph_edit & privileged_capability_grant
        for sh in ("dual-shield-op", "dual-backup-op"):
            with self.subTest(act="initiate", power="structural_graph_edit", shield=sh):
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    dc.initiate_structural_graph_edit(
                        self.conn,
                        tenant_id=T1,
                        graph_id="graph-r3-shield",
                        release_hash=HASH_A,
                        first_actor_ref=sh,
                        reason="Shield trying graph edit",
                        ttl_seconds=600,
                        now=BASE_NOW,
                    )
            with self.subTest(act="initiate", power="privileged_capability_grant", shield=sh):
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    dc.initiate_privileged_capability_grant(
                        self.conn,
                        tenant_id=T1,
                        grantee_ref="r-okafor",
                        capability_name="approver",
                        zone=None,
                        first_actor_ref=sh,
                        reason="Shield trying cap grant",
                        ttl_seconds=600,
                        now=BASE_NOW,
                    )

        # Create legitimate pending requests for graph edit & cap grant
        g_req = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="graph-r3-op",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Valid graph edit",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        c_req = dc.initiate_privileged_capability_grant(
            self.conn,
            tenant_id=T1,
            grantee_ref="r-okafor",
            capability_name="approver",
            zone="zone-north",
            first_actor_ref="dean-rivera",
            reason="Valid cap grant",
            ttl_seconds=600,
            now=BASE_NOW,
        )

        # Shield seats barred from countersign, refuse, revoke on BOTH operational powers
        for req_obj in (g_req, c_req):
            with self.assertRaises(roles_mod.ShieldSeatRefused):
                dc.countersign_dual_control(
                    self.conn,
                    tenant_id=T1,
                    request_id=req_obj.request_id,
                    expected_commitment=req_obj.action_commitment,
                    second_actor_ref="dual-shield-op",
                    reason="Shield trying countersign",
                    now=BASE_NOW + timedelta(seconds=5),
                )
            with self.assertRaises(roles_mod.ShieldSeatRefused):
                dc.refuse_dual_control(
                    self.conn,
                    tenant_id=T1,
                    request_id=req_obj.request_id,
                    refused_by_ref="dual-shield-op",
                    reason="Shield trying refuse",
                    now=BASE_NOW + timedelta(seconds=5),
                )
            with self.assertRaises(roles_mod.ShieldSeatRefused):
                dc.revoke_dual_control(
                    self.conn,
                    tenant_id=T1,
                    request_id=req_obj.request_id,
                    revoked_by_ref="dual-backup-op",
                    reason="Shield trying revoke",
                    now=BASE_NOW + timedelta(seconds=5),
                )

        # Countersign legitimately with provost-chen
        dc.countersign_dual_control(
            self.conn, tenant_id=T1, request_id=g_req.request_id,
            expected_commitment=g_req.action_commitment,
            second_actor_ref="provost-chen", reason="Co-sign graph",
            now=BASE_NOW + timedelta(seconds=5),
        )
        dc.countersign_dual_control(
            self.conn, tenant_id=T1, request_id=c_req.request_id,
            expected_commitment=c_req.action_commitment,
            second_actor_ref="provost-chen", reason="Co-sign cap grant",
            now=BASE_NOW + timedelta(seconds=5),
        )
        b_req = dc.initiate_bulk_person_export(
            self.conn, tenant_id=T1, export_scope="scope-r3",
            subject_count=200, query_hash=HASH_A,
            first_actor_ref="dean-rivera", reason="Valid bulk export",
            ttl_seconds=600, now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn, tenant_id=T1, request_id=b_req.request_id,
            expected_commitment=b_req.action_commitment,
            second_actor_ref="shield-officer", reason="Shield co-sign bulk",
            now=BASE_NOW + timedelta(seconds=5),
        )
        o_req = dc.initiate_over_cap_send(
            self.conn, tenant_id=T1, notice_id=NOTICE_1,
            recipient_count=200, artifact_hash=HASH_A,
            first_actor_ref="dean-rivera", reason="Valid over-cap",
            ttl_seconds=600, now=BASE_NOW, zone=None,
        )
        dc.countersign_dual_control(
            self.conn, tenant_id=T1, request_id=o_req.request_id,
            expected_commitment=o_req.action_commitment,
            second_actor_ref="provost-chen", reason="Co-sign over-cap",
            now=BASE_NOW + timedelta(seconds=5),
        )

        # (b) Shield seats barred as executor on consume=False AND consume=True
        #     for structural_graph_edit & privileged_capability_grant;
        #     inactive operator barred on consume=False across ALL 4 authorize_*;
        #     and each consume=False executes inside ONE READ COMMITTED transaction!
        for consume_flag in (False, True):
            with self.subTest(power="structural_graph_edit", consume=consume_flag):
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    dc.authorize_structural_graph_edit(
                        self.conn, tenant_id=T1, request_id=g_req.request_id,
                        graph_id="graph-r3-op", release_hash=HASH_A,
                        executed_by_ref="dual-shield-op",
                        now=BASE_NOW + timedelta(seconds=10),
                        consume=consume_flag,
                    )
            with self.subTest(power="privileged_capability_grant", consume=consume_flag):
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    dc.authorize_privileged_capability_grant(
                        self.conn, tenant_id=T1, request_id=c_req.request_id,
                        grantee_ref="r-okafor", capability_name="approver",
                        zone="zone-north", executed_by_ref="dual-backup-op",
                        now=BASE_NOW + timedelta(seconds=10),
                        consume=consume_flag,
                    )

        # Inactive operator refused on consume=False across ALL 4 authorize_*
        with self.assertRaises(PermissionError):
            dc.authorize_structural_graph_edit(
                self.conn, tenant_id=T1, request_id=g_req.request_id,
                graph_id="graph-r3-op", release_hash=HASH_A,
                executed_by_ref="inactive-exec-r3",
                now=BASE_NOW + timedelta(seconds=10), consume=False,
            )
        with self.assertRaises(PermissionError):
            dc.authorize_bulk_person_export(
                self.conn, tenant_id=T1, request_id=b_req.request_id,
                export_scope="scope-r3", subject_count=200, query_hash=HASH_A,
                executed_by_ref="inactive-exec-r3",
                now=BASE_NOW + timedelta(seconds=10), consume=False,
            )
        with self.assertRaises(PermissionError):
            dc.authorize_privileged_capability_grant(
                self.conn, tenant_id=T1, request_id=c_req.request_id,
                grantee_ref="r-okafor", capability_name="approver",
                zone="zone-north", executed_by_ref="inactive-exec-r3",
                now=BASE_NOW + timedelta(seconds=10), consume=False,
            )

        # Active shield_officer IS allowed on bulk_person_export(consume=False)
        # AND every consume=False runs in ONE READ COMMITTED transaction!
        from unittest import mock
        for label, call in (
            ("over_cap_send", lambda: dc.authorize_over_cap_send(
                self.conn, tenant_id=T1, request_id=o_req.request_id,
                notice_id=NOTICE_1, recipient_count=200, artifact_hash=HASH_A,
                executed_by_ref="dean-rivera", now=BASE_NOW + timedelta(seconds=10),
                consume=False,
            )),
            ("structural_graph_edit", lambda: dc.authorize_structural_graph_edit(
                self.conn, tenant_id=T1, request_id=g_req.request_id,
                graph_id="graph-r3-op", release_hash=HASH_A,
                executed_by_ref="dean-rivera", now=BASE_NOW + timedelta(seconds=10),
                consume=False,
            )),
            ("bulk_person_export", lambda: dc.authorize_bulk_person_export(
                self.conn, tenant_id=T1, request_id=b_req.request_id,
                export_scope="scope-r3", subject_count=200, query_hash=HASH_A,
                executed_by_ref="shield-officer", now=BASE_NOW + timedelta(seconds=10),
                consume=False,
            )),
            ("privileged_capability_grant", lambda: dc.authorize_privileged_capability_grant(
                self.conn, tenant_id=T1, request_id=c_req.request_id,
                grantee_ref="r-okafor", capability_name="approver",
                zone="zone-north", executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=10), consume=False,
            )),
        ):
            with self.subTest(single_tx_consume_false=label):
                sql_start = len(self.db.executed_sql)
                orig_tx = self.conn.transaction
                tx_entries = []

                def _counting_tx():
                    tx_entries.append(1)
                    return orig_tx()

                with mock.patch.object(self.conn, "transaction", side_effect=_counting_tx):
                    rec = call()
                self.assertEqual(rec.state, "countersigned")
                self.assertEqual(
                    len(tx_entries),
                    1,
                    f"{label} consume=False opened {len(tx_entries)} transactions instead of 1!",
                )
                lock_roles = [
                    s for s in self.db.executed_sql[sql_start:]
                    if s == "LOCK TABLE spine.operator_roles IN SHARE MODE"
                ]
                self.assertEqual(len(lock_roles), 1)

    def test_r3_p2_4_unpinned_claim_with_valid_dc_releases_without_sticky_hold_on_cap_drop_or_sibling_race(self):
        """[P2-4]: When an under-cap notice carrying a VALID caller dual_control_request_id
        was claimed (pinned_dc_id is None) and the cap drops or a sibling commits before
        prepare_proceed_to_wire() or proceed_to_wire_in_tx(), release as EpochStale
        WITHOUT stamping a sticky aggregate_cap_hold (while an INVALID grant still stamps)."""
        from unittest import mock
        from packages.spine.notify.aggregate_cap import (
            AggregateCapDecision,
            AggregateCapExceeded,
        )

        req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=100,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Valid pre-signed grant for race retry",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign race retry grant",
            now=BASE_NOW + timedelta(seconds=5),
        )
        # Also a pending (invalid/uncountersigned) grant for negative test
        bad_req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=100,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Uncountersigned grant must NOT bypass sticky hold",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )

        outbox_id = "00000000-0000-4000-8000-000000000741"
        approval_id = "00000000-0000-4000-8000-000000000841"
        unpinned_epoch = {
            "approval": {
                "approval_id": approval_id,
                "live_tokens": [],
                "signed_snapshot_id": "00000000-0000-4000-8000-000000000941",
            },
            "graph_release": "rel-1",
            "policy_cap": {"cap": 150, "window_seconds": 86400},
        }
        orig_execute = _FakeCursor.execute
        released_calls: list[tuple] = []

        def race_execute(cur_self, sql, params=None):
            norm = " ".join(sql.split())
            if norm.startswith("SELECT payload_ref, claimed_epoch, state, claimant FROM spine.outbox"):
                cur_self._rows = [({"notice_id": NOTICE_1}, unpinned_epoch, "claimed", "worker-r3")]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT pg_advisory_xact_lock("):
                cur_self._rows = [(None,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT state, approval_id FROM spine.notices"):
                cur_self._rows = [("approved", approval_id)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT s.recipient_count, a.rendering_hash FROM spine.notices n"):
                cur_self._rows = [(100, HASH_A)]
                cur_self._idx = 0
                return
            if norm.startswith("UPDATE spine.outbox SET state = 'pending'"):
                released_calls.append(params)
                cur_self.rowcount = 1
                return
            return orig_execute(cur_self, sql, params)

        breached_dec = AggregateCapDecision(
            allowed=False, held_prior=False, cap=150, window_seconds=86400,
            prior_distinct=80, candidate_distinct=100, combined_distinct=180,
            in_flight_distinct=180, reason="sibling committed: 80+100=180 > 150",
        )

        # (1) prepare_proceed_to_wire with VALID caller dc_id -> plain EpochStale, NO sticky hold!
        with mock.patch.object(_FakeCursor, "execute", race_execute), \
             mock.patch.object(
                 dispatch_mod, "current_epoch",
                 side_effect=AggregateCapExceeded("breached", decision=breached_dec),
             ), \
             mock.patch.object(dispatch_mod, "read_cap_policy", return_value=(150, 86400, None)), \
             mock.patch.object(
                 dispatch_mod, "check_windowed_aggregate_cap",
                 return_value=(breached_dec, BASE_NOW + timedelta(seconds=15)),
             ), \
             mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp:
            with self.assertRaises(dispatch_mod.EpochStale) as caught:
                dispatch_mod.prepare_proceed_to_wire(
                    self.conn,
                    tenant_id=T1,
                    outbox_id=outbox_id,
                    claimant="worker-r3",
                    dual_control_request_id=req.request_id,
                    dual_control_now=BASE_NOW + timedelta(seconds=15),
                )
            self.assertNotIsInstance(caught.exception, AggregateCapExceeded)
            mock_stamp.assert_not_called()
            self.assertEqual(len(released_calls), 1)
            self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")

        # (2) prepare_proceed_to_wire with INVALID/pending caller dc_id -> MUST stamp sticky hold!
        with mock.patch.object(_FakeCursor, "execute", race_execute), \
             mock.patch.object(
                 dispatch_mod, "current_epoch",
                 side_effect=AggregateCapExceeded("breached", decision=breached_dec),
             ), \
             mock.patch.object(dispatch_mod, "read_cap_policy", return_value=(150, 86400, None)), \
             mock.patch.object(
                 dispatch_mod, "check_windowed_aggregate_cap",
                 return_value=(breached_dec, BASE_NOW + timedelta(seconds=15)),
             ), \
             mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp:
            with self.assertRaises(AggregateCapExceeded):
                dispatch_mod.prepare_proceed_to_wire(
                    self.conn,
                    tenant_id=T1,
                    outbox_id=outbox_id,
                    claimant="worker-r3",
                    dual_control_request_id=bad_req.request_id,
                    dual_control_now=BASE_NOW + timedelta(seconds=15),
                )
            mock_stamp.assert_called_once()

        # (3) proceed_to_wire_in_tx with VALID caller dc_id -> raises plain EpochStale, NO sticky hold!
        with mock.patch.object(_FakeCursor, "execute", race_execute), \
             mock.patch.object(dispatch_mod, "read_cap_policy", return_value=(50, 86400, None)), \
             mock.patch.object(
                 dispatch_mod, "check_windowed_aggregate_cap",
                 return_value=(breached_dec, BASE_NOW + timedelta(seconds=15)),
             ), \
             mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp:
            with self.conn.transaction(), self.conn.cursor() as cur:
                with self.assertRaises(dispatch_mod.EpochStale) as caught:
                    dispatch_mod.proceed_to_wire_in_tx(
                        cur,
                        tenant_id=T1,
                        outbox_id=outbox_id,
                        claimant="worker-r3",
                        notice_id=NOTICE_1,
                        pinned_approval_id=approval_id,
                        pinned_dc_id=None,
                        dual_control_request_id=req.request_id,
                        dual_control_now=BASE_NOW + timedelta(seconds=15),
                    )
                self.assertNotIsInstance(caught.exception, AggregateCapExceeded)
            mock_stamp.assert_not_called()

    def test_r3_p2_5_freeze_lift_rejects_invisible_blank_fillers_and_release_deferred_canonicalizes_uppercase_uuid_keys(self):
        """[P2-5]:
        (a) freeze.py lift_global_freeze / lift_tenant_freeze / set_freeze(..., dc)
            reject invisible blank fillers (U+13441, U+2800, U+3164) via validate_visible_reason;
        (b) notify/send.py::release_deferred canonicalizes uppercase UUID keys in
            dual_control_request_ids without dropping them."""
        from unittest import mock
        from packages.spine.notify import send as send_mod

        # (a) Freeze lift ceremonies reject blank fillers before touching DB / burning grant
        self.db.global_frozen = True
        self.db.tenant_frozen[T1] = True
        g_req = freeze_mod.initiate_global_freeze_change(
            self.conn, tenant_id=T1, frozen=False,
            first_actor_ref="dean-rivera", reason="Plan global lift",
            ttl_seconds=600, now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn, tenant_id=T1, request_id=g_req.request_id,
            expected_commitment=g_req.action_commitment,
            second_actor_ref="provost-chen", reason="Co-sign global lift",
            now=BASE_NOW + timedelta(seconds=5),
        )
        t_req = freeze_mod.initiate_tenant_freeze_change(
            self.conn, tenant_id=T1, frozen=False,
            first_actor_ref="dean-rivera", reason="Plan tenant lift",
            ttl_seconds=600, now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn, tenant_id=T1, request_id=t_req.request_id,
            expected_commitment=t_req.action_commitment,
            second_actor_ref="provost-chen", reason="Co-sign tenant lift",
            now=BASE_NOW + timedelta(seconds=5),
        )
        for bad_reason in ("\U00013441", "\u2800", "\u3164", "clear \u2800 lift"):
            with self.subTest(bad_reason=repr(bad_reason)):
                with self.assertRaises(ValueError):
                    freeze_mod.lift_global_freeze(
                        self.conn, tenant_id=T1, request_id=g_req.request_id,
                        actor_ref="dean-rivera", reason=bad_reason,
                        now=BASE_NOW + timedelta(seconds=10),
                    )
                with self.assertRaises(ValueError):
                    freeze_mod.lift_tenant_freeze(
                        self.conn, tenant_id=T1, request_id=t_req.request_id,
                        actor_ref="dean-rivera", reason=bad_reason,
                        now=BASE_NOW + timedelta(seconds=10),
                    )
        # Neither grant was burned and both switches remain frozen!
        self.assertEqual(self.db.requests[g_req.request_id]["state"], "countersigned")
        self.assertEqual(self.db.requests[t_req.request_id]["state"], "countersigned")
        self.assertTrue(self.db.global_frozen)
        self.assertTrue(self.db.tenant_frozen[T1])

        # (b) release_deferred canonicalizes uppercase UUID keys in dual_control_request_ids
        dc_uuid = "55555555-5555-4555-8555-555555555555"
        card_id = "00000000-0000-4000-8000-00000000c555"
        seen_verify_kwargs: list[dict] = []

        class _ReleaseCursor:
            def __enter__(self):
                return self
            def __exit__(self, *a):
                return False
            def execute(self, sql, params=None):
                self._sql = " ".join(sql.split())
            def fetchone(self):
                return (T1,)
            def fetchall(self):
                return [(NOTICE_1, card_id, BASE_NOW)]

        class _ReleaseConn:
            def cursor(self):
                return _ReleaseCursor()
            def transaction(self):
                class _Tx:
                    def __enter__(self_tx):
                        return self_tx
                    def __exit__(self_tx, *a):
                        return False
                return _Tx()

        class _DummyAdapter:
            fictional_only = False

        def fake_verify(conn, **kw):
            seen_verify_kwargs.append(kw)
            return None

        with mock.patch.object(send_mod, "_declared_wires"), \
             mock.patch.object(send_mod, "_enclosure"), \
             mock.patch.object(send_mod, "verify_hold_epoch", side_effect=fake_verify), \
             mock.patch.object(send_mod, "check_sendable"), \
             mock.patch.object(send_mod, "_drive_queued", return_value={"sent": 1}), \
             mock.patch.object(send_mod, "_release_thaw_lease"):
            res = send_mod.release_deferred(
                _ReleaseConn(),
                tenant_id=T1,
                adapter=_DummyAdapter(),
                send_clock=BASE_NOW,
                dual_control_request_ids={NOTICE_1.upper(): dc_uuid.upper()},
                dual_control_now=BASE_NOW,
            )
        self.assertEqual(len(res), 1)
        self.assertEqual(len(seen_verify_kwargs), 1)
        self.assertEqual(
            seen_verify_kwargs[0].get("dual_control_request_id"),
            dc_uuid,
            "uppercase UUID key in dual_control_request_ids was dropped!",
        )

    def test_r3_attacker_1_hold_renewal_prefers_unexpired_consumed_grant_over_stale_outbox_pin(self):
        """Local Attacker [P1]: When an over-cap notice was initially dispatched under dc1
        (now expired, pinned in outbox.claimed_epoch), and two humans lawfully consumed a
        renewal grant dc2 on Beat 1, Beat 2 (dual_control_request_id=None) MUST prefer
        unexpired consumed dc2 from spine.dual_control_requests over stale dc1 in outbox."""
        from unittest import mock
        from packages.spine.notify.aggregate_cap import AggregateCapDecision

        # dc1: initially pinned at dispatch, TTL=60s (expires at BASE_NOW + 60s)
        dc1 = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Initial over-cap dispatch grant dc1",
            ttl_seconds=60,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=dc1.request_id,
            expected_commitment=dc1.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign initial dc1",
            now=BASE_NOW + timedelta(seconds=5),
        )
        dc.authorize_over_cap_send(
            self.conn,
            tenant_id=T1,
            request_id=dc1.request_id,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            executed_by_ref="dispatch-fence",
            now=BASE_NOW + timedelta(seconds=10),
            consume=True,
        )

        # dc2: renewal grant signed after dc1 expired (at BASE_NOW + 120s, TTL=600s)
        renew_t = BASE_NOW + timedelta(seconds=120)
        dc2 = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Renewal hold-release grant dc2",
            ttl_seconds=600,
            now=renew_t,
            zone=None,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=dc2.request_id,
            expected_commitment=dc2.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign renewal dc2",
            now=renew_t + timedelta(seconds=5),
        )

        snap_id = "00000000-0000-4000-8000-000000000991"
        approval_id = "00000000-0000-4000-8000-000000000881"
        orig_execute = _FakeCursor.execute

        def renewal_hold_execute(cur_self, sql, params=None):
            norm = " ".join(sql.split())
            if norm.startswith("SELECT pg_advisory_xact_lock("):
                cur_self._rows = [(None,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT n.state, n.approval_id, a.artifact->>'snapshot_id'"):
                cur_self._rows = [(
                    "notice_active", approval_id, snap_id, None, False,
                    "dean-rivera", {"snapshot_id": snap_id}, HASH_A,
                    "rel-1", "tpl-1", {}, "stay clear", False,
                )]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT EXISTS(SELECT 1 FROM spine.approval_tokens"):
                cur_self._rows = [(False, True)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"):
                cur_self._rows = [({"cap": 150, "window_seconds": 86400},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value FROM spine.send_policy WHERE policy_key = 'global_send_freeze'"):
                cur_self._rows = [({"frozen": False},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT frozen FROM spine.tenant_send_freeze"):
                cur_self._rows = [(False,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT recipient_count FROM spine.impact_snapshots"):
                cur_self._rows = [(200,)]
                cur_self._idx = 0
                return
            if "o.claimed_epoch->'policy_cap'->>'dual_control_request_id'" in norm:
                # Stale expired dc1 is still pinned in outbox.claimed_epoch!
                cur_self._rows = [(dc1.request_id,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT dcr.request_id::text FROM spine.dual_control_requests dcr"):
                t_id, nid_raw, rc_val, hash_hex = params[:4]
                rank_now = params[4] if len(params) >= 5 else renew_t + timedelta(seconds=20)
                matches = [
                    r for r in self.db.requests.values()
                    if r["tenant_id"] == t_id
                    and r["power_kind"] == "over_cap_send"
                    and r["zone"] is None
                    and r["target_ref"] == str(nid_raw).lower()
                    and r["state"] == "consumed"
                    and r["second_actor_ref"] is not None
                    and r["second_actor_ref"].lower() != r["first_actor_ref"].lower()
                    and r["second_operator_id"] != r["first_operator_id"]
                    and r["action_payload"].get("recipient_count") == rc_val
                    and r["action_payload"].get("artifact_hash") == hash_hex
                    and r["expires_at"] > rank_now
                ]
                matches.sort(
                    key=lambda r: (
                        r["consumed_at"] or BASE_NOW,
                        r["expires_at"],
                        r["request_id"],
                    ),
                    reverse=True,
                )
                cur_self._rows = [(r["request_id"],) for r in matches]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT state FROM spine.dual_control_requests WHERE tenant_id = %s AND request_id = %s"):
                rec = self.db.requests.get(params[1])
                cur_self._rows = [(rec["state"],)] if rec and rec["tenant_id"] == params[0] else []
                cur_self._idx = 0
                return
            return orig_execute(cur_self, sql, params)

        def allow_agg(_cur, **kw):
            return (
                AggregateCapDecision(
                    allowed=True, held_prior=False, cap=150, window_seconds=86400,
                    prior_distinct=0, candidate_distinct=200, combined_distinct=200,
                    in_flight_distinct=0,
                ),
                renew_t + timedelta(seconds=20),
            )

        with mock.patch.object(_FakeCursor, "execute", renewal_hold_execute), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", side_effect=allow_agg), \
             mock.patch.object(dispatch_mod, "_is_notice_sendable_for_thaw", return_value=True):
            # Beat 1: consumes renewal dc2 via dispatch-hold
            dispatch_mod.verify_hold_epoch(
                self.conn,
                tenant_id=T1,
                notice_id=NOTICE_1,
                dual_control_request_id=dc2.request_id,
                dual_control_now=renew_t + timedelta(seconds=10),
            )
            self.assertEqual(self.db.requests[dc2.request_id]["state"], "consumed")
            # Beat 2 (email cascade beat, dual_control_request_id=None): MUST pick dc2, NOT expired dc1!
            dispatch_mod.verify_hold_epoch(
                self.conn,
                tenant_id=T1,
                notice_id=NOTICE_1,
                dual_control_request_id=None,
                dual_control_now=renew_t + timedelta(seconds=20),
            )

    def test_r3_attacker_2_set_freeze_rejects_split_witness_invisible_pairs(self):
        """Local Attacker [P2]: set_freeze() MUST require a single character satisfying
        isprintable() AND not isspace() AND not in _FORBIDDEN_CODEPOINTS simultaneously,
        blocking split-witness pairs like U+00AD+U+13441, U+E000+U+2800, U+00AD+U+3164
        while preserving VISIBLE_PLUS_INVISIBLE ('repair done\\u200b')."""
        split_pairs = (
            "\u00ad\U00013441",
            "\ue000\u2800",
            "\u00ad\u3164",
            "\u200b\u2800",
        )
        for bad in split_pairs:
            with self.subTest(where="reason", value=repr(bad)):
                with self.assertRaisesRegex(ValueError, "never anonymous"):
                    freeze_mod.set_freeze(
                        self.conn,
                        actor_ref="dean-rivera",
                        reason=bad,
                        frozen=True,
                        tenant_id=T1,
                    )
            with self.subTest(where="actor_ref", value=repr(bad)):
                with self.assertRaisesRegex(ValueError, "never anonymous"):
                    freeze_mod.set_freeze(
                        self.conn,
                        actor_ref=bad,
                        reason="real reason",
                        frozen=True,
                        tenant_id=T1,
                    )
        # Lawful visible-plus-invisible still passes set_freeze (test_reason_visible compat)
        self.db.tenant_frozen[T1] = False
        freeze_mod.set_freeze(
            self.conn,
            actor_ref="dean-rivera",
            reason="repair done\u200b",
            frozen=True,
            tenant_id=T1,
        )
        self.assertTrue(self.db.tenant_frozen[T1])

    def test_r3_p2_3_hold_renewal_recovers_when_longer_ttl_grant_has_deactivated_signer(self):
        """Side-Kick R3 [P2-3]: When an older 24h consumed grant dc1 has a deactivated
        signer (still unexpired with longer expires_at) and two active approvers lawfully
        consume a fresh 10m renewal dc2 on Beat 1, Beat 2 (dual_control_request_id=None)
        MUST NOT blindly pick dc1 via LIMIT 1 ordered by expires_at DESC; it MUST iterate
        candidate unexpired consumed grants (ordered by consumed_at DESC, expires_at DESC)
        and recover via dc2, while still failing closed if explicit dc1 is passed or ALL
        candidate grants have deactivated/expired signers."""
        from unittest import mock
        from packages.spine.notify.aggregate_cap import AggregateCapDecision

        # Seed a third active campus-wide approver for renewal co-sign
        self.db.add_operator(T1, "counsel-patel", active=True)
        self.db.add_role(T1, "counsel-patel", "approver", None)

        # dc1: 24h (86400s) grant consumed at BASE_NOW + 10s by dean-rivera + provost-chen
        dc1 = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Initial 24h over-cap grant dc1",
            ttl_seconds=86400,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=dc1.request_id,
            expected_commitment=dc1.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign 24h dc1",
            now=BASE_NOW + timedelta(seconds=5),
        )
        dc.authorize_over_cap_send(
            self.conn,
            tenant_id=T1,
            request_id=dc1.request_id,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            executed_by_ref="dispatch-fence",
            now=BASE_NOW + timedelta(seconds=10),
            consume=True,
        )

        # Deactivate provost-chen while dc1 still has ~24h remaining before expires_at!
        self.db.set_active(T1, "provost-chen", False)

        # dc2: fresh 10m (600s) renewal signed by dean-rivera + counsel-patel (dc2.expires_at < dc1.expires_at!)
        renew_t = BASE_NOW + timedelta(seconds=60)
        dc2 = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Fresh 10m renewal dc2 after provost deactivation",
            ttl_seconds=600,
            now=renew_t,
            zone=None,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=dc2.request_id,
            expected_commitment=dc2.action_commitment,
            second_actor_ref="counsel-patel",
            reason="Co-sign 10m renewal dc2",
            now=renew_t + timedelta(seconds=5),
        )

        snap_id = "00000000-0000-4000-8000-000000000993"
        approval_id = "00000000-0000-4000-8000-000000000883"
        orig_execute = _FakeCursor.execute
        seen_dcr_sqls: list[str] = []

        def hold_execute(cur_self, sql, params=None):
            norm = " ".join(sql.split())
            if norm.startswith("SELECT pg_advisory_xact_lock("):
                cur_self._rows = [(None,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT n.state, n.approval_id, a.artifact->>'snapshot_id'"):
                cur_self._rows = [(
                    "notice_active", approval_id, snap_id, None, False,
                    "dean-rivera", {"snapshot_id": snap_id}, HASH_A,
                    "rel-1", "tpl-1", {}, "stay clear", False,
                )]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT EXISTS(SELECT 1 FROM spine.approval_tokens"):
                cur_self._rows = [(False, True)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"):
                cur_self._rows = [({"cap": 150, "window_seconds": 86400},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value FROM spine.send_policy WHERE policy_key = 'global_send_freeze'"):
                cur_self._rows = [({"frozen": False},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT frozen FROM spine.tenant_send_freeze"):
                cur_self._rows = [(False,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT recipient_count FROM spine.impact_snapshots"):
                cur_self._rows = [(200,)]
                cur_self._idx = 0
                return
            if "o.claimed_epoch->'policy_cap'->>'dual_control_request_id'" in norm:
                cur_self._rows = [(dc1.request_id,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT dcr.request_id::text FROM spine.dual_control_requests dcr"):
                seen_dcr_sqls.append(norm)
                t_id, nid_raw, rc_val, hash_hex = params[:4]
                rank_now = params[4] if len(params) >= 5 else renew_t + timedelta(seconds=20)
                matches = [
                    r for r in self.db.requests.values()
                    if r["tenant_id"] == t_id
                    and r["power_kind"] == "over_cap_send"
                    and r["zone"] is None
                    and r["target_ref"] == str(nid_raw).lower()
                    and r["state"] == "consumed"
                    and r["second_actor_ref"] is not None
                    and r["second_actor_ref"].lower() != r["first_actor_ref"].lower()
                    and r["second_operator_id"] != r["first_operator_id"]
                    and r["action_payload"].get("recipient_count") == rc_val
                    and r["action_payload"].get("artifact_hash") == hash_hex
                ]
                if "AND dcr.expires_at > %s" in norm:
                    matches = [r for r in matches if r["expires_at"] > rank_now]
                if "ORDER BY (dcr.expires_at > %s) DESC, dcr.expires_at DESC" in norm:
                    matches.sort(
                        key=lambda r: (
                            r["expires_at"] > rank_now,
                            r["expires_at"],
                            r["consumed_at"] or BASE_NOW,
                            r["request_id"],
                        ),
                        reverse=True,
                    )
                else:
                    matches.sort(
                        key=lambda r: (
                            r["consumed_at"] or BASE_NOW,
                            r["expires_at"],
                            r["request_id"],
                        ),
                        reverse=True,
                    )
                if "LIMIT 1" in norm:
                    matches = matches[:1]
                cur_self._rows = [(r["request_id"],) for r in matches]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT state FROM spine.dual_control_requests WHERE tenant_id = %s AND request_id = %s"):
                rec = self.db.requests.get(params[1])
                cur_self._rows = [(rec["state"],)] if rec and rec["tenant_id"] == params[0] else []
                cur_self._idx = 0
                return
            return orig_execute(cur_self, sql, params)

        def allow_agg(_cur, **kw):
            return (
                AggregateCapDecision(
                    allowed=True, held_prior=False, cap=150, window_seconds=86400,
                    prior_distinct=0, candidate_distinct=200, combined_distinct=200,
                    in_flight_distinct=0,
                ),
                renew_t + timedelta(seconds=20),
            )

        with mock.patch.object(_FakeCursor, "execute", hold_execute), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", side_effect=allow_agg), \
             mock.patch.object(dispatch_mod, "_is_notice_sendable_for_thaw", return_value=True):
            # Beat 1: lawfully consumes 10m renewal dc2
            dispatch_mod.verify_hold_epoch(
                self.conn,
                tenant_id=T1,
                notice_id=NOTICE_1,
                dual_control_request_id=dc2.request_id,
                dual_control_now=renew_t + timedelta(seconds=10),
            )
            self.assertEqual(self.db.requests[dc2.request_id]["state"], "consumed")

            # Beat 2 (dual_control_request_id=None): MUST recover via dc2 despite longer-TTL deactivated dc1!
            dispatch_mod.verify_hold_epoch(
                self.conn,
                tenant_id=T1,
                notice_id=NOTICE_1,
                dual_control_request_id=None,
                dual_control_now=renew_t + timedelta(seconds=20),
            )
            self.assertTrue(
                any("LIMIT 1" not in s for s in seen_dcr_sqls),
                f"Expected multi-candidate query without LIMIT 1, saw: {seen_dcr_sqls}",
            )

            # Reverse fallback: re-activate provost-chen (dc1 valid again) & deactivate counsel-patel (dc2 invalid)
            # Even though dc2 has newer consumed_at, iterating candidates MUST skip invalid dc2 and succeed via dc1!
            self.db.set_active(T1, "provost-chen", True)
            self.db.set_active(T1, "counsel-patel", False)
            dispatch_mod.verify_hold_epoch(
                self.conn,
                tenant_id=T1,
                notice_id=NOTICE_1,
                dual_control_request_id=None,
                dual_control_now=renew_t + timedelta(seconds=25),
            )

            # Explicit bad grant (dc2, deactivated) MUST STILL fail closed even while dc1 is valid!
            with self.assertRaises(dispatch_mod.EpochStale):
                dispatch_mod.verify_hold_epoch(
                    self.conn,
                    tenant_id=T1,
                    notice_id=NOTICE_1,
                    dual_control_request_id=dc2.request_id,
                    dual_control_now=renew_t + timedelta(seconds=26),
                )

            # When ALL candidate grants have a deactivated signer, Beat 2 MUST fail closed with EpochStale!
            self.db.set_active(T1, "provost-chen", False)
            with self.assertRaises(dispatch_mod.EpochStale):
                dispatch_mod.verify_hold_epoch(
                    self.conn,
                    tenant_id=T1,
                    notice_id=NOTICE_1,
                    dual_control_request_id=None,
                    dual_control_now=renew_t + timedelta(seconds=30),
                )

    def test_r3_local_attacker_p1_send_resume_and_release_forward_dual_control_now_when_id_is_none(self):
        """Local Attacker [P1]: Both send.resume_send and send.release_deferred MUST
        forward dual_control_now to verify_hold_epoch even when dual_control_request_id
        is None (Beat 2 auto-resolution), so an explicit expired clock refuses instead
        of falling back to clock_timestamp() and failing open; passing neither still
        omits both kwargs for legacy mock compatibility."""
        from unittest import mock
        from packages.spine.notify import send as send_mod

        card_id = "00000000-0000-4000-8000-00000000ca99"
        expired_clock = BASE_NOW + timedelta(hours=2)

        class _DummyAdapter:
            fictional_only = False

        # (1) resume_send: dual_control_request_id=None + dual_control_now=expired_clock
        class _ResumeCursor:
            def __init__(self):
                self._sql = ""
            def __enter__(self):
                return self
            def __exit__(self, *a):
                return False
            def execute(self, sql, params=None):
                self._sql = " ".join(sql.split())
            def fetchone(self):
                if "current_tenant" in self._sql:
                    return (T1,)
                return ("dispatching", card_id)

        class _ResumeConn:
            def cursor(self):
                return _ResumeCursor()

        seen_resume_kwargs: list[dict] = []

        def fake_resume_verify(conn, **kw):
            seen_resume_kwargs.append(kw)
            if kw.get("dual_control_now") == expired_clock:
                raise dispatch_mod.EpochStale("dual-control request has expired")
            return None

        with mock.patch.object(send_mod, "_declared_wires"), \
             mock.patch.object(send_mod, "_enclosure"), \
             mock.patch.object(send_mod, "verify_hold_epoch", side_effect=fake_resume_verify), \
             mock.patch.object(send_mod, "_drive_queued", return_value={"sent": 1}), \
             mock.patch.object(send_mod, "_activate"), \
             mock.patch.object(send_mod, "_release_thaw_lease"):
            with self.assertRaisesRegex(dispatch_mod.EpochStale, "expired"):
                send_mod.resume_send(
                    _ResumeConn(),
                    tenant_id=T1,
                    notice_id=NOTICE_1,
                    adapter=_DummyAdapter(),
                    dual_control_request_id=None,
                    dual_control_now=expired_clock,
                )
            self.assertEqual(len(seen_resume_kwargs), 1)
            self.assertEqual(seen_resume_kwargs[0].get("dual_control_now"), expired_clock)
            self.assertNotIn("dual_control_request_id", seen_resume_kwargs[0])

            # Legacy compatibility: passing neither omits both kwargs
            seen_resume_kwargs.clear()
            send_mod.resume_send(
                _ResumeConn(),
                tenant_id=T1,
                notice_id=NOTICE_1,
                adapter=_DummyAdapter(),
            )
            self.assertNotIn("dual_control_request_id", seen_resume_kwargs[0])
            self.assertNotIn("dual_control_now", seen_resume_kwargs[0])

        # (2) release_deferred: dual_control_request_id=None + dual_control_now=expired_clock
        class _ReleaseCursor:
            def __enter__(self):
                return self
            def __exit__(self, *a):
                return False
            def execute(self, sql, params=None):
                pass
            def fetchone(self):
                return (T1,)
            def fetchall(self):
                return [(NOTICE_1, card_id, BASE_NOW)]

        class _ReleaseConn:
            def cursor(self):
                return _ReleaseCursor()
            def transaction(self):
                class _Tx:
                    def __enter__(self_tx):
                        return self_tx
                    def __exit__(self_tx, *a):
                        return False
                return _Tx()

        seen_release_kwargs: list[dict] = []

        def fake_release_verify(conn, **kw):
            seen_release_kwargs.append(kw)
            if kw.get("dual_control_now") == expired_clock:
                raise dispatch_mod.EpochStale("dual-control request has expired")
            return None

        with mock.patch.object(send_mod, "_declared_wires"), \
             mock.patch.object(send_mod, "_enclosure"), \
             mock.patch.object(send_mod, "verify_hold_epoch", side_effect=fake_release_verify), \
             mock.patch.object(send_mod, "check_sendable"), \
             mock.patch.object(send_mod, "_drive_queued", return_value={"sent": 1}), \
             mock.patch.object(send_mod, "_release_thaw_lease"):
            res = send_mod.release_deferred(
                _ReleaseConn(),
                tenant_id=T1,
                adapter=_DummyAdapter(),
                dual_control_request_id=None,
                dual_control_now=expired_clock,
            )
            self.assertEqual(len(seen_release_kwargs), 1)
            self.assertEqual(seen_release_kwargs[0].get("dual_control_now"), expired_clock)
            self.assertNotIn("dual_control_request_id", seen_release_kwargs[0])
            self.assertEqual(len(res), 1)
            self.assertIn("epoch_refused", res[0])
            self.assertIn("expired", res[0]["epoch_refused"])

            # Legacy compatibility: passing neither omits both kwargs
            seen_release_kwargs.clear()
            send_mod.release_deferred(
                _ReleaseConn(),
                tenant_id=T1,
                adapter=_DummyAdapter(),
            )
            self.assertNotIn("dual_control_request_id", seen_release_kwargs[0])
            self.assertNotIn("dual_control_now", seen_release_kwargs[0])

    def test_r3_local_attacker_p2_multi_candidate_hold_verification_preserves_canonical_lock_order(self):
        """Local Attacker [P2]: When Beat 2 iterates multiple candidate consumed grants
        and candidate #1 (dc_newer) fails AFTER role-check (active signer whose approver
        role was revoked) before candidate #2 (dc_older) succeeds, ZERO
        `SELECT ... FROM spine.operators ... FOR SHARE` may execute AFTER
        `LOCK TABLE spine.operator_roles IN SHARE MODE` (prevents 40P01 AB-BA deadlock)."""
        from unittest import mock
        from packages.spine.notify.aggregate_cap import AggregateCapDecision

        self.db.add_operator(T1, "counsel-patel", active=True)
        self.db.add_role(T1, "counsel-patel", "approver", None)

        # dc_older: consumed at BASE_NOW + 10s by dean-rivera + provost-chen (both stay active + approver)
        dc_older = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Older valid consumed grant dc_older",
            ttl_seconds=86400,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=dc_older.request_id,
            expected_commitment=dc_older.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign dc_older",
            now=BASE_NOW + timedelta(seconds=5),
        )
        dc.authorize_over_cap_send(
            self.conn,
            tenant_id=T1,
            request_id=dc_older.request_id,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            executed_by_ref="dispatch-fence",
            now=BASE_NOW + timedelta(seconds=10),
            consume=True,
        )

        # dc_newer: consumed at BASE_NOW + 20s by dean-rivera + counsel-patel
        dc_newer = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Newer consumed grant dc_newer before role revocation",
            ttl_seconds=600,
            now=BASE_NOW + timedelta(seconds=12),
            zone=None,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=dc_newer.request_id,
            expected_commitment=dc_newer.action_commitment,
            second_actor_ref="counsel-patel",
            reason="Co-sign dc_newer",
            now=BASE_NOW + timedelta(seconds=15),
        )
        dc.authorize_over_cap_send(
            self.conn,
            tenant_id=T1,
            request_id=dc_newer.request_id,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            executed_by_ref="dispatch-hold",
            now=BASE_NOW + timedelta(seconds=20),
            consume=True,
        )

        # Revoke counsel-patel's approver role while keeping counsel-patel ACTIVE in spine.operators!
        self.db.remove_roles(T1, "counsel-patel")

        snap_id = "00000000-0000-4000-8000-000000000994"
        approval_id = "00000000-0000-4000-8000-000000000884"
        orig_execute = _FakeCursor.execute

        def lock_spy_execute(cur_self, sql, params=None):
            norm = " ".join(sql.split())
            if norm.startswith("SELECT pg_advisory_xact_lock("):
                cur_self._rows = [(None,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT n.state, n.approval_id, a.artifact->>'snapshot_id'"):
                cur_self._rows = [(
                    "notice_active", approval_id, snap_id, None, False,
                    "dean-rivera", {"snapshot_id": snap_id}, HASH_A,
                    "rel-1", "tpl-1", {}, "stay clear", False,
                )]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT EXISTS(SELECT 1 FROM spine.approval_tokens"):
                cur_self._rows = [(False, True)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"):
                cur_self._rows = [({"cap": 150, "window_seconds": 86400},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value FROM spine.send_policy WHERE policy_key = 'global_send_freeze'"):
                cur_self._rows = [({"frozen": False},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT frozen FROM spine.tenant_send_freeze"):
                cur_self._rows = [(False,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT recipient_count FROM spine.impact_snapshots"):
                cur_self._rows = [(200,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT dcr.request_id::text FROM spine.dual_control_requests dcr"):
                t_id, nid_raw, rc_val, hash_hex = params[:4]
                rank_now = params[4]
                matches = [
                    r for r in self.db.requests.values()
                    if r["tenant_id"] == t_id
                    and r["power_kind"] == "over_cap_send"
                    and r["zone"] is None
                    and r["target_ref"] == str(nid_raw).lower()
                    and r["state"] == "consumed"
                    and r["action_payload"].get("recipient_count") == rc_val
                    and r["action_payload"].get("artifact_hash") == hash_hex
                    and r["expires_at"] > rank_now
                ]
                matches.sort(
                    key=lambda r: (
                        r["consumed_at"] or BASE_NOW,
                        r["expires_at"],
                        r["request_id"],
                    ),
                    reverse=True,
                )
                cur_self._rows = [(r["request_id"],) for r in matches]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT state FROM spine.dual_control_requests WHERE tenant_id = %s AND request_id = %s"):
                rec = self.db.requests.get(params[1])
                cur_self._rows = [(rec["state"],)] if rec and rec["tenant_id"] == params[0] else []
                cur_self._idx = 0
                return
            return orig_execute(cur_self, sql, params)

        def allow_agg(_cur, **kw):
            return (
                AggregateCapDecision(
                    allowed=True, held_prior=False, cap=150, window_seconds=86400,
                    prior_distinct=0, candidate_distinct=200, combined_distinct=200,
                    in_flight_distinct=0,
                ),
                BASE_NOW + timedelta(seconds=30),
            )

        self.db.executed_sql.clear()
        with mock.patch.object(_FakeCursor, "execute", lock_spy_execute), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", side_effect=allow_agg):
            dispatch_mod.verify_hold_epoch(
                self.conn,
                tenant_id=T1,
                notice_id=NOTICE_1,
                dual_control_request_id=None,
                dual_control_now=BASE_NOW + timedelta(seconds=30),
            )

        op_lock_indices = [
            i for i, s in enumerate(self.db.executed_sql)
            if "FROM spine.operators" in s and "FOR SHARE" in s
        ]
        role_lock_indices = [
            i for i, s in enumerate(self.db.executed_sql)
            if s == "LOCK TABLE spine.operator_roles IN SHARE MODE"
        ]
        self.assertTrue(op_lock_indices, f"Expected spine.operators FOR SHARE: {self.db.executed_sql}")
        self.assertEqual(
            len(role_lock_indices),
            1,
            f"Expected single LOCK TABLE spine.operator_roles IN SHARE MODE: {self.db.executed_sql}",
        )
        self.assertLess(
            max(op_lock_indices),
            min(role_lock_indices),
            "Lock order inverted! spine.operators FOR SHARE executed AFTER "
            f"LOCK TABLE spine.operator_roles IN SHARE MODE: op_locks={op_lock_indices}, "
            f"role_locks={role_lock_indices}",
        )

    # ── Side-Kick Round 1 Cures (P1-1 .. P2-5) ────────────────────────────

    def test_sk_r1_p1_1_countersign_preserves_canonical_lock_order_initial_and_retry(self):
        """Side-Kick R1 [P1-1]: countersign_dual_control (both initial and idempotent
        retry, including privileged_capability_grant with grantee_ref) MUST execute
        ZERO `spine.operators FOR SHARE` queries after `LOCK TABLE spine.operator_roles
        IN SHARE MODE`."""
        req = dc.initiate_privileged_capability_grant(
            self.conn,
            tenant_id=T1,
            grantee_ref="r-okafor",
            capability_name="approver",
            zone=None,
            first_actor_ref="dean-rivera",
            reason="P1-1 lock-order witness for capability grant",
            ttl_seconds=600,
            now=BASE_NOW,
        )

        # (a) Initial countersign: strict operators -> operator_roles order
        self.db.executed_sql.clear()
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Initial co-sign P1-1",
            now=BASE_NOW + timedelta(seconds=5),
        )
        op_locks = [
            i for i, s in enumerate(self.db.executed_sql)
            if "FROM spine.operators" in s and "FOR SHARE" in s
        ]
        role_locks = [
            i for i, s in enumerate(self.db.executed_sql)
            if s == "LOCK TABLE spine.operator_roles IN SHARE MODE"
        ]
        self.assertTrue(op_locks, f"Missing spine.operators FOR SHARE: {self.db.executed_sql}")
        self.assertEqual(len(role_locks), 1, f"Expected 1 role lock: {self.db.executed_sql}")
        self.assertLess(
            max(op_locks),
            min(role_locks),
            f"Initial countersign inverted lock order: op_locks={op_locks}, role_locks={role_locks}",
        )

        # (b) Idempotent retry: strict operators -> operator_roles order
        self.db.executed_sql.clear()
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Idempotent retry P1-1",
            now=BASE_NOW + timedelta(seconds=10),
        )
        op_locks_retry = [
            i for i, s in enumerate(self.db.executed_sql)
            if "FROM spine.operators" in s and "FOR SHARE" in s
        ]
        role_locks_retry = [
            i for i, s in enumerate(self.db.executed_sql)
            if s == "LOCK TABLE spine.operator_roles IN SHARE MODE"
        ]
        self.assertTrue(op_locks_retry)
        self.assertEqual(len(role_locks_retry), 1)
        self.assertLess(
            max(op_locks_retry),
            min(role_locks_retry),
            f"Retry countersign inverted lock order: op_locks={op_locks_retry}, role_locks={role_locks_retry}",
        )

        # (c) D8(1) no-oracle order preserved: unauthorized second_actor_ref fails with
        #     PermissionError even if first_actor_ref is deactivated AND commitment is wrong!
        req2 = dc.initiate_structural_graph_edit(
            self.conn,
            tenant_id=T1,
            graph_id="graph-p1-1-oracle",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="P1-1 no-oracle witness",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        self.db.set_active(T1, "dean-rivera", False)
        try:
            with self.assertRaises(PermissionError):
                dc.countersign_dual_control(
                    self.conn,
                    tenant_id=T1,
                    request_id=req2.request_id,
                    expected_commitment=HASH_B,
                    second_actor_ref="r-okafor",  # on_call only, not approver
                    reason="Unauthorized probe",
                    now=BASE_NOW + timedelta(seconds=5),
                )
        finally:
            self.db.set_active(T1, "dean-rivera", True)

    def test_sk_r1_p1_2_release_deferred_singular_id_isolation_and_sticky_aggregate_cap_hold(self):
        """Side-Kick R1 [P1-2]:
        (a) release_deferred rejects passing BOTH dual_control_request_id and dual_control_request_ids;
        (b) singular dual_control_request_id with len(due) > 1 forwards ONLY to its target_ref notice,
            never broadcasting to sibling notices;
        (c) verify_hold_epoch still stamps sticky #655 aggregate_cap_hold before raising EpochStale
            when an invalid/mismatched dual_control_request_id fails on an under-per-send-cap rolling breach."""
        from unittest import mock
        from packages.spine.notify import send as send_mod
        from packages.spine.notify.aggregate_cap import AggregateCapDecision

        card_a = "00000000-0000-4000-8000-00000000ca11"
        card_b = "00000000-0000-4000-8000-00000000ca12"
        dc_a = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=160,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="P1-2 Notice A grant",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )

        class _DummyAdapter:
            fictional_only = False

        class _MultiDueCursor:
            def __init__(self, db_ref):
                self._db = db_ref
                self._sql = ""
                self._params = None
            def __enter__(self):
                return self
            def __exit__(self, *a):
                return False
            def execute(self, sql, params=None):
                self._sql = " ".join(sql.split())
                self._params = params
            def fetchone(self):
                if "current_tenant" in self._sql:
                    return (T1,)
                if "SELECT target_ref FROM spine.dual_control_requests" in self._sql:
                    rec = self._db.requests.get(self._params[1])
                    if rec and rec["tenant_id"] == self._params[0] and rec["power_kind"] == "over_cap_send":
                        return (rec["target_ref"],)
                    return None
                return None
            def fetchall(self):
                return [(NOTICE_1, card_a, BASE_NOW), (NOTICE_2, card_b, BASE_NOW)]

        class _MultiDueConn:
            def __init__(self, db_ref):
                self._db = db_ref
            def cursor(self):
                return _MultiDueCursor(self._db)
            def transaction(self):
                class _Tx:
                    def __enter__(self_tx):
                        return self_tx
                    def __exit__(self_tx, *a):
                        return False
                return _Tx()

        # (a) Passing BOTH singular and mapping raises ValueError
        with mock.patch.object(send_mod, "_declared_wires"), \
             mock.patch.object(send_mod, "_enclosure"):
            with self.assertRaises(ValueError):
                send_mod.release_deferred(
                    _MultiDueConn(self.db),
                    tenant_id=T1,
                    adapter=_DummyAdapter(),
                    dual_control_request_id=dc_a.request_id,
                    dual_control_request_ids={NOTICE_1: dc_a.request_id},
                )

        # (b) Singular dual_control_request_id forwarded ONLY to NOTICE_1, NOT sibling NOTICE_2!
        seen_calls: list[dict] = []

        def capture_verify(conn, **kw):
            seen_calls.append(kw)
            return None

        with mock.patch.object(send_mod, "_declared_wires"), \
             mock.patch.object(send_mod, "_enclosure"), \
             mock.patch.object(send_mod, "verify_hold_epoch", side_effect=capture_verify), \
             mock.patch.object(send_mod, "check_sendable"), \
             mock.patch.object(send_mod, "_drive_queued", return_value={"sent": 1}), \
             mock.patch.object(send_mod, "_release_thaw_lease"):
            send_mod.release_deferred(
                _MultiDueConn(self.db),
                tenant_id=T1,
                adapter=_DummyAdapter(),
                dual_control_request_id=dc_a.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=10),
            )
        by_notice = {c["notice_id"]: c for c in seen_calls}
        self.assertEqual(by_notice[NOTICE_1].get("dual_control_request_id"), dc_a.request_id)
        self.assertNotIn(
            "dual_control_request_id",
            by_notice[NOTICE_2],
            f"Singular dual_control_request_id leaked to sibling notice: {by_notice[NOTICE_2]}",
        )
        self.assertEqual(by_notice[NOTICE_2].get("dual_control_now"), BASE_NOW + timedelta(seconds=10))

        # (c) verify_hold_epoch stamps #655 aggregate_cap_hold even when explicit mismatched DC fails!
        snap_id = "00000000-0000-4000-8000-000000000995"
        approval_id = "00000000-0000-4000-8000-000000000885"
        orig_execute = _FakeCursor.execute

        def rolling_breach_execute(cur_self, sql, params=None):
            norm = " ".join(sql.split())
            if norm.startswith("SELECT pg_advisory_xact_lock("):
                cur_self._rows = [(None,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT n.state, n.approval_id, a.artifact->>'snapshot_id'"):
                cur_self._rows = [(
                    "notice_active", approval_id, snap_id, None, False,
                    "dean-rivera", {"snapshot_id": snap_id}, HASH_A,
                    "rel-1", "tpl-1", {}, "stay clear", False,
                )]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT EXISTS(SELECT 1 FROM spine.approval_tokens"):
                cur_self._rows = [(False, True)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"):
                cur_self._rows = [({"cap": 150, "window_seconds": 86400},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value FROM spine.send_policy WHERE policy_key = 'global_send_freeze'"):
                cur_self._rows = [({"frozen": False},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT frozen FROM spine.tenant_send_freeze"):
                cur_self._rows = [(False,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT recipient_count FROM spine.impact_snapshots"):
                cur_self._rows = [(100,)]  # single_over_cap = False (100 <= 150)
                cur_self._idx = 0
                return
            if norm.startswith("SELECT state FROM spine.dual_control_requests WHERE tenant_id = %s AND request_id = %s"):
                rec = self.db.requests.get(params[1])
                cur_self._rows = [(rec["state"],)] if rec and rec["tenant_id"] == params[0] else []
                cur_self._idx = 0
                return
            return orig_execute(cur_self, sql, params)

        breach_dec = AggregateCapDecision(
            allowed=False, held_prior=False, cap=150, window_seconds=86400,
            prior_distinct=80, candidate_distinct=100, combined_distinct=180,
            in_flight_distinct=0, reason="rolling window 180 > 150",
        )
        with mock.patch.object(_FakeCursor, "execute", rolling_breach_execute), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(breach_dec, BASE_NOW)), \
             mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp:
            with self.assertRaises(dispatch_mod.EpochStale):
                dispatch_mod.verify_hold_epoch(
                    self.conn,
                    tenant_id=T1,
                    notice_id=NOTICE_2,
                    dual_control_request_id=dc_a.request_id,  # mismatched grant bound to NOTICE_1!
                    dual_control_now=BASE_NOW + timedelta(seconds=10),
                )
            mock_stamp.assert_called_once()

    def test_sk_r1_p1_3_spine_app_cannot_bypass_global_freeze_wall_via_dual_control_api(self):
        """Side-Kick R1 [P1-3]: Tenant-scoped spine_app MUST be refused on
        initiate_dual_control, countersign_dual_control, and consume_dual_control
        for target_ref='policy:global_send_freeze' or action_payload['policy_key']=='global_send_freeze',
        AND 0157's DB trigger MUST mirror the superuser enforcement."""
        app_conn = self.db.open_session(T1, db_user="spine_app", is_super=False)

        # (a) Direct initiate_dual_control by spine_app refused (both target_ref and policy_key forms)
        with self.assertRaises(PermissionError):
            dc.initiate_dual_control(
                app_conn,
                tenant_id=T1,
                power_kind=dc.POWER_OVER_CAP_SEND,
                target_ref="policy:global_send_freeze",
                action_payload={"policy_key": "global_send_freeze", "frozen": False},
                first_actor_ref="dean-rivera",
                reason="Tenant spine_app bypass attempt via target_ref",
                ttl_seconds=600,
                now=BASE_NOW,
                zone=None,
            )
        with self.assertRaises(PermissionError):
            dc.initiate_dual_control(
                app_conn,
                tenant_id=T1,
                power_kind=dc.POWER_OVER_CAP_SEND,
                target_ref="policy:decoy_target",
                action_payload={"policy_key": "global_send_freeze", "frozen": False},
                first_actor_ref="dean-rivera",
                reason="Tenant spine_app bypass attempt via policy_key",
                ttl_seconds=600,
                now=BASE_NOW,
                zone=None,
            )

        # (b) Platform superuser initiates; spine_app CANNOT countersign!
        req = freeze_mod.initiate_global_freeze_change(
            self.conn,
            tenant_id=T1,
            frozen=False,
            first_actor_ref="dean-rivera",
            reason="Platform superuser initiated global freeze lift",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        with self.assertRaises(PermissionError):
            dc.countersign_dual_control(
                app_conn,
                tenant_id=T1,
                request_id=req.request_id,
                expected_commitment=req.action_commitment,
                second_actor_ref="provost-chen",
                reason="Tenant spine_app countersign bypass attempt",
                now=BASE_NOW + timedelta(seconds=5),
            )

        # (c) Platform superuser countersigns; spine_app CANNOT consume!
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Platform superuser co-sign",
            now=BASE_NOW + timedelta(seconds=5),
        )
        with self.assertRaises(PermissionError):
            dc.consume_dual_control(
                app_conn,
                tenant_id=T1,
                request_id=req.request_id,
                power_kind=dc.POWER_OVER_CAP_SEND,
                target_ref="policy:global_send_freeze",
                action_payload={"policy_key": "global_send_freeze", "frozen": False},
                executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=10),
                zone=None,
            )

        # (d) 0157 SQL trigger mirrors the platform superuser check
        sql_0157 = (
            pathlib.Path(__file__).resolve().parents[3]
            / "db" / "migrations" / "0157_two_human_dual_control.sql"
        ).read_text(encoding="utf-8")
        self.assertIn("policy:global_send_freeze", sql_0157)
        self.assertIn("pg_catalog.pg_roles", sql_0157)
        self.assertIn("rolsuper", sql_0157)

    def test_sk_r1_p1_4_verify_hold_epoch_validates_dual_control_now_and_reads_clock_once(self):
        """Side-Kick R1 [P1-4]: dispatch.verify_hold_epoch (and sibling entry points)
        MUST validate dual_control_now via validate_clock() at entry (raising ValueError,
        never EpochStale or PG InvalidDatetimeFormat) and query clock_timestamp() at most once."""
        from unittest import mock
        from packages.spine.notify.aggregate_cap import AggregateCapDecision

        naive_dt = datetime(2026, 12, 7, 12, 0, 0)  # tzinfo=None!
        for bad_now in (naive_dt, "2026-12-07T12:00:00Z", 12345):
            with self.subTest(bad_now=bad_now):
                with self.assertRaises(ValueError) as ctx:
                    dispatch_mod.verify_hold_epoch(
                        self.conn,
                        tenant_id=T1,
                        notice_id=NOTICE_1,
                        dual_control_request_id=None,
                        dual_control_now=bad_now,  # type: ignore[arg-type]
                    )
                self.assertNotIsInstance(ctx.exception, dispatch_mod.EpochStale)
                with self.assertRaises(ValueError) as ctx2:
                    dispatch_mod.current_epoch(
                        self.conn,
                        tenant_id=T1,
                        notice_id=NOTICE_1,
                        dual_control_now=bad_now,  # type: ignore[arg-type]
                    )
                self.assertNotIsInstance(ctx2.exception, dispatch_mod.EpochStale)

        # Verify clock_timestamp() is queried AT MOST ONCE when dual_control_now is None
        dc1 = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="P1-4 single clock read witness",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=dc1.request_id,
            expected_commitment=dc1.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign P1-4",
            now=BASE_NOW + timedelta(seconds=5),
        )
        dc.authorize_over_cap_send(
            self.conn,
            tenant_id=T1,
            request_id=dc1.request_id,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            executed_by_ref="dispatch-fence",
            now=BASE_NOW + timedelta(seconds=10),
            consume=True,
        )
        snap_id = "00000000-0000-4000-8000-000000000996"
        approval_id = "00000000-0000-4000-8000-000000000886"
        orig_execute = _FakeCursor.execute
        clock_reads = 0

        def single_clock_execute(cur_self, sql, params=None):
            nonlocal clock_reads
            norm = " ".join(sql.split())
            if norm == "SELECT clock_timestamp()":
                clock_reads += 1
                cur_self._rows = [(BASE_NOW + timedelta(seconds=20),)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT pg_advisory_xact_lock("):
                cur_self._rows = [(None,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT n.state, n.approval_id, a.artifact->>'snapshot_id'"):
                cur_self._rows = [(
                    "notice_active", approval_id, snap_id, None, False,
                    "dean-rivera", {"snapshot_id": snap_id}, HASH_A,
                    "rel-1", "tpl-1", {}, "stay clear", False,
                )]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT EXISTS(SELECT 1 FROM spine.approval_tokens"):
                cur_self._rows = [(False, True)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"):
                cur_self._rows = [({"cap": 150, "window_seconds": 86400},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value FROM spine.send_policy WHERE policy_key = 'global_send_freeze'"):
                cur_self._rows = [({"frozen": False},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT frozen FROM spine.tenant_send_freeze"):
                cur_self._rows = [(False,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT recipient_count FROM spine.impact_snapshots"):
                cur_self._rows = [(200,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT dcr.request_id::text FROM spine.dual_control_requests dcr"):
                cur_self._rows = [(dc1.request_id,)]
                cur_self._idx = 0
                return
            return orig_execute(cur_self, sql, params)

        allow_dec = AggregateCapDecision(
            allowed=True, held_prior=False, cap=150, window_seconds=86400,
            prior_distinct=0, candidate_distinct=200, combined_distinct=200,
            in_flight_distinct=0,
        )
        with mock.patch.object(_FakeCursor, "execute", single_clock_execute), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(allow_dec, BASE_NOW + timedelta(seconds=20))):
            dispatch_mod.verify_hold_epoch(
                self.conn,
                tenant_id=T1,
                notice_id=NOTICE_1,
                dual_control_request_id=None,
                dual_control_now=None,
            )
        self.assertEqual(clock_reads, 1, f"Expected single clock_timestamp() read, saw {clock_reads}")

    def test_sk_r1_p2_5_freeze_and_dual_control_input_and_uuid_boundary_guards(self):
        """Side-Kick R1 [P2-5]:
        1. Non-string actor_ref/reason on lift_global_freeze & lift_tenant_freeze raise ValueError (not TypeError);
        2. validate_tenant_id/validate_request_id reject urn:uuid: & whitespace, _normalize_digest_bytes rejects whitespace;
        3. set_freeze refuses mismatched tenant_id vs dual_control_tenant_id with ValueError."""
        req_id = "00000000-0000-4000-8000-000000000dc9"
        # 1. Non-string actor_ref / reason -> ValueError (never TypeError)
        for bad_actor, bad_reason in ((123, "valid"), ("dean-rivera", 456), (["dean"], "valid")):
            with self.assertRaises(ValueError):
                freeze_mod.lift_global_freeze(
                    self.conn, tenant_id=T1, request_id=req_id,
                    actor_ref=bad_actor, reason=bad_reason, now=BASE_NOW,  # type: ignore[arg-type]
                )
            with self.assertRaises(ValueError):
                freeze_mod.lift_tenant_freeze(
                    self.conn, tenant_id=T1, request_id=req_id,
                    actor_ref=bad_actor, reason=bad_reason, now=BASE_NOW,  # type: ignore[arg-type]
                )

        # 2. UUID & digest boundary hygiene (no urn:uuid:, no surrounding whitespace)
        for bad_uuid in (f"urn:uuid:{T1}", f" {T1}", f"{T1} ", f"{T1}\n"):
            with self.subTest(bad_uuid=bad_uuid):
                with self.assertRaises(ValueError):
                    dc.validate_tenant_id(bad_uuid)
                with self.assertRaises(ValueError):
                    dc.validate_request_id(bad_uuid)
        for bad_hex in (f" {HASH_A.hex()}", f"{HASH_A.hex()} ", f"{HASH_A.hex()}\n"):
            with self.subTest(bad_hex=bad_hex):
                with self.assertRaises(ValueError):
                    dc._normalize_digest_bytes(bad_hex, field_name="expected_commitment")

        # 3. set_freeze with both tenant_id and mismatched dual_control_tenant_id -> ValueError
        with self.assertRaises(ValueError):
            freeze_mod.set_freeze(
                self.conn,
                actor_ref="dean-rivera",
                reason="Mismatched tenant_id probe",
                frozen=False,
                tenant_id=T1,
                dual_control_request_id=req_id,
                dual_control_tenant_id=T2,
                dual_control_now=BASE_NOW,
            )

    # ── Side-Kick Round 2 / Round 3 FINAL Cures (P1-1, P1-2, P2-3) ────────

    def test_sk_r2_p1_1_claim_for_send_stamps_sticky_hold_on_epoch_stale_paths_a_and_b(self):
        """Side-Kick R2 [P1-1]: claim_for_send MUST stamp #655 sticky
        aggregate_cap_hold before re-raising EpochStale when a bogus, expired,
        or mismatched dual_control_request_id fails on a rolling-window breach
        across BOTH Path A (initial current_epoch + recheck_allowed retry) AND
        Path B (need_dc_pin=True after claimed->executed race), while preserving
        fictional_only live-cutover rollback."""
        from unittest import mock
        from packages.spine.notify.aggregate_cap import AggregateCapDecision
        NotFictional = dispatch_mod.NotFictional

        # Create a grant bound to NOTICE_2 (mismatched for NOTICE_1) and an expired grant for NOTICE_1
        dc_other = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_2,
            recipient_count=100,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Mismatched grant for NOTICE_2",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=dc_other.request_id,
            expected_commitment=dc_other.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign NOTICE_2 grant",
            now=BASE_NOW + timedelta(seconds=5),
        )
        dc_expired = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=100,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Expired grant for NOTICE_1",
            ttl_seconds=60,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=dc_expired.request_id,
            expected_commitment=dc_expired.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign expired grant",
            now=BASE_NOW + timedelta(seconds=5),
        )
        bogus_dc_id = "00000000-0000-4000-8000-00000000dead"
        snap_id = "00000000-0000-4000-8000-000000000971"
        approval_id = "00000000-0000-4000-8000-000000000871"
        outbox_id = "00000000-0000-4000-8000-000000000771"
        orig_execute = _FakeCursor.execute

        def dispatch_execute(cur_self, sql, params=None):
            norm = " ".join(sql.split())
            if norm.startswith("SELECT pg_advisory_xact_lock("):
                cur_self._rows = [(None,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT payload_ref FROM spine.outbox"):
                cur_self._rows = [({"notice_id": NOTICE_1},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT n.state, n.approval_id, s.graph_release_ref, n.expiry"):
                cur_self._rows = [("approved", approval_id, "rel-1", None, False)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT state, approval_id"):
                cur_self._rows = [("approved", approval_id, False)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT token_id FROM spine.approval_tokens"):
                cur_self._rows = [("tok-1",)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT artifact->>'snapshot_id', approver_ref, artifact, rendering_hash FROM spine.approvals"):
                cur_self._rows = [(snap_id, "dean-rivera", {"snapshot_id": snap_id}, HASH_A)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT policy_key, value, version FROM spine.send_policy"):
                cur_self._rows = [
                    ("global_send_freeze", {"frozen": False}, 1),
                    ("blast_radius_cap", {"cap": 150, "window_seconds": 86400}, 1),
                ]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value, version FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"):
                cur_self._rows = [({"cap": 150, "window_seconds": 86400}, 1)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT frozen, version FROM spine.tenant_send_freeze"):
                cur_self._rows = [(False, 0)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT recipient_count FROM spine.impact_snapshots"):
                cur_self._rows = [(100,)]  # candidate <= 150
                cur_self._idx = 0
                return
            return orig_execute(cur_self, sql, params)

        breach_dec = AggregateCapDecision(
            allowed=False, held_prior=False, cap=150, window_seconds=86400,
            prior_distinct=80, candidate_distinct=100, combined_distinct=180,
            in_flight_distinct=0, reason="rolling window 80 + 100 = 180 > 150",
        )
        allow_dec = AggregateCapDecision(
            allowed=True, held_prior=False, cap=150, window_seconds=86400,
            prior_distinct=0, candidate_distinct=100, combined_distinct=100,
            in_flight_distinct=0,
        )

        # Path A: initial current_epoch hits rolling breach & raises plain EpochStale on bogus/mismatched/expired DC
        for label, bad_dc_id, dc_now in (
            ("bogus", bogus_dc_id, BASE_NOW + timedelta(seconds=10)),
            ("mismatched", dc_other.request_id, BASE_NOW + timedelta(seconds=10)),
            ("expired", dc_expired.request_id, BASE_NOW + timedelta(seconds=120)),
        ):
            with self.subTest(path="A", kind=label):
                with mock.patch.object(_FakeCursor, "execute", dispatch_execute), \
                     mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(breach_dec, dc_now)), \
                     mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp:
                    with self.assertRaises(dispatch_mod.EpochStale) as ctx:
                        dispatch_mod.claim_for_send(
                            self.conn,
                            tenant_id=T1,
                            outbox_id=outbox_id,
                            claimant="worker-a",
                            lease_seconds=60,
                            dual_control_request_id=bad_dc_id,
                            dual_control_now=dc_now,
                        )
                    self.assertNotIsInstance(ctx.exception, dispatch_mod.AggregateCapExceeded)
                    mock_stamp.assert_called_once()
                    self.assertEqual(mock_stamp.call_args.kwargs.get("expected_state"), "pending")
                    self.assertEqual(mock_stamp.call_args.kwargs.get("outbox_id"), outbox_id)
                    self.assertEqual(mock_stamp.call_args.kwargs.get("approval_id"), approval_id)

        # Path A with fictional_only=True: _require_fictional runs inside tx and propagates NotFictional
        with mock.patch.object(_FakeCursor, "execute", dispatch_execute), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(breach_dec, BASE_NOW + timedelta(seconds=10))), \
             mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp, \
             mock.patch.object(dispatch_mod, "_require_fictional", side_effect=NotFictional("cutover")) as mock_fic:
            with self.assertRaises(NotFictional):
                dispatch_mod.claim_for_send(
                    self.conn,
                    tenant_id=T1,
                    outbox_id=outbox_id,
                    claimant="worker-a",
                    lease_seconds=60,
                    fictional_only=True,
                    dual_control_request_id=bogus_dc_id,
                    dual_control_now=BASE_NOW + timedelta(seconds=10),
                )
            mock_stamp.assert_called_once()
            mock_fic.assert_called_once()
            self.assertTrue(mock_fic.call_args.kwargs.get("lock"))

        # Path B: unlocked current_epoch allows, locked tx hits rolling breach -> need_dc_pin=True ->
        # current_epoch(..., _pin_dual_control=True) raises EpochStale on bogus/mismatched/expired DC ->
        # MUST stamp sticky aggregate_cap_hold before re-raising EpochStale!
        for label, bad_dc_id, dc_now in (
            ("bogus", bogus_dc_id, BASE_NOW + timedelta(seconds=10)),
            ("mismatched", dc_other.request_id, BASE_NOW + timedelta(seconds=10)),
            ("expired", dc_expired.request_id, BASE_NOW + timedelta(seconds=120)),
        ):
            with self.subTest(path="B", kind=label):
                phase = {"called": 0}

                def race_breach_agg(_cur, **kw):
                    phase["called"] += 1
                    if phase["called"] == 1:
                        return (allow_dec, dc_now)
                    return (breach_dec, dc_now)

                with mock.patch.object(_FakeCursor, "execute", dispatch_execute), \
                     mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", side_effect=race_breach_agg), \
                     mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp:
                    with self.assertRaises(dispatch_mod.EpochStale) as ctx:
                        dispatch_mod.claim_for_send(
                            self.conn,
                            tenant_id=T1,
                            outbox_id=outbox_id,
                            claimant="worker-b",
                            lease_seconds=60,
                            dual_control_request_id=bad_dc_id,
                            dual_control_now=dc_now,
                        )
                    self.assertNotIsInstance(ctx.exception, dispatch_mod.AggregateCapExceeded)
                    mock_stamp.assert_called_once()
                    self.assertEqual(mock_stamp.call_args.kwargs.get("expected_state"), "pending")
                    self.assertEqual(mock_stamp.call_args.kwargs.get("outbox_id"), outbox_id)

    def test_sk_r2_p1_2_release_deferred_singular_id_len1_isolation_and_invalid_uuid_consistency(self):
        """Side-Kick R2 [P1-2]:
        (a) release_deferred with len(due) == 1 (NOTICE_2 holding Beat-2 DC_B) called with
            singular dual_control_request_id=DC_A (bound to NOTICE_1) MUST NOT forward DC_A
            to NOTICE_2 (NOTICE_2 releases cleanly via Beat-2 with ZERO epoch_refused);
        (b) release_deferred with len(due) == 1 (NOTICE_1) called with DC_A.upper() forwards
            canonical lowercase DC_A;
        (c) malformed dual_control_request_id='not-a-uuid' raises ValueError identically for
            len(due) == 0, 1, and >1 (validated at entry before scanning due)."""
        from unittest import mock
        from packages.spine.notify import send as send_mod

        card_a = "00000000-0000-4000-8000-00000000ca21"
        card_b = "00000000-0000-4000-8000-00000000ca22"
        dc_a = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=160,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="P1-2 R2 Notice A grant",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )

        class _DummyAdapter:
            fictional_only = False

        def _make_due_conn(due_rows):
            class _Cursor:
                def __init__(self, db_ref):
                    self._db = db_ref
                    self._sql = ""
                    self._params = None
                def __enter__(self):
                    return self
                def __exit__(self, *a):
                    return False
                def execute(self, sql, params=None):
                    self._sql = " ".join(sql.split())
                    self._params = params
                def fetchone(self):
                    if "current_tenant" in self._sql:
                        return (T1,)
                    if "SELECT target_ref FROM spine.dual_control_requests" in self._sql:
                        rec = self._db.requests.get(self._params[1])
                        if rec and rec["tenant_id"] == self._params[0] and rec["power_kind"] == "over_cap_send":
                            return (rec["target_ref"],)
                        return None
                    return None
                def fetchall(self):
                    return list(due_rows)

            class _Conn:
                def __init__(self, db_ref):
                    self._db = db_ref
                def cursor(self):
                    return _Cursor(self._db)
                def transaction(self):
                    class _Tx:
                        def __enter__(self_tx):
                            return self_tx
                        def __exit__(self_tx, *a):
                            return False
                    return _Tx()

            return _Conn(self.db)

        # (a) len(due) == 1 with unrelated NOTICE_2: DC_A MUST NOT be forwarded to NOTICE_2!
        seen_calls: list[dict] = []

        def capture_verify(conn, **kw):
            seen_calls.append(kw)
            return None

        with mock.patch.object(send_mod, "_declared_wires"), \
             mock.patch.object(send_mod, "_enclosure"), \
             mock.patch.object(send_mod, "verify_hold_epoch", side_effect=capture_verify), \
             mock.patch.object(send_mod, "check_sendable"), \
             mock.patch.object(send_mod, "_drive_queued", return_value={"accepted": 1}), \
             mock.patch.object(send_mod, "_release_thaw_lease"):
            res = send_mod.release_deferred(
                _make_due_conn([(NOTICE_2, card_b, BASE_NOW)]),
                tenant_id=T1,
                adapter=_DummyAdapter(),
                dual_control_request_id=dc_a.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=10),
            )
        self.assertEqual(len(res), 1)
        self.assertNotIn("epoch_refused", res[0])
        self.assertEqual(len(seen_calls), 1)
        self.assertEqual(seen_calls[0]["notice_id"], NOTICE_2)
        self.assertNotIn(
            "dual_control_request_id",
            seen_calls[0],
            f"Singular DC_A leaked to unrelated NOTICE_2 when len(due)==1: {seen_calls[0]}",
        )
        self.assertEqual(seen_calls[0].get("dual_control_now"), BASE_NOW + timedelta(seconds=10))

        # (b) len(due) == 1 with matching NOTICE_1 and uppercase DC_A: forwards canonical lowercase DC_A
        seen_calls.clear()
        with mock.patch.object(send_mod, "_declared_wires"), \
             mock.patch.object(send_mod, "_enclosure"), \
             mock.patch.object(send_mod, "verify_hold_epoch", side_effect=capture_verify), \
             mock.patch.object(send_mod, "check_sendable"), \
             mock.patch.object(send_mod, "_drive_queued", return_value={"accepted": 1}), \
             mock.patch.object(send_mod, "_release_thaw_lease"):
            res_match = send_mod.release_deferred(
                _make_due_conn([(NOTICE_1, card_a, BASE_NOW)]),
                tenant_id=T1,
                adapter=_DummyAdapter(),
                dual_control_request_id=dc_a.request_id.upper(),
                dual_control_now=BASE_NOW + timedelta(seconds=10),
            )
        self.assertEqual(len(res_match), 1)
        self.assertEqual(seen_calls[0].get("dual_control_request_id"), dc_a.request_id)

        # (c) Malformed dual_control_request_id raises ValueError identically for len(due) == 0, 1, >1
        for due_rows in (
            [],
            [(NOTICE_2, card_b, BASE_NOW)],
            [(NOTICE_1, card_a, BASE_NOW), (NOTICE_2, card_b, BASE_NOW)],
        ):
            with self.subTest(due_len=len(due_rows)):
                with mock.patch.object(send_mod, "_declared_wires"), \
                     mock.patch.object(send_mod, "_enclosure"):
                    with self.assertRaises(ValueError):
                        send_mod.release_deferred(
                            _make_due_conn(due_rows),
                            tenant_id=T1,
                            adapter=_DummyAdapter(),
                            dual_control_request_id="not-a-uuid",
                        )

    def test_sk_r2_p2_3_pg_catalog_pg_roles_and_unconditional_dual_control_now_entry_validation(self):
        """Side-Kick R2 [P2-3]:
        (a) dual_control.py and freeze.py qualify pg_catalog.pg_roles (zero unqualified FROM pg_roles);
        (b) naive dual_control_now raises ValueError unconditionally at entry of send.run_send,
            send.resume_send, send.release_deferred (even when len(due)==0 and id is None),
            freeze.set_freeze, and all dispatch entry points."""
        import inspect
        from unittest import mock
        from packages.spine.notify import send as send_mod

        dc_src = inspect.getsource(dc)
        freeze_src = inspect.getsource(freeze_mod)
        self.assertIn("FROM pg_catalog.pg_roles", dc_src)
        self.assertNotIn("FROM pg_roles", dc_src)
        self.assertIn("FROM pg_catalog.pg_roles", freeze_src)
        self.assertNotIn("FROM pg_roles", freeze_src)

        class _DummyAdapter:
            fictional_only = False

        class _ZeroDueCursor:
            def __enter__(self):
                return self
            def __exit__(self, *a):
                return False
            def execute(self, sql, params=None):
                pass
            def fetchone(self):
                return (T1,)
            def fetchall(self):
                return []

        class _ZeroDueConn:
            def cursor(self):
                return _ZeroDueCursor()

        naive_now = datetime(2026, 12, 7, 12, 0, 0)
        outbox_id = "00000000-0000-4000-8000-000000000772"

        with mock.patch.object(send_mod, "_declared_wires"), \
             mock.patch.object(send_mod, "_enclosure"):
            with self.assertRaises(ValueError):
                send_mod.run_send(
                    _ZeroDueConn(),
                    tenant_id=T1,
                    outbox_id=outbox_id,
                    claimant="worker-1",
                    adapter=_DummyAdapter(),
                    dual_control_request_id=None,
                    dual_control_now=naive_now,
                )
            with self.assertRaises(ValueError):
                send_mod.resume_send(
                    _ZeroDueConn(),
                    tenant_id=T1,
                    notice_id=NOTICE_1,
                    adapter=_DummyAdapter(),
                    dual_control_request_id=None,
                    dual_control_now=naive_now,
                )
            with self.assertRaises(ValueError):
                send_mod.release_deferred(
                    _ZeroDueConn(),
                    tenant_id=T1,
                    adapter=_DummyAdapter(),
                    dual_control_request_id=None,
                    dual_control_now=naive_now,
                )

        # Also verify freeze.set_freeze and dispatch entry points reject naive dual_control_now unconditionally
        with self.assertRaises(ValueError):
            freeze_mod.set_freeze(
                self.conn,
                actor_ref="dean-rivera",
                reason="Naive clock probe",
                frozen=True,
                tenant_id=T1,
                dual_control_request_id=None,
                dual_control_now=naive_now,
            )
        with self.assertRaises(ValueError):
            dispatch_mod.claim_for_send(
                self.conn,
                tenant_id=T1,
                outbox_id=outbox_id,
                claimant="worker-1",
                lease_seconds=60,
                dual_control_request_id=None,
                dual_control_now=naive_now,
            )
        with self.assertRaises(ValueError):
            dispatch_mod.prepare_proceed_to_wire(
                self.conn,
                tenant_id=T1,
                outbox_id=outbox_id,
                claimant="worker-1",
                dual_control_request_id=None,
                dual_control_now=naive_now,
            )
        with self.assertRaises(ValueError):
            dispatch_mod.proceed_to_wire(
                self.conn,
                tenant_id=T1,
                outbox_id=outbox_id,
                claimant="worker-1",
                dual_control_request_id=None,
                dual_control_now=naive_now,
            )

    def test_sk_r3_delta_p1_1_claim_for_send_never_stamps_sticky_hold_on_freeze_or_expiry(self):
        """Local Attacker delta [P1-1]: When current_epoch() raises plain EpochStale
        for a non-dual-control reason (global/tenant send freeze or notice expiry),
        claim_for_send() MUST NOT stamp a permanent sticky #655 aggregate_cap_hold
        on either Path A (initial current_epoch) or Path B (_pin_dual_control retry),
        even when the caller supplied a valid over_cap_send dual_control_request_id
        on a rolling-window-breaching notice. Only _DualControlEpochStale from
        _verify_epoch_dc() triggers _stamp_aggregate_cap_hold_on_epoch_stale()."""
        from unittest import mock
        from packages.spine.notify.aggregate_cap import AggregateCapDecision

        valid_dc = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=100,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Valid grant during temporary freeze/expiry",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=valid_dc.request_id,
            expected_commitment=valid_dc.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign valid grant",
            now=BASE_NOW + timedelta(seconds=5),
        )
        bogus_dc_id = "00000000-0000-4000-8000-00000000dead"
        snap_id = "00000000-0000-4000-8000-000000000972"
        approval_id = "00000000-0000-4000-8000-000000000872"
        outbox_id = "00000000-0000-4000-8000-000000000772"
        orig_execute = _FakeCursor.execute
        world = {"global_frozen": False, "tenant_frozen": False, "expired": False}

        def dispatch_execute(cur_self, sql, params=None):
            norm = " ".join(sql.split())
            if norm.startswith("SELECT pg_advisory_xact_lock("):
                cur_self._rows = [(None,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT payload_ref FROM spine.outbox"):
                cur_self._rows = [({"notice_id": NOTICE_1},)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT n.state, n.approval_id, s.graph_release_ref, n.expiry"):
                exp_ts = BASE_NOW - timedelta(seconds=1) if world["expired"] else None
                cur_self._rows = [("approved", approval_id, "rel-1", exp_ts, world["expired"])]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT state, approval_id"):
                cur_self._rows = [("approved", approval_id, world["expired"])]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT token_id FROM spine.approval_tokens"):
                cur_self._rows = [("tok-1",)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT artifact->>'snapshot_id', approver_ref, artifact, rendering_hash FROM spine.approvals"):
                cur_self._rows = [(snap_id, "dean-rivera", {"snapshot_id": snap_id}, HASH_A)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT policy_key, value, version FROM spine.send_policy"):
                cur_self._rows = [
                    ("global_send_freeze", {"frozen": world["global_frozen"]}, 1),
                    ("blast_radius_cap", {"cap": 150, "window_seconds": 86400}, 1),
                ]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT value, version FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"):
                cur_self._rows = [({"cap": 150, "window_seconds": 86400}, 1)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT frozen, version FROM spine.tenant_send_freeze"):
                cur_self._rows = [(world["tenant_frozen"], 1 if world["tenant_frozen"] else 0)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT recipient_count FROM spine.impact_snapshots"):
                cur_self._rows = [(100,)]
                cur_self._idx = 0
                return
            return orig_execute(cur_self, sql, params)

        breach_dec = AggregateCapDecision(
            allowed=False, held_prior=False, cap=150, window_seconds=86400,
            prior_distinct=80, candidate_distinct=100, combined_distinct=180,
            in_flight_distinct=0, reason="rolling window 80 + 100 = 180 > 150",
        )
        allow_dec = AggregateCapDecision(
            allowed=True, held_prior=False, cap=150, window_seconds=86400,
            prior_distinct=0, candidate_distinct=100, combined_distinct=100,
            in_flight_distinct=0,
        )
        dc_now = BASE_NOW + timedelta(seconds=10)

        # (1) Path A: global freeze, tenant freeze, and notice expiry MUST NOT stamp sticky hold!
        for label, key in (
            ("global_freeze", "global_frozen"),
            ("tenant_freeze", "tenant_frozen"),
            ("notice_expired", "expired"),
        ):
            with self.subTest(path="A", reason=label):
                world.update({"global_frozen": False, "tenant_frozen": False, "expired": False})
                world[key] = True
                with mock.patch.object(_FakeCursor, "execute", dispatch_execute), \
                     mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(breach_dec, dc_now)), \
                     mock.patch.object(
                         dispatch_mod,
                         "_stamp_aggregate_cap_hold_on_epoch_stale",
                         wraps=dispatch_mod._stamp_aggregate_cap_hold_on_epoch_stale,
                     ) as spy_helper, \
                     mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp:
                    with self.assertRaises(dispatch_mod.EpochStale) as ctx:
                        dispatch_mod.claim_for_send(
                            self.conn,
                            tenant_id=T1,
                            outbox_id=outbox_id,
                            claimant="worker-a",
                            lease_seconds=60,
                            dual_control_request_id=valid_dc.request_id,
                            dual_control_now=dc_now,
                        )
                    self.assertNotIsInstance(ctx.exception, dispatch_mod.AggregateCapExceeded)
                    spy_helper.assert_not_called()
                    mock_stamp.assert_not_called()

        # (2) Path B: unlocked current_epoch allows, locked tx hits rolling breach -> need_dc_pin=True ->
        # freeze activates before _pin_dual_control retry -> MUST NOT stamp sticky hold!
        for label, key in (
            ("global_freeze", "global_frozen"),
            ("tenant_freeze", "tenant_frozen"),
            ("notice_expired", "expired"),
        ):
            with self.subTest(path="B", reason=label):
                world.update({"global_frozen": False, "tenant_frozen": False, "expired": False})
                phase = {"calls": 0}

                def path_b_agg(_cur, **kw):
                    phase["calls"] += 1
                    if phase["calls"] == 1:
                        return (allow_dec, dc_now)
                    # Freeze/expiry lands right as locked tx exits to re-pin DC!
                    world[key] = True
                    return (breach_dec, dc_now)

                with mock.patch.object(_FakeCursor, "execute", dispatch_execute), \
                     mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", side_effect=path_b_agg), \
                     mock.patch.object(
                         dispatch_mod,
                         "_stamp_aggregate_cap_hold_on_epoch_stale",
                         wraps=dispatch_mod._stamp_aggregate_cap_hold_on_epoch_stale,
                     ) as spy_helper, \
                     mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp:
                    with self.assertRaises(dispatch_mod.EpochStale) as ctx:
                        dispatch_mod.claim_for_send(
                            self.conn,
                            tenant_id=T1,
                            outbox_id=outbox_id,
                            claimant="worker-b",
                            lease_seconds=60,
                            dual_control_request_id=valid_dc.request_id,
                            dual_control_now=dc_now,
                        )
                    self.assertNotIsInstance(ctx.exception, dispatch_mod.AggregateCapExceeded)
                    spy_helper.assert_not_called()
                    mock_stamp.assert_not_called()

        # (3) Positive control: genuine DC refusal (_DualControlEpochStale) STILL calls helper & stamps once!
        world.update({"global_frozen": False, "tenant_frozen": False, "expired": False})
        with mock.patch.object(_FakeCursor, "execute", dispatch_execute), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(breach_dec, dc_now)), \
             mock.patch.object(
                 dispatch_mod,
                 "_stamp_aggregate_cap_hold_on_epoch_stale",
                 wraps=dispatch_mod._stamp_aggregate_cap_hold_on_epoch_stale,
             ) as spy_helper, \
             mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp:
            with self.assertRaises(dispatch_mod.EpochStale) as ctx:
                dispatch_mod.claim_for_send(
                    self.conn,
                    tenant_id=T1,
                    outbox_id=outbox_id,
                    claimant="worker-c",
                    lease_seconds=60,
                    dual_control_request_id=bogus_dc_id,
                    dual_control_now=dc_now,
                )
            self.assertIsInstance(ctx.exception, dispatch_mod._DualControlEpochStale)
            spy_helper.assert_called_once()
            mock_stamp.assert_called_once()

        # (4) Direct race guard inside _stamp_aggregate_cap_hold_on_epoch_stale:
        #     even if freeze/expiry lands right before helper acquires lock, ZERO stamps!
        for label, key in (
            ("global_freeze", "global_frozen"),
            ("tenant_freeze", "tenant_frozen"),
            ("notice_expired", "expired"),
        ):
            with self.subTest(direct_helper_race=label):
                world.update({"global_frozen": False, "tenant_frozen": False, "expired": False})
                world[key] = True
                with mock.patch.object(_FakeCursor, "execute", dispatch_execute), \
                     mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(breach_dec, dc_now)), \
                     mock.patch.object(dispatch_mod, "stamp_aggregate_cap_hold") as mock_stamp:
                    dispatch_mod._stamp_aggregate_cap_hold_on_epoch_stale(
                        self.conn,
                        tenant_id=T1,
                        notice_id=NOTICE_1,
                        outbox_id=outbox_id,
                        window_clock=None,
                        fictional_only=False,
                    )
                    mock_stamp.assert_not_called()



if __name__ == "__main__":
    unittest.main()
