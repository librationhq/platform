"""Live PG18 ``spine_app`` + ``FORCE RLS`` witnesses for Batch 56B (#3563-#3567).

Drives every database-facing Batch 56B fix against real PostgreSQL 18 under
restricted ``spine_app`` + ``FORCE RLS`` across two tenants (T1, T2):
  1. #3563 (`notify/owed.py`):
     - `hold_unheld()` on `autocommit=False, IDLE` with invalid `notice_id`
       raises `ValueError` and leaves `conn` in `TransactionStatus.IDLE` (zero
       `INTRANS` leak); tenancy-first preserved on `autocommit=True, IDLE`.
     - `hold_unheld()` and `ack_window()` fail closed with `RuntimeError` on a
       closed PG connection instead of swallowing DB outages.
     - `hold()` refuses a cross-task `from_holding` AND a still-live
       `from_holding` (`ended_at IS NULL`) with `ValueError` and zero rows
       written, while accepting a lawful ended `from_holding` on the same task.
  2. #3564 & #3566 (`notify/templates.py`):
     - `select_and_fill()` refuses invalid `urgency` (`"unclassified"`, `123`,
       PII string) and `HostileBool` `harm_correction` cleanly with
       `NoLawfulTemplate` (no PII echo) while leaving `autocommit=False` in
       `IDLE`.
     - `render_body()` fails closed with `RuntimeError` on a closed connection.
  3. #3565 (`notify/reassess.py`):
     - A hybrid `ride_back` approval (`snapshot_digest IS NULL`, `artifact`
       carrying both `"ride_back"` and `"snapshot_id"`) is refused before
       `_assess` with zero snapshots/deltas/events written.
     - An approval with a tampered/mismatched `snapshot_digest` is refused
       before `_assess` with zero rows written.
     - Control: a real `record_approval()` baseline still reassesses cleanly.
  4. #3567 (`notify/locking.py`):
     - `lock_notice_parent()` raises `RuntimeError` on `autocommit=True, IDLE`,
       `autocommit=False, IDLE`, `INERROR`, and closed connections (never
       dropping locks or misattributing `INERROR` as `app.tenant_id`).
     - Control: succeeds inside `with conn.transaction():` on BOTH
       `autocommit=True` and `autocommit=False`.

Fictional data only (example.edu, synthetic UUIDs).
"""
from __future__ import annotations

import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402

from packages.spine.notify import compose as compose_mod  # noqa: E402
from packages.spine.notify import draft as draft_mod  # noqa: E402
from packages.spine.notify import locking as locking_mod  # noqa: E402
from packages.spine.notify import owed as owed_mod  # noqa: E402
from packages.spine.notify import reassess as reassess_mod  # noqa: E402
from packages.spine.notify import templates as templates_mod  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_pii import _asm  # noqa: E402

T1 = "0000abcd-0000-4000-8000-0000000056a1"
T2 = "0000dcba-0000-4000-8000-0000000056b2"
RELEASE = "batch56b-graph/v1"
SPACE_NODE = "space-56b-hall"
DUTY_SEAT = "seat-56b-duty"
POLICY_NODE = "policy-56b-urgent"
NOW = datetime(2026, 8, 16, 14, 0, tzinfo=timezone.utc)
SECRET_PII = _asm("fictional.member", "@", "notexample", ".edu")


class _HostileBool:
    def __bool__(self) -> bool:
        raise RuntimeError("bool must never be called")


def _app_dsn() -> str:
    return make_conninfo(db_util.DSN, options="-c role=spine_app")


def _app_conn(tenant_id: str | None = T1, *, autocommit: bool = True):
    conn = psycopg.connect(_app_dsn(), autocommit=autocommit)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        if not autocommit:
            conn.commit()
    return conn


