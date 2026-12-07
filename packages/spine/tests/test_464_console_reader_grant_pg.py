"""Live PostgreSQL 18 security and attack witness for #464 (migration 0153).

Proves on a real migrated PostgreSQL 18 cluster that:
  1. `pg_auth_members` records exact least-privilege flags on
     `(spine_console_reader -> spine_app)`: `admin_option=False`,
     `inherit_option=False`, `set_option=True`; `spine_console_owner` has zero
     members; `spine_console_reader` holds no membership in `spine_app`;
  2. `spine_app` reads `console.queue` (and `console.card_evidence`) through
     `packages/spine/console/queue.py` (`SET LOCAL ROLE spine_console_reader`),
     seeing ONLY its own tenant's cards and zero foreign-tenant cards;
  3. transaction commit and `RESET ROLE` restore `current_user = 'spine_app'`
     (no role leakage across transactions);
  4. `spine_app` is strictly refused `SET LOCAL ROLE spine_console_owner`;
  5. `spine_app` is strictly refused `GRANT spine_console_reader TO ...`
     (`ADMIN FALSE`);
  6. while `SET LOCAL ROLE spine_console_reader`, `spine_app` is strictly
     refused direct `SELECT`/`INSERT`/`UPDATE`/`DELETE` on `spine.reports`,
     `spine.cards`, `spine.events`, and `spine.event_staging`, and sees zero
     rows from `console.queue` without a tenant context.
"""
from __future__ import annotations

import pathlib
import secrets
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg import sql  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.console.queue import (  # noqa: E402
    READER_ROLE,
    read_evidence,
    read_queue,
)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000464"
OWN_CARD = "00000000-0000-4000-8000-000000004641"
FOREIGN_CARD = "00000000-0000-4000-8000-000000004642"


class ConsoleReaderGrantLivePGTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        cls.password = secrets.token_urlsafe(32)
        verifier = cls.admin.pgconn.encrypt_password(
            cls.password.encode(), b"spine_app", b"scram-sha-256"
        )
        cls.admin.execute(
            sql.SQL("ALTER ROLE spine_app LOGIN PASSWORD {}").format(
                sql.Literal(verifier.decode())
            )
        )
        cls.addClassCleanup(
            cls.admin.execute, "ALTER ROLE spine_app NOLOGIN PASSWORD NULL"
        )
        cls.app_dsn = make_conninfo(
            db_util.DSN, user="spine_app", password=cls.password
        )
        with cls.admin.transaction():
            cls.admin.execute(
                "SELECT set_config('app.tenant_id', %s, true)", (T2,)
            )
            cls.admin.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'fictional-464-other', 'Fictional 464 Campus', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T2,),
            )
        cls.addClassCleanup(cls._delete_tenant, T2)
        for tid, cid, text in (
            (T1, OWN_CARD, "fictional campus one opener fault"),
            (T2, FOREIGN_CARD, "fictional campus two private report"),
        ):
            with cls.admin.transaction():
                cls.admin.execute(
                    "SELECT set_config('app.tenant_id', %s, true)", (tid,)
                )
                cls.admin.execute(
                    "INSERT INTO spine.cards (tenant_id, card_id) VALUES (%s, %s) "
                    "ON CONFLICT (card_id) DO NOTHING",
                    (tid, cid),
                )
                cls.admin.execute(
                    "INSERT INTO spine.reports "
                    "(tenant_id, card_id, source_channel, verification_tier, "
                    " shield_level, reporter_ref, content_text, provenance, "
                    " intake_priority) "
                    "VALUES (%s, %s, 'member_web', 'unverified', 'default', "
                    "        'fictional-member@example.edu', %s, '{}', 'normal')",
                    (tid, cid, text),
                )
            cls.addClassCleanup(cls._delete_card, tid, cid)

    @classmethod
    def _delete_card(cls, tid: str, cid: str) -> None:
        with cls.admin.transaction():
            cls.admin.execute(
                "SELECT set_config('app.tenant_id', %s, true)", (tid,)
            )
            cls.admin.execute(
                "DELETE FROM spine.reports WHERE card_id = %s", (cid,)
            )
            cls.admin.execute(
                "DELETE FROM spine.cards WHERE card_id = %s", (cid,)
            )

    @classmethod
    def _delete_tenant(cls, tid: str) -> None:
        with cls.admin.transaction():
            cls.admin.execute(
                "SELECT set_config('app.tenant_id', %s, true)", (tid,)
            )
            cls.admin.execute(
                "DELETE FROM spine.tenants WHERE tenant_id = %s", (tid,)
            )

    def _app_conn(self):
        conn = psycopg.connect(self.app_dsn, autocommit=True)
        self.addCleanup(conn.close)
        return conn

    def test_pg_auth_members_exact_least_privilege_flags(self):
        rows = self.admin.execute(
            "SELECT m.admin_option, m.inherit_option, m.set_option "
            "FROM pg_auth_members m "
            "JOIN pg_roles r ON r.oid = m.roleid "
            "JOIN pg_roles mem ON mem.oid = m.member "
            "WHERE r.rolname = 'spine_console_reader' "
            "  AND mem.rolname = 'spine_app'"
        ).fetchall()
        self.assertEqual(
            rows, [(False, False, True)],
            "spine_console_reader -> spine_app must carry "
            "admin_option=False, inherit_option=False, set_option=True",
        )
        owner_members = self.admin.execute(
            "SELECT count(*) FROM pg_auth_members m "
            "JOIN pg_roles r ON r.oid = m.roleid "
            "WHERE r.rolname = 'spine_console_owner'"
        ).fetchone()[0]
        self.assertEqual(owner_members, 0, "spine_console_owner must have zero members")

        reverse = self.admin.execute(
            "SELECT count(*) FROM pg_auth_members m "
            "JOIN pg_roles r ON r.oid = m.roleid "
            "JOIN pg_roles mem ON mem.oid = m.member "
            "WHERE r.rolname = 'spine_app' "
            "  AND mem.rolname = 'spine_console_reader'"
        ).fetchone()[0]
        self.assertEqual(reverse, 0, "spine_console_reader must never be a member of spine_app")

        app_memberships = [
            r[0]
            for r in self.admin.execute(
                "SELECT r.rolname FROM pg_auth_members m "
                "JOIN pg_roles r ON r.oid = m.roleid "
                "JOIN pg_roles mem ON mem.oid = m.member "
                "WHERE mem.rolname = 'spine_app' ORDER BY 1"
            ).fetchall()
        ]
        self.assertEqual(app_memberships, [READER_ROLE])

    def test_spine_app_reads_own_queue_only_via_console_queue_and_restores_role(self):
        conn = self._app_conn()
        self.assertEqual(
            conn.execute("SELECT session_user, current_user").fetchone(),
            ("spine_app", "spine_app"),
        )
        page_t1 = read_queue(conn, tenant_id=T1)
        ids_t1 = {row.card_id for row in page_t1.rows}
        self.assertIn(OWN_CARD, ids_t1)
        self.assertNotIn(FOREIGN_CARD, ids_t1)
        self.assertEqual(
            conn.execute("SELECT current_user").fetchone()[0],
            "spine_app",
            "SET LOCAL ROLE leaked past read_queue transaction commit",
        )

        page_t2 = read_queue(conn, tenant_id=T2)
        ids_t2 = {row.card_id for row in page_t2.rows}
        self.assertIn(FOREIGN_CARD, ids_t2)
        self.assertNotIn(OWN_CARD, ids_t2)
        self.assertEqual(
            conn.execute("SELECT current_user").fetchone()[0], "spine_app"
        )

        evidence = read_evidence(conn, tenant_id=T1, card_id=OWN_CARD)
        self.assertEqual(evidence, [])
        self.assertEqual(
            conn.execute("SELECT current_user").fetchone()[0],
            "spine_app",
            "SET LOCAL ROLE leaked past read_evidence transaction commit",
        )

    def test_spine_app_refused_console_owner_and_grant_admin(self):
        conn = self._app_conn()
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            with conn.transaction():
                conn.execute("SET LOCAL ROLE spine_console_owner")
        self.assertEqual(conn.execute("SELECT current_user").fetchone()[0], "spine_app")

        for target in ("spine_console_owner", "spine_routing_reader"):
            with self.subTest(target=target):
                with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                    with conn.transaction():
                        conn.execute(f"GRANT spine_console_reader TO {target}")

    def test_spine_app_under_console_reader_refused_base_tables_and_foreign_tenant(self):
        conn = self._app_conn()
        with conn.transaction():
            conn.execute("SET LOCAL ROLE spine_console_reader")
            self.assertEqual(
                conn.execute("SELECT current_user").fetchone()[0],
                "spine_console_reader",
            )
            # Fail-closed without tenant context
            self.assertEqual(
                conn.execute("SELECT count(*) FROM console.queue").fetchone()[0], 0
            )
            # Tenant RLS binds under spine_console_reader
            conn.execute("SELECT set_config('app.tenant_id', %s, true)", (T1,))
            self.assertEqual(
                conn.execute(
                    "SELECT count(*) FROM console.queue WHERE card_id = %s",
                    (OWN_CARD,),
                ).fetchone()[0],
                1,
            )
            self.assertEqual(
                conn.execute(
                    "SELECT count(*) FROM console.queue WHERE card_id = %s",
                    (FOREIGN_CARD,),
                ).fetchone()[0],
                0,
            )
            for stmt in (
                "SELECT count(*) FROM spine.reports",
                "SELECT count(*) FROM spine.cards",
                "SELECT count(*) FROM spine.events",
                "SELECT count(*) FROM spine.event_staging",
                f"INSERT INTO spine.cards (tenant_id) VALUES ('{T1}')",
                f"UPDATE spine.cards SET base = base WHERE card_id = '{OWN_CARD}'",
                f"DELETE FROM spine.cards WHERE card_id = '{OWN_CARD}'",
            ):
                with self.subTest(stmt=stmt):
                    with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                        with conn.transaction():
                            conn.execute(stmt)
            conn.execute("RESET ROLE")
            self.assertEqual(
                conn.execute("SELECT current_user").fetchone()[0], "spine_app"
            )
        self.assertEqual(conn.execute("SELECT current_user").fetchone()[0], "spine_app")


if __name__ == "__main__":
    unittest.main()
