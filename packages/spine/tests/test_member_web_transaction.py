"""An ordinary web admission joins the transaction recording its originating attempt.

Verifies under non-superuser `spine_app` (FORCE RLS) without pre-setting
`app.tenant_id`:
  - atomic rollback & commit across all six intake tables (`spine.reports`,
    `spine.intake_overflow`, `spine.cards`, `spine.event_staging`,
    `spine.dek_registry`, `intake_meta.content_keys`);
  - transaction-local GUC scoping (`is_local=true`): `app.tenant_id` never
    leaks at session scope after commit or rollback;
  - cross-tenant mismatch refusal without clobbering the caller's active RLS
    context;
  - zero secondary PostgreSQL connections opened while holding the caller's
    transaction and tenant advisory lock;
  - explicit refusal of default `autocommit=False` IDLE connections so writes
    are never left silently uncommitted.
"""
import os
import unittest
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient

from packages.spine.api import app as api
from packages.spine.intake.damper import ADMISSION
from packages.spine.tests import db_util

OTHER_TENANT = "00000000-0000-4000-8000-000000000099"


def _forbid_secondary_connection(*_args, **_kwargs):
    raise AssertionError(
        "secondary database connection opened inside transactional helper")


class MemberWebTransaction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.environment = patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": db_util.TENANT,
        })
        cls.environment.start()
        cls.addClassCleanup(cls.environment.stop)
        cls.addClassCleanup(db_util.stop_db)

    def _counts(self, obs_conn) -> dict[str, int]:
        row = obs_conn.execute(
            "SELECT "
            "(SELECT count(*) FROM spine.reports WHERE tenant_id = %s), "
            "(SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s), "
            "(SELECT count(*) FROM spine.cards WHERE tenant_id = %s), "
            "(SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s), "
            "(SELECT count(*) FROM spine.dek_registry WHERE tenant_id = %s), "
            "(SELECT count(*) FROM intake_meta.content_keys WHERE tenant_id = %s)",
            (db_util.TENANT,) * 6,
        ).fetchone()
        return {
            "reports": row[0],
            "intake_overflow": row[1],
            "cards": row[2],
            "event_staging": row[3],
            "dek_registry": row[4],
            "content_keys": row[5],
        }

    def _current_guc(self, conn) -> str | None:
        val = conn.execute("SELECT current_setting('app.tenant_id', true)").fetchone()[0]
        return val or None

    def _assume_spine_app(self, conn) -> None:
        conn.execute("SET LOCAL ROLE spine_app")
        role_info = conn.execute(
            "SELECT current_user, rolsuper, rolbypassrls "
            "FROM pg_roles WHERE rolname = current_user"
        ).fetchone()
        self.assertEqual(role_info, ("spine_app", False, False))

    def test_rollback_under_spine_app_leaves_all_six_tables_and_guc_clean(self):
        with (
            psycopg.connect(db_util.DSN, autocommit=True) as conn,
            psycopg.connect(db_util.DSN, autocommit=True) as obs,
        ):
            self.assertIsNone(self._current_guc(conn))
            for expected, capacity, body in (
                ("admitted", 20, "Fictional practice room light is dim during rehearsal."),
                ("queued", 0, "Fictional courtyard bench bolt is loose near the gate."),
            ):
                with self.subTest(expected=expected):
                    before = self._counts(obs)
                    with (
                        patch.dict(ADMISSION, unverified_per_window=capacity),
                        patch.object(api, "_conn", side_effect=_forbid_secondary_connection),
                        patch.object(api, "DbProviderHealth", side_effect=_forbid_secondary_connection),
                    ):
                        with conn.transaction(force_rollback=True):
                            self._assume_spine_app(conn)
                            self.assertIsNone(self._current_guc(conn))
                            received = api._receive_ordinary_web_report(
                                conn, tenant_id=db_util.TENANT,
                                content_text=body,
                                reporter_ref=None, occurred_at=None)
                            result = received.response
                            self.assertEqual(result.disposition, expected)
                            self.assertFalse(result.safety_line_elevated)
                            if expected == "admitted":
                                self.assertIsNone(received.overflow_id)
                                self.assertEqual(
                                    api.receipt_door.read(result.receipt, db_util.TENANT),
                                    result.report_id)
                            else:
                                row = conn.execute(
                                    "SELECT 1 FROM spine.intake_overflow "
                                    "WHERE tenant_id = %s AND overflow_id = %s",
                                    (db_util.TENANT, received.overflow_id)).fetchone()
                                self.assertEqual(row, (1,))
                                self.assertNotIn(received.overflow_id, result.model_dump_json())
                    self.assertEqual(self._counts(obs), before)
                    self.assertIsNone(
                        self._current_guc(conn),
                        "app.tenant_id leaked at session scope after rollback")

    def test_commit_under_spine_app_persists_all_expected_tables_without_guc_leak(self):
        with (
            psycopg.connect(db_util.DSN, autocommit=True) as conn,
            psycopg.connect(db_util.DSN, autocommit=True) as obs,
        ):
            self.assertIsNone(self._current_guc(conn))
            for expected, capacity, body in (
                ("admitted", 20, "Fictional music hall thermostat reads too warm tonight."),
                ("queued", 0, "Fictional north stair handrail squeaks on the landing."),
            ):
                with self.subTest(expected=expected):
                    before = self._counts(obs)
                    with (
                        patch.dict(ADMISSION, unverified_per_window=capacity),
                        patch.object(api, "_conn", side_effect=_forbid_secondary_connection),
                        patch.object(api, "DbProviderHealth", side_effect=_forbid_secondary_connection),
                    ):
                        with conn.transaction():
                            self._assume_spine_app(conn)
                            self.assertIsNone(self._current_guc(conn))
                            received = api._receive_ordinary_web_report(
                                conn, tenant_id=db_util.TENANT,
                                content_text=body,
                                reporter_ref=None, occurred_at=None)
                            result = received.response
                            self.assertEqual(result.disposition, expected)
                            self.assertFalse(result.safety_line_elevated)
                    self.assertIsNone(
                        self._current_guc(conn),
                        "app.tenant_id leaked at session scope after commit")
                    after = self._counts(obs)
                    if expected == "admitted":
                        self.assertEqual(after["reports"], before["reports"] + 1)
                        self.assertEqual(after["cards"], before["cards"] + 1)
                        self.assertEqual(after["intake_overflow"], before["intake_overflow"])
                        self.assertGreater(after["event_staging"], before["event_staging"])
                        self.assertGreater(after["dek_registry"], before["dek_registry"])
                        self.assertEqual(after["content_keys"], before["content_keys"] + 1)
                    else:
                        self.assertEqual(after["reports"], before["reports"])
                        self.assertEqual(after["cards"], before["cards"])
                        self.assertEqual(after["intake_overflow"], before["intake_overflow"] + 1)
                        self.assertEqual(after["content_keys"], before["content_keys"])

    def test_cross_tenant_mismatch_refuses_without_clobbering_caller_rls_context(self):
        with (
            psycopg.connect(db_util.DSN, autocommit=True) as conn,
            psycopg.connect(db_util.DSN, autocommit=True) as obs,
        ):
            before = self._counts(obs)
            with conn.transaction(force_rollback=True):
                self._assume_spine_app(conn)
                conn.execute("SELECT set_config('app.tenant_id', %s, true)",
                             (OTHER_TENANT,))
                for passed_tenant in (db_util.TENANT, None):
                    with self.subTest(passed_tenant=passed_tenant):
                        with self.assertRaises(ValueError):
                            api._receive_ordinary_web_report(
                                conn, tenant_id=passed_tenant,
                                content_text="Fictional hallway sign is crooked.",
                                reporter_ref=None, occurred_at=None)
                        self.assertEqual(
                            self._current_guc(conn), OTHER_TENANT,
                            "mismatch call clobbered caller's active app.tenant_id")
                with self.subTest(guc="malformed"):
                    conn.execute("SELECT set_config('app.tenant_id', %s, true)",
                                 ("not-a-uuid",))
                    with self.assertRaises(ValueError):
                        api._receive_ordinary_web_report(
                            conn, tenant_id=db_util.TENANT,
                            content_text="Fictional hallway sign is crooked.",
                            reporter_ref=None, occurred_at=None)
                    self.assertEqual(
                        self._current_guc(conn), "not-a-uuid",
                        "malformed GUC call clobbered or aborted caller's transaction")
            self.assertEqual(self._counts(obs), before)
            self.assertIsNone(self._current_guc(conn))

    def test_default_autocommit_false_idle_connection_is_refused(self):
        with (
            psycopg.connect(db_util.DSN) as conn,
            psycopg.connect(db_util.DSN, autocommit=True) as obs,
        ):
            self.assertFalse(conn.autocommit)
            self.assertEqual(conn.info.transaction_status,
                             psycopg.pq.TransactionStatus.IDLE)
            before = self._counts(obs)
            with self.assertRaises(ValueError):
                api._receive_ordinary_web_report(
                    conn, tenant_id=db_util.TENANT,
                    content_text="Fictional library lamp flickers on desk four.",
                    reporter_ref=None, occurred_at=None)
            self.assertEqual(conn.info.transaction_status,
                             psycopg.pq.TransactionStatus.IDLE)
            self.assertEqual(self._counts(obs), before)

    def test_create_report_route_reads_breaker_after_commit(self):
        client = TestClient(api.app)
        with (
            patch.dict(ADMISSION, unverified_per_window=20),
            patch.object(api, "_safety_line_elevated", return_value=True) as mock_elev,
        ):
            resp = client.post(
                "/api/reports",
                json={"content_text": "Fictional greenhouse door latch sticks in rain."})
        self.assertEqual(resp.status_code, 200, resp.text)
        body = resp.json()
        self.assertEqual(body["disposition"], "admitted")
        self.assertTrue(body["safety_line_elevated"])
        mock_elev.assert_called_once()


if __name__ == "__main__":
    unittest.main()
