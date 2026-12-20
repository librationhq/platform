"""Live PG18 & FORCE RLS regression witnesses for workorder wave P0/P1 (#3621, #3694, #3620).

Uses ``db_util.start_db()`` and the non-superuser ``spine_app`` role under
``FORCE ROW LEVEL SECURITY`` to prove:
1. ``#3620``: ``draft_work_order()`` checks ``cur.fetchone() is None`` right
   after ``SELECT 1 FROM spine.cards ... FOR SHARE`` and raises ``ValueError``
   (never ``ForeignKeyViolation`` or silent proceed) for a non-existent card or
   a card belonging to another tenant.
2. ``#3620``: ``draft_work_order()`` ``UniqueViolation`` recovery executes
   ``assert_session_tenant(cur, tenant_id)`` under ``spine_app`` + ``FORCE RLS``:
   succeeds with exact generation when session tenant matches, and raises
   ``ValueError`` when session tenant is cleared/mismatched after rollback.
3. ``#3621``: hollow ``object.__new__(Created)`` and ``object.__new__(Refused)``
   returned by a port to ``draft_work_order()`` never raise uncaught
   ``AttributeError`` or wedge the card lease in ``state='draft'``; the row
   transitions cleanly to ``push_failed``, seals ``workorder.sync_degraded``,
   and remains recoverable via ``abandon_draft`` and ``record_manual_entry``.

All fixtures use fictional data only (``@example.edu``, ``555-01xx``, fixed UTC
timestamps).
"""
from __future__ import annotations

import contextlib
import pathlib
import sys
import unittest
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.route.apply import route_card  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.workorder.contract import (  # noqa: E402
    Created,
    Refused,
    idempotency_key,
)
from packages.spine.workorder.store import (  # noqa: E402
    OwnStore,
    abandon_draft,
    draft_work_order,
    record_manual_entry,
)


T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000002"
MISSING_CARD_ID = "99999999-0000-4000-8000-000000000099"
NOW = datetime(2026, 8, 4, 4, 0, tzinfo=timezone.utc)


def _app_conn(tenant_id: str | None = T1):
    """Open an autocommit connection running as non-superuser ``spine_app``."""
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=True)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


class _ResetTenantOnUniqueViolationConn:
    """Real PG18 connection wrapper that clears ``app.tenant_id`` when a
    ``UniqueViolation`` rolls back a transaction, proving the recovery block
    re-checks ``assert_session_tenant`` against live PostgreSQL."""

    def __init__(self, inner):
        self._inner = inner

    @property
    def info(self):
        return self._inner.info

    @property
    def autocommit(self):
        return self._inner.autocommit

    def cursor(self, *args, **kwargs):
        return self._inner.cursor(*args, **kwargs)

    @contextlib.contextmanager
    def transaction(self, *args, **kwargs):
        try:
            with self._inner.transaction(*args, **kwargs):
                yield
        except psycopg.errors.UniqueViolation:
            with self._inner.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', '', false)")
            raise


