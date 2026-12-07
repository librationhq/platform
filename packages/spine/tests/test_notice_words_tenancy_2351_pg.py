"""Issue #2351 — Live PostgreSQL 18 tenancy witness for `_notice_words`, `notice_page`, and `_seal_deflection`.

Proves against real PostgreSQL 18 (`db_util.start_db()`) under BOTH:
  * `BYPASSRLS` / superuser (`rolsuper = true`), and
  * restricted application role `spine_app` (`NOSUPERUSER`, `NOBYPASSRLS`, `FORCE RLS` active),

that:
  1. Calling `_notice_words(conn_tenant_B, tenant_A, ...)` or `_notice_words(conn_unset, tenant_A, ...)`
     raises `ValueError` (fail-closed) rather than:
       - silently returning Tenant A's `tenants.synthetic` flag or verified signed notice words
         under `BYPASSRLS`, or
       - silently swallowing a `NoneType` unpack `TypeError` as `_Said(withheld="cannot", fictional=False)`
         under restricted `spine_app` (`FORCE RLS`).
  2. Valid same-tenant `_notice_words` succeeds under both roles, and a missing same-tenant
     `delivery_id` returns `_Said(withheld="cannot", fictional=True)` with `(missing)` logged
     and no `TypeError`.
  3. Valid same-tenant `GET /n/{token}` (`notice_page`) and
     `POST /api/reports/{report_id}/deflection-rendered` (`_seal_deflection`) continue working
     end-to-end under restricted `spine_app`.

Kill table (sabotage -> test that turns red):
  * K1: Drop `assert_session_tenant(cur, tenant_id)` in `_notice_words` ->
        `test_notice_words_refuses_cross_tenant_and_unset_under_bypassrls_superuser` (leaks Tenant A words) AND
        `test_notice_words_refuses_cross_tenant_and_unset_under_restricted_spine_app` (returns `_Said` instead of raising).
  * K2: Place `assert_session_tenant` inside `try:` / `except Exception:` in `_notice_words` ->
        both cross-tenant/unset tests fail (`ValueError` swallowed as `_Said(withheld="cannot")`).
  * K3: Drop `if row is None:` guard in `_notice_words` ->
        `test_notice_words_refuses_cross_tenant_and_unset_under_restricted_spine_app` missing-row leg logs `(read)` instead of `(missing)`.
  * K4: Break `assert_session_tenant` invocation in `notice_page` or `_seal_deflection` under `spine_app` ->
        `test_same_tenant_notice_page_and_seal_deflection_work_under_spine_app`.

Fictional data only: Meridian Ridge University (synthetic) and North Harbor University (synthetic),
`@example.edu` addresses, and living-loop synthetic fixtures.
"""
from __future__ import annotations

import contextlib
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.tests import test_notice_page_content as npc  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000002"
APP_LOG = "packages.spine.api.app"


