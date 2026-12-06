"""Zero-DB unit tests for #1452: closed-database confinement in infra/fictional_role.py.

Evaluates the actual `FROM pg_database` SQL predicates issued by
`infra.fictional_role.enable_fictional_role` against an in-memory SQLite
catalog mirror so both the dedicated-cluster boundary and the `CONNECT`
confinement query are exercised directly across open/closed and
template/non-template boundaries.
"""
import contextlib
import dataclasses
import io
import os
import re
import sqlite3
import unittest
from unittest.mock import patch

import psycopg

from infra import fictional_role


@dataclasses.dataclass(frozen=True)
class CatalogDb:
    name: str
    owner: str = "postgres"
    is_template: bool = False
    allow_conn: bool = True
    app_connect: bool = True


class _Cursor:
    def __init__(self, row):
        self._row = row

    def fetchone(self):
        return self._row


class _Info:
    transaction_status = psycopg.pq.TransactionStatus.IDLE


class FakePgCatalogConnection:
    """Minimal psycopg-like owner connection backed by an in-memory pg_database table."""

    def __init__(self, current_database: str, databases: tuple[CatalogDb, ...]):
        self.current_database = current_database
        self.info = _Info()
        self.executed_sql: list[str] = []
        self.committed_writes: list[str] = []
        self._staged_writes: list[str] | None = None
        self._owners_by_id: dict[int, str] = {}
        self._owner_ids: dict[str, int] = {}
        self._app_connect_by_oid: dict[int, bool] = {}

        self._db = sqlite3.connect(":memory:")
        self._db.execute(
            "CREATE TABLE pg_database ("
            "oid INTEGER PRIMARY KEY, "
            "datname TEXT NOT NULL, "
            "datdba INTEGER NOT NULL, "
            "datistemplate INTEGER NOT NULL, "
            "datallowconn INTEGER NOT NULL)"
        )
        for idx, entry in enumerate(databases, start=100):
            owner_id = self._owner_ids.setdefault(entry.owner, len(self._owner_ids) + 1)
            self._owners_by_id[owner_id] = entry.owner
            self._app_connect_by_oid[idx] = entry.app_connect
            self._db.execute(
                "INSERT INTO pg_database (oid, datname, datdba, datistemplate, datallowconn) "
                "VALUES (?, ?, ?, ?, ?)",
                (idx, entry.name, owner_id, int(entry.is_template), int(entry.allow_conn)),
            )

        self._db.create_function("current_database", 0, lambda: self.current_database)
        self._db.create_function("pg_get_userbyid", 1, lambda uid: self._owners_by_id[int(uid)])
        self._db.create_function("has_database_privilege", 3, self._has_database_privilege)

    def _has_database_privilege(self, role: str, oid: int, priv: str) -> int:
        if role != "spine_app" or priv != "CONNECT":
            raise AssertionError(f"unexpected privilege check: {(role, oid, priv)!r}")
        return int(self._app_connect_by_oid[int(oid)])

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self._db.close()
        return False

    @contextlib.contextmanager
    def transaction(self):
        self._staged_writes = []
        try:
            yield
        except Exception:
            self._staged_writes = None
            raise
        else:
            self.committed_writes.extend(self._staged_writes)
            self._staged_writes = None

    def execute(self, statement: str, params=None):
        self.executed_sql.append(statement)
        stripped = statement.strip()
        if stripped.startswith(("LOCK TABLE", "ALTER TABLE", "ALTER ROLE", "GRANT", "REVOKE")):
            if self._staged_writes is not None:
                self._staged_writes.append(stripped)
            return _Cursor(None)
        if "FROM pg_database" in statement:
            adapted = re.sub(r"\bSELECT\s+FROM\s+pg_database\b", "SELECT 1 FROM pg_database", statement)
            row = self._db.execute(adapted).fetchone()
            return _Cursor(row)
        # Non-catalog guard queries (owner, FORCE RLS pre/post, synthetic-only, role attrs, reader grant).
        return _Cursor((True,))


def _base_cluster(*extra: CatalogDb,
                  fictional: str = "fictional_campus",
                  postgres_allow_conn: bool = True,
                  postgres_connect: bool = False,
                  template1_allow_conn: bool = True,
                  template1_connect: bool = False,
                  template0_is_template: bool = True,
                  template0_allow_conn: bool = False,
                  template0_connect: bool = True,
                  include_frozen_template: bool = True) -> tuple[CatalogDb, ...]:
    dbs = [
        CatalogDb(fictional, is_template=False, allow_conn=True, app_connect=True),
        CatalogDb("postgres", is_template=False, allow_conn=postgres_allow_conn, app_connect=postgres_connect),
        CatalogDb("template1", is_template=True, allow_conn=template1_allow_conn, app_connect=template1_connect),
        CatalogDb("template0", is_template=template0_is_template, allow_conn=template0_allow_conn, app_connect=template0_connect),
    ]
    if include_frozen_template:
        dbs.append(CatalogDb("spine_tmpl_fictional", is_template=True, allow_conn=False, app_connect=True))
    dbs.extend(extra)
    return tuple(dbs)