class WorkOrderWaveP0PgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.su_conn.close()
        db_util.stop_db()

    def _seed_routed_card(self, tenant_id: str = T1) -> str:
        conn = _app_conn(tenant_id)
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, base) "
                    "VALUES (%s, 'triaged') RETURNING card_id",
                    (tenant_id,),
                )
                card_id = str(cur.fetchone()[0])
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, "
                    "source_channel, reporter_ref, verification_tier, "
                    "shield_level, content_text, provenance, intake_priority, "
                    "received_at) "
                    "VALUES (%s, %s, 'member_web', 'alex.taylor@example.edu', "
                    "'unverified', 'default', 'west door latch stuck 555-0141', "
                    "'{}', 'normal', %s)",
                    (tenant_id, card_id, NOW),
                )
            route_card(
                conn,
                tenant_id=tenant_id,
                card_id=card_id,
                issue_class="access.entrance",
                entities=["asset-opener-aspen-w"],
                urgency="urgent",
                calendar_window="business_hours",
                now=NOW,
            )
            return card_id
        finally:
            conn.close()

    def _seed_tenant_card_only(self, tenant_id: str, slug: str) -> str:
        with self.su_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true) ON CONFLICT (tenant_id) DO NOTHING",
                (tenant_id, slug, f"{slug} (synthetic)"),
            )
        conn = _app_conn(tenant_id)
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, base) "
                    "VALUES (%s, 'triaged') RETURNING card_id",
                    (tenant_id,),
                )
                return str(cur.fetchone()[0])
        finally:
            conn.close()

    def test_3620_missing_and_cross_tenant_card_for_share_raise_value_error(self):
        class _FailIfCalledPort:
            def create(self, _request):
                raise AssertionError("port.create must not be called for a missing card")

        t2_card_id = self._seed_tenant_card_only(T2, "wave-wo-p0-t2")
        conn = _app_conn(T1)
        try:
            for bad_card_id in (MISSING_CARD_ID, t2_card_id):
                for refuse_flag in (False, True):
                    with self.subTest(card_id=bad_card_id, refuse_elevated=refuse_flag):
                        with self.assertRaises(ValueError):
                            draft_work_order(
                                conn,
                                tenant_id=T1,
                                card_id=bad_card_id,
                                port=_FailIfCalledPort(),
                                refuse_elevated=refuse_flag,
                            )
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT count(*) FROM spine.work_orders "
                    "WHERE tenant_id = %s AND card_id IN (%s, %s)",
                    (T1, MISSING_CARD_ID, t2_card_id),
                )
                self.assertEqual(cur.fetchone()[0], 0)
        finally:
            conn.close()

    def test_3620_unique_violation_recovery_enforces_session_tenant_under_spine_app(self):
        card_id = self._seed_routed_card(tenant_id=T1)
        conn = _app_conn(T1)
        try:
            # First draft holds the per-card lease.
            first_wo, first_out = draft_work_order(
                conn,
                tenant_id=T1,
                card_id=card_id,
                port=OwnStore(conn, T1),
            )
            self.assertIsInstance(first_out, Created)

            # Second draft hits real PG18 UniqueViolation with valid session tenant -> Refused(in_flight).
            second = draft_work_order(
                conn,
                tenant_id=T1,
                card_id=card_id,
                port=OwnStore(conn, T1),
            )
            self.assertEqual(
                second,
                Refused(
                    cause="in_flight",
                    idempotency_key=idempotency_key(T1, card_id, generation=0),
                ),
            )

            # Third draft hits real PG18 UniqueViolation when session tenant is cleared on rollback -> ValueError!
            reset_conn = _app_conn(T1)
            try:
                wrapped = _ResetTenantOnUniqueViolationConn(reset_conn)
                with self.assertRaises(ValueError):
                    draft_work_order(
                        wrapped,
                        tenant_id=T1,
                        card_id=card_id,
                        port=OwnStore(reset_conn, T1),
                    )
            finally:
                reset_conn.close()
        finally:
            conn.close()

    def test_3621_hollow_port_outcomes_degrade_to_push_failed_without_lease_wedge_pg(self):
        conn = _app_conn(T1)
        try:
            # 1. Hollow Created -> push_failed + sync_degraded, recoverable via abandon_draft + re-draft.
            card_a = self._seed_routed_card(tenant_id=T1)

            class _HollowCreatedPort:
                def create(self, _request):
                    return object.__new__(Created)

            wo_a, out_a = draft_work_order(
                conn,
                tenant_id=T1,
                card_id=card_a,
                port=_HollowCreatedPort(),
            )
            self.assertIsInstance(out_a, Refused)
            self.assertEqual(out_a.cause, "port_outcome_invalid")

            with conn.cursor() as cur:
                cur.execute(
                    "SELECT state, their_ref FROM spine.work_orders "
                    "WHERE tenant_id = %s AND wo_id = %s",
                    (T1, wo_a),
                )
                self.assertEqual(cur.fetchone(), ("push_failed", None))
                cur.execute(
                    "SELECT literal, payload->>'cause' FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND literal LIKE 'workorder.%%' ORDER BY created_at, staging_seq",
                    (T1, card_a),
                )
                self.assertEqual(
                    cur.fetchall(),
                    [
                        ("workorder.drafted", None),
                        ("workorder.sync_degraded", "port_outcome_invalid"),
                    ],
                )

            # Card is NOT wedged: abandon releases the lease and a fresh draft succeeds.
            abandon_draft(conn, tenant_id=T1, wo_id=wo_a, reason="malformed port outcome")
            wo_a2, out_a2 = draft_work_order(
                conn,
                tenant_id=T1,
                card_id=card_a,
                port=OwnStore(conn, T1),
            )
            self.assertIsInstance(out_a2, Created)
            self.assertNotEqual(wo_a2, wo_a)

            # 2. Hollow Refused -> push_failed + sync_degraded, recoverable via record_manual_entry.
            card_b = self._seed_routed_card(tenant_id=T1)

            class _HollowRefusedPort:
                def create(self, _request):
                    return object.__new__(Refused)

            wo_b, out_b = draft_work_order(
                conn,
                tenant_id=T1,
                card_id=card_b,
                port=_HollowRefusedPort(),
            )
            self.assertIsInstance(out_b, Refused)
            self.assertEqual(out_b.cause, "port_outcome_invalid")

            record_manual_entry(
                conn,
                tenant_id=T1,
                wo_id=wo_b,
                their_ref="CMMS-3621-REC",
                actor_ref="ops.kim",
            )
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT state, their_ref FROM spine.work_orders "
                    "WHERE tenant_id = %s AND wo_id = %s",
                    (T1, wo_b),
                )
                self.assertEqual(cur.fetchone(), ("linked", "CMMS-3621-REC"))
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main()
