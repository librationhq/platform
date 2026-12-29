"""PostgreSQL 18 witness of 0174: a login as `spine_app` starts with jit off.

PostgreSQL applies a role's settings when that role LOGS IN, never on SET ROLE,
so this logs in as `spine_app` with a password, as a deployment does.

The ways it can fail, named before the code:
  1. the application's own connection, opened by an HTTP read, runs with jit on;
  2. the login is not the row-bound role, or row security stops binding it;
  3. the setting is lost, or forced so that a session cannot choose;
  4. a role belongs to the server, not to one database: two databases applying
     0174 at once collide ('tuple concurrently updated').

Fictional data only.
"""
from __future__ import annotations

import os
import pathlib
import secrets
import sys
import threading
import time
import unittest
import uuid
from unittest import mock

import psycopg
from psycopg import sql
from psycopg.conninfo import make_conninfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api.app import app  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000174"
WHO = ("SELECT session_user::text, current_user::text, "
       "current_setting('jit'), current_setting('row_security')")


class AppRoleJitOffPgTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        password = secrets.token_urlsafe(32)
        cls.admin.execute(sql.SQL("ALTER ROLE spine_app LOGIN PASSWORD {}").format(
            sql.Literal(password)))
        cls.addClassCleanup(
            cls.admin.execute, "ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        cls.app_dsn = make_conninfo(db_util.DSN, user="spine_app", password=password)
        cls.admin.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
            "VALUES (%s, 'fictional-0174-b', 'Fictional 0174 B College', true)", (T2,))
        cls.cards = {T1: str(uuid.uuid4()), T2: str(uuid.uuid4())}
        for tenant, card in cls.cards.items():
            cls.admin.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
            cls.admin.execute("INSERT INTO spine.cards (tenant_id, card_id) VALUES (%s, %s)",
                              (tenant, card))

    def test_the_application_connects_with_jit_off(self):
        opened = []
        connect = psycopg.connect

        def spy(*args, **kwargs):
            conn = connect(*args, **kwargs)
            opened.append(conn.execute(WHO).fetchone())
            return conn

        env = {"SPINE_DATABASE_URL": self.app_dsn, "SPINE_TENANT_ID": T1,
               "SPINE_SESSION_SECRET": secrets.token_urlsafe(32)}
        with mock.patch.dict(os.environ, env):
            client = TestClient(app)
            filed = client.post("/api/reports", json={
                "reporter_ref": "jit-off@example.edu",
                "content_text": "The fictional Loop Hall stair light is out."})
            self.assertEqual(filed.status_code, 200, filed.text)
            with mock.patch.object(psycopg, "connect", spy):
                page = client.get(f"/r/{filed.json()['receipt']}")
        self.assertEqual(page.status_code, 200)
        self.assertTrue(opened, "the page opened no connection")
        self.assertEqual(set(opened), {("spine_app", "spine_app", "off", "on")})

    def test_a_login_is_row_bound_and_may_choose_jit(self):
        with psycopg.connect(self.app_dsn, autocommit=True) as conn:
            self.assertEqual(conn.execute("SHOW jit").fetchone(), ("off",))
            self.assertEqual(
                conn.execute("SELECT source FROM pg_settings WHERE name = 'jit'").fetchone(),
                ("user",), "jit is off for a reason other than the role's own setting")
            self.assertEqual(
                conn.execute("SELECT rolname::text, rolsuper, rolbypassrls FROM pg_roles "
                             "WHERE rolname = session_user").fetchone(),
                ("spine_app", False, False))
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            read = "SELECT card_id::text FROM spine.cards WHERE card_id = ANY(%s::uuid[])"
            self.assertEqual(conn.execute(read, (list(self.cards.values()),)).fetchall(),
                             [(self.cards[T1],)])
            with self.assertRaisesRegex(psycopg.errors.InsufficientPrivilege,
                                        "row-level security"):
                conn.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s)", (T2,))
            conn.execute("SET jit = on")
            self.assertEqual(conn.execute("SHOW jit").fetchone(), ("on",))

    def test_two_databases_of_one_server_apply_it_at_once(self):
        [path] = (db_util.REPO / "db" / "migrations").glob(
            "*_the_app_role_runs_without_jit.sql")
        role_part = path.read_text(encoding="utf-8").split("\nBEGIN;\n", 1)[1].split(
            "INSERT INTO spine.schema_migrations", 1)[0]
        self.assertIn("ALTER ROLE spine_app SET jit = off;", role_part)
        failed = []
        with psycopg.connect(db_util.DSN) as first, \
                psycopg.connect(db_util._ADMIN_DSN) as second:
            pid = second.info.backend_pid

            def apply_second():
                try:
                    second.execute(role_part)
                    second.commit()
                except psycopg.Error as exc:
                    failed.append(f"{type(exc).__name__}: {exc}")

            first.execute(role_part)
            other = threading.Thread(target=apply_second)
            other.start()
            try:
                deadline = time.monotonic() + 30
                while other.is_alive() and not self.admin.execute(
                        "SELECT cardinality(pg_blocking_pids(%s)) > 0", (pid,)).fetchone()[0]:
                    self.assertLess(time.monotonic(), deadline, "the second never waited")
                    time.sleep(0.02)
                self.assertTrue(other.is_alive(), f"the second did not wait: {failed}")
                self.assertEqual(self.admin.execute(
                    "SELECT classid::regclass::text, objid::regrole::text, mode "
                    "FROM pg_locks WHERE pid = %s AND NOT granted", (pid,)).fetchall(),
                    [("pg_authid", "spine_app", "ShareUpdateExclusiveLock")],
                    "the second waits for something other than the role itself")
                first.commit()
            finally:
                first.rollback()
            other.join(30)
            self.assertFalse(other.is_alive())
        self.assertEqual(failed, [])
        self.assertEqual(self.admin.execute(
            "SELECT shobj_description('spine_app'::regrole, 'pg_authid')").fetchone(),
            (None,), "0174 left a comment on the role")

    def test_the_lock_test_ends_when_the_lock_is_missing(self):
        read = pathlib.Path.read_text

        def without_the_lock(path, *args, **kwargs):
            return read(path, *args, **kwargs).replace(
                "COMMENT ON ROLE spine_app IS NULL;\n", "")

        result = unittest.TestResult()
        case = type(self)("test_two_databases_of_one_server_apply_it_at_once")
        with mock.patch.object(pathlib.Path, "read_text", without_the_lock):
            run = threading.Thread(target=case.run, args=(result,), daemon=True)
            run.start()
            run.join(60)
            ended = not run.is_alive()
            if not ended:  # end the session that holds the role, so this run can go on
                self.admin.execute(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                    "WHERE state = 'idle in transaction' "
                    "AND query LIKE '%ALTER ROLE spine_app SET jit = off%'")
                run.join(30)
        self.assertTrue(ended, "without 0174's lock the lock test never ends")
        self.assertEqual(len(result.failures), 1, result.errors)


if __name__ == "__main__":
    unittest.main()
