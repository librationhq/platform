"""Issue #3114 · Live PG18 regression witness for `answer_appeal(outcome='record_expired')`
against institutional retention schedules in `spine.retention_policies` (0156).

Verifies against real PostgreSQL 18 (with both `spine_app` `NOSUPERUSER NOBYPASSRLS`
FORCE RLS and the console HTTP surface `POST /api/console/appeals/{id}/answer`):
  1. An active campus retention policy established via
     `retention.establish_retention_policy(..., policy_ref='campus-30d-v2')`
     is accepted for `outcome='record_expired'` when `spine.retention_clocks`
     has zero rows for that policy, seals `appeal.answered` with the policy,
     and renders on her receipt page (`GET /r/{receipt}`).
  2. A superseded campus retention policy (`'campus-30d-v1'`) in
     `spine.retention_policies` with zero `retention_clocks` rows is also
     accepted directly under `spine_app` (proving `spine_app` grants and RLS).
  3. Cross-tenant isolation: another campus (`t_other`) cannot cite `t_pol`'s
     `'campus-30d-v2'` policy via either `appeal.answer_appeal` (`ValueError`)
     or `POST /api/console/appeals/{id}/answer` (HTTP 409), writing nothing.
  4. Non-existent and invisible policy refs (`'\u200b'`, bidi-control) are
     refused (HTTP 409), writing nothing.
  5. Legacy `spine.retention_clocks`-only policies (zero rows in
     `spine.retention_policies`) continue to be accepted.

Every identity, campus, seat, and policy here is fictional.
"""
from __future__ import annotations

import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import appeal, retention  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_journey_1_member_reports import _page_texts  # noqa: E402

T1 = db_util.TENANT
PW = "meridian-sandbox"


