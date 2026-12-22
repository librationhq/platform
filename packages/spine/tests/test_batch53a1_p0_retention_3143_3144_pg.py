"""Batch 53A-1 — Live PG18 (`spine_app` + `FORCE RLS`) End-to-End Witnesses.

Verifies `[P0] #3143` and `[P0] #3144` against real PostgreSQL 18 under
`spine_app` (`NOSUPERUSER`, `FORCE ROW LEVEL SECURITY`):
  1. [P0] #3143 — `_backfill_missing_clocks()` / `_backfill_clock_start()`
                  anchor strictly to server-recorded `received_at`, never
                  trusting caller/channel-supplied `provenance->>'time'`:
                  forged `2000-01-01T00:00:00Z` cannot trigger immediate 365d
                  early spoliation, and forged `2099-12-31T23:59:59Z` cannot
                  freeze deletion for 74 years.
  2. [P0] #3144 — `_is_genuine_self_lift()` / `lift_legal_hold()` resolve
                  `placed_by` strictly to at most ONE `spine.operators` row by
                  exact case-sensitive `handle` or exact canonical UUID
                  `operator_id`: with case-distinct operators (`Dean-Rivera` vs
                  `dean-rivera`), implicated `dean-rivera` cannot lift
                  `Dean-Rivera`'s broad hold, cannot probe `already lifted` or
                  `cannot precede placed_at`, and cannot bypass anti-spoofing
                  by spoofing `lifted_by='Dean-Rivera'` under `op_2` session
                  GUCs, while genuine exact self-lift by `Dean-Rivera` still
                  succeeds with zero spoliation.

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import pathlib
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import retention, worker  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.store.anchor import local_tsa_signer  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

T1 = db_util.TENANT
T0 = datetime(2026, 12, 15, 10, 0, 0, tzinfo=timezone.utc)
DAYS_365 = 365 * 86400


class Batch53A1RetentionLivePgWitness(unittest.TestCase):
    """End-to-end PG18 witness under `spine_app` (NOSUPERUSER, FORCE RLS)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-tsa-b53a1-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa_dir, True)
        _generate_local_tsa(cls.tsa_dir)
        cls.sign = staticmethod(local_tsa_signer(cls.tsa_dir))

        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app LOGIN PASSWORD 'retention-b53a1-test'")
        cls.addClassCleanup(cls._revoke_app_login)

    @classmethod
    def _revoke_app_login(cls):
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    def _app_conn(self, tenant_id: str, *, autocommit: bool = True):
        conn = psycopg.connect(
            f"postgresql://spine_app:retention-b53a1-test@127.0.0.1:"
            f"{db_util.PORT}/postgres",
            autocommit=autocommit,
        )
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            who = cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            ).fetchone()
        if not autocommit:
            conn.commit()
        self.assertEqual(who, ("spine_app", False, False))
        return conn

    def _q(self, conn, sql: str, *params):
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _seed_campus(self, tenant_id: str, slug: str, handles: tuple[str, ...]) -> dict[str, str]:
        """Seed a fresh synthetic campus with distinct campus-wide hold roles per handle.

        `spine.operator_roles` enforces `UNIQUE (tenant_id, role) WHERE role IN
        ('shield_officer', 'shield_backup')`, so distinct roles (`shield_officer`,
        `shield_backup`, then `approver` with `zone IS NULL`) are assigned and
        verified for every seeded handle (never silently skipped).
        """
        role_slots = ("shield_officer", "shield_backup")
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true) ON CONFLICT (tenant_id) DO NOTHING",
                (tenant_id, slug, f"{slug} (synthetic)"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            for idx, handle in enumerate(handles):
                role = role_slots[idx] if idx < len(role_slots) else "approver"
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                    "VALUES (%s, %s, %s, crypt('meridian-sandbox', gen_salt('bf')))",
                    (tenant_id, handle, f"{handle} (fictional)"),
                )
                cur.execute(
                    "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                    "VALUES (%s, %s, %s, NULL, 'test:b53a1')",
                    (tenant_id, handle, role),
                )
            cur.execute(
                "SELECT handle, operator_id::text FROM spine.operators "
                "WHERE tenant_id = %s",
                (tenant_id,),
            )
            op_ids = {str(h): str(oid) for h, oid in cur.fetchall()}
            cur.execute(
                "SELECT handle FROM spine.operator_roles "
                "WHERE tenant_id = %s AND zone IS NULL",
                (tenant_id,),
            )
            granted_handles = {str(r[0]) for r in cur.fetchall()}
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        self.assertEqual(set(op_ids), set(handles))
        self.assertEqual(granted_handles, set(handles))
        return op_ids

    def _set_gucs(
        self,
        conn,
        *,
        reader_seat: str = "",
        operator_ref: str = "",
        reader_operator_id: str = "",
        operator_id: str = "",
    ) -> None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.reader_seat', %s, false)", (reader_seat,))
            cur.execute("SELECT set_config('app.operator_ref', %s, false)", (operator_ref,))
            cur.execute("SELECT set_config('app.reader_operator_id', %s, false)", (reader_operator_id,))
            cur.execute("SELECT set_config('app.operator_id', %s, false)", (operator_id,))

    def test_pg_3143_backfill_ignores_forged_past_and_future_provenance_time(self):
        """[P0] #3143 live PG18 witness: forged past (2000-01-01Z) and future
        (2099-12-31Z) `provenance.time` both backfill strictly from server `received_at`."""
        t = "00000000-0000-4000-8000-000000005301"
        self._seed_campus(t, "b53a1-3143-campus", ("shield-officer",))
        app = self._app_conn(t, autocommit=True)

        # Pre-policy reports carrying caller-forged past and future provenance.time
        r_past = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="member-3143-past@example.edu",
            verification_tier="authenticated_member",
            content_text="Brand-new report with forged 2000 provenance time.",
            intake_priority="normal",
            provenance={
                "source": "member_web",
                "chain": "direct",
                "time": "2000-01-01T00:00:00Z",
            },
            arrived_at=T0,
        )
        r_future = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="member-3143-future@example.edu",
            verification_tier="authenticated_member",
            content_text="Brand-new report with forged 2099 provenance time.",
            intake_priority="normal",
            provenance={
                "source": "member_web",
                "chain": "direct",
                "time": "2099-12-31T23:59:59Z",
            },
            arrived_at=T0,
        )

        # Confirm intake preserved the caller-supplied provenance->>'time' verbatim
        # while PostgreSQL recorded server `received_at`.
        past_recv, past_prov_time = self._q(
            app,
            "SELECT received_at, provenance->>'time' FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s::uuid",
            t,
            r_past["report_id"],
        )[0]
        future_recv, future_prov_time = self._q(
            app,
            "SELECT received_at, provenance->>'time' FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s::uuid",
            t,
            r_future["report_id"],
        )[0]
        self.assertEqual(past_prov_time, "2000-01-01T00:00:00Z")
        self.assertEqual(future_prov_time, "2099-12-31T23:59:59Z")

        # Establish 365-day institutional retention policy
        max_recv = max(past_recv, future_recv)
        retention.establish_retention_policy(
            app,
            tenant_id=t,
            policy_ref="b53a1-365d",
            retention_seconds=DAYS_365,
            established_by="shield-officer",
            now=max_recv,
        )

        # Same-day sweep (+1h): BOTH clocks backfill strictly to received_at + 365d;
        # ZERO early spoliation of r_past!
        res_same_day = retention.sweep_retention(
            app, tenant_id=t, now=max_recv + timedelta(hours=1)
        )
        self.assertEqual(res_same_day.get("attached"), 2)
        self.assertEqual(res_same_day.get("shredded", 0), 0)

        past_exp = self._q(
            app,
            "SELECT expires_at FROM spine.retention_clocks "
            "WHERE tenant_id = %s AND subject_ref = %s",
            t,
            retention.report_subject_ref(r_past["report_id"]),
        )[0][0]
        future_exp = self._q(
            app,
            "SELECT expires_at FROM spine.retention_clocks "
            "WHERE tenant_id = %s AND subject_ref = %s",
            t,
            retention.report_subject_ref(r_future["report_id"]),
        )[0][0]
        self.assertEqual(past_exp, past_recv + timedelta(days=365))
        self.assertEqual(future_exp, future_recv + timedelta(days=365))

        # r_past content & DEK remain intact after same-day sweep
        past_text = self._q(
            app,
            "SELECT content_text FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s::uuid",
            t,
            r_past["report_id"],
        )[0][0]
        self.assertIn("forged 2000 provenance time", past_text)

        # Sweep just past 365 days (+365d 1h): BOTH reports expire and shred cleanly
        # (r_future did NOT freeze deletion for 74 years!).
        res_365d = retention.sweep_retention(
            app, tenant_id=t, now=max_recv + timedelta(days=365, hours=1)
        )
        self.assertEqual(res_365d.get("shredded"), 2)
        for rep in (r_past, r_future):
            txt = self._q(
                app,
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t,
                rep["report_id"],
            )[0][0]
            self.assertEqual(txt, "")
            live_deks = self._q(
                app,
                "SELECT COUNT(*) FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid AND shredded_at IS NULL",
                t,
                rep["card_id"],
            )[0][0]
            self.assertEqual(live_deks, 0)

    def test_pg_3144_case_distinct_operators_self_lift_isolation_and_anti_spoof(self):
        """[P0] #3144 live PG18 witness: case-distinct operators (`Dean-Rivera` op_1 vs
        `dean-rivera` op_2) cannot cross-lift broad holds or spoof session GUCs, while
        genuine exact self-lift (handle and canonical UUID) still succeeds safely."""
        t = "00000000-0000-4000-8000-000000005302"
        op_ids = self._seed_campus(t, "b53a1-3144-campus", ("Dean-Rivera", "dean-rivera"))
        op_upper_id = op_ids["Dean-Rivera"]
        op_lower_id = op_ids["dean-rivera"]
        self.assertNotEqual(op_upper_id, op_lower_id)

        app = self._app_conn(t, autocommit=True)
        app_guc = self._app_conn(t, autocommit=True)

        retention.establish_retention_policy(
            app,
            tenant_id=t,
            policy_ref="b53a1-3144-60s",
            retention_seconds=60,
            established_by="Dean-Rivera",
            now=T0,
        )

        # Single elevated shielded report (visible_cards == [] for broad holds)
        rep_elev = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="shielded-3144@example.edu",
            verification_tier="authenticated_member",
            content_text="Shielded report implicating lowercase dean-rivera.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        card_elev = rep_elev["card_id"]

        # Place and lift a historical tenant hold by Dean-Rivera BEFORE elevation so we
        # can test zero already-lifted oracle post-elevation.
        h_hist = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "tenant"},
            placed_by="Dean-Rivera",
            reason="Fictional historical broad hold by Dean-Rivera.",
            now=T0 + timedelta(seconds=2),
        )["hold_id"]
        retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=h_hist,
            lifted_by="Dean-Rivera",
            reason="Fictional historical lift by Dean-Rivera.",
            now=T0 + timedelta(seconds=5),
        )

        # Elevate rep_elev and implicate both case-distinct seats (`op_lower_id` and `op_upper_id`)
        # so `card_elev` is hidden from each without relying on cross-operator handle fusion (#3220).
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            cur.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                (t, rep_elev["report_id"]),
            )
            cur.execute(
                "UPDATE spine.cards SET implicated_refs = %s "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                ([op_lower_id, op_upper_id], t, card_elev),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        # Active broad holds placed by Dean-Rivera (op_1)
        h_tenant = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "tenant"},
            placed_by="Dean-Rivera",
            reason="Fictional active tenant hold by Dean-Rivera.",
            now=T0 + timedelta(seconds=10),
        )["hold_id"]
        h_person = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "person", "person_ref": "shielded-3144@example.edu"},
            placed_by="Dean-Rivera",
            reason="Fictional active person hold by Dean-Rivera.",
            now=T0 + timedelta(seconds=10),
        )["hold_id"]

        # (a) Implicated lowercase `dean-rivera` (op_2) attempting to lift Dean-Rivera's
        #     broad holds (active, already-lifted, or backdated) -> flat LookupError!
        self._set_gucs(app_guc, reader_seat="dean-rivera", operator_id=op_lower_id)
        for target_hid, probe_now, label in (
            (h_tenant, T0 + timedelta(seconds=20), "active tenant hold"),
            (h_person, T0 + timedelta(seconds=20), "active person hold"),
            (h_hist, T0 + timedelta(seconds=20), "already-lifted tenant hold (no state oracle)"),
            (h_tenant, T0 + timedelta(seconds=1), "backdated lift (no timestamp oracle)"),
        ):
            with self.assertRaises(LookupError, msg=label) as ctx:
                retention.lift_legal_hold(
                    app_guc,
                    tenant_id=t,
                    hold_id=target_hid,
                    lifted_by="dean-rivera",
                    reason="Fictional cross-case lift attempt.",
                    now=probe_now,
                )
            self.assertEqual(str(ctx.exception), f"no legal hold {target_hid!r} in tenant {t}")

        # (b) Spoofing `lifted_by="Dean-Rivera"` while session GUC carries op_2 or
        #     non-exact whitespace/wrapped tokens -> flat LookupError!
        for guc_kwargs, label in (
            ({"operator_id": op_lower_id}, "app.operator_id = op_2"),
            ({"reader_operator_id": op_lower_id}, "app.reader_operator_id = op_2"),
            ({"reader_seat": "dean-rivera"}, "app.reader_seat = dean-rivera"),
            ({"operator_ref": "dean-rivera"}, "app.operator_ref = dean-rivera"),
            ({"reader_seat": " Dean-Rivera "}, "whitespace-padded handle GUC"),
            ({"operator_id": f"urn:uuid:{op_upper_id}"}, "wrapped UUID GUC"),
            ({"reader_operator_id": "Dean-Rivera"}, "uuid-only reader_operator_id carrying handle"),
            ({"operator_id": "Dean-Rivera"}, "uuid-only operator_id carrying handle"),
        ):
            self._set_gucs(app_guc, **guc_kwargs)
            with self.assertRaises(LookupError, msg=label) as ctx_s:
                retention.lift_legal_hold(
                    app_guc,
                    tenant_id=t,
                    hold_id=h_tenant,
                    lifted_by="Dean-Rivera",
                    reason="Fictional GUC spoof attempt.",
                    now=T0 + timedelta(seconds=25),
                )
            self.assertEqual(str(ctx_s.exception), f"no legal hold {h_tenant!r} in tenant {t}")

        # Both active holds remain unlifted
        unlifted_count = self._q(
            app,
            "SELECT COUNT(*) FROM spine.legal_holds "
            "WHERE tenant_id = %s AND hold_id = ANY(%s::uuid[]) AND lifted_at IS NULL",
            t,
            [h_tenant, h_person],
        )[0][0]
        self.assertEqual(unlifted_count, 2)

        # (c) Genuine exact self-lift by `Dean-Rivera` (op_1) with exact op_1 GUCs succeeds,
        #     installing independent protective WORKER_ACTOR_REF card holds on card_elev!
        self._set_gucs(app_guc, reader_seat="Dean-Rivera", operator_id=op_upper_id)
        for target_hid in (h_tenant, h_person):
            res_lift = retention.lift_legal_hold(
                app_guc,
                tenant_id=t,
                hold_id=target_hid,
                lifted_by="Dean-Rivera",
                reason="Fictional genuine exact self-lift by Dean-Rivera.",
                now=T0 + timedelta(seconds=30),
            )
            self.assertEqual(res_lift["lifted_by"], "Dean-Rivera")
            self.assertEqual(res_lift["affected_cards"], [])

        # (d) Canonical UUID placed_by (`op_upper_id`) also allows exact self-lift by op_1
        #     while rejecting op_2 with flat LookupError!
        h_uuid_placed = str(
            self._q(
                app,
                "INSERT INTO spine.legal_holds (tenant_id, scope, placed_by, placed_at) "
                "VALUES (%s, %s, %s, %s) RETURNING hold_id::text",
                t,
                json.dumps({"kind": "tenant"}),
                op_upper_id,
                T0 + timedelta(seconds=35),
            )[0][0]
        )
        self._set_gucs(app_guc, reader_seat="dean-rivera", operator_id=op_lower_id)
        with self.assertRaises(LookupError) as ctx_u2:
            retention.lift_legal_hold(
                app_guc,
                tenant_id=t,
                hold_id=h_uuid_placed,
                lifted_by="dean-rivera",
                reason="Fictional op_2 lift of op_1 UUID-placed hold.",
                now=T0 + timedelta(seconds=40),
            )
        self.assertEqual(str(ctx_u2.exception), f"no legal hold {h_uuid_placed!r} in tenant {t}")

        self._set_gucs(app_guc, reader_seat="Dean-Rivera", operator_id=op_upper_id)
        res_uuid = retention.lift_legal_hold(
            app_guc,
            tenant_id=t,
            hold_id=h_uuid_placed,
            lifted_by="Dean-Rivera",
            reason="Fictional op_1 genuine lift of UUID-placed hold.",
            now=T0 + timedelta(seconds=45),
        )
        self.assertEqual(res_uuid["lifted_by"], "Dean-Rivera")
        self.assertEqual(res_uuid["affected_cards"], [])

        # Protective WORKER_ACTOR_REF card holds protect card_elev against worker.beat past expiry!
        beat = worker.beat(app, tenant_id=t, sign=self.sign, now=T0 + timedelta(minutes=10))
        self.assertEqual(beat["errors"], {}, beat)
        self.assertEqual(beat["retention"].get("shredded", 0), 0)
        elev_text = self._q(
            app,
            "SELECT content_text FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s::uuid",
            t,
            rep_elev["report_id"],
        )[0][0]
        self.assertIn("implicating lowercase dean-rivera", elev_text)

    def test_pg_3144_cross_operator_uuid_handle_collision_and_uuid_guc_slots(self):
        """[P1] Live PG18 witness: if `op_2.handle == op_1.operator_id` (lower or upper),
        implicated `op_2` spoofing `lifted_by='Dean-Rivera'` under `app.reader_seat` /
        `app.operator_ref` gets flat LookupError on active & already-lifted holds;
        UUID-only GUC slots reject handle strings."""
        t = "00000000-0000-4000-8000-000000005303"
        op_ids = self._seed_campus(t, "b53a1-3144-uuid-collision", ("Dean-Rivera",))
        op1_id = op_ids["Dean-Rivera"]

        # Seat a second campus-wide approver whose handle is op1_id.upper()
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, %s, 'UUID Twin (fictional)', crypt('meridian-sandbox', gen_salt('bf'))) "
                "RETURNING operator_id::text",
                (t, op1_id.upper()),
            )
            op2_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, %s, 'approver', NULL, 'test:b53a1')",
                (t, op1_id.upper()),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        self.assertNotEqual(op1_id, op2_id)

        app = self._app_conn(t, autocommit=True)
        app_guc = self._app_conn(t, autocommit=True)

        retention.establish_retention_policy(
            app,
            tenant_id=t,
            policy_ref="b53a1-3144-col-60s",
            retention_seconds=60,
            established_by="Dean-Rivera",
            now=T0,
        )
        rep_elev = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="shielded-3144-col@example.edu",
            verification_tier="authenticated_member",
            content_text="Shielded report implicating UUID-handle twin operator.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        card_elev = rep_elev["card_id"]

        h_hist = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "tenant"},
            placed_by="Dean-Rivera",
            reason="Fictional historical hold before elevation.",
            now=T0 + timedelta(seconds=2),
        )["hold_id"]
        retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=h_hist,
            lifted_by="Dean-Rivera",
            reason="Fictional historical lift before elevation.",
            now=T0 + timedelta(seconds=5),
        )

        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            cur.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                (t, rep_elev["report_id"]),
            )
            cur.execute(
                "UPDATE spine.cards SET implicated_refs = %s "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                ([op2_id], t, card_elev),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        h_active = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "tenant"},
            placed_by="Dean-Rivera",
            reason="Fictional active hold under UUID-handle collision.",
            now=T0 + timedelta(seconds=10),
        )["hold_id"]

        for guc_kwargs, label in (
            ({"reader_seat": op1_id.upper()}, "upper-reader_seat"),
            ({"reader_seat": op1_id}, "lower-reader_seat"),
            ({"operator_ref": op1_id.upper()}, "upper-operator_ref"),
            ({"operator_ref": op1_id}, "lower-operator_ref"),
            ({"reader_operator_id": "Dean-Rivera"}, "uuid-only reader_operator_id handle"),
            ({"operator_id": "Dean-Rivera"}, "uuid-only operator_id handle"),
        ):
            self._set_gucs(app_guc, **guc_kwargs)
            for target_hid in (h_active, h_hist):
                with self.assertRaises(LookupError, msg=f"{label} on {target_hid}") as ctx:
                    retention.lift_legal_hold(
                        app_guc,
                        tenant_id=t,
                        hold_id=target_hid,
                        lifted_by="Dean-Rivera",
                        reason="Fictional UUID-handle collision spoof.",
                        now=T0 + timedelta(seconds=20),
                    )
                self.assertEqual(str(ctx.exception), f"no legal hold {target_hid!r} in tenant {t}")

        unlifted = self._q(
            app,
            "SELECT lifted_at FROM spine.legal_holds "
            "WHERE tenant_id = %s AND hold_id = %s::uuid",
            t,
            h_active,
        )[0][0]
        self.assertIsNone(unlifted)


if __name__ == "__main__":
    unittest.main()