class NoticeWordsTenancyLivePg(npc._Witness, unittest.TestCase):
    """Live PG18 witness under both BYPASSRLS superuser and FORCE-RLS spine_app."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'north-harbor-2351', "
                "'North Harbor University (synthetic)', false) "
                "ON CONFLICT DO NOTHING",
                (T2,),
            )

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.sign, _, _ = self._authority()

    def _notice_state(self, notice_id: str) -> str:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                (T1, notice_id),
            )
            row = cur.fetchone()
        self.assertIsNotNone(row)
        return row[0]

    def _open_role_conn(self, *, as_spine_app: bool):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            if as_spine_app:
                cur.execute("SET ROLE spine_app")
            cur.execute(
                "SELECT current_user, rolsuper, rolbypassrls "
                "FROM pg_roles WHERE rolname = current_user"
            )
            user, is_super, bypass_rls = cur.fetchone()
        if as_spine_app:
            self.assertEqual(user, "spine_app")
            self.assertFalse(is_super, "spine_app must not be SUPERUSER")
            self.assertFalse(bypass_rls, "spine_app must not have BYPASSRLS")
        else:
            self.assertTrue(is_super, "expected superuser BYPASSRLS witness connection")
        return conn

    def test_notice_words_refuses_cross_tenant_and_unset_under_bypassrls_superuser(self):
        _, notice, expected_words, _, rows = self._sent("pg-2351-bypass")
        _, delivery_id, _ = rows[npc.OKAFOR]
        state = self._notice_state(notice)

        su_conn = self._open_role_conn(as_spine_app=False)

        # Cross-tenant session (Tenant B reading Tenant A): must raise ValueError, never leak words.
        with su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
        with self.assertRaises(ValueError) as caught:
            app_mod._notice_words(su_conn, T1, delivery_id, state, True)
        self.assertIn("different campus", str(caught.exception))

        # Unset session tenant: must raise ValueError, never leak words.
        with su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', '', false)")
        with self.assertRaises(ValueError) as caught_unset:
            app_mod._notice_words(su_conn, T1, delivery_id, state, True)
        self.assertIn("app.tenant_id", str(caught_unset.exception))

        # Valid same-tenant session: returns Tenant A's verified signed words.
        with su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        said = app_mod._notice_words(su_conn, T1, delivery_id, state, True)
        self.assertIsNone(said.withheld)
        self.assertTrue(said.fictional)
        self.assertEqual(said.words, expected_words)

    def test_notice_words_refuses_cross_tenant_and_unset_under_restricted_spine_app(self):
        _, notice, expected_words, _, rows = self._sent("pg-2351-rls")
        _, delivery_id, _ = rows[npc.OKAFOR]
        state = self._notice_state(notice)

        app_conn = self._open_role_conn(as_spine_app=True)

        # Cross-tenant session under FORCE RLS: must raise ValueError, NEVER swallow NoneType.
        with app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
        with self.assertRaises(ValueError) as caught:
            app_mod._notice_words(app_conn, T1, delivery_id, state, True)
        self.assertIn("different campus", str(caught.exception))

        # Unset session tenant under FORCE RLS: must raise ValueError, NEVER swallow NoneType.
        with app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', '', false)")
        with self.assertRaises(ValueError) as caught_unset:
            app_mod._notice_words(app_conn, T1, delivery_id, state, True)
        self.assertIn("app.tenant_id", str(caught_unset.exception))

        # Valid same-tenant session under spine_app: returns verified signed words.
        with app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        said = app_mod._notice_words(app_conn, T1, delivery_id, state, True)
        self.assertIsNone(said.withheld)
        self.assertTrue(said.fictional)
        self.assertEqual(said.words, expected_words)

        # Missing delivery on a valid same-tenant session: cleanly withheld as (missing), not TypeError/(read).
        missing_delivery_id = str(uuid.uuid4())
        with self.assertLogs(APP_LOG, "ERROR") as logged:
            missing_said = app_mod._notice_words(
                app_conn, T1, missing_delivery_id, state, True
            )
        self.assertIsNone(missing_said.words)
        self.assertEqual(missing_said.withheld, "cannot")
        self.assertTrue(missing_said.fictional)
        self.assertEqual(len(logged.records), 1, logged.output)
        self.assertIn("(missing)", logged.records[0].getMessage())
        self.assertNotIn("(read)", logged.records[0].getMessage())

    def test_same_tenant_notice_page_and_seal_deflection_work_under_spine_app(self):
        _, _, expected_words, token, rows = self._sent("pg-2351-routes")
        _, delivery_id, _ = rows[npc.OKAFOR]

        roles: list[str] = []

        @contextlib.contextmanager
        def _spine_app_conn():
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                conn.execute("SET ROLE spine_app")
                roles.append(conn.execute("SELECT current_user").fetchone()[0])
                yield conn
            finally:
                conn.close()

        # 1. GET /n/{token} under restricted spine_app serves signed words cleanly.
        self.client.cookies.clear()
        with mock.patch.object(app_mod, "_conn", _spine_app_conn):
            r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200, r.text)
        page = npc.Page(r.text)
        self.assertIsNotNone(page.quote)
        self.assertEqual(page.quote[1], expected_words)

        # 2. Emergency web report + POST /api/reports/{id}/deflection-rendered under spine_app.
        suffix = uuid.uuid4().hex[:8]
        rep = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": f"member-{suffix}@example.edu",
                "content_text": f"There is a fire near the fictional east hall {suffix}",
            },
        )
        self.assertEqual(rep.status_code, 200, rep.text)
        body = rep.json()
        self.assertTrue(body["emergency_redirect"])
        report_id = body["report_id"]
        render_token = body["render_token"]

        with mock.patch.object(app_mod, "_conn", _spine_app_conn):
            first = self.client.post(
                f"/api/reports/{report_id}/deflection-rendered",
                json={"render_token": render_token},
            )
            second = self.client.post(
                f"/api/reports/{report_id}/deflection-rendered",
                json={"render_token": render_token},
            )
        self.assertEqual(first.status_code, 200, first.text)
        self.assertEqual(first.json(), {"sealed": True, "already_sealed": False})
        self.assertEqual(second.status_code, 200, second.text)
        self.assertEqual(second.json(), {"sealed": True, "already_sealed": True})
        self.assertEqual(roles, ["spine_app", "spine_app", "spine_app"])

        # Sanity check delivery row still exists under T1.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND delivery_id = %s",
                (T1, delivery_id),
            )
            self.assertEqual(cur.fetchone()[0], 1)


if __name__ == "__main__":
    unittest.main()
