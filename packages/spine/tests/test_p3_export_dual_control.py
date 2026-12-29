"""Phase 3 [P0] Bulk-Export Two-Human Dual Control — Split PR B2 offline tests.

Focused on the B2 thin wiring in `packages.spine.proof.export` (`plan_bulk_export`,
`_enforce_bulk_export_dual_control`, `export_card`, `export_card_scoped`,
coexistence with `verify_export_for_terminal_seal`) and `packages.spine.api.console_api`
(HTTP 403 mapping for dual-control refusal while preserving flat 404).

Standalone subject-counting and historical snapshot-notice lineage unit tests live in
`packages/spine/tests/test_p3_export_subjects.py` (Split B1a); standalone terminal-seal
self-verification tests live in `packages/spine/tests/test_p3_terminal_seal_verify.py`
(Split B1b).
"""
from __future__ import annotations

import ast
from datetime import datetime, timedelta, timezone, tzinfo
import hashlib
import inspect
import os
import pathlib
import shutil
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch
from uuid import UUID

from fastapi.testclient import TestClient
import psycopg
from packages.spine import dual_control as dc
from packages.spine import worker as worker_mod
from packages.spine.api import app as api_app_mod
from packages.spine.api import console_api as console_api_mod
from packages.spine.api import session as session_mod
from packages.spine.proof import export as export_mod
from packages.spine.proof import export_subjects as subjects_mod
from packages.spine.proof.verify import VerifyResult
from packages.spine.store.anchor import tenant_root
from packages.spine.store.merkle import leaf_hash, merkle_root
from packages.spine.tests.local_tsa import _generate_local_tsa
from packages.spine.tests.test_p3_two_human_dual_control import (
    BASE_NOW,
    T1,
    T2,
    _FakeConn,
    _FakeCursor,
    _FakeDB,
)

CARD_1 = "11111111-1111-4111-8111-111111111111"
CARD_2 = "22222222-2222-4222-8222-222222222222"
CARD_3 = "33333333-3333-4333-8333-333333333333"
EXPORT_PY = pathlib.Path(__file__).resolve().parents[1] / "proof" / "export.py"


class _SpoofStr(str):
    """Adversarial `str` subclass."""


class _ExportFakeDB(_FakeDB):
    """Extends `_FakeDB` with per-card `impact_snapshots`, `card_merkle`,
    valid Merkle/tenant `checkpoints`, `clock_timestamp()`, snapshot-notice
    lineage links, and transaction isolation tracking."""

    def __init__(self) -> None:
        super().__init__()
        self.add_operator(T1, "shield-backup", active=True)
        self.add_role(T1, "shield-backup", "shield_backup", None)
        self.fake_merkle: dict[str, list[tuple]] = {}
        self.fake_checkpoints: dict[str, list[tuple]] = {}
        self.fake_snapshot_notice_links: dict[str, list[tuple[str, str, str]]] = {}
        self.clock_now: object = BASE_NOW + timedelta(seconds=30)
        self.clock_raw_row: object = None
        self.on_operator_roles_lock: object = None
        self.clock_calls: list[tuple[int, bool]] = []
        self.readonly_snapshot_count: int = 0
        self.notice_link_queries: int = 0

    def open_session(self, tenant_id: str | None = T1, **kwargs) -> "_ExportFakeConn":
        return _ExportFakeConn(self, tenant_id, **kwargs)

    def seed_events(
        self,
        tenant_id: str,
        rows: list[tuple],
        *,
        with_checkpoints: bool = True,
    ) -> None:
        """Seed `spine.events`, matching `card_merkle` leaves, and real
        Merkle + tenant checkpoints so both `export_card` and
        `export_card_scoped` work end-to-end."""
        self.fake_card_events[tenant_id] = list(rows)
        merkle_rows: list[tuple] = []
        by_card: dict[str, list[tuple[int, bytes]]] = {}
        all_hashes: list[bytes] = []
        seqs: list[int] = []
        for row in rows:
            eid, _tid, seq, cid, _lit, _at, _ar, _payload, _canon, _prev, rh = row
            rh_bytes = bytes(rh)
            all_hashes.append(rh_bytes)
            seqs.append(seq)
            if cid is not None:
                lh = leaf_hash(rh_bytes)
                merkle_rows.append((cid, eid, lh))
                by_card.setdefault(str(cid), []).append((seq, lh))
        self.fake_merkle[tenant_id] = merkle_rows
        if not with_checkpoints or not rows:
            self.fake_checkpoints[tenant_id] = []
            self.fake_checkpoints_empty.add(tenant_id)
            return
        self.fake_checkpoints_empty.discard(tenant_id)
        cps: list[tuple] = []
        idx = 1
        for cid, pairs in sorted(by_card.items()):
            pairs.sort(key=lambda p: p[0])
            root = merkle_root([lh for _s, lh in pairs])
            cps.append((
                f"00000000-0000-4000-8000-00000000c{idx:03d}",
                root,
                "tsa-card",
                pairs[0][0],
                pairs[-1][0],
            ))
            idx += 1
        t_root = tenant_root(all_hashes)
        cps.append((
            f"00000000-0000-4000-8000-00000000c{idx:03d}",
            t_root,
            "tsa-tenant",
            seqs[0],
            seqs[-1],
        ))
        self.fake_checkpoints[tenant_id] = cps


class _ExportFakeTransaction:
    """Wraps `_FakeConn.transaction()` to mirror real psycopg3's IDLE restoration
    when an outer `conn.transaction()` started from IDLE exits on `autocommit=False`."""

    def __init__(self, conn: "_ExportFakeConn", inner) -> None:
        self._conn = conn
        self._inner = inner
        self._started_idle = False

    def __enter__(self):
        self._started_idle = (
            self._conn._tx_depth == 0 and not self._conn._in_implicit_tx
        )
        return self._inner.__enter__()

    def __exit__(self, exc_type, exc, tb):
        try:
            return self._inner.__exit__(exc_type, exc, tb)
        finally:
            if self._started_idle and self._conn._tx_depth == 0:
                self._conn._in_implicit_tx = False


class _ExportFakeConn(_FakeConn):
    def transaction(self):
        return _ExportFakeTransaction(self, super().transaction())

    def cursor(self) -> "_ExportFakeCursor":
        return _ExportFakeCursor(self)


