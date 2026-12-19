"""Live PostgreSQL 18 / non-superuser `spine_app` RLS witnesses for issue #2635.

Covers all four defects fixed in `tools/ac5_collector.py`:
1. Ruling-140 shield-seat exclusion during `collect_database_run` seat selection
   (plus fail-closed refusal when only shield seats remain active).
2. `_ASSIGNED_STEP` accepting `'not_dispatched'` and `'card_deadline'` outage
   causes in lockstep with `_COMMITTED_SOURCE` and `spine.card_triage_signals`.
3. `spine.staging_quarantine` exclusion across `_ASSIGNED_STEP` (both `s` and
   `deg`) and `_COMMITTED_SOURCE`.
4. Monotonic `s.staging_seq` ordering in `_COMMITTED_SOURCE` matching
   `_ASSIGNED_STEP` on same-timestamp bursts with inverted UUIDs.

Fictional data only.
"""
from __future__ import annotations

import json
import os
import unittest
import uuid
from unittest.mock import patch

import psycopg
from psycopg.conninfo import make_conninfo

from packages.spine.console.queue import read_queue
from packages.spine.tests import db_util
from tools import ac5_collector as collector, ac5_qualification as qualifier

APP_LOGIN = "ac5_collector_2635_app_login"
APP_PASSWORD = "ac5-fictional-2635-login"
SSO = (
    "SPINE_OIDC_ISSUER",
    "SPINE_OIDC_CLIENT_ID",
    "SPINE_OIDC_CLIENT_SECRET",
    "SPINE_OIDC_REQUIRED",
)


def _make_app_login(cls):
    with psycopg.connect(db_util.DSN, autocommit=True) as owner:
        owner.execute("DROP ROLE IF EXISTS " + APP_LOGIN)
        owner.execute(
            "CREATE ROLE " + APP_LOGIN + " LOGIN PASSWORD '" + APP_PASSWORD
            + "' NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB NOCREATEROLE NOREPLICATION"
        )
        owner.execute("GRANT spine_app, spine_console_reader TO " + APP_LOGIN)
    cls.addClassCleanup(_drop_app_login)
    cls.app_dsn = make_conninfo(
        db_util.DSN, user=APP_LOGIN, password=APP_PASSWORD, options="-c role=spine_app",
    )


def _drop_app_login():
    db_util.stop_db()
    admin = db_util.DSN.rsplit("/", 1)[0] + "/template1"
    with psycopg.connect(admin, autocommit=True) as conn:
        conn.execute("DROP ROLE IF EXISTS " + APP_LOGIN)


