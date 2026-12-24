"""Issue #2635 (items 2-4) · Live PG18 (`spine_app` + `FORCE RLS`) witnesses for
`tools/ac5_collector.py` `_ASSIGNED_STEP` and `_COMMITTED_SOURCE`.

Verifies against real PostgreSQL 18 with all migrations applied:
1. `'not_dispatched'` and `'card_deadline'` `ai_runs` bind cleanly in `_ASSIGNED_STEP`.
2. Quarantined `understand.abstained` and `understand.pipeline_degraded` rows —
   matched via canonical lowercase UUID, uppercase UUID, 32-hex UUID, and braced
   UUID alongside malformed non-UUID `staging_row->>'staging_id'` rows (`'not-a-uuid'`)
   and non-object `staging_row` JSONB (`[]`, `null`, `123`) — are excluded from BOTH
   `_ASSIGNED_STEP` and `_COMMITTED_SOURCE` without raising a PG UUID-cast error,
   cleanly falling through to the earliest valid non-quarantined row.
3. `_COMMITTED_SOURCE` selects the earlier `staging_seq` row even when a later
   `staging_seq` row carries an earlier `created_at` timestamp (clock skew witness).

Fictional data only (`example.edu`).
"""
from __future__ import annotations

import json
import unittest
import uuid

import psycopg
from psycopg.conninfo import make_conninfo

from packages.spine.tests import db_util
from tools import ac5_collector

APP_LOGIN = "ac5_collector_2635_app_login"
APP_PASSWORD = "ac5-2635-fictional-login"


def _make_app_login(cls):
    with psycopg.connect(db_util.DSN, autocommit=True) as owner:
        owner.execute("DROP ROLE IF EXISTS " + APP_LOGIN)
        owner.execute(
            "CREATE ROLE " + APP_LOGIN + " LOGIN PASSWORD '" + APP_PASSWORD
            + "' NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB NOCREATEROLE NOREPLICATION"
        )
        owner.execute("GRANT spine_app TO " + APP_LOGIN)
    cls.addClassCleanup(_drop_app_login)
    cls.app_dsn = make_conninfo(
        db_util.DSN, user=APP_LOGIN, password=APP_PASSWORD, options="-c role=spine_app",
    )


def _drop_app_login():
    db_util.stop_db()
    admin = db_util.DSN.rsplit("/", 1)[0] + "/template1"
    with psycopg.connect(admin, autocommit=True) as conn:
        conn.execute("DROP ROLE IF EXISTS " + APP_LOGIN)