class FictionalRoleClosedDatabaseUnitTest(unittest.TestCase):
    def _assert_no_role_writes(self, conn: FakePgCatalogConnection):
        self.assertEqual(conn.committed_writes, [])
        self.assertFalse(
            any(stmt.strip().startswith(("ALTER ROLE", "GRANT", "REVOKE")) for stmt in conn.executed_sql),
            conn.executed_sql,
        )

    def test_closed_nontemplate_database_with_public_connect_refuses_and_names_it(self):
        dbs = _base_cluster(
            CatalogDb("closed_campus", is_template=False, allow_conn=False, app_connect=True),
        )
        with FakePgCatalogConnection("fictional_campus", dbs) as conn:
            with self.assertRaises(fictional_role.Refused) as ctx:
                fictional_role.enable_fictional_role(conn, database="fictional_campus")
            self.assertIn("closed_campus", str(ctx.exception))
            self._assert_no_role_writes(conn)

    def test_closed_nontemplate_database_without_connect_still_refuses_dedicated_cluster_and_names_it(self):
        dbs = _base_cluster(
            CatalogDb("closed_campus", is_template=False, allow_conn=False, app_connect=False),
        )
        with FakePgCatalogConnection("fictional_campus", dbs) as conn:
            with self.assertRaisesRegex(fictional_role.Refused, "dedicated fictional cluster") as ctx:
                fictional_role.enable_fictional_role(conn, database="fictional_campus")
            self.assertIn("closed_campus", str(ctx.exception))
            self._assert_no_role_writes(conn)

    def test_closed_postgres_with_public_connect_refuses_and_names_postgres(self):
        dbs = _base_cluster(postgres_allow_conn=False, postgres_connect=True)
        with FakePgCatalogConnection("fictional_campus", dbs) as conn:
            with self.assertRaisesRegex(fictional_role.Refused, "CONNECT") as ctx:
                fictional_role.enable_fictional_role(conn, database="fictional_campus")
            self.assertIn("postgres", str(ctx.exception))
            self._assert_no_role_writes(conn)

    def test_closed_postgres_without_connect_succeeds(self):
        dbs = _base_cluster(postgres_allow_conn=False, postgres_connect=False)
        with FakePgCatalogConnection("fictional_campus", dbs) as conn:
            fictional_role.enable_fictional_role(conn, database="fictional_campus")
            self.assertIn("ALTER ROLE spine_app LOGIN", conn.committed_writes)

    def test_closed_template1_with_public_connect_refuses_and_names_template1(self):
        dbs = _base_cluster(template1_allow_conn=False, template1_connect=True)
        with FakePgCatalogConnection("fictional_campus", dbs) as conn:
            with self.assertRaisesRegex(fictional_role.Refused, "CONNECT") as ctx:
                fictional_role.enable_fictional_role(conn, database="fictional_campus")
            self.assertIn("template1", str(ctx.exception))
            self._assert_no_role_writes(conn)

    def test_closed_template1_without_connect_succeeds(self):
        dbs = _base_cluster(template1_allow_conn=False, template1_connect=False)
        with FakePgCatalogConnection("fictional_campus", dbs) as conn:
            fictional_role.enable_fictional_role(conn, database="fictional_campus")
            self.assertIn("ALTER ROLE spine_app LOGIN", conn.committed_writes)

    def test_reopened_template0_with_public_connect_refuses_and_names_template0(self):
        dbs = _base_cluster(template0_allow_conn=True, template0_connect=True)
        with FakePgCatalogConnection("fictional_campus", dbs) as conn:
            with self.assertRaisesRegex(fictional_role.Refused, "CONNECT") as ctx:
                fictional_role.enable_fictional_role(conn, database="fictional_campus")
            self.assertIn("template0", str(ctx.exception))
            self._assert_no_role_writes(conn)

    def test_tampered_closed_template0_nontemplate_refuses_and_names_template0(self):
        dbs = _base_cluster(template0_is_template=False, template0_allow_conn=False, template0_connect=False)
        with FakePgCatalogConnection("fictional_campus", dbs) as conn:
            with self.assertRaisesRegex(fictional_role.Refused, "dedicated fictional cluster") as ctx:
                fictional_role.enable_fictional_role(conn, database="fictional_campus")
            self.assertIn("template0", str(ctx.exception))
            self._assert_no_role_writes(conn)

    def test_custom_connectable_template_refuses_and_names_it(self):
        dbs = _base_cluster(
            CatalogDb("custom_tmpl", is_template=True, allow_conn=True, app_connect=False),
        )
        with FakePgCatalogConnection("fictional_campus", dbs) as conn:
            with self.assertRaisesRegex(fictional_role.Refused, "dedicated fictional cluster") as ctx:
                fictional_role.enable_fictional_role(conn, database="fictional_campus")
            self.assertIn("custom_tmpl", str(ctx.exception))
            self._assert_no_role_writes(conn)

    def test_multiple_closed_and_open_unexpected_databases_all_named_sorted(self):
        dbs = _base_cluster(
            CatalogDb("zeta_closed", is_template=False, allow_conn=False, app_connect=True),
            CatalogDb("alpha_open", is_template=False, allow_conn=True, app_connect=False),
        )
        with FakePgCatalogConnection("fictional_campus", dbs) as conn:
            with self.assertRaisesRegex(fictional_role.Refused, "dedicated fictional cluster") as ctx:
                fictional_role.enable_fictional_role(conn, database="fictional_campus")
            self.assertIn("alpha_open, zeta_closed", str(ctx.exception))
            self._assert_no_role_writes(conn)

    def test_multiple_closed_and_open_reachable_stock_databases_all_named_sorted(self):
        dbs = _base_cluster(
            postgres_allow_conn=False,
            postgres_connect=True,
            template1_allow_conn=True,
            template1_connect=True,
        )
        with FakePgCatalogConnection("fictional_campus", dbs) as conn:
            with self.assertRaisesRegex(fictional_role.Refused, "CONNECT") as ctx:
                fictional_role.enable_fictional_role(conn, database="fictional_campus")
            self.assertIn("postgres, template1", str(ctx.exception))
            self._assert_no_role_writes(conn)

    def test_clean_dedicated_cluster_with_rdsadmin_open_or_closed_succeeds(self):
        for rds_open in (True, False):
            with self.subTest(rds_open=rds_open):
                dbs = _base_cluster(
                    CatalogDb("rdsadmin", owner="rdsadmin", is_template=False, allow_conn=rds_open, app_connect=False),
                )
                with FakePgCatalogConnection("fictional_campus", dbs) as conn:
                    fictional_role.enable_fictional_role(conn, database="fictional_campus")
                    self.assertIn("ALTER ROLE spine_app LOGIN", conn.committed_writes)

    def test_rdsadmin_with_app_connect_refuses_even_when_closed(self):
        dbs = _base_cluster(
            CatalogDb("rdsadmin", owner="rdsadmin", is_template=False, allow_conn=False, app_connect=True),
        )
        with FakePgCatalogConnection("fictional_campus", dbs) as conn:
            with self.assertRaisesRegex(fictional_role.Refused, "CONNECT") as ctx:
                fictional_role.enable_fictional_role(conn, database="fictional_campus")
            self.assertIn("rdsadmin", str(ctx.exception))
            self._assert_no_role_writes(conn)

    def test_fake_closed_rdsadmin_owned_by_non_rdsadmin_refuses_and_names_it(self):
        dbs = _base_cluster(
            CatalogDb("rdsadmin", owner="postgres", is_template=False, allow_conn=False, app_connect=False),
        )
        with FakePgCatalogConnection("fictional_campus", dbs) as conn:
            with self.assertRaisesRegex(fictional_role.Refused, "dedicated fictional cluster") as ctx:
                fictional_role.enable_fictional_role(conn, database="fictional_campus")
            self.assertIn("rdsadmin", str(ctx.exception))
            self._assert_no_role_writes(conn)

    def test_cli_exits_2_and_names_closed_database_on_stderr(self):
        dbs = _base_cluster(
            CatalogDb("closed_campus", is_template=False, allow_conn=False, app_connect=True),
        )
        fake_conn = FakePgCatalogConnection("fictional_campus", dbs)
        with (
            patch.dict(os.environ, {"SPINE_MIGRATE_DATABASE_URL": "fictional owner dsn"}, clear=True),
            patch.object(fictional_role.psycopg, "connect", return_value=fake_conn),
            contextlib.redirect_stderr(io.StringIO()) as err,
        ):
            rc = fictional_role.main(["--database", "fictional_campus"])
        self.assertEqual(rc, 2)
        self.assertIn("closed_campus", err.getvalue())
        self.assertNotIn("fictional owner dsn", err.getvalue())
        self._assert_no_role_writes(fake_conn)


if __name__ == "__main__":
    unittest.main()
