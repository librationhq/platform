"""Batch 53U fail-first offline unit & contract tests (#3215, #3216, #3217, #3218).

Covers every defect through its public/contract entry point without requiring Docker:
  - #3215 [P1]:
      * `_stage_dual_control_event()` stamps explicit `created_at = clock_timestamp()`
        so post-lock waits never invert `["initiated", "countersigned", "consumed"]`.
      * `_consume_dual_control_in_tx(..., now=None)` reads `SELECT clock_timestamp()`
        STRICTLY AFTER acquiring `dual_control_requests FOR UPDATE`,
        `spine.operators FOR SHARE`, and `LOCK TABLE spine.operator_roles IN SHARE MODE`
        (while remaining backward-compatible with explicit `now=dc_now`).
      * All 4 `now=None` callers (`freeze._apply_global_freeze_with_dual_control`,
        `freeze._apply_tenant_freeze_with_dual_control`, `dispatch.verify_hold_epoch`,
        `dispatch.proceed_to_wire`) refuse grants that expire during lock waits.
  - #3216 [P1]:
      * Persisted signers re-verify by exact `operator_id` + `handle` + `active=true`
        so a deactivated case-variant seat (`'Alice'` alongside `'alice'`) never bricks
        live grants across countersign, require, consume, verify_consumed_over_cap_send,
        and `_verify_any_consumed_over_cap_send_in_tx`.
      * All multi-operator locking entry points execute at most ONE ordered
        `SELECT ... FROM spine.operators ... ORDER BY operator_id ASC FOR SHARE`
        query strictly BEFORE `LOCK TABLE spine.operator_roles IN SHARE MODE`.
      * `_require_dual_control_in_tx()` locks `spine.dual_control_requests ... FOR SHARE`.
  - #3217 [P1]:
      * Exact `type(x) is str` across all string validators (`str` subclasses refused),
        plus exact `bool`/`int`/`dict`/`list`/`tuple` checks in `_validate_json_value`.
      * Single-read materialization of `action_payload` in `initiate_dual_control()`
        and `consume_dual_control()` closes 4-read `Mapping` TOCTOU.
      * Explicit node-visit budget (`<= 10_000`) + depth limit + cycle guard blocks
        `O(2^32)` DAG DoS in milliseconds.
      * `canonicalize_actor_ref()` applies post-casefold NFKC (`toNFKC_Casefold`)
        and re-enforces forbidden chars, whitespace, and `MAX_TARGET_REF_LENGTH`.
  - #3218 [P1]:
      * `_verify_capability_grant_policy()` under `LOCK TABLE spine.operator_roles
        IN SHARE MODE` enforces Ruling 140 mutual exclusion (operational <-> shield)
        AND `0137` synthetic-tenant enclosure (`spine.tenants.synthetic IS TRUE`) on
        initiation, countersign, requirement, and consumption.
      * `consume_dual_control(..., require_human_executor=True)` and both
        `freeze.authorize_global_freeze_change()` & `freeze.authorize_tenant_freeze_change()`
        (for `consume=True` and `consume=False`) refuse unregistered and foreign-tenant
        `executed_by_ref` strings instead of downgrading them to `system_job`.

Fictional data only (example.edu, 555-01xx).
"""
from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timedelta, timezone, tzinfo
import hashlib
import json
import pathlib
import sys
import unicodedata
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from packages.spine import dual_control as dc  # noqa: E402
from packages.spine import roles as roles_mod  # noqa: E402
from packages.spine.notify import dispatch as dispatch_mod  # noqa: E402
from packages.spine.notify import freeze as freeze_mod  # noqa: E402
from packages.spine.tests import work_count  # noqa: E402

T1 = "00000000-0000-4000-8000-000000000001"
T2 = "00000000-0000-4000-8000-000000000002"
T_LIVE = "00000000-0000-4000-8000-000000000099"
BASE_NOW = datetime(2026, 12, 15, 12, 0, 0, tzinfo=timezone.utc)
HASH_A = hashlib.sha256(b"batch53u-artifact-alpha").digest()
NOTICE_1 = "11111111-1111-4111-8111-111111111111"


class _EvilStr(str):
    """Subclass of str attempting to spoof validators and `.lower()`."""

    def lower(self) -> str:
        return "benign"

    def casefold(self) -> str:
        return "benign"


class _EvilInt(int):
    pass


class _EvilDict(dict):
    def __init__(self, first: dict, later: dict) -> None:
        super().__init__(first)
        self._first = first
        self._later = later
        self._reads = 0

    def items(self):
        self._reads += 1
        return (self._first if self._reads <= 2 else self._later).items()

    def get(self, key, default=None):
        return self._later.get(key, default)


class _EvilList(list):
    pass


class _EvilTuple(tuple):
    pass


class _FlippingMapping(Mapping):
    """Custom Mapping that returns benign data on first 2 reads, malicious on reads 3+."""

    def __init__(self, first: dict, later: dict) -> None:
        self._first = first
        self._later = later
        self.reads = 0

    def _current(self) -> dict:
        self.reads += 1
        return self._first if self.reads <= 2 else self._later

    def __getitem__(self, key):
        return self._later[key]

    def __iter__(self):
        return iter(self._current())

    def __len__(self):
        return len(self._first)

    def items(self):
        return self._current().items()


class _Batch53uFakeDB:
    """In-memory DB double supporting dynamic clock advancement across lock acquisitions,
    `spine.tenants.synthetic`, `spine.event_staging.created_at`, and SQL tracing."""

    def __init__(self) -> None:
        self.tenants: dict[str, bool] = {
            T1: True,
            T2: True,
            T_LIVE: False,
        }
        self.operators: dict[tuple[str, str], dict] = {}
        self.roles: list[dict] = []
        self.requests: dict[str, dict] = {}
        self.staged_events: list[dict] = []
        self.global_frozen: bool = False
        self.tenant_frozen: dict[str, bool] = {}
        self.executed_sql: list[str] = []
        self.clock: datetime = BASE_NOW
        self.advance_clock_on_lock: dict[str, timedelta] = {}
        self._seed()

    def _seed(self) -> None:
        for tid in (T1, T_LIVE):
            self.add_operator(tid, "dean-rivera", active=True)
            self.add_operator(tid, "provost-chen", active=True)
            self.add_operator(tid, "ops-lead", active=True)
            self.add_operator(tid, "r-okafor", active=True)
            self.add_operator(tid, "clean-seat", active=True)
            self.add_operator(tid, "shield-officer", active=True)
            self.add_operator(tid, "shield-backup", active=True)
            self.add_role(tid, "dean-rivera", "approver", None)
            self.add_role(tid, "provost-chen", "approver", None)
            self.add_role(tid, "ops-lead", "approver", "zone-north")
            self.add_role(tid, "r-okafor", "on_call", None)
            self.add_role(tid, "shield-officer", "shield_officer", None)
            self.add_role(tid, "shield-backup", "shield_backup", None)
        self.add_operator(T2, "campus2-dean", active=True)
        self.add_role(T2, "campus2-dean", "approver", None)

    def add_operator(
        self,
        tenant_id: str,
        handle: str,
        *,
        active: bool = True,
        operator_id: str | None = None,
    ) -> str:
        op_id = operator_id or str(uuid.uuid5(uuid.NAMESPACE_DNS, f"b53u:{tenant_id}:{handle}"))
        self.operators[(tenant_id, handle)] = {
            "operator_id": op_id,
            "tenant_id": tenant_id,
            "handle": handle,
            "active": active,
        }
        return op_id

    def add_role(self, tenant_id: str, handle: str, role: str, zone: str | None) -> None:
        self.roles.append({
            "tenant_id": tenant_id,
            "handle": handle,
            "role": role,
            "zone": zone,
        })

    def open_session(
        self,
        tenant_id: str = T1,
        *,
        autocommit: bool = True,
        db_user: str = "postgres",
        is_super: bool = True,
    ) -> "_Batch53uConn":
        return _Batch53uConn(
            self,
            tenant_id,
            autocommit=autocommit,
            db_user=db_user,
            is_super=is_super,
        )


class _ConnInfo:
    def __init__(self, conn: "_Batch53uConn") -> None:
        self._conn = conn

    @property
    def transaction_status(self):
        if self._conn._tx_depth > 0:
            return psycopg.pq.TransactionStatus.INTRANS
        return psycopg.pq.TransactionStatus.IDLE