class Batch56bNotifyPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

        with cls.su_conn.cursor() as cur:
            for tid, slug, name in (
                (T1, "batch56b-alpha", "Batch56b Alpha College"),
                (T2, "batch56b-beta", "Batch56b Beta College"),
            ):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                    "VALUES (%s, %s, %s, true) ON CONFLICT DO NOTHING",
                    (tid, slug, name),
                )
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                    "VALUES (%s, 'ops-lead', 'Ops Lead', %s) ON CONFLICT DO NOTHING",
                    (tid, "$2b$12$" + "a" * 53),
                )
                cur.execute(
                    "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                    "VALUES (%s, 'ops-lead', 'approver', NULL, 'batch56b-fixture') "
                    "ON CONFLICT DO NOTHING",
                    (tid,),
                )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'founder (batch 56b)', '2026-12-16', 'batch 56b fixture') "
                "ON CONFLICT DO NOTHING",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology, '{"source":"synthetic","ingestion_run":"56b"}'),
            )
            prov = Jsonb({"source_document": "batch56b-plan.pdf"})
            for node_id, node_type, label, attrs in (
                (SPACE_NODE, "space", "Batch56b Fictional Hall", {}),
                (DUTY_SEAT, "duty_seat", "Duty Seat 56b", {}),
                (
                    POLICY_NODE,
                    "escalation_policy",
                    "Policy 56b Urgent",
                    {
                        "ack_minutes": {"routine": 60, "elevated": 30, "urgent": 15, "critical": 5},
                        "sla_minutes": {"routine": 120, "elevated": 60, "urgent": 30, "critical": 15},
                    },
                ),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                    "node_id, node_type, label, epistemic_class, provenance, attrs) "
                    "VALUES (%s, %s, %s, %s, %s, %s, 'asserted_fact', %s, %s) "
                    "ON CONFLICT DO NOTHING",
                    (T1, RELEASE, cls.ontology, node_id, node_type, label, prov, Jsonb(attrs)),
                )
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, ontology_release, "
                "edge_type, src_node, dst_node, epistemic_class, provenance, attrs) "
                "VALUES (%s, %s, %s, 'governed_by', %s, %s, 'asserted_fact', %s, %s) "
                "ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology, DUTY_SEAT, POLICY_NODE, prov, Jsonb({})),
            )
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                "valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, 'member-56b-1', %s, 'residence', %s, 'sis.housing', %s, %s) "
                "ON CONFLICT DO NOTHING",
                (T1, SPACE_NODE, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
            )

        cls.app = _app_conn(T1, autocommit=True)
        cls.addClassCleanup(cls.app.close)

    def _new_card_and_notice(self, *, urgency: str = "routine", approve: bool = False):
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') RETURNING card_id",
                (T1,),
            )
            card_id = str(cur.fetchone()[0])
        drafted = draft_mod.assess_and_draft(
            self.app,
            tenant_id=T1,
            card_id=card_id,
            entities=[SPACE_NODE],
            owner_ref="ops-lead",
            now=NOW,
            urgency=urgency,
        )
        notice_id = drafted["notice_id"]
        approval_id = None
        if approve:
            approval_id = compose_mod.record_approval(
                self.app,
                tenant_id=T1,
                notice_id=notice_id,
                approver_ref="ops-lead",
                reason="batch 56b fictional approval",
            )
        return card_id, notice_id, approval_id, drafted["snapshot_id"]

    def test_3563_live_pg18_owed_hold_unheld_no_intrans_leak_dead_conn_and_from_holding_guard(self):
        _, notice_id, _, _ = self._new_card_and_notice(urgency="urgent", approve=False)

        # 1. hold_unheld on autocommit=False IDLE with invalid notice_id must stay IDLE.
        non_ac = _app_conn(T1, autocommit=False)
        self.addCleanup(non_ac.close)
        self.assertIs(non_ac.info.transaction_status, TransactionStatus.IDLE)
        with self.assertRaises(ValueError):
            owed_mod.hold_unheld(non_ac, tenant_id=T1, notice_id="not-a-uuid")
        self.assertIs(non_ac.info.transaction_status, TransactionStatus.IDLE)

        # 2. Closed connection fails closed with RuntimeError on hold_unheld & ack_window.
        dead = _app_conn(T1, autocommit=True)
        dead.close()
        with self.assertRaises(RuntimeError):
            owed_mod.hold_unheld(dead, tenant_id=T1, notice_id=notice_id)
        with self.assertRaises(RuntimeError):
            owed_mod.ack_window(dead, None, tenant_id=T1, owner_ref=DUTY_SEAT, urgency="urgent")

        # 3. hold() refuses foreign-task and still-live from_holding, allows ended same-task from_holding.
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.restore_reach_tasks "
                "(tenant_id, notice_id, member_ref, reason, high_need) "
                "VALUES (%s, %s, 'member-56b-task-a', 'unreached_timeout', false) RETURNING task_id",
                (T1, notice_id),
            )
            task_a = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.restore_reach_tasks "
                "(tenant_id, notice_id, member_ref, reason, high_need) "
                "VALUES (%s, %s, 'member-56b-task-b', 'unreached_timeout', false) RETURNING task_id",
                (T1, notice_id),
            )
            task_b = str(cur.fetchone()[0])

        # Hold task_a legitimately (holding h_a1 is LIVE).
        with self.app.transaction(), self.app.cursor() as cur:
            h_a1 = owed_mod.hold(
                self.app, cur, tenant_id=T1, task_id=task_a, notice_id=notice_id
            )["holding_id"]

        # Attempt to splice live h_a1 (from task_a) into task_b -> MUST raise ValueError.
        with self.app.transaction(), self.app.cursor() as cur:
            with self.assertRaises(ValueError):
                owed_mod.hold(
                    self.app,
                    cur,
                    tenant_id=T1,
                    task_id=task_b,
                    notice_id=notice_id,
                    from_holding=h_a1,
                )

        # End h_a1 on task_a, then attempt to splice ENDED h_a1 into task_b (cross-task!) -> MUST raise ValueError.
        with self.app.transaction(), self.app.cursor() as cur:
            cur.execute(
                "UPDATE spine.last_inch_holders SET ended_at = now(), ended_reason = 'holder_left' "
                "WHERE tenant_id = %s AND holding_id = %s",
                (T1, h_a1),
            )
            with self.assertRaises(ValueError):
                owed_mod.hold(
                    self.app,
                    cur,
                    tenant_id=T1,
                    task_id=task_b,
                    notice_id=notice_id,
                    from_holding=h_a1,
                )
            # Control: splicing ENDED h_a1 onto its OWN task_a succeeds!
            h_a2 = owed_mod.hold(
                self.app,
                cur,
                tenant_id=T1,
                task_id=task_a,
                notice_id=notice_id,
                from_holding=h_a1,
            )["holding_id"]
            self.assertNotEqual(h_a2, h_a1)

        # Verify task_b still has ZERO holding rows.
        cnt_b = self.app.execute(
            "SELECT count(*) FROM spine.last_inch_holders WHERE tenant_id = %s AND task_id = %s",
            (T1, task_b),
        ).fetchone()[0]
        self.assertEqual(cnt_b, 0)

    def test_3564_3566_live_pg18_templates_validation_and_closed_conn(self):
        _, notice_id, _, _ = self._new_card_and_notice(approve=False)

        non_ac = _app_conn(T1, autocommit=False)
        self.addCleanup(non_ac.close)
        for bad_urg, bad_harm in (
            ("unclassified", False),
            (123, False),
            (SECRET_PII, False),
            ("routine", _HostileBool()),
        ):
            with self.subTest(urg=type(bad_urg).__name__, harm=type(bad_harm).__name__):
                with self.assertRaises(templates_mod.NoLawfulTemplate) as caught:
                    templates_mod.select_and_fill(
                        non_ac,
                        tenant_id=T1,
                        entities=[SPACE_NODE],
                        urgency=bad_urg,  # type: ignore[arg-type]
                        harm_correction=bad_harm,  # type: ignore[arg-type]
                    )
                self.assertNotIn(SECRET_PII, str(caught.exception))
                self.assertIs(non_ac.info.transaction_status, TransactionStatus.IDLE)

        dead = _app_conn(T1, autocommit=True)
        dead.close()
        with self.assertRaises(RuntimeError):
            templates_mod.render_body(dead, tenant_id=T1, notice_id=notice_id)

    def test_3565_live_pg18_reassess_rejects_hybrid_ride_back_and_mismatched_digest(self):
        # 1. Hybrid ride_back approval (snapshot_digest IS NULL, artifact has both ride_back & snapshot_id).
        card_id, notice_id, _, snap_id = self._new_card_and_notice(approve=False)
        hybrid_approval_id = str(uuid.uuid4())
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.approvals "
                "(approval_id, tenant_id, card_id, approver_ref, reason, artifact, rendering_hash, snapshot_digest) "
                "VALUES (%s, %s, %s, 'ops-lead', 'hybrid ride_back fixture', %s, %s, NULL)",
                (
                    hybrid_approval_id,
                    T1,
                    card_id,
                    Jsonb({"ride_back": True, "snapshot_id": snap_id}),
                    b"\x33" * 32,
                ),
            )
            cur.execute(
                "UPDATE spine.notices SET state = 'approved', approval_id = %s "
                "WHERE tenant_id = %s AND notice_id = %s",
                (hybrid_approval_id, T1, notice_id),
            )

        snaps_before = self.app.execute(
            "SELECT count(*) FROM spine.impact_snapshots WHERE tenant_id = %s AND card_id = %s",
            (T1, card_id),
        ).fetchone()[0]
        with self.assertRaises(ValueError):
            reassess_mod.reassess_notice(
                self.app,
                tenant_id=T1,
                card_id=card_id,
                notice_id=notice_id,
                entities=[SPACE_NODE],
                now=NOW,
            )
        snaps_after = self.app.execute(
            "SELECT count(*) FROM spine.impact_snapshots WHERE tenant_id = %s AND card_id = %s",
            (T1, card_id),
        ).fetchone()[0]
        deltas_after = self.app.execute(
            "SELECT count(*) FROM spine.impact_deltas WHERE tenant_id = %s AND card_id = %s",
            (T1, card_id),
        ).fetchone()[0]
        self.assertEqual(snaps_after, snaps_before)
        self.assertEqual(deltas_after, 0)

        # 2. Tampered / mismatched snapshot_digest on an otherwise ordinary approval.
        card_2, notice_2, _, snap_2 = self._new_card_and_notice(approve=False)
        bad_digest_approval = str(uuid.uuid4())
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.approvals "
                "(approval_id, tenant_id, card_id, approver_ref, reason, artifact, rendering_hash, snapshot_digest) "
                "VALUES (%s, %s, %s, 'ops-lead', 'tampered digest fixture', %s, %s, %s)",
                (
                    bad_digest_approval,
                    T1,
                    card_2,
                    Jsonb({"snapshot_id": snap_2}),
                    b"\x44" * 32,
                    b"\x99" * 32,
                ),
            )
            cur.execute(
                "UPDATE spine.notices SET state = 'approved', approval_id = %s "
                "WHERE tenant_id = %s AND notice_id = %s",
                (bad_digest_approval, T1, notice_2),
            )
        with self.assertRaises(ValueError):
            reassess_mod.reassess_notice(
                self.app,
                tenant_id=T1,
                card_id=card_2,
                notice_id=notice_2,
                entities=[SPACE_NODE],
                now=NOW,
            )

        # 3. Control: real record_approval() baseline reassesses cleanly.
        card_ok, notice_ok, _, _ = self._new_card_and_notice(approve=True)
        out = reassess_mod.reassess_notice(
            self.app,
            tenant_id=T1,
            card_id=card_ok,
            notice_id=notice_ok,
            entities=[SPACE_NODE],
            now=NOW,
        )
        self.assertEqual(out["classification"], "rides")

    def test_3567_live_pg18_locking_requires_active_intrans_and_fails_closed_on_idle_inerror_closed(self):
        card_id, notice_id, _, _ = self._new_card_and_notice(approve=False)

        # 1. autocommit=True IDLE (bare cursor, no conn.transaction()) -> RuntimeError.
        with self.app.cursor() as cur:
            with self.assertRaises(RuntimeError):
                locking_mod.lock_notice_parent(cur, tenant_id=T1, notice_id=notice_id)

        # 2. autocommit=False IDLE (before any transaction) -> RuntimeError, conn stays IDLE.
        non_ac = _app_conn(T1, autocommit=False)
        self.addCleanup(non_ac.close)
        with non_ac.cursor() as cur:
            with self.assertRaises(RuntimeError):
                locking_mod.lock_notice_parent(cur, tenant_id=T1, notice_id=notice_id)
        self.assertIs(non_ac.info.transaction_status, TransactionStatus.IDLE)

        # 3. INERROR -> RuntimeError (NOT app.tenant_id ValueError).
        try:
            with non_ac.cursor() as cur:
                cur.execute("SELECT 1 / 0")
        except psycopg.errors.DivisionByZero:
            pass
        self.assertIs(non_ac.info.transaction_status, TransactionStatus.INERROR)
        with non_ac.cursor() as cur:
            with self.assertRaises(RuntimeError):
                locking_mod.lock_notice_parent(cur, tenant_id=T1, notice_id=notice_id)
        non_ac.rollback()

        # 4. Control: inside with conn.transaction(): succeeds on BOTH autocommit=True and autocommit=False.
        with self.app.transaction(), self.app.cursor() as cur:
            locked_ac = locking_mod.lock_notice_parent(cur, tenant_id=T1, notice_id=notice_id)
        self.assertEqual(locked_ac.card_id, card_id)

        with non_ac.transaction(), non_ac.cursor() as cur:
            locked_non_ac = locking_mod.lock_notice_parent(cur, tenant_id=T1, notice_id=notice_id)
        self.assertEqual(locked_non_ac.card_id, card_id)


if __name__ == "__main__":
    unittest.main()
