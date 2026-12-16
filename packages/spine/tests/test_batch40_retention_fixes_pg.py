"""Batch 40 — Live PG18 (`spine_app` + `FORCE RLS`) End-to-End Witnesses.

Verifies all five Batch 40 fixes against real PostgreSQL 18 under `spine_app`
(`NOSUPERUSER`, `FORCE ROW LEVEL SECURITY`):
  1. [P0] #2939 — Floor-2 W6-3 / AC-16 across `place_legal_hold`,
                  `lift_legal_hold`, `pause_retention_clock`, and
                  `resume_retention_clock`, including `spine.operators`
                  canonical `handle <-> operator_id` alias expansion and
                  zero existence/shredded/lifted/timestamp oracles.
  2. [P1] #2937 — `_pause_event_info()` authenticates both `spine.events`
                  and unfolded `spine.event_staging WHERE NOT folded`,
                  rejecting folded/quarantined and spoofed-actor rows;
                  `resume_retention_clock()` protects live worker pauses.
  3. [P1] #2938 — Per-report transaction isolation in
                  `_backfill_missing_clocks()`: a boundary-overflow report
                  records zero-PII `backfill_errors` without rolling back
                  healthy backfills or aborting Phase 2 shredding.
  4. [P1] #2940 — `lift_legal_hold()` serializes on the canonical EXCL
                  legal-hold advisory lock and all `event_staging` inserts
                  stamp `created_at = clock_timestamp()`, preserving
                  strict proof-chain causality (`hold_placed` < `hold_lifted`)
                  even when the lifting transaction started earlier.
  5. [P2] #2941 — Malformed-scope `lift_legal_hold()` falls back to tenant
                  scope (both W6-3 and `retention.hold_lifted` staging),
                  strict `_require_aware_utc(None)` refusal, and `ValueError`
                  on unhashable `data_class`/`cause`.

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import pathlib
import shutil
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import retention, worker  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.store import envelope  # noqa: E402
from packages.spine.store.anchor import local_tsa_signer  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

T1 = db_util.TENANT
T0 = datetime(2026, 11, 1, 12, 0, 0, tzinfo=timezone.utc)


class Batch40RetentionLivePgWitness(unittest.TestCase):
    """End-to-end PG18 witness under `spine_app` (NOSUPERUSER, FORCE RLS)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-tsa-b40-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa_dir, True)
        _generate_local_tsa(cls.tsa_dir)
        cls.sign = staticmethod(local_tsa_signer(cls.tsa_dir))

        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app LOGIN PASSWORD 'retention-b40-test'")
        cls.addClassCleanup(cls._revoke_app_login)

    @classmethod
    def _revoke_app_login(cls):
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    def _app_conn(self, tenant_id: str, *, autocommit: bool = True):
        conn = psycopg.connect(
            f"postgresql://spine_app:retention-b40-test@127.0.0.1:"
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

    def _seed_campus(self, tenant_id: str, slug: str) -> dict[str, str]:
        """Seed a fresh synthetic campus with `dean-mercer` (approver) and `shield-officer`."""
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true) ON CONFLICT (tenant_id) DO NOTHING",
                (tenant_id, slug, f"{slug} (synthetic)"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                "VALUES "
                "(%s, 'dean-mercer', 'Dean Mercer (fictional)', "
                " crypt('meridian-sandbox', gen_salt('bf'))), "
                "(%s, 'shield-officer', 'Shield Officer (fictional)', "
                " crypt('meridian-sandbox', gen_salt('bf'))) "
                "ON CONFLICT DO NOTHING",
                (tenant_id, tenant_id),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES "
                "(%s, 'dean-mercer', 'approver', NULL, 'test:b40'), "
                "(%s, 'shield-officer', 'shield_officer', NULL, 'test:b40') "
                "ON CONFLICT DO NOTHING",
                (tenant_id, tenant_id),
            )
            cur.execute(
                "SELECT handle, operator_id::text FROM spine.operators "
                "WHERE tenant_id = %s",
                (tenant_id,),
            )
            op_ids = {str(h): str(oid) for h, oid in cur.fetchall()}
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return op_ids

    def test_pg_2939_w63_all_four_mutators_and_canonical_alias_expansion(self):
        """[P0] #2939: Live PG18 witness across all 4 mutators under `spine_app`."""
        t = "00000000-0000-4000-8000-000000004001"
        op_ids = self._seed_campus(t, "b40-w63-campus")
        dean_oid = op_ids["dean-mercer"]
        app = self._app_conn(t)

        retention.establish_retention_policy(
            app,
            tenant_id=t,
            policy_ref="b40-w63-7d",
            retention_seconds=7 * 86400,
            established_by="shield-officer",
            now=T0,
        )

        rep_elev = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="reporter-w63@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional elevated report implicating campus approver.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        rep_norm = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="reporter-w63@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional ordinary non-elevated report.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        card_elev = rep_elev["card_id"]
        card_norm = rep_norm["card_id"]

        # Mark rep_elev as elevated and implicate dean-mercer via URN-wrapped uppercase operator_id UUID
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
                ([f"urn:uuid:{dean_oid.upper()}"], t, card_elev),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        clk_elev = str(
            self._q(
                app,
                "SELECT clock_id FROM spine.retention_clocks "
                "WHERE tenant_id = %s AND subject_ref = %s",
                t,
                retention.report_subject_ref(rep_elev["report_id"]),
            )[0][0]
        )

        # 1. place_legal_hold(card) and (report) as implicated dean-mercer -> flat LookupError, 0 writes
        with self.assertRaises(LookupError) as ctx_card:
            retention.place_legal_hold(
                app,
                tenant_id=t,
                scope={"kind": "card", "card_id": card_elev},
                placed_by="dean-mercer",
                reason="Fictional card probe.",
                now=T0 + timedelta(hours=1),
            )
        self.assertEqual(str(ctx_card.exception), f"no card {card_elev!r} in tenant {t}")

        with self.assertRaises(LookupError) as ctx_rep:
            retention.place_legal_hold(
                app,
                tenant_id=t,
                scope={"kind": "report", "report_id": rep_elev["report_id"]},
                placed_by="dean-mercer",
                reason="Fictional report probe.",
                now=T0 + timedelta(hours=1),
            )
        self.assertEqual(
            str(ctx_rep.exception), f"no report {rep_elev['report_id']!r} in tenant {t}"
        )
        self.assertEqual(
            self._q(app, "SELECT COUNT(*) FROM spine.legal_holds WHERE tenant_id = %s", t)[0][0],
            0,
        )

        # 2. place_legal_hold(person) as dean-mercer -> protects card_elev in spine.legal_holds,
        #    NEVER leaks card_elev in affected_cards, and NEVER pollutes caller-attributed
        #    hold_placed onto card_elev!
        res_person = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "person", "person_ref": "reporter-w63@example.edu"},
            placed_by="dean-mercer",
            reason="Fictional person hold.",
            now=T0 + timedelta(hours=2),
        )
        self.assertEqual(res_person["affected_cards"], [card_norm])
        self.assertNotIn(card_elev, res_person["affected_cards"])
        staged_for_hold = {
            str(r[0])
            for r in self._q(
                app,
                "SELECT card_id FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'retention.hold_placed' "
                "AND payload->>'hold_id' = %s",
                t,
                res_person["hold_id"],
            )
        }
        self.assertEqual(staged_for_hold, {card_norm})

        # 3. shield-officer places a card hold on card_elev; dean-mercer trying to lift
        #    shield-officer's card hold -> flat LookupError even when backdated (zero timestamp oracle)!
        res_shield = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "card", "card_id": card_elev},
            placed_by="shield-officer",
            reason="Fictional shield-officer card hold on elevated card.",
            now=T0 + timedelta(hours=2, minutes=1),
        )
        with self.assertRaises(LookupError) as ctx_lift:
            retention.lift_legal_hold(
                app,
                tenant_id=t,
                hold_id=res_shield["hold_id"],
                lifted_by="dean-mercer",
                reason="Fictional backdated lift probe on shield card hold.",
                now=T0,  # precedes placed_at!
            )
        self.assertEqual(
            str(ctx_lift.exception),
            f"no legal hold {res_shield['hold_id']!r} in tenant {t}",
        )
        self.assertIsNone(
            self._q(
                app,
                "SELECT lifted_at FROM spine.legal_holds WHERE tenant_id = %s AND hold_id = %s::uuid",
                t,
                res_shield["hold_id"],
            )[0][0]
        )

        # Authorized non-implicated shield-officer CAN lift both holds
        lifted = retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=res_shield["hold_id"],
            lifted_by="shield-officer",
            reason="Fictional authorized lift.",
            now=T0 + timedelta(hours=3),
        )
        self.assertEqual(lifted["affected_cards"], [card_elev])
        retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=res_person["hold_id"],
            lifted_by="shield-officer",
            reason="Fictional authorized lift of dean hold.",
            now=T0 + timedelta(hours=3),
        )

        # Already-lifted shield-officer card hold still gives dean-mercer flat LookupError (zero lifted oracle!)
        with self.assertRaises(LookupError) as ctx_lifted:
            retention.lift_legal_hold(
                app,
                tenant_id=t,
                hold_id=res_shield["hold_id"],
                lifted_by="dean-mercer",
                reason="Fictional already-lifted probe.",
                now=T0 + timedelta(hours=4),
            )
        self.assertEqual(
            str(ctx_lifted.exception),
            f"no legal hold {res_shield['hold_id']!r} in tenant {t}",
        )

        # 4. pause_retention_clock & resume_retention_clock as dean-mercer -> flat LookupError
        with self.assertRaises(LookupError) as ctx_pause:
            retention.pause_retention_clock(
                app,
                tenant_id=t,
                clock_id=clk_elev,
                cause="hold",
                paused_by="dean-mercer",
                reason="Fictional pause probe.",
                now=T0 + timedelta(hours=4),
            )
        self.assertEqual(
            str(ctx_pause.exception), f"no retention clock {clk_elev!r} in tenant {t}"
        )

        # Shield officer pauses, dean-mercer cannot resume, shield officer resumes
        p_out = retention.pause_retention_clock(
            app,
            tenant_id=t,
            clock_id=clk_elev,
            cause="discovery",
            paused_by="shield-officer",
            reason="Fictional authorized pause.",
            now=T0 + timedelta(hours=4),
        )
        with self.assertRaises(LookupError) as ctx_resume:
            retention.resume_retention_clock(
                app,
                tenant_id=t,
                clock_id=clk_elev,
                resumed_by="dean-mercer",
                reason="Fictional resume probe.",
                pause_id=p_out["pause_id"],
                now=T0 + timedelta(hours=5),
            )
        self.assertEqual(
            str(ctx_resume.exception), f"no retention clock {clk_elev!r} in tenant {t}"
        )
        r_out = retention.resume_retention_clock(
            app,
            tenant_id=t,
            clock_id=clk_elev,
            resumed_by="shield-officer",
            reason="Fictional authorized resume.",
            pause_id=p_out["pause_id"],
            now=T0 + timedelta(hours=5),
        )
        self.assertEqual(r_out["state"], "running")

        # 5. Even AFTER shredding card_elev's DEK, dean-mercer still gets flat LookupError
        #    (zero shredded-state oracle!) on place_legal_hold, pause, and resume!
        elev_dek = str(
            self._q(
                app,
                "SELECT dek_id FROM spine.dek_registry WHERE tenant_id = %s AND card_id = %s::uuid",
                t,
                card_elev,
            )[0][0]
        )
        envelope.shred_envelope(app, tenant_id=t, dek_id=elev_dek)
        with self.assertRaises(LookupError) as ctx_shred_hold:
            retention.place_legal_hold(
                app,
                tenant_id=t,
                scope={"kind": "card", "card_id": card_elev},
                placed_by="dean-mercer",
                reason="Fictional post-shred card probe.",
                now=T0 + timedelta(hours=6),
            )
        self.assertEqual(str(ctx_shred_hold.exception), f"no card {card_elev!r} in tenant {t}")
        with self.assertRaises(LookupError) as ctx_shred_pause:
            retention.pause_retention_clock(
                app,
                tenant_id=t,
                clock_id=clk_elev,
                cause="hold",
                paused_by="dean-mercer",
                reason="Fictional post-shred pause probe.",
                now=T0 + timedelta(hours=6),
            )
        self.assertEqual(
            str(ctx_shred_pause.exception), f"no retention clock {clk_elev!r} in tenant {t}"
        )

    def test_pg_2939_p1_2_concurrent_elevation_for_no_key_update_blocks_w63_mutator_until_commit(self):
        """[P1-2] #2939: Live PG18 READ COMMITTED concurrency witness — a concurrent
        `FOR NO KEY UPDATE` on `spine.cards` setting `implicated_refs` + `elevated`
        blocks `pause_retention_clock()` on `cards FOR SHARE` until commit, then
        raises flat `LookupError` with zero writes (no stale-snapshot W6-3 TOCTOU)."""
        t = "00000000-0000-4000-8000-000000004006"
        op_ids = self._seed_campus(t, "b40-w63-toctou-campus")
        dean_oid = op_ids["dean-mercer"]
        app = self._app_conn(t)
        app_mut = self._app_conn(t)

        retention.establish_retention_policy(
            app,
            tenant_id=t,
            policy_ref="b40-toctou-7d",
            retention_seconds=7 * 86400,
            established_by="shield-officer",
            now=T0,
        )
        rep = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="reporter-toctou@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional report concurrently elevated during pause.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        card_id = rep["card_id"]
        clk_id = str(
            self._q(
                app,
                "SELECT clock_id FROM spine.retention_clocks WHERE tenant_id = %s AND subject_ref = %s",
                t,
                retention.report_subject_ref(rep["report_id"]),
            )[0][0]
        )

        # Conn writer (simulating route_card) locks spine.cards FOR NO KEY UPDATE and elevates
        writer = psycopg.connect(db_util.DSN, autocommit=False)
        self.addCleanup(writer.close)
        with writer.cursor() as wcur:
            wcur.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            wcur.execute(
                "SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id = %s::uuid FOR NO KEY UPDATE",
                (t, card_id),
            )
            wcur.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                (t, rep["report_id"]),
            )
            wcur.execute(
                "UPDATE spine.cards SET implicated_refs = %s "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                ([dean_oid], t, card_id),
            )

        done = threading.Event()
        outcome: list[BaseException | dict] = []

        def _try_pause():
            try:
                outcome.append(
                    retention.pause_retention_clock(
                        app_mut,
                        tenant_id=t,
                        clock_id=clk_id,
                        cause="hold",
                        paused_by="dean-mercer",
                        reason="Fictional racing pause attempt.",
                        now=T0 + timedelta(hours=1),
                    )
                )
            except BaseException as exc:  # noqa: BLE001
                outcome.append(exc)
            finally:
                done.set()

        th = threading.Thread(target=_try_pause, daemon=True)
        th.start()
        self.assertFalse(
            done.wait(timeout=0.25),
            "pause_retention_clock must block on spine.cards FOR SHARE while route_card holds FOR NO KEY UPDATE",
        )
        writer.commit()
        self.assertTrue(done.wait(timeout=5.0))
        th.join(timeout=1.0)
        self.assertEqual(len(outcome), 1)
        self.assertIsInstance(outcome[0], LookupError)
        self.assertEqual(str(outcome[0]), f"no retention clock {clk_id!r} in tenant {t}")
        self.assertEqual(
            self._q(
                app,
                "SELECT COUNT(*) FROM spine.retention_pauses WHERE tenant_id = %s AND clock_id = %s::uuid",
                t,
                clk_id,
            )[0][0],
            0,
        )

    def test_pg_2939_round2_p0_1_two_call_oracle_zero_spoliation_and_p1_1_session_gucs(self):
        """[Round 2 P0-1 & P1-1] Live PG18 witness under `spine_app` + `FORCE RLS`:
        1. Zero-UUID two-call place+self-lift on `person` and `tenant` scopes returns
           100% indistinguishable results (including repeated self-lift) for
           `shielded-reporter@example.edu` vs `no-reports@example.edu`, stages zero
           `dean-mercer`-attributed events on `card_elev`, and installs an idempotent
           protective `worker.retention` card hold so `sweep_retention()` cannot shred
           `card_elev` while shredding `card_innocent`.
        2. `shield-officer`'s holds (`tenant`, `person`, `card`, `report`) remain strictly
           unliftable (`LookupError`) by `dean-mercer` directly AND via W6-3 session GUCs
           with spoofed `lifted_by='shield-officer'`.
        3. `dean-mercer` cannot lift their own pre-elevation `card` or `report` hold once
           `card_elev` is elevated implicating them, nor spoof `shield-officer` under
           implicated W6-3 session GUCs on any of the 4 mutators."""
        t = "00000000-0000-4000-8000-000000004007"
        op_ids = self._seed_campus(t, "b40-r2-w63-campus")
        dean_oid = op_ids["dean-mercer"]
        app = self._app_conn(t)
        app_guc = self._app_conn(t)

        retention.establish_retention_policy(
            app,
            tenant_id=t,
            policy_ref="b40-r2-60s",
            retention_seconds=60,
            established_by="shield-officer",
            now=T0,
        )
        rep_elev = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="shielded-reporter@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional shielded report implicating dean-mercer.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        rep_innocent = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="innocent-student@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional innocent report on ordinary card.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        card_elev = rep_elev["card_id"]
        card_innocent = rep_innocent["card_id"]

        # Pre-elevation: dean-mercer places card and report holds on card_elev BEFORE elevation
        pre_card_hold = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "card", "card_id": card_elev},
            placed_by="dean-mercer",
            reason="Fictional pre-elevation card hold.",
            now=T0 + timedelta(seconds=1),
        )
        pre_rep_hold = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "report", "report_id": rep_elev["report_id"]},
            placed_by="dean-mercer",
            reason="Fictional pre-elevation report hold.",
            now=T0 + timedelta(seconds=2),
        )
        # Lift pre-elevation holds cleanly as shield-officer later; first elevate card_elev!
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
                ([f"urn:uuid:{dean_oid.upper()}"], t, card_elev),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        # (4) dean-mercer CANNOT lift their OWN card or report hold once card_elev is elevated!
        for pre_h in (pre_card_hold["hold_id"], pre_rep_hold["hold_id"]):
            with self.assertRaises(LookupError) as ctx_pre:
                retention.lift_legal_hold(
                    app,
                    tenant_id=t,
                    hold_id=pre_h,
                    lifted_by="dean-mercer",
                    reason="Fictional self-lift of card/report hold after elevation.",
                    now=T0 + timedelta(seconds=5),
                )
            self.assertEqual(str(ctx_pre.exception), f"no legal hold {pre_h!r} in tenant {t}")
        # Clear pre-elevation holds as shield-officer so only our protective hold guards card_elev below
        for pre_h in (pre_card_hold["hold_id"], pre_rep_hold["hold_id"]):
            retention.lift_legal_hold(
                app,
                tenant_id=t,
                hold_id=pre_h,
                lifted_by="shield-officer",
                reason="Fictional cleanup of pre-elevation hold.",
                now=T0 + timedelta(seconds=6),
            )

        # (1) Zero-UUID two-call probe: shielded-reporter vs no-reports vs innocent-student + tenant
        p_shielded = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "person", "person_ref": "shielded-reporter@example.edu"},
            placed_by="dean-mercer",
            reason="Fictional probe 1.",
            now=T0 + timedelta(seconds=10),
        )
        p_none = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "person", "person_ref": "no-reports@example.edu"},
            placed_by="dean-mercer",
            reason="Fictional probe 2.",
            now=T0 + timedelta(seconds=10),
        )
        p_innocent = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "person", "person_ref": "innocent-student@example.edu"},
            placed_by="dean-mercer",
            reason="Fictional probe 3.",
            now=T0 + timedelta(seconds=10),
        )
        p_tenant = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "tenant"},
            placed_by="dean-mercer",
            reason="Fictional probe 4.",
            now=T0 + timedelta(seconds=10),
        )
        self.assertEqual(p_shielded["affected_cards"], [])
        self.assertEqual(p_none["affected_cards"], [])
        self.assertEqual(p_innocent["affected_cards"], [card_innocent])
        self.assertEqual(p_tenant["affected_cards"], [card_innocent])

        # Self-lift all 4 holds -> 100% indistinguishable between shielded-reporter and no-reports!
        l_shielded = retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=p_shielded["hold_id"],
            lifted_by="dean-mercer",
            reason="Fictional self-lift 1.",
            now=T0 + timedelta(seconds=20),
        )
        l_none = retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=p_none["hold_id"],
            lifted_by="dean-mercer",
            reason="Fictional self-lift 2.",
            now=T0 + timedelta(seconds=20),
        )
        l_innocent = retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=p_innocent["hold_id"],
            lifted_by="dean-mercer",
            reason="Fictional self-lift 3.",
            now=T0 + timedelta(seconds=20),
        )
        l_tenant = retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=p_tenant["hold_id"],
            lifted_by="dean-mercer",
            reason="Fictional self-lift 4.",
            now=T0 + timedelta(seconds=20),
        )
        self.assertEqual(l_shielded["affected_cards"], [])
        self.assertEqual(l_none["affected_cards"], [])
        self.assertEqual(l_innocent["affected_cards"], [card_innocent])
        self.assertEqual(l_tenant["affected_cards"], [card_innocent])

        # Second repeated self-lift: identical ValueError("already lifted") for both!
        for hid in (p_shielded["hold_id"], p_none["hold_id"], p_tenant["hold_id"]):
            with self.assertRaisesRegex(ValueError, "already lifted"):
                retention.lift_legal_hold(
                    app,
                    tenant_id=t,
                    hold_id=hid,
                    lifted_by="dean-mercer",
                    reason="Fictional repeated self-lift.",
                    now=T0 + timedelta(seconds=25),
                )

        # Zero dean-mercer-attributed hold_placed/hold_lifted events for broad holds on card_elev
        dean_broad_events = self._q(
            app,
            "SELECT literal, payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND payload->>'hold_id' = ANY(%s)",
            t,
            card_elev,
            [p_shielded["hold_id"], p_tenant["hold_id"]],
        )
        self.assertEqual(dean_broad_events, [])

        # Independent protective worker.retention card holds exist for EACH lifted broad hold
        # covering card_elev (p_shielded AND p_tenant -> 2 distinct deterministic protective holds; #3115)
        prot_rows = self._q(
            app,
            "SELECT hold_id::text, placed_by FROM spine.legal_holds "
            "WHERE tenant_id = %s AND lifted_at IS NULL "
            "AND scope = jsonb_build_object('kind', 'card', 'card_id', %s::text) "
            "ORDER BY hold_id",
            t,
            card_elev,
        )
        expected_prot_ids = {
            retention._protective_hold_id(t, p_shielded["hold_id"], card_elev),
            retention._protective_hold_id(t, p_tenant["hold_id"], card_elev),
        }
        self.assertEqual({r[0] for r in prot_rows}, expected_prot_ids)
        self.assertTrue(all(r[1] == retention.WORKER_ACTOR_REF for r in prot_rows))
        prot_hid = prot_rows[0][0]

        # Run worker.beat past expiry -> card_elev MUST stay intact (zero spoliation!),
        # card_innocent IS shredded, and protective hold event folds cleanly into spine.events!
        beat = worker.beat(app, tenant_id=t, sign=self.sign, now=T0 + timedelta(minutes=10))
        self.assertEqual(beat["errors"], {}, beat)
        self.assertEqual(beat["retention"].get("shredded"), 1)
        elev_text = self._q(
            app,
            "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s::uuid",
            t,
            rep_elev["report_id"],
        )[0][0]
        innocent_text = self._q(
            app,
            "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s::uuid",
            t,
            rep_innocent["report_id"],
        )[0][0]
        self.assertIn("shielded report", elev_text)
        self.assertEqual(innocent_text, "")

        # dean-mercer CANNOT lift the protective card hold
        with self.assertRaises(LookupError) as ctx_prot:
            retention.lift_legal_hold(
                app,
                tenant_id=t,
                hold_id=prot_hid,
                lifted_by="dean-mercer",
                reason="Fictional attempt to lift protective hold.",
                now=T0 + timedelta(minutes=11),
            )
        self.assertEqual(str(ctx_prot.exception), f"no legal hold {prot_hid!r} in tenant {t}")

        # (2) & (3) shield-officer holds + W6-3 session GUCs ([P1-1]):
        #     Shielded-only person hold (visible_cards == []), card hold, and report hold
        #     ALL raise flat LookupError for dean-mercer directly AND under GUC spoofing!
        shield_strict_holds = [
            retention.place_legal_hold(
                app,
                tenant_id=t,
                scope=sc,
                placed_by="shield-officer",
                reason="Fictional shield-officer strict hold for GUC test.",
                now=T0 + timedelta(minutes=12),
            )["hold_id"]
            for sc in (
                {"kind": "person", "person_ref": "shielded-reporter@example.edu"},
                {"kind": "card", "card_id": card_elev},
                {"kind": "report", "report_id": rep_elev["report_id"]},
            )
        ]
        # Direct lift by dean-mercer -> flat LookupError for all 3 strict holds
        for shid in shield_strict_holds:
            with self.assertRaises(LookupError) as ctx_d:
                retention.lift_legal_hold(
                    app,
                    tenant_id=t,
                    hold_id=shid,
                    lifted_by="dean-mercer",
                    reason="Fictional direct lift of shield hold.",
                    now=T0 + timedelta(minutes=13),
                )
            self.assertEqual(str(ctx_d.exception), f"no legal hold {shid!r} in tenant {t}")

        # Set W6-3 session GUCs on app_guc (`app.reader_seat='dean-mercer'`, `app.operator_id=dean_oid`)
        # and spoof `shield-officer` across ALL 4 mutators!
        with app_guc.cursor() as gcur:
            gcur.execute("SELECT set_config('app.reader_seat', 'dean-mercer', false)")
            gcur.execute("SELECT set_config('app.operator_id', %s, false)", (dean_oid,))

        for shid in shield_strict_holds:
            with self.assertRaises(LookupError) as ctx_g:
                retention.lift_legal_hold(
                    app_guc,
                    tenant_id=t,
                    hold_id=shid,
                    lifted_by="shield-officer",
                    reason="Fictional GUC-spoofed lift of shield hold.",
                    now=T0 + timedelta(minutes=14),
                )
            self.assertEqual(str(ctx_g.exception), f"no legal hold {shid!r} in tenant {t}")

        # Broad tenant hold (visible_cards == [card_innocent] + hidden card_elev) under GUC-spoofing:
        # zero oracle (returns [card_innocent] only) AND card_elev remains protected by WORKER_ACTOR_REF card hold!
        shield_tenant_hold = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "tenant"},
            placed_by="shield-officer",
            reason="Fictional shield-officer tenant hold for GUC test.",
            now=T0 + timedelta(minutes=12),
        )["hold_id"]
        guc_tenant_lifted = retention.lift_legal_hold(
            app_guc,
            tenant_id=t,
            hold_id=shield_tenant_hold,
            lifted_by="shield-officer",
            reason="Fictional GUC-spoofed lift of visible+hidden tenant hold.",
            now=T0 + timedelta(minutes=14),
        )
        self.assertEqual(guc_tenant_lifted["affected_cards"], [card_innocent])
        self.assertNotIn(card_elev, guc_tenant_lifted["affected_cards"])
        # Independent protective card hold for shield_tenant_hold is ALSO active on card_elev (#3115)
        active_worker_prot_ids = {
            r[0]
            for r in self._q(
                app,
                "SELECT hold_id::text FROM spine.legal_holds "
                "WHERE tenant_id = %s AND lifted_at IS NULL "
                "AND placed_by = %s "
                "AND scope = jsonb_build_object('kind', 'card', 'card_id', %s::text)",
                t,
                retention.WORKER_ACTOR_REF,
                card_elev,
            )
        }
        self.assertEqual(
            active_worker_prot_ids,
            expected_prot_ids
            | {retention._protective_hold_id(t, shield_tenant_hold, card_elev)},
        )

        with self.assertRaises(LookupError) as ctx_gp:
            retention.place_legal_hold(
                app_guc,
                tenant_id=t,
                scope={"kind": "card", "card_id": card_elev},
                placed_by="shield-officer",
                reason="Fictional GUC-spoofed card hold.",
                now=T0 + timedelta(minutes=14),
            )
        self.assertEqual(str(ctx_gp.exception), f"no card {card_elev!r} in tenant {t}")

        clk_elev = str(
            self._q(
                app,
                "SELECT clock_id FROM spine.retention_clocks WHERE tenant_id = %s AND subject_ref = %s",
                t,
                retention.report_subject_ref(rep_elev["report_id"]),
            )[0][0]
        )
        with self.assertRaises(LookupError) as ctx_gc:
            retention.pause_retention_clock(
                app_guc,
                tenant_id=t,
                clock_id=clk_elev,
                cause="hold",
                paused_by="shield-officer",
                reason="Fictional GUC-spoofed pause.",
                now=T0 + timedelta(minutes=14),
            )
        self.assertEqual(str(ctx_gc.exception), f"no retention clock {clk_elev!r} in tenant {t}")

        with self.assertRaises(LookupError) as ctx_gr:
            retention.resume_retention_clock(
                app_guc,
                tenant_id=t,
                clock_id=clk_elev,
                resumed_by="shield-officer",
                reason="Fictional GUC-spoofed resume.",
                now=T0 + timedelta(minutes=14),
            )
        self.assertEqual(str(ctx_gr.exception), f"no retention clock {clk_elev!r} in tenant {t}")

    def test_pg_2939_round3_p0_1_all_four_quadrants_zero_surveillance_oracle_and_zero_spoliation(self):
        """[Round 3 P0-1] Live PG18 witness across all 4 quadrants:
        1. Historical already-lifted shield-officer `tenant` hold (visible_cards non-empty)
           -> ValueError('already lifted') BOTH before AND after an elevated report
           implicating dean-mercer is filed (zero real-time surveillance oracle).
        2. Historical already-lifted shield-officer `person` holds for student-a (files
           elevated report) vs student-b (ordinary only), both with visible cards ->
           BOTH return ValueError('already lifted') (zero reporter unmasking).
        3. Backdated probe on active shield-officer `tenant` hold (visible_cards non-empty)
           -> ValueError('cannot precede placed_at') BOTH before AND after elevation.
        4. Live lift by dean-mercer on active shield-officer broad hold covering both
           visible & hidden cards -> returns visible_cards only, installs protective
           WORKER_ACTOR_REF card hold on card_elev, and sweep_retention() CANNOT shred
           card_elev (zero spoliation); while private shielded-only person hold,
           card/report/malformed holds, protective card hold, and GUC-spoofed lifts on
           shielded-only/card holds ALL raise flat LookupError."""
        t = "00000000-0000-4000-8000-000000004008"
        op_ids = self._seed_campus(t, "b40-r3-quadrants-campus")
        dean_oid = op_ids["dean-mercer"]
        app = self._app_conn(t)
        app_guc = self._app_conn(t)

        retention.establish_retention_policy(
            app,
            tenant_id=t,
            policy_ref="b40-r3-60s",
            retention_seconds=60,
            established_by="shield-officer",
            now=T0,
        )

        # Ordinary visible cards for student-a and student-b
        rep_a_vis = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="student-a@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional ordinary report by student A.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        rep_b_vis = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="student-b@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional ordinary report by student B.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )

        # Historical shield-officer tenant hold + person holds for student-a & student-b, all lifted
        h_tenant_hist = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "tenant"},
            placed_by="shield-officer",
            reason="Fictional historical tenant hold.",
            now=T0 + timedelta(seconds=5),
        )["hold_id"]
        retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=h_tenant_hist,
            lifted_by="shield-officer",
            reason="Fictional historical tenant lift.",
            now=T0 + timedelta(seconds=6),
        )
        h_a_hist = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "person", "person_ref": "student-a@example.edu"},
            placed_by="shield-officer",
            reason="Fictional historical person A hold.",
            now=T0 + timedelta(seconds=7),
        )["hold_id"]
        retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=h_a_hist,
            lifted_by="shield-officer",
            reason="Fictional historical person A lift.",
            now=T0 + timedelta(seconds=8),
        )
        h_b_hist = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "person", "person_ref": "student-b@example.edu"},
            placed_by="shield-officer",
            reason="Fictional historical person B hold.",
            now=T0 + timedelta(seconds=9),
        )["hold_id"]
        retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=h_b_hist,
            lifted_by="shield-officer",
            reason="Fictional historical person B lift.",
            now=T0 + timedelta(seconds=10),
        )

        # Active shield-officer tenant hold (will be probed backdated BEFORE & AFTER elevation, then live-lifted)
        h_tenant_active = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "tenant"},
            placed_by="shield-officer",
            reason="Fictional active shield tenant hold.",
            now=T0 + timedelta(seconds=15),
        )["hold_id"]

        # Baseline BEFORE any elevated report exists
        for hid in (h_tenant_hist, h_a_hist, h_b_hist):
            with self.assertRaisesRegex(ValueError, "already lifted"):
                retention.lift_legal_hold(
                    app,
                    tenant_id=t,
                    hold_id=hid,
                    lifted_by="dean-mercer",
                    reason="Fictional pre-elevation probe.",
                    now=T0 + timedelta(seconds=20),
                )
        with self.assertRaisesRegex(ValueError, "cannot precede placed_at"):
            retention.lift_legal_hold(
                app,
                tenant_id=t,
                hold_id=h_tenant_active,
                lifted_by="dean-mercer",
                reason="Fictional pre-elevation backdated probe.",
                now=T0 + timedelta(seconds=10),
            )

        # Now student-a files an elevated report implicating dean-mercer, AND shielded-only@example.edu
        # files a shielded-only elevated report (no ordinary card)!
        rep_a_elev = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="student-a@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional elevated report by student A implicating dean-mercer.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0 + timedelta(seconds=25),
        )
        rep_only_elev = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="shielded-only@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional shielded-only elevated report implicating dean-mercer.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0 + timedelta(seconds=26),
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            for rep_e in (rep_a_elev, rep_only_elev):
                cur.execute(
                    "UPDATE spine.reports SET shield_level = 'elevated' "
                    "WHERE tenant_id = %s AND report_id = %s::uuid",
                    (t, rep_e["report_id"]),
                )
                cur.execute(
                    "UPDATE spine.cards SET implicated_refs = %s "
                    "WHERE tenant_id = %s AND card_id = %s::uuid",
                    ([f"urn:uuid:{dean_oid.upper()}"], t, rep_e["card_id"]),
                )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        # Quadrant 1 & 2: AFTER elevation, historical already-lifted tenant & person A/B holds
        # STILL return identical ValueError("already lifted") (ZERO flip to LookupError!)
        for hid in (h_tenant_hist, h_a_hist, h_b_hist):
            with self.assertRaisesRegex(ValueError, "already lifted"):
                retention.lift_legal_hold(
                    app,
                    tenant_id=t,
                    hold_id=hid,
                    lifted_by="dean-mercer",
                    reason="Fictional post-elevation historical probe.",
                    now=T0 + timedelta(seconds=30),
                )

        # Quadrant 3: AFTER elevation, backdated probe on active shield tenant hold
        # STILL returns identical ValueError("cannot precede placed_at")!
        with self.assertRaisesRegex(ValueError, "cannot precede placed_at"):
            retention.lift_legal_hold(
                app,
                tenant_id=t,
                hold_id=h_tenant_active,
                lifted_by="dean-mercer",
                reason="Fictional post-elevation backdated probe.",
                now=T0 + timedelta(seconds=10),
            )

        # Quadrant 4a: Live lift by dean-mercer on active shield-officer tenant hold
        # returns ONLY visible_cards, installs protective WORKER_ACTOR_REF card holds on
        # BOTH elevated cards, and sweep_retention() past expiry CANNOT shred either elevated card!
        lifted_active = retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=h_tenant_active,
            lifted_by="dean-mercer",
            reason="Fictional live lift of active shield tenant hold.",
            now=T0 + timedelta(seconds=35),
        )
        self.assertEqual(
            set(lifted_active["affected_cards"]),
            {rep_a_vis["card_id"], rep_b_vis["card_id"]},
        )
        self.assertNotIn(rep_a_elev["card_id"], lifted_active["affected_cards"])
        self.assertNotIn(rep_only_elev["card_id"], lifted_active["affected_cards"])

        # Zero dean-mercer hold_lifted staged on either elevated card
        dean_lift_on_elev = self._q(
            app,
            "SELECT COUNT(*) FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'retention.hold_lifted' "
            "AND card_id = ANY(%s::uuid[])",
            t,
            [rep_a_elev["card_id"], rep_only_elev["card_id"]],
        )[0][0]
        self.assertEqual(dean_lift_on_elev, 0)

        # Protective WORKER_ACTOR_REF card holds protect both elevated cards against sweep_retention()!
        beat = worker.beat(app, tenant_id=t, sign=self.sign, now=T0 + timedelta(minutes=10))
        self.assertEqual(beat["errors"], {}, beat)
        self.assertEqual(beat["retention"].get("shredded"), 2)  # ONLY the 2 ordinary cards!
        for rep_e in (rep_a_elev, rep_only_elev):
            txt = self._q(
                app,
                "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s::uuid",
                t,
                rep_e["report_id"],
            )[0][0]
            self.assertIn("elevated report", txt)
        for rep_v in (rep_a_vis, rep_b_vis):
            txt = self._q(
                app,
                "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s::uuid",
                t,
                rep_v["report_id"],
            )[0][0]
            self.assertEqual(txt, "")

        # Quadrant 4b: Private shielded-only person hold (visible_cards == []), card/report/malformed
        # holds, protective WORKER_ACTOR_REF card hold, and GUC-spoofed lift on shielded-only/card
        # holds ALL raise flat LookupError!
        h_priv_person = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "person", "person_ref": "shielded-only@example.edu"},
            placed_by="shield-officer",
            reason="Fictional private shielded-only person hold.",
            now=T0 + timedelta(minutes=11),
        )["hold_id"]
        h_card_elev = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "card", "card_id": rep_only_elev["card_id"]},
            placed_by="shield-officer",
            reason="Fictional shield card hold.",
            now=T0 + timedelta(minutes=11),
        )["hold_id"]
        h_rep_elev = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "report", "report_id": rep_only_elev["report_id"]},
            placed_by="shield-officer",
            reason="Fictional shield report hold.",
            now=T0 + timedelta(minutes=11),
        )["hold_id"]
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            cur.execute(
                "INSERT INTO spine.legal_holds (tenant_id, scope, placed_by, placed_at) "
                "VALUES (%s, %s, 'shield-officer', %s) RETURNING hold_id",
                (t, json.dumps({"kind": "malformed_quadrant_scope"}), T0 + timedelta(minutes=11)),
            )
            h_malformed = str(cur.fetchone()[0])
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        h_prot = str(
            self._q(
                app,
                "SELECT hold_id::text FROM spine.legal_holds "
                "WHERE tenant_id = %s AND lifted_at IS NULL AND placed_by = %s "
                "AND scope = jsonb_build_object('kind', 'card', 'card_id', %s::text)",
                t,
                retention.WORKER_ACTOR_REF,
                rep_only_elev["card_id"],
            )[0][0]
        )

        with app_guc.cursor() as gcur:
            gcur.execute("SELECT set_config('app.reader_seat', 'dean-mercer', false)")
            gcur.execute("SELECT set_config('app.operator_id', %s, false)", (dean_oid,))

        for strict_hid in (h_priv_person, h_card_elev, h_rep_elev, h_malformed, h_prot):
            with self.assertRaises(LookupError) as ctx_direct:
                retention.lift_legal_hold(
                    app,
                    tenant_id=t,
                    hold_id=strict_hid,
                    lifted_by="dean-mercer",
                    reason="Fictional direct strict lift.",
                    now=T0 + timedelta(minutes=12),
                )
            self.assertEqual(str(ctx_direct.exception), f"no legal hold {strict_hid!r} in tenant {t}")

            with self.assertRaises(LookupError) as ctx_guc:
                retention.lift_legal_hold(
                    app_guc,
                    tenant_id=t,
                    hold_id=strict_hid,
                    lifted_by="shield-officer",
                    reason="Fictional GUC-spoofed strict lift.",
                    now=T0 + timedelta(minutes=12),
                )
            self.assertEqual(str(ctx_guc.exception), f"no legal hold {strict_hid!r} in tenant {t}")

    def test_pg_2937_pause_event_auth_quarantine_and_worker_pause_protection(self):
        """[P1] #2937: Live PG18 witness for sealed/unfolded auth, quarantine rejection,
        and worker-pause preservation in `resume_retention_clock()`."""
        t = "00000000-0000-4000-8000-000000004002"
        self._seed_campus(t, "b40-2937-campus")
        app = self._app_conn(t)

        retention.establish_retention_policy(
            app,
            tenant_id=t,
            policy_ref="b40-2937-60s",
            retention_seconds=60,
            established_by="shield-officer",
            now=T0,
        )
        r1 = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="member-2937-a@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional report under legal hold + worker pause.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        clk1 = str(
            self._q(
                app,
                "SELECT clock_id FROM spine.retention_clocks WHERE tenant_id = %s AND subject_ref = %s",
                t,
                retention.report_subject_ref(r1["report_id"]),
            )[0][0]
        )
        # Place legal hold and run worker.beat so worker creates & folds an authentic worker pause
        retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "card", "card_id": r1["card_id"]},
            placed_by="shield-officer",
            reason="Fictional active hold for worker pause test.",
            now=T0 + timedelta(seconds=10),
        )
        due_t = T0 + timedelta(minutes=5)
        beat = worker.beat(app, tenant_id=t, sign=self.sign, now=due_t)
        self.assertEqual(beat["retention"].get("held"), 1)
        worker_pid = str(
            self._q(
                app,
                "SELECT pause_id FROM spine.retention_pauses "
                "WHERE tenant_id = %s AND clock_id = %s::uuid AND resumed_at IS NULL",
                t,
                clk1,
            )[0][0]
        )
        # Verify the worker pause event is folded in spine.events and authenticated as worker
        with app.cursor() as cur:
            self.assertEqual(
                retention._pause_event_info(cur, t, r1["card_id"], worker_pid),
                (True, True),
            )

        # Explicit resume of worker pause MUST fail with ValueError
        with self.assertRaisesRegex(ValueError, "worker"):
            retention.resume_retention_clock(
                app,
                tenant_id=t,
                clock_id=clk1,
                pause_id=worker_pid,
                resumed_by="shield-officer",
                reason="Fictional attempt to clobber worker pause.",
                now=due_t + timedelta(minutes=1),
            )

        # Add a manual pause alongside the worker pause, then resume with pause_id=None
        manual = retention.pause_retention_clock(
            app,
            tenant_id=t,
            clock_id=clk1,
            cause="discovery",
            paused_by="shield-officer",
            reason="Fictional concurrent manual pause.",
            now=due_t + timedelta(minutes=2),
        )
        manual_pid = manual["pause_id"]
        res = retention.resume_retention_clock(
            app,
            tenant_id=t,
            clock_id=clk1,
            pause_id=None,
            resumed_by="shield-officer",
            reason="Fictional manual-only release.",
            now=due_t + timedelta(minutes=4),
        )
        self.assertEqual(res["resumed_pause_ids"], [manual_pid])
        self.assertEqual(res["state"], "paused")
        # Worker pause is STILL open in DB!
        worker_resumed_at = self._q(
            app,
            "SELECT resumed_at FROM spine.retention_pauses "
            "WHERE tenant_id = %s AND pause_id = %s::uuid",
            t,
            worker_pid,
        )[0][0]
        self.assertIsNone(worker_resumed_at)

        # Now test folded/quarantined & spoofed-actor staging rows on a second report:
        # neither may EVER authenticate as a worker pause or allow auto-shred!
        r2 = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="member-2937-b@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional report with spoofed/quarantined pause staging.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        clk2 = str(
            self._q(
                app,
                "SELECT clock_id FROM spine.retention_clocks WHERE tenant_id = %s AND subject_ref = %s",
                t,
                retention.report_subject_ref(r2["report_id"]),
            )[0][0]
        )
        # Insert open pause directly + a folded-without-events (quarantined) staging row claiming worker
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            cur.execute(
                "INSERT INTO spine.retention_pauses (tenant_id, clock_id, cause, paused_at) "
                "VALUES (%s, %s::uuid, 'hold', %s) RETURNING pause_id",
                (t, clk2, T0 + timedelta(seconds=30)),
            )
            quarantined_pid = str(cur.fetchone()[0])
            cur.execute(
                "UPDATE spine.retention_clocks SET state = 'paused' "
                "WHERE tenant_id = %s AND clock_id = %s::uuid",
                (t, clk2),
            )
            spoof_payload = {
                "clock_id": clk2,
                "pause_id": quarantined_pid,
                "managed_by": retention.WORKER_ACTOR_REF,
                "_actor": {"type": "system_job", "ref": retention.WORKER_ACTOR_REF},
            }
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload, created_at) "
                "VALUES (%s, %s::uuid, 'retention.clock_paused', %s, clock_timestamp()) "
                "RETURNING staging_id",
                (t, r2["card_id"], json.dumps(spoof_payload)),
            )
            sid = cur.fetchone()[0]
            # Simulate quarantine fold flip (folded=true with NO spine.events row!)
            cur.execute(
                "UPDATE spine.event_staging SET folded = true WHERE staging_id = %s",
                (sid,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        with app.cursor() as cur:
            self.assertEqual(
                retention._pause_event_info(cur, t, r2["card_id"], quarantined_pid),
                (False, False),
            )
        sweep = retention.sweep_retention(app, tenant_id=t, now=due_t + timedelta(minutes=10))
        self.assertEqual(sweep.get("shredded", 0), 0)
        # r2 content MUST remain unshredded!
        r2_text = self._q(
            app,
            "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s::uuid",
            t,
            r2["report_id"],
        )[0][0]
        self.assertIn("spoofed/quarantined", r2_text)

    def test_pg_2938_backfill_boundary_isolated_and_phase2_shreds_live_pg(self):
        """[P1] #2938: Poisoned backfill report isolated with zero PII; healthy reports
        backfill and Phase 2 shreds due slice on the SAME sweep."""
        t = "00000000-0000-4000-8000-000000004003"
        self._seed_campus(t, "b40-2938-campus")
        app = self._app_conn(t)

        # Insert 3 pre-policy reports (no policy yet -> no clocks attached)
        r_good_1 = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="member-2938-1@example.edu",
            verification_tier="authenticated_member",
            content_text="Healthy pre-policy report 1.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        r_poison = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="member-2938-poison@example.edu",
            verification_tier="authenticated_member",
            content_text="Boundary-timestamp pre-policy report.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0 + timedelta(seconds=1),
        )
        r_good_2 = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="member-2938-2@example.edu",
            verification_tier="authenticated_member",
            content_text="Healthy pre-policy report 2.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0 + timedelta(seconds=2),
        )

        # Establish 10-year policy (MAX_RETENTION_SECONDS) and also attach a due clock
        # on a 4th report (by inserting under a short 60s policy first, then superseding to 10y)
        retention.establish_retention_policy(
            app,
            tenant_id=t,
            policy_ref="b40-2938-60s",
            retention_seconds=60,
            established_by="shield-officer",
            now=T0 + timedelta(seconds=10),
        )
        r_due = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="member-2938-due@example.edu",
            verification_tier="authenticated_member",
            content_text="Already-clocked due report for Phase 2.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0 + timedelta(seconds=15),
        )
        retention.establish_retention_policy(
            app,
            tenant_id=t,
            policy_ref="b40-2938-10y",
            retention_seconds=retention.MAX_RETENTION_SECONDS,
            established_by="shield-officer",
            now=T0 + timedelta(seconds=20),
        )

        # Inject boundary clock_start=9995-01-01Z ONLY for r_poison (triggers real overflow in _add_timedelta_checked)
        real_start = retention._backfill_clock_start
        poison_iso = (T0 + timedelta(seconds=1)).isoformat()

        def boundary_for_poison(received_at, provenance_time):
            if provenance_time == poison_iso:
                return datetime(9995, 1, 1, tzinfo=timezone.utc)
            return real_start(received_at, provenance_time)

        with mock.patch(
            "packages.spine.retention._backfill_clock_start",
            side_effect=boundary_for_poison,
        ):
            with self.assertRaises(retention.RetentionSweepPartial) as cm:
                retention.sweep_retention(app, tenant_id=t, now=T0 + timedelta(minutes=10))
        res = cm.exception.report

        self.assertEqual(res.get("attached"), 2)
        self.assertEqual(res.get("failed_backfills"), 1)
        self.assertEqual(
            res.get("backfill_errors"),
            [{"report_id": r_poison["report_id"], "error_type": "ValueError"}],
        )
        self.assertNotIn("member-2938-poison", json.dumps(res))
        self.assertEqual(res.get("shredded"), 1)

        # Verify DB state: r_good_1 and r_good_2 got clocks; r_poison did not; r_due was shredded!
        clocked = {
            r[0]
            for r in self._q(
                app,
                "SELECT subject_ref FROM spine.retention_clocks WHERE tenant_id = %s",
                t,
            )
        }
        self.assertIn(retention.report_subject_ref(r_good_1["report_id"]), clocked)
        self.assertIn(retention.report_subject_ref(r_good_2["report_id"]), clocked)
        self.assertNotIn(retention.report_subject_ref(r_poison["report_id"]), clocked)
        due_text = self._q(
            app,
            "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s::uuid",
            t,
            r_due["report_id"],
        )[0][0]
        self.assertEqual(due_text, "")

    def test_pg_2940_causality_and_excl_lock_on_lift_legal_hold_live_pg(self):
        """[P1] #2940: Older lifting tx still stamps created_at > hold_placed via clock_timestamp(),
        folds in causal order (hold_placed seq < hold_lifted seq), and serializes on EXCL lock."""
        t = "00000000-0000-4000-8000-000000004004"
        self._seed_campus(t, "b40-2940-campus")
        app_a = self._app_conn(t, autocommit=True)
        app_b = self._app_conn(t, autocommit=False)

        r1 = intake_report(
            app_a,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="member-2940@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional causality witness report.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )

        # 1. Start app_b's transaction FIRST so app_b's now() is EARLIER than app_a's!
        with app_b.cursor() as cur_b:
            cur_b.execute("SELECT now()")
            b_tx_start = cur_b.fetchone()[0]
        time.sleep(0.05)

        # 2. app_a places hold and commits (now() and clock_timestamp() > b_tx_start)
        placed = retention.place_legal_hold(
            app_a,
            tenant_id=t,
            scope={"kind": "card", "card_id": r1["card_id"]},
            placed_by="shield-officer",
            reason="Fictional hold for causality test.",
            now=T0 + timedelta(seconds=10),
        )
        time.sleep(0.05)

        # 3. app_b (still in its earlier transaction!) lifts the hold and commits
        retention.lift_legal_hold(
            app_b,
            tenant_id=t,
            hold_id=placed["hold_id"],
            lifted_by="shield-officer",
            reason="Fictional lift from earlier-started tx.",
            now=T0 + timedelta(seconds=20),
        )
        app_b.commit()

        # Verify staging timestamps strictly follow causal order (NOT b_tx_start!)
        staged = self._q(
            app_a,
            "SELECT literal, created_at FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND literal IN ('retention.hold_placed', 'retention.hold_lifted') "
            "ORDER BY created_at, staging_seq",
            t,
            r1["card_id"],
        )
        self.assertEqual([s[0] for s in staged], ["retention.hold_placed", "retention.hold_lifted"])
        self.assertGreater(staged[1][1], staged[0][1])
        self.assertGreater(staged[1][1], b_tx_start)

        # Fold via worker.beat and verify sealed proof-chain seq order!
        beat = worker.beat(app_a, tenant_id=t, sign=self.sign, now=T0 + timedelta(minutes=1))
        self.assertEqual(beat["errors"], {}, beat)
        sealed = self._q(
            app_a,
            "SELECT literal, seq FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND literal IN ('retention.hold_placed', 'retention.hold_lifted') "
            "ORDER BY seq",
            t,
            r1["card_id"],
        )
        self.assertEqual([s[0] for s in sealed], ["retention.hold_placed", "retention.hold_lifted"])
        self.assertLess(sealed[0][1], sealed[1][1])

        # 4. Verify live EXCL advisory lock contention in lift_legal_hold()
        placed2 = retention.place_legal_hold(
            app_a,
            tenant_id=t,
            scope={"kind": "card", "card_id": r1["card_id"]},
            placed_by="shield-officer",
            reason="Fictional hold 2 for lock serialization test.",
            now=T0 + timedelta(minutes=2),
        )
        conn_holder = self._app_conn(t, autocommit=False)
        conn_lifter = self._app_conn(t, autocommit=True)
        with conn_holder.cursor() as cur_h:
            cur_h.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                (retention._legal_hold_lock_key(t),),
            )
        finished = threading.Event()
        err_box: list[BaseException] = []

        def _do_lift():
            try:
                retention.lift_legal_hold(
                    conn_lifter,
                    tenant_id=t,
                    hold_id=placed2["hold_id"],
                    lifted_by="shield-officer",
                    reason="Fictional blocked lift.",
                    now=T0 + timedelta(minutes=3),
                )
            except BaseException as exc:  # noqa: BLE001
                err_box.append(exc)
            finally:
                finished.set()

        th = threading.Thread(target=_do_lift, daemon=True)
        th.start()
        self.assertFalse(
            finished.wait(timeout=0.2),
            "lift_legal_hold must block while retention:legal_hold EXCL lock is held",
        )
        conn_holder.commit()
        self.assertTrue(finished.wait(timeout=5.0))
        th.join(timeout=1.0)
        self.assertEqual(err_box, [])

    def test_pg_2941_malformed_scope_lift_and_input_validation_live_pg(self):
        """[P2] #2941: Malformed-scope hold falls back to tenant scope on lift, staging
        `retention.hold_lifted` on all report cards and folding cleanly."""
        t = "00000000-0000-4000-8000-000000004005"
        self._seed_campus(t, "b40-2941-campus")
        app = self._app_conn(t)

        r1 = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="member-2941-1@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional report 1 under malformed-scope hold.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        r2 = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="member-2941-2@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional report 2 under malformed-scope hold.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            cur.execute(
                "INSERT INTO spine.legal_holds (tenant_id, scope, placed_by, placed_at) "
                "VALUES (%s, %s, 'shield-officer', %s) RETURNING hold_id",
                (t, json.dumps({"kind": "legacy_corrupt_scope"}), T0),
            )
            bad_hid = str(cur.fetchone()[0])
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        lifted = retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=bad_hid,
            lifted_by="shield-officer",
            reason="Fictional lift of malformed-scope hold.",
            now=T0 + timedelta(hours=1),
        )
        self.assertEqual(set(lifted["affected_cards"]), {r1["card_id"], r2["card_id"]})
        staged_cards = {
            str(r[0])
            for r in self._q(
                app,
                "SELECT card_id FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'retention.hold_lifted' "
                "AND payload->>'hold_id' = %s",
                t,
                bad_hid,
            )
        }
        self.assertEqual(staged_cards, {r1["card_id"], r2["card_id"]})

        # Also verify ValueError (never TypeError) for None started_at & unhashable data_class/cause
        with self.assertRaises(ValueError):
            retention.attach_report_clock(
                app, tenant_id=t, report_id=r1["report_id"], started_at=None  # type: ignore[arg-type]
            )
        with self.assertRaises(ValueError):
            retention.active_retention_policy(app, tenant_id=t, data_class=[])  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            retention.pause_retention_clock(
                app,
                tenant_id=t,
                clock_id="00000000-0000-4000-8000-0000000000e1",
                cause=[],  # type: ignore[arg-type]
                paused_by="shield-officer",
                reason="Fictional unhashable cause.",
                now=T0,
            )

    def test_pg_3115_p0_independent_protective_hold_no_spoliation_no_lockout(self):
        """[P0] #3115 Live PG18 witness:
        1a. When shield-officer holds an unrelated active Matter #1 kind='card' hold
            H_card_1 on shielded card_elev AND a Matter #2 broad hold H_broad covering
            card_elev + card_ordinary, an implicated caller (dean-mercer) lifting H_broad
            MUST STILL install an independent WORKER_ACTOR_REF protective card hold H_prot
            keyed on (tenant, H_broad, card_elev) — so when Matter #1 closes and
            shield-officer lifts H_card_1, sweep_retention() CANNOT shred card_elev!
        1b. When dean-mercer lifts H_broad with a far-future `now` (2050-01-01Z),
            H_prot MUST preserve H_broad's original `placed_at` (never 2050-01-01Z) and
            `two_person_review` (never NULL), card_elev's retention clock/pauses are NOT
            poisoned by 2050-01-01Z, and shield-officer can lift H_prot at real time!"""
        t = "00000000-0000-4000-8000-000000004009"
        op_ids = self._seed_campus(t, "b40-3115-campus")
        dean_oid = op_ids["dean-mercer"]
        app = self._app_conn(t)

        retention.establish_retention_policy(
            app,
            tenant_id=t,
            policy_ref="b40-3115-60s",
            retention_seconds=60,
            established_by="shield-officer",
            now=T0,
        )
        rep_elev = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="shielded-3115@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional elevated report protected by Matter 1 and Matter 2 holds.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        rep_ord = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="ordinary-3115@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional ordinary report on visible card.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        card_elev = rep_elev["card_id"]
        card_ord = rep_ord["card_id"]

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
                ([f"urn:uuid:{dean_oid.upper()}"], t, card_elev),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        # Matter #1: shield-officer places an independent kind='card' hold on card_elev
        h_card_1 = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "card", "card_id": card_elev},
            placed_by="shield-officer",
            reason="Fictional Matter 1 card hold on shielded card.",
            now=T0 + timedelta(seconds=5),
        )["hold_id"]

        # Matter #2: shield-officer places a broad tenant hold with two_person_review
        h_broad_placed_at = T0 + timedelta(seconds=10)
        h_broad_tpr = {"reviewer": "counsel-reed@example.edu", "matter": "M2-3115", "approved": True}
        h_broad = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "tenant"},
            placed_by="shield-officer",
            reason="Fictional Matter 2 broad tenant hold.",
            two_person_review=h_broad_tpr,
            now=h_broad_placed_at,
        )["hold_id"]

        # Matter #3: shield-officer also places a second broad person hold on shielded reporter
        h_broad_person_placed_at = T0 + timedelta(seconds=12)
        h_broad_person_tpr = {"reviewer": "counsel-cho@example.edu", "matter": "M3-3115"}
        h_broad_person = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "person", "person_ref": "shielded-3115@example.edu"},
            placed_by="shield-officer",
            reason="Fictional Matter 3 broad person hold.",
            two_person_review=h_broad_person_tpr,
            now=h_broad_person_placed_at,
        )["hold_id"]

        # Attack: implicated dean-mercer lifts H_broad (Matter #2) with future now=2050-01-01Z
        future_attack_now = datetime(2050, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
        lifted_broad = retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=h_broad,
            lifted_by="dean-mercer",
            reason="Fictional future-dated lift of Matter 2 tenant hold.",
            now=future_attack_now,
        )
        self.assertEqual(lifted_broad["affected_cards"], [card_ord])

        # Independent protective hold H_prot MUST exist on card_elev despite active H_card_1!
        expected_h_prot = retention._protective_hold_id(t, h_broad, card_elev)
        prot_row = self._q(
            app,
            "SELECT hold_id::text, placed_by, placed_at, two_person_review, lifted_at "
            "FROM spine.legal_holds "
            "WHERE tenant_id = %s AND hold_id = %s::uuid",
            t,
            expected_h_prot,
        )
        self.assertEqual(len(prot_row), 1, "H_prot must be installed even when H_card_1 is active")
        p_hid, p_placer, p_placed_at, p_tpr, p_lifted_at = prot_row[0]
        self.assertEqual(p_hid, expected_h_prot)
        self.assertEqual(p_placer, retention.WORKER_ACTOR_REF)
        self.assertEqual(p_placed_at, h_broad_placed_at)
        self.assertEqual(p_tpr, h_broad_tpr)
        self.assertIsNone(p_lifted_at)

        # Matter #1 concludes: shield-officer lifts H_card_1 AND Matter #3 H_broad_person at real time
        retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=h_card_1,
            lifted_by="shield-officer",
            reason="Fictional Matter 1 closure.",
            now=T0 + timedelta(seconds=20),
        )
        retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=h_broad_person,
            lifted_by="shield-officer",
            reason="Fictional Matter 3 closure.",
            now=T0 + timedelta(seconds=21),
        )

        # Run worker.beat at real time T0 + 10m (past 60s expiry):
        # card_ord IS shredded, card_elev MUST stay intact under H_prot (ZERO spoliation!)
        sweep_t1 = T0 + timedelta(minutes=10)
        beat1 = worker.beat(app, tenant_id=t, sign=self.sign, now=sweep_t1)
        self.assertEqual(beat1["errors"], {}, beat1)
        self.assertEqual(beat1["retention"].get("shredded"), 1)
        elev_text = self._q(
            app,
            "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s::uuid",
            t,
            rep_elev["report_id"],
        )[0][0]
        ord_text = self._q(
            app,
            "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s::uuid",
            t,
            rep_ord["report_id"],
        )[0][0]
        self.assertIn("Matter 1 and Matter 2 holds", elev_text)
        self.assertEqual(ord_text, "")

        # Verify card_elev's retention pause was stamped at real sweep time (NOT poisoned by 2050-01-01Z!)
        pauses = self._q(
            app,
            "SELECT p.paused_at, p.resumed_at "
            "FROM spine.retention_pauses p "
            "JOIN spine.retention_clocks c "
            "  ON c.tenant_id = p.tenant_id AND c.clock_id = p.clock_id "
            "WHERE p.tenant_id = %s AND c.subject_ref = %s",
            t,
            retention.report_subject_ref(rep_elev["report_id"]),
        )
        self.assertEqual(len(pauses), 1)
        self.assertEqual(pauses[0][0], sweep_t1)
        self.assertIsNone(pauses[0][1])

        # dean-mercer still gets flat LookupError on H_prot
        with self.assertRaises(LookupError) as ctx_dean:
            retention.lift_legal_hold(
                app,
                tenant_id=t,
                hold_id=expected_h_prot,
                lifted_by="dean-mercer",
                reason="Fictional dean-mercer attempt on H_prot.",
                now=T0 + timedelta(minutes=11),
            )
        self.assertEqual(str(ctx_dean.exception), f"no legal hold {expected_h_prot!r} in tenant {t}")

        # Part 1b: Matter #2 concludes at real time (2026, well before 2050!) ->
        # shield-officer lifts H_prot cleanly with ZERO lockout!
        lifted_prot = retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=expected_h_prot,
            lifted_by="shield-officer",
            reason="Fictional Matter 2 closure at real time.",
            now=T0 + timedelta(minutes=11),
        )
        self.assertEqual(lifted_prot["hold_id"], expected_h_prot)
        self.assertEqual(lifted_prot["affected_cards"], [card_elev])

        # Once Matter #2's H_prot is legitimately lifted, worker.beat resumes the
        # non-poisoned worker pause and shreds card_elev past its effective expiry!
        beat2 = worker.beat(app, tenant_id=t, sign=self.sign, now=T0 + timedelta(minutes=25))
        self.assertEqual(beat2["errors"], {}, beat2)
        self.assertEqual(beat2["retention"].get("shredded"), 1)
        elev_text_after = self._q(
            app,
            "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s::uuid",
            t,
            rep_elev["report_id"],
        )[0][0]
        self.assertEqual(elev_text_after, "")


if __name__ == "__main__":
    unittest.main()