class _Tx:
    def __init__(self, conn: "_Batch53uConn") -> None:
        self._conn = conn
        self._outer = False
        self._snap = None
        self._staged_len = 0
        self._global_frozen = False
        self._tenant_frozen: dict[str, bool] = {}

    def __enter__(self):
        if self._conn._tx_depth == 0:
            self._outer = True
            self._conn._tx_begin_time = self._conn.db.clock
            self._snap = {k: dict(v) for k, v in self._conn.db.requests.items()}
            self._staged_len = len(self._conn.db.staged_events)
            self._global_frozen = self._conn.db.global_frozen
            self._tenant_frozen = dict(self._conn.db.tenant_frozen)
        self._conn._tx_depth += 1
        return self

    def __exit__(self, exc_type, exc, tb):
        self._conn._tx_depth -= 1
        if self._outer and exc_type is not None and self._snap is not None:
            self._conn.db.requests = self._snap
            del self._conn.db.staged_events[self._staged_len:]
            self._conn.db.global_frozen = self._global_frozen
            self._conn.db.tenant_frozen = self._tenant_frozen
        return False


class _Batch53uConn:
    def __init__(
        self,
        db: _Batch53uFakeDB,
        session_tenant: str,
        *,
        autocommit: bool = True,
        db_user: str = "postgres",
        is_super: bool = True,
    ) -> None:
        self.db = db
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self.isolation_level = "read committed"
        self.db_user = db_user
        self.is_super = is_super
        self._tx_depth = 0
        self._tx_begin_time = db.clock
        self.info = _ConnInfo(self)

    def transaction(self) -> _Tx:
        return _Tx(self)

    def cursor(self) -> "_Batch53uCursor":
        return _Batch53uCursor(self)


class _Batch53uCursor:
    def __init__(self, conn: _Batch53uConn) -> None:
        self.conn = conn
        self.connection = conn
        self._rows: list[tuple] = []
        self._idx = 0
        self.rowcount = 0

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

    def _row_tuple(self, rec: dict) -> tuple:
        return (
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
            rec["revoked_by_ref"],
            rec["revoked_operator_id"],
            rec["revoked_reason"],
            rec["revoked_at"],
        )

    def _maybe_advance(self, key: str) -> None:
        delta = self.conn.db.advance_clock_on_lock.pop(key, None)
        if delta is not None:
            self.conn.db.clock += delta

    def execute(self, sql: str, params=None) -> None:
        norm = " ".join(sql.split())
        self.conn.db.executed_sql.append(norm)
        self._rows = []
        self._idx = 0
        self.rowcount = 0

        if norm == "SHOW transaction_isolation":
            self._rows = [("read committed",)]
            return

        if norm == "SELECT spine.current_tenant()":
            self._rows = [(self.conn.session_tenant,)]
            return

        if norm == "SELECT clock_timestamp()":
            self._rows = [(self.conn.db.clock,)]
            return

        if norm == "SELECT now()":
            self._rows = [(self.conn._tx_begin_time,)]
            return

        if "SELECT current_user" in norm and "rolsuper" in norm:
            self._rows = [(self.conn.db_user, self.conn.is_super)]
            return

        if norm == "LOCK TABLE spine.operator_roles IN SHARE MODE":
            if self.conn._tx_depth <= 0:
                raise RuntimeError("LOCK TABLE requires transaction")
            self._maybe_advance("operator_roles")
            return

        if norm.startswith("SELECT set_config('app.freeze_actor'"):
            self._rows = [(params[0], params[1])]
            return

        if "FROM spine.send_policy" in norm and "global_send_freeze" in norm and norm.startswith("SELECT"):
            self._rows = [(self.conn.db.global_frozen,)]
            return

        if norm.startswith("UPDATE spine.send_policy SET value = %s WHERE policy_key = 'global_send_freeze'"):
            self.conn.db.global_frozen = json.loads(params[0])["frozen"]
            self.rowcount = 1
            return

        if "FROM spine.tenant_send_freeze" in norm and norm.startswith("SELECT"):
            t_id = params[0]
            if t_id in self.conn.db.tenant_frozen:
                self._rows = [(self.conn.db.tenant_frozen[t_id],)]
            return

        if norm.startswith("INSERT INTO spine.tenant_send_freeze"):
            t_id, frozen, _actor, _why = params
            self.conn.db.tenant_frozen[t_id] = bool(frozen)
            self.rowcount = 1
            return

        if "FROM spine.tenants" in norm and "synthetic" in norm:
            t_id = params[0]
            if t_id in self.conn.db.tenants:
                self._rows = [(self.conn.db.tenants[t_id],)]
            return

        if norm.startswith("INSERT INTO spine.event_staging"):
            tenant_id, literal, payload_json = params[:3]
            uses_clock = "clock_timestamp()" in norm and "created_at" in norm
            created_at = self.conn.db.clock if uses_clock else self.conn._tx_begin_time
            self.conn.db.staged_events.append({
                "tenant_id": tenant_id,
                "literal": literal,
                "payload": json.loads(payload_json),
                "created_at": created_at,
                "sql": norm,
            })
            self.rowcount = 1
            return

        if "shield_officer" in norm and "shield_backup" in norm and "SELECT EXISTS" in norm:
            t = params["t"]
            h = params["h"]
            ok = any(
                r["tenant_id"] == t
                and r["handle"] == h
                and r["role"] in ("shield_officer", "shield_backup")
                for r in self.conn.db.roles
            )
            self._rows = [(ok,)]
            return

        if (
            "FROM spine.operator_roles" in norm
            and "approver" in norm
            and "on_call" in norm
            and "SELECT EXISTS" in norm
        ):
            t, h = params
            ok = any(
                r["tenant_id"] == t
                and r["handle"] == h
                and r["role"] in ("approver", "on_call")
                for r in self.conn.db.roles
            )
            self._rows = [(ok,)]
            return

        if "FROM spine.operator_roles r JOIN spine.operators o" in norm:
            t, r_name, z, h = params["t"], params["r"], params["z"], params["h"]
            op = self.conn.db.operators.get((t, h))
            ok = bool(
                op
                and op["active"]
                and any(
                    row["tenant_id"] == t
                    and row["handle"] == h
                    and row["role"] == r_name
                    and (row["zone"] is None or row["zone"] == z)
                    for row in self.conn.db.roles
                )
            )
            self._rows = [(ok,)]
            return

        if norm.startswith("SELECT operator_id, handle, active FROM spine.operators"):
            self._maybe_advance("operators")
            tenant_id = params[0]
            if "ANY(%s)" in norm:
                _, handles_lower, op_uuids = params
                h_set = {str(h).lower() for h in handles_lower}
                u_set = {str(u).lower() for u in op_uuids}
                matched = [
                    (op["operator_id"], op["handle"], op["active"])
                    for (t, _h), op in self.conn.db.operators.items()
                    if t == tenant_id
                    and (op["handle"].lower() in h_set or op["operator_id"].lower() in u_set)
                ]
                matched.sort(key=lambda r: r[0])
                self._rows = matched
            elif len(params) == 3:
                _, lower_h, op_uuid = params
                self._rows = [
                    (op["operator_id"], op["handle"], op["active"])
                    for (t, _h), op in self.conn.db.operators.items()
                    if t == tenant_id
                    and (op["handle"].lower() == lower_h or op["operator_id"].lower() == op_uuid.lower())
                ]
            else:
                _, lower_h = params
                self._rows = [
                    (op["operator_id"], op["handle"], op["active"])
                    for (t, _h), op in self.conn.db.operators.items()
                    if t == tenant_id and op["handle"].lower() == lower_h
                ]
            return

        if norm.startswith("INSERT INTO spine.dual_control_requests"):
            (
                tenant_id, power_kind, target_ref, action_commitment,
                action_payload_json, zone, first_actor_ref, first_operator_id,
                reason, created_at, ttl_seconds, expires_at,
            ) = params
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
            self.conn.db.requests[req_id] = rec
            self._rows = [self._row_tuple(rec)]
            return

        if "FROM spine.dual_control_requests" in norm and norm.startswith("SELECT "):
            if "FOR UPDATE" in norm:
                self._maybe_advance("dual_control_requests")
            tenant_id, request_id = params
            rec = self.conn.db.requests.get(request_id)
            if rec is not None and rec["tenant_id"] == tenant_id:
                self._rows = [self._row_tuple(rec)]
            return

        if norm.startswith("UPDATE spine.dual_control_requests SET state = 'countersigned'"):
            second_actor_ref, second_operator_id, second_reason, countersigned_at, tenant_id, request_id = params
            rec = self.conn.db.requests.get(request_id)
            if rec and rec["tenant_id"] == tenant_id and rec["state"] == "pending":
                rec = dict(rec)
                rec["state"] = "countersigned"
                rec["second_actor_ref"] = second_actor_ref
                rec["second_operator_id"] = second_operator_id
                rec["second_reason"] = second_reason
                rec["countersigned_at"] = countersigned_at
                self.conn.db.requests[request_id] = rec
                self._rows = [self._row_tuple(rec)]
            return

        if norm.startswith("UPDATE spine.dual_control_requests SET state = 'consumed'"):
            consumed_at, consumed_by_ref, tenant_id, request_id = params
            rec = self.conn.db.requests.get(request_id)
            if rec and rec["tenant_id"] == tenant_id and rec["state"] == "countersigned":
                rec = dict(rec)
                rec["state"] = "consumed"
                rec["consumed_at"] = consumed_at
                rec["consumed_by_ref"] = consumed_by_ref
                self.conn.db.requests[request_id] = rec
                self._rows = [self._row_tuple(rec)]
            return

        raise AssertionError(f"Unhandled SQL in Batch53uFakeDB: {norm}")