class Collector2635Database(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        _make_app_login(cls)

    def _assert_non_superuser_spine_app(self):
        with psycopg.connect(self.app_dsn, autocommit=True) as conn:
            who = conn.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = session_user"
            ).fetchone()
        self.assertEqual(who, ("spine_app", False, False))

    def _open_queue_total(self, tenant_id: str) -> int:
        with psycopg.connect(self.app_dsn, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            return read_queue(conn, tenant_id=tenant_id).total

    def _seed_card_and_report(self, cur, tenant_id: str, label: str) -> tuple[str, str]:
        cur.execute(
            "INSERT INTO spine.cards (tenant_id, base) "
            "VALUES (%s, 'triage_review') RETURNING card_id::text",
            (tenant_id,),
        )
        card_id = cur.fetchone()[0]
        self.addCleanup(self._close_card, tenant_id, card_id)
        cur.execute(
            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
            "verification_tier, content_text, provenance, intake_priority) "
            "VALUES (%s, %s, 'member_web', 'unverified', %s, '{}', 'lep_low_confidence') "
            "RETURNING report_id::text",
            (tenant_id, card_id, f"Fictional #2635 witness report ({label})."),
        )
        report_id = cur.fetchone()[0]
        return card_id, report_id

    def _close_card(self, tenant_id: str, card_id: str) -> None:
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            conn.execute(
                "UPDATE spine.cards SET base = 'closed_not_campus' "
                "WHERE tenant_id = %s AND card_id = %s",
                (tenant_id, card_id),
            )

    def _seed_u1_abstention(
        self,
        cur,
        tenant_id: str,
        card_id: str,
        report_id: str,
        cause: str,
        *,
        staging_id: str | None = None,
        created_at: str | None = None,
    ) -> tuple[str, str]:
        cur.execute(
            "INSERT INTO spine.ai_runs (tenant_id, card_id, step, model_id, "
            "model_version, prompt_hash, input_refs, output) "
            "VALUES (%s, %s, 'u1', 'fictional-ac5', 'v1', %s, %s::jsonb, %s::jsonb) "
            "RETURNING run_id::text",
            (
                tenant_id,
                card_id,
                b"\x00" * 32,
                json.dumps([f"report:{report_id}"]),
                json.dumps({"abstained": True, "cause": cause}),
            ),
        )
        run_id = cur.fetchone()[0]
        payload = {
            "step": "u1",
            "cause": cause,
            "ai_run_id": run_id,
            "_actor": {"type": "ai_run", "ref": run_id},
        }
        sid = staging_id or str(uuid.uuid4())
        if created_at is None:
            cur.execute(
                "INSERT INTO spine.event_staging (staging_id, tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, %s, 'understand.abstained', %s::jsonb) "
                "RETURNING staging_id::text",
                (sid, tenant_id, card_id, json.dumps(payload)),
            )
        else:
            cur.execute(
                "INSERT INTO spine.event_staging (staging_id, tenant_id, card_id, literal, payload, created_at) "
                "VALUES (%s, %s, %s, 'understand.abstained', %s::jsonb, %s::timestamptz) "
                "RETURNING staging_id::text",
                (sid, tenant_id, card_id, json.dumps(payload), created_at),
            )
        return run_id, cur.fetchone()[0]

    def _seed_pipeline_degraded(
        self,
        cur,
        tenant_id: str,
        card_id: str,
        causes: list[str],
        *,
        gated_at_u1: bool = True,
        steps_degraded: list[str] | None = None,
        staging_id: str | None = None,
        created_at: str | None = None,
    ) -> str:
        payload = {
            "cause": causes,
            "gated_at_u1": gated_at_u1,
            "steps_degraded": ["u1"] if steps_degraded is None else steps_degraded,
            "_actor": {"type": "system_job", "ref": "understand.pipeline"},
        }
        sid = staging_id or str(uuid.uuid4())
        if created_at is None:
            cur.execute(
                "INSERT INTO spine.event_staging (staging_id, tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, %s, 'understand.pipeline_degraded', %s::jsonb) "
                "RETURNING staging_id::text",
                (sid, tenant_id, card_id, json.dumps(payload)),
            )
        else:
            cur.execute(
                "INSERT INTO spine.event_staging (staging_id, tenant_id, card_id, literal, payload, created_at) "
                "VALUES (%s, %s, %s, 'understand.pipeline_degraded', %s::jsonb, %s::timestamptz) "
                "RETURNING staging_id::text",
                (sid, tenant_id, card_id, json.dumps(payload), created_at),
            )
        return cur.fetchone()[0]

    def _quarantine_staging_row(self, cur, tenant_id: str, staging_id: str, *, reconciled: bool = False) -> None:
        if reconciled:
            cur.execute(
                "INSERT INTO spine.staging_quarantine "
                "(tenant_id, staging_row, reason, reconciled_at, reconciled_by, reconciled_reason) "
                "VALUES (%s, %s::jsonb, 'fictional poison event', now(), 'dean-rivera', 'fictional audit')",
                (tenant_id, json.dumps({"staging_id": staging_id})),
            )
        else:
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
                "VALUES (%s, %s::jsonb, 'fictional poison event')",
                (tenant_id, json.dumps({"staging_id": staging_id})),
            )

    def test_collect_database_run_skips_lowest_uuid_shield_seat_and_fails_closed_when_only_shield_seats_exist(self):
        self._assert_non_superuser_spine_app()
        tenant_id = db_util.TENANT
        with psycopg.connect(db_util.DSN, autocommit=True) as owner, owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "SELECT handle, operator_id::text, active FROM spine.operators "
                "WHERE tenant_id = %s ORDER BY handle",
                (tenant_id,),
            )
            originals = cur.fetchall()

            def _restore_operators():
                with psycopg.connect(db_util.DSN, autocommit=True) as restore_conn:
                    restore_conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
                    for handle, op_id, active in originals:
                        restore_conn.execute(
                            "UPDATE spine.operators SET operator_id = %s, active = %s "
                            "WHERE tenant_id = %s AND handle = %s",
                            (op_id, active, tenant_id, handle),
                        )

            self.addCleanup(_restore_operators)

            # Force both Ruling-140 shield seats to have the lowest UUIDs on the tenant.
            cur.execute(
                "UPDATE spine.operators SET operator_id = '00000000-0000-4000-8000-000000000001' "
                "WHERE tenant_id = %s AND handle = 'shield-officer'",
                (tenant_id,),
            )
            cur.execute(
                "UPDATE spine.operators SET operator_id = '00000000-0000-4000-8000-000000000002' "
                "WHERE tenant_id = %s AND handle = 'shield-backup'",
                (tenant_id,),
            )

        cases = {fixture.key: fixture for fixture in qualifier.fixtures()}
        # Ordinary + native refusal exercises BOTH /not-campus and /handoff-confirmed retirement.
        roster = (cases["breaker_blocked-001"], cases["model_refusal-001"])
        with patch.dict(
            os.environ,
            {"SPINE_DATABASE_URL": self.app_dsn, "SPINE_TENANT_ID": tenant_id},
        ):
            for key in SSO:
                os.environ.pop(key, None)
            run = collector.collect_database_run(
                "fictional-2635-skip-shield",
                taxonomy_release="issue-taxonomy/v0",
                pace_seconds=0.0,
                roster=roster,
            )

        self.assertEqual(len(run.observations), 2)
        for fixture, obs in zip(roster, run.observations, strict=True):
            self.assertIsNone(qualifier.check_case(fixture, obs), (fixture.key, obs))
        self.assertEqual(self._open_queue_total(tenant_id), 0)

        card_ids = [obs.intake_card_id for obs in run.observations]
        with psycopg.connect(self.app_dsn, autocommit=True) as conn, conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "SELECT DISTINCT payload->'_actor'->>'ref' FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[]) "
                "AND payload->'_actor'->>'type' = 'human'",
                (tenant_id, card_ids),
            )
            human_actors = {row[0] for row in cur.fetchall()}
        self.assertTrue(human_actors, "expected human retirement acts on collected cards")
        self.assertTrue(
            human_actors.isdisjoint({"shield-officer", "shield-backup"}),
            f"shield seat acted during collect_database_run retirement: {human_actors}",
        )

        # Deactivate every non-shield seat so ONLY shield seats remain active -> fail closed.
        with psycopg.connect(db_util.DSN, autocommit=True) as owner, owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "UPDATE spine.operators SET active = false "
                "WHERE tenant_id = %s AND handle NOT IN ('shield-officer', 'shield-backup')",
                (tenant_id,),
            )
            cur.execute("SELECT count(*) FROM spine.reports WHERE tenant_id = %s", (tenant_id,))
            reports_before = cur.fetchone()[0]

        with patch.dict(
            os.environ,
            {"SPINE_DATABASE_URL": self.app_dsn, "SPINE_TENANT_ID": tenant_id},
        ):
            for key in SSO:
                os.environ.pop(key, None)
            with self.assertRaisesRegex(ValueError, "non-shield operator seat"):
                collector.collect_database_run(
                    "fictional-2635-only-shield",
                    taxonomy_release="issue-taxonomy/v0",
                    pace_seconds=0.0,
                    roster=roster[:1],
                )

        with psycopg.connect(db_util.DSN, autocommit=True) as owner, owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute("SELECT count(*) FROM spine.reports WHERE tenant_id = %s", (tenant_id,))
            self.assertEqual(cur.fetchone()[0], reports_before)

    def test_assigned_step_accepts_not_dispatched_and_card_deadline_outage_causes(self):
        self._assert_non_superuser_spine_app()
        tenant_id = db_util.TENANT
        with psycopg.connect(self.app_dsn, autocommit=True) as conn, conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))

            # (a) not_dispatched gated at u1
            c1, r1 = self._seed_card_and_report(cur, tenant_id, "not_dispatched_gated")
            run1, _ = self._seed_u1_abstention(cur, tenant_id, c1, r1, "not_dispatched")
            deg1 = self._seed_pipeline_degraded(cur, tenant_id, c1, ["not_dispatched"], gated_at_u1=True)

            # (b) card_deadline with >=4 steps degraded (not gated at u1)
            c2, r2 = self._seed_card_and_report(cur, tenant_id, "card_deadline_spread")
            run2, _ = self._seed_u1_abstention(cur, tenant_id, c2, r2, "card_deadline")
            deg2 = self._seed_pipeline_degraded(
                cur,
                tenant_id,
                c2,
                ["card_deadline"],
                gated_at_u1=False,
                steps_degraded=["u1", "u2", "u3", "u4"],
            )

            # (c) negative control: not_dispatched with gated_at_u1=False and <4 steps degraded
            c3, r3 = self._seed_card_and_report(cur, tenant_id, "not_dispatched_non_floor")
            run3, _ = self._seed_u1_abstention(cur, tenant_id, c3, r3, "not_dispatched")
            self._seed_pipeline_degraded(
                cur,
                tenant_id,
                c3,
                ["not_dispatched"],
                gated_at_u1=False,
                steps_degraded=["u1", "u2", "u3"],
            )

            cur.execute(collector._ASSIGNED_STEP, (tenant_id, c1, run1, r1))
            self.assertEqual(cur.fetchone(), ("outage", deg1))

            cur.execute(collector._ASSIGNED_STEP, (tenant_id, c2, run2, r2))
            self.assertEqual(cur.fetchone(), ("outage", deg2))

            cur.execute(collector._ASSIGNED_STEP, (tenant_id, c3, run3, r3))
            self.assertIsNone(cur.fetchone())

            cur.execute(collector._COMMITTED_SOURCE, (tenant_id, [c1, c2, c3], [r1, r2, r3]))
            committed = {rep: (kind, ev) for rep, kind, ev in cur.fetchall()}
            self.assertEqual(committed, {r1: ("outage", deg1), r2: ("outage", deg2)})

    def test_assigned_step_and_committed_source_exclude_quarantined_staging_rows(self):
        self._assert_non_superuser_spine_app()
        tenant_id = db_util.TENANT
        with psycopg.connect(self.app_dsn, autocommit=True) as conn, conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))

            # (a) Quarantined native refusal + valid outage -> refusal ignored, outage wins.
            c_ref, r_ref = self._seed_card_and_report(cur, tenant_id, "quarantined_refusal")
            run_ref, sid_ref = self._seed_u1_abstention(cur, tenant_id, c_ref, r_ref, "refusal")
            self._quarantine_staging_row(cur, tenant_id, sid_ref)
            deg_fallback = self._seed_pipeline_degraded(cur, tenant_id, c_ref, ["breaker_open"])

            cur.execute(collector._ASSIGNED_STEP, (tenant_id, c_ref, run_ref, r_ref))
            self.assertIsNone(cur.fetchone())

            cur.execute(collector._COMMITTED_SOURCE, (tenant_id, [c_ref], [r_ref]))
            self.assertEqual(cur.fetchall(), [(r_ref, "outage", deg_fallback)])

            # (b) Quarantined outage abstention anchor -> _ASSIGNED_STEP returns None.
            c_abs, r_abs = self._seed_card_and_report(cur, tenant_id, "quarantined_outage_abstention")
            run_abs, sid_abs = self._seed_u1_abstention(cur, tenant_id, c_abs, r_abs, "transport_error")
            self._quarantine_staging_row(cur, tenant_id, sid_abs)
            self._seed_pipeline_degraded(cur, tenant_id, c_abs, ["transport_error"], gated_at_u1=True)

            cur.execute(collector._ASSIGNED_STEP, (tenant_id, c_abs, run_abs, r_abs))
            self.assertIsNone(cur.fetchone())

            # (c) Quarantined pipeline_degraded row (even if marked reconciled) is excluded;
            #     a later non-quarantined pipeline_degraded row satisfies both queries.
            c_deg, r_deg = self._seed_card_and_report(cur, tenant_id, "quarantined_degraded")
            run_deg, _ = self._seed_u1_abstention(cur, tenant_id, c_deg, r_deg, "transport_error")
            deg_poison = self._seed_pipeline_degraded(cur, tenant_id, c_deg, ["transport_error"], gated_at_u1=True)
            self._quarantine_staging_row(cur, tenant_id, deg_poison, reconciled=True)

            cur.execute(collector._ASSIGNED_STEP, (tenant_id, c_deg, run_deg, r_deg))
            self.assertIsNone(cur.fetchone())
            cur.execute(collector._COMMITTED_SOURCE, (tenant_id, [c_deg], [r_deg]))
            self.assertEqual(cur.fetchall(), [])

            deg_good = self._seed_pipeline_degraded(cur, tenant_id, c_deg, ["transport_error"], gated_at_u1=True)
            cur.execute(collector._ASSIGNED_STEP, (tenant_id, c_deg, run_deg, r_deg))
            self.assertEqual(cur.fetchone(), ("outage", deg_good))
            cur.execute(collector._COMMITTED_SOURCE, (tenant_id, [c_deg], [r_deg]))
            self.assertEqual(cur.fetchall(), [(r_deg, "outage", deg_good)])

    def test_committed_source_orders_monotonically_by_staging_seq_on_same_timestamp_burst(self):
        self._assert_non_superuser_spine_app()
        tenant_id = db_util.TENANT
        burst_ts = "2026-11-22T12:00:00Z"

        with psycopg.connect(self.app_dsn, autocommit=True) as conn, conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))

            # Same-timestamp burst of two pipeline_degraded rows with inverted UUIDs:
            # first inserted (lower staging_seq) has LARGER UUID; second has SMALLER UUID.
            c1, r1 = self._seed_card_and_report(cur, tenant_id, "burst_outage")
            run1, _ = self._seed_u1_abstention(
                cur, tenant_id, c1, r1, "transport_error", created_at=burst_ts,
            )
            first_deg_id = "ffffffff-ffff-4fff-8fff-fffffffffff1"
            second_deg_id = "00000000-0000-4000-8000-000000000011"
            self._seed_pipeline_degraded(
                cur, tenant_id, c1, ["transport_error"],
                staging_id=first_deg_id, created_at=burst_ts,
            )
            self._seed_pipeline_degraded(
                cur, tenant_id, c1, ["transport_error"],
                staging_id=second_deg_id, created_at=burst_ts,
            )

            cur.execute(collector._ASSIGNED_STEP, (tenant_id, c1, run1, r1))
            self.assertEqual(cur.fetchone(), ("outage", first_deg_id))

            cur.execute(collector._COMMITTED_SOURCE, (tenant_id, [c1], [r1]))
            self.assertEqual(cur.fetchall(), [(r1, "outage", first_deg_id)])

            # Same-timestamp burst of two native-refusal abstentions + earlier outage:
            # native_refusal still outranks outage, and lower staging_seq wins over smaller UUID.
            c2, r2 = self._seed_card_and_report(cur, tenant_id, "burst_refusal")
            self._seed_pipeline_degraded(cur, tenant_id, c2, ["breaker_open"], created_at=burst_ts)
            first_ref_id = "ffffffff-ffff-4fff-8fff-fffffffffff2"
            second_ref_id = "00000000-0000-4000-8000-000000000012"
            self._seed_u1_abstention(
                cur, tenant_id, c2, r2, "refusal",
                staging_id=first_ref_id, created_at=burst_ts,
            )
            self._seed_u1_abstention(
                cur, tenant_id, c2, r2, "refusal",
                staging_id=second_ref_id, created_at=burst_ts,
            )

            cur.execute(collector._COMMITTED_SOURCE, (tenant_id, [c2], [r2]))
            self.assertEqual(cur.fetchall(), [(r2, "native_refusal", first_ref_id)])


if __name__ == "__main__":
    unittest.main()
