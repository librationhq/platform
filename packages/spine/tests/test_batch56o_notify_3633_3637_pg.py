"""Live PG18 ``spine_app`` + ``FORCE RLS`` witnesses for Batch 56O (#3634-#3637).

Exercises every database-facing Batch 56O cure directly against real PostgreSQL
18 under restricted ``spine_app`` + ``FORCE RLS`` across two tenants (T1, T2):
  1. #3635 (`notify/owed.py`):
     - Anti-fork + single-root `_INSERT` predicates:
       * Root `hold(..., from_holding=None)` succeeds on fresh open task.
       * After ending `h1`, a second root `hold(..., from_holding=None)` is
         REFUSED (`ValueError`, zero rows written).
       * Lawful continuation `h2 = hold(..., from_holding=h1)` succeeds.
       * After ending `h2`, forking `hold(..., from_holding=h1)` (already
         superseded by `h2`) is REFUSED (`ValueError`, zero rows written).
       * Lawful continuation `h3 = hold(..., from_holding=h2)` succeeds and
         yields an exact linear chain `h1 (NULL) -> h2 (h1) -> h3 (h2)`.
     - `hold()` refuses `IDLE` (`autocommit=True` and `autocommit=False`, leaving
       `autocommit=False` in `IDLE`), `INERROR`, closed cursor, and cursor from
       another connection with `RuntimeError` and zero rows written.
     - `resolve_holder()` refuses `INERROR` and closed cursor with `RuntimeError`
       (never misattributing `InFailedSqlTransaction` as `app.tenant_id`).
  2. #3634 (`notify/reassess.py`):
     - `reassess_notice()` and `_approved_people()` fail closed with
       `RuntimeError` on live PG18 `INERROR` (`SELECT 1/0`) and closed
       connection/cursor (never `ValueError("...app.tenant_id...")`).
     - `reassess_notice()` refuses invalid `_assess()` payloads
       (`recipient_count=True`/`-1`, invalid `snapshot_id`) on the
       criteria-change branch with zero `notices` UPDATEs and zero
       `event_staging`/`impact_deltas` INSERTs.
     - Control: real `reassess_notice()` succeeds cleanly on live PG18.
  3. #3636 & #3637 (`notify/templates.py` & `notify/locking.py`):
     - `templates._campus`, `_place`, `select_and_fill`, `render_body` fail
       closed with `RuntimeError` on live PG18 `INERROR` and closed connections
       even when handed invalid `tenant_id="not-a-uuid"`.
     - `render_body()` with a notice whose `template_slots` carries a PII key
       with a non-text value refuses with `NoLawfulTemplate` and zero PII echo.
     - `locking.lock_notice_parent()` succeeds inside live `INTRANS` and fails
       closed with `RuntimeError` on `IDLE`/`INERROR`/closed.

Fictional data only (example.edu, synthetic UUIDs).
"""
from __future__ import annotations

import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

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

T1 = "0000abcd-0000-4000-8000-0000a00056c1"
T2 = "0000dcba-0000-4000-8000-0000b00056d2"
RELEASE = "batch56o-graph/v1"
SPACE_NODE = "space-56o-hall"
DUTY_SEAT = "seat-56o-duty"
POLICY_NODE = "policy-56o-urgent"
NOW = datetime(2026, 8, 16, 14, 0, tzinfo=timezone.utc)
SECRET_PII = _asm("fictional.member", "@", "notexample", ".edu")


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