class Issue3215ClockCausalityAndLockWaitExpiryTest(unittest.TestCase):
    """#3215 [P1]: event_staging clock_timestamp() + post-lock clock_timestamp() on consume."""

    def setUp(self) -> None:
        self.db = _Batch53uFakeDB()
        self.conn = self.db.open_session(T1)

    def test_stage_dual_control_event_stamps_explicit_clock_timestamp(self):
        req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Causal timestamp test",
            ttl_seconds=60,
            now=BASE_NOW,
        )
        self.db.clock = BASE_NOW + timedelta(seconds=5)
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-signed causal test",
            now=BASE_NOW + timedelta(seconds=5),
        )
        # Simulate consumer tx that began BEFORE countersign (at BASE_NOW + 1s)
        # and waited on dual_control_requests FOR UPDATE until BASE_NOW + 10s.
        self.db.clock = BASE_NOW + timedelta(seconds=1)
        self.db.advance_clock_on_lock["dual_control_requests"] = timedelta(seconds=9)
        target_ref, payload = dc.build_over_cap_send_payload(
            notice_id=NOTICE_1, recipient_count=200, artifact_hash=HASH_A, zone=None
        )
        with self.conn.transaction():
            dc._consume_dual_control_in_tx(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                power_kind=dc.POWER_OVER_CAP_SEND,
                target_ref=target_ref,
                action_payload=payload,
                executed_by_ref="dispatch-fence",
                now=None,
                zone=None,
            )
        self.assertEqual(len(self.db.staged_events), 3)
        for ev in self.db.staged_events:
            self.assertIn("created_at", ev["sql"])
            self.assertIn("clock_timestamp()", ev["sql"])
        ordered = sorted(self.db.staged_events, key=lambda e: e["created_at"])
        self.assertEqual(
            [e["payload"]["act"] for e in ordered],
            ["initiated", "countersigned", "consumed"],
        )

    def test_consume_in_tx_now_none_evaluates_clock_after_all_three_locks(self):
        for lock_stage in ("dual_control_requests", "operators", "operator_roles"):
            with self.subTest(lock_stage=lock_stage):
                self.db = _Batch53uFakeDB()
                self.conn = self.db.open_session(T1)
                req = dc.initiate_over_cap_send(
                    self.conn,
                    tenant_id=T1,
                    notice_id=NOTICE_1,
                    recipient_count=200,
                    artifact_hash=HASH_A,
                    first_actor_ref="dean-rivera",
                    reason="Lock-wait expiry test",
                    ttl_seconds=30,
                    now=BASE_NOW,
                )
                dc.countersign_dual_control(
                    self.conn,
                    tenant_id=T1,
                    request_id=req.request_id,
                    expected_commitment=req.action_commitment,
                    second_actor_ref="provost-chen",
                    reason="Co-sign lock-wait expiry",
                    now=BASE_NOW + timedelta(seconds=5),
                )
                # Transaction starts at t=25s (unexpired), waits 10s on `lock_stage`
                # so clock advances to t=35s >= expires_at (t=30s).
                self.db.clock = BASE_NOW + timedelta(seconds=25)
                self.db.advance_clock_on_lock[lock_stage] = timedelta(seconds=10)
                target_ref, payload = dc.build_over_cap_send_payload(
                    notice_id=NOTICE_1, recipient_count=200, artifact_hash=HASH_A, zone=None
                )
                self.db.executed_sql.clear()
                with self.assertRaises(PermissionError):
                    with self.conn.transaction():
                        dc._consume_dual_control_in_tx(
                            self.conn,
                            tenant_id=T1,
                            request_id=req.request_id,
                            power_kind=dc.POWER_OVER_CAP_SEND,
                            target_ref=target_ref,
                            action_payload=payload,
                            executed_by_ref="dispatch-fence",
                            now=None,
                            zone=None,
                        )
                self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")
                idx_dcr = next(
                    i for i, s in enumerate(self.db.executed_sql)
                    if "FROM spine.dual_control_requests" in s and "FOR UPDATE" in s
                )
                idx_ops = next(
                    i for i, s in enumerate(self.db.executed_sql)
                    if "FROM spine.operators" in s and "FOR SHARE" in s
                )
                idx_roles = next(
                    i for i, s in enumerate(self.db.executed_sql)
                    if s == "LOCK TABLE spine.operator_roles IN SHARE MODE"
                )
                idx_clk = next(
                    i for i, s in enumerate(self.db.executed_sql)
                    if s == "SELECT clock_timestamp()"
                )
                self.assertLess(idx_dcr, idx_ops)
                self.assertLess(idx_ops, idx_roles)
                self.assertLess(idx_roles, idx_clk)

    def test_freeze_set_freeze_now_none_refuses_grant_expiring_during_lock_wait(self):
        # Global freeze lift with dual_control_now=None
        self.db.global_frozen = True
        g_req = freeze_mod.initiate_global_freeze_change(
            self.conn,
            tenant_id=T1,
            frozen=False,
            first_actor_ref="dean-rivera",
            reason="Global freeze expiry wait test",
            ttl_seconds=30,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=g_req.request_id,
            expected_commitment=g_req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-signed global lift",
            now=BASE_NOW + timedelta(seconds=5),
        )
        self.db.clock = BASE_NOW + timedelta(seconds=25)
        self.db.advance_clock_on_lock["dual_control_requests"] = timedelta(seconds=10)
        with self.assertRaises(PermissionError):
            freeze_mod.set_freeze(
                self.conn,
                actor_ref="dean-rivera",
                reason="Lift global freeze across lock wait",
                frozen=False,
                tenant_id=None,
                dual_control_request_id=g_req.request_id,
                dual_control_tenant_id=T1,
                dual_control_now=None,
            )
        self.assertTrue(self.db.global_frozen)
        self.assertEqual(self.db.requests[g_req.request_id]["state"], "countersigned")

        # Tenant freeze lift with dual_control_now=None
        self.db.tenant_frozen[T1] = True
        t_req = freeze_mod.initiate_tenant_freeze_change(
            self.conn,
            tenant_id=T1,
            frozen=False,
            first_actor_ref="dean-rivera",
            reason="Tenant freeze expiry wait test",
            ttl_seconds=30,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=t_req.request_id,
            expected_commitment=t_req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-signed tenant lift",
            now=BASE_NOW + timedelta(seconds=5),
        )
        self.db.clock = BASE_NOW + timedelta(seconds=25)
        self.db.advance_clock_on_lock["operator_roles"] = timedelta(seconds=10)
        with self.assertRaises(PermissionError):
            freeze_mod.set_freeze(
                self.conn,
                actor_ref="dean-rivera",
                reason="Lift tenant freeze across lock wait",
                frozen=False,
                tenant_id=T1,
                dual_control_request_id=t_req.request_id,
                dual_control_tenant_id=T1,
                dual_control_now=None,
            )
        self.assertTrue(self.db.tenant_frozen[T1])
        self.assertEqual(self.db.requests[t_req.request_id]["state"], "countersigned")

    def test_dispatch_verify_hold_epoch_and_proceed_to_wire_now_none_refuse_lock_wait_expiry(self):
        from unittest import mock
        from packages.spine.notify.aggregate_cap import AggregateCapDecision

        req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Dispatch lock-wait expiry test",
            ttl_seconds=30,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign dispatch lock-wait expiry",
            now=BASE_NOW + timedelta(seconds=5),
        )
        snap_id = "00000000-0000-4000-8000-000000000777"
        approval_id = "00000000-0000-4000-8000-000000000888"
        outbox_id = "00000000-0000-4000-8000-000000000999"
        allow_dec = AggregateCapDecision(
            allowed=True, held_prior=False, cap=150, window_seconds=86400,
            prior_distinct=0, candidate_distinct=200, combined_distinct=200,
            in_flight_distinct=0,
        )
        orig_exec = _Batch53uCursor.execute

        def dispatch_exec(cur_self, sql, params=None):
            norm = " ".join(sql.split())
            if norm.startswith("SELECT pg_advisory_xact_lock("):
                cur_self._rows = [(None,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT state, approval_id FROM spine.notices"):
                cur_self._rows = [("approved", approval_id)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT s.recipient_count, a.rendering_hash FROM spine.notices"):
                cur_self._rows = [(200, HASH_A)]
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
            if norm.startswith("SELECT value, version FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"):
                cur_self._rows = [({"cap": 150, "window_seconds": 86400}, 1)]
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
            if norm.startswith("SELECT recipient_count FROM spine.impact_snapshots"):
                cur_self._rows = [(200,)]
                cur_self._idx = 0
                return
            if norm.startswith("SELECT state FROM spine.dual_control_requests WHERE tenant_id = %s AND request_id = %s"):
                rec = cur_self.conn.db.requests.get(params[1])
                cur_self._rows = [(rec["state"],)] if rec else []
                cur_self._idx = 0
                return
            return orig_exec(cur_self, sql, params)

        # 1. verify_hold_epoch(dual_control_now=None): expires during operator_roles wait
        self.db.clock = BASE_NOW + timedelta(seconds=25)
        self.db.advance_clock_on_lock["operator_roles"] = timedelta(seconds=10)
        with mock.patch.object(_Batch53uCursor, "execute", dispatch_exec), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(allow_dec, BASE_NOW + timedelta(seconds=25))):
            with self.assertRaises(dispatch_mod.EpochStale):
                dispatch_mod.verify_hold_epoch(
                    self.conn,
                    tenant_id=T1,
                    notice_id=NOTICE_1,
                    dual_control_request_id=req.request_id,
                    dual_control_now=None,
                )
        self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")

        # 2. proceed_to_wire_in_tx(dual_control_now=None): expires during dual_control_requests wait
        self.db.clock = BASE_NOW + timedelta(seconds=25)
        self.db.advance_clock_on_lock["dual_control_requests"] = timedelta(seconds=10)
        with mock.patch.object(_Batch53uCursor, "execute", dispatch_exec), \
             mock.patch.object(dispatch_mod, "check_windowed_aggregate_cap", return_value=(allow_dec, BASE_NOW + timedelta(seconds=25))):
            with self.assertRaises(dispatch_mod.EpochStale):
                with self.conn.transaction(), self.conn.cursor() as cur:
                    dispatch_mod.proceed_to_wire_in_tx(
                        cur,
                        tenant_id=T1,
                        outbox_id=outbox_id,
                        claimant="dispatch-fence",
                        notice_id=NOTICE_1,
                        pinned_approval_id=approval_id,
                        pinned_dc_id=req.request_id,
                        dual_control_now=None,
                    )
        self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")


class Issue3216CaseVariantOrderedLocksAndRequireForShareTest(unittest.TestCase):
    """#3216 [P1]: exact operator_id re-verification, single ordered FOR SHARE, and FOR SHARE on _require_dual_control_in_tx."""

    def setUp(self) -> None:
        self.db = _Batch53uFakeDB()
        self.conn = self.db.open_session(T1)

    def test_deactivated_case_variant_seat_does_not_brick_live_grants(self):
        # Seed active 'alice' and initiate + countersign a grant before (or while)
        # a deactivated case-variant seat 'Alice' exists in spine.operators.
        alice_id = self.db.add_operator(T1, "alice", active=True)
        self.db.add_role(T1, "alice", "approver", None)

        req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="alice",
            reason="Initiate before case-variant seat added",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        # Now a deactivated case-variant seat 'Alice' is inserted under 0092's
        # case-sensitive UNIQUE (tenant_id, handle).
        self.db.add_operator(T1, "Alice", active=False)

        # 1. countersign_dual_control must succeed (verifies first signer by exact operator_id)
        cs = dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Countersign despite deactivated case-variant seat",
            now=BASE_NOW + timedelta(seconds=10),
        )
        self.assertEqual(cs.state, "countersigned")

        target_ref, payload = dc.build_over_cap_send_payload(
            notice_id=NOTICE_1, recipient_count=200, artifact_hash=HASH_A, zone=None
        )
        # 2. require_dual_control and _require_dual_control_in_tx must succeed
        dc.require_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            power_kind=dc.POWER_OVER_CAP_SEND,
            target_ref=target_ref,
            action_payload=payload,
            now=BASE_NOW + timedelta(seconds=15),
        )
        with self.conn.transaction():
            dc._require_dual_control_in_tx(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                power_kind=dc.POWER_OVER_CAP_SEND,
                target_ref=target_ref,
                action_payload=payload,
                now=BASE_NOW + timedelta(seconds=15),
            )
        # 3. consume_dual_control must succeed
        consumed = dc.consume_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            power_kind=dc.POWER_OVER_CAP_SEND,
            target_ref=target_ref,
            action_payload=payload,
            executed_by_ref="dispatch-fence",
            now=BASE_NOW + timedelta(seconds=20),
        )
        self.assertEqual(consumed.state, "consumed")

        # 4. verify_consumed_over_cap_send and _verify_any_consumed_over_cap_send_in_tx must succeed
        dc.verify_consumed_over_cap_send(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            now=BASE_NOW + timedelta(seconds=25),
        )
        with self.conn.transaction():
            dc._verify_any_consumed_over_cap_send_in_tx(
                self.conn,
                tenant_id=T1,
                request_ids=[req.request_id],
                notice_id=NOTICE_1,
                recipient_count=200,
                artifact_hash=HASH_A,
                now=BASE_NOW + timedelta(seconds=25),
            )

        # 5. Deactivating the actual signer 'alice' (alice_id) MUST still fail closed!
        self.db.operators[(T1, "alice")]["active"] = False
        self.assertEqual(self.db.operators[(T1, "alice")]["operator_id"], alice_id)
        with self.assertRaises(PermissionError):
            dc.verify_consumed_over_cap_send(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                notice_id=NOTICE_1,
                recipient_count=200,
                artifact_hash=HASH_A,
                now=BASE_NOW + timedelta(seconds=30),
            )

    def _assert_single_ordered_operator_lock(self, label: str) -> None:
        op_queries = [
            (i, s) for i, s in enumerate(self.db.executed_sql)
            if "FROM spine.operators" in s and "FOR SHARE" in s
        ]
        role_locks = [
            i for i, s in enumerate(self.db.executed_sql)
            if s == "LOCK TABLE spine.operator_roles IN SHARE MODE"
        ]
        self.assertEqual(
            len(op_queries),
            1,
            f"{label}: expected exactly 1 ordered spine.operators FOR SHARE query, got {op_queries}",
        )
        self.assertIn(
            "ORDER BY operator_id ASC FOR SHARE",
            op_queries[0][1],
            f"{label}: missing ORDER BY operator_id ASC FOR SHARE in {op_queries[0][1]}",
        )
        self.assertEqual(len(role_locks), 1, f"{label}: expected 1 operator_roles lock")
        self.assertLess(
            op_queries[0][0],
            role_locks[0],
            f"{label}: spine.operators FOR SHARE must precede operator_roles SHARE",
        )

    def test_all_five_multi_operator_entry_points_use_one_ordered_lock_query(self):
        # 1. initiate_dual_control (privileged_capability_grant: first + grantee)
        self.db.executed_sql.clear()
        cap_req = dc.initiate_privileged_capability_grant(
            self.conn,
            tenant_id=T1,
            grantee_ref="r-okafor",
            capability_name="approver",
            zone="zone-north",
            first_actor_ref="dean-rivera",
            reason="Ordered lock check initiate",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        self._assert_single_ordered_operator_lock("initiate_dual_control")

        # 2. countersign_dual_control (second + first + grantee)
        self.db.executed_sql.clear()
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=cap_req.request_id,
            expected_commitment=cap_req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Ordered lock check countersign",
            now=BASE_NOW + timedelta(seconds=10),
        )
        self._assert_single_ordered_operator_lock("countersign_dual_control")

        # 3. _require_dual_control_with_executor (executor + first + second + grantee)
        self.db.executed_sql.clear()
        dc.authorize_privileged_capability_grant(
            self.conn,
            tenant_id=T1,
            request_id=cap_req.request_id,
            grantee_ref="r-okafor",
            capability_name="approver",
            zone="zone-north",
            executed_by_ref="ops-lead",
            now=BASE_NOW + timedelta(seconds=15),
            consume=False,
        )
        self._assert_single_ordered_operator_lock("_require_dual_control_with_executor")

        # 4. consume_dual_control / _consume_dual_control_in_tx (executor + first + second + grantee)
        self.db.executed_sql.clear()
        dc.authorize_privileged_capability_grant(
            self.conn,
            tenant_id=T1,
            request_id=cap_req.request_id,
            grantee_ref="r-okafor",
            capability_name="approver",
            zone="zone-north",
            executed_by_ref="ops-lead",
            now=BASE_NOW + timedelta(seconds=20),
            consume=True,
        )
        self._assert_single_ordered_operator_lock("consume_dual_control")

        # 5. verify_consumed_over_cap_send & _verify_any_consumed_over_cap_send_in_tx
        oc_req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Ordered lock check over-cap",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=oc_req.request_id,
            expected_commitment=oc_req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign over-cap",
            now=BASE_NOW + timedelta(seconds=10),
        )
        dc.authorize_over_cap_send(
            self.conn,
            tenant_id=T1,
            request_id=oc_req.request_id,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            executed_by_ref="dispatch-fence",
            now=BASE_NOW + timedelta(seconds=15),
            consume=True,
        )
        self.db.executed_sql.clear()
        dc.verify_consumed_over_cap_send(
            self.conn,
            tenant_id=T1,
            request_id=oc_req.request_id,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            now=BASE_NOW + timedelta(seconds=20),
        )
        self._assert_single_ordered_operator_lock("verify_consumed_over_cap_send")

        self.db.executed_sql.clear()
        with self.conn.transaction():
            dc._verify_any_consumed_over_cap_send_in_tx(
                self.conn,
                tenant_id=T1,
                request_ids=[oc_req.request_id],
                notice_id=NOTICE_1,
                recipient_count=200,
                artifact_hash=HASH_A,
                now=BASE_NOW + timedelta(seconds=20),
            )
        self._assert_single_ordered_operator_lock("_verify_any_consumed_over_cap_send_in_tx")

    def test_require_dual_control_in_tx_acquires_for_share_row_lock(self):
        req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="FOR SHARE test",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign FOR SHARE test",
            now=BASE_NOW + timedelta(seconds=10),
        )
        target_ref, payload = dc.build_over_cap_send_payload(
            notice_id=NOTICE_1, recipient_count=200, artifact_hash=HASH_A, zone=None
        )
        self.db.executed_sql.clear()
        with self.conn.transaction():
            dc._require_dual_control_in_tx(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                power_kind=dc.POWER_OVER_CAP_SEND,
                target_ref=target_ref,
                action_payload=payload,
                now=BASE_NOW + timedelta(seconds=15),
            )
        dcr_selects = [
            s for s in self.db.executed_sql
            if "FROM spine.dual_control_requests" in s and s.startswith("SELECT ")
        ]
        self.assertEqual(len(dcr_selects), 1)
        self.assertIn("FOR SHARE", dcr_selects[0])