class Ac5Collector2635PgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        _make_app_login(cls)

    def _provision_synthetic_tenant(self) -> str:
        tid = f"00000000-0000-4000-8000-{uuid.uuid4().hex[:11]}a"
        tag = tid[-12:]
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            owner.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true)",
                (tid, f"ac5-2635-{tag}", f"AC-5 2635 Fictional Campus {tag}"),
            )
        return tid

    def _app_conn(self, tenant_id: str):
        conn = psycopg.connect(self.app_dsn, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        who = conn.execute(
            "SELECT current_user, r.rolsuper, r.rolbypassrls "
            "FROM pg_roles r WHERE r.rolname = session_user"
        ).fetchone()
        self.assertEqual(who, ("spine_app", False, False))
        return conn

    def _seed_card_and_report(self, cur, tenant_id: str, label: str) -> tuple[str, str]:
        cur.execute(
            "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triage_review') RETURNING card_id",
            (tenant_id,),
        )
        card_id = str(cur.fetchone()[0])
        cur.execute(
            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
            "verification_tier, content_text, provenance, intake_priority) "
            "VALUES (%s, %s, 'member_web', 'unverified', %s, '{}', 'normal') "
            "RETURNING report_id",
            (tenant_id, card_id, f"Fictional AC-5 2635 report ({label})."),
        )
        report_id = str(cur.fetchone()[0])
        return card_id, report_id

    def _seed_u1_ai_run(self, cur, tenant_id: str, card_id: str, report_id: str, cause: str) -> str:
        cur.execute(
            "INSERT INTO spine.ai_runs "
            "(tenant_id, card_id, step, model_id, model_version, prompt_hash, input_refs, output) "
            "VALUES (%s, %s, 'u1', 'fictional-ac5', 'v1', decode('00', 'hex'), %s::jsonb, %s::jsonb) "
            "RETURNING run_id",
            (
                tenant_id,
                card_id,
                json.dumps([f"report:{report_id}"]),
                json.dumps({"abstained": True, "cause": cause}),
            ),
        )
        return str(cur.fetchone()[0])

    def _stage_abstained(
        self, cur, tenant_id: str, card_id: str, run_id: str, cause: str, *, created_at: str | None = None,
    ) -> str:
        payload = {
            "step": "u1",
            "cause": cause,
            "ai_run_id": run_id,
            "_actor": {"type": "ai_run", "ref": run_id},
        }
        if created_at is None:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'understand.abstained', %s::jsonb) RETURNING staging_id",
                (tenant_id, card_id, json.dumps(payload)),
            )
        else:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload, created_at) "
                "VALUES (%s, %s, 'understand.abstained', %s::jsonb, %s::timestamptz) RETURNING staging_id",
                (tenant_id, card_id, json.dumps(payload), created_at),
            )
        return str(cur.fetchone()[0])

    def _stage_degraded(
        self, cur, tenant_id: str, card_id: str, cause: str, *, created_at: str | None = None,
    ) -> str:
        payload = {
            "cause": [cause],
            "gated_at_u1": True,
            "steps_degraded": ["u1"],
            "_actor": {"type": "system_job", "ref": "understand.pipeline"},
        }
        if created_at is None:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'understand.pipeline_degraded', %s::jsonb) RETURNING staging_id",
                (tenant_id, card_id, json.dumps(payload)),
            )
        else:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload, created_at) "
                "VALUES (%s, %s, 'understand.pipeline_degraded', %s::jsonb, %s::timestamptz) RETURNING staging_id",
                (tenant_id, card_id, json.dumps(payload), created_at),
            )
        return str(cur.fetchone()[0])

    def _quarantine(self, cur, tenant_id: str, staging_row, reason: str = "fictional quarantine witness") -> None:
        cur.execute(
            "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
            "VALUES (%s, %s::jsonb, %s)",
            (tenant_id, json.dumps(staging_row), reason),
        )

    def test_assigned_step_binds_not_dispatched_and_card_deadline_causes(self):
        tenant_id = self._provision_synthetic_tenant()
        conn = self._app_conn(tenant_id)
        with conn.cursor() as cur:
            for cause in ("not_dispatched", "card_deadline"):
                with self.subTest(cause=cause):
                    card_id, report_id = self._seed_card_and_report(cur, tenant_id, cause)
                    run_id = self._seed_u1_ai_run(cur, tenant_id, card_id, report_id, cause)
                    self._stage_abstained(cur, tenant_id, card_id, run_id, cause)
                    deg_id = self._stage_degraded(cur, tenant_id, card_id, cause)

                    cur.execute(ac5_collector._ASSIGNED_STEP, (tenant_id, card_id, run_id, report_id))
                    self.assertEqual(cur.fetchone(), ("outage", deg_id))

                    cur.execute(ac5_collector._COMMITTED_SOURCE, (tenant_id, [card_id], [report_id]))
                    self.assertEqual(cur.fetchall(), [(report_id, "outage", deg_id)])

    def test_quarantined_staging_rows_excluded_safely_in_assigned_step_and_committed_source(self):
        tenant_id = self._provision_synthetic_tenant()
        other_tenant = self._provision_synthetic_tenant()
        conn = self._app_conn(tenant_id)
        with conn.cursor() as cur:
            # Malformed and non-object quarantine rows on the same tenant must never raise UUID-cast errors.
            for bad_row in (
                {"staging_id": "not-a-uuid"},
                {"staging_id": ""},
                [],
                None,
                123,
            ):
                self._quarantine(cur, tenant_id, bad_row, "fictional malformed quarantine row")

            # Case 1 (outage): quarantined abstained rows (canonical lowercase + uppercase) and
            # quarantined pipeline_degraded rows (32-hex + braced uppercase) must be skipped cleanly,
            # falling through to the earliest non-quarantined valid row.
            card_out, report_out = self._seed_card_and_report(cur, tenant_id, "outage-quarantine")
            run_out = self._seed_u1_ai_run(cur, tenant_id, card_out, report_out, "transport_error")
            s_q_canon = self._stage_abstained(cur, tenant_id, card_out, run_out, "transport_error")
            s_q_upper = self._stage_abstained(cur, tenant_id, card_out, run_out, "transport_error")
            s_valid_1 = self._stage_abstained(cur, tenant_id, card_out, run_out, "transport_error")
            self._stage_abstained(cur, tenant_id, card_out, run_out, "transport_error")

            deg_q_hex32 = self._stage_degraded(cur, tenant_id, card_out, "transport_error")
            deg_q_braced = self._stage_degraded(cur, tenant_id, card_out, "transport_error")
            deg_valid = self._stage_degraded(cur, tenant_id, card_out, "transport_error")
            self._stage_degraded(cur, tenant_id, card_out, "transport_error")

            self._quarantine(cur, tenant_id, {"staging_id": s_q_canon})
            self._quarantine(cur, tenant_id, {"staging_id": s_q_upper.upper()})
            self._quarantine(cur, tenant_id, {"staging_id": uuid.UUID(deg_q_hex32).hex.upper()})
            self._quarantine(cur, tenant_id, {"staging_id": "{" + deg_q_braced.upper() + "}"})

            # Quarantining deg_valid under a different tenant must NOT exclude it on tenant_id.
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                owner.execute("SELECT set_config('app.tenant_id', %s, false)", (other_tenant,))
                owner.execute(
                    "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
                    "VALUES (%s, %s::jsonb, %s)",
                    (other_tenant, json.dumps({"staging_id": deg_valid}), "other tenant witness"),
                )

            cur.execute(ac5_collector._ASSIGNED_STEP, (tenant_id, card_out, run_out, report_out))
            self.assertEqual(cur.fetchone(), ("outage", deg_valid))
            self.assertNotEqual(s_valid_1, s_q_canon)

            cur.execute(ac5_collector._COMMITTED_SOURCE, (tenant_id, [card_out], [report_out]))
            self.assertEqual(cur.fetchall(), [(report_out, "outage", deg_valid)])

            # Case 2 (native refusal): quarantined abstained rows (braced + 32-hex) are skipped
            # and deterministic ORDER BY s.staging_seq ASC LIMIT 1 picks the earliest valid row.
            card_ref, report_ref = self._seed_card_and_report(cur, tenant_id, "refusal-quarantine")
            run_ref = self._seed_u1_ai_run(cur, tenant_id, card_ref, report_ref, "refusal")
            r_q_braced = self._stage_abstained(cur, tenant_id, card_ref, run_ref, "refusal")
            r_q_hex32 = self._stage_abstained(cur, tenant_id, card_ref, run_ref, "refusal")
            r_valid_1 = self._stage_abstained(cur, tenant_id, card_ref, run_ref, "refusal")
            self._stage_abstained(cur, tenant_id, card_ref, run_ref, "refusal")

            self._quarantine(cur, tenant_id, {"staging_id": "{" + r_q_braced + "}"})
            self._quarantine(cur, tenant_id, {"staging_id": uuid.UUID(r_q_hex32).hex})

            cur.execute(ac5_collector._ASSIGNED_STEP, (tenant_id, card_ref, run_ref, report_ref))
            self.assertEqual(cur.fetchone(), ("native_refusal", r_valid_1))

            cur.execute(ac5_collector._COMMITTED_SOURCE, (tenant_id, [card_ref], [report_ref]))
            self.assertEqual(cur.fetchall(), [(report_ref, "native_refusal", r_valid_1)])

            # Case 3 (quarantined refusal falls through to valid outage in _COMMITTED_SOURCE,
            # and returns None in _ASSIGNED_STEP for the quarantined refusal run).
            card_fb, report_fb = self._seed_card_and_report(cur, tenant_id, "refusal-only-quarantined")
            run_fb = self._seed_u1_ai_run(cur, tenant_id, card_fb, report_fb, "refusal")
            r_only_q = self._stage_abstained(cur, tenant_id, card_fb, run_fb, "refusal")
            deg_fb = self._stage_degraded(cur, tenant_id, card_fb, "breaker_open")
            self._quarantine(cur, tenant_id, {"staging_id": r_only_q.upper()})

            cur.execute(ac5_collector._ASSIGNED_STEP, (tenant_id, card_fb, run_fb, report_fb))
            self.assertIsNone(cur.fetchone())

            cur.execute(ac5_collector._COMMITTED_SOURCE, (tenant_id, [card_fb], [report_fb]))
            self.assertEqual(cur.fetchall(), [(report_fb, "outage", deg_fb)])

    def test_committed_source_orders_by_staging_seq_not_created_at_under_clock_skew(self):
        tenant_id = self._provision_synthetic_tenant()
        conn = self._app_conn(tenant_id)
        with conn.cursor() as cur:
            # Outage clock-skew witness: earlier staging_seq carries a LATER created_at timestamp.
            card_out, report_out = self._seed_card_and_report(cur, tenant_id, "clock-skew-outage")
            deg_first = self._stage_degraded(
                cur, tenant_id, card_out, "breaker_open", created_at="2026-12-22T12:05:00+00:00",
            )
            self._stage_degraded(
                cur, tenant_id, card_out, "breaker_open", created_at="2026-12-22T12:00:00+00:00",
            )

            # Native-refusal clock-skew witness: earlier staging_seq carries a LATER created_at timestamp.
            card_ref, report_ref = self._seed_card_and_report(cur, tenant_id, "clock-skew-refusal")
            run_ref = self._seed_u1_ai_run(cur, tenant_id, card_ref, report_ref, "refusal")
            ref_first = self._stage_abstained(
                cur, tenant_id, card_ref, run_ref, "refusal", created_at="2026-12-22T12:05:00+00:00",
            )
            self._stage_abstained(
                cur, tenant_id, card_ref, run_ref, "refusal", created_at="2026-12-22T12:00:00+00:00",
            )

            cur.execute(
                ac5_collector._COMMITTED_SOURCE,
                (tenant_id, [card_out, card_ref], [report_out, report_ref]),
            )
            observed = {rid: (kind, sid) for rid, kind, sid in cur.fetchall()}
            self.assertEqual(observed[report_out], ("outage", deg_first))
            self.assertEqual(observed[report_ref], ("native_refusal", ref_first))