class AppealRetentionPolicy3114PgTest(unittest.TestCase):
    """Live PG18 regression witness for issue #3114."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret-3114"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app

        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)

    def setUp(self):
        os.environ["SPINE_TENANT_ID"] = T1
        self.client.cookies.clear()
        self.enterContext(
            mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 500})
        )

    def _q(self, sql, *params, tenant=T1):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
            cur.execute(sql, params)
            return cur.fetchall()

    def _report(self, by, where="lounge"):
        r = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": by,
                "content_text": f"The Loop Hall {where} lights are out ({by}).",
            },
        )
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        return r.json()

    def _appeal(self, by, words, **appeal_body):
        return self.client.post(
            "/api/reports",
            json={"reporter_ref": by, "content_text": words, "appeal": appeal_body},
        )

    def _contest(self, mine, words):
        return self.client.post(
            "/api/reports",
            json={"content_text": words, "appeal": {"receipt": mine["receipt"]}},
        )

    def _sign_in(self, handle):
        r = self.client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PW},
        )
        self.assertEqual(r.status_code, 200, r.text)

    def _staged(self, appeal_id, literal, tenant=T1):
        return self._q(
            "SELECT payload, card_id::text FROM spine.event_staging WHERE "
            "tenant_id = %s AND literal = %s AND payload->>'appeal_id' = %s",
            tenant,
            literal,
            appeal_id,
            tenant=tenant,
        )

    def _row(self, appeal_id, tenant=T1):
        return self._q(
            "SELECT state, routed_to, answer_class, answered_by, "
            "card_id::text FROM spine.appeals WHERE tenant_id = %s AND "
            "appeal_id = %s",
            tenant,
            appeal_id,
            tenant=tenant,
        )[0]

    def _shown(self, receipt):
        r = self.client.get(f"/r/{receipt}")
        self.assertFalse(receipt in r.text, "a page carries its receipt")
        return r.status_code, _page_texts(r.text), r.text

    def test_record_expired_accepts_established_retention_policy_with_zero_clocks(self):
        """Issue #3114: `answer_appeal(outcome='record_expired')` accepts
        a campus retention policy established in `spine.retention_policies`
        (active OR superseded) even when `spine.retention_clocks` has zero
        rows for that policy, preserves legacy `retention_clocks`-only
        policies, and refuses cross-tenant, unknown, and invisible refs."""
        t_pol = str(uuid.uuid4())
        t_other = str(uuid.uuid4())

        def _reset_env_and_tenant():
            os.environ["SPINE_TENANT_ID"] = T1
            self.client.cookies.clear()
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        self.addCleanup(_reset_env_and_tenant)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, 'Appeal Policy 3114 Campus A', "
                "true), (%s, %s, 'Appeal Policy 3114 Campus B', true)",
                (
                    t_pol,
                    f"appeal-3114-a-{t_pol[:8]}",
                    t_other,
                    f"appeal-3114-b-{t_other[:8]}",
                ),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t_pol,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES "
                "(%s, 'dean-3114', 'Dean 3114 (fictional)', "
                " crypt(%s, gen_salt('bf'))), "
                "(%s, 'ops-3114', 'Ops 3114 (fictional)', "
                " crypt(%s, gen_salt('bf')))",
                (t_pol, PW, t_pol, PW),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                "zone, granted_by) VALUES "
                "(%s, 'dean-3114', 'approver', NULL, 'test:3114')",
                (t_pol,),
            )
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, 'ops-3114')",
                (t_pol,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t_other,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES "
                "(%s, 'ops-other-3114', 'Other Ops 3114 (fictional)', "
                " crypt(%s, gen_salt('bf')))",
                (t_other, PW),
            )
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, 'ops-other-3114')",
                (t_other,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("ALTER ROLE spine_app LOGIN PASSWORD 'appeal-3114-test'")

        def _revoke_app_login():
            with self.conn.cursor() as cur:
                cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

        self.addCleanup(_revoke_app_login)

        def _app_conn(tid):
            c = psycopg.connect(
                f"postgresql://spine_app:appeal-3114-test@127.0.0.1:"
                f"{db_util.PORT}/postgres",
                autocommit=True,
            )
            self.addCleanup(c.close)
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                who = cur.execute(
                    "SELECT current_user, r.rolsuper, r.rolbypassrls "
                    "FROM pg_roles r WHERE r.rolname = current_user"
                ).fetchone()
            self.assertEqual(who, ("spine_app", False, False))
            return c

        app_pol = _app_conn(t_pol)
        app_other = _app_conn(t_other)

        # File a report + anchored contest AND un-anchored appeals on t_pol
        # BEFORE establishing any retention policy, so zero clocks attach.
        os.environ["SPINE_TENANT_ID"] = t_pol
        mine_v2 = self._report("pol-v2@example.edu")
        contest_v2 = self._contest(mine_v2, "I was not told.").json()
        asked_v1 = self._appeal(
            "pol-v1@example.edu",
            "Nobody told me about South Hall.",
            where="South Hall",
            when="Monday",
        ).json()
        asked_bad = self._appeal(
            "pol-bad@example.edu",
            "Nobody told me about East Hall.",
            where="East Hall",
            when="Tuesday",
        ).json()
        os.environ["SPINE_TENANT_ID"] = t_other
        asked_other = self._appeal(
            "pol-other@example.edu",
            "Nobody told me about West Hall.",
            where="West Hall",
            when="Wednesday",
        ).json()

        # Establish campus-30d-v1 and supersede it with campus-30d-v2 as
        # spine_app on t_pol. Zero retention_clocks rows exist for either.
        t0 = datetime(2026, 10, 1, 12, 0, tzinfo=timezone.utc)
        t1 = datetime(2026, 10, 2, 12, 0, tzinfo=timezone.utc)
        retention.establish_retention_policy(
            app_pol,
            tenant_id=t_pol,
            policy_ref="campus-30d-v1",
            retention_seconds=30 * 86400,
            established_by="dean-3114",
            now=t0,
        )
        retention.establish_retention_policy(
            app_pol,
            tenant_id=t_pol,
            policy_ref="campus-30d-v2",
            retention_seconds=60 * 86400,
            established_by="dean-3114",
            now=t1,
        )
        self.assertEqual(
            self._q(
                "SELECT COUNT(*) FROM spine.retention_clocks "
                "WHERE tenant_id = %s",
                t_pol,
                tenant=t_pol,
            ),
            [(0,)],
            "fixture must have zero retention_clocks rows on t_pol",
        )

        # 1. Active established policy ('campus-30d-v2') succeeds via HTTP
        #    even with zero retention_clocks rows, seals policy, renders receipt.
        os.environ["SPINE_TENANT_ID"] = t_pol
        self.client.cookies.clear()
        self._sign_in("ops-3114")
        r_v2 = self.client.post(
            f"/api/console/appeals/{contest_v2['appeal_id']}/answer",
            json={
                "outcome": "record_expired",
                "reason": "Expired under active campus retention schedule.",
                "policy": "campus-30d-v2",
            },
        )
        self.assertEqual(r_v2.status_code, 200, r_v2.text)
        [(payload_v2, _)] = self._staged(
            contest_v2["appeal_id"], "appeal.answered", tenant=t_pol
        )
        self.assertEqual(payload_v2["policy"], "campus-30d-v2")
        self.assertEqual(
            self._row(contest_v2["appeal_id"], tenant=t_pol)[:4],
            ("answered", "ops-3114", "record_expired", "ops-3114"),
        )
        status, shown, _page = self._shown(mine_v2["receipt"])
        self.assertEqual(status, 200)
        self.assertIn("the record has expired under campus-30d-v2", shown[2])

        # 2. Superseded established policy ('campus-30d-v1') succeeds directly
        #    under spine_app (non-superuser, FORCE RLS) with zero clock rows.
        out_v1 = appeal.answer_appeal(
            app_pol,
            tenant_id=t_pol,
            appeal_id=asked_v1["appeal_id"],
            by="ops-3114",
            outcome="record_expired",
            reason="Expired under prior campus retention schedule.",
            policy="campus-30d-v1",
        )
        self.assertEqual(out_v1["outcome"], "record_expired")
        [(payload_v1, _)] = self._staged(
            asked_v1["appeal_id"], "appeal.answered", tenant=t_pol
        )
        self.assertEqual(payload_v1["policy"], "campus-30d-v1")

        # 3. Cross-tenant isolation: t_other CANNOT cite t_pol's policy via
        #    either spine_app or the console HTTP route.
        with self.assertRaisesRegex(
            ValueError, "this campus runs no retention policy by that name"
        ):
            appeal.answer_appeal(
                app_other,
                tenant_id=t_other,
                appeal_id=asked_other["appeal_id"],
                by="ops-other-3114",
                outcome="record_expired",
                reason="Fictional cross-tenant policy citation.",
                policy="campus-30d-v2",
            )
        os.environ["SPINE_TENANT_ID"] = t_other
        self.client.cookies.clear()
        self._sign_in("ops-other-3114")
        r_cross = self.client.post(
            f"/api/console/appeals/{asked_other['appeal_id']}/answer",
            json={
                "outcome": "record_expired",
                "reason": "Fictional cross-tenant policy citation.",
                "policy": "campus-30d-v2",
            },
        )
        self.assertEqual(r_cross.status_code, 409, r_cross.text)
        self.assertEqual(
            self._staged(asked_other["appeal_id"], "appeal.answered", tenant=t_other),
            [],
        )
        self.assertEqual(
            self._row(asked_other["appeal_id"], tenant=t_other)[0], "routed"
        )

        # 4. Non-existent and invisible policy refs are refused (409)
        #    and write nothing.
        os.environ["SPINE_TENANT_ID"] = t_pol
        self.client.cookies.clear()
        self._sign_in("ops-3114")
        for bad_policy in (
            "campus-never-established",
            "\u200b",
            "campus-30d-v2\u202e",
        ):
            with self.subTest(bad_policy=bad_policy):
                r_bad = self.client.post(
                    f"/api/console/appeals/{asked_bad['appeal_id']}/answer",
                    json={
                        "outcome": "record_expired",
                        "reason": "Fictional unknown policy.",
                        "policy": bad_policy,
                    },
                )
                self.assertEqual(r_bad.status_code, 409, r_bad.text)
        self.assertEqual(
            self._staged(asked_bad["appeal_id"], "appeal.answered", tenant=t_pol),
            [],
        )
        self.assertEqual(self._row(asked_bad["appeal_id"], tenant=t_pol)[0], "routed")

        # 5. Legacy spine.retention_clocks-only policy (zero rows in
        #    spine.retention_policies on t_other) continues to be accepted.
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t_other,))
            cur.execute(
                "INSERT INTO spine.retention_clocks (tenant_id, subject_ref, "
                "data_class, policy_ref, expires_at) VALUES (%s, "
                "'fictional-legacy-3114', 'notice_delivery', %s, "
                "now() + interval '1 day')",
                (t_other, "legacy-notice-3114"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        self.assertEqual(
            self._q(
                "SELECT COUNT(*) FROM spine.retention_policies "
                "WHERE tenant_id = %s",
                t_other,
                tenant=t_other,
            ),
            [(0,)],
        )
        os.environ["SPINE_TENANT_ID"] = t_other
        self.client.cookies.clear()
        self._sign_in("ops-other-3114")
        r_legacy = self.client.post(
            f"/api/console/appeals/{asked_other['appeal_id']}/answer",
            json={
                "outcome": "record_expired",
                "reason": "Expired under legacy notice retention clock.",
                "policy": "legacy-notice-3114",
            },
        )
        self.assertEqual(r_legacy.status_code, 200, r_legacy.text)
        [(payload_legacy, _)] = self._staged(
            asked_other["appeal_id"], "appeal.answered", tenant=t_other
        )
        self.assertEqual(payload_legacy["policy"], "legacy-notice-3114")


if __name__ == "__main__":
    unittest.main()