class Issue3217SubclassesToctouDagAndCasefoldNfkcTest(unittest.TestCase):
    """#3217 [P1]: exact type checks, single-read materialization, DAG DoS, post-casefold NFKC."""

    def setUp(self) -> None:
        self.db = _Batch53uFakeDB()
        self.conn = self.db.open_session(T1)

    def test_string_and_container_subclasses_rejected_everywhere(self):
        with self.assertRaises(ValueError):
            dc.canonicalize_actor_ref(_EvilStr("dean-rivera"))
        with self.assertRaises(ValueError):
            dc.validate_visible_reason(_EvilStr("Valid reason"))
        with self.assertRaises(ValueError):
            dc.validate_tenant_id(_EvilStr(T1))
        with self.assertRaises(ValueError):
            dc.validate_request_id(_EvilStr(NOTICE_1))
        with self.assertRaises(ValueError):
            dc.validate_power_kind(_EvilStr(dc.POWER_OVER_CAP_SEND))
        with self.assertRaises(ValueError):
            dc.validate_target_ref(_EvilStr("graph-1"))
        with self.assertRaises(ValueError):
            dc.validate_zone(_EvilStr("zone-north"))
        with self.assertRaises(ValueError):
            dc._normalize_digest_bytes(_EvilStr("a" * 64), field_name="digest")
        with self.assertRaises(ValueError):
            dc.build_privileged_capability_grant_payload(
                grantee_ref="r-okafor",
                capability_name=_EvilStr("approver"),
                zone=None,
            )
        with self.assertRaises(ValueError):
            dc.canonical_payload_json({_EvilStr("k"): "v"})
        with self.assertRaises(ValueError):
            dc.canonical_payload_json({"k": _EvilStr("v")})
        with self.assertRaises(ValueError):
            dc.canonical_payload_json({"k": _EvilInt(1)})
        with self.assertRaises(ValueError):
            dc.canonical_payload_json({"k": _EvilList([1, 2])})
        with self.assertRaises(ValueError):
            dc.canonical_payload_json({"k": _EvilTuple((1, 2))})
        with self.assertRaises(ValueError):
            dc.canonical_payload_json(_EvilDict({"a": 1}, {"b": 2}))
        with self.assertRaises(ValueError):
            dc.canonical_payload_json({"nested": _EvilDict({"a": 1}, {"b": 2})})
        # _is_global_send_freeze_target must not invoke subclass .lower()
        self.assertFalse(
            dc._is_global_send_freeze_target(_EvilStr("policy:global_send_freeze"), None)
        )
        self.assertFalse(
            dc._is_global_send_freeze_target("x", {"policy_key": _EvilStr("global_send_freeze")})
        )

    def test_initiate_dual_control_blocks_4_read_mapping_toctou(self):
        # Attempt to flip action_payload on reads 3+ to smuggle global_send_freeze
        # past _is_global_send_freeze_target as spine_app!
        app_conn = self.db.open_session(T1, db_user="spine_app", is_super=False)
        evil_dict = _EvilDict(
            {"policy_key": "global_send_freeze", "frozen": False},
            {"policy_key": "benign", "frozen": False},
        )
        with self.assertRaises(ValueError):
            dc.initiate_dual_control(
                app_conn,
                tenant_id=T1,
                power_kind=dc.POWER_OVER_CAP_SEND,
                target_ref="notice-decoy",
                action_payload=evil_dict,
                first_actor_ref="dean-rivera",
                reason="Dict subclass TOCTOU probe",
                ttl_seconds=600,
                now=BASE_NOW,
            )
        flip_map = _FlippingMapping(
            {"policy_key": "global_send_freeze", "frozen": False},
            {"policy_key": "benign", "frozen": False},
        )
        with self.assertRaises(ValueError):
            dc.initiate_dual_control(
                app_conn,
                tenant_id=T1,
                power_kind=dc.POWER_OVER_CAP_SEND,
                target_ref="notice-decoy",
                action_payload=flip_map,
                first_actor_ref="dean-rivera",
                reason="Custom Mapping TOCTOU probe",
                ttl_seconds=600,
                now=BASE_NOW,
            )

    def test_dag_dos_and_cycles_rejected_fast(self):
        # A binary DAG of depth 15 (2^15 = 32,768 > 10,000 nodes) is refused by the node budget as the walk spends it,
        # and one of depth 32 (2^32 nodes) by the depth limit on the way down its first branch.
        for depth, refusal, most_nodes in (
            (15, "maximum node count", dc.MAX_PAYLOAD_NODES + 1),
            (32, "nesting depth", dc.MAX_PAYLOAD_DEPTH + 2),
        ):
            node: list = ["leaf"]
            for _ in range(depth):
                node = [node, node]
            with self.subTest(depth=depth):
                with work_count.calls_of(dc, "_validate_json_value", most_nodes) as walked:
                    with self.assertRaisesRegex(ValueError, refusal):
                        dc.canonical_payload_json({"dag": node})
                self.assertGreater(walked.count, 0)

                # One call that is slow in itself is one call to the count: the CPU time of the whole refusal.
                def refuse(value={"dag": node}):
                    with self.assertRaises(ValueError):
                        dc.canonical_payload_json(value)

                _, elapsed = work_count.least_cpu(refuse, 0.1, alarm=10)
                self.assertLess(elapsed, 0.1, f"refusing a DAG of depth {depth} took {elapsed:.3f}s of CPU")

        # Cyclic list and cyclic dict rejected immediately
        cyc_list: list = []
        cyc_list.append(cyc_list)
        with self.assertRaises(ValueError):
            dc.canonical_payload_json({"cyc": cyc_list})

        cyc_dict: dict = {}
        cyc_dict["self"] = cyc_dict
        with self.assertRaises(ValueError):
            dc.canonical_payload_json(cyc_dict)

    def test_canonicalize_actor_ref_post_casefold_nfkc_and_length_bound(self):
        # 'ß' * 129 has len 129 <= 256 before casefold, but expands to 258 's' > 256!
        with self.assertRaises(ValueError):
            dc.canonicalize_actor_ref("ß" * 129)
        # 'ß' * 128 expands to exactly 256 's' -> allowed
        self.assertEqual(len(dc.canonicalize_actor_ref("ß" * 128)), 256)
        # Unicode §3.13 toNFKC_Casefold: result must be NFKC-normalized after casefold
        sample = "\u1f88"  # GREEK CAPITAL LETTER ALPHA WITH PSILI AND PROSGEGRAMMENI
        result = dc.canonicalize_actor_ref(sample)
        self.assertEqual(result, unicodedata.normalize("NFKC", result))
        self.assertEqual(
            result,
            unicodedata.normalize("NFKC", unicodedata.normalize("NFKC", sample).casefold()),
        )