class _ExportFakeCursor(_FakeCursor):
    def execute(self, sql: str, params=None) -> None:
        self._idx = 0
        norm = " ".join(sql.split())
        self.conn.db.executed_sql.append(norm)

        if norm.upper() == "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY":
            if self.conn._tx_depth <= 0:
                raise RuntimeError("SET TRANSACTION requires an active transaction")
            self.conn.db.readonly_snapshot_count += 1
            self._rows = []
            return

        if norm.upper() == "SELECT CLOCK_TIMESTAMP()":
            self.conn.db.clock_calls.append(
                (self.conn._tx_depth, bool(self.conn._held_locks))
            )
            if self.conn.db.clock_raw_row is not None:
                self._rows = [self.conn.db.clock_raw_row]
            elif self.conn.db.clock_now is None:
                self._rows = []
            else:
                self._rows = [(self.conn.db.clock_now,)]
            return

        if norm == "LOCK TABLE spine.operator_roles IN SHARE MODE":
            cb = self.conn.db.on_operator_roles_lock
            if callable(cb):
                cb()

        if norm.startswith("SELECT set_config('app.tenant_id'"):
            self.conn.tenant_id = params[0]
            self._rows = [(params[0],)]
            return

        if "FROM spine.impact_snapshots" in norm and "AND card_id = %s" in norm:
            t_id, c_id = params[0], str(params[1])
            cnt = self.conn.db.fake_card_recipients.get((t_id, c_id), 0)
            self._rows = [(cnt, cnt < 0)]
            return

        if "card_max" in norm and "FROM spine.impact_snapshots" in norm:
            t_id = params[0]
            vals = [
                cnt
                for (tid, _cid), cnt in self.conn.db.fake_card_recipients.items()
                if tid == t_id
            ]
            tenant_sum = sum(vals)
            has_neg = any(v < 0 for v in vals)
            self._rows = [(tenant_sum, has_neg)]
            return

        if "FROM spine.notices n JOIN spine.approvals a" in norm:
            self.conn.db.notice_link_queries += 1
            t_id = params[0]
            rows = list(self.conn.db.fake_snapshot_notice_links.get(t_id, []))
            if "AND n.card_id = %s" in norm:
                c_id = str(params[1])
                rows = [r for r in rows if str(r[0]) == c_id]
            self._rows = rows
            return

        if norm.startswith("SELECT 1 FROM spine.events WHERE tenant_id"):
            self._rows = [(1,) for row in self.conn.db.fake_card_events.get(
                params[0], []) if str(row[3]) == params[1]][:1]
            return

        if norm.startswith("SELECT seq FROM ("):
            self._rows = [(1,)]  # one stretch, all of them
            return
        if "FROM spine.events e CROSS JOIN LATERAL" in norm:  # nothing cut away
            self._rows = [
                (str(row[3]) if row[3] is not None else None, *row[4:8], 1)
                for row in self.conn.db.fake_card_events.get(params["tenant"], [])]
            return

        if norm.startswith("SELECT count(*) FROM spine.events WHERE tenant_id"):
            self._rows = [(len(self.conn.db.fake_card_events.get(params[0], [])),)]
            return

        if "FROM spine.card_merkle WHERE tenant_id = %s" in norm:
            t_id = params[0]
            self._rows = list(self.conn.db.fake_merkle.get(t_id, []))
            return

        if "FROM spine.checkpoints WHERE tenant_id = %s" in norm:
            t_id = params[0]
            if t_id in self.conn.db.fake_checkpoints_empty:
                self._rows = []
            else:
                self._rows = list(self.conn.db.fake_checkpoints.get(t_id, []))
            return

        super().execute(sql, params)


def _event_row(
    seq: int,
    *,
    tenant_id: str = T1,
    card_id: str | None = CARD_1,
    literal: str = "report.received",
    actor_type: object = "system_job",
    actor_ref: object = "worker-job",
    payload: object = None,
) -> tuple:
    eid = f"00000000-0000-4000-8000-{seq:012d}"
    body = {} if payload is None else payload
    canon = f"event-{seq}".encode("utf-8")
    prev = None if seq == 1 else hashlib.sha256(f"row-{seq - 1}".encode()).digest()
    rh = hashlib.sha256(f"row-{seq}".encode()).digest()
    return (eid, tenant_id, seq, card_id, literal, actor_type, actor_ref, body, canon, prev, rh)


def _grant_bulk_export(
    conn,
    *,
    tenant_id: str = T1,
    card_id: str = CARD_1,
    subject_count: int,
    scoped: bool = False,
    first_actor_ref: str = "dean-rivera",
    second_actor_ref: str | None = "shield-officer",
    ttl_seconds: int = 600,
    now: datetime = BASE_NOW,
) -> dc.DualControlRequest:
    scope = export_mod.export_scope_for_card(card_id, scoped=scoped)
    qhash = export_mod.compute_export_query_hash(
        tenant_id=tenant_id,
        card_id=card_id,
        scoped=scoped,
    )
    req = dc.initiate_bulk_person_export(
        conn,
        tenant_id=tenant_id,
        export_scope=scope,
        subject_count=subject_count,
        query_hash=qhash,
        first_actor_ref=first_actor_ref,
        reason="Authorized bulk proof export for institutional audit",
        ttl_seconds=ttl_seconds,
        now=now,
    )
    if second_actor_ref is not None:
        req = dc.countersign_dual_control(
            conn,
            tenant_id=tenant_id,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref=second_actor_ref,
            reason="Second distinct authorized seat verified export scope",
            now=now + timedelta(seconds=10),
        )
    return req


