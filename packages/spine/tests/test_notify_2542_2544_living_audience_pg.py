"""Wave D-2 (#2544) — live PG18 witness for `living_audience._observe` UUID validation.

Verifies on live PG18 under restricted non-superuser `spine_app` (`NOBYPASSRLS`,
`FORCE RLS`) that standing `notice_active` notices whose approval `artifact`
carries a malformed, non-string, missing, or non-dict `snapshot_id` classify
cleanly into `out["unobservable"]` (`code == "invalid_snapshot_id"`) with
`out["errors"] == []` instead of raising PostgreSQL `InvalidTextRepresentation`
into transient `out["errors"]` on every beat.

Fictional data only (`example.edu`, no dialable phone numbers).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import unittest

import psycopg

from packages.spine.notify import living_audience
from packages.spine.tests import db_util

T = db_util.TENANT
FIXED_NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
MISSING_SNAPSHOT_UUID = "00000000-0000-4000-8000-000000002544"


class LivingAudienceMalformedSnapshotLivePG(unittest.TestCase):
    """Live PG18 witness under non-superuser `spine_app` + `FORCE RLS`."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            cur.execute("UPDATE spine.tenants SET synthetic = true WHERE tenant_id = %s", (T,))

    def _app_conn(self):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            cur.execute(
                "SELECT current_user, rolsuper, rolbypassrls FROM pg_roles "
                "WHERE rolname = current_user"
            )
            role, is_super, bypass = cur.fetchone()
            self.assertEqual((role, is_super, bypass), ("spine_app", False, False))
        return conn

    def _insert_active_notice_with_artifact(self, artifact) -> str:
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id",
                (T,),
            )
            card_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                "VALUES (%s, %s, 0)",
                (T, card_id),
            )
            cur.execute(
                "INSERT INTO spine.approvals "
                "(tenant_id, card_id, approver_ref, reason, rendering_hash, artifact) "
                "VALUES (%s, %s, 'ops-lead', 'wave d2 malformed snapshot fixture', %s, %s::jsonb) "
                "RETURNING approval_id",
                (T, card_id, b"\x00" * 32, json.dumps(artifact)),
            )
            approval_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.notices "
                "(tenant_id, card_id, audience_idx, state, owner_ref, approval_id, expiry) "
                "VALUES (%s, %s, 0, 'notice_active', 'ops-lead', %s, %s) "
                "RETURNING notice_id",
                (T, card_id, approval_id, FIXED_NOW + timedelta(days=7)),
            )
            return str(cur.fetchone()[0])

    def test_malformed_snapshot_ids_classify_unobservable_under_spine_app(self):
        n_bad_str = self._insert_active_notice_with_artifact({"snapshot_id": "not-a-valid-uuid"})
        n_non_dict = self._insert_active_notice_with_artifact(["not-a-dict"])
        n_int = self._insert_active_notice_with_artifact({"snapshot_id": 12345})
        n_missing = self._insert_active_notice_with_artifact({})
        n_absent_uuid = self._insert_active_notice_with_artifact({"snapshot_id": MISSING_SNAPSHOT_UUID})

        app_conn = self._app_conn()
        try:
            out = living_audience.observe_standing_notices(app_conn, tenant_id=T, now=FIXED_NOW)
        finally:
            app_conn.close()

        self.assertEqual(out["errors"], [], f"malformed snapshot_id leaked into errors: {out}")
        by_notice = {entry["notice_id"]: entry["code"] for entry in out["unobservable"]}
        self.assertEqual(by_notice.get(n_bad_str), "invalid_snapshot_id")
        self.assertEqual(by_notice.get(n_non_dict), "invalid_snapshot_id")
        self.assertEqual(by_notice.get(n_int), "invalid_snapshot_id")
        self.assertEqual(by_notice.get(n_missing), "invalid_snapshot_id")
        self.assertEqual(by_notice.get(n_absent_uuid), "no_row")


if __name__ == "__main__":
    unittest.main()
