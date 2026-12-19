"""Live PG18 ``spine_app`` + ``FORCE RLS`` regression suite for Batch 53E-1 (#3169 & #3172).

Verifies against real PostgreSQL 18 + restricted ``spine_app`` + ``FORCE RLS``:
  1. #3169 (a): Reserved scopes (`'campus'`, `'INTAKE.DAMPER'`, `'intake.damper'`)
     in `spine.operator_roles` are excluded from `authorized_serious_event_scopes()`
     and `this_seat.allowed_zones`, while campus-wide approvers retain visibility
     of legacy reserved-scope live episodes for stand-down.
  2. #3169 (b): `urn:uuid:<T1>` is rejected via `require_canonical_uuid` BEFORE
     SQL across `authorized_serious_event_scopes()`, `read_serious_event_posture()`,
     and `read_send_posture()` — never raising `InvalidTextRepresentation` or
     poisoning an `INTRANS` connection to `INERROR` — while uppercase/braced UUIDs
     canonicalize and succeed.
  3. #3172: On real `autocommit=False, IDLE` psycopg connections, all four reads
     (`read_send_posture`, `authorized_serious_event_scopes`,
     `read_serious_event_posture`, `read_holds`) run in a `REPEATABLE READ READ ONLY`
     transaction and return cleanly to `IDLE` on BOTH normal return and exceptions
     (`LookupError`, `ValueError`); `INTRANS` (including `read_disposition_facts`)
     joins without nesting `BEGIN`/`SET TRANSACTION`; `autocommit=True` stays
     `IDLE`; `INERROR` and closed `UNKNOWN` connections fail closed with
     `RuntimeError`.

Fictional data only (`example.edu`, `555-01xx`).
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

from packages.spine.console.disposition_read import read_disposition_facts  # noqa: E402
from packages.spine.console.holds import read_holds  # noqa: E402
from packages.spine.console.posture import (  # noqa: E402
    SeriousEventSeatScope,
    authorized_serious_event_scopes,
    read_send_posture,
    read_serious_event_posture,
)
from packages.spine.notify import serious_event as se  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT


def _app_dsn() -> str:
    return make_conninfo(db_util.DSN, options="-c role=spine_app")


def _open_app_conn(*, autocommit: bool, tenant_id: str | None = T1):
    conn = psycopg.connect(_app_dsn(), autocommit=autocommit)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        if not autocommit:
            conn.commit()
    return conn


class Batch53e1PostureHoldsPgTest(unittest.TestCase):
    """Live PG18 verification for #3169 and #3172 under ``spine_app`` + ``FORCE RLS``."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)
        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, overlay, stale_pending, "
                "protect, resolve) VALUES (%s, 'active', 'none', false, 'none', 'none') "
                "RETURNING card_id",
                (T1,),
            )
            cls.card_id = str(cur.fetchone()[0])

    def _db_now(self) -> datetime:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            return cur.fetchone()[0].astimezone(timezone.utc)

    def test_3169a_pg_reserved_scope_zones_filtered_and_legacy_stand_down_visible(self):
        reserved_handle = "reserved-only-53e1"
        mixed_handle = "mixed-zone-53e1"
        legacy_mode_id: str | None = None
        t0 = self._db_now() - timedelta(minutes=2)
        exp = t0 + timedelta(minutes=60)
        with self.su_conn.cursor() as cur:
            for handle in (reserved_handle, mixed_handle):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                    "password_hash, active) VALUES (%s, %s, %s, "
                    "crypt('meridian-sandbox', gen_salt('bf')), true) "
                    "ON CONFLICT (tenant_id, handle) DO NOTHING",
                    (T1, handle, f"Fictional {handle}"),
                )
            for handle, zone in (
                (reserved_handle, "campus"),
                (reserved_handle, "INTAKE.DAMPER"),
                (mixed_handle, "zone-north"),
                (mixed_handle, "campus"),
                (mixed_handle, "intake.damper"),
            ):
                cur.execute(
                    "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                    "VALUES (%s, %s, 'approver', %s, 'dean-rivera')",
                    (T1, handle, zone),
                )
            cur.execute(
                "INSERT INTO spine.serious_event_modes "
                "(tenant_id, activated_by, reason, scope_zone, activated_at, ttl_minutes, expires_at) "
                "VALUES (%s, 'dean-rivera', 'Batch 53E-1 legacy damper fixture', 'intake.damper', %s, 60, %s) "
                "RETURNING mode_id",
                (T1, t0, exp),
            )
            legacy_mode_id = str(cur.fetchone()[0])

        app = _open_app_conn(autocommit=False, tenant_id=T1)
        try:
            now = self._db_now()
            # Reserved-only seat -> (False, frozenset()), posture_scope='none', no leak.
            self.assertEqual(
                authorized_serious_event_scopes(app, tenant_id=T1, actor_ref=reserved_handle),
                (False, frozenset()),
            )
            self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

            p_res = read_serious_event_posture(
                app, tenant_id=T1, now=now, actor_ref=reserved_handle,
            )
            self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)
            self.assertEqual(
                p_res.this_seat,
                SeriousEventSeatScope(
                    posture_scope="none",
                    may_activate_campus_wide=False,
                    allowed_zones=[],
                ),
            )
            self.assertFalse(p_res.active)
            self.assertEqual(p_res.episodes, [])

            # Mixed seat -> only 'zone-north', never 'campus' / 'intake.damper'.
            self.assertEqual(
                authorized_serious_event_scopes(app, tenant_id=T1, actor_ref=mixed_handle),
                (False, frozenset({"zone-north"})),
            )
            p_mix = read_serious_event_posture(
                app, tenant_id=T1, now=now, actor_ref=mixed_handle,
            )
            self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)
            self.assertEqual(
                p_mix.this_seat,
                SeriousEventSeatScope(
                    posture_scope="zone_scoped",
                    may_activate_campus_wide=False,
                    allowed_zones=["zone-north"],
                ),
            )
            # #3169 + #3463: allowed_zones stays free of reserved scopes while
            # live legacy 'intake.damper' episode remains visible for stand-down.
            self.assertEqual([ep.mode_id for ep in p_mix.episodes], [legacy_mode_id])

            # Campus-wide seat -> still sees legacy 'intake.damper' episode for stand-down.
            p_dean = read_serious_event_posture(
                app, tenant_id=T1, now=now, actor_ref="dean-rivera",
            )
            self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)
            self.assertIn(legacy_mode_id, [ep.mode_id for ep in p_dean.episodes])
        finally:
            app.close()
            if legacy_mode_id is not None:
                su_app = _open_app_conn(autocommit=True, tenant_id=T1)
                try:
                    se.stand_down_serious_event_mode(
                        su_app,
                        tenant_id=T1,
                        mode_id=legacy_mode_id,
                        actor_ref="dean-rivera",
                        reason="Batch 53E-1 legacy fixture cleanup",
                        now=self._db_now(),
                    )
                finally:
                    su_app.close()
            with self.su_conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM spine.operator_roles "
                    "WHERE tenant_id = %s AND handle = ANY(%s)",
                    (T1, [reserved_handle, mixed_handle]),
                )
                cur.execute(
                    "DELETE FROM spine.operators "
                    "WHERE tenant_id = %s AND handle = ANY(%s)",
                    (T1, [reserved_handle, mixed_handle]),
                )

    def test_3169b_pg_urn_uuid_rejected_without_poisoning_intrans_and_canonical_variants_work(self):
        conn = _open_app_conn(autocommit=False, tenant_id=T1)
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
            self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)

            urn_tid = f"urn:uuid:{T1}"
            now = self._db_now()
            with self.assertRaises(ValueError):
                authorized_serious_event_scopes(conn, tenant_id=urn_tid, actor_ref="ops-lead")
            with self.assertRaises(ValueError):
                read_serious_event_posture(conn, tenant_id=urn_tid, now=now, actor_ref="ops-lead")
            with self.assertRaises(ValueError):
                read_serious_event_posture(conn, tenant_id=urn_tid, now=now)
            with self.assertRaises(ValueError):
                read_send_posture(conn, tenant_id=urn_tid)

            # Transaction MUST still be clean INTRANS (never poisoned to INERROR).
            self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                self.assertEqual(cur.fetchone()[0], 1)

            # Uppercase and braced UUID forms canonicalize and succeed cleanly.
            for variant in (T1.upper(), f"{{{T1}}}"):
                cw, zones = authorized_serious_event_scopes(
                    conn, tenant_id=variant, actor_ref="ops-lead",
                )
                self.assertFalse(cw)
                self.assertIn("zone-north", zones)
                self.assertIsNotNone(read_send_posture(conn, tenant_id=variant))
                p = read_serious_event_posture(
                    conn, tenant_id=variant, now=now, actor_ref="ops-lead",
                )
                self.assertEqual(p.this_seat.posture_scope, "zone_scoped")
            conn.rollback()
        finally:
            conn.close()

    def test_3172_pg_transaction_hygiene_idle_intrans_autocommit_and_errors(self):
        now = self._db_now()
        missing_card = str(uuid.uuid4())

        # 1. autocommit=False, IDLE -> normal returns & exceptions leave conn cleanly IDLE.
        conn_idle = _open_app_conn(autocommit=False, tenant_id=T1)
        try:
            self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.IDLE)
            read_send_posture(conn_idle, tenant_id=T1)
            self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.IDLE)

            authorized_serious_event_scopes(conn_idle, tenant_id=T1, actor_ref="ops-lead")
            self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.IDLE)

            read_serious_event_posture(conn_idle, tenant_id=T1, now=now, actor_ref="ops-lead")
            self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.IDLE)

            holds = read_holds(conn_idle, tenant_id=T1, card_id=self.card_id)
            self.assertEqual(holds.card_id, self.card_id)
            self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.IDLE)

            # Missing card raises LookupError and returns conn cleanly to IDLE!
            with self.assertRaises(LookupError):
                read_holds(conn_idle, tenant_id=T1, card_id=missing_card)
            self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.IDLE)

            # disposition_read opens REPEATABLE READ READ ONLY and calls read_holds INTRANS!
            facts = read_disposition_facts(conn_idle, tenant_id=T1, card_id=self.card_id)
            self.assertEqual(facts.card_id, self.card_id)
            self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.IDLE)
        finally:
            conn_idle.close()

        # 2. autocommit=False, IDLE with unset app.tenant_id -> ValueError + cleanly IDLE.
        bare = _open_app_conn(autocommit=False, tenant_id=None)
        try:
            self.assertEqual(bare.info.transaction_status, TransactionStatus.IDLE)
            with self.assertRaises(ValueError):
                read_holds(bare, tenant_id=T1, card_id=self.card_id)
            self.assertEqual(bare.info.transaction_status, TransactionStatus.IDLE)
            with self.assertRaises(ValueError):
                authorized_serious_event_scopes(bare, tenant_id=T1, actor_ref="ops-lead")
            self.assertEqual(bare.info.transaction_status, TransactionStatus.IDLE)
            with self.assertRaises(ValueError):
                read_serious_event_posture(bare, tenant_id=T1, now=now, actor_ref="ops-lead")
            self.assertEqual(bare.info.transaction_status, TransactionStatus.IDLE)
        finally:
            bare.close()

        # 3. Already-INTRANS connection -> joins caller's tx without nesting BEGIN/SET TX.
        conn_tx = _open_app_conn(autocommit=False, tenant_id=T1)
        try:
            with conn_tx.cursor() as cur:
                cur.execute("SELECT 1")
            self.assertEqual(conn_tx.info.transaction_status, TransactionStatus.INTRANS)

            read_send_posture(conn_tx, tenant_id=T1)
            authorized_serious_event_scopes(conn_tx, tenant_id=T1, actor_ref="ops-lead")
            read_serious_event_posture(conn_tx, tenant_id=T1, now=now, actor_ref="ops-lead")
            read_holds(conn_tx, tenant_id=T1, card_id=self.card_id)
            with self.assertRaises(LookupError):
                read_holds(conn_tx, tenant_id=T1, card_id=missing_card)
            self.assertEqual(conn_tx.info.transaction_status, TransactionStatus.INTRANS)
            with conn_tx.cursor() as cur:
                cur.execute("SELECT 1")
                self.assertEqual(cur.fetchone()[0], 1)
            conn_tx.rollback()
        finally:
            conn_tx.close()

        # 4. autocommit=True, IDLE -> succeeds and remains IDLE.
        conn_ac = _open_app_conn(autocommit=True, tenant_id=T1)
        try:
            read_send_posture(conn_ac, tenant_id=T1)
            authorized_serious_event_scopes(conn_ac, tenant_id=T1, actor_ref="ops-lead")
            read_serious_event_posture(conn_ac, tenant_id=T1, now=now, actor_ref="ops-lead")
            read_holds(conn_ac, tenant_id=T1, card_id=self.card_id)
            self.assertEqual(conn_ac.info.transaction_status, TransactionStatus.IDLE)
        finally:
            conn_ac.close()

        # 5. INERROR and closed UNKNOWN fail closed with RuntimeError.
        conn_err = _open_app_conn(autocommit=False, tenant_id=T1)
        try:
            with self.assertRaises(psycopg.errors.DivisionByZero):
                conn_err.execute("SELECT 1 / 0")
            self.assertEqual(conn_err.info.transaction_status, TransactionStatus.INERROR)
            with self.assertRaises(RuntimeError):
                read_send_posture(conn_err, tenant_id=T1)
            with self.assertRaises(RuntimeError):
                authorized_serious_event_scopes(conn_err, tenant_id=T1, actor_ref="ops-lead")
            with self.assertRaises(RuntimeError):
                read_serious_event_posture(conn_err, tenant_id=T1, now=now, actor_ref="ops-lead")
            with self.assertRaises(RuntimeError):
                read_holds(conn_err, tenant_id=T1, card_id=self.card_id)
            conn_err.rollback()
        finally:
            conn_err.close()

        closed_conn = _open_app_conn(autocommit=True, tenant_id=T1)
        closed_conn.close()
        self.assertEqual(closed_conn.info.transaction_status, TransactionStatus.UNKNOWN)
        with self.assertRaises(RuntimeError):
            read_send_posture(closed_conn, tenant_id=T1)
        with self.assertRaises(RuntimeError):
            authorized_serious_event_scopes(closed_conn, tenant_id=T1, actor_ref="ops-lead")
        with self.assertRaises(RuntimeError):
            read_serious_event_posture(closed_conn, tenant_id=T1, now=now, actor_ref="ops-lead")
        with self.assertRaises(RuntimeError):
            read_holds(closed_conn, tenant_id=T1, card_id=self.card_id)


if __name__ == "__main__":
    unittest.main()