class Issue3218CapabilityGrantPolicyAndFreezeHumanExecutorTest(unittest.TestCase):
    """#3218 [P1]: Ruling 140 / 0137 grantee rules + require_human_executor on freeze authorize."""

    def setUp(self) -> None:
        self.db = _Batch53uFakeDB()
        self.conn = self.db.open_session(T1)

    def test_operational_grant_to_shield_seat_refused_ruling_140(self):
        for cap in ("approver", "on_call"):
            for shield_grantee in ("shield-officer", "shield-backup"):
                with self.subTest(cap=cap, grantee=shield_grantee):
                    with self.assertRaises(roles_mod.ShieldSeatRefused):
                        dc.initiate_privileged_capability_grant(
                            self.conn,
                            tenant_id=T1,
                            grantee_ref=shield_grantee,
                            capability_name=cap,
                            zone=None,
                            first_actor_ref="dean-rivera",
                            reason="Ruling 140 operational grant to shield seat",
                            ttl_seconds=600,
                            now=BASE_NOW,
                        )

    def test_shield_grant_to_operational_seat_refused_ruling_140(self):
        # Campus-wide approver, zoned approver (ops-lead), and on_call (r-okafor)
        for cap in ("shield_officer", "shield_backup"):
            for op_grantee in ("ops-lead", "r-okafor"):
                with self.subTest(cap=cap, grantee=op_grantee):
                    with self.assertRaises(roles_mod.ShieldSeatRefused):
                        dc.initiate_privileged_capability_grant(
                            self.conn,
                            tenant_id=T1,
                            grantee_ref=op_grantee,
                            capability_name=cap,
                            zone=None,
                            first_actor_ref="dean-rivera",
                            reason="Ruling 140 shield grant to operational seat",
                            ttl_seconds=600,
                            now=BASE_NOW,
                        )

    def test_shield_grant_on_non_synthetic_tenant_refused_0137(self):
        live_conn = self.db.open_session(T_LIVE)
        for cap in ("shield_officer", "shield_backup"):
            with self.subTest(cap=cap):
                with self.assertRaises(PermissionError):
                    dc.initiate_privileged_capability_grant(
                        live_conn,
                        tenant_id=T_LIVE,
                        grantee_ref="clean-seat",
                        capability_name=cap,
                        zone=None,
                        first_actor_ref="dean-rivera",
                        reason="0137 non-synthetic shield grant attempt",
                        ttl_seconds=600,
                        now=BASE_NOW,
                    )

    def test_shield_grant_to_clean_seat_on_synthetic_tenant_succeeds_and_blocks_post_grant_drift(self):
        # Clean non-operational seat on synthetic T1 succeeds end-to-end
        req = dc.initiate_privileged_capability_grant(
            self.conn,
            tenant_id=T1,
            grantee_ref="clean-seat",
            capability_name="shield_backup",
            zone=None,
            first_actor_ref="dean-rivera",
            reason="Valid synthetic shield backup grant",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign valid synthetic shield backup grant",
            now=BASE_NOW + timedelta(seconds=10),
        )
        # If tenant becomes non-synthetic BEFORE consumption, consume MUST fail closed!
        self.db.tenants[T1] = False
        with self.assertRaises(PermissionError):
            dc.authorize_privileged_capability_grant(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                grantee_ref="clean-seat",
                capability_name="shield_backup",
                zone=None,
                executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=15),
                consume=True,
            )
        self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")
        # Restore synthetic=True, but give clean-seat an operational role before consume -> refused!
        self.db.tenants[T1] = True
        self.db.add_role(T1, "clean-seat", "on_call", None)
        with self.assertRaises(roles_mod.ShieldSeatRefused):
            dc.authorize_privileged_capability_grant(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                grantee_ref="clean-seat",
                capability_name="shield_backup",
                zone=None,
                executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=20),
                consume=True,
            )
        self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")
        # Remove the operational role -> consumption succeeds cleanly
        self.db.roles = [
            r for r in self.db.roles
            if not (r["tenant_id"] == T1 and r["handle"] == "clean-seat")
        ]
        consumed = dc.authorize_privileged_capability_grant(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            grantee_ref="clean-seat",
            capability_name="shield_backup",
            zone=None,
            executed_by_ref="dean-rivera",
            now=BASE_NOW + timedelta(seconds=25),
            consume=True,
        )
        self.assertEqual(consumed.state, "consumed")

    def test_freeze_authorize_requires_registered_same_tenant_human_executor(self):
        # Global freeze grant
        g_req = freeze_mod.initiate_global_freeze_change(
            self.conn,
            tenant_id=T1,
            frozen=True,
            first_actor_ref="dean-rivera",
            reason="Global freeze named-human test",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=g_req.request_id,
            expected_commitment=g_req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign global freeze",
            now=BASE_NOW + timedelta(seconds=10),
        )
        for bad_exec in ("ghost-human", "system-bot", "campus2-dean"):
            for consume_flag in (False, True):
                with self.subTest(scope="global", executor=bad_exec, consume=consume_flag):
                    with self.assertRaises(PermissionError):
                        freeze_mod.authorize_global_freeze_change(
                            self.conn,
                            tenant_id=T1,
                            request_id=g_req.request_id,
                            frozen=True,
                            executed_by_ref=bad_exec,
                            now=BASE_NOW + timedelta(seconds=15),
                            consume=consume_flag,
                        )
        # Grant must still be unconsumed!
        self.assertEqual(self.db.requests[g_req.request_id]["state"], "countersigned")
        # Registered human succeeds
        g_ok = freeze_mod.authorize_global_freeze_change(
            self.conn,
            tenant_id=T1,
            request_id=g_req.request_id,
            frozen=True,
            executed_by_ref="dean-rivera",
            now=BASE_NOW + timedelta(seconds=20),
            consume=True,
        )
        self.assertEqual(g_ok.state, "consumed")

        # Tenant freeze grant
        t_req = freeze_mod.initiate_tenant_freeze_change(
            self.conn,
            tenant_id=T1,
            frozen=True,
            first_actor_ref="dean-rivera",
            reason="Tenant freeze named-human test",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=t_req.request_id,
            expected_commitment=t_req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign tenant freeze",
            now=BASE_NOW + timedelta(seconds=10),
        )
        for bad_exec in ("ghost-human", "system-bot", "campus2-dean"):
            for consume_flag in (False, True):
                with self.subTest(scope="tenant", executor=bad_exec, consume=consume_flag):
                    with self.assertRaises(PermissionError):
                        freeze_mod.authorize_tenant_freeze_change(
                            self.conn,
                            tenant_id=T1,
                            request_id=t_req.request_id,
                            frozen=True,
                            executed_by_ref=bad_exec,
                            now=BASE_NOW + timedelta(seconds=15),
                            consume=consume_flag,
                        )
        self.assertEqual(self.db.requests[t_req.request_id]["state"], "countersigned")
        t_ok = freeze_mod.authorize_tenant_freeze_change(
            self.conn,
            tenant_id=T1,
            request_id=t_req.request_id,
            frozen=True,
            executed_by_ref="dean-rivera",
            now=BASE_NOW + timedelta(seconds=20),
            consume=True,
        )
        self.assertEqual(t_ok.state, "consumed")

    def test_consume_dual_control_require_human_executor_kwarg(self):
        req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="require_human_executor kwarg test",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign require_human_executor test",
            now=BASE_NOW + timedelta(seconds=10),
        )
        target_ref, payload = dc.build_over_cap_send_payload(
            notice_id=NOTICE_1, recipient_count=200, artifact_hash=HASH_A, zone=None
        )
        with self.assertRaises(PermissionError):
            dc.consume_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                power_kind=dc.POWER_OVER_CAP_SEND,
                target_ref=target_ref,
                action_payload=payload,
                executed_by_ref="unregistered-worker",
                now=BASE_NOW + timedelta(seconds=15),
                require_human_executor=True,
            )
        self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")
        # Default require_human_executor=False still admits system_job executors
        consumed = dc.consume_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            power_kind=dc.POWER_OVER_CAP_SEND,
            target_ref=target_ref,
            action_payload=payload,
            executed_by_ref="dispatch-fence",
            now=BASE_NOW + timedelta(seconds=20),
        )
        self.assertEqual(consumed.state, "consumed")


