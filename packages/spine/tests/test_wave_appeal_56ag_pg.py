"""Live PG18 regression & concurrency witnesses for Batch 56AG (`#3724-#3728`).

Exercises real PostgreSQL 18 schema constraints, `ENABLE ALWAYS` triggers
(`0112`, `0143`, `0147`), `FORCE ROW LEVEL SECURITY` (`spine_app`), and
real psycopg3 adaptation (`db_util.start_db()`).

NOTE: Intentionally NOT executed in zero-DB Maker checks; runs in CI PG18 suite.
Fictional data only (`example.edu`, synthetic UUIDs and handles).
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import appeal, record_requests  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T_BASE = db_util.TENANT
# Synthetic non-login bcrypt placeholder matching 0092's CHECK regex.
_FAKE_BCRYPT = "$2b$12$000000000000000000000u0000000000000000000000000000000"


def _su_conn(tenant_id: str, *, autocommit: bool = True):
    conn = psycopg.connect(db_util.DSN, autocommit=autocommit)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


def _app_conn(tenant_id: str, *, autocommit: bool = True):
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=autocommit)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    if not autocommit:
        conn.commit()
    return conn


class WaveAppeal56AGPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.tenant_id = str(uuid.uuid4())
        cls.tenant_case = str(uuid.uuid4())
        with _su_conn(T_BASE) as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic, timezone) VALUES (%s, %s, %s, true, 'UTC'), "
                "(%s, %s, %s, true, 'UTC')",
                (
                    cls.tenant_id, f"wave-56ag-{cls.tenant_id[:8]}",
                    "Fictional 56AG Campus",
                    cls.tenant_case, f"wave-56ag-case-{cls.tenant_case[:8]}",
                    "Fictional 56AG Case Campus",
                ),
            )
        cls.op_shield = str(uuid.uuid4())
        cls.op_backup = str(uuid.uuid4())
        cls.op_upper = str(uuid.uuid4())
        cls.op_lower = str(uuid.uuid4())
        with _su_conn(cls.tenant_id) as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, operator_id, handle, "
                "display_name, password_hash, active) VALUES "
                "(%s, %s, 'shield-off-56ag', 'Fictional Shield Officer', %s, true), "
                "(%s, %s, 'shield-bak-56ag', 'Fictional Shield Backup', %s, true)",
                (
                    cls.tenant_id, cls.op_shield, _FAKE_BCRYPT,
                    cls.tenant_id, cls.op_backup, _FAKE_BCRYPT,
                ),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, granted_by) "
                "VALUES "
                "(%s, 'shield-off-56ag', 'shield_officer', 'seed-56ag'), "
                "(%s, 'shield-bak-56ag', 'shield_backup', 'seed-56ag')",
                (cls.tenant_id, cls.tenant_id),
            )
        # 0137 allows one shield_officer and one shield_backup per tenant.
        with _su_conn(cls.tenant_case) as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, operator_id, handle, "
                "display_name, password_hash, active) VALUES "
                "(%s, %s, 'Shield-56AG', 'Fictional Upper', %s, true), "
                "(%s, %s, 'shield-56ag', 'Fictional Lower', %s, true)",
                (
                    cls.tenant_case, cls.op_upper, _FAKE_BCRYPT,
                    cls.tenant_case, cls.op_lower, _FAKE_BCRYPT,
                ),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, granted_by) "
                "VALUES "
                "(%s, 'Shield-56AG', 'shield_officer', 'seed-56ag'), "
                "(%s, 'shield-56ag', 'shield_backup', 'seed-56ag')",
                (cls.tenant_case, cls.tenant_case),
            )

    def _new_card_and_report(
        self,
        *,
        tenant_id: str | None = None,
        shield_level: str = "default",
        implicated=None,
    ):
        tid = tenant_id or self.tenant_id
        with _su_conn(tid) as conn:
            born = intake_report(
                conn,
                tenant_id=tid,
                source_channel="member_web",
                reporter_ref=None,
                verification_tier="unverified",
                content_text="Fictional 56AG report at example.edu.",
                provenance={"source": "member_web", "chain": "direct"},
                intake_priority="normal",
            )
            with conn.cursor() as cur:
                if shield_level != "default":
                    cur.execute(
                        "UPDATE spine.reports SET shield_level = %s "
                        "WHERE tenant_id = %s AND report_id = %s",
                        (shield_level, tid, born["report_id"]),
                    )
                if implicated is not None:
                    cur.execute(
                        "UPDATE spine.cards SET implicated_refs = %s::text[] "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (implicated, tid, born["card_id"]),
                    )
        return born["card_id"], born["report_id"]

    def test_3724_case_distinct_sql_and_corrupted_refs_fail_closed(self):
        card_id, report_id = self._new_card_and_report(
            tenant_id=self.tenant_case,
            shield_level="elevated",
            implicated=["Shield-56AG"],
        )
        aid = str(uuid.uuid4())
        with _su_conn(self.tenant_case) as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.appeals (appeal_id, tenant_id, card_id, "
                "opened_by, concerns, state, routed_to) VALUES "
                "(%s, %s, %s, %s, %s, 'routed', 'shield-56ag')",
                (
                    aid, self.tenant_case, card_id, f"reporter-of:{report_id}",
                    json.dumps({"report_id": report_id, "description": "Fictional."}),
                ),
            )
            cur.execute(
                "SELECT " + appeal._HOLDER_SQL + " FROM spine.appeals a "
                "WHERE a.tenant_id = %s AND a.appeal_id = %s",
                (self.tenant_case, aid),
            )
            self.assertEqual(cur.fetchone()[0], "shield-56ag")
        # seat=None hides populated elevated appeal.
        with _app_conn(self.tenant_case) as app_conn:
            rows_none = appeal.open_appeals(app_conn, tenant_id=self.tenant_case, seat=None)
            self.assertFalse(any(r["appeal_id"] == aid for r in rows_none))
            rows_lower = appeal.open_appeals(
                app_conn, tenant_id=self.tenant_case, seat="shield-56ag"
            )
            self.assertTrue(any(r["appeal_id"] == aid for r in rows_lower))
            rows_upper = appeal.open_appeals(
                app_conn, tenant_id=self.tenant_case, seat="Shield-56AG"
            )
            self.assertFalse(any(r["appeal_id"] == aid for r in rows_upper))

        # Corrupted non-empty implicated_refs hides even from active shield seats.
        bad_card, bad_rep = self._new_card_and_report(
            shield_level="elevated", implicated=["shield-off-56ag", None]
        )
        bad_aid = str(uuid.uuid4())
        with _su_conn(self.tenant_id) as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.appeals (appeal_id, tenant_id, card_id, "
                "opened_by, concerns, state, routed_to) VALUES "
                "(%s, %s, %s, %s, %s, 'routed', 'shield-bak-56ag')",
                (
                    bad_aid, self.tenant_id, bad_card, f"reporter-of:{bad_rep}",
                    json.dumps({"report_id": bad_rep, "description": "Fictional."}),
                ),
            )
        with _app_conn(self.tenant_id) as app_conn:
            rows_bak = appeal.open_appeals(
                app_conn, tenant_id=self.tenant_id, seat="shield-bak-56ag"
            )
            self.assertFalse(any(r["appeal_id"] == bad_aid for r in rows_bak))

    def test_3727_born_emergency_card_elevation_propagates_to_appeal(self):
        main_card, main_rep = self._new_card_and_report(shield_level="default")
        em_card, em_rep = self._new_card_and_report(
            shield_level="elevated", implicated=["shield-off-56ag"]
        )
        aid = str(uuid.uuid4())
        with _su_conn(self.tenant_id) as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.appeals (appeal_id, tenant_id, card_id, "
                "opened_by, concerns, state, routed_to) VALUES "
                "(%s, %s, %s, %s, %s, 'routed', 'shield-off-56ag')",
                (
                    aid, self.tenant_id, main_card, f"reporter-of:{main_rep}",
                    json.dumps({
                        "report_id": main_rep,
                        "description": "Fictional secret emergency prose.",
                        "emergency": {"card_id": em_card, "report_id": em_rep},
                    }),
                ),
            )
        with _app_conn(self.tenant_id) as app_conn:
            rows_off = appeal.open_appeals(
                app_conn, tenant_id=self.tenant_id, seat="shield-off-56ag"
            )
            self.assertFalse(any(r["appeal_id"] == aid for r in rows_off))
            rows_bak = appeal.open_appeals(
                app_conn, tenant_id=self.tenant_id, seat="shield-bak-56ag"
            )
            hit = next(r for r in rows_bak if r["appeal_id"] == aid)
            self.assertIsNone(hit["held_by"])
            self.assertTrue(hit["content_withheld"])
            self.assertNotIn("description", hit["concerns"])

    def test_3726_read_snapshot_leaves_idle_and_atomic_seats(self):
        with _app_conn(self.tenant_id, autocommit=False) as conn:
            self.assertEqual(
                conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE
            )
            self.assertTrue(record_requests.fictional(conn, self.tenant_id))
            self.assertEqual(
                conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE
            )
            self.assertTrue(record_requests.anyone_can_read(conn, self.tenant_id))
            self.assertEqual(
                conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE
            )
            appeal.open_appeals(conn, tenant_id=self.tenant_id, seat="shield-bak-56ag")
            self.assertEqual(
                conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE
            )

    def test_3725_sql_strip_re_and_interior_brace_and_503_oracle(self):
        # Verify PG18 compiles _SQL_STRIP_SEAT_RE and peels only outer braces
        # (interior braces never collapse to match operator UUID or handle).
        card_id, report_id = self._new_card_and_report(
            shield_level="elevated",
            implicated=[
                "\u0600\u2800shield-off-56ag\u180e",
                self.op_backup[:8] + "{}" + self.op_backup[8:],
            ],
        )
        aid = str(uuid.uuid4())
        with _su_conn(self.tenant_id) as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.appeals (appeal_id, tenant_id, card_id, "
                "opened_by, concerns, state, routed_to) VALUES "
                "(%s, %s, %s, %s, %s, 'routed', 'shield-off-56ag')",
                (
                    aid, self.tenant_id, card_id, f"reporter-of:{report_id}",
                    json.dumps({"report_id": report_id, "description": "Fictional."}),
                ),
            )
            cur.execute(
                "SELECT " + appeal._HOLDER_SQL + " FROM spine.appeals a "
                "WHERE a.tenant_id = %s AND a.appeal_id = %s",
                (self.tenant_id, aid),
            )
            self.assertIsNone(cur.fetchone()[0])

            aid_bak = str(uuid.uuid4())
            cur.execute(
                "INSERT INTO spine.appeals (appeal_id, tenant_id, card_id, "
                "opened_by, concerns, state, routed_to) VALUES "
                "(%s, %s, %s, %s, %s, 'routed', 'shield-bak-56ag')",
                (
                    aid_bak, self.tenant_id, card_id, f"reporter-of:{report_id}",
                    json.dumps({"report_id": report_id, "description": "Fictional."}),
                ),
            )
            cur.execute(
                "SELECT " + appeal._HOLDER_SQL + " FROM spine.appeals a "
                "WHERE a.tenant_id = %s AND a.appeal_id = %s",
                (self.tenant_id, aid_bak),
            )
            self.assertEqual(cur.fetchone()[0], "shield-bak-56ag")

        # Lock hidden elevated card FOR UPDATE while un-anchored answer checks it:
        # must return uniform ValueError (409), never CardBusy (503).
        hidden_card, _ = self._new_card_and_report(
            shield_level="elevated", implicated=["shield-bak-56ag"]
        )
        un_aid = str(uuid.uuid4())
        with _su_conn(self.tenant_id) as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.appeals (appeal_id, tenant_id, card_id, "
                "opened_by, concerns, state, routed_to) VALUES "
                "(%s, %s, NULL, 'member@example.edu', %s, 'routed', 'shield-bak-56ag')",
                (
                    un_aid, self.tenant_id,
                    json.dumps({"uncovered_claim": {"description": "Fictional."}}),
                ),
            )
        locker = _su_conn(self.tenant_id, autocommit=False)
        try:
            locker.execute(
                "SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                "AND card_id = %s FOR UPDATE",
                (self.tenant_id, hidden_card),
            )
            # Match `test_batch53n_appeal_rideback_3192_3194_pg.py`: run
            # `answer_appeal` on `_su_conn` against the concurrent owner-held
            # `FOR UPDATE` card lock while proving hidden elevated
            # `checked_cards` returns uniform 409 (`not readable here`).
            # The lock is held until the answer is back. An answer that waited
            # for it would end in the same words, after its give-up time, so
            # the step that takes the card locks must not be reached at all;
            # `lock_timeout` ends an earlier read that has become a locking one.
            with _su_conn(self.tenant_id) as su_conn, mock.patch.object(
                appeal, "_hold_cards",
                side_effect=AssertionError("a hidden card reached the card locks"),
            ):
                su_conn.execute("SET lock_timeout = '10s'")
                with self.assertRaisesRegex(ValueError, "not readable here"):
                    appeal.answer_appeal(
                        su_conn,
                        tenant_id=self.tenant_id,
                        appeal_id=un_aid,
                        by="shield-bak-56ag",
                        outcome="correctly_not_covered",
                        reason="Fictional check.",
                        checked_cards=[hidden_card],
                    )
        finally:
            locker.close()

    def test_3728_tuple_acts_pg18_and_sweep_clock_timestamp(self):
        with _app_conn(self.tenant_id) as app_conn, app_conn.cursor() as cur:
            sql = appeal._contested_sql(
                "NULL::uuid", "now()", appeal._BEFORE_ANY_SEQ
            )
            cur.execute(
                "SELECT EXISTS (SELECT 1 FROM (" + sql + ") k)",
                {"t": self.tenant_id, "non_contested": appeal._NON_CONTESTED_ACTS},
            )
            self.assertFalse(cur.fetchone()[0])

        # Seed an old request eligible for 90-day scrub and verify sweep() succeeds
        # against 0147's ENABLE ALWAYS clock_timestamp() trigger.
        _token, digest = record_requests.new_token()
        old_ts = datetime.now(timezone.utc) - timedelta(days=91)
        req_id = str(uuid.uuid4())
        with _su_conn(self.tenant_id) as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.record_requests (tenant_id, request_id, "
                "token_hash, words, words_key, tripwire, created_at, seal_salt) "
                "VALUES (%s, %s, %s, 'Fictional old ask.', 'k-56ag', false, %s, %s)",
                (self.tenant_id, req_id, digest, old_ts, b"s" * 32),
            )
        with _su_conn(self.tenant_id) as conn:
            out = record_requests.sweep(conn, tenant_id=self.tenant_id)
            self.assertGreaterEqual(out.get("scrubbed", 0), 1)
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT words, seal_salt, words_scrubbed_at "
                    "FROM spine.record_requests WHERE tenant_id = %s AND request_id = %s",
                    (self.tenant_id, req_id),
                )
                words, salt, scrubbed_at = cur.fetchone()
                self.assertIsNone(words)
                self.assertIsNone(salt)
                self.assertIsNotNone(scrubbed_at)
                self.assertLessEqual(
                    scrubbed_at, datetime.now(timezone.utc) + timedelta(seconds=1)
                )


if __name__ == "__main__":
    unittest.main()