class ExportDualControlWiringTests(unittest.TestCase):
    def setUp(self) -> None:
        self.db = _ExportFakeDB()
        self.conn = self.db.open_session(T1)

    # ── 1. Threshold boundary & policy fail-closed ────────────────────

    def test_under_threshold_and_exact_cap_pass_without_dual_control(self):
        rows = [
            _event_row(
                i + 1,
                literal="delivery.endpoint_suppressed",
                actor_type="system_job",
                actor_ref="send-worker",
                payload={"member_ref": f"stu-{i:04d}"},
            )
            for i in range(150)
        ]
        self.db.seed_events(T1, rows)

        plan = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan["subject_count"], 150)
        self.assertEqual(plan["threshold"], 150)
        self.assertFalse(plan["requires_dual_control"])
        self.assertEqual(plan["export_scope"], f"card:{CARD_1}")
        self.assertEqual(len(plan["query_hash"]), 32)
        self.assertEqual(plan["query_hash_hex"], plan["query_hash"].hex())

        # Exact cap passes without a grant and never burns an unrelated grant.
        unused_req = _grant_bulk_export(self.conn, card_id=CARD_1, subject_count=151)
        bundle = export_mod.export_card(
            self.conn,
            tenant_id=T1,
            card_id=CARD_1,
            dual_control_request_id=unused_req.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=20),
        )
        self.assertEqual(len(bundle["events"]), 150)
        self.assertGreaterEqual(self.db.readonly_snapshot_count, 2)
        self.assertEqual(self.db.requests[unused_req.request_id]["state"], "countersigned")
        # No impact.assessed event -> snapshot_notice_links never queried.
        self.assertEqual(self.db.notice_link_queries, 0)

    def test_over_threshold_exact_boundary_refuses_fail_closed_with_zero_pii(self):
        rows = [
            _event_row(
                i + 1,
                literal="delivery.endpoint_suppressed",
                actor_type="system_job",
                actor_ref="send-worker",
                payload={"member_ref": f"student-{i:04d}@example.edu"},
            )
            for i in range(151)
        ]
        self.db.seed_events(T1, rows)

        plan = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan["subject_count"], 151)
        self.assertTrue(plan["requires_dual_control"])

        with self.assertRaises(PermissionError) as ctx:
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
        msg = str(ctx.exception)
        self.assertIn("151", msg)
        self.assertIn("150", msg)
        self.assertNotIn("student-", msg)
        self.assertNotIn("@example.edu", msg)

    def test_zero_cap_requires_dual_control_for_single_subject(self):
        self.db.blast_radius_cap = 0
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    literal="report.received",
                    actor_type="system_job",
                    actor_ref="intake",
                    payload={"reporter_ref": "reporter-alex@example.edu"},
                )
            ],
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        req = _grant_bulk_export(self.conn, card_id=CARD_1, subject_count=1)
        bundle = export_mod.export_card(
            self.conn,
            tenant_id=T1,
            card_id=CARD_1,
            dual_control_request_id=req.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=20),
        )
        self.assertEqual(len(bundle["events"]), 1)
        self.assertEqual(self.db.requests[req.request_id]["state"], "consumed")

    def test_missing_or_malformed_blast_radius_cap_fails_closed(self):
        self.db.seed_events(T1, [_event_row(1, card_id=CARD_1, payload={})])

        self.db.blast_radius_cap_missing = True
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
        with self.assertRaises(PermissionError):
            export_mod.export_card_scoped(self.conn, tenant_id=T1, card_id=CARD_1)
        with self.assertRaises(PermissionError):
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)

        self.db.blast_radius_cap_missing = False
        for bad_cap in (-1, True, "150", None):
            with self.subTest(bad_cap=bad_cap):
                self.db.blast_radius_cap = bad_cap
                with self.assertRaises(PermissionError):
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    # ── 2. Eager validation, exact UUID canonicalization & tenancy ────

    def test_eager_validation_subclasses_and_session_tenant_guard(self):
        class _EvilCardId(str):
            pass

        class _EvilUUID(UUID):
            pass

        class _EvilDT(datetime):
            pass

        self.db.seed_events(T1, [_event_row(1, card_id=CARD_1, payload={})])

        # Bad tenant_id is rejected eagerly with ZERO SQL before touching conn.
        sql_before = len(self.db.executed_sql)
        for bad_tenant in (_EvilCardId(T1), _EvilUUID(T1), "NOT-A-UUID"):
            with self.subTest(bad_tenant=repr(bad_tenant)):
                with self.assertRaises(ValueError):
                    export_mod.export_card(self.conn, tenant_id=bad_tenant, card_id=CARD_1)
                with self.assertRaises(ValueError):
                    export_mod.export_card_scoped(
                        self.conn, tenant_id=bad_tenant, card_id=CARD_1
                    )
                with self.assertRaises(ValueError):
                    export_mod.plan_bulk_export(
                        self.conn, tenant_id=bad_tenant, card_id=CARD_1
                    )
        self.assertEqual(len(self.db.executed_sql), sql_before)

        # Secondary args validate STRICTLY AFTER assert_session_tenant and BEFORE
        # any table reads (spine.events / send_policy / impact_snapshots).
        sql_before = len(self.db.executed_sql)
        for bad_kwargs in (
            {"dual_control_zone": "zone-north"},
            {"dual_control_now": datetime(2026, 12, 7, 12, 0)},
            {"dual_control_now": _EvilDT(2026, 12, 7, 12, 0, tzinfo=timezone.utc)},
            {"dual_control_request_id": "NOT-A-UUID"},
            {"dual_control_request_id": f"urn:uuid:{CARD_1}"},
            {"dual_control_request_id": f" {CARD_1} "},
            {"dual_control_request_id": _SpoofStr(CARD_1)},
            {"executed_by_ref": "bad actor\u200b"},
            {"executed_by_ref": _SpoofStr("proof-export")},
        ):
            with self.subTest(bad_kwargs=bad_kwargs):
                with self.assertRaises(ValueError):
                    export_mod.export_card(
                        self.conn, tenant_id=T1, card_id=CARD_1, **bad_kwargs
                    )
                with self.assertRaises(ValueError):
                    export_mod.export_card_scoped(
                        self.conn, tenant_id=T1, card_id=CARD_1, **bad_kwargs
                    )

        for bad_id in (_EvilCardId(CARD_1), _EvilUUID(CARD_1)):
            with self.subTest(bad_id=type(bad_id).__name__):
                with self.assertRaises(ValueError):
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=bad_id)
                with self.assertRaises(ValueError):
                    export_mod.export_card_scoped(self.conn, tenant_id=T1, card_id=bad_id)
                with self.assertRaises(ValueError):
                    export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=bad_id)

        with self.assertRaises(ValueError):
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1, scoped=1)  # type: ignore[arg-type]

        # Zero table reads ran on any refused secondary-argument call.
        new_sql = self.db.executed_sql[sql_before:]
        self.assertTrue(
            all(
                s in (
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY",
                    "SELECT spine.current_tenant()",
                )
                for s in new_sql
            ),
            f"unexpected table read before secondary arg validation: {new_sql}",
        )
        self.assertEqual(
            self.conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE
        )

        # Session tenant mismatch refuses loudly.
        wrong_conn = self.db.open_session(T2)
        with self.assertRaises(ValueError):
            export_mod.export_card(wrong_conn, tenant_id=T1, card_id=CARD_1)

        # Uppercase / braced exact str and exact UUID canonicalize identically.
        hex_card = "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee"
        self.db.seed_events(
            T1, [_event_row(1, card_id=hex_card, payload={"recipient_count": 10})]
        )
        self.db.fake_card_recipients[(T1, hex_card)] = 200
        for variant in (hex_card.upper(), "{" + hex_card.upper() + "}", UUID(hex_card)):
            with self.subTest(variant=repr(variant)):
                plan = export_mod.plan_bulk_export(
                    self.conn, tenant_id=T1, card_id=variant, scoped=True
                )
                self.assertEqual(plan["card_id"], hex_card)
                self.assertEqual(plan["subject_count"], 200)
                with self.assertRaises(PermissionError):
                    export_mod.export_card_scoped(
                        self.conn, tenant_id=T1, card_id=variant
                    )
                req = _grant_bulk_export(
                    self.conn, card_id=hex_card, subject_count=200, scoped=True
                )
                scoped_out = export_mod.export_card_scoped(
                    self.conn,
                    tenant_id=T1,
                    card_id=variant,
                    dual_control_request_id=req.request_id,
                    dual_control_now=BASE_NOW + timedelta(seconds=20),
                )
                self.assertEqual([e["card_id"] for e in scoped_out["events"]], [hex_card])

    # ── 3. Zero wasted consumption & connection contract ──────────────

    def test_missing_card_or_checkpoint_never_consumes_valid_grant(self):
        self.db.seed_events(
            T1,
            [_event_row(1, card_id=CARD_1, payload={"recipient_count": 200})],
            with_checkpoints=False,
        )
        req = _grant_bulk_export(self.conn, card_id=CARD_1, subject_count=200)
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )
        self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")

        self.db.seed_events(
            T1,
            [_event_row(1, card_id=CARD_1, payload={"recipient_count": 200})],
            with_checkpoints=True,
        )
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_3,
                dual_control_request_id=req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )
        self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")

    def test_over_threshold_rejects_non_autocommit_or_repeatable_read_connection(self):
        self.db.seed_events(
            T1,
            [_event_row(1, card_id=CARD_1, payload={"recipient_count": 200})],
        )
        req = _grant_bulk_export(self.conn, card_id=CARD_1, subject_count=200)

        rr_conn = self.db.open_session(
            T1, isolation_level=psycopg.IsolationLevel.REPEATABLE_READ
        )
        with self.assertRaises(ValueError):
            export_mod.export_card(
                rr_conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )

        non_ac = self.db.open_session(T1, autocommit=False)
        with self.assertRaises(ValueError):
            export_mod.export_card(
                non_ac,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )
        self.assertEqual(non_ac.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
        self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")

    # ── 4. Full dual-control lifecycle & negative witnesses ───────────

    def test_full_bulk_export_dual_control_lifecycle_and_single_use_replay(self):
        self.db.seed_events(
            T1,
            [_event_row(1, card_id=CARD_1, payload={"recipient_count": 200})],
        )
        req = _grant_bulk_export(
            self.conn,
            card_id=CARD_1,
            subject_count=200,
            first_actor_ref="dean-rivera",
            second_actor_ref="provost-chen",
        )
        bundle = export_mod.export_card(
            self.conn,
            tenant_id=T1,
            card_id=CARD_1,
            dual_control_request_id=req.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=30),
            executed_by_ref="dean-rivera",
        )
        self.assertEqual(len(bundle["events"]), 1)
        self.assertEqual(self.db.requests[req.request_id]["state"], "consumed")
        self.assertTrue(
            any(
                ev["payload"].get("act") == "consumed"
                and ev["payload"].get("request_id") == req.request_id
                for ev in self.db.staged_events
            )
        )

        # Replay of already-consumed grant refuses.
        with self.assertRaises(PermissionError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=35),
            )

    def test_shield_officer_countersign_succeeds_while_unauthorized_roles_refuse(self):
        self.db.seed_events(
            T1,
            [_event_row(1, card_id=CARD_1, payload={"recipient_count": 200})],
        )
        req_ok = _grant_bulk_export(
            self.conn,
            card_id=CARD_1,
            subject_count=200,
            first_actor_ref="dean-rivera",
            second_actor_ref="shield-officer",
        )
        bundle = export_mod.export_card(
            self.conn,
            tenant_id=T1,
            card_id=CARD_1,
            dual_control_request_id=req_ok.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=30),
        )
        self.assertEqual(len(bundle["events"]), 1)

        for bad_actor in ("shield-backup", "r-okafor", "ops-lead", "former-dean"):
            with self.subTest(bad_second=bad_actor):
                pending = _grant_bulk_export(
                    self.conn,
                    card_id=CARD_1,
                    subject_count=200,
                    second_actor_ref=None,
                )
                with self.assertRaises(PermissionError):
                    dc.countersign_dual_control(
                        self.conn,
                        tenant_id=T1,
                        request_id=pending.request_id,
                        expected_commitment=pending.action_commitment,
                        second_actor_ref=bad_actor,
                        reason="Attempted unauthorized countersign",
                        now=BASE_NOW + timedelta(seconds=10),
                    )

    def test_pending_expired_refused_revoked_mismatched_and_deactivated_grants_refuse(self):
        self.db.seed_events(
            T1,
            [_event_row(1, card_id=CARD_1, payload={"recipient_count": 200})],
        )

        # (a) Pending (single-signer) refuses
        pending = _grant_bulk_export(
            self.conn, card_id=CARD_1, subject_count=200, second_actor_ref=None
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=pending.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )

        # (b) Same-signer self-countersign refuses
        with self.assertRaises(PermissionError):
            dc.countersign_dual_control(
                self.conn,
                tenant_id=T1,
                request_id=pending.request_id,
                expected_commitment=pending.action_commitment,
                second_actor_ref="dean-rivera",
                reason="Self-sign attempt",
                now=BASE_NOW + timedelta(seconds=10),
            )

        # (c) Refused grant fails closed
        dc.refuse_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=pending.request_id,
            refused_by_ref="provost-chen",
            reason="Scope not justified",
            now=BASE_NOW + timedelta(seconds=15),
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=pending.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )

        # (d) Expired grant (exact boundary now == expires_at) refuses
        exp_req = _grant_bulk_export(
            self.conn, card_id=CARD_1, subject_count=200, ttl_seconds=60
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=exp_req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=60),
            )

        # (e) Revoked grant refuses
        rev_req = _grant_bulk_export(self.conn, card_id=CARD_1, subject_count=200)
        dc.revoke_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=rev_req.request_id,
            revoked_by_ref="dean-rivera",
            reason="Revoked before export",
            now=BASE_NOW + timedelta(seconds=20),
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=rev_req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=25),
            )

        # (f) Mismatched subject_count / card_id / cross-power grant refuses
        wrong_count = _grant_bulk_export(self.conn, card_id=CARD_1, subject_count=199)
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=wrong_count.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )
        wrong_card = _grant_bulk_export(self.conn, card_id=CARD_2, subject_count=200)
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=wrong_card.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )
        over_cap_req = dc.initiate_over_cap_send(
            self.conn,
            tenant_id=T1,
            notice_id=CARD_1,
            recipient_count=200,
            artifact_hash=hashlib.sha256(b"not-an-export").digest(),
            first_actor_ref="dean-rivera",
            reason="Over-cap send grant",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            self.conn,
            tenant_id=T1,
            request_id=over_cap_req.request_id,
            expected_commitment=over_cap_req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-sign send",
            now=BASE_NOW + timedelta(seconds=10),
        )
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=over_cap_req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )

        # (g) Signer deactivated after countersigning refuses live
        deact_req = _grant_bulk_export(
            self.conn,
            card_id=CARD_1,
            subject_count=200,
            first_actor_ref="dean-rivera",
            second_actor_ref="provost-chen",
        )
        self.db.set_active(T1, "provost-chen", False)
        try:
            with self.assertRaises(PermissionError):
                export_mod.export_card(
                    self.conn,
                    tenant_id=T1,
                    card_id=CARD_1,
                    dual_control_request_id=deact_req.request_id,
                    dual_control_now=BASE_NOW + timedelta(seconds=25),
                )
        finally:
            self.db.set_active(T1, "provost-chen", True)

        # (h) Inactive executor refuses
        exec_req = _grant_bulk_export(self.conn, card_id=CARD_1, subject_count=200)
        with self.assertRaises(PermissionError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=exec_req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=25),
                executed_by_ref="former-dean",
            )

    # ── 5. Scoped vs full-chain isolation & snapshot sum wiring ───────

    def test_export_card_scoped_isolated_and_cannot_replay_to_full_chain(self):
        self.db.seed_events(
            T1,
            [
                _event_row(1, card_id=CARD_1, payload={"recipient_count": 2}),
                _event_row(2, card_id=CARD_2, payload={"recipient_count": 200}),
            ],
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        scoped_small = export_mod.export_card_scoped(
            self.conn, tenant_id=T1, card_id=CARD_1
        )
        self.assertEqual([e["card_id"] for e in scoped_small["events"]], [CARD_1])

        with self.assertRaises(PermissionError):
            export_mod.export_card_scoped(self.conn, tenant_id=T1, card_id=CARD_2)

        scoped_req = _grant_bulk_export(
            self.conn, card_id=CARD_2, subject_count=200, scoped=True
        )
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_2,
                dual_control_request_id=scoped_req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )
        scoped_big = export_mod.export_card_scoped(
            self.conn,
            tenant_id=T1,
            card_id=CARD_2,
            dual_control_request_id=scoped_req.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=20),
        )
        self.assertEqual([e["card_id"] for e in scoped_big["events"]], [CARD_2])
        self.assertEqual(self.db.requests[scoped_req.request_id]["state"], "consumed")

    def test_snapshot_subject_sum_additive_across_cards_and_negative_fails_closed(self):
        self.db.seed_events(
            T1,
            [
                _event_row(1, card_id=CARD_1, payload={}),
                _event_row(2, card_id=CARD_2, payload={}),
            ],
        )
        self.db.fake_card_recipients[(T1, CARD_1)] = 80
        self.db.fake_card_recipients[(T1, CARD_2)] = 85

        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
        scoped = export_mod.export_card_scoped(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual([e["card_id"] for e in scoped["events"]], [CARD_1])

        # Negative impact_snapshot fails closed on both full-chain and scoped exports.
        self.db.fake_card_recipients[(T1, CARD_2)] = -50
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
        with self.assertRaises(PermissionError):
            export_mod.export_card_scoped(self.conn, tenant_id=T1, card_id=CARD_2)

    # ── 6. In-tx FOR UPDATE + post-lock clock_timestamp() ─────────────

    def test_in_tx_for_update_precedes_clock_timestamp_and_honors_post_lock_expiry(self):
        self.db.seed_events(
            T1,
            [_event_row(1, card_id=CARD_1, payload={"recipient_count": 200})],
        )
        req = _grant_bulk_export(self.conn, card_id=CARD_1, subject_count=200, ttl_seconds=60)
        self.db.clock_now = BASE_NOW + timedelta(seconds=25)
        self.db.clock_calls.clear()
        self.db.executed_sql.clear()

        bundle = export_mod.export_card(
            self.conn,
            tenant_id=T1,
            card_id=CARD_1,
            dual_control_request_id=req.request_id,
        )
        self.assertEqual(len(bundle["events"]), 1)
        self.assertEqual(len(self.db.clock_calls), 1)
        tx_depth, had_lock = self.db.clock_calls[0]
        self.assertGreaterEqual(tx_depth, 1)
        self.assertTrue(had_lock)
        idx_for_update = next(
            i
            for i, s in enumerate(self.db.executed_sql)
            if "FROM spine.dual_control_requests" in s and "FOR UPDATE" in s
        )
        idx_clock = next(
            i
            for i, s in enumerate(self.db.executed_sql)
            if s.upper() == "SELECT CLOCK_TIMESTAMP()"
        )
        self.assertLess(idx_for_update, idx_clock)

        # If clock advances to expires_at while acquiring FOR UPDATE, export refuses.
        req_exp = _grant_bulk_export(
            self.conn, card_id=CARD_1, subject_count=200, ttl_seconds=60
        )
        self.db.clock_now = BASE_NOW + timedelta(seconds=60)
        with self.assertRaises(PermissionError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=req_exp.request_id,
            )
        self.assertEqual(self.db.requests[req_exp.request_id]["state"], "countersigned")

        # Missing or non-datetime clock_timestamp() fails closed without consuming.
        for bad_clock in (None, "2026-12-15T16:00:00Z"):
            with self.subTest(bad_clock=bad_clock):
                self.db.clock_now = bad_clock
                with self.assertRaises((PermissionError, ValueError, TypeError, IndexError)):
                    export_mod.export_card(
                        self.conn,
                        tenant_id=T1,
                        card_id=CARD_1,
                        dual_control_request_id=req_exp.request_id,
                    )
        self.assertEqual(self.db.requests[req_exp.request_id]["state"], "countersigned")

    # ── 7. Bounded exact active bulk-export ceremony exclusion wiring ─

    def test_active_ceremony_folded_rows_excluded_bounded_and_exact_per_request(self):
        base_rows = [
            _event_row(
                i + 1,
                card_id=CARD_1,
                literal="delivery.endpoint_suppressed",
                payload={"member_ref": f"stu-{i:04d}"},
            )
            for i in range(155)
        ]
        self.db.seed_events(T1, base_rows)
        plan = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan["subject_count"], 155)

        req = _grant_bulk_export(
            self.conn,
            card_id=CARD_1,
            subject_count=155,
            first_actor_ref="dean-rivera",
            second_actor_ref="shield-officer",
        )
        folded_rows = list(base_rows) + [
            _event_row(
                156,
                card_id=None,
                literal="access.holder_registered",
                actor_type="human",
                actor_ref="dean-rivera",
                payload={
                    "scope": "dual_control",
                    "act": "initiated",
                    "request_id": req.request_id,
                    "power_kind": "bulk_person_export",
                    "target_ref": plan["export_scope"],
                    "state": "pending",
                },
            ),
            _event_row(
                157,
                card_id=None,
                literal="access.holder_registered",
                actor_type="human",
                actor_ref="shield-officer",
                payload={
                    "scope": "dual_control",
                    "act": "countersigned",
                    "request_id": req.request_id,
                    "power_kind": "bulk_person_export",
                    "target_ref": plan["export_scope"],
                    "state": "countersigned",
                },
            ),
        ]
        self.db.seed_events(T1, folded_rows)

        # Ungranted export still refuses (157 > 150).
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Active req excludes ONLY its own initiated+countersigned pair -> 155 matches.
        bundle = export_mod.export_card(
            self.conn,
            tenant_id=T1,
            card_id=CARD_1,
            dual_control_request_id=req.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=20),
        )
        self.assertEqual(len(bundle["events"]), 157)
        self.assertEqual(self.db.requests[req.request_id]["state"], "consumed")

        # Anti-evasion: wrong target_ref, missing act, or flood > 1/act stay unexcluded!
        req_155 = _grant_bulk_export(self.conn, card_id=CARD_1, subject_count=155)
        rows_wrong_target = list(base_rows) + [
            _event_row(
                156,
                card_id=None,
                literal="access.holder_registered",
                actor_type="human",
                actor_ref="dean-rivera",
                payload={
                    "scope": "dual_control",
                    "act": "initiated",
                    "request_id": req_155.request_id,
                    "power_kind": "bulk_person_export",
                    "target_ref": export_mod.export_scope_for_card(CARD_2, scoped=False),
                },
            ),
        ]
        self.db.seed_events(T1, rows_wrong_target)
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=req_155.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )
        self.assertEqual(self.db.requests[req_155.request_id]["state"], "countersigned")

        # Bogus request_id cannot drop subject_count <= threshold to bypass dual control.
        bogus_req = "00000000-0000-4000-8000-00000000dead"
        crafted = [_event_row(1, card_id=CARD_1, payload={})] + [
            _event_row(
                i + 2,
                card_id=None,
                literal="access.holder_registered",
                actor_type="human",
                actor_ref=f"fake-signer-{i:04d}",
                payload={
                    "scope": "dual_control",
                    "act": "initiated",
                    "request_id": bogus_req,
                    "power_kind": "bulk_person_export",
                    "target_ref": plan["export_scope"],
                },
            )
            for i in range(200)
        ]
        self.db.seed_events(T1, crafted)
        with self.assertRaises((ValueError, PermissionError)):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=bogus_req,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )

    # ── 8. Snapshot-notice lineage wiring in _read_export_snapshot ────

    def test_snapshot_notice_lineage_wired_for_production_compose_send_and_reassess(self):
        snap_1 = "00000000-0000-4000-8000-00000000a201"
        snap_2 = "00000000-0000-4000-8000-00000000a202"
        notice_1 = "00000000-0000-4000-8000-00000000b201"
        notice_2 = "00000000-0000-4000-8000-00000000b202"
        approval_1 = "00000000-0000-4000-8000-00000000c201"

        self.db.fake_snapshot_notice_links[T1] = [(CARD_1, snap_1, notice_1)]
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    literal="impact.assessed",
                    payload={"snapshot_id": snap_1, "recipient_count": 80},
                ),
                _event_row(
                    2,
                    card_id=CARD_1,
                    literal="notice.drafted",
                    payload={"notice_id": notice_1, "audience_idx": 0},
                ),
                _event_row(
                    3,
                    card_id=CARD_1,
                    literal="notice.approved",
                    actor_type="human",
                    actor_ref="dean-rivera",
                    payload={"notice_id": notice_1, "approval_id": approval_1},
                ),
                _event_row(
                    4,
                    card_id=CARD_1,
                    literal="notice.dispatched",
                    payload={
                        "notice_id": notice_1,
                        "signed_count": 80,
                        "recipient_count": 80,
                        "withdrawn_count": 0,
                    },
                ),
                _event_row(
                    5,
                    card_id=CARD_1,
                    literal="impact.assessed",
                    payload={"snapshot_id": snap_2, "recipient_count": 80},
                ),
                _event_row(
                    6,
                    card_id=CARD_1,
                    literal="impact.reassessed",
                    payload={
                        "notice_id": notice_1,
                        "snapshot_id": snap_2,
                        "previous_count": 80,
                        "recipient_count": 80,
                    },
                ),
            ],
        )
        plan = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan["subject_count"], 80)
        self.assertFalse(plan["requires_dual_control"])
        self.assertGreaterEqual(self.db.notice_link_queries, 1)
        bundle = export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(len(bundle["events"]), 6)

        # Shared-snapshot bridge across 2 distinct notices stays additive -> 160 refused.
        self.db.fake_snapshot_notice_links[T1] = [
            (CARD_1, snap_1, notice_1),
            (CARD_1, snap_1, notice_2),
        ]
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    literal="impact.assessed",
                    payload={"snapshot_id": snap_1, "recipient_count": 80},
                ),
                _event_row(
                    2,
                    card_id=CARD_1,
                    literal="notice.dispatched",
                    payload={"notice_id": notice_1, "recipient_count": 80},
                ),
                _event_row(
                    3,
                    card_id=CARD_1,
                    literal="notice.dispatched",
                    payload={"notice_id": notice_2, "recipient_count": 80},
                ),
            ],
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    # ── 9. Thin-delegation, zero-bypass, AST & terminal coexistence ───

    def test_export_py_imports_export_subjects_has_zero_bypass_and_no_human_literal(self):
        # Delegated symbols come directly from export_subjects (zero duplication).
        self.assertIs(export_mod.EXPORT_QUERY_HASH_DOMAIN, subjects_mod.EXPORT_QUERY_HASH_DOMAIN)
        self.assertIs(export_mod.export_scope_for_card, subjects_mod.export_scope_for_card)
        self.assertIs(export_mod.compute_export_query_hash, subjects_mod.compute_export_query_hash)
        self.assertIs(export_mod.estimate_exported_subjects, subjects_mod.estimate_exported_subjects)

        # Public export entry points carry zero dual-control bypass knobs.
        for fn in (export_mod.export_card, export_mod.export_card_scoped):
            self.assertEqual(
                set(inspect.signature(fn).parameters),
                {
                    "conn",
                    "tenant_id",
                    "card_id",
                    "dual_control_request_id",
                    "dual_control_now",
                    "dual_control_zone",
                    "executed_by_ref",
                },
            )

        # AST guard: export.py never spells the person actor-type literal.
        tree = ast.parse(EXPORT_PY.read_text(encoding="utf-8"))
        forbidden = "hu" + "man"
        hits = [
            node.lineno
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and node.value == forbidden
        ]
        self.assertEqual(hits, [])
        # AST guard: subject-counting engine is not duplicated in export.py.
        defined_fns = {
            node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)
        }
        self.assertNotIn("_scan_event_payload", defined_fns)
        self.assertNotIn("estimate_exported_subjects", defined_fns)
        self.assertNotIn("_build_snapshot_notice_lineage", defined_fns)

    def test_worker_terminal_seals_over_cap_campus_while_export_card_refuses(self):
        self.db.fake_card_recipients[(T1, CARD_1)] = 80
        self.db.fake_card_recipients[(T1, CARD_2)] = 80
        self.db.seed_events(
            T1,
            [
                _event_row(1, card_id=CARD_1, payload={"recipient_count": 80}),
                _event_row(2, card_id=CARD_2, payload={"recipient_count": 80}),
            ],
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        orig_execute = _ExportFakeCursor.execute

        def _term_execute(cur_self, sql: str, params=None):
            norm = " ".join(sql.split())
            if norm.startswith("SELECT card_id::text, base FROM spine.cards"):
                cur_self._idx = 0
                cur_self._rows = [(CARD_1, "resolved_pending_proof")]
                return
            return orig_execute(cur_self, sql, params)

        committed: list[tuple[str, str, dict]] = []

        def _fake_commit(conn, tid, cid, action, payload_fn, **kw):
            committed.append((cid, action, payload_fn(None)))

        tsa_dir = tempfile.mkdtemp(prefix="libration-p3-dc-")
        self.addCleanup(shutil.rmtree, tsa_dir, True)
        _generate_local_tsa(tsa_dir)
        ca_pem = pathlib.Path(tsa_dir, "ca.crt").read_bytes()
        with (
            patch.object(_ExportFakeCursor, "execute", _term_execute),
            patch.object(worker_mod, "complete_recalls", return_value=0),
            patch.object(worker_mod, "_corrected", return_value={}),
            patch.object(worker_mod, "_verdict_errors", return_value=[]),
            patch.object(
                worker_mod.ride_back, "terminal_close_candidates", return_value={}
            ),
            patch.object(worker_mod, "_current_machine_selection", return_value=None),
            patch.object(worker_mod, "_checkpoint_over", return_value="cp-over-cap"),
            patch.object(
                export_mod,
                "verify_export",
                return_value=VerifyResult(True, None, "GREEN"),
            ),
            patch.object(worker_mod, "commit_action", side_effect=_fake_commit),
            patch.object(worker_mod, "_seal", return_value={}),
        ):
            out = worker_mod._terminal(
                self.conn,
                tenant_id=T1,
                sign=lambda q: q,
                trusted_ca_pem=ca_pem,
            )
        self.assertEqual(out["resolved"], 1)
        self.assertEqual(out["held"], [])
        self.assertEqual(len(committed), 1)
        self.assertEqual(committed[0][0], CARD_1)
        self.assertEqual(committed[0][1], "seal_proof")
        self.assertEqual(len(committed[0][2]["export_sha256"]), 64)

    # ── 10. Console API HTTP 403 mapping & flat-404 preservation ──────

    def test_console_export_route_returns_403_not_500_and_preserves_flat_404(self):
        op_id = "00000000-0000-4000-8000-000000009999"
        absent_card = "99999999-9999-4999-8999-999999999999"
        self.db.seed_events(
            T1,
            [
                _event_row(
                    i + 1,
                    card_id=CARD_1,
                    payload={"member_ref": f"route-student-{i:04d}@example.edu"},
                )
                for i in range(160)
            ],
        )

        class _CtxConn:
            def __init__(self, inner):
                self._inner = inner

            def __enter__(self):
                return self._inner

            def __exit__(self, *exc):
                return False

        directory = MagicMock()
        directory.info = None
        dir_cur = directory.cursor.return_value.__enter__.return_value
        dir_cur.fetchone.side_effect = lambda: (
            (op_id, "dc-dean", "Dean Rivera", "Fictional Campus")
            if dir_cur.execute.call_args.args[0].startswith("SELECT o.operator_id")
            else None
            if "operator_session_ends" in dir_cur.execute.call_args.args[0]
            else (False,)
            if "FROM spine.operator_roles" in dir_cur.execute.call_args.args[0]
            else (T1,)
        )

        with (
            patch.object(
                console_api_mod, "_conn", side_effect=lambda: _CtxConn(self.conn)
            ),
            patch.object(session_mod, "_conn") as sess_conn,
            patch.dict(
                os.environ,
                {
                    "SPINE_TENANT_ID": T1,
                    "SPINE_DATABASE_URL": "fictional-db",
                    "SPINE_SESSION_SECRET": "fictional-test-seed",
                },
            ),
        ):
            sess_conn.return_value.__enter__.return_value = directory
            with TestClient(api_app_mod.app, raise_server_exceptions=True) as client:
                client.cookies.set(
                    session_mod.SESSION_COOKIE,
                    session_mod.mint_token(op_id, T1),
                )
                r_403 = client.get(f"/api/console/cards/{CARD_1}/export")
                self.assertEqual(r_403.status_code, 403, r_403.text)
                self.assertIn("dual-control", r_403.json()["detail"])
                self.assertNotIn("route-student-", r_403.text)
                self.assertNotIn("@example.edu", r_403.text)
                self.assertEqual(self.db.staged_events, [])

                r_404 = client.get(f"/api/console/cards/{absent_card}/export")
                self.assertEqual(r_404.status_code, 404, r_404.text)
                self.assertEqual(r_404.json()["detail"], console_api_mod._FLAT_MISS)
                self.assertEqual(self.db.staged_events, [])

    # ── 11. Local Attacker R1 cures ([P1] snapshot conn guards, [P2] clock/tz) ─

    def test_attacker_p1_closed_broken_and_bool_transaction_status_refuse_fail_closed(self):
        self.db.seed_events(T1, [_event_row(1, card_id=CARD_1, payload={})])

        # (a) closed=True and broken=True refuse cleanly on export_card, plan_bulk_export,
        #     export_card_scoped, AND verify_export_for_terminal_seal with caller-accurate text.
        for attr in ("closed", "broken"):
            with self.subTest(flag=attr):
                bad_conn = self.db.open_session(T1)
                setattr(bad_conn, attr, True)
                with self.assertRaises(RuntimeError) as ctx_exp:
                    export_mod.export_card(bad_conn, tenant_id=T1, card_id=CARD_1)
                self.assertIn("proof export refused", str(ctx_exp.exception))
                with self.assertRaises(RuntimeError):
                    export_mod.plan_bulk_export(bad_conn, tenant_id=T1, card_id=CARD_1)
                with self.assertRaises(RuntimeError):
                    export_mod.export_card_scoped(bad_conn, tenant_id=T1, card_id=CARD_1)
                with self.assertRaises(RuntimeError) as ctx_term:
                    export_mod.verify_export_for_terminal_seal(
                        bad_conn,
                        tenant_id=T1,
                        card_id=CARD_1,
                        trusted_ca_pem=b"fictional-ca",
                    )
                self.assertIn("terminal seal verification refused", str(ctx_term.exception))

        # (b) MagicMock without explicit closed/broken=True still works (not truthy-trapped),
        #     both when info is None and when info is a default MagicMock.
        mock_conn = MagicMock()
        mock_conn.info = None
        self.assertFalse(export_mod._can_open_readonly_snapshot(mock_conn))
        mock_conn_default_info = MagicMock()
        self.assertFalse(export_mod._can_open_readonly_snapshot(mock_conn_default_info))

        # (c) int closed=1 / broken=1 (libpq/psycopg2 style) also refuse fail-closed.
        for attr in ("closed", "broken"):
            with self.subTest(int_flag=attr):
                bad_int_conn = self.db.open_session(T1)
                setattr(bad_int_conn, attr, 1)
                with self.assertRaises(RuntimeError) as ctx_i:
                    export_mod.export_card(bad_int_conn, tenant_id=T1, card_id=CARD_1)
                self.assertIn("proof export refused", str(ctx_i.exception))
                with self.assertRaises(RuntimeError) as ctx_it:
                    export_mod.verify_export_for_terminal_seal(
                        bad_int_conn,
                        tenant_id=T1,
                        card_id=CARD_1,
                        trusted_ca_pem=b"fictional-ca",
                    )
                self.assertIn("terminal seal verification refused", str(ctx_it.exception))

        # (d) bool False/True and raw numeric values (0, 2, 0.0, 2.0) that compare ==
        #     to IntEnum TransactionStatus.IDLE/INTRANS MUST refuse with RuntimeError!
        for bad_status in (False, True, 0, 2, 0.0, 2.0):
            with self.subTest(transaction_status=repr(bad_status)):
                conn_bad = self.db.open_session(T1)
                conn_bad.info = SimpleNamespace(transaction_status=bad_status)
                with self.assertRaises(RuntimeError) as ctx_b:
                    export_mod.export_card(conn_bad, tenant_id=T1, card_id=CARD_1)
                self.assertIn("proof export refused", str(ctx_b.exception))
                with self.assertRaises(RuntimeError) as ctx_bt:
                    export_mod.verify_export_for_terminal_seal(
                        conn_bad,
                        tenant_id=T1,
                        card_id=CARD_1,
                        trusted_ca_pem=b"fictional-ca",
                    )
                self.assertIn("terminal seal verification refused", str(ctx_bt.exception))

    def test_attacker_p2_empty_clock_row_and_bad_tzinfo_fail_closed_cleanly(self):
        class _BadTZ(tzinfo):
            def utcoffset(self, dt):
                return "not-a-timedelta"  # type: ignore[return-value]

            def dst(self, dt):
                return timedelta(0)

            def tzname(self, dt):
                return "BAD"

        self.db.seed_events(
            T1, [_event_row(1, card_id=CARD_1, payload={"recipient_count": 200})]
        )
        req = _grant_bulk_export(self.conn, card_id=CARD_1, subject_count=200)

        # (a) BadTZ on dual_control_now raises ValueError after tenancy check
        #     with zero table reads (never uncaught TypeError).
        bad_now = datetime(2026, 12, 15, 16, 0, 0, tzinfo=_BadTZ())
        sql_before = len(self.db.executed_sql)
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=req.request_id,
                dual_control_now=bad_now,
            )
        with self.assertRaises(ValueError):
            export_mod.export_card_scoped(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=req.request_id,
                dual_control_now=bad_now,
            )
        self.assertTrue(
            all(
                s in (
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY",
                    "SELECT spine.current_tenant()",
                )
                for s in self.db.executed_sql[sql_before:]
            ),
            f"unexpected table read on BadTZ: {self.db.executed_sql[sql_before:]}",
        )

        # (b) Empty tuple (), non-tuple, and BadTZ from clock_timestamp() all fail
        #     closed inside dual_control._consume_dual_control_in_tx without consuming.
        try:
            for bad_row in (
                (),
                "not-a-row",
                (bad_now,),
            ):
                with self.subTest(bad_row=repr(bad_row)):
                    self.db.clock_raw_row = bad_row
                    with self.assertRaises(
                        (PermissionError, ValueError, TypeError, IndexError)
                    ):
                        export_mod.export_card(
                            self.conn,
                            tenant_id=T1,
                            card_id=CARD_1,
                            dual_control_request_id=req.request_id,
                        )
        finally:
            self.db.clock_raw_row = None
        self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")

    # ── 12. Side-Kick R1 cures ([P1-1] post-all-locks clock, [P1-2] ordering) ─

    def test_sk_r1_p1_1_clock_timestamp_runs_strictly_after_operator_and_role_locks(self):
        self.db.seed_events(
            T1, [_event_row(1, card_id=CARD_1, payload={"recipient_count": 200})]
        )

        # (a) Exact SQL lock ordering when dual_control_now=None:
        #     dual_control_requests FOR UPDATE < operators FOR SHARE <
        #     LOCK TABLE spine.operator_roles IN SHARE MODE < SELECT clock_timestamp()
        req_ok = _grant_bulk_export(
            self.conn, card_id=CARD_1, subject_count=200, ttl_seconds=60
        )
        self.db.clock_now = BASE_NOW + timedelta(seconds=25)
        self.db.executed_sql.clear()
        bundle = export_mod.export_card(
            self.conn,
            tenant_id=T1,
            card_id=CARD_1,
            dual_control_request_id=req_ok.request_id,
        )
        self.assertEqual(len(bundle["events"]), 1)
        self.assertEqual(self.db.requests[req_ok.request_id]["state"], "consumed")

        idx_dcr = next(
            i
            for i, s in enumerate(self.db.executed_sql)
            if "FROM spine.dual_control_requests" in s and "FOR UPDATE" in s
        )
        idx_ops = next(
            i
            for i, s in enumerate(self.db.executed_sql)
            if "FROM spine.operators" in s and "FOR SHARE" in s
        )
        idx_roles = next(
            i
            for i, s in enumerate(self.db.executed_sql)
            if s == "LOCK TABLE spine.operator_roles IN SHARE MODE"
        )
        idx_clock = next(
            i
            for i, s in enumerate(self.db.executed_sql)
            if s.upper() == "SELECT CLOCK_TIMESTAMP()"
        )
        self.assertLess(idx_dcr, idx_ops)
        self.assertLess(idx_ops, idx_roles)
        self.assertLess(
            idx_roles,
            idx_clock,
            "SELECT clock_timestamp() must run strictly AFTER operator_roles SHARE lock",
        )

        # (b) Simulated role-lock contention: grant is valid at dual_control_requests
        #     FOR UPDATE (T+25s < T+60s), but clock advances to T+60s (expires_at)
        #     while waiting on LOCK TABLE spine.operator_roles IN SHARE MODE.
        #     Export MUST refuse with PermissionError and leave the grant unconsumed!
        req_race = _grant_bulk_export(
            self.conn, card_id=CARD_1, subject_count=200, ttl_seconds=60
        )
        self.db.clock_now = BASE_NOW + timedelta(seconds=25)

        def _advance_past_expiry() -> None:
            self.db.clock_now = BASE_NOW + timedelta(seconds=60)

        self.db.on_operator_roles_lock = _advance_past_expiry
        try:
            with self.assertRaises(PermissionError):
                export_mod.export_card(
                    self.conn,
                    tenant_id=T1,
                    card_id=CARD_1,
                    dual_control_request_id=req_race.request_id,
                )
        finally:
            self.db.on_operator_roles_lock = None
        self.assertEqual(
            self.db.requests[req_race.request_id]["state"], "countersigned"
        )

    def test_sk_r1_p1_2_tenancy_and_conn_health_precede_secondary_arg_validation(self):
        self.db.seed_events(T1, [_event_row(1, card_id=CARD_1, payload={})])

        # (a) All 6 wrong-tenant + invalid secondary arg cases MUST refuse with
        #     assert_session_tenant ("different campus"), NEVER secondary arg ValueError,
        #     and must execute zero table reads and leave conn IDLE.
        wrong_cases = [
            (
                "plan_bad_card",
                lambda c: export_mod.plan_bulk_export(c, tenant_id=T1, card_id="not-a-uuid"),
            ),
            (
                "plan_bad_scoped",
                lambda c: export_mod.plan_bulk_export(
                    c, tenant_id=T1, card_id=CARD_1, scoped=1  # type: ignore[arg-type]
                ),
            ),
            (
                "export_bad_card",
                lambda c: export_mod.export_card(c, tenant_id=T1, card_id="not-a-uuid"),
            ),
            (
                "export_bad_zone",
                lambda c: export_mod.export_card(
                    c, tenant_id=T1, card_id=CARD_1, dual_control_zone="north"
                ),
            ),
            (
                "scoped_bad_card",
                lambda c: export_mod.export_card_scoped(
                    c, tenant_id=T1, card_id="not-a-uuid"
                ),
            ),
            (
                "scoped_bad_req",
                lambda c: export_mod.export_card_scoped(
                    c, tenant_id=T1, card_id=CARD_1, dual_control_request_id="bad-req"
                ),
            ),
        ]
        for label, fn in wrong_cases:
            with self.subTest(wrong_tenant_case=label):
                wrong_conn = self.db.open_session(T2, autocommit=False)
                sql_before = len(self.db.executed_sql)
                with self.assertRaises(ValueError) as ctx:
                    fn(wrong_conn)
                self.assertIn("different campus", str(ctx.exception))
                self.assertEqual(
                    set(self.db.executed_sql[sql_before:]),
                    {
                        "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY",
                        "SELECT spine.current_tenant()",
                    },
                )
                self.assertEqual(
                    wrong_conn.info.transaction_status,
                    psycopg.pq.TransactionStatus.IDLE,
                )

        # (b) All 3 INERROR + invalid secondary arg cases MUST raise RuntimeError
        #     immediately with zero SQL executed.
        inerror_cases = [
            (
                "plan_inerror",
                lambda c: export_mod.plan_bulk_export(
                    c, tenant_id=T1, card_id="not-a-uuid", scoped=1  # type: ignore[arg-type]
                ),
            ),
            (
                "export_inerror",
                lambda c: export_mod.export_card(
                    c, tenant_id=T1, card_id="not-a-uuid", dual_control_zone="north"
                ),
            ),
            (
                "scoped_inerror",
                lambda c: export_mod.export_card_scoped(
                    c, tenant_id=T1, card_id="not-a-uuid", dual_control_request_id="bad-req"
                ),
            ),
        ]
        for label, fn in inerror_cases:
            with self.subTest(inerror_case=label):
                inerror_conn = self.db.open_session(T1)
                inerror_conn.info = SimpleNamespace(
                    transaction_status=psycopg.pq.TransactionStatus.INERROR
                )
                sql_before = len(self.db.executed_sql)
                with self.assertRaises(RuntimeError) as ctx:
                    fn(inerror_conn)
                self.assertIn("proof export refused", str(ctx.exception))
                self.assertEqual(len(self.db.executed_sql), sql_before)


if __name__ == "__main__":
    unittest.main()
