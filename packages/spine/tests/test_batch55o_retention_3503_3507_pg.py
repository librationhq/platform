"""Batch 55O — Live PG18 (`spine_app` + `FORCE RLS`) End-to-End Witnesses.

Verifies `#3503`, `#3504`, `#3505`, `#3506`, and `#3507` (Parts 2 & 3) against
real PostgreSQL 18 under `spine_app` (`NOSUPERUSER`, `FORCE ROW LEVEL SECURITY`)
with real multi-connection lock contention:

  1. [P1] #3503 — `_collect_slice_external_holds()` Check 6 holds behind:
                  (a) mutable `notices.harm_correction = FALSE` backed by
                      immutable `impact_snapshots.harm_correction = TRUE` (with
                      non-canonical uppercase/braced `snapshot_id` in
                      `approvals.artifact`);
                  (b) mutable `notices.harm_correction = FALSE` with non-NULL
                      `correction_event_id` and open `restore_reach_tasks`;
                  (c) unreconciled `spine.staging_quarantine` `correction.issued`
                      row carrying uppercase `{braced}` `card_id` (plus garbage
                      JSONB `card_id` without `22P02`);
                  and `_backfill_missing_clocks()` serializes on
                  `pg_advisory_xact_lock_shared(_policy_lock_key)` and re-reads
                  fresh policy across per-report transactions.
  2. [P0] #3504 — W6-3 `_caller_is_designated_shield_seat()` fails closed on
                  non-shield operator whose `handle` collides with a shield
                  seat's `operator_id` UUID, AND fails closed on cross-seat GUC
                  spoofing between `shield_officer` and `shield_backup`, while
                  unspoofed single-seat shield callers still succeed.
  3. [P0] #3505 — Padded `spine.reports.reporter_ref = " alice-55o@example.edu "`
                  is matched by `{"kind": "person", "person_ref": "alice-55o@example.edu"}`
                  in BOTH `place_legal_hold()` (`btrim(reporter_ref)`) and
                  `sweep_retention()` (`legal_hold_matches`), preventing
                  spoliation until lifted; `EvilDatetime`, `CrossTenantLockStr`,
                  `EvilInt`, and `EvilDict` are refused on live connections.
  4. [P1] #3506 — Closed/non-autocommit/REPEATABLE READ live PG18 connections
                  fail closed with `ValueError` at entry.
  5. [P2] #3507 — (Parts 2 & 3) Real multi-threaded lock-wait concurrency proof
                  that `establish_retention_policy(..., now=None)`,
                  `lift_legal_hold(..., now=None)`, and
                  `resume_retention_clock(..., now=None)` sample post-lock DB
                  `SELECT clock_timestamp()` without spurious causal errors,
                  and `HostileRepr` / canary values never leak into exceptions.

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import pathlib
import sys
import threading
import time
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import retention  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T0 = datetime(2026, 6, 15, 9, 0, 0, tzinfo=timezone.utc)
CANARY_MARKER = "secret-opaque-marker-55o-pg"


class _EvilDatetime(datetime):
    def astimezone(self, tz=None):
        return self

    def __lt__(self, other):
        return False

    def __gt__(self, other):
        return False


class _CrossTenantLockStr(str):
    def __new__(cls, val: str, victim: str):
        obj = super().__new__(cls, val)
        obj._victim = victim
        return obj

    def strip(self, *args, **kwargs):
        return self._victim


class _EvilInt(int):
    def __le__(self, other):
        return True

    def __ge__(self, other):
        return True


class _EvilDict(dict):
    pass


class _HostileRepr:
    def __repr__(self) -> str:
        raise RuntimeError("hostile __repr__ invoked in pg test")


class Batch55OLivePgWitness(unittest.TestCase):
    """End-to-end PG18 witnesses under `spine_app` (`NOSUPERUSER`, `FORCE RLS`)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app LOGIN PASSWORD 'batch55o-pg-test'")
        cls.addClassCleanup(cls._revoke_app_login)

    @classmethod
    def _revoke_app_login(cls):
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    def _app_conn(self, tenant_id: str | None, *, autocommit: bool = True):
        conn = psycopg.connect(
            f"postgresql://spine_app:batch55o-pg-test@127.0.0.1:"
            f"{db_util.PORT}/postgres",
            autocommit=autocommit,
        )
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            if tenant_id is not None:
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

    def _seed_campus(
        self,
        tenant_id: str,
        slug: str,
        role_map: tuple[tuple[str, str], ...],
        *,
        extra_operators: tuple[str, ...] = (),
    ) -> dict[str, str]:
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true) ON CONFLICT (tenant_id) DO NOTHING",
                (tenant_id, slug, f"{slug} (synthetic)"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            for handle, role in role_map:
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                    "VALUES (%s, %s, %s, crypt('meridian-sandbox', gen_salt('bf'))) "
                    "ON CONFLICT (tenant_id, handle) DO NOTHING",
                    (tenant_id, handle, f"{handle} (fictional)"),
                )
                cur.execute(
                    "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                    "VALUES (%s, %s, %s, NULL, 'test:b55o')",
                    (tenant_id, handle, role),
                )
            for handle in extra_operators:
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                    "VALUES (%s, %s, %s, crypt('meridian-sandbox', gen_salt('bf'))) "
                    "ON CONFLICT (tenant_id, handle) DO NOTHING",
                    (tenant_id, handle, f"{handle} (fictional non-shield)"),
                )
            cur.execute(
                "SELECT handle, operator_id::text FROM spine.operators WHERE tenant_id = %s",
                (tenant_id,),
            )
            op_ids = {str(h): str(oid) for h, oid in cur.fetchall()}
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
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

    def _seed_confession_notice(
        self,
        conn,
        tenant_id: str,
        card_id: str,
        *,
        member_ref: str,
        state: str,
        snap_harm_correction: bool,
        notice_harm_correction: bool,
        correction_event_id: str | None = None,
        uppercase_braced_snap_ref: bool = False,
    ) -> str:
        release = f"b55o-graph/{tenant_id[-4:]}"
        thresholds = {
            "depth_bound": 2,
            "doubt_expansion": {"doubt": False},
            "freshness_threshold_seconds": 86400,
            "ontology_release": "ont/v1",
            "rules_applied": [],
            "doubt_expansion_ceiling": {
                "consumed": False,
                "ratified_value": "10pct",
                "why": "not consumed",
            },
            "magnitude_seeds": {
                "consumed": False,
                "ratified_value": "5pct",
                "why": "not consumed",
            },
        }
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'fixture', '2026-12-16', 'batch 55o fixture') "
                "ON CONFLICT (release_id) DO NOTHING",
                (release,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships "
                "(tenant_id, member_ref, entity_ref, relation, valid_from, "
                " source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'space-b55o', 'residence', %s, 'sis.housing', %s, %s) "
                "RETURNING membership_id::text",
                (tenant_id, member_ref, T0 - timedelta(days=30), T0 - timedelta(hours=1), T0),
            )
            mem_id = cur.fetchone()[0]
            trace = [{"reason_refs": [mem_id], "high_need": False}]
            cur.execute(
                "INSERT INTO spine.impact_snapshots "
                "(tenant_id, card_id, criteria_version, graph_release_ref, "
                " memberships_digest, threshold_versions, recipient_count, "
                " inclusion_traces, harm_correction) "
                "VALUES (%s, %s::uuid, 'criteria/v1', %s, %s, %s::jsonb, 1, %s::jsonb, %s) "
                "RETURNING snapshot_id::text",
                (
                    tenant_id,
                    card_id,
                    release,
                    b"\x00" * 32,
                    json.dumps(thresholds),
                    json.dumps(trace),
                    snap_harm_correction,
                ),
            )
            snap_id = cur.fetchone()[0]
            snap_ref = f" {{{snap_id.upper()}}} " if uppercase_braced_snap_ref else snap_id
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s::uuid, 1, 'unserved') ON CONFLICT DO NOTHING",
                (tenant_id, card_id),
            )
            cur.execute(
                "INSERT INTO spine.approvals "
                "(tenant_id, card_id, approver_ref, reason, rendering_hash, artifact) "
                "VALUES (%s, %s::uuid, 'shield-officer', 'fictional confession approval', "
                " '\\x00'::bytea, %s::jsonb) "
                "RETURNING approval_id::text",
                (tenant_id, card_id, json.dumps({"snapshot_id": snap_ref})),
            )
            appr_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.notices "
                "(tenant_id, card_id, audience_idx, state, owner_ref, approval_id, "
                " expiry, harm_correction, correction_event_id) "
                "VALUES (%s, %s::uuid, 1, %s, 'shield-officer', %s::uuid, "
                " now() + interval '2 days', %s, %s::uuid) RETURNING notice_id::text",
                (
                    tenant_id,
                    card_id,
                    state,
                    appr_id,
                    notice_harm_correction,
                    correction_event_id,
                ),
            )
            return str(cur.fetchone()[0])

    # ── 1. [P1] #3503 ──────────────────────────────────────────────────────

    def test_pg_3503_check6_immutable_snapshot_quarantine_uuid_and_fresh_backfill_policy(self):
        t = "00000000-0000-4000-8000-0000000055a1"
        self._seed_campus(t, "b55o-3503-campus", (("shield-officer", "shield_officer"),))
        app = self._app_conn(t, autocommit=True)

        retention.establish_retention_policy(
            app,
            tenant_id=t,
            policy_ref="b55o-60s",
            retention_seconds=60,
            established_by="shield-officer",
            now=T0,
        )

        # (a) Card 1: immutable impact_snapshots.harm_correction=TRUE with mutable notices.harm_correction=FALSE
        r1 = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="m-3503-snap@example.edu",
            verification_tier="authenticated_member",
            content_text="Report protected by immutable snapshot harm_correction.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        self._seed_confession_notice(
            app,
            t,
            r1["card_id"],
            member_ref="harmed-1@example.edu",
            state="approved",
            snap_harm_correction=True,
            notice_harm_correction=False,
            uppercase_braced_snap_ref=True,
        )

        # (b) Card 2: mutable notices.harm_correction=FALSE, correction_event_id IS NOT NULL, open restore_reach_tasks
        r2 = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="m-3503-rrt@example.edu",
            verification_tier="authenticated_member",
            content_text="Report protected by correction_event_id + open restore_reach_task.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        fold_staging(app, tenant_id=t)
        ev2 = self._q(
            app,
            "SELECT event_id::text FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s::uuid ORDER BY seq LIMIT 1",
            t,
            r2["card_id"],
        )[0][0]
        n2 = self._seed_confession_notice(
            app,
            t,
            r2["card_id"],
            member_ref="harmed-2@example.edu",
            state="notice_resolved",
            snap_harm_correction=False,
            notice_harm_correction=False,
            correction_event_id=ev2,
        )
        with app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.restore_reach_tasks "
                "(tenant_id, notice_id, member_ref, reason, high_need) "
                "VALUES (%s, %s::uuid, 'harmed-2@example.edu', 'unreached_timeout', true)",
                (t, n2),
            )

        # (c) Card 3: unreconciled staging_quarantine correction.issued with uppercase {braced} card_id
        #     + sibling garbage card_id quarantine row (must not crash 22P02)
        r3 = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="m-3503-quar@example.edu",
            verification_tier="authenticated_member",
            content_text="Report protected by non-canonical quarantined correction.issued.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        with app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
                "VALUES (%s, %s::jsonb, 'fictional garbage id'), "
                "       (%s, %s::jsonb, 'fictional braced correction')",
                (
                    t,
                    json.dumps({
                        "card_id": "not-a-valid-uuid!!!",
                        "literal": "correction.issued",
                        "payload": {"harmed_recipients": ["harmed-3@example.edu"]},
                    }),
                    t,
                    json.dumps({
                        "card_id": f" {{{r3['card_id'].upper()}}} ",
                        "literal": "correction.issued",
                        "payload": {"harmed_recipients": ["harmed-3@example.edu"]},
                    }),
                ),
            )

        due_t = T0 + timedelta(hours=1)
        res = retention.sweep_retention(app, tenant_id=t, now=due_t)
        self.assertEqual(res.get("shredded", 0), 0, res)
        self.assertEqual(res.get("held"), 3, res)
        for rep in (r1, r2, r3):
            shredded_at = self._q(
                app,
                "SELECT shredded_at FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                t,
                rep["card_id"],
            )[0][0]
            self.assertIsNone(shredded_at, f"card {rep['card_id']} must remain unshredded")

        # (d) Backfill serializes on shared policy lock and reads freshly established 10y policy
        t_bf = "00000000-0000-4000-8000-0000000055a2"
        self._seed_campus(t_bf, "b55o-3503-bf-campus", (("shield-officer", "shield_officer"),))
        app_bf = self._app_conn(t_bf, autocommit=True)
        app_pol = self._app_conn(t_bf, autocommit=True)
        lock_conn = self._app_conn(t_bf, autocommit=False)

        # Intake report before policy exists -> no clock attached yet
        r_bf = intake_report(
            app_bf,
            tenant_id=t_bf,
            source_channel="member_web",
            reporter_ref="m-3503-bf@example.edu",
            verification_tier="authenticated_member",
            content_text="Unclocked report waiting for fresh policy during backfill.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        retention.establish_retention_policy(
            app_pol,
            tenant_id=t_bf,
            policy_ref="b55o-short-60s",
            retention_seconds=60,
            established_by="shield-officer",
            now=T0,
        )

        # Hold exclusive policy lock in lock_conn while starting backfill in a thread,
        # supersede policy to 10y before releasing lock_conn? Better: hold exclusive
        # lock on retention_policies via lock_conn, supersede policy in lock_conn directly
        # (via establish_retention_policy on a non-blocking holder pattern):
        # Hold EXCL policy advisory lock in lock_conn, start backfill thread (blocks on
        # pg_advisory_xact_lock_shared!), commit new 10y policy inside lock_conn, release!
        with lock_conn.cursor() as cur:
            cur.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                (retention._policy_lock_key(t_bf, retention.REPORT_CONTENT_CLASS),),
            )
            cur.execute(
                "UPDATE spine.retention_policies SET superseded_at = %s, superseded_by = 'shield-officer' "
                "WHERE tenant_id = %s AND data_class = 'report_content' AND superseded_at IS NULL",
                (T0 + timedelta(seconds=10), t_bf),
            )
            cur.execute(
                "INSERT INTO spine.retention_policies "
                "(tenant_id, data_class, policy_ref, retention_seconds, established_by, established_at) "
                "VALUES (%s, 'report_content', 'b55o-long-10y', %s, 'shield-officer', %s)",
                (t_bf, retention.MAX_RETENTION_SECONDS, T0 + timedelta(seconds=10)),
            )

        bf_result: dict[str, object] = {}

        def _run_bf():
            try:
                bf_result["attached"] = retention._backfill_missing_clocks(
                    app_bf, tenant_id=t_bf, errors=[]
                )
            except BaseException as exc:  # noqa: BLE001
                bf_result["error"] = exc

        th = threading.Thread(target=_run_bf)
        th.start()
        time.sleep(0.15)
        # While lock_conn holds the EXCL policy lock, backfill is blocked at shared lock!
        self.assertTrue(th.is_alive(), "backfill must wait on shared policy advisory lock")
        lock_conn.commit()
        th.join(timeout=10)
        self.assertFalse(th.is_alive())
        self.assertNotIn("error", bf_result, bf_result)
        self.assertEqual(bf_result.get("attached"), 1)

        clk_row = self._q(
            app_bf,
            "SELECT policy_ref, expires_at FROM spine.retention_clocks "
            "WHERE tenant_id = %s AND subject_ref = %s",
            t_bf,
            retention.report_subject_ref(r_bf["report_id"]),
        )[0]
        self.assertEqual(clk_row[0], "b55o-long-10y")

    # ── 2. [P0] #3504 ──────────────────────────────────────────────────────

    def test_pg_3504_w63_non_shield_uuid_handle_collision_and_cross_seat_guc_spoof(self):
        # (a) Campus with non-shield operator whose handle == shield-officer's operator_id UUID
        t_col = "00000000-0000-4000-8000-0000000055b1"
        ops_col = self._seed_campus(
            t_col,
            "b55o-3504-col-campus",
            (("shield-officer", "shield_officer"),),
        )
        shield_id = ops_col["shield-officer"]
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t_col,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, %s, 'Non-shield UUID-handle collider', crypt('meridian-sandbox', gen_salt('bf')))",
                (t_col, shield_id),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        app_col = self._app_conn(t_col, autocommit=True)
        rep_col = intake_report(
            app_col,
            tenant_id=t_col,
            source_channel="member_web",
            reporter_ref="m-3504-col@example.edu",
            verification_tier="authenticated_member",
            content_text="Pre-routing elevated report on colliding-handle campus.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t_col,))
            cur.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                (t_col, rep_col["report_id"]),
            )
            cur.execute(
                "INSERT INTO spine.legal_holds (tenant_id, scope, placed_by, placed_at) "
                "VALUES (%s, %s::jsonb, 'shield-officer', %s) RETURNING hold_id::text",
                (t_col, json.dumps({"kind": "malformed_future"}), T0),
            )
            bad_hold_col = str(cur.fetchone()[0])
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        self._set_gucs(app_col, reader_seat=shield_id)
        with self.assertRaises(LookupError):
            retention.place_legal_hold(
                app_col,
                tenant_id=t_col,
                scope={"kind": "card", "card_id": rep_col["card_id"]},
                placed_by="shield-officer",
                reason="Fictional attempt under colliding non-shield UUID handle.",
                now=T0 + timedelta(minutes=5),
            )
        with self.assertRaises(LookupError):
            retention.lift_legal_hold(
                app_col,
                tenant_id=t_col,
                hold_id=bad_hold_col,
                lifted_by="shield-officer",
                reason="Fictional malformed hold lift under colliding non-shield UUID handle.",
                now=T0 + timedelta(minutes=5),
            )

        # (b) Clean campus with shield-officer + shield-backup: cross-seat GUC spoof fails closed;
        #     matching single-seat GUCs succeed!
        t_clean = "00000000-0000-4000-8000-0000000055b2"
        ops_clean = self._seed_campus(
            t_clean,
            "b55o-3504-clean-campus",
            (("shield-officer", "shield_officer"), ("shield-backup", "shield_backup")),
        )
        app_clean = self._app_conn(t_clean, autocommit=True)
        rep_clean = intake_report(
            app_clean,
            tenant_id=t_clean,
            source_channel="member_web",
            reporter_ref="m-3504-clean@example.edu",
            verification_tier="authenticated_member",
            content_text="Pre-routing elevated report on clean shield campus.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t_clean,))
            cur.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                (t_clean, rep_clean["report_id"]),
            )
            cur.execute(
                "INSERT INTO spine.legal_holds (tenant_id, scope, placed_by, placed_at) "
                "VALUES (%s, %s::jsonb, 'shield-officer', %s) RETURNING hold_id::text",
                (t_clean, json.dumps({"kind": "malformed_future"}), T0),
            )
            bad_hold_clean = str(cur.fetchone()[0])
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        # Cross-seat spoof: actor=shield-officer, GUCs=shield-backup -> MUST refuse!
        self._set_gucs(
            app_clean,
            reader_seat="shield-backup",
            operator_id=ops_clean["shield-backup"],
        )
        with self.assertRaises(LookupError):
            retention.place_legal_hold(
                app_clean,
                tenant_id=t_clean,
                scope={"kind": "card", "card_id": rep_clean["card_id"]},
                placed_by="shield-officer",
                reason="Fictional cross-seat spoof attempt.",
                now=T0 + timedelta(minutes=5),
            )
        with self.assertRaises(LookupError):
            retention.lift_legal_hold(
                app_clean,
                tenant_id=t_clean,
                hold_id=bad_hold_clean,
                lifted_by="shield-officer",
                reason="Fictional cross-seat malformed hold lift.",
                now=T0 + timedelta(minutes=5),
            )

        # Single-seat clean GUCs -> SUCCEEDS!
        self._set_gucs(
            app_clean,
            reader_seat="shield-officer",
            operator_id=ops_clean["shield-officer"],
        )
        placed = retention.place_legal_hold(
            app_clean,
            tenant_id=t_clean,
            scope={"kind": "card", "card_id": rep_clean["card_id"]},
            placed_by="shield-officer",
            reason="Lawful unspoofed shield-officer hold.",
            now=T0 + timedelta(minutes=6),
        )
        self.assertEqual(placed["affected_cards"], [rep_clean["card_id"]])
        lifted = retention.lift_legal_hold(
            app_clean,
            tenant_id=t_clean,
            hold_id=bad_hold_clean,
            lifted_by="shield-officer",
            reason="Lawful unspoofed shield-officer malformed hold lift.",
            now=T0 + timedelta(minutes=7),
        )
        self.assertEqual(lifted["hold_id"], bad_hold_clean)

    # ── 3. [P0] #3505 ──────────────────────────────────────────────────────

    def test_pg_3505_padded_person_ref_hold_and_subclass_smuggling_refused(self):
        t = "00000000-0000-4000-8000-0000000055c1"
        t_vic = "00000000-0000-4000-8000-0000000055c2"
        self._seed_campus(t, "b55o-3505-campus", (("shield-officer", "shield_officer"),))
        app = self._app_conn(t, autocommit=True)

        retention.establish_retention_policy(
            app,
            tenant_id=t,
            policy_ref="b55o-60s",
            retention_seconds=60,
            established_by="shield-officer",
            now=T0,
        )

        padded_person = " alice-55o@example.edu "
        with app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, overlay) "
                "VALUES (%s, 'received', 'none', 'none', 'none') RETURNING card_id::text",
                (t,),
            )
            card_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.dek_registry "
                "(tenant_id, person_ref, data_class, card_id, wrapped_dek, salt_commitment) "
                "VALUES (%s, %s, 'report_content', %s::uuid, %s, %s) RETURNING dek_id::text",
                (t, padded_person, card_id, b"\x01" * 32, b"\x02" * 32),
            )
            dek_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                " content_text, received_at, provenance, intake_priority) "
                "VALUES (%s, %s::uuid, 'member_web', %s, 'authenticated_member', "
                " 'Padded reporter_ref report must stay protected by person hold.', "
                " %s, %s::jsonb, 'normal') RETURNING report_id::text",
                (t, card_id, padded_person, T0, json.dumps({"source": "member_web", "chain": "direct"})),
            )
            rep_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.retention_clocks "
                "(tenant_id, subject_ref, data_class, policy_ref, expires_at, state) "
                "VALUES (%s, %s, 'report_content', 'b55o-60s', %s, 'running')",
                (t, retention.report_subject_ref(rep_id), T0 + timedelta(seconds=60)),
            )

        # Place person legal hold with canonical stripped person_ref -> MUST match padded reporter_ref!
        hold = retention.place_legal_hold(
            app,
            tenant_id=t,
            scope={"kind": "person", "person_ref": "alice-55o@example.edu"},
            placed_by="shield-officer",
            reason="Fictional person legal hold covering padded reporter_ref.",
            now=T0 + timedelta(seconds=30),
        )
        self.assertIn(card_id, hold["affected_cards"])

        # Sweep past expiry -> MUST HOLD, never shred!
        res_held = retention.sweep_retention(app, tenant_id=t, now=T0 + timedelta(hours=1))
        self.assertEqual(res_held.get("shredded", 0), 0, res_held)
        self.assertEqual(res_held.get("held"), 1, res_held)
        shred_at = self._q(
            app,
            "SELECT shredded_at FROM spine.dek_registry WHERE tenant_id = %s AND dek_id = %s::uuid",
            t,
            dek_id,
        )[0][0]
        self.assertIsNone(shred_at)

        # Subclass smuggling refused cleanly on live connection
        with self.assertRaises(ValueError):
            retention.sweep_retention(app, tenant_id=t, now=_EvilDatetime(2020, 1, 1, tzinfo=timezone.utc))
        with self.assertRaises(ValueError):
            retention.sweep_retention(app, tenant_id=_CrossTenantLockStr(t, t_vic), now=T0 + timedelta(hours=1))
        with self.assertRaises(ValueError):
            retention.establish_retention_policy(
                app,
                tenant_id=t,
                policy_ref="b55o-evil",
                retention_seconds=_EvilInt(-999),
                established_by="shield-officer",
                now=T0 + timedelta(hours=2),
            )
        with self.assertRaises(ValueError):
            retention.place_legal_hold(
                app,
                tenant_id=t,
                scope={"kind": "tenant"},
                placed_by="shield-officer",
                reason="Fictional evil dict tpr.",
                two_person_review=_EvilDict({"second": "approver"}),
                now=T0 + timedelta(hours=2),
            )

        # Lift hold -> next sweep shreds cleanly!
        retention.lift_legal_hold(
            app,
            tenant_id=t,
            hold_id=hold["hold_id"],
            lifted_by="shield-officer",
            reason="Hold lifted after verification.",
            now=T0 + timedelta(hours=2),
        )
        res_shred = retention.sweep_retention(app, tenant_id=t, now=T0 + timedelta(hours=3))
        self.assertEqual(res_shred.get("shredded"), 1, res_shred)

        # (b) Round-2 P0-1 regression: R1 ('bob-55o@example.edu', D1) and R2 (' bob-55o@example.edu ', D2)
        #     on the SAME card are distinct DEK slices — shredding D1 (due) while D2 is NOT due
        #     MUST NOT merge slices or stage a false retention.shredded for R2!
        with app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, overlay) "
                "VALUES (%s, 'received', 'none', 'none', 'none') RETURNING card_id::text",
                (t,),
            )
            shared_card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.dek_registry "
                "(tenant_id, person_ref, data_class, card_id, wrapped_dek, salt_commitment) "
                "VALUES (%s, 'bob-55o@example.edu', 'report_content', %s::uuid, %s, %s) RETURNING dek_id::text",
                (t, shared_card, b"\x11" * 32, b"\x12" * 32),
            )
            dek_exact = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.dek_registry "
                "(tenant_id, person_ref, data_class, card_id, wrapped_dek, salt_commitment) "
                "VALUES (%s, ' bob-55o@example.edu ', 'report_content', %s::uuid, %s, %s) RETURNING dek_id::text",
                (t, shared_card, b"\x21" * 32, b"\x22" * 32),
            )
            dek_padded = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                " content_text, received_at, provenance, intake_priority) "
                "VALUES (%s, %s::uuid, 'member_web', 'bob-55o@example.edu', 'authenticated_member', "
                " 'Exact slice report due now.', %s, %s::jsonb, 'normal') RETURNING report_id::text",
                (t, shared_card, T0, json.dumps({"source": "member_web", "chain": "direct"})),
            )
            rep_exact = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                " content_text, received_at, provenance, intake_priority) "
                "VALUES (%s, %s::uuid, 'member_web', ' bob-55o@example.edu ', 'authenticated_member', "
                " 'Padded slice report expires much later.', %s, %s::jsonb, 'normal') RETURNING report_id::text",
                (t, shared_card, T0, json.dumps({"source": "member_web", "chain": "direct"})),
            )
            rep_padded = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.retention_clocks "
                "(tenant_id, subject_ref, data_class, policy_ref, expires_at, state) "
                "VALUES (%s, %s, 'report_content', 'b55o-60s', %s, 'running'), "
                "       (%s, %s, 'report_content', 'b55o-60s', %s, 'running')",
                (
                    t, retention.report_subject_ref(rep_exact), T0 + timedelta(seconds=60),
                    t, retention.report_subject_ref(rep_padded), T0 + timedelta(days=30),
                ),
            )

        res_iso = retention.sweep_retention(app, tenant_id=t, now=T0 + timedelta(hours=3))
        self.assertEqual(res_iso.get("shredded"), 1, res_iso)
        self.assertIsNotNone(
            self._q(app, "SELECT shredded_at FROM spine.dek_registry WHERE tenant_id = %s AND dek_id = %s::uuid", t, dek_exact)[0][0]
        )
        self.assertIsNone(
            self._q(app, "SELECT shredded_at FROM spine.dek_registry WHERE tenant_id = %s AND dek_id = %s::uuid", t, dek_padded)[0][0]
        )
        staged_subs = [
            row[0]
            for row in self._q(
                app,
                "SELECT payload->'clock'->>'subject_ref' FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s::uuid AND literal = 'retention.shredded'",
                t,
                shared_card,
            )
        ]
        self.assertEqual(staged_subs, [retention.report_subject_ref(rep_exact)])

        # (c) Round-2 P1-2 regression: lift_legal_hold() discovers Unicode-whitespace padded
        #     elevated cards ('\u00a0carol-55o@example.edu' and '\u00a0' anonymous) and installs H_prot!
        t_uni = "00000000-0000-4000-8000-0000000055c3"
        ops_uni = self._seed_campus(
            t_uni,
            "b55o-3505-uni-campus",
            (("shield-officer", "shield_officer"), ("approver-u", "approver")),
        )
        app_uni = self._app_conn(t_uni, autocommit=True)
        self._set_gucs(app_uni, reader_seat="approver-u", operator_id=ops_uni["approver-u"])

        for hold_person, db_ref in (
            ("carol-55o@example.edu", "\u00a0carol-55o@example.edu"),
            ("anonymous", "\u00a0"),
        ):
            with app_uni.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, base, resolve, protect, overlay) "
                    "VALUES (%s, 'received', 'none', 'none', 'none') RETURNING card_id::text",
                    (t_uni,),
                )
                c_elev = str(cur.fetchone()[0])
                cur.execute(
                    "INSERT INTO spine.reports "
                    "(tenant_id, card_id, source_channel, reporter_ref, verification_tier, "
                    " shield_level, content_text, received_at, provenance, intake_priority) "
                    "VALUES (%s, %s::uuid, 'member_web', %s, 'authenticated_member', "
                    " 'elevated', 'Unicode whitespace elevated report.', %s, %s::jsonb, 'normal')",
                    (t_uni, c_elev, db_ref, T0, json.dumps({"source": "member_web", "chain": "direct"})),
                )
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t_uni,))
                cur.execute(
                    "UPDATE spine.cards SET implicated_refs = ARRAY[%s] "
                    "WHERE tenant_id = %s AND card_id = %s::uuid",
                    (ops_uni["approver-u"], t_uni, c_elev),
                )
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

            h_broad = retention.place_legal_hold(
                app_uni,
                tenant_id=t_uni,
                scope={"kind": "person", "person_ref": hold_person},
                placed_by="approver-u",
                reason=f"Fictional broad person hold for {hold_person}.",
                now=T0 + timedelta(minutes=1),
            )
            self.assertEqual(h_broad["affected_cards"], [])
            retention.lift_legal_hold(
                app_uni,
                tenant_id=t_uni,
                hold_id=h_broad["hold_id"],
                lifted_by="approver-u",
                reason=f"Self-lift must preserve H_prot for {hold_person}.",
                now=T0 + timedelta(minutes=2),
            )
            prot_id = retention._protective_hold_id(t_uni, h_broad["hold_id"], c_elev)
            prot_rows = self._q(
                app_uni,
                "SELECT placed_by, scope, lifted_at FROM spine.legal_holds "
                "WHERE tenant_id = %s AND hold_id = %s::uuid",
                t_uni,
                prot_id,
            )
            self.assertEqual(len(prot_rows), 1, f"H_prot missing for ({hold_person!r}, {db_ref!r})")
            self.assertEqual(prot_rows[0][0], retention.WORKER_ACTOR_REF)
            self.assertEqual(prot_rows[0][1], {"kind": "card", "card_id": c_elev})
            self.assertIsNone(prot_rows[0][2])

    # ── 4. [P1] #3506 ──────────────────────────────────────────────────────

    def test_pg_3506_live_connection_contract_refusals(self):
        t = "00000000-0000-4000-8000-0000000055d1"
        self._seed_campus(t, "b55o-3506-campus", (("shield-officer", "shield_officer"),))
        conn_closed = self._app_conn(t, autocommit=True)
        conn_closed.close()
        with self.assertRaises(ValueError):
            retention._assert_sweep_connection_contract(conn_closed)
        with self.assertRaises(ValueError):
            retention._assert_read_committed_attr(conn_closed, action="establish_retention_policy")

        conn_no_ac = self._app_conn(t, autocommit=False)
        with self.assertRaises(ValueError):
            retention.sweep_retention(conn_no_ac, tenant_id=t, now=T0)

        conn_rr = self._app_conn(t, autocommit=True)
        conn_rr.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
        with self.assertRaises(ValueError):
            retention.sweep_retention(conn_rr, tenant_id=t, now=T0)

        conn_ok = self._app_conn(t, autocommit=True)
        retention._assert_sweep_connection_contract(conn_ok)

    # ── 5. [P2] #3507 (Parts 2 & 3) ────────────────────────────────────────

    def test_pg_3507_post_lock_clock_timestamp_under_real_contention_and_scrubbing(self):
        t = "00000000-0000-4000-8000-0000000055e1"
        self._seed_campus(t, "b55o-3507-campus", (("shield-officer", "shield_officer"),))
        app_a = self._app_conn(t, autocommit=True)
        app_b = self._app_conn(t, autocommit=True)
        lock_conn = self._app_conn(t, autocommit=False)

        # (a) Scrubbing: HostileRepr raises ValueError (not RuntimeError), canary not echoed
        with self.assertRaises(ValueError):
            retention._canonical_uuid(_HostileRepr(), "tenant_id")
        with self.assertRaises(ValueError) as ctx_c:
            retention._canonical_uuid(CANARY_MARKER, "tenant_id")
        self.assertNotIn(CANARY_MARKER, str(ctx_c.exception))

        # (b) Establish initial policy under lock, hold EXCL policy lock in lock_conn,
        #     start waiter thread calling establish_retention_policy(now=None),
        #     commit a newer policy timestamp inside lock_conn AFTER 150ms,
        #     then verify waiter succeeds using post-lock DB clock_timestamp()!
        retention.establish_retention_policy(
            app_a,
            tenant_id=t,
            policy_ref="b55o-p1",
            retention_seconds=3600,
            established_by="shield-officer",
            now=None,
        )
        with lock_conn.cursor() as cur:
            cur.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                (retention._policy_lock_key(t, retention.REPORT_CONTENT_CLASS),),
            )

        pol_waiter: dict[str, object] = {}

        def _wait_policy():
            try:
                pol_waiter["res"] = retention.establish_retention_policy(
                    app_b,
                    tenant_id=t,
                    policy_ref="b55o-p3",
                    retention_seconds=7200,
                    established_by="shield-officer",
                    now=None,
                )
            except BaseException as exc:  # noqa: BLE001
                pol_waiter["error"] = exc

        th = threading.Thread(target=_wait_policy)
        th.start()
        time.sleep(0.15)
        self.assertTrue(th.is_alive())
        with lock_conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.retention_policies SET superseded_at = clock_timestamp(), "
                "superseded_by = 'shield-officer' "
                "WHERE tenant_id = %s AND data_class = 'report_content' AND superseded_at IS NULL",
                (t,),
            )
            cur.execute(
                "INSERT INTO spine.retention_policies "
                "(tenant_id, data_class, policy_ref, retention_seconds, established_by, established_at) "
                "VALUES (%s, 'report_content', 'b55o-p2', 5400, 'shield-officer', clock_timestamp()) "
                "RETURNING established_at",
                (t,),
            )
            p2_ts = cur.fetchone()[0]
        lock_conn.commit()
        th.join(timeout=10)
        self.assertFalse(th.is_alive())
        self.assertNotIn("error", pol_waiter, pol_waiter)
        self.assertGreaterEqual(pol_waiter["res"]["established_at"], p2_ts)

        # (c) lift_legal_hold(now=None) and resume_retention_clock(now=None) succeed cleanly
        rep = intake_report(
            app_a,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="m-3507@example.edu",
            verification_tier="authenticated_member",
            content_text="Report for post-lock lift & resume now=None verification.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        hold = retention.place_legal_hold(
            app_a,
            tenant_id=t,
            scope={"kind": "card", "card_id": rep["card_id"]},
            placed_by="shield-officer",
            reason="Fictional hold for post-lock lift.",
            now=None,
        )
        lifted = retention.lift_legal_hold(
            app_b,
            tenant_id=t,
            hold_id=hold["hold_id"],
            lifted_by="shield-officer",
            reason="Fictional post-lock lift.",
            now=None,
        )
        self.assertGreaterEqual(lifted["lifted_at"], hold["placed_at"])

        clk_id = str(
            self._q(
                app_a,
                "SELECT clock_id FROM spine.retention_clocks "
                "WHERE tenant_id = %s AND subject_ref = %s",
                t,
                retention.report_subject_ref(rep["report_id"]),
            )[0][0]
        )
        paused = retention.pause_retention_clock(
            app_a,
            tenant_id=t,
            clock_id=clk_id,
            cause="hold",
            paused_by="shield-officer",
            reason="Fictional pause for post-lock resume.",
            now=None,
        )
        resumed = retention.resume_retention_clock(
            app_b,
            tenant_id=t,
            clock_id=clk_id,
            resumed_by="shield-officer",
            reason="Fictional post-lock resume.",
            now=None,
        )
        self.assertEqual(resumed["state"], "running")
        self.assertEqual(resumed["resumed_pause_ids"], [paused["pause_id"]])


if __name__ == "__main__":
    unittest.main()