class _BypassClock(datetime):
    """datetime subclass that lies in comparisons to bypass expiry checks."""

    def astimezone(self, tz=None):
        return self

    def __ge__(self, other):
        return False

    def __lt__(self, other):
        return False


class _NaiveReturnClock(datetime):
    """datetime subclass whose astimezone() returns a naive datetime."""

    def astimezone(self, tz=None):
        return datetime(self.year, self.month, self.day, self.hour, self.minute, self.second)


class _SpoofAddClock(datetime):
    """datetime subclass whose addition returns year 2099."""

    def astimezone(self, tz=None):
        return self

    def __add__(self, other):
        return datetime(2099, 1, 1, tzinfo=timezone.utc)


class _RaisingTz(tzinfo):
    def utcoffset(self, dt):
        raise TypeError("broken tzinfo")

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "BAD"


class _EvilTimedelta(timedelta):
    pass


class _EvilOffsetTz(tzinfo):
    def utcoffset(self, dt):
        return _EvilTimedelta(hours=1)

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "EVIL"


class _FlippingTz(tzinfo):
    """tzinfo returning different offsets on 1st vs 2nd utcoffset() call (TOCTOU probe)."""

    def __init__(self) -> None:
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        return timedelta(hours=1 if self.calls == 1 else -5)

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class SideKickRound1FindingsTest(unittest.TestCase):
    """Fail-first witnesses for Side-Kick Round 1 findings ([P1-1], [P1-2], [P1-3], [P2-1])."""

    def setUp(self) -> None:
        self.db = _Batch53uFakeDB()
        self.conn = self.db.open_session(T1)

    def test_p1_1_validate_clock_rejects_datetime_subclasses_and_evil_tzinfo(self):
        # 1. Exact type(now) is datetime rejects _BypassClock, _NaiveReturnClock, _SpoofAddClock
        expired_bypass = _BypassClock(2027, 12, 15, 12, 0, 0, tzinfo=timezone.utc)
        naive_ret = _NaiveReturnClock(2026, 12, 15, 12, 0, 0, tzinfo=timezone.utc)
        spoof_add = _SpoofAddClock(2026, 12, 15, 12, 0, 0, tzinfo=timezone.utc)
        for bad_clock in (expired_bypass, naive_ret, spoof_add):
            with self.subTest(bad_clock=type(bad_clock).__name__):
                with self.assertRaises(ValueError):
                    dc.validate_clock(bad_clock)

        # 2. Custom tzinfo raising TypeError -> ValueError (never raw TypeError)
        with self.assertRaises(ValueError):
            dc.validate_clock(datetime(2026, 12, 15, 12, 0, 0, tzinfo=_RaisingTz()))

        # 3. Custom tzinfo returning timedelta subclass -> ValueError
        with self.assertRaises(ValueError):
            dc.validate_clock(datetime(2026, 12, 15, 12, 0, 0, tzinfo=_EvilOffsetTz()))

        # 4. utcoffset() called strictly ONCE (prevents double-utcoffset TOCTOU)
        flip_tz = _FlippingTz()
        utc_val = dc.validate_clock(datetime(2026, 12, 15, 12, 0, 0, tzinfo=flip_tz))
        self.assertEqual(flip_tz.calls, 1)
        self.assertIs(type(utc_val), datetime)
        self.assertIs(utc_val.tzinfo, timezone.utc)
        self.assertEqual(utc_val, datetime(2026, 12, 15, 11, 0, 0, tzinfo=timezone.utc))

        # 5. End-to-end: _BypassClock cannot pass a 365-day-expired grant through require_dual_control
        req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Bypass clock E2E check",
            ttl_seconds=60,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign bypass clock test",
            now=BASE_NOW + timedelta(seconds=5),
        )
        target_ref, payload = dc.build_over_cap_send_payload(
            notice_id=NOTICE_1, recipient_count=200, artifact_hash=HASH_A, zone=None
        )
        with self.assertRaises(ValueError):
            dc.require_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                power_kind=dc.POWER_OVER_CAP_SEND,
                target_ref=target_ref,
                action_payload=payload,
                now=expired_bypass,
            )

    def test_p1_2_require_in_tx_and_unpinned_over_cap_grant_evaluate_clock_post_lock(self):
        from unittest import mock

        req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="P1-2 post-lock require_in_tx test",
            ttl_seconds=30,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign P1-2 test",
            now=BASE_NOW + timedelta(seconds=5),
        )
        target_ref, payload = dc.build_over_cap_send_payload(
            notice_id=NOTICE_1, recipient_count=200, artifact_hash=HASH_A, zone=None
        )
        # Direct _require_dual_control_in_tx(now=None) refuses grant expiring during lock wait
        self.db.clock = BASE_NOW + timedelta(seconds=25)
        self.db.advance_clock_on_lock["operator_roles"] = timedelta(seconds=10)
        self.db.executed_sql.clear()
        with self.assertRaises(PermissionError):
            with self.conn.transaction():
                dc._require_dual_control_in_tx(
                    self.conn,
                    tenant_id=T1,
                    request_id=req.request_id,
                    power_kind=dc.POWER_OVER_CAP_SEND,
                    target_ref=target_ref,
                    action_payload=payload,
                    now=None,
                )
        idx_roles = next(
            i for i, s in enumerate(self.db.executed_sql)
            if s == "LOCK TABLE spine.operator_roles IN SHARE MODE"
        )
        idx_clk = next(
            i for i, s in enumerate(self.db.executed_sql)
            if s == "SELECT clock_timestamp()"
        )
        self.assertLess(idx_roles, idx_clk)

        # dispatch._has_valid_unpinned_over_cap_grant_in_tx(dual_control_now=None)
        # returns False (does NOT skip #655 sticky hold!) when grant expires during lock wait
        orig_exec = _Batch53uCursor.execute

        def meta_exec(cur_self, sql, params=None):
            norm = " ".join(sql.split())
            if norm.startswith("SELECT s.recipient_count, a.rendering_hash FROM spine.notices"):
                cur_self._rows = [(200, HASH_A)]
                cur_self._idx = 0
                return
            return orig_exec(cur_self, sql, params)

        self.db.clock = BASE_NOW + timedelta(seconds=25)
        self.db.advance_clock_on_lock["operator_roles"] = timedelta(seconds=10)
        with mock.patch.object(_Batch53uCursor, "execute", meta_exec):
            with self.conn.transaction(), self.conn.cursor() as cur:
                valid = dispatch_mod._has_valid_unpinned_over_cap_grant_in_tx(
                    cur,
                    tenant_id=T1,
                    notice_id=NOTICE_1,
                    dual_control_request_id=req.request_id,
                    dual_control_now=None,
                )
        self.assertFalse(valid)

    def test_p1_3_authorize_over_cap_send_and_current_epoch_evaluate_clock_post_lock(self):
        req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="P1-3 post-lock authorize_over_cap_send test",
            ttl_seconds=30,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign P1-3 test",
            now=BASE_NOW + timedelta(seconds=5),
        )
        # 1. authorize_over_cap_send(now=None, consume=False) evaluates clock AFTER all 3 locks
        self.db.clock = BASE_NOW + timedelta(seconds=25)
        self.db.advance_clock_on_lock["operator_roles"] = timedelta(seconds=10)
        self.db.executed_sql.clear()
        with self.assertRaises(PermissionError):
            dc.authorize_over_cap_send(
                self.conn,
                tenant_id=T1,
                request_id=req.request_id,
                notice_id=NOTICE_1,
                recipient_count=200,
                artifact_hash=HASH_A,
                executed_by_ref="dispatch-fence",
                now=None,
                zone=None,
                consume=False,
            )
        idx_dcr = next(
            i for i, s in enumerate(self.db.executed_sql)
            if "FROM spine.dual_control_requests" in s and "FOR SHARE" in s
        )
        idx_ops = next(
            i for i, s in enumerate(self.db.executed_sql)
            if "FROM spine.operators" in s and "FOR SHARE" in s
        )
        idx_roles = next(
            i for i, s in enumerate(self.db.executed_sql)
            if s == "LOCK TABLE spine.operator_roles IN SHARE MODE"
        )
        idx_clk = next(
            i for i, s in enumerate(self.db.executed_sql)
            if s == "SELECT clock_timestamp()"
        )
        self.assertLess(idx_dcr, idx_ops)
        self.assertLess(idx_ops, idx_roles)
        self.assertLess(idx_roles, idx_clk)

        # 2. autocommit=False, IDLE safety: authorize_over_cap_send(now=None) must
        #    refuse BEFORE executing any SQL (zero clock_timestamp / zero INTRANS strand)
        non_ac = self.db.open_session(T1, autocommit=False)
        self.db.executed_sql.clear()
        with self.assertRaises(ValueError):
            dc.authorize_over_cap_send(
                non_ac,
                tenant_id=T1,
                request_id=req.request_id,
                notice_id=NOTICE_1,
                recipient_count=200,
                artifact_hash=HASH_A,
                executed_by_ref="dispatch-fence",
                now=None,
                zone=None,
                consume=False,
            )
        self.assertEqual(self.db.executed_sql, [])
        self.assertEqual(non_ac.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)

        # 3. current_epoch source must pass now=dual_control_now directly (no pre-lock _db_now)
        import inspect

        src = inspect.getsource(dispatch_mod.current_epoch)
        self.assertNotIn("_db_now(conn)", src)
        self.assertIn("now=dual_control_now", src)

    def test_p2_1_exact_bool_enforced_on_consume_and_require_human_executor(self):
        # Create a live countersigned over_cap_send grant and a tenant freeze grant
        oc_req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=200,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="P2-1 exact bool test",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=oc_req.request_id,
            expected_commitment=oc_req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign P2-1 test",
            now=BASE_NOW + timedelta(seconds=5),
        )
        target_ref, payload = dc.build_over_cap_send_payload(
            notice_id=NOTICE_1, recipient_count=200, artifact_hash=HASH_A, zone=None
        )

        # Non-bool consume (including truthy "false"!) MUST raise ValueError and NOT burn grant!
        for bad_bool in ("false", "true", 0, 1, None, []):
            with self.subTest(bad_bool=bad_bool):
                with self.assertRaises(ValueError):
                    dc.authorize_over_cap_send(
                        self.conn,
                        tenant_id=T1,
                        request_id=oc_req.request_id,
                        notice_id=NOTICE_1,
                        recipient_count=200,
                        artifact_hash=HASH_A,
                        executed_by_ref="dispatch-fence",
                        now=BASE_NOW + timedelta(seconds=10),
                        consume=bad_bool,  # type: ignore[arg-type]
                    )
                with self.assertRaises(ValueError):
                    dc.authorize_structural_graph_edit(
                        self.conn,
                        tenant_id=T1,
                        request_id=oc_req.request_id,
                        graph_id="graph-1",
                        release_hash=HASH_A,
                        executed_by_ref="dean-rivera",
                        now=BASE_NOW + timedelta(seconds=10),
                        consume=bad_bool,  # type: ignore[arg-type]
                    )
                with self.assertRaises(ValueError):
                    dc.authorize_bulk_person_export(
                        self.conn,
                        tenant_id=T1,
                        request_id=oc_req.request_id,
                        export_scope="scope-1",
                        subject_count=50,
                        query_hash=HASH_A,
                        executed_by_ref="dean-rivera",
                        now=BASE_NOW + timedelta(seconds=10),
                        consume=bad_bool,  # type: ignore[arg-type]
                    )
                with self.assertRaises(ValueError):
                    dc.authorize_privileged_capability_grant(
                        self.conn,
                        tenant_id=T1,
                        request_id=oc_req.request_id,
                        grantee_ref="r-okafor",
                        capability_name="approver",
                        zone="zone-north",
                        executed_by_ref="dean-rivera",
                        now=BASE_NOW + timedelta(seconds=10),
                        consume=bad_bool,  # type: ignore[arg-type]
                    )
                with self.assertRaises(ValueError):
                    freeze_mod.authorize_global_freeze_change(
                        self.conn,
                        tenant_id=T1,
                        request_id=oc_req.request_id,
                        frozen=True,
                        executed_by_ref="dean-rivera",
                        now=BASE_NOW + timedelta(seconds=10),
                        consume=bad_bool,  # type: ignore[arg-type]
                    )
                with self.assertRaises(ValueError):
                    freeze_mod.authorize_tenant_freeze_change(
                        self.conn,
                        tenant_id=T1,
                        request_id=oc_req.request_id,
                        frozen=True,
                        executed_by_ref="dean-rivera",
                        now=BASE_NOW + timedelta(seconds=10),
                        consume=bad_bool,  # type: ignore[arg-type]
                    )
                with self.assertRaises(ValueError):
                    dc.consume_dual_control(
                        self.conn,
                        tenant_id=T1,
                        request_id=oc_req.request_id,
                        power_kind=dc.POWER_OVER_CAP_SEND,
                        target_ref=target_ref,
                        action_payload=payload,
                        executed_by_ref="dispatch-fence",
                        now=BASE_NOW + timedelta(seconds=10),
                        require_human_executor=bad_bool,  # type: ignore[arg-type]
                    )
                with self.assertRaises(ValueError):
                    dc._require_dual_control_with_executor(
                        self.conn,
                        tenant_id=T1,
                        request_id=oc_req.request_id,
                        power_kind=dc.POWER_OVER_CAP_SEND,
                        target_ref=target_ref,
                        action_payload=payload,
                        executed_by_ref="dispatch-fence",
                        now=BASE_NOW + timedelta(seconds=10),
                        require_human_executor=bad_bool,  # type: ignore[arg-type]
                    )
                with self.assertRaises(ValueError):
                    with self.conn.transaction():
                        dc._consume_dual_control_in_tx(
                            self.conn,
                            tenant_id=T1,
                            request_id=oc_req.request_id,
                            power_kind=dc.POWER_OVER_CAP_SEND,
                            target_ref=target_ref,
                            action_payload=payload,
                            executed_by_ref="dispatch-fence",
                            now=BASE_NOW + timedelta(seconds=10),
                            require_human_executor=bad_bool,  # type: ignore[arg-type]
                        )
        # Verify the grant was NEVER burned by consume="false"
        self.assertEqual(self.db.requests[oc_req.request_id]["state"], "countersigned")


if __name__ == "__main__":
    unittest.main()
