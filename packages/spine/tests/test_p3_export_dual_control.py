"""Phase 3 [P0] Bulk-Export Two-Human Dual Control — zero-DB unit & contract tests.

Drives `packages.spine.proof.export` (`export_card`, `export_card_scoped`,
`plan_bulk_export`, `estimate_exported_subjects`, `compute_export_query_hash`)
through its public entry points with an explicit injected clock and an in-memory
database double implementing `spine.events`, `spine.card_merkle`,
`spine.checkpoints`, `spine.impact_snapshots`, `spine.send_policy`,
`spine.operators`, `spine.operator_roles`, `spine.dual_control_requests`,
`spine.event_staging`, and `spine.current_tenant()`.

Covers:
  - Under-threshold exports (exact boundary `== cap`) succeed without dual control
    and never consume an unneeded grant.
  - Over-threshold exports (`> cap`, including `cap == 0`) fail closed with
    `PermissionError` and zero PII in refusal text.
  - [P0-1] Actor-type fail-closed witnesses: `"human"`, `"operator"`, `"admin"`,
    `None`, `""`, case/whitespace variants, `str` subclasses claiming
    `"system_job"` or `"ai_run"`, and blank/anonymous non-machine actors all
    count as subjects and require dual control; ONLY exact
    `type(actor_type) is str and actor_type in ("ai_run", "system_job")` is
    exempt for `actor_ref` (while payload person refs/counts are ALWAYS counted).
  - [P1-2] Additive `event_subject_sum` split-row threshold evasion witnesses:
    splitting subjects across multiple events, multiple cards, `card_id=None`,
    nested lists/dicts, multiple count keys, or `impact_snapshots` cannot
    undercount below threshold; malformed counts and cyclic/over-deep payloads
    fail closed with `PermissionError`.
  - Missing/malformed `spine.send_policy` (`blast_radius_cap`) fails closed.
  - Eager input validation (`dual_control_zone`, `dual_control_now`,
    `dual_control_request_id`, `executed_by_ref`), `assert_session_tenant`,
    `REPEATABLE READ READ ONLY` snapshot isolation on read + live `READ COMMITTED`
    re-verification on consumption, and zero wasted grant consumption on missing
    cards or unanchored tenants.
  - Full dual-control lifecycle on `export_card` & `export_card_scoped` plus
    replay, pending, self-sign, expired, refused, revoked, cross-card,
    cross-mode (`card_scoped` vs `card`), cross-power, deactivated-signer,
    revoked-role, and unauthorized-role (`shield_backup`, `on_call`, zoned
    `approver`) refusal witnesses.
"""
from __future__ import annotations

import ast
import base64
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import inspect
import json
import os
import pathlib
import sys
from types import MappingProxyType
import unittest
from unittest.mock import DEFAULT, MagicMock, patch
from uuid import UUID

from fastapi.testclient import TestClient
import psycopg  # noqa: E402
from packages.spine import dual_control as dc  # noqa: E402
from packages.spine import worker as worker_mod  # noqa: E402
from packages.spine.api import app as api_app_mod  # noqa: E402
from packages.spine.api import console_api as console_api_mod  # noqa: E402
from packages.spine.api import session as session_mod  # noqa: E402
from packages.spine.proof import export as export_mod  # noqa: E402
from packages.spine.proof.verify import VerifyResult  # noqa: E402
from packages.spine.store.anchor import tenant_root  # noqa: E402
from packages.spine.store.merkle import leaf_hash, merkle_root  # noqa: E402
from packages.spine.tests.test_p3_two_human_dual_control import (  # noqa: E402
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
    """Adversarial `str` subclass claiming to be a machine actor type."""


class _ExportFakeDB(_FakeDB):
    """Extends `_FakeDB` with per-card `impact_snapshots`, `card_merkle`,
    valid Merkle/tenant `checkpoints`, `clock_timestamp()`, and transaction
    isolation tracking for `export_card` / `export_card_scoped`."""

    def __init__(self) -> None:
        super().__init__()
        self.add_operator(T1, "shield-backup", active=True)
        self.add_role(T1, "shield-backup", "shield_backup", None)
        self.fake_merkle: dict[str, list[tuple]] = {}
        self.fake_checkpoints: dict[str, list[tuple]] = {}
        self.fake_snapshot_notice_links: dict[str, list[tuple[str, str, str]]] = {}
        self.clock_now: datetime = BASE_NOW + timedelta(seconds=30)
        self.clock_calls: list[tuple[int, bool]] = []
        self.readonly_snapshot_count: int = 0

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


class _ExportFakeConn(_FakeConn):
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
            self._rows = [(self.conn.db.clock_now,)]
            return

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
                cnt for (tid, _cid), cnt in self.conn.db.fake_card_recipients.items()
                if tid == t_id
            ]
            tenant_sum = sum(vals)
            has_neg = any(v < 0 for v in vals)
            self._rows = [(tenant_sum, has_neg)]
            return

        if "FROM spine.notices n JOIN spine.approvals a" in norm:
            t_id = params[0]
            rows = list(self.conn.db.fake_snapshot_notice_links.get(t_id, []))
            if "AND n.card_id = %s" in norm:
                c_id = str(params[1])
                rows = [r for r in rows if str(r[0]) == c_id]
            self._rows = rows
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