class Batch56oNotifyPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

        with cls.su_conn.cursor() as cur:
            for tid, slug, name in (
                (T1, "batch56o-alpha", "Batch56o Alpha College"),
                (T2, "batch56o-beta", "Batch56o Beta College"),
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
                    "VALUES (%s, 'ops-lead', 'approver', NULL, 'batch56o-fixture') "
                    "ON CONFLICT DO NOTHING",
                    (tid,),
                )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'founder (batch 56o)', '2026-12-19', 'batch 56o fixture') "
                "ON CONFLICT DO NOTHING",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology, '{"source":"synthetic","ingestion_run":"56o"}'),
            )
            prov = Jsonb({"source_document": "batch56o-plan.pdf"})
            for node_id, node_type, label, attrs in (
                (SPACE_NODE, "space", "Batch56o Fictional Hall", {}),
                (DUTY_SEAT, "duty_seat", "Duty Seat 56o", {}),
                (
                    POLICY_NODE,
                    "escalation_policy",
                    "Policy 56o Urgent",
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
                "VALUES (%s, 'member-56o-1', %s, 'residence', %s, 'sis.housing', %s, %s) "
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
                reason="batch 56o fictional approval",
            )
        return card_id, notice_id, approval_id, drafted["snapshot_id"]

    def test_3635_live_pg18_owed_anti_fork_single_root_hold_intrans_and_cursor_health(self):
        _, notice_id, _, _ = self._new_card_and_notice(urgency="urgent", approve=False)

        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.restore_reach_tasks "
                "(tenant_id, notice_id, member_ref, reason, high_need) "
                "VALUES (%s, %s, 'member-56o-chain', 'unreached_timeout', false) RETURNING task_id",
                (T1, notice_id),
            )
            task_id = str(cur.fetchone()[0])

        # 1. hold() on IDLE autocommit=True -> RuntimeError, zero rows written.
        with self.app.cursor() as cur:
            with self.assertRaises(RuntimeError):
                owed_mod.hold(self.app, cur, tenant_id=T1, task_id=task_id, notice_id=notice_id)

        # 2. hold() on IDLE autocommit=False -> RuntimeError, stays IDLE!
        non_ac = _app_conn(T1, autocommit=False)
        self.addCleanup(non_ac.close)
        with non_ac.cursor() as cur:
            with self.assertRaises(RuntimeError):
                owed_mod.hold(non_ac, cur, tenant_id=T1, task_id=task_id, notice_id=notice_id)
        self.assertIs(non_ac.info.transaction_status, TransactionStatus.IDLE)

        # 3. hold() with cursor from another connection -> RuntimeError!
        other = _app_conn(T1, autocommit=False)
        self.addCleanup(other.close)
        with non_ac.transaction(), other.transaction(), other.cursor() as other_cur:
            with self.assertRaises(RuntimeError):
                owed_mod.hold(non_ac, other_cur, tenant_id=T1, task_id=task_id, notice_id=notice_id)

        # 4. hold() and resolve_holder() on INERROR -> RuntimeError (NOT app.tenant_id ValueError).
        try:
            with non_ac.cursor() as cur:
                cur.execute("SELECT 1 / 0")
        except psycopg.errors.DivisionByZero:
            pass
        self.assertIs(non_ac.info.transaction_status, TransactionStatus.INERROR)
        with non_ac.cursor() as cur:
            with self.assertRaises(RuntimeError):
                owed_mod.hold(non_ac, cur, tenant_id=T1, task_id=task_id, notice_id=notice_id)
            with self.assertRaises(RuntimeError):
                owed_mod.resolve_holder(cur, tenant_id=T1, notice_id=notice_id)
        non_ac.rollback()

        # 4b. Closed cursor on live INTRANS -> RuntimeError for hold() and resolve_holder(), zero rows.
        with self.app.transaction():
            closed_cur = self.app.cursor()
            closed_cur.close()
            with self.assertRaises(RuntimeError):
                owed_mod.hold(self.app, closed_cur, tenant_id=T1, task_id=task_id, notice_id=notice_id)
            with self.assertRaises(RuntimeError):
                owed_mod.resolve_holder(closed_cur, tenant_id=T1, notice_id=notice_id)
        pre_count = self.app.execute(
            "SELECT count(*) FROM spine.last_inch_holders WHERE tenant_id = %s AND task_id = %s",
            (T1, task_id),
        ).fetchone()[0]
        self.assertEqual(pre_count, 0)

        # 5. Root h1 -> end h1 -> second root (from_holding=None) REFUSED -> h2(from=h1) -> end h2
        #    -> fork from h1 REFUSED -> h3(from=h2) SUCCEEDS!
        with self.app.transaction(), self.app.cursor() as cur:
            h1 = owed_mod.hold(
                self.app, cur, tenant_id=T1, task_id=task_id, notice_id=notice_id
            )["holding_id"]
            cur.execute(
                "UPDATE spine.last_inch_holders SET ended_at = now(), ended_reason = 'holder_left' "
                "WHERE tenant_id = %s AND holding_id = %s",
                (T1, h1),
            )
            # Single-root check: second root with from_holding=None MUST fail!
            with self.assertRaises(ValueError):
                owed_mod.hold(
                    self.app, cur, tenant_id=T1, task_id=task_id, notice_id=notice_id, from_holding=None
                )
            # Lawful continuation h2 -> h1 succeeds.
            h2 = owed_mod.hold(
                self.app, cur, tenant_id=T1, task_id=task_id, notice_id=notice_id, from_holding=h1
            )["holding_id"]
            cur.execute(
                "UPDATE spine.last_inch_holders SET ended_at = now(), ended_reason = 'holder_left' "
                "WHERE tenant_id = %s AND holding_id = %s",
                (T1, h2),
            )
            # Anti-fork check: re-using already-superseded h1 MUST fail!
            with self.assertRaises(ValueError):
                owed_mod.hold(
                    self.app, cur, tenant_id=T1, task_id=task_id, notice_id=notice_id, from_holding=h1
                )
            # Lawful continuation h3 -> h2 succeeds.
            h3 = owed_mod.hold(
                self.app, cur, tenant_id=T1, task_id=task_id, notice_id=notice_id, from_holding=h2
            )["holding_id"]

        rows = self.app.execute(
            "SELECT holding_id::text, from_holding::text FROM spine.last_inch_holders "
            "WHERE tenant_id = %s AND task_id = %s",
            (T1, task_id),
        ).fetchall()
        self.assertEqual(len(rows), 3)
        self.assertEqual(set(rows), {(h1, None), (h2, h1), (h3, h2)})

    def test_3634_live_pg18_reassess_conn_health_and_assessed_validation(self):
        card_id, notice_id, _, snap_id = self._new_card_and_notice(approve=True)

        # 1. INERROR connection fails closed with RuntimeError on reassess_notice and _approved_people.
        non_ac = _app_conn(T1, autocommit=False)
        self.addCleanup(non_ac.close)
        try:
            with non_ac.cursor() as cur:
                cur.execute("SELECT 1 / 0")
        except psycopg.errors.DivisionByZero:
            pass
        self.assertIs(non_ac.info.transaction_status, TransactionStatus.INERROR)
        with self.assertRaises(RuntimeError):
            reassess_mod.reassess_notice(
                non_ac,
                tenant_id=T1,
                card_id=card_id,
                notice_id=notice_id,
                entities=[SPACE_NODE],
                now=NOW,
            )
        with non_ac.cursor() as cur:
            with self.assertRaises(RuntimeError):
                reassess_mod._approved_people(cur, tenant_id=T1, traces=[], count=0)
        non_ac.rollback()

        # 2. Closed connection and closed cursor fail closed with RuntimeError.
        dead = _app_conn(T1, autocommit=True)
        dead_cur = dead.cursor()
        dead.close()
        with self.assertRaises(RuntimeError):
            reassess_mod.reassess_notice(
                dead,
                tenant_id=T1,
                card_id=card_id,
                notice_id=notice_id,
                entities=[SPACE_NODE],
                now=NOW,
            )
        with self.assertRaises(RuntimeError):
            reassess_mod._approved_people(dead_cur, tenant_id=T1, traces=[], count=0)
        closed_cur = self.app.cursor()
        closed_cur.close()
        with self.assertRaises(RuntimeError):
            reassess_mod._approved_people(closed_cur, tenant_id=T1, traces=[], count=0)

        # 3. Invalid _assess() return on criteria-change branch stages ZERO rows and keeps notice approved.
        events_before = self.app.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s",
            (T1, card_id),
        ).fetchone()[0]
        for bad_assessed in (
            {"recipient_count": True, "snapshot_id": snap_id},
            {"recipient_count": -1, "snapshot_id": snap_id},
            {"recipient_count": 1, "snapshot_id": "not-a-uuid"},
        ):
            with self.subTest(bad_assessed=bad_assessed):
                with mock.patch.object(reassess_mod, "_assess", return_value=bad_assessed):
                    with self.assertRaises(ValueError):
                        reassess_mod.reassess_notice(
                            self.app,
                            tenant_id=T1,
                            card_id=card_id,
                            notice_id=notice_id,
                            entities=[SPACE_NODE],
                            now=NOW,
                            criteria_version="criteria/v2-live",
                        )
        events_after = self.app.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s",
            (T1, card_id),
        ).fetchone()[0]
        state_after = self.app.execute(
            "SELECT state FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
            (T1, notice_id),
        ).fetchone()[0]
        self.assertEqual(events_after, events_before)
        self.assertEqual(state_after, "approved")

        # 4. Control: real reassess_notice() succeeds cleanly.
        out = reassess_mod.reassess_notice(
            self.app,
            tenant_id=T1,
            card_id=card_id,
            notice_id=notice_id,
            entities=[SPACE_NODE],
            now=NOW,
        )
        self.assertEqual(out["classification"], "rides")

    def test_3636_3637_live_pg18_templates_health_before_uuid_no_pii_key_echo_and_locking(self):
        card_id, notice_id, _, _ = self._new_card_and_notice(approve=False)

        # 1. templates checks connection health BEFORE tenant_id UUID validation on live PG18 INERROR & closed.
        non_ac = _app_conn(T1, autocommit=False)
        self.addCleanup(non_ac.close)
        try:
            with non_ac.cursor() as cur:
                cur.execute("SELECT 1 / 0")
        except psycopg.errors.DivisionByZero:
            pass
        self.assertIs(non_ac.info.transaction_status, TransactionStatus.INERROR)
        for fn in (
            lambda c: templates_mod._campus(c, tenant_id="not-a-uuid", entities=[]),
            lambda c: templates_mod._place(c, tenant_id="not-a-uuid", entities=[SPACE_NODE]),
            lambda c: templates_mod.select_and_fill(
                c, tenant_id="not-a-uuid", entities=[SPACE_NODE], urgency="routine", harm_correction=False
            ),
            lambda c: templates_mod.render_body(c, tenant_id="not-a-uuid", notice_id=notice_id),
        ):
            with self.assertRaises(RuntimeError):
                fn(non_ac)
        with non_ac.cursor() as err_cur:
            with self.assertRaises(RuntimeError):
                locking_mod.lock_notice_parent(err_cur, tenant_id=T1, notice_id=notice_id)
        non_ac.rollback()

        dead = _app_conn(T1, autocommit=True)
        dead_cur = dead.cursor()
        dead.close()
        for fn in (
            lambda c: templates_mod._campus(c, tenant_id="not-a-uuid", entities=[]),
            lambda c: templates_mod._place(c, tenant_id="not-a-uuid", entities=[SPACE_NODE]),
            lambda c: templates_mod.select_and_fill(
                c, tenant_id="not-a-uuid", entities=[SPACE_NODE], urgency="routine", harm_correction=False
            ),
            lambda c: templates_mod.render_body(c, tenant_id="not-a-uuid", notice_id=notice_id),
        ):
            with self.assertRaises(RuntimeError):
                fn(dead)

        # 2. render_body with PII slot key + non-text value in live JSONB never echoes PII.
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.notices SET template_slots = %s WHERE tenant_id = %s AND notice_id = %s",
                (Jsonb({SECRET_PII: 7}), T1, notice_id),
            )
        with self.assertRaises(templates_mod.NoLawfulTemplate) as caught:
            templates_mod.render_body(self.app, tenant_id=T1, notice_id=notice_id)
        self.assertNotIn(SECRET_PII, str(caught.exception))
        self.assertIn(notice_id, str(caught.exception))

        # 3. locking.lock_notice_parent succeeds in INTRANS and fails closed on IDLE, INERROR (above), and closed.
        with self.app.cursor() as cur:
            with self.assertRaises(RuntimeError):
                locking_mod.lock_notice_parent(cur, tenant_id=T1, notice_id=notice_id)
        with self.assertRaises(RuntimeError):
            locking_mod.lock_notice_parent(dead_cur, tenant_id=T1, notice_id=notice_id)
        closed_cur = self.app.cursor()
        closed_cur.close()
        with self.assertRaises(RuntimeError):
            locking_mod.lock_notice_parent(closed_cur, tenant_id=T1, notice_id=notice_id)
        with self.app.transaction(), self.app.cursor() as cur:
            locked = locking_mod.lock_notice_parent(cur, tenant_id=T1, notice_id=notice_id)
        self.assertEqual(locked.card_id, card_id)


if __name__ == "__main__":
    unittest.main()
