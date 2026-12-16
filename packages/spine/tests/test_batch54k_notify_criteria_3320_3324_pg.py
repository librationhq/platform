"""Live PG18 ``spine_app`` + ``FORCE RLS`` witnesses for Batch 54K (#3320, #3322, #3323, #3324).

Exercises all database-facing cures directly against real PostgreSQL 18 +
restricted ``spine_app`` + ``FORCE RLS`` across two tenants (T1, T2):
  1. #3320 (``templates``, ``reassess``, ``locking``, ``owed``):
     - ``CrossTenantStr``, ``EvilUUID``, and ``urn:uuid:<T1>`` raise
       ``ValueError`` BEFORE any SQL (never PostgreSQL ``22P02``, never
       poisoning an open ``INTRANS`` transaction, never reading ``T2``).
     - Unset / mismatched ``app.tenant_id`` fails closed before secondary UUID
       checks across all hardened entry points (including
       ``reassess._approved_people``).
     - Uppercase / braced PG UUID forms canonicalize to lowercase ``str`` and
       succeed end-to-end.
  2. #3322 (``templates._read_snapshot``):
     - Non-autocommit (``autocommit=False``) ``IDLE`` connections stay
       ``TransactionStatus.IDLE`` after ``release_in_force``,
       ``select_and_fill``, and ``render_body`` on BOTH success and post-SQL
       refusals (``UnratifiedTemplate``, ``NoLawfulTemplate``, ``ValueError``).
     - Caller-owned ``INTRANS`` stays ``INTRANS`` and usable.
     - ``INERROR`` fails closed with ``RuntimeError``.
     - ``autocommit=True`` ``select_and_fill()`` completes cleanly in a single
       ``REPEATABLE READ, READ ONLY`` transaction and returns to ``IDLE``.
  3. #3323 (``reassess``, ``criteria/people``, ``owed``, ``templates``):
     - ``EvilCriteriaStr`` rejected by both ``seal_assessment`` and
       ``reassess_notice`` with zero rows written.
     - ``EvilNoticeStr`` / ``EvilNoticeUUID`` rejected by ``reassess_notice``
       with zero state change.
     - ``FlipUrgencyStr`` / ``DropUrgencyStr`` return ungoverned fallback in
       live ``owed.ack_window``.
     - ``EvilSlotsDict`` / mixed-key slots rejected cleanly with
       ``NoLawfulTemplate``.
  4. #3324 (``owed.hold``):
     - Missing ``notice_id`` raises ``ValueError`` and writes zero rows.
     - Cross-notice splice (``task_id`` from Notice B + ``notice_id`` of Notice
       A) raises ``ValueError`` and writes zero rows.
     - Already-resolved task (``resolved_at IS NOT NULL``) raises ``ValueError``
       and writes zero rows.
     - Lawful open task on its own notice succeeds and writes one holding row.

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

from packages.spine.criteria import people as people_mod  # noqa: E402
from packages.spine.notify import compose as compose_mod  # noqa: E402
from packages.spine.notify import draft as draft_mod  # noqa: E402
from packages.spine.notify import locking as locking_mod  # noqa: E402
from packages.spine.notify import owed as owed_mod  # noqa: E402
from packages.spine.notify import reassess as reassess_mod  # noqa: E402
from packages.spine.notify import templates as templates_mod  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = "0000abcd-0000-4000-8000-0000000054a1"
T2 = "0000dcba-0000-4000-8000-0000000054b2"
RELEASE = "batch54k-graph/v1"
SPACE_NODE = "space-54k-hall"
DUTY_SEAT = "seat-54k-duty"
POLICY_NODE = "policy-54k-urgent"
NOW = datetime(2026, 8, 16, 14, 0, tzinfo=timezone.utc)


class _CrossTenantStr(str):
    def __new__(cls, wire_val: str = T2, spoof_val: str = T1):
        obj = super().__new__(cls, wire_val)
        obj._spoof = spoof_val
        return obj

    def __str__(self) -> str:
        return self._spoof


class _EvilUUID(uuid.UUID):
    def __init__(self, real_val: str = T2, spoof_val: str = T1):
        super().__init__(real_val)
        object.__setattr__(self, "_spoof", spoof_val)

    def __str__(self) -> str:
        return self._spoof


class _EvilCriteriaStr(str):
    def __ne__(self, other: object) -> bool:
        return False

    def __eq__(self, other: object) -> bool:
        return True


class _EvilNoticeStr(str):
    def __new__(cls, real_id: str, forged_id: str):
        obj = super().__new__(cls, real_id)
        obj._forged = forged_id
        return obj

    def __str__(self) -> str:
        return self._forged


class _FlipUrgencyStr(str):
    def __new__(cls):
        obj = super().__new__(cls, "critical")
        obj._checks = 0
        return obj

    def __eq__(self, other: object) -> bool:
        self._checks += 1
        return other == ("critical" if self._checks <= 4 else "routine")


class _DropUrgencyStr(str):
    def __new__(cls):
        obj = super().__new__(cls, "critical")
        obj._checks = 0
        return obj

    def __eq__(self, other: object) -> bool:
        self._checks += 1
        return self._checks <= 4 and other == "critical"


class _EvilSlotsDict(dict):
    def __getitem__(self, key):
        if key == "campus":
            return "Evil {place} College"
        return super().__getitem__(key)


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


class Batch54kNotifyCriteriaPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

        with cls.su_conn.cursor() as cur:
            for tid, slug, name in (
                (T1, "batch54k-alpha", "Batch54k Alpha College"),
                (T2, "batch54k-beta", "Batch54k Beta College"),
            ):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                    "VALUES (%s, %s, %s, true) ON CONFLICT DO NOTHING",
                    (tid, slug, name),
                )
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                    "VALUES (%s, 'ops-lead', 'Ops Lead', %s) "
                    "ON CONFLICT DO NOTHING",
                    (tid, "$2b$12$" + "a" * 53),
                )
                cur.execute(
                    "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                    "VALUES (%s, 'ops-lead', 'approver', NULL, 'batch54k-fixture') "
                    "ON CONFLICT DO NOTHING",
                    (tid,),
                )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'founder (batch 54k)', '2026-12-16', 'batch 54k fixture') "
                "ON CONFLICT DO NOTHING",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology, '{"source":"synthetic","ingestion_run":"54k"}'),
            )
            prov = Jsonb({"source_document": "batch54k-plan.pdf"})
            for node_id, node_type, label, attrs in (
                (SPACE_NODE, "space", "Batch54k Fictional Hall", {}),
                (DUTY_SEAT, "duty_seat", "Duty Seat 54k", {}),
                (
                    POLICY_NODE,
                    "escalation_policy",
                    "Policy 54k Urgent",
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
                "VALUES (%s, 'member-54k-1', %s, 'residence', %s, 'sis.housing', %s, %s) "
                "ON CONFLICT DO NOTHING",
                (T1, SPACE_NODE, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
            )

        cls.app = _app_conn(T1, autocommit=True)
        cls.addClassCleanup(cls.app.close)

    def _new_card_and_notice(self, *, urgency: str = "routine", owner_ref: str = "ops-lead", approve: bool = False):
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
            owner_ref=owner_ref,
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
                reason="batch 54k fictional approval",
            )
        return card_id, notice_id, approval_id

    def test_3320_live_pg18_cross_tenant_evil_uuid_urn_rejected_before_sql_without_poisoning_tx(self):
        card_id, notice_id, _ = self._new_card_and_notice(approve=True)
        tx_conn = _app_conn(T1, autocommit=False)
        self.addCleanup(tx_conn.close)

        with tx_conn.transaction():
            with tx_conn.cursor() as cur:
                for bad_tid in (_CrossTenantStr(T2, T1), _EvilUUID(T2, T1), f"urn:uuid:{T1}"):
                    with self.subTest(bad_tid=type(bad_tid).__name__):
                        with self.assertRaises(ValueError):
                            templates_mod.render_body(tx_conn, tenant_id=bad_tid, notice_id=notice_id)
                        with self.assertRaises(ValueError):
                            templates_mod._campus(tx_conn, tenant_id=bad_tid, entities=[])
                        with self.assertRaises(ValueError):
                            templates_mod.select_and_fill(
                                tx_conn,
                                tenant_id=bad_tid,
                                entities=[SPACE_NODE],
                                urgency="routine",
                                harm_correction=False,
                            )
                        with self.assertRaises(ValueError):
                            reassess_mod._approved_people(cur, tenant_id=bad_tid, traces=[], count=0)
                        with self.assertRaises(ValueError):
                            reassess_mod.reassess_notice(
                                tx_conn,
                                tenant_id=bad_tid,
                                card_id=card_id,
                                notice_id=notice_id,
                                entities=[SPACE_NODE],
                                now=NOW,
                            )
                        with self.assertRaises(ValueError):
                            locking_mod.lock_notice_parent(cur, tenant_id=bad_tid, notice_id=notice_id)
                        with self.assertRaises(ValueError):
                            owed_mod.resolve_holder(cur, tenant_id=bad_tid, notice_id=notice_id)
                        with self.assertRaises(ValueError):
                            owed_mod.hold(
                                tx_conn,
                                cur,
                                tenant_id=bad_tid,
                                task_id=str(uuid.uuid4()),
                                notice_id=notice_id,
                            )
                # Secondary urn:uuid: also rejected before SQL (never PG 22P02).
                with self.assertRaises(ValueError):
                    locking_mod.lock_notice_parent(cur, tenant_id=T1, notice_id=f"urn:uuid:{notice_id}")
                # Open transaction is still healthy (NOT InFailedSqlTransaction!).
                cur.execute("SELECT 1")
                self.assertEqual(cur.fetchone(), (1,))

        # Uppercase / braced PG UUID forms work cleanly against live PG18 spine_app.
        rendered = templates_mod.render_body(
            self.app, tenant_id=f"{{{T1.upper()}}}", notice_id=notice_id.upper()
        )
        self.assertIn("Batch54k Alpha College", rendered)

        # Unset GUC fails closed on _approved_people and owed.hold_unheld.
        bare = _app_conn(None, autocommit=True)
        self.addCleanup(bare.close)
        with bare.cursor() as cur:
            with self.assertRaisesRegex(ValueError, "app.tenant_id"):
                reassess_mod._approved_people(cur, tenant_id=T1, traces=[], count=0)
        with self.assertRaisesRegex(ValueError, "app.tenant_id"):
            owed_mod.hold_unheld(bare, tenant_id=T1, notice_id=notice_id)

    def test_3322_live_pg18_templates_read_snapshot_idle_intrans_inerror(self):
        _, notice_id, _ = self._new_card_and_notice(approve=False)

        # 1. autocommit=False IDLE -> IDLE on success AND refusals (missing notice, UnratifiedTemplate).
        non_ac = _app_conn(T1, autocommit=False)
        self.addCleanup(non_ac.close)
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)

        rel = templates_mod.release_in_force(non_ac)
        self.assertIsNotNone(rel)
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)

        sel = templates_mod.select_and_fill(
            non_ac,
            tenant_id=T1,
            entities=[SPACE_NODE],
            urgency="routine",
            harm_correction=False,
        )
        self.assertEqual(sel.slots["campus"], "Batch54k Alpha College")
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)

        body = templates_mod.render_body(non_ac, tenant_id=T1, notice_id=notice_id)
        self.assertIn("Batch54k Fictional Hall", body)
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)

        # Refusal: missing notice -> ValueError, still returns IDLE!
        with self.assertRaises(ValueError):
            templates_mod.render_body(non_ac, tenant_id=T1, notice_id=str(uuid.uuid4()))
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)

        # Refusal: candidate BUILD_AUTHORED template -> UnratifiedTemplate, still returns IDLE!
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.notices SET template_release = 'notice-templates/v0', "
                "template_id = 'ordinary.routine' WHERE tenant_id = %s AND notice_id = %s",
                (T1, notice_id),
            )
        with self.assertRaises(templates_mod.UnratifiedTemplate):
            templates_mod.render_body(non_ac, tenant_id=T1, notice_id=notice_id)
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)

        # Refusal: NoLawfulTemplate on empty entities -> still returns IDLE!
        with self.assertRaises(templates_mod.NoLawfulTemplate):
            templates_mod.select_and_fill(
                non_ac,
                tenant_id=T1,
                entities=[],
                urgency="routine",
                harm_correction=False,
            )
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)

        # 2. Caller-owned INTRANS stays INTRANS and usable.
        with non_ac.transaction():
            self.assertEqual(non_ac.info.transaction_status, TransactionStatus.INTRANS)
            self.assertIsNotNone(templates_mod.release_in_force(non_ac))
            sel_tx = templates_mod.select_and_fill(
                non_ac,
                tenant_id=T1,
                entities=[SPACE_NODE],
                urgency="routine",
                harm_correction=False,
            )
            self.assertEqual(sel_tx.slots["place"], "Batch54k Fictional Hall")
            self.assertEqual(non_ac.info.transaction_status, TransactionStatus.INTRANS)
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.IDLE)

        # 3. INERROR fails closed with RuntimeError.
        try:
            with non_ac.cursor() as cur:
                cur.execute("SELECT 1 / 0")
        except psycopg.errors.DivisionByZero:
            pass
        self.assertEqual(non_ac.info.transaction_status, TransactionStatus.INERROR)
        with self.assertRaises(RuntimeError):
            templates_mod.release_in_force(non_ac)
        with self.assertRaises(RuntimeError):
            templates_mod.select_and_fill(
                non_ac,
                tenant_id=T1,
                entities=[SPACE_NODE],
                urgency="routine",
                harm_correction=False,
            )
        with self.assertRaises(RuntimeError):
            templates_mod.render_body(non_ac, tenant_id=T1, notice_id=notice_id)
        non_ac.rollback()

        # 4. autocommit=True select_and_fill completes atomically and leaves IDLE.
        sel_ac = templates_mod.select_and_fill(
            self.app,
            tenant_id=T1,
            entities=[SPACE_NODE],
            urgency="routine",
            harm_correction=False,
        )
        self.assertEqual(sel_ac.slots["place"], "Batch54k Fictional Hall")
        self.assertEqual(self.app.info.transaction_status, TransactionStatus.IDLE)

    def test_3323_live_pg18_subclass_smuggling_defeated(self):
        card_id, notice_id, approval_id = self._new_card_and_notice(approve=True)

        # EvilCriteriaStr rejected by reassess_notice with zero snapshots/events added.
        before_snaps = self.app.execute(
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
                criteria_version=_EvilCriteriaStr("criteria/v99-evil"),
            )
        after_snaps = self.app.execute(
            "SELECT count(*) FROM spine.impact_snapshots WHERE tenant_id = %s AND card_id = %s",
            (T1, card_id),
        ).fetchone()[0]
        self.assertEqual(after_snaps, before_snaps)

        # EvilNoticeStr rejected by reassess_notice with notice still approved.
        with self.assertRaises(ValueError):
            reassess_mod.reassess_notice(
                self.app,
                tenant_id=T1,
                card_id=card_id,
                notice_id=_EvilNoticeStr(notice_id, str(uuid.uuid4())),
                entities=[SPACE_NODE],
                now=NOW,
                criteria_version="criteria/v2",
            )
        state, cur_appr = self.app.execute(
            "SELECT state, approval_id::text FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
            (T1, notice_id),
        ).fetchone()
        self.assertEqual((state, cur_appr), ("approved", str(approval_id)))

        # EvilCriteriaStr rejected by seal_assessment with zero rows sealed.
        aud = people_mod.Audience(
            tenant_id=T1,
            card_id=card_id,
            release_id=RELEASE,
            ontology_release=self.ontology,
            freshness_threshold_seconds=3600,
            recipients=(),
            people=(),
            rules_applied=(),
            thresholds={"depth_bound": 2, "doubt_expansion": {"doubt": False}},
        )
        with self.assertRaises(ValueError):
            people_mod.seal_assessment(
                self.app,
                audience=aud,
                criteria_version=_EvilCriteriaStr("criteria/v1"),
                registry_thresholds={
                    "magnitude_seeds": people_mod.NO_MAGNITUDE_SEEDS,
                    "doubt_expansion_ceiling": people_mod.NO_DOUBT_EXPANSION_CEILING,
                },
            )
        self.assertEqual(
            self.app.execute(
                "SELECT count(*) FROM spine.impact_snapshots WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            ).fetchone()[0],
            before_snaps,
        )

        # FlipUrgencyStr / DropUrgencyStr return fallback cleanly against live graph.
        with self.app.cursor() as cur:
            # Control: real exact str "urgent" reads policy 15m!
            self.assertEqual(
                owed_mod.ack_window(
                    self.app, cur, tenant_id=T1, owner_ref=DUTY_SEAT, urgency="urgent"
                ),
                (15, "policy", POLICY_NODE),
            )
            for evil_urg in (_FlipUrgencyStr(), _DropUrgencyStr()):
                self.assertEqual(
                    owed_mod.ack_window(
                        self.app, cur, tenant_id=T1, owner_ref=DUTY_SEAT, urgency=evil_urg
                    ),
                    (owed_mod._FALLBACK_MINUTES, "ungoverned", None),
                )

        # _slot_map rejects EvilSlotsDict and mixed-key dict cleanly with NoLawfulTemplate.
        with self.assertRaises(templates_mod.NoLawfulTemplate):
            templates_mod._slot_map(notice_id, _EvilSlotsDict(campus="Batch54k Alpha College"))
        with self.assertRaises(templates_mod.NoLawfulTemplate):
            templates_mod._slot_map(notice_id, {1: 2, "campus": 3})

    def test_3324_live_pg18_owed_hold_missing_notice_cross_notice_and_resolved_task(self):
        _, notice_a, _ = self._new_card_and_notice(urgency="urgent", owner_ref=DUTY_SEAT)
        _, notice_b, _ = self._new_card_and_notice(urgency="routine", owner_ref="ops-lead")

        # Create open task on Notice B and resolved task on Notice A.
        with self.app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.restore_reach_tasks "
                "(tenant_id, notice_id, member_ref, reason, high_need) "
                "VALUES (%s, %s, 'member-54k-b', 'unreached_timeout', false) "
                "RETURNING task_id",
                (T1, notice_b),
            )
            task_b = str(cur.fetchone()[0])

            cur.execute(
                "INSERT INTO spine.restore_reach_tasks "
                "(tenant_id, notice_id, member_ref, reason, high_need, "
                " resolved_at, resolved_by, resolved_reason) "
                "VALUES (%s, %s, 'member-54k-res', 'unreached_timeout', false, "
                " now(), 'ops-lead', 'reached in person during fictional drill') "
                "RETURNING task_id",
                (T1, notice_a),
            )
            task_a_resolved = str(cur.fetchone()[0])

            cur.execute(
                "INSERT INTO spine.restore_reach_tasks "
                "(tenant_id, notice_id, member_ref, reason, high_need) "
                "VALUES (%s, %s, 'member-54k-open', 'unreached_timeout', false) "
                "RETURNING task_id",
                (T1, notice_a),
            )
            task_a_open = str(cur.fetchone()[0])

        # 1. Missing notice_id refuses loudly with zero rows written.
        with self.app.transaction(), self.app.cursor() as cur:
            with self.assertRaises(ValueError):
                owed_mod.hold(
                    self.app, cur, tenant_id=T1, task_id=task_b, notice_id=str(uuid.uuid4())
                )
        self.assertEqual(
            self.app.execute(
                "SELECT count(*) FROM spine.last_inch_holders WHERE tenant_id = %s AND task_id = %s",
                (T1, task_b),
            ).fetchone()[0],
            0,
        )

        # 2. Cross-notice splice (task_b held under notice_a) refuses loudly with zero rows written.
        with self.app.transaction(), self.app.cursor() as cur:
            with self.assertRaises(ValueError):
                owed_mod.hold(
                    self.app, cur, tenant_id=T1, task_id=task_b, notice_id=notice_a
                )
        self.assertEqual(
            self.app.execute(
                "SELECT count(*) FROM spine.last_inch_holders WHERE tenant_id = %s AND task_id = %s",
                (T1, task_b),
            ).fetchone()[0],
            0,
        )

        # 3. Already-resolved task refuses loudly with zero rows written.
        with self.app.transaction(), self.app.cursor() as cur:
            with self.assertRaises(ValueError):
                owed_mod.hold(
                    self.app, cur, tenant_id=T1, task_id=task_a_resolved, notice_id=notice_a
                )
        self.assertEqual(
            self.app.execute(
                "SELECT count(*) FROM spine.last_inch_holders WHERE tenant_id = %s AND task_id = %s",
                (T1, task_a_resolved),
            ).fetchone()[0],
            0,
        )

        # 4. Lawful open task on its own notice succeeds and records policy 15m window.
        with self.app.transaction(), self.app.cursor() as cur:
            held = owed_mod.hold(
                self.app, cur, tenant_id=T1, task_id=task_a_open, notice_id=notice_a
            )
        self.assertEqual(held["holder"], "ops-lead")
        self.assertEqual(held["ack_window_minutes"], 15)
        self.assertEqual(
            self.app.execute(
                "SELECT count(*) FROM spine.last_inch_holders WHERE tenant_id = %s AND task_id = %s",
                (T1, task_a_open),
            ).fetchone()[0],
            1,
        )


if __name__ == "__main__":
    unittest.main()
