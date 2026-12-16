"""Live PG18 witness for Batch 54U (#3361): authoritative `card_accessible` on
`appeal.open_appeals()` under restricted `spine_app` + `FORCE ROW LEVEL SECURITY`.

Proves that card-link accessibility is derived strictly from database roles
(`spine.operator_roles` / Ruling 140) and elevation state — NEVER from handle
naming heuristics:

  1. Active holding shield seat with non-`shield-*` handle (`'ombuds-chen'`)
     on an elevated appeal receives `content_withheld=False`, `this_seat.code=None`,
     `may_answer=True`, AND `card_accessible=False` (suppressing dead Ruling-140
     HTTP 403 `/console?card=...` links in `Appeals.tsx`).
  2. Shield seat (`'ombuds-chen'`) on a non-elevated appeal receives
     `card_accessible=False` (and `this_seat.code='shield_seat'`).
  3. Non-shield seat (`'dean-rivera'`) on a routed elevated appeal receives
     `card_accessible=False` (and `content_withheld=True`,
     `this_seat.code='elevated_shield_only'`).
  4. Non-shield seats — including both `'dean-rivera'` and a non-shield operator
     carrying a `'shield-officer'` handle with no shield role grant — receive
     `card_accessible=True` on a non-elevated appeal.

Fictional data only (`example.edu`, synthetic UUIDs and handles).
"""
from __future__ import annotations

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import appeal  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T_54U = "00000000-0000-4000-8000-0000000054a1"
PW = "meridian-sandbox-54u"
SECRET_ELEVATED_WORDS = "Fictional elevated appeal handled by ombuds-chen."


def _app_conn(tenant_id: str = T_54U):
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=True)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


def _su_conn(tenant_id: str = T_54U):
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


class Batch54UAppealCardAccessiblePgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.su_conn = _su_conn(T_54U)
        with cls.su_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'batch54u-card-access', 'Batch 54U Fictional College', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T_54U,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_54U,))
            for handle, display in (
                ("ombuds-chen", "Ombuds Chen (fictional shield officer)"),
                ("ops-lead", "Ops Lead (fictional)"),
                ("dean-rivera", "Dean Rivera (fictional)"),
                ("shield-officer", "Non-Shield Seat Named Shield-Officer (fictional)"),
            ):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                    "VALUES (%s, %s, %s, crypt(%s, gen_salt('bf'))) "
                    "ON CONFLICT (tenant_id, handle) DO NOTHING",
                    (T_54U, handle, display, PW),
                )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, 'ombuds-chen', 'shield_officer', NULL, 'batch54u-witness') "
                "ON CONFLICT DO NOTHING",
                (T_54U,),
            )
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, 'ops-lead') ON CONFLICT (tenant_id) DO UPDATE "
                "SET contact_ref = EXCLUDED.contact_ref",
                (T_54U,),
            )

    @classmethod
    def tearDownClass(cls):
        try:
            cls.su_conn.close()
        finally:
            db_util.stop_db()

    def _seed_report_card(
        self,
        conn,
        *,
        shield_level: str = "default",
        implicated_refs: list[str] | None = None,
    ) -> tuple[str, str]:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, implicated_refs) "
                "VALUES (%s, 'received', %s) RETURNING card_id::text",
                (T_54U, implicated_refs),
            )
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "reporter_ref, verification_tier, shield_level, content_text, "
                "provenance, intake_priority, received_at) "
                "VALUES (%s, %s, 'member_web', 'reporter@example.edu', "
                "'unverified', %s, 'Fictional report narrative.', '{}'::jsonb, "
                "'normal', clock_timestamp()) RETURNING report_id::text",
                (T_54U, card_id, shield_level),
            )
            report_id = cur.fetchone()[0]
        return card_id, report_id

    def test_card_accessible_matrix_under_spine_app_force_rls(self):
        # Seed one elevated routed card (implicating ops-lead) and one non-elevated card
        _card_elev, rep_elev = self._seed_report_card(
            self.su_conn, shield_level="elevated", implicated_refs=["ops-lead"],
        )
        _card_norm, rep_norm = self._seed_report_card(
            self.su_conn, shield_level="default", implicated_refs=None,
        )

        with _app_conn(T_54U) as app_conn:
            elev = appeal.open_appeal(
                app_conn,
                tenant_id=T_54U,
                by=None,
                words=SECRET_ELEVATED_WORDS,
                report_id=rep_elev,
            )
            norm = appeal.open_appeal(
                app_conn,
                tenant_id=T_54U,
                by=None,
                words="Fictional routine appeal narrative.",
                report_id=rep_norm,
            )
            aid_elev = elev["appeal_id"]
            aid_norm = norm["appeal_id"]

            # Elevated appeal routes to the real DB shield_officer ('ombuds-chen')
            self.assertEqual(elev["held_by"], "ombuds-chen")

            # 1. Active holding shield seat ('ombuds-chen') on elevated appeal:
            #    content_withheld=False, code=None, may_answer=True, AND card_accessible=False!
            ombuds_rows = {
                r["appeal_id"]: r
                for r in appeal.open_appeals(app_conn, tenant_id=T_54U, seat="ombuds-chen")
            }
            elev_as_ombuds = ombuds_rows[aid_elev]
            self.assertFalse(elev_as_ombuds["content_withheld"])
            self.assertIsNone(elev_as_ombuds["this_seat"]["code"])
            self.assertTrue(elev_as_ombuds["this_seat"]["may_answer"])
            self.assertIs(elev_as_ombuds["card_accessible"], False)

            # 2. Shield seat ('ombuds-chen') on non-elevated appeal: card_accessible=False
            norm_as_ombuds = ombuds_rows[aid_norm]
            self.assertEqual(norm_as_ombuds["this_seat"]["code"], "shield_seat")
            self.assertIs(norm_as_ombuds["card_accessible"], False)

            # 3. Non-shield seat ('dean-rivera') on elevated appeal: card_accessible=False
            dean_rows = {
                r["appeal_id"]: r
                for r in appeal.open_appeals(app_conn, tenant_id=T_54U, seat="dean-rivera")
            }
            elev_as_dean = dean_rows[aid_elev]
            self.assertTrue(elev_as_dean["content_withheld"])
            self.assertEqual(elev_as_dean["this_seat"]["code"], "elevated_shield_only")
            self.assertIs(elev_as_dean["card_accessible"], False)

            # 4a. Non-shield seat ('dean-rivera') on non-elevated appeal: card_accessible=True
            norm_as_dean = dean_rows[aid_norm]
            self.assertFalse(norm_as_dean["content_withheld"])
            self.assertIs(norm_as_dean["card_accessible"], True)

            # 4b. Non-shield seat carrying handle 'shield-officer' (no shield role grant!)
            #     on non-elevated appeal: card_accessible=True (proves role-based, never handle-regex!)
            label_rows = {
                r["appeal_id"]: r
                for r in appeal.open_appeals(app_conn, tenant_id=T_54U, seat="shield-officer")
            }
            norm_as_label = label_rows[aid_norm]
            self.assertFalse(norm_as_label["content_withheld"])
            self.assertNotEqual(norm_as_label["this_seat"]["code"], "shield_seat")
            self.assertIs(norm_as_label["card_accessible"], True)


if __name__ == "__main__":
    unittest.main()
