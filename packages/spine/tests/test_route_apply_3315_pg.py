"""Live PG18 ``spine_app`` + ``FORCE RLS`` witnesses for #3315 [P0] (`packages/spine/route/apply.py`).

Exercises all 5 hardened P0 defects end-to-end against real PostgreSQL 18 with
both restricted ``spine_app`` (``FORCE RLS``) and bypassing superuser
connections (proving Python tenancy guards hold even where RLS does not bind):

  1. ``commit_action()`` / ``override()`` ``CrossTenantStr`` / ``EvilUUID``
     bypass and ``#690`` waiting-alarm hold split.
  2. ``route_card()`` ``SplitTenantStr`` double-read bypass.
  3. ``override()`` pre-tenancy validation inversion and ``IDLE`` hygiene.
  4. Raw ``urn:uuid:`` rejected with ``ValueError`` BEFORE SQL (never PG
     ``22P02`` ``InvalidTextRepresentation``) across all entry points.
  5. ``_card_is_elevated()`` missing tenancy, ordering before ``card_id``
     validation, standalone ``autocommit=False, IDLE`` ``REPEATABLE READ READ
     ONLY`` snapshot returning cleanly to ``IDLE`` (zero ``INTRANS`` leak),
     caller ``INTRANS`` preservation, and fail-closed on ``INERROR`` /
     ``closed=True``.

Fictional data only (``@example.edu``, synthetic UUIDs, fixed UTC timestamps).
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import pathlib
import sys
import unittest
from uuid import UUID, uuid4

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.route import apply as apply_mod  # noqa: E402
from packages.spine.statespec.model import Base, Overlay  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402


T1 = db_util.TENANT
NOW = datetime(2026, 8, 4, 4, 0, tzinfo=timezone.utc)


class _CrossTenantStr(str):
    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, first)
        obj._first = first
        obj._second = second
        obj._reads = 0
        return obj

    def __str__(self) -> str:
        self._reads += 1
        return self._first if self._reads == 1 else self._second


class _SplitTenantStr(str):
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
        reads = object.__getattribute__(self, "_reads") + 1
        object.__setattr__(self, "_reads", reads)
        return (
            object.__getattribute__(self, "_first")
            if reads == 1
            else object.__getattribute__(self, "_second")
        )


def _open_app_conn(tenant_id: str | None = T1, *, autocommit: bool = False):
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=True)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT set_config('app.tenant_id', %s, false)",
            ("" if tenant_id is None else tenant_id,),
        )
    if not autocommit:
        conn.autocommit = False
    return conn


def _open_su_conn(tenant_id: str | None = T1, *, autocommit: bool = False):
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT set_config('app.tenant_id', %s, false)",
            ("" if tenant_id is None else tenant_id,),
        )
    if not autocommit:
        conn.autocommit = False
    return conn


class Issue3315RouteApplyPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

    def _fresh_fictional_tenant(self, slug_suffix: str) -> str:
        tid = str(uuid4())
        with self.su_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true)",
                (tid, f"route3315-{slug_suffix}", f"Route 3315 {slug_suffix} College"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "SELECT %s, release_id, ontology_release, compiled_from "
                "FROM spine.graph_releases WHERE tenant_id = %s ON CONFLICT DO NOTHING",
                (tid, T1),
            )
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                "node_id, node_type, label, epistemic_class, provenance, attrs) "
                "SELECT %s, release_id, ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance, attrs "
                "FROM spine.graph_nodes WHERE tenant_id = %s ON CONFLICT DO NOTHING",
                (tid, T1),
            )
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, ontology_release, "
                "edge_type, src_node, dst_node, epistemic_class, provenance, attrs) "
                "SELECT %s, release_id, ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs "
                "FROM spine.graph_edges WHERE tenant_id = %s ON CONFLICT DO NOTHING",
                (tid, T1),
            )
        return tid

    def _seed_card(
        self,
        tenant_id: str,
        *,
        base: str = "triaged",
        shield: str = "default",
        waiting_alarm: bool = False,
    ) -> str:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            card_id = str(
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, base, resolve, protect, overlay) "
                    "VALUES (%s, %s, 'none', 'none', 'none') RETURNING card_id",
                    (tenant_id, base),
                ).fetchone()[0]
            )
            report_id = str(
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                    "verification_tier, intake_priority, shield_level, content_text, provenance) "
                    "VALUES (%s, %s, 'member_web', 'unverified', 'normal', %s, "
                    "'Fictional accessibility report at aspen west door.', "
                    "'{\"source\":\"member_web\"}'::jsonb) RETURNING report_id",
                    (tenant_id, card_id, shield),
                ).fetchone()[0]
            )
            if waiting_alarm:
                cur.execute(
                    "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
                    "VALUES (%s, %s::jsonb, 'tripwire_lexicon')",
                    (
                        tenant_id,
                        json.dumps(
                            {
                                "source_channel": "member_web",
                                "appeal": {"report_id": report_id},
                                "note": "fictional waiting alarm",
                            }
                        ),
                    ),
                )
        return card_id

    def test_defect1_and_defect2_spoofed_tenant_and_card_blocked_across_roles(self):
        t2 = self._fresh_fictional_tenant("d1d2")
        c1 = self._seed_card(T1, base="triaged", waiting_alarm=True)
        c2 = self._seed_card(t2, base="triaged", waiting_alarm=False)

        app_t1 = _open_app_conn(T1, autocommit=False)
        self.addCleanup(app_t1.close)
        su_t1 = _open_su_conn(T1, autocommit=False)
        self.addCleanup(su_t1.close)

        for role_label, conn in (("spine_app", app_t1), ("superuser", su_t1)):
            for attack_label, bad_tid in (
                ("CrossTenantStr", _CrossTenantStr(T1, t2)),
                ("SplitTenantStr", _SplitTenantStr(T1, t2)),
                ("EvilUUID", _EvilUUID(T1, t2)),
            ):
                with self.subTest(role=role_label, attack=attack_label, fn="commit_action"):
                    with self.assertRaises(ValueError):
                        apply_mod.commit_action(
                            conn,
                            bad_tid,
                            c2,
                            "early_not_campus",
                            {"_actor": {"type": "human", "ref": "dean-rivera"}},
                            expect_base="triaged",
                        )
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

                with self.subTest(role=role_label, attack=attack_label, fn="route_card"):
                    with self.assertRaises(ValueError):
                        apply_mod.route_card(
                            conn,
                            tenant_id=bad_tid,
                            card_id=c2,
                            issue_class="access.entrance",
                            entities=["asset-opener-aspen-w"],
                            urgency="low",
                            calendar_window="business_hours",
                            now=NOW,
                        )
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # Verify victim t2 card and T1 card remain untouched.
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t2,))
            self.assertEqual(
                cur.execute(
                    "SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s",
                    (t2, c2),
                ).fetchone()[0],
                "triaged",
            )

        # Lawful uppercase / UUID spelling on T1 still enforces #690 waiting_alarm hold!
        with self.assertRaises(apply_mod.ActionRefused) as held:
            apply_mod.commit_action(
                app_t1,
                UUID(T1),
                c1.upper(),
                "early_not_campus",
                {"_actor": {"type": "human", "ref": "dean-rivera"}},
                expect_base="triaged",
            )
        self.assertEqual(held.exception.holds, ("waiting_alarm",))
        self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)

        # Lawful route_card with uppercase/UUID spelling succeeds on PG18 + spine_app + FORCE RLS.
        distress_cb = []
        apply_mod.route_card(
            app_t1,
            tenant_id=T1.upper(),
            card_id=UUID(c1),
            issue_class="access.entrance",
            entities=["asset-opener-aspen-w"],
            urgency="low",
            calendar_window="business_hours",
            now=NOW,
            on_distress=lambda: distress_cb.append(True),
        )
        self.assertEqual(distress_cb, [True])
        self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)

    def test_defect3_override_tenancy_precedes_secondary_validation_and_stays_idle(self):
        t2 = self._fresh_fictional_tenant("d3")
        card_id = self._seed_card(T1, base="routing_exception")

        # Unset session -> tenancy fails BEFORE blank reason/actor/owner or urn card_id
        app_unset = _open_app_conn(None, autocommit=False)
        self.addCleanup(app_unset.close)
        with self.assertRaises(ValueError) as ctx_unset:
            apply_mod.override(
                app_unset,
                tenant_id=T1,
                card_id=f"urn:uuid:{card_id}",
                owner_ref="",
                actor_ref="",
                reason="",
            )
        self.assertIn("app.tenant_id", str(ctx_unset.exception))
        self.assertEqual(app_unset.info.transaction_status, TransactionStatus.IDLE)

        # Cross-tenant session -> tenancy fails BEFORE secondary validation
        app_t2 = _open_app_conn(t2, autocommit=False)
        self.addCleanup(app_t2.close)
        with self.assertRaises(ValueError) as ctx_cross:
            apply_mod.override(
                app_t2,
                tenant_id=T1,
                card_id=f"urn:uuid:{card_id}",
                owner_ref="",
                actor_ref="",
                reason="",
            )
        self.assertIn("different campus", str(ctx_cross.exception))
        self.assertEqual(app_t2.info.transaction_status, TransactionStatus.IDLE)

        # Matching session -> blank or control/bidi/NUL/surrogate fields rejected cleanly (returns to IDLE); lawful override succeeds
        app_t1 = _open_app_conn(T1, autocommit=False)
        self.addCleanup(app_t1.close)
        for bad_kw in (
            dict(owner_ref="seat-mech-utilities", actor_ref="operator:r.okafor@example.edu", reason="   "),
            dict(owner_ref="seat-mech-utilities", actor_ref="operator:r.okafor@example.edu", reason="ok\nline2"),
            dict(owner_ref="seat-mech-utilities", actor_ref="operator:r.okafor\u202e@example.edu", reason="valid"),
            dict(owner_ref="seat-mech-utilities\x00", actor_ref="operator:r.okafor@example.edu", reason="valid"),
        ):
            with self.subTest(bad_override=bad_kw):
                with self.assertRaises(ValueError):
                    apply_mod.override(app_t1, tenant_id=T1, card_id=card_id, **bad_kw)
                self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)

        apply_mod.override(
            app_t1,
            tenant_id=T1.upper(),
            card_id=UUID(card_id),
            owner_ref="seat-mech-utilities",
            actor_ref="operator:r.okafor@example.edu",
            reason="Fictional manual placement for #3315 witness.",
        )
        self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            self.assertEqual(
                cur.execute(
                    "SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s",
                    (T1, card_id),
                ).fetchone()[0],
                "active",
            )

    def test_defect4_raw_urn_uuid_raises_value_error_never_pg_22p02(self):
        card_id = self._seed_card(T1, base="triaged")
        app_t1 = _open_app_conn(T1, autocommit=False)
        self.addCleanup(app_t1.close)

        urn_tid = f"urn:uuid:{T1}"
        urn_cid = f"urn:uuid:{card_id}"

        for tid_arg, cid_arg in ((urn_tid, card_id), (T1, urn_cid)):
            with self.subTest(tid=tid_arg, cid=cid_arg):
                with self.assertRaises(ValueError):
                    apply_mod.commit_action(
                        app_t1,
                        tid_arg,
                        cid_arg,
                        "early_not_campus",
                        {"_actor": {"type": "human", "ref": "dean-rivera"}},
                    )
                self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)

                with self.assertRaises(ValueError):
                    apply_mod.override(
                        app_t1,
                        tenant_id=tid_arg,
                        card_id=cid_arg,
                        owner_ref="seat-mech-utilities",
                        actor_ref="operator:r.okafor@example.edu",
                        reason="fictional",
                    )
                self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)

                with self.assertRaises(ValueError):
                    apply_mod.route_card(
                        app_t1,
                        tenant_id=tid_arg,
                        card_id=cid_arg,
                        issue_class="access.entrance",
                        entities=["asset-opener-aspen-w"],
                        urgency="low",
                        calendar_window="business_hours",
                        now=NOW,
                    )
                self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)

                with self.assertRaises(ValueError):
                    apply_mod._card_is_elevated(app_t1, tid_arg, cid_arg)
                self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)

                with app_t1.transaction(), app_t1.cursor() as cur:
                    with self.assertRaises(ValueError):
                        apply_mod._intake_distress_engaged(cur, tid_arg, cid_arg)
                    with self.assertRaises(ValueError):
                        apply_mod._an_alarm_waits(cur, tid_arg, cid_arg)
                    with self.assertRaises(ValueError):
                        apply_mod.alarm_waits_for(cur, tid_arg, cid_arg)
                    with self.assertRaises(ValueError):
                        apply_mod.waiting_alarm_holds(
                            cur, tid_arg, cid_arg, Overlay.NONE, Base.TRIAGED
                        )
                self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)

    def test_defect5_card_is_elevated_tenancy_repeatable_read_idle_and_fail_closed(self):
        t2 = self._fresh_fictional_tenant("d5")
        c_elev = self._seed_card(T1, base="triaged", shield="elevated")
        c_plain = self._seed_card(T1, base="triaged", shield="default")

        # 1. Unset session: tenancy fails strictly BEFORE card_id validation and stays IDLE
        app_unset = _open_app_conn(None, autocommit=False)
        self.addCleanup(app_unset.close)
        with self.assertRaises(ValueError) as ctx_u:
            apply_mod._card_is_elevated(app_unset, T1, f"urn:uuid:{c_elev}")
        self.assertIn("app.tenant_id", str(ctx_u.exception))
        self.assertEqual(app_unset.info.transaction_status, TransactionStatus.IDLE)

        # 2. Cross-tenant bypassing superuser: tenancy still blocks cross-tenant read and stays IDLE
        su_t2 = _open_su_conn(t2, autocommit=False)
        self.addCleanup(su_t2.close)
        with self.assertRaises(ValueError) as ctx_s:
            apply_mod._card_is_elevated(su_t2, T1, c_elev)
        self.assertIn("different campus", str(ctx_s.exception))
        self.assertEqual(su_t2.info.transaction_status, TransactionStatus.IDLE)

        # 3. Standalone autocommit=False IDLE: returns exact result and returns to IDLE (no INTRANS leak!)
        app_t1 = _open_app_conn(T1, autocommit=False)
        self.addCleanup(app_t1.close)
        self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)
        self.assertIs(apply_mod._card_is_elevated(app_t1, T1.upper(), UUID(c_elev)), True)
        self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)
        self.assertIs(apply_mod._card_is_elevated(app_t1, f"{{{T1}}}", c_plain), False)
        self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)

        # 4. Caller-owned INTRANS: preserves INTRANS cleanly
        with app_t1.transaction():
            self.assertEqual(app_t1.info.transaction_status, TransactionStatus.INTRANS)
            self.assertIs(apply_mod._card_is_elevated(app_t1, T1, c_elev), True)
            self.assertEqual(app_t1.info.transaction_status, TransactionStatus.INTRANS)
        self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)

        # 5. Aborted INERROR connection fails closed with RuntimeError
        try:
            with app_t1.cursor() as cur:
                cur.execute("SELECT 1 / 0")
        except psycopg.errors.DivisionByZero:
            pass
        self.assertEqual(app_t1.info.transaction_status, TransactionStatus.INERROR)
        with self.assertRaises(RuntimeError):
            apply_mod._card_is_elevated(app_t1, T1, c_elev)
        app_t1.rollback()
        self.assertEqual(app_t1.info.transaction_status, TransactionStatus.IDLE)

        # 6. Closed connection fails closed with RuntimeError
        closed_conn = _open_app_conn(T1, autocommit=False)
        closed_conn.close()
        with self.assertRaises(RuntimeError):
            apply_mod._card_is_elevated(closed_conn, T1, c_elev)


if __name__ == "__main__":
    unittest.main()