class ExportDualControlUnitTests(unittest.TestCase):
    def setUp(self) -> None:
        self.db = _ExportFakeDB()
        self.conn = self.db.open_session(T1)

    # ── 1. Threshold boundary & under-threshold preservation ───────────

    def test_under_threshold_and_exact_cap_pass_without_dual_control(self):
        # Exactly 150 distinct named subjects == cap (150): allowed without grant.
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
        bundle = export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(len(bundle["events"]), 150)
        self.assertGreaterEqual(self.db.readonly_snapshot_count, 1)

        # Even if a valid grant id is supplied on an under-threshold export,
        # it is NOT unnecessarily consumed.
        req = _grant_bulk_export(self.conn, card_id=CARD_1, subject_count=150)
        bundle2 = export_mod.export_card(
            self.conn,
            tenant_id=T1,
            card_id=CARD_1,
            dual_control_request_id=req.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=20),
        )
        self.assertEqual(len(bundle2["events"]), 150)
        self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")

    def test_over_threshold_exact_boundary_refuses_fail_closed_with_zero_pii(self):
        rows = [
            _event_row(
                i + 1,
                literal="delivery.endpoint_suppressed",
                actor_type="system_job",
                actor_ref="send-worker",
                payload={"member_ref": f"secret-student-{i:04d}@example.edu"},
            )
            for i in range(151)
        ]
        self.db.seed_events(T1, rows)
        with self.assertRaises(PermissionError) as ctx:
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
        msg = str(ctx.exception)
        self.assertNotIn("secret-student", msg)
        self.assertNotIn("@example.edu", msg)
        self.assertIn("dual_control_request_id", msg)

    def test_zero_cap_requires_dual_control_for_single_subject(self):
        self.db.blast_radius_cap = 0
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    actor_type="system_job",
                    actor_ref="send-worker",
                    payload={"member_ref": "stu-single-0001"},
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

    # ── 2. [P0-1] Actor-type fail-closed witnesses ─────────────────────

    def test_p0_1_actor_type_fail_closed_across_all_non_machine_types(self):
        adversarial_types = [
            ("human", "human"),
            ("operator", "operator"),
            ("admin", "admin"),
            ("none", None),
            ("empty", ""),
            ("upper_system_job", "SYSTEM_JOB"),
            ("padded_system_job", "system_job "),
            ("str_subclass_system_job", _SpoofStr("system_job")),
            ("str_subclass_ai_run", _SpoofStr("ai_run")),
            ("int_actor_type", 42),
        ]
        for label, bad_type in adversarial_types:
            with self.subTest(actor_type=label):
                rows = [
                    _event_row(
                        i + 1,
                        actor_type=bad_type,
                        actor_ref=f"actor-{i:04d}",
                        payload={"note": "no payload member_ref"},
                    )
                    for i in range(151)
                ]
                self.db.seed_events(T1, rows)
                with self.assertRaises(PermissionError):
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    def test_p0_1_blank_and_anonymous_non_machine_actors_fail_closed(self):
        for label, actor_ref in (
            ("empty_ref", ""),
            ("whitespace_ref", "   "),
            ("none_ref", None),
            ("anonymous_ref", "anonymous"),
            ("anonymous_upper", "ANONYMOUS"),
        ):
            with self.subTest(actor_ref=label):
                rows = [
                    _event_row(
                        i + 1,
                        actor_type="human",
                        actor_ref=actor_ref,
                        payload={},
                    )
                    for i in range(151)
                ]
                self.db.seed_events(T1, rows)
                with self.assertRaises(PermissionError):
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    def test_p0_1_exact_machine_actor_types_without_person_payload_pass(self):
        for machine_type in ("system_job", "ai_run"):
            with self.subTest(machine_type=machine_type):
                rows = [
                    _event_row(
                        i + 1,
                        actor_type=machine_type,
                        actor_ref=f"worker-{i:04d}",
                        payload={"phase": "heartbeat", "seq_marker": i},
                    )
                    for i in range(180)
                ]
                self.db.seed_events(T1, rows)
                bundle = export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
                self.assertEqual(len(bundle["events"]), 180)

    def test_p0_1_machine_actor_with_person_payload_still_requires_dual_control(self):
        rows = [
            _event_row(
                i + 1,
                actor_type="ai_run",
                actor_ref="understand-model-run",
                payload={"reporter_ref": f"rep-{i:04d}"},
            )
            for i in range(151)
        ]
        self.db.seed_events(T1, rows)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    # ── 3. [P1-2] Additive event_subject_sum & split-row evasion ───────

    def test_p1_2_split_row_event_subject_sum_prevents_threshold_evasion(self):
        # Two events each below cap (80 + 80 = 160 > 150) and ZERO impact_snapshots.
        rows = [
            _event_row(1, card_id=CARD_1, payload={"recipient_count": 80}),
            _event_row(2, card_id=CARD_1, payload={"recipient_count": 80}),
        ]
        self.db.seed_events(T1, rows)
        plan = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan["subject_count"], 160)
        self.assertTrue(plan["requires_dual_control"])
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        req = _grant_bulk_export(self.conn, card_id=CARD_1, subject_count=160)
        bundle = export_mod.export_card(
            self.conn,
            tenant_id=T1,
            card_id=CARD_1,
            dual_control_request_id=req.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=20),
        )
        self.assertEqual(len(bundle["events"]), 2)

    def test_p1_2_many_small_cardless_and_mixed_key_events_sum_additively(self):
        keys = (
            "recipient_count",
            "subject_count",
            "affected_count",
            "member_count",
            "person_count",
            "total_recipients",
        )
        rows = [_event_row(1, card_id=CARD_1, payload={keys[0]: 10})]
        for idx in range(1, 16):
            rows.append(
                _event_row(
                    idx + 1,
                    card_id=None if idx % 2 == 0 else CARD_2,
                    payload={keys[idx % len(keys)]: 10},
                )
            )
        self.db.seed_events(T1, rows)
        plan = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan["subject_count"], 160)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    def test_p1_2_nested_list_counts_and_snapshot_split_across_cards(self):
        # Nested list inside a single event sums additively (80 + 80 = 160).
        rows = [
            _event_row(
                1,
                card_id=CARD_1,
                payload={"batches": [{"recipient_count": 80}, {"recipient_count": 80}]},
            )
        ]
        self.db.seed_events(T1, rows)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Split across two cards' impact_snapshots (80 + 80 = 160 > 150).
        self.db.seed_events(
            T1,
            [
                _event_row(1, card_id=CARD_1, payload={}),
                _event_row(2, card_id=CARD_2, payload={}),
            ],
        )
        self.db.fake_card_recipients[(T1, CARD_1)] = 80
        self.db.fake_card_recipients[(T1, CARD_2)] = 80
        plan = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan["subject_count"], 160)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    def test_p1_2_payload_collections_harmed_members_recipients_subjects(self):
        cases = [
            ("harmed_dict", {"harmed": {f"stu-{i:04d}": "sent" for i in range(151)}}),
            ("members_list", {"members": [f"stu-{i:04d}" for i in range(151)]}),
            (
                "recipients_anon_dicts",
                {"recipients": [{"channel": "email", "slot": i} for i in range(151)]},
            ),
            ("subjects_member_map", {"subjects": {"member": [f"stu-{i:04d}" for i in range(151)]}}),
        ]
        for label, payload in cases:
            with self.subTest(collection=label):
                self.db.seed_events(T1, [_event_row(1, card_id=CARD_1, payload=payload)])
                with self.assertRaises(PermissionError):
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    def test_malformed_subject_counts_and_cycles_fail_closed(self):
        for label, bad_val in (
            ("str_int", "200"),
            ("bool_true", True),
            ("bool_false", False),
            ("negative", -1),
            ("float", 150.5),
            ("none", None),
            ("dict", {"n": 200}),
        ):
            with self.subTest(bad_count=label):
                self.db.seed_events(
                    T1,
                    [_event_row(1, card_id=CARD_1, payload={"recipient_count": bad_val})],
                )
                with self.assertRaises(PermissionError) as ctx:
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
                self.assertNotIn("200", str(ctx.exception))

        # Cyclic payload fails closed without RecursionError.
        cyc: dict = {}
        cyc["self"] = cyc
        self.db.seed_events(T1, [_event_row(1, card_id=CARD_1, payload=cyc)])
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    # ── 4. Missing / malformed blast_radius_cap policy ─────────────────

    def test_missing_or_malformed_blast_radius_cap_fails_closed(self):
        self.db.seed_events(T1, [_event_row(1, card_id=CARD_1, payload={})])

        self.db.blast_radius_cap_missing = True
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
        self.db.blast_radius_cap_missing = False

        for label, override in (
            ("none", (None,)),
            ("scalar", (150,)),
            ("missing_key", ({},)),
            ("str_cap", ({"cap": "150"},)),
            ("bool_cap", ({"cap": True},)),
            ("neg_cap", ({"cap": -5},)),
            ("float_cap", ({"cap": 150.0},)),
        ):
            with self.subTest(override=label):
                self.db.blast_radius_cap_override = override
                with self.assertRaises(PermissionError):
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
        self.db.blast_radius_cap_override = None

    # ── 5. Eager validation, tenancy guard & connection discipline ─────

    def test_eager_validation_and_session_tenant_guard(self):
        self.db.seed_events(T1, [_event_row(1, card_id=CARD_1, payload={})])
        sql_before = len(self.db.executed_sql)

        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn, tenant_id=T1, card_id=CARD_1, dual_control_zone="zone-north"
            )
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_now=datetime(2026, 12, 7, 12, 0),  # naive
            )
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id="NOT-A-UUID",
            )
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=f"urn:uuid:{CARD_1}",
            )
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=f" {CARD_1} ",
            )
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                executed_by_ref="bad actor\u200b",
            )
        with self.assertRaises(ValueError):
            export_mod.export_card_scoped(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_zone="zone-north",
            )
        with self.assertRaises(ValueError):
            export_mod.export_card_scoped(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_now=datetime(2026, 12, 7, 12, 0),
            )
        # All eager validations failed before issuing any SQL!
        self.assertEqual(len(self.db.executed_sql), sql_before)

        # Session tenant mismatch refuses loudly.
        wrong_conn = self.db.open_session(T2)
        with self.assertRaises(ValueError):
            export_mod.export_card(wrong_conn, tenant_id=T1, card_id=CARD_1)

    def test_missing_card_or_checkpoint_never_consumes_valid_grant(self):
        self.db.seed_events(
            T1,
            [_event_row(1, card_id=CARD_1, payload={"recipient_count": 200})],
            with_checkpoints=False,
        )
        req = _grant_bulk_export(self.conn, card_id=CARD_1, subject_count=200)
        # Missing checkpoint -> ValueError, grant stays countersigned (not burned).
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )
        self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")

        # Missing card -> ValueError, grant stays countersigned.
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
        self.assertEqual(self.db.requests[req.request_id]["state"], "countersigned")

    # ── 6. Full dual-control lifecycle & negative witnesses ────────────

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

        # Replay of already-consumed grant refuses!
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
        # Campus-wide approver + shield_officer is explicitly admitted for bulk_person_export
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

        # Unauthorized roles: shield_backup, on_call, zoned-only approver, inactive seat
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

        # (g) Signer deactivated after countersigning refuses live!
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

        # (h) Inactive executor refuses!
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

    # ── 7. Scoped vs full-chain isolation & cross-mode non-replay ──────

    def test_export_card_scoped_isolated_and_cannot_replay_to_full_chain(self):
        # Card 1 has 2 subjects; Card 2 has 200 subjects in the same tenant.
        self.db.seed_events(
            T1,
            [
                _event_row(1, card_id=CARD_1, payload={"recipient_count": 2}),
                _event_row(2, card_id=CARD_2, payload={"recipient_count": 200}),
            ],
        )
        # Full-chain export for Card 1 carries Card 2's 200 subjects -> REFUSED!
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Card-scoped export for Card 1 carries ONLY Card 1 (2 subjects) -> ALLOWED!
        scoped_small = export_mod.export_card_scoped(
            self.conn, tenant_id=T1, card_id=CARD_1
        )
        self.assertEqual([e["card_id"] for e in scoped_small["events"]], [CARD_1])

        # Card-scoped export for Card 2 carries 200 subjects -> REFUSED without grant!
        with self.assertRaises(PermissionError):
            export_mod.export_card_scoped(self.conn, tenant_id=T1, card_id=CARD_2)

        # Grant for card_scoped:CARD_2 cannot unlock full-chain export_card!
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
        # Same grant unlocks export_card_scoped cleanly!
        scoped_big = export_mod.export_card_scoped(
            self.conn,
            tenant_id=T1,
            card_id=CARD_2,
            dual_control_request_id=scoped_req.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=20),
        )
        self.assertEqual([e["card_id"] for e in scoped_big["events"]], [CARD_2])
        self.assertEqual(self.db.requests[scoped_req.request_id]["state"], "consumed")

    # ── 8. Default DB clock (`clock_timestamp()`) when dual_control_now=None ─

    def test_db_clock_fallback_used_when_dual_control_now_omitted(self):
        self.db.seed_events(
            T1,
            [_event_row(1, card_id=CARD_1, payload={"recipient_count": 200})],
        )
        req = _grant_bulk_export(self.conn, card_id=CARD_1, subject_count=200)
        self.db.clock_now = BASE_NOW + timedelta(seconds=25)
        bundle = export_mod.export_card(
            self.conn,
            tenant_id=T1,
            card_id=CARD_1,
            dual_control_request_id=req.request_id,
        )
        self.assertEqual(len(bundle["events"]), 1)

    # ── 9. Local Attacker Round 1 cures (P0-1..P2-1) ───────────────────

    def test_attacker_p0_1_null_member_ref_and_zero_count_in_person_collections(self):
        # 500 entries with member_ref=None MUST still count as 500 subjects.
        rows_null = [
            _event_row(
                1,
                card_id=CARD_1,
                payload={
                    "recipients": [
                        {"member_ref": None, "email": f"u{i}@example.edu"}
                        for i in range(500)
                    ]
                },
            )
        ]
        self.db.seed_events(T1, rows_null)
        plan_null = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertGreaterEqual(plan_null["subject_count"], 500)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # 500 entries with recipient_count=0 MUST still count as 500 subjects.
        rows_zero = [
            _event_row(
                1,
                card_id=CARD_1,
                payload={
                    "recipients": [
                        {"recipient_count": 0, "email": f"u{i}@example.edu"}
                        for i in range(500)
                    ]
                },
            )
        ]
        self.db.seed_events(T1, rows_zero)
        plan_zero = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertGreaterEqual(plan_zero["subject_count"], 500)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    def test_attacker_p0_2_exact_uuid_canonicalization_blocks_subclasses_and_variant_mismatch(self):
        class _EvilCardId(str):
            pass

        class _FlipCard(str):
            calls = 0

            def __str__(self) -> str:
                type(self).calls += 1
                return CARD_1 if type(self).calls == 1 else CARD_2

        class _EvilUUID(UUID):
            pass

        self.db.seed_events(
            T1,
            [
                _event_row(1, card_id=CARD_1, payload={"recipient_count": 200}),
                _event_row(2, card_id=CARD_2, payload={"recipient_count": 2}),
            ],
        )
        # Every subclass of str or UUID is refused eagerly before any SQL.
        sql_before = len(self.db.executed_sql)
        for bad_card in (_EvilCardId(CARD_1), _FlipCard(CARD_1), _EvilUUID(CARD_1)):
            with self.subTest(bad_card=type(bad_card).__name__):
                with self.assertRaises(ValueError):
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=bad_card)
                with self.assertRaises(ValueError):
                    export_mod.export_card_scoped(self.conn, tenant_id=T1, card_id=bad_card)
                with self.assertRaises(ValueError):
                    export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=bad_card)
                with self.assertRaises(ValueError):
                    export_mod.export_scope_for_card(bad_card)
        for bad_tenant in (_EvilCardId(T1), _EvilUUID(T1)):
            with self.subTest(bad_tenant=type(bad_tenant).__name__):
                with self.assertRaises(ValueError):
                    export_mod.export_card(self.conn, tenant_id=bad_tenant, card_id=CARD_1)
                with self.assertRaises(ValueError):
                    export_mod.compute_export_query_hash(tenant_id=bad_tenant, card_id=CARD_1)
        self.assertEqual(len(self.db.executed_sql), sql_before)

        # Uppercase / braced exact str and exact UUID canonicalize identically
        # across plan_bulk_export, export_card, and export_card_scoped.
        hex_card = "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee"
        self.db.seed_events(
            T1,
            [_event_row(1, card_id=hex_card, payload={"recipient_count": 10})],
        )
        self.db.fake_card_recipients[(T1, hex_card)] = 200
        for variant in (hex_card.upper(), "{" + hex_card.upper() + "}", UUID(hex_card)):
            with self.subTest(variant=repr(variant)):
                plan = export_mod.plan_bulk_export(
                    self.conn, tenant_id=T1, card_id=variant, scoped=True
                )
                self.assertEqual(plan["card_id"], hex_card)
                self.assertEqual(plan["subject_count"], 200)
                self.assertTrue(plan["requires_dual_control"])
                # Must NOT silently drop to 0 via uncanonicalized lookup!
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

    def test_attacker_p1_1_scalar_and_malformed_person_collections_and_subjects(self):
        # 200 events with scalar string under subjects.member -> count == 200!
        rows = [
            _event_row(i + 1, card_id=CARD_1, payload={"subjects": {"member": f"stu-{i:04d}"}})
            for i in range(200)
        ]
        self.db.seed_events(T1, rows)
        plan = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan["subject_count"], 200)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Scalar strings directly under "subjects" or "members" count cleanly.
        self.assertEqual(
            export_mod.estimate_exported_subjects(
                [{"actor_type": "system_job", "actor_ref": "job", "payload": {"subjects": "stu-0001"}}]
            ),
            1,
        )
        self.assertEqual(
            export_mod.estimate_exported_subjects(
                [{"actor_type": "system_job", "actor_ref": "job", "payload": {"members": "stu-0001"}}]
            ),
            1,
        )
        # Non-container malformed scalars under members/subjects/recipients fail closed.
        for bad_payload in (
            {"members": 200},
            {"subjects": 200},
            {"subjects": {"member": 200}},
            {"recipients": 200},
            {"harmed": 200},
            {"members": _SpoofStr("stu-0001")},
            {"people": -1},
            {"people": True},
        ):
            with self.subTest(bad_payload=bad_payload):
                self.db.seed_events(T1, [_event_row(1, card_id=CARD_1, payload=bad_payload)])
                with self.assertRaises(PermissionError):
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Legitimate `send.py` rebased `"people": <non-negative int>` counts additively.
        self.db.seed_events(
            T1,
            [_event_row(1, card_id=CARD_1, payload={"rebased": {"email": {"people": 3}}})],
        )
        self.assertEqual(len(export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)["events"]), 1)
        self.db.seed_events(
            T1,
            [_event_row(1, card_id=CARD_1, payload={"rebased": {"email": {"people": 200}}})],
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    def test_attacker_p1_2_negative_impact_snapshot_cancels_nothing_and_fails_closed(self):
        self.db.seed_events(
            T1,
            [
                _event_row(1, card_id=CARD_1, payload={}),
                _event_row(2, card_id=CARD_2, payload={}),
            ],
        )
        self.db.fake_card_recipients[(T1, CARD_1)] = 200
        self.db.fake_card_recipients[(T1, CARD_2)] = -50
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
        with self.assertRaises(PermissionError):
            export_mod.export_card_scoped(self.conn, tenant_id=T1, card_id=CARD_2)

    def test_attacker_p1_3_datetime_and_arg_subclasses_rejected_eagerly(self):
        class _EvilDT(datetime):
            def astimezone(self, tz=None):
                return BASE_NOW + timedelta(seconds=15)

            def __ge__(self, other):
                return False

            def __lt__(self, other):
                return False

        self.db.seed_events(
            T1,
            [_event_row(1, card_id=CARD_1, payload={"recipient_count": 200})],
        )
        req = _grant_bulk_export(self.conn, card_id=CARD_1, subject_count=200, ttl_seconds=60)
        evil_now = _EvilDT(2026, 12, 7, 14, 0, 0, tzinfo=timezone.utc)
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=req.request_id,
                dual_control_now=evil_now,
            )
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=_SpoofStr(req.request_id),
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
                executed_by_ref=_SpoofStr("proof-export"),
            )

    def test_attacker_p1_4_mapping_proxy_subclass_keys_and_case_variant_keys(self):
        class _EvilKey(str):
            pass

        # MappingProxyType payload is scanned identically to dict.
        self.db.seed_events(
            T1,
            [_event_row(1, card_id=CARD_1, payload=MappingProxyType({"recipient_count": 500}))],
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # str-subclass key fails closed with PermissionError.
        self.db.seed_events(
            T1,
            [_event_row(1, card_id=CARD_1, payload={_EvilKey("recipient_count"): 500})],
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Case-variant keys (RECIPIENT_COUNT, Recipients, Subjects/MEMBER) all counted!
        for label, payload in (
            ("upper_count", {"RECIPIENT_COUNT": 500}),
            ("mixed_recipients", {"Recipients": [f"stu-{i:04d}" for i in range(151)]}),
            ("mixed_subjects", {"Subjects": {"MEMBER": [f"stu-{i:04d}" for i in range(151)]}}),
        ):
            with self.subTest(case_variant=label):
                self.db.seed_events(T1, [_event_row(1, card_id=CARD_1, payload=payload)])
                with self.assertRaises(PermissionError):
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    def test_attacker_p2_1_invisible_unicode_refs_and_non_finite_decimals(self):
        # 200 ZWSP-only actor_refs MUST NOT collapse to 1 subject (count == 200).
        zwsp_rows = [
            _event_row(i + 1, card_id=CARD_1, actor_type="human", actor_ref="\u200b")
            for i in range(200)
        ]
        self.db.seed_events(T1, zwsp_rows)
        plan_zwsp = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan_zwsp["subject_count"], 200)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # 200 Braille-blank member_refs MUST NOT collapse to 1 subject.
        braille_rows = [
            _event_row(
                i + 1,
                card_id=CARD_1,
                actor_type="system_job",
                actor_ref="worker",
                payload={"member_ref": "\u2800"},
            )
            for i in range(200)
        ]
        self.db.seed_events(T1, braille_rows)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Non-finite Decimals fail closed with PermissionError (never InvalidOperation).
        for bad_dec in (
            Decimal("Infinity"),
            Decimal("-Infinity"),
            Decimal("NaN"),
            Decimal("1.5"),
            Decimal("-1"),
        ):
            with self.subTest(decimal=str(bad_dec)):
                with self.assertRaises(PermissionError):
                    export_mod._parse_non_negative_int_db(bad_dec, label="test_decimal")

    def test_attacker_r2_p1_a_nested_lists_inside_person_collections(self):
        # (1) Nested list of 500 strings -> 500 subjects, refuses without grant.
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    payload={"recipients": [[f"stu-{i:04d}" for i in range(500)]]},
                )
            ],
        )
        plan_str = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan_str["subject_count"], 500)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # (2) Nested list of 500 mappings -> 500 subjects, refuses without grant.
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    payload={
                        "recipients": [
                            [{"member_ref": f"stu-{i:04d}"} for i in range(500)]
                        ]
                    },
                )
            ],
        )
        plan_map = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan_map["subject_count"], 500)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # (3) Nested list carrying recipient_count=500 -> 500 subjects, refuses.
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    payload={"recipients": [[{"recipient_count": 500}]]},
                )
            ],
        )
        plan_cnt = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan_cnt["subject_count"], 500)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # (4) Nested list carrying malformed negative count -> PermissionError.
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    payload={"recipients": [[{"recipient_count": -1}]]},
                )
            ],
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # (5) Cyclic nested list inside person collection -> PermissionError.
        cyc: list = []
        cyc.append(cyc)
        self.db.seed_events(
            T1,
            [_event_row(1, card_id=CARD_1, payload={"recipients": [cyc]})],
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    def test_attacker_r2_p2_a_split_control_plus_braille_blank_ref_does_not_collapse(self):
        # "\x01\u2800" has a control char (\x01) + Braille blank (\u2800):
        # NO single character is both printable and non-forbidden, so 200
        # human-actor events MUST count as 200 (never collapse to 1).
        rows = [
            _event_row(i + 1, card_id=CARD_1, actor_type="human", actor_ref="\x01\u2800")
            for i in range(200)
        ]
        self.db.seed_events(T1, rows)
        plan = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan["subject_count"], 200)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    # ── 10. Static AST guard: zero human actor literal in export.py ────

    def test_export_py_ast_never_spells_human_actor_literal(self):
        tree = ast.parse(EXPORT_PY.read_text(encoding="utf-8"))
        # Mirror `test_human_act_actor.py` tooth two: read-only modules spell
        # machine actor types ("ai_run", "system_job") rather than the person word.
        forbidden = "hu" + "man"
        hits = [
            node.lineno
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and node.value == forbidden
        ]
        self.assertEqual(
            hits,
            [],
            f"proof/export.py must spell machine actor types instead of {forbidden!r} "
            f"(found on lines {hits})",
        )

    # ── 11. Round 2 cures: P0-1, P0-2, P1-1, P1-2 ──────────────────────

    def test_r2_p0_1_public_export_functions_have_zero_bypass_knob(self):
        for fn in (export_mod.export_card, export_mod.export_card_scoped):
            params = set(inspect.signature(fn).parameters)
            self.assertEqual(
                params,
                {
                    "conn",
                    "tenant_id",
                    "card_id",
                    "dual_control_request_id",
                    "dual_control_now",
                    "dual_control_zone",
                    "executed_by_ref",
                },
                f"{fn.__name__} must not grow any dual-control bypass parameter",
            )

    def test_r2_p0_1_verify_export_for_terminal_seal_unblocks_over_cap_without_returning_bundle(
        self,
    ):
        sel_evt = "00000000-0000-4000-8000-000000000001"
        self.db.fake_card_recipients[(T1, CARD_1)] = 80
        self.db.fake_card_recipients[(T1, CARD_2)] = 80
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    literal="verification.class_selected",
                    payload={"leaf_proof_version": 1, "recipient_count": 80},
                ),
                _event_row(
                    2,
                    card_id=CARD_2,
                    literal="notice.drafted",
                    payload={"recipient_count": 80},
                ),
            ],
        )
        # Public export_card MUST still refuse without dual control (160 > 150)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Even if blast_radius_cap is missing, internal terminal verification
        # does not query send_policy or return raw bundle/PII.
        self.db.blast_radius_cap_missing = True
        with patch.object(
            export_mod,
            "verify_export",
            return_value=VerifyResult(True, None, "GREEN"),
        ):
            verdict, sha_hex, proved = export_mod.verify_export_for_terminal_seal(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
            )
        self.assertIsInstance(verdict, VerifyResult)
        self.assertTrue(verdict.ok)
        self.assertEqual(len(sha_hex), 64)
        self.assertTrue(all(c in "0123456789abcdef" for c in sha_hex))
        self.assertEqual(proved, {(CARD_1, sel_evt)})

        # When verification fails, proved_selections is strictly empty
        with patch.object(
            export_mod,
            "verify_export",
            return_value=VerifyResult(False, "timestamp", "RED"),
        ):
            verdict_bad, _sha2, proved_bad = export_mod.verify_export_for_terminal_seal(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
            )
        self.assertFalse(verdict_bad.ok)
        self.assertEqual(proved_bad, set())

        # Tenant binding & exact UUID enforcement still hold on internal helper
        with patch.object(
            export_mod,
            "verify_export",
            return_value=VerifyResult(True, None, "GREEN"),
        ):
            with self.assertRaises(ValueError):
                export_mod.verify_export_for_terminal_seal(
                    self.conn,
                    tenant_id=T2,
                    card_id=CARD_1,
                )
            with self.assertRaises(ValueError):
                export_mod.verify_export_for_terminal_seal(
                    self.conn,
                    tenant_id=T1,
                    card_id=_SpoofStr(CARD_1),
                )

    def test_r2_p0_1_worker_terminal_seals_over_cap_campus_while_export_card_refuses(
        self,
    ):
        self.db.fake_card_recipients[(T1, CARD_1)] = 80
        self.db.fake_card_recipients[(T1, CARD_2)] = 80
        self.db.seed_events(
            T1,
            [
                _event_row(1, card_id=CARD_1, payload={"recipient_count": 80}),
                _event_row(2, card_id=CARD_2, payload={"recipient_count": 80}),
            ],
        )
        # Public export_card refuses without dual control
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Extend stub cursor to return one pending card for worker._terminal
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
                trusted_ca_pem=b"fictional-ca",
            )
        self.assertEqual(out["resolved"], 1)
        self.assertEqual(out["held"], [])
        self.assertEqual(len(committed), 1)
        self.assertEqual(committed[0][0], CARD_1)
        self.assertEqual(committed[0][1], "seal_proof")
        self.assertEqual(len(committed[0][2]["export_sha256"]), 64)

    def test_r2_p0_2_correction_harmed_recipients_and_living_audience_counts_trigger_refusal(
        self,
    ):
        # 500 harmed_recipients on correction.issued -> must refuse with zero PII
        harmed = [f"harmed-student-{i:04d}@example.edu" for i in range(500)]
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    literal="correction.issued",
                    actor_type="system_job",
                    actor_ref="correction-worker",
                    payload={
                        "corrects_event_id": "00000000-0000-4000-8000-0000000000aa",
                        "reason": "fictional correction",
                        "harmed_recipients": harmed,
                    },
                )
            ],
        )
        plan = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan["subject_count"], 500)
        with self.assertRaises(PermissionError) as ctx:
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertNotIn("harmed-student-", str(ctx.exception))
        self.assertNotIn("@example.edu", str(ctx.exception))

        # living_audience observed_count=500 and approved_count=300
        for key, count_val in (("observed_count", 500), ("approved_count", 300)):
            with self.subTest(count_key=key):
                self.db.seed_events(
                    T1,
                    [
                        _event_row(
                            1,
                            card_id=CARD_1,
                            literal="impact.reassessed",
                            payload={
                                "notice_id": "00000000-0000-4000-8000-00000000b001",
                                key: count_val,
                            },
                        )
                    ],
                )
                plan_c = export_mod.plan_bulk_export(
                    self.conn, tenant_id=T1, card_id=CARD_1
                )
                self.assertEqual(plan_c["subject_count"], count_val)
                with self.assertRaises(PermissionError):
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # notice.dispatched signed_count=250 (even when recipient_count=5)
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    literal="notice.dispatched",
                    payload={
                        "signed_count": 250,
                        "recipient_count": 5,
                        "withdrawn_count": 245,
                    },
                )
            ],
        )
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            250,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    def test_r2_p0_2_system_job_person_refs_and_collections_all_trigger_refusal(self):
        scalar_keys = (
            "owner_ref",
            "assignee",
            "approver_ref",
            "first_actor_ref",
            "second_actor_ref",
            "grantee_ref",
            "seat_ref",
            "reached_ref",
            "holder",
            "contact",
            "their_assignee",
        )
        for key in scalar_keys:
            with self.subTest(scalar_key=key):
                rows = [
                    _event_row(
                        i + 1,
                        card_id=CARD_1,
                        actor_type="system_job",
                        actor_ref="spine.worker",
                        payload={key: f"person-{key}-{i:04d}@example.edu"},
                    )
                    for i in range(200)
                ]
                self.db.seed_events(T1, rows)
                plan = export_mod.plan_bulk_export(
                    self.conn, tenant_id=T1, card_id=CARD_1
                )
                self.assertEqual(plan["subject_count"], 200)
                with self.assertRaises(PermissionError) as ctx:
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
                self.assertNotIn("@example.edu", str(ctx.exception))

        # Collection keys including cascade (list AND scalar), implicated_refs,
        # implicated_scope, harmed_refs, affected_refs, notified_refs, backups
        collection_keys = (
            "cascade",
            "implicated_refs",
            "implicated_scope",
            "harmed_refs",
            "affected_refs",
            "notified_refs",
            "backups",
        )
        for key in collection_keys:
            with self.subTest(collection_key=key):
                rows = [
                    _event_row(
                        i + 1,
                        card_id=CARD_1,
                        actor_type="system_job",
                        actor_ref="spine.worker",
                        payload={key: [f"coll-{key}-{i:04d}@example.edu"]},
                    )
                    for i in range(200)
                ]
                self.db.seed_events(T1, rows)
                plan = export_mod.plan_bulk_export(
                    self.conn, tenant_id=T1, card_id=CARD_1
                )
                self.assertEqual(plan["subject_count"], 200)
                with self.assertRaises(PermissionError) as ctx:
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
                self.assertNotIn("@example.edu", str(ctx.exception))

        # Scalar string cascade across 200 system_job events
        rows = [
            _event_row(
                i + 1,
                card_id=CARD_1,
                actor_type="system_job",
                actor_ref="paging.sweep",
                payload={"cascade": f"oncall-{i:04d}@example.edu"},
            )
            for i in range(200)
        ]
        self.db.seed_events(T1, rows)
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            200,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    def test_r2_p1_2_repeated_impact_reassessed_deduplicates_per_card_notice_pair(self):
        notice_a = "00000000-0000-4000-8000-00000000a001"
        # 16 reassessments of ONE 10-person notice -> subject_count == 10 (allowed!)
        rows_same = [
            _event_row(
                i + 1,
                card_id=CARD_1,
                literal="impact.reassessed",
                payload={
                    "notice_id": notice_a,
                    "previous_count": 10,
                    "recipient_count": 10,
                    "approved_count": 10,
                    "observed_count": 10,
                },
            )
            for i in range(16)
        ]
        self.db.seed_events(T1, rows_same)
        plan_same = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan_same["subject_count"], 10)
        self.assertFalse(plan_same["requires_dual_control"])
        bundle = export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(len(bundle["events"]), 16)

        # Peak max is preserved across fluctuating reassessments of one notice
        rows_fluct = [
            _event_row(
                i + 1,
                card_id=CARD_1,
                literal="impact.reassessed",
                payload={"notice_id": notice_a, "recipient_count": c},
            )
            for i, c in enumerate((10, 45, 20, 12))
        ]
        self.db.seed_events(T1, rows_fluct)
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            45,
        )

        # 16 DISTINCT notices of 10 recipients on same card -> 160 > 150 (REFUSED!)
        rows_distinct_notices = [
            _event_row(
                i + 1,
                card_id=CARD_1,
                literal="impact.reassessed",
                payload={
                    "notice_id": f"00000000-0000-4000-8000-00000000a{i:03d}",
                    "recipient_count": 10,
                },
            )
            for i in range(16)
        ]
        self.db.seed_events(T1, rows_distinct_notices)
        plan_dn = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan_dn["subject_count"], 160)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # 16 DISTINCT cards reusing same notice_id -> 160 > 150 (REFUSED!)
        rows_distinct_cards = [
            _event_row(
                i + 1,
                card_id=(
                    CARD_1
                    if i == 0
                    else f"44444444-4444-4444-8444-44444444{i:04d}"
                ),
                literal="impact.reassessed",
                payload={"notice_id": notice_a, "recipient_count": 10},
            )
            for i in range(16)
        ]
        self.db.seed_events(T1, rows_distinct_cards)
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            160,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Fail-closed when notice_id is missing/blank/invisible/spoofed or card_id=None
        fail_closed_cases = [
            ("missing_notice_id", CARD_1, "impact.reassessed", {"recipient_count": 10}),
            ("blank_notice_id", CARD_1, "impact.reassessed", {"notice_id": "   ", "recipient_count": 10}),
            ("zwsp_notice_id", CARD_1, "impact.reassessed", {"notice_id": "\u200b", "recipient_count": 10}),
            ("none_notice_id", CARD_1, "impact.reassessed", {"notice_id": None, "recipient_count": 10}),
            ("spoof_notice_id", CARD_1, "impact.reassessed", {"notice_id": _SpoofStr(notice_a), "recipient_count": 10}),
            ("non_reassess_literal", CARD_1, "notice.drafted", {"notice_id": notice_a, "recipient_count": 10}),
        ]
        for label, cid, lit, pl in fail_closed_cases:
            with self.subTest(fail_closed_case=label):
                rows = [
                    _event_row(i + 1, card_id=cid, literal=lit, payload=dict(pl))
                    for i in range(16)
                ]
                self.db.seed_events(T1, rows)
                self.assertEqual(
                    export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                        "subject_count"
                    ],
                    160,
                )
                with self.assertRaises(PermissionError):
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Spoofed str-subclass literal fails closed immediately with PermissionError
        self.db.seed_events(
            T1,
            [
                _event_row(
                    i + 1,
                    card_id=CARD_1,
                    literal=_SpoofStr("impact.reassessed"),
                    payload={"notice_id": notice_a, "recipient_count": 10},
                )
                for i in range(16)
            ],
        )
        with self.assertRaises(PermissionError):
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Distinct person refs inside repeated impact.reassessed still count all 200
        rows_refs = [
            _event_row(
                i + 1,
                card_id=CARD_1,
                literal="impact.reassessed",
                payload={
                    "notice_id": notice_a,
                    "recipient_count": 1,
                    "member_ref": f"reassess-person-{i:04d}@example.edu",
                },
            )
            for i in range(200)
        ]
        self.db.seed_events(T1, rows_refs)
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            200,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    def test_r2_p1_1_console_export_route_returns_403_not_500_and_preserves_flat_404(
        self,
    ):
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

        # Wrap our _ExportFakeConn so console_api's `with _conn() as conn:` works
        class _CtxConn:
            def __init__(self, inner):
                self._inner = inner

            def __enter__(self):
                return self._inner

            def __exit__(self, *exc):
                return False

        directory = MagicMock()
        dir_cur = directory.cursor.return_value.__enter__.return_value
        dir_cur.fetchone.side_effect = lambda: (
            (op_id, "dc-dean", "Dean Rivera", "Fictional Campus")
            if dir_cur.execute.call_args.args[0].startswith("SELECT o.operator_id")
            else None
            if "operator_session_ends" in dir_cur.execute.call_args.args[0]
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
                # Over-cap existing card -> HTTP 403 (NEVER 500!), zero PII, no audit seal
                r_403 = client.get(f"/api/console/cards/{CARD_1}/export")
                self.assertEqual(r_403.status_code, 403, r_403.text)
                self.assertIn("dual-control", r_403.json()["detail"])
                self.assertNotIn("route-student-", r_403.text)
                self.assertNotIn("@example.edu", r_403.text)
                self.assertEqual(self.db.staged_events, [])

                # Nonexistent card on same over-cap campus -> flat 404 (no oracle!)
                r_404 = client.get(f"/api/console/cards/{absent_card}/export")
                self.assertEqual(r_404.status_code, 404, r_404.text)
                self.assertEqual(r_404.json()["detail"], console_api_mod._FLAT_MISS)
                self.assertEqual(self.db.staged_events, [])

    def test_r3_p0_1_terminal_seal_has_zero_callback_exfiltration_hooks(self):
        sig = inspect.signature(export_mod.verify_export_for_terminal_seal)
        self.assertEqual(
            tuple(sig.parameters.keys()),
            ("conn", "tenant_id", "card_id", "trusted_ca_pem"),
        )
        for forbidden_kw in ("write_fn", "read_fn", "verify_fn"):
            self.assertNotIn(forbidden_kw, sig.parameters)
            with self.assertRaises(TypeError):
                export_mod.verify_export_for_terminal_seal(
                    self.conn,
                    tenant_id=T1,
                    card_id=CARD_1,
                    **{forbidden_kw: lambda *a, **kw: None},
                )

    def test_r3_p0_2_remaining_production_person_refs_collections_and_scoped_keys(self):
        # 1. New scalar _PERSON_REF_KEYS
        for key in (
            "routed_to",
            "contact_ref",
            "owner_operator_id",
            "handle",
            "operator_id",
        ):
            with self.subTest(new_scalar_key=key):
                rows = [
                    _event_row(
                        i + 1,
                        card_id=CARD_1,
                        actor_type="system_job",
                        actor_ref="spine.worker",
                        payload={key: f"staff-{key}-{i:04d}@example.edu"},
                    )
                    for i in range(200)
                ]
                self.db.seed_events(T1, rows)
                self.assertEqual(
                    export_mod.plan_bulk_export(
                        self.conn, tenant_id=T1, card_id=CARD_1
                    )["subject_count"],
                    200,
                )
                with self.assertRaises(PermissionError) as ctx:
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
                self.assertNotIn("@example.edu", str(ctx.exception))

        # 2. Nested authorized_by {"operator_id", "handle"} on notice.approved
        rows_auth = [
            _event_row(
                i + 1,
                card_id=CARD_1,
                literal="notice.approved",
                actor_type="system_job",
                actor_ref="notify.compose",
                payload={
                    "authorized_by": {
                        "operator_id": f"00000000-0000-4000-8000-{i + 1:012d}",
                        "handle": f"approver-{i:04d}",
                    }
                },
            )
            for i in range(160)
        ]
        self.db.seed_events(T1, rows_auth)
        self.assertGreaterEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            160,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # 3. Collection key "contacts" with nested {"contact_ref", "endpoint_sha256"}
        rows_contacts = [
            _event_row(
                i + 1,
                card_id=CARD_1,
                literal="emergency_handoff.artifact_ratified",
                actor_type="system_job",
                actor_ref="triage.handoff",
                payload={
                    "contacts": [
                        {
                            "contact_ref": f"oncall-lead-{i:04d}",
                            "endpoint_sha256": "a" * 64,
                        }
                    ]
                },
            )
            for i in range(200)
        ]
        self.db.seed_events(T1, rows_contacts)
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            200,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # 4. Event-scoped "to" and "from" on appeal.routed and assign.reassigned
        for lit in ("appeal.routed", "assign.reassigned"):
            for key in ("to", "from"):
                with self.subTest(event_scoped=(lit, key)):
                    rows = [
                        _event_row(
                            i + 1,
                            card_id=CARD_1,
                            literal=lit,
                            actor_type="system_job",
                            actor_ref="spine.worker",
                            payload={key: f"seat-{key}-{i:04d}@example.edu"},
                        )
                        for i in range(200)
                    ]
                    self.db.seed_events(T1, rows)
                    self.assertEqual(
                        export_mod.plan_bulk_export(
                            self.conn, tenant_id=T1, card_id=CARD_1
                        )["subject_count"],
                        200,
                    )
                    with self.assertRaises(PermissionError):
                        export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Non-regression: delivery.state_changed "from"/"to" are state names, NOT people
        rows_delivery = [
            _event_row(
                i + 1,
                card_id=CARD_1,
                literal="delivery.state_changed",
                actor_type="system_job",
                actor_ref="notify.send",
                payload={"from": f"state-a-{i}", "to": f"state-b-{i}"},
            )
            for i in range(200)
        ]
        self.db.seed_events(T1, rows_delivery)
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            0,
        )

        # 5. Event-scoped "for" on assign.acknowledged_on_behalf
        rows_behalf = [
            _event_row(
                i + 1,
                card_id=CARD_1,
                literal="assign.acknowledged_on_behalf",
                actor_type="system_job",
                actor_ref="assign.store",
                payload={"for": f"absent-seat-{i:04d}@example.edu"},
            )
            for i in range(200)
        ]
        self.db.seed_events(T1, rows_behalf)
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            200,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # 6. Event-scoped "count" on access.door_answered ONLY when scope == "record_request"
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    literal="access.door_answered",
                    actor_type="system_job",
                    actor_ref="record_requests",
                    payload={
                        "scope": "record_request",
                        "flood_ref": "fictional-flood-ref",
                        "answer_class": "not_a_record_request",
                        "count": 200,
                    },
                )
            ],
        )
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            200,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Malformed bool/negative count on record_request door_answered fails closed
        for bad_count in (True, -1, "200"):
            with self.subTest(bad_door_count=bad_count):
                self.db.seed_events(
                    T1,
                    [
                        _event_row(
                            1,
                            card_id=CARD_1,
                            literal="access.door_answered",
                            actor_type="system_job",
                            actor_ref="record_requests",
                            payload={"scope": "record_request", "count": bad_count},
                        )
                    ],
                )
                with self.assertRaises(PermissionError):
                    export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)

        # Non-regression: access.member_view internal-ID count is NOT a person count
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    literal="access.member_view",
                    actor_type="system_job",
                    actor_ref="access.seal",
                    payload={
                        "scope": "card_view",
                        "subjects": {"card": [CARD_1]},
                        "count": 200,
                    },
                )
            ],
        )
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            0,
        )

        # Non-regression: access.door_answered with non-record_request scope ignores count
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    literal="access.door_answered",
                    actor_type="system_job",
                    actor_ref="access.seal",
                    payload={"scope": "card_view", "count": 200},
                )
            ],
        )
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            0,
        )

    def test_r3_p1_1_reassessed_dedup_requires_strict_canonical_uuids(self):
        valid_notice = "00000000-0000-4000-8000-00000000a001"
        bad_notice_cases = [
            ("non_uuid_unknown", "unknown"),
            ("zwsp_tainted_uuid", f"{valid_notice}\u200b"),
            ("leading_zwsp_uuid", f"\u200b{valid_notice}"),
            ("whitespace_padded_uuid", f" {valid_notice} "),
            ("uuid_object_not_str", UUID(valid_notice)),
            ("urn_prefix_uuid", f"urn:uuid:{valid_notice}"),
        ]
        for label, bad_notice in bad_notice_cases:
            with self.subTest(bad_notice=label):
                rows = [
                    _event_row(
                        i + 1,
                        card_id=CARD_1,
                        literal="impact.reassessed",
                        payload={"notice_id": bad_notice, "recipient_count": 10},
                    )
                    for i in range(16)
                ]
                self.db.seed_events(T1, rows)
                self.assertEqual(
                    export_mod.plan_bulk_export(
                        self.conn, tenant_id=T1, card_id=CARD_1
                    )["subject_count"],
                    160,
                )
                with self.assertRaises(PermissionError):
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Malformed or invisible-Unicode-tainted card_id also fails closed to additive
        for label, bad_card in (
            ("non_uuid_card", "unknown"),
            ("zwsp_tainted_card", f"{CARD_1}\u200b"),
            ("uuid_object_card", UUID(CARD_1)),
        ):
            with self.subTest(bad_card=label):
                events = [
                    {
                        "card_id": bad_card,
                        "literal": "impact.reassessed",
                        "actor_type": "system_job",
                        "actor_ref": "reassess",
                        "payload": {"notice_id": valid_notice, "recipient_count": 10},
                    }
                    for _ in range(16)
                ]
                self.assertIsNone(export_mod._reassessed_dedup_key(events[0]))
                self.assertEqual(export_mod.estimate_exported_subjects(events), 160)

    def test_r3_p2_1_notice_dispatched_first_channel_she_has_people_folds_into_max(self):
        # 1. Real notice.dispatched: recipient_count=100 + first_channel_she_has.email.people=80 -> 100 (ALLOWED!)
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    literal="notice.dispatched",
                    payload={
                        "signed_count": 100,
                        "recipient_count": 100,
                        "withdrawn_count": 0,
                        "first_channel_she_has": {
                            "email": {
                                "deferred_until": None,
                                "reason": "no_sms",
                                "people": 80,
                            }
                        },
                    },
                )
            ],
        )
        plan_real = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan_real["subject_count"], 100)
        self.assertFalse(plan_real["requires_dual_control"])
        bundle = export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(len(bundle["events"]), 1)

        # 2. Crafted notice.dispatched with NO top-level count, ONLY first_channel_she_has -> 180 (REFUSED!)
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    literal="notice.dispatched",
                    payload={
                        "first_channel_she_has": {
                            "email": {"people": 100},
                            "sms": {"people": 80},
                        }
                    },
                )
            ],
        )
        plan_crafted = export_mod.plan_bulk_export(
            self.conn, tenant_id=T1, card_id=CARD_1
        )
        self.assertEqual(plan_crafted["subject_count"], 180)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # 3. Crafted notice.dispatched with smaller top-level count (50) and larger rebased sum (180) -> 180
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    literal="notice.dispatched",
                    payload={
                        "recipient_count": 50,
                        "first_channel_she_has": {
                            "email": {"people": 100},
                            "sms": {"people": 80},
                        },
                    },
                )
            ],
        )
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            180,
        )

        # 4. Malformed people inside first_channel_she_has fails closed
        for bad_people in (True, -1):
            with self.subTest(bad_people=bad_people):
                self.db.seed_events(
                    T1,
                    [
                        _event_row(
                            1,
                            card_id=CARD_1,
                            literal="notice.dispatched",
                            payload={
                                "recipient_count": 10,
                                "first_channel_she_has": {
                                    "email": {"people": bad_people}
                                },
                            },
                        )
                    ],
                )
                with self.assertRaises(PermissionError):
                    export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)

    def test_r3_p2_2_terminal_seal_rejects_bool_true_for_leaf_proof_version(self):
        evt_bool = "00000000-0000-4000-8000-000000000001"
        evt_int = "00000000-0000-4000-8000-000000000002"
        evt_float = "00000000-0000-4000-8000-000000000003"
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    literal="verification.class_selected",
                    payload={"leaf_proof_version": True},
                ),
                _event_row(
                    2,
                    card_id=CARD_1,
                    literal="verification.class_selected",
                    payload={"leaf_proof_version": 1},
                ),
                _event_row(
                    3,
                    card_id=CARD_1,
                    literal="verification.class_selected",
                    payload={"leaf_proof_version": 1.0},
                ),
            ],
        )
        with patch.object(
            export_mod,
            "verify_export",
            return_value=VerifyResult(True, None, "GREEN"),
        ):
            verdict, _sha, proved = export_mod.verify_export_for_terminal_seal(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
            )
        self.assertTrue(verdict.ok)
        self.assertEqual(proved, {(CARD_1, evt_int)})
        self.assertNotIn((CARD_1, evt_bool), proved)
        self.assertNotIn((CARD_1, evt_float), proved)

    # ── 12. Side-Kick Round 2 FINAL cures (P0-1..P2-2) ─────────────────

    def test_sk_r2_p0_1_plain_jsonb_container_scanning_holes_closed(self):
        emails_500 = [f"victim-{i:04d}@example.edu" for i in range(500)]
        emails_200 = [f"victim-{i:04d}@example.edu" for i in range(200)]

        # 1a: Non-str, non-None under scalar person-ref & event-scoped keys -> PermissionError
        malformed_ref_cases = [
            ("member_ref_list", "report.received", {"member_ref": emails_500}),
            (
                "member_ref_dict",
                "report.received",
                {"member_ref": {e: 1 for e in emails_500}},
            ),
            ("reporter_ref_list", "report.received", {"reporter_ref": emails_500}),
            ("member_ref_int", "report.received", {"member_ref": 42}),
            (
                "member_ref_subclass",
                "report.received",
                {"member_ref": _SpoofStr("stu-0001")},
            ),
            ("scoped_to_list", "appeal.routed", {"to": emails_500}),
            ("scoped_for_list", "assign.acknowledged_on_behalf", {"for": emails_500}),
        ]
        for label, lit, pl in malformed_ref_cases:
            with self.subTest(malformed_ref=label):
                self.db.seed_events(
                    T1, [_event_row(1, card_id=CARD_1, literal=lit, payload=pl)]
                )
                with self.assertRaises(PermissionError):
                    export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
                with self.assertRaises(PermissionError):
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # 1b: "subjects" mapping routed through unified count/ref/collection scanner
        self.db.seed_events(
            T1, [_event_row(1, card_id=CARD_1, payload={"subjects": {"recipient_count": 500}})]
        )
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            500,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        self.db.seed_events(
            T1, [_event_row(1, card_id=CARD_1, payload={"subjects": {"recipient_count": -1}})]
        )
        with self.assertRaises(PermissionError):
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)

        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    payload={"subjects": {"harmed_recipients": emails_200}},
                )
            ],
        )
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            200,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        self.db.seed_events(
            T1,
            [
                _event_row(
                    i + 1,
                    card_id=CARD_1,
                    payload={"subjects": {"member_ref": f"m-{i:04d}"}},
                )
                for i in range(200)
            ],
        )
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            200,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # subjects.<person_bucket> propagates in_person_collection into nested containers
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    payload={"subjects": {"member": {"batch_a": emails_500}}},
                )
            ],
        )
        self.assertGreaterEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            500,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # 1c: Mapping directly under _PERSON_COLLECTION_KEYS
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1, card_id=CARD_1, payload={"members": {"batch_a": emails_500}}
                )
            ],
        )
        self.assertGreaterEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            500,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        self.db.seed_events(
            T1,
            [
                _event_row(
                    1, card_id=CARD_1, payload={"recipients": {"recipient_count": 500}}
                )
            ],
        )
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            500,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        self.db.seed_events(
            T1,
            [
                _event_row(
                    i + 1,
                    card_id=CARD_1,
                    payload={"recipients": {"member_ref": f"stu-{i:04d}"}},
                )
                for i in range(200)
            ],
        )
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            200,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    payload={"harmed_recipients": {"members": emails_500}},
                )
            ],
        )
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            500,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Arbitrary non-keyword scalar values inside Mapping under _PERSON_COLLECTION_KEYS
        self.db.seed_events(
            T1,
            [
                _event_row(
                    i + 1,
                    card_id=CARD_1,
                    payload={"members": {"primary": f"stu-{i:04d}@example.edu"}},
                )
                for i in range(200)
            ],
        )
        self.assertGreaterEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            200,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Nested container inside a Mapping item of a person-collection list
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    payload={"members": [{"batch_a": emails_500}]},
                )
            ],
        )
        self.assertGreaterEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            500,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    def test_sk_r2_p0_2_count_keys_never_suppress_anon_item_and_nested_sum_stays_additive(
        self,
    ):
        notice_1 = "00000000-0000-4000-8000-00000000d001"

        # Exploit A (200 -> 1): 200 impact.reassessed for one (card_id, notice_id)
        # carrying nested {"recipient_count": 1, "email": ...} inside members list
        rows_a = [
            _event_row(
                i + 1,
                card_id=CARD_1,
                literal="impact.reassessed",
                payload={
                    "notice_id": notice_1,
                    "members": [
                        {"recipient_count": 1, "email": f"u{i:04d}@example.edu"}
                    ],
                },
            )
            for i in range(200)
        ]
        self.db.seed_events(T1, rows_a)
        plan_a = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertGreaterEqual(plan_a["subject_count"], 200)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Exploit A variant: even if member_ref is repeated across all 200 events,
        # nested declared_sum stays strictly additive (200), never deduplicated!
        rows_a_nested = [
            _event_row(
                i + 1,
                card_id=CARD_1,
                literal="impact.reassessed",
                payload={
                    "notice_id": notice_1,
                    "members": [{"member_ref": "same-person", "recipient_count": 1}],
                },
            )
            for i in range(200)
        ]
        self.db.seed_events(T1, rows_a_nested)
        plan_a_nested = export_mod.plan_bulk_export(
            self.conn, tenant_id=T1, card_id=CARD_1
        )
        self.assertEqual(plan_a_nested["subject_count"], 200)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Exploit B (300 -> 150): 150 delivery.endpoint_suppressed + 1 event with
        # 150 member dicts carrying {"recipient_count": 1, "email": ...}
        rows_b = [
            _event_row(
                i + 1,
                card_id=CARD_1,
                literal="delivery.endpoint_suppressed",
                payload={"member_ref": f"stu-{i:04d}"},
            )
            for i in range(150)
        ]
        rows_b.append(
            _event_row(
                151,
                card_id=CARD_1,
                literal="report.received",
                payload={
                    "members": [
                        {"recipient_count": 1, "email": f"extra-{i:04d}@example.edu"}
                        for i in range(150)
                    ]
                },
            )
        )
        self.db.seed_events(T1, rows_b)
        plan_b = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan_b["subject_count"], 300)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    def test_sk_r2_p1_1_single_card_notice_lifecycle_uuid_lineage_dedup_and_anti_evasion(
        self,
    ):
        snap_1 = "00000000-0000-4000-8000-00000000e101"
        snap_2 = "00000000-0000-4000-8000-00000000e102"
        notice_1 = "00000000-0000-4000-8000-00000000f101"
        notice_2 = "00000000-0000-4000-8000-00000000f102"

        # 1. Ordinary 80-recipient single-card lifecycle -> subject_count == 80 (ALLOWED!)
        rows_80 = [
            _event_row(
                1,
                card_id=CARD_1,
                literal="impact.assessed",
                payload={"snapshot_id": snap_1, "recipient_count": 80},
            ),
            _event_row(
                2,
                card_id=CARD_1,
                literal="notice.approved",
                actor_type="human",
                actor_ref="dean-rivera",
                payload={"notice_id": notice_1, "snapshot_id": snap_1},
            ),
            _event_row(
                3,
                card_id=CARD_1,
                literal="notice.dispatched",
                payload={
                    "notice_id": notice_1,
                    "signed_count": 80,
                    "recipient_count": 80,
                    "withdrawn_count": 0,
                },
            ),
        ]
        self.db.seed_events(T1, rows_80)
        plan_80 = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan_80["subject_count"], 80)
        self.assertFalse(plan_80["requires_dual_control"])
        bundle_80 = export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(len(bundle_80["events"]), 3)

        # 2. Ordinary 51-recipient reassessed card -> subject_count == 51 (ALLOWED!)
        rows_51 = [
            _event_row(
                1,
                card_id=CARD_1,
                literal="impact.assessed",
                payload={"snapshot_id": snap_1, "recipient_count": 51},
            ),
            _event_row(
                2,
                card_id=CARD_1,
                literal="notice.approved",
                actor_type="human",
                actor_ref="dean-rivera",
                payload={"notice_id": notice_1, "snapshot_id": snap_1},
            ),
            _event_row(
                3,
                card_id=CARD_1,
                literal="notice.dispatched",
                payload={
                    "notice_id": notice_1,
                    "signed_count": 51,
                    "recipient_count": 51,
                },
            ),
            _event_row(
                4,
                card_id=CARD_1,
                literal="impact.assessed",
                payload={"snapshot_id": snap_2, "recipient_count": 51},
            ),
            _event_row(
                5,
                card_id=CARD_1,
                literal="impact.reassessed",
                payload={
                    "notice_id": notice_1,
                    "snapshot_id": snap_2,
                    "previous_count": 51,
                    "recipient_count": 51,
                },
            ),
        ]
        self.db.seed_events(T1, rows_51)
        plan_51 = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan_51["subject_count"], 51)
        self.assertFalse(plan_51["requires_dual_control"])
        bundle_51 = export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(len(bundle_51["events"]), 5)

        # 3. Distinct notices (n1: 80, n2: 80) -> strictly additive (160 > 150, REFUSED!)
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    literal="notice.dispatched",
                    payload={"notice_id": notice_1, "recipient_count": 80},
                ),
                _event_row(
                    2,
                    card_id=CARD_1,
                    literal="notice.dispatched",
                    payload={"notice_id": notice_2, "recipient_count": 80},
                ),
            ],
        )
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            160,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # 4. Two distinct notices sharing a snapshot_id cannot collapse together -> REFUSED!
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
                    literal="notice.approved",
                    payload={"notice_id": notice_1, "snapshot_id": snap_1},
                ),
                _event_row(
                    3,
                    card_id=CARD_1,
                    literal="notice.approved",
                    payload={"notice_id": notice_2, "snapshot_id": snap_1},
                ),
                _event_row(
                    4,
                    card_id=CARD_1,
                    literal="notice.dispatched",
                    payload={"notice_id": notice_1, "recipient_count": 80},
                ),
                _event_row(
                    5,
                    card_id=CARD_1,
                    literal="notice.dispatched",
                    payload={"notice_id": notice_2, "recipient_count": 80},
                ),
            ],
        )
        self.assertGreaterEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            160,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # 5. Distinct cards reusing same notice_id & snapshot_id -> 160 (REFUSED!)
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    literal="notice.dispatched",
                    payload={"notice_id": notice_1, "recipient_count": 80},
                ),
                _event_row(
                    2,
                    card_id=CARD_2,
                    literal="notice.dispatched",
                    payload={"notice_id": notice_1, "recipient_count": 80},
                ),
            ],
        )
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            160,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # 6. Unlinked impact.assessed (snap1: 80, snap2: 80, no linking notice event) -> 160 (REFUSED!)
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
                    literal="impact.assessed",
                    payload={"snapshot_id": snap_2, "recipient_count": 80},
                ),
            ],
        )
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            160,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # 7. Malformed/non-UUID IDs -> strictly additive (160, REFUSED!)
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    literal="impact.assessed",
                    payload={"snapshot_id": "not-a-uuid", "recipient_count": 80},
                ),
                _event_row(
                    2,
                    card_id=CARD_1,
                    literal="notice.approved",
                    payload={"notice_id": "not-a-uuid-2", "snapshot_id": "not-a-uuid"},
                ),
                _event_row(
                    3,
                    card_id=CARD_1,
                    literal="notice.dispatched",
                    payload={"notice_id": "not-a-uuid-2", "recipient_count": 80},
                ),
            ],
        )
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            160,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    def test_sk_r2_p1_2_folded_ceremony_rows_do_not_self_invalidate_bulk_export(self):
        # 1. Start with 155 distinct subjects -> plan_bulk_export returns 155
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
        self.assertTrue(plan["requires_dual_control"])

        # 2. Initiate + countersign dual-control request for 155 subjects
        req = _grant_bulk_export(
            self.conn,
            card_id=CARD_1,
            subject_count=155,
            first_actor_ref="dean-rivera",
            second_actor_ref="shield-officer",
        )

        # 3. Simulate worker folding the ceremony's initiated + countersigned rows
        # into spine.events BEFORE export_card() executes!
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

        # Without dual_control_request_id -> still refuses (157 > 150)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # With the active req.request_id -> excludes ONLY this ceremony's folded rows,
        # preserving subject_count == 155 so action_commitment matches and export succeeds!
        bundle = export_mod.export_card(
            self.conn,
            tenant_id=T1,
            card_id=CARD_1,
            dual_control_request_id=req.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=20),
        )
        self.assertEqual(len(bundle["events"]), 157)
        self.assertEqual(self.db.requests[req.request_id]["state"], "consumed")

        # 4. Unrelated dual-control rows from another request_id are NEVER excluded!
        other_req_id = "00000000-0000-4000-8000-0000000099aa"
        req2 = _grant_bulk_export(
            self.conn,
            card_id=CARD_1,
            subject_count=155,
            first_actor_ref="dean-rivera",
            second_actor_ref="shield-officer",
        )
        rows_with_unrelated = list(base_rows) + [
            _event_row(
                156,
                card_id=None,
                literal="access.holder_registered",
                actor_type="human",
                actor_ref="provost-chen",
                payload={
                    "scope": "dual_control",
                    "act": "initiated",
                    "request_id": other_req_id,
                    "power_kind": "bulk_person_export",
                },
            ),
            _event_row(
                157,
                card_id=None,
                literal="access.holder_registered",
                actor_type="human",
                actor_ref="ops-approver",
                payload={
                    "scope": "dual_control",
                    "act": "countersigned",
                    "request_id": other_req_id,
                    "power_kind": "bulk_person_export",
                },
            ),
        ]
        self.db.seed_events(T1, rows_with_unrelated)
        # req2 was committed to 155, NOT 157 -> unrelated rows keep count at 157 -> mismatch!
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=req2.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )

        # 5. Anti-evasion: 200 crafted rows tagged with a bogus request_id cannot drop
        # subject_count <= threshold to bypass dual control!
        bogus_req = "00000000-0000-4000-8000-00000000dead"
        crafted_rows = [_event_row(1, card_id=CARD_1, payload={})] + [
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
                },
            )
            for i in range(200)
        ]
        self.db.seed_events(T1, crafted_rows)
        with self.assertRaises((ValueError, PermissionError)):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=bogus_req,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )

    def test_sk_r2_p2_1_invisible_or_control_padded_anonymous_refs_do_not_collapse(self):
        for label, bad_ref in (
            ("zwsp_anonymous", "\u200banonymous"),
            ("braille_anonymous", "\u2800anonymous"),
            ("ctrl_anonymous", "\x01anonymous"),
            ("zwsp_named", "stu-1\u200b"),
        ):
            with self.subTest(padded_ref=label):
                rows_actor = [
                    _event_row(
                        i + 1,
                        card_id=CARD_1,
                        actor_type="human",
                        actor_ref=bad_ref,
                        payload={},
                    )
                    for i in range(200)
                ]
                self.db.seed_events(T1, rows_actor)
                self.assertEqual(
                    export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                        "subject_count"
                    ],
                    200,
                )
                with self.assertRaises(PermissionError):
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

                rows_payload = [
                    _event_row(
                        i + 1,
                        card_id=CARD_1,
                        actor_type="system_job",
                        actor_ref="worker",
                        payload={"member_ref": bad_ref},
                    )
                    for i in range(200)
                ]
                self.db.seed_events(T1, rows_payload)
                self.assertEqual(
                    export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                        "subject_count"
                    ],
                    200,
                )
                with self.assertRaises(PermissionError):
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

    def test_sk_r2_p2_2_exact_str_literal_and_scope_and_in_tx_clock_timestamp(self):
        class _EvilLiteral(str):
            def __str__(self) -> str:
                return "harmless.literal"

        class _EvilScope(str):
            def casefold(self) -> str:
                return "card_view"

        # 1. Exact str required on event_literal (str subclass fails closed)
        self.db.seed_events(
            T1,
            [
                _event_row(
                    i + 1,
                    card_id=CARD_1,
                    literal=_EvilLiteral("appeal.routed"),
                    payload={"to": f"seat-{i:04d}@example.edu"},
                )
                for i in range(200)
            ],
        )
        with self.assertRaises(PermissionError):
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # 2. Exact str required on access.door_answered scope (str subclass fails closed)
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    literal="access.door_answered",
                    payload={"scope": _EvilScope("record_request"), "count": 500},
                )
            ],
        )
        with self.assertRaises(PermissionError):
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # 3. Default clock_timestamp() runs INSIDE the locked transaction AFTER FOR UPDATE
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
        self.assertGreaterEqual(
            tx_depth,
            1,
            "SELECT clock_timestamp() must execute inside an active transaction",
        )
        self.assertTrue(
            had_lock,
            "SELECT clock_timestamp() must execute AFTER acquiring FOR UPDATE row lock",
        )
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

        # 4. If clock advances past expires_at while acquiring FOR UPDATE, export refuses!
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

    # ── 13. Brutal Local Attacker Round 3 cures (1 P0 / 2 P1 / 1 P2) ───

    def test_attacker_r3_p0_subjects_container_bypass_and_denylist_closed(self):
        emails_200 = [f"subj-victim-{i:04d}@example.edu" for i in range(200)]

        # 5 concrete exploits that previously bypassed via "subjects"
        exploit_cases = [
            (
                "members_subjects_map",
                "report.received",
                {"members": {"subjects": {e: 1 for e in emails_200}}},
            ),
            (
                "members_list_item_subjects_card_on_member_view",
                "access.member_view",
                {"members": [{"subjects": {"card": emails_200}}]},
            ),
            (
                "subjects_arbitrary_items_list",
                "report.received",
                {"subjects": {"items": emails_200}},
            ),
            (
                "subjects_email_keys_map",
                "report.received",
                {"subjects": {e: "affected" for e in emails_200}},
            ),
            (
                "subjects_card_list_on_non_access_literal",
                "report.received",
                {"subjects": {"card": emails_200}},
            ),
            (
                "subjects_arbitrary_items_on_member_view",
                "access.member_view",
                {"subjects": {"items": emails_200}},
            ),
        ]
        for label, lit, payload in exploit_cases:
            with self.subTest(exploit=label):
                self.db.seed_events(
                    T1,
                    [_event_row(1, card_id=CARD_1, literal=lit, payload=payload)],
                )
                plan = export_mod.plan_bulk_export(
                    self.conn, tenant_id=T1, card_id=CARD_1
                )
                self.assertGreaterEqual(plan["subject_count"], 200)
                with self.assertRaises(PermissionError):
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Non-regression: access.member_view / export_generated / audience_viewed
        # internal-ID buckets stay 0 while nested counts inside them are still scanned.
        for access_lit in (
            "access.member_view",
            "access.export_generated",
            "access.audience_viewed",
        ):
            with self.subTest(access_lit=access_lit):
                self.db.seed_events(
                    T1,
                    [
                        _event_row(
                            1,
                            card_id=CARD_1,
                            literal=access_lit,
                            payload={
                                "scope": "card_view",
                                "subjects": {
                                    "card": [CARD_1],
                                    "notice": ["00000000-0000-4000-8000-000000000009"],
                                    "record_request": ["rr-0001"],
                                },
                                "count": 200,
                            },
                        )
                    ],
                )
                self.assertEqual(
                    export_mod.plan_bulk_export(
                        self.conn, tenant_id=T1, card_id=CARD_1
                    )["subject_count"],
                    0,
                )

    def test_attacker_r3_p1_real_production_notice_approval_snapshot_lineage(self):
        # Nonexistent "notice.composed" is removed from _NOTICE_LINEAGE_LITERALS.
        self.assertNotIn("notice.composed", export_mod._NOTICE_LINEAGE_LITERALS)

        snap_1 = "00000000-0000-4000-8000-00000000a201"
        snap_2 = "00000000-0000-4000-8000-00000000a202"
        notice_1 = "00000000-0000-4000-8000-00000000b201"
        notice_2 = "00000000-0000-4000-8000-00000000b202"
        approval_1 = "00000000-0000-4000-8000-00000000c201"

        # 1. EXACT real compose.py + send.py payloads (NO snapshot_id in notice.drafted/
        # notice.approved/notice.dispatched!) + spine.notices JOIN spine.approvals link:
        # 80-recipient single card -> subject_count == 80 (ALLOWED!)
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
            ],
        )
        plan_80 = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan_80["subject_count"], 80)
        self.assertFalse(plan_80["requires_dual_control"])
        bundle_80 = export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(len(bundle_80["events"]), 4)

        # 2. Real production 76-recipient reassessed card (S1 linked via DB approval,
        # S2 linked via impact.reassessed payload) -> subject_count == 76 (ALLOWED!)
        self.db.seed_events(
            T1,
            [
                _event_row(
                    1,
                    card_id=CARD_1,
                    literal="impact.assessed",
                    payload={"snapshot_id": snap_1, "recipient_count": 76},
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
                        "signed_count": 76,
                        "recipient_count": 76,
                        "withdrawn_count": 0,
                    },
                ),
                _event_row(
                    5,
                    card_id=CARD_1,
                    literal="impact.assessed",
                    payload={"snapshot_id": snap_2, "recipient_count": 76},
                ),
                _event_row(
                    6,
                    card_id=CARD_1,
                    literal="impact.reassessed",
                    payload={
                        "notice_id": notice_1,
                        "snapshot_id": snap_2,
                        "previous_count": 76,
                        "recipient_count": 76,
                    },
                ),
            ],
        )
        plan_76 = export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(plan_76["subject_count"], 76)
        self.assertFalse(plan_76["requires_dual_control"])
        bundle_76 = export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
        self.assertEqual(len(bundle_76["events"]), 6)

        # 3. Anti-evasion: shared-snapshot bridge across 2 notices in DB stays additive!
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
        self.assertGreaterEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            160,
        )
        with self.assertRaises(PermissionError):
            export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)
        self.db.fake_snapshot_notice_links.clear()

    def test_attacker_r3_p1_ceremony_exclusion_requires_act_target_ref_and_bounded_per_act(
        self,
    ):
        # 151 real student rows + valid grant committed to 151 subjects
        base_151 = [
            _event_row(
                i + 1,
                card_id=CARD_1,
                literal="delivery.endpoint_suppressed",
                payload={"member_ref": f"stu-{i:04d}"},
            )
            for i in range(151)
        ]
        self.db.seed_events(T1, base_151)
        req_151 = _grant_bulk_export(
            self.conn,
            card_id=CARD_1,
            subject_count=151,
            first_actor_ref="dean-rivera",
            second_actor_ref="shield-officer",
        )
        scope_card_1 = export_mod.export_scope_for_card(CARD_1, scoped=False)

        # (a) 200 crafted rows missing "act" MUST NOT be excluded (351 != 151 -> refused!)
        rows_missing_act = list(base_151) + [
            _event_row(
                152 + i,
                card_id=None,
                literal="access.holder_registered",
                actor_type="human",
                actor_ref=f"smuggled-no-act-{i:04d}",
                payload={
                    "scope": "dual_control",
                    "request_id": req_151.request_id,
                    "power_kind": "bulk_person_export",
                    "target_ref": scope_card_1,
                },
            )
            for i in range(200)
        ]
        self.db.seed_events(T1, rows_missing_act)
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=req_151.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )

        # (b) 200 crafted rows with act="initiated" + matching request_id + matching
        # target_ref MUST cap exclusion at ONE initiated row (350 != 151 -> refused!)
        rows_flood = list(base_151) + [
            _event_row(
                152 + i,
                card_id=None,
                literal="access.holder_registered",
                actor_type="human",
                actor_ref=f"smuggled-flood-{i:04d}",
                payload={
                    "scope": "dual_control",
                    "act": "initiated" if i % 2 == 0 else "countersigned",
                    "request_id": req_151.request_id,
                    "power_kind": "bulk_person_export",
                    "target_ref": scope_card_1,
                },
            )
            for i in range(200)
        ]
        self.db.seed_events(T1, rows_flood)
        with self.assertRaises(ValueError):
            export_mod.export_card(
                self.conn,
                tenant_id=T1,
                card_id=CARD_1,
                dual_control_request_id=req_151.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )

        # (c) Rows with wrong target_ref (e.g. CARD_2) MUST NOT be excluded (153 != 151)
        rows_wrong_target = list(base_151) + [
            _event_row(
                152,
                card_id=None,
                literal="access.holder_registered",
                actor_type="human",
                actor_ref="dean-rivera",
                payload={
                    "scope": "dual_control",
                    "act": "initiated",
                    "request_id": req_151.request_id,
                    "power_kind": "bulk_person_export",
                    "target_ref": export_mod.export_scope_for_card(CARD_2, scoped=False),
                },
            ),
            _event_row(
                153,
                card_id=None,
                literal="access.holder_registered",
                actor_type="human",
                actor_ref="shield-officer",
                payload={
                    "scope": "dual_control",
                    "act": "countersigned",
                    "request_id": req_151.request_id,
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
                dual_control_request_id=req_151.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )
        # Grant was NEVER burned by any of the three refused attempts!
        self.assertEqual(self.db.requests[req_151.request_id]["state"], "countersigned")

    def test_attacker_r3_p2_nfkc_fullwidth_anonymous_and_combining_marks_do_not_collapse(
        self,
    ):
        for label, bad_ref in (
            ("fullwidth_anonymous", "\uff41\uff4e\uff4f\uff4e\uff59\uff4d\uff4f\uff55\uff53"),
            ("fullwidth_ANONYMOUS", "\uff21\uff2e\uff2f\uff2e\uff39\uff2d\uff2f\uff35\uff33"),
            ("standalone_combining_acute", "\u0301"),
            ("multiple_combining_marks", "\u0301\u0308"),
        ):
            with self.subTest(bad_ref=label):
                rows = [
                    _event_row(
                        i + 1,
                        card_id=CARD_1,
                        actor_type="human",
                        actor_ref=bad_ref,
                        payload={},
                    )
                    for i in range(200)
                ]
                self.db.seed_events(T1, rows)
                self.assertEqual(
                    export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                        "subject_count"
                    ],
                    200,
                )
                with self.assertRaises(PermissionError):
                    export_mod.export_card(self.conn, tenant_id=T1, card_id=CARD_1)

        # Non-regression: accented real name ("Jose\u0301") still deduplicates cleanly!
        rows_accented = [
            _event_row(
                i + 1,
                card_id=CARD_1,
                actor_type="human",
                actor_ref="Jose\u0301",
                payload={},
            )
            for i in range(200)
        ]
        self.db.seed_events(T1, rows_accented)
        self.assertEqual(
            export_mod.plan_bulk_export(self.conn, tenant_id=T1, card_id=CARD_1)[
                "subject_count"
            ],
            1,
        )


if __name__ == "__main__":
    unittest.main()
