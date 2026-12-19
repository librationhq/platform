"""Enable the runtime login on the dedicated fictional PostgreSQL deployment."""
from __future__ import annotations

import argparse
import importlib.util
import os
from pathlib import Path
import sys

import psycopg


def _load_migrate():
    spec = importlib.util.spec_from_file_location(
        "_libration_infra_migrate", Path(__file__).resolve().with_name("migrate.py")
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


_migrate = _load_migrate()


FICTIONAL_TENANT = "00000000-0000-4000-8000-000000000001"


class Refused(ValueError):
    """The owner could not establish a safe fictional target."""


def enable_fictional_role(conn, *, database):
    """Keep the fictional role and reader-grant transition in one transaction."""
    status = getattr(getattr(conn, "info", None), "transaction_status", None)
    if isinstance(status, psycopg.pq.TransactionStatus) and status is not psycopg.pq.TransactionStatus.IDLE:
        raise Refused("enable_fictional_role must start on an idle connection")
    with conn.transaction():
        if not conn.execute("""
            SELECT current_database() = %s AND current_user = session_user
               AND current_user <> 'spine_app'
               AND pg_get_userbyid(relowner) = current_user
              FROM pg_class WHERE oid = 'spine.tenants'::regclass
        """, (database,)).fetchone()[0]:
            raise Refused("the connection must be the schema owner of the named fictional database")
        # Dedicated-cluster boundary: only the named fictional database, the
        # stock empty `postgres` maintenance database, stock template0/template1
        # (or non-connectable templates), and RDS's protected `rdsadmin` may exist.
        if not conn.execute("""
            SELECT NOT EXISTS (
                SELECT FROM pg_database
                 WHERE datallowconn
                   AND datname NOT IN (current_database(), 'postgres')
                   AND NOT (datistemplate AND datname IN ('template0', 'template1'))
                   AND NOT (datname = 'rdsadmin' AND pg_get_userbyid(datdba) = 'rdsadmin')
            )
        """).fetchone()[0]:
            raise Refused("spine_app LOGIN requires a dedicated fictional cluster")
        # Confine spine_app to the named fictional database: refuse while
        # spine_app can CONNECT to any other database except non-connectable
        # templates (`template0`, test templates), including closed
        # non-template databases that retain PostgreSQL's default PUBLIC CONNECT
        # grant and could expose data if reopened later.
        reachable_other_dbs = conn.execute("""
            SELECT COALESCE(array_agg(datname::text ORDER BY datname), ARRAY[]::text[])
              FROM pg_database
             WHERE (datallowconn OR NOT datistemplate)
               AND datname <> current_database()
               AND has_database_privilege('spine_app', oid, 'CONNECT')
        """).fetchone()[0]
        if reachable_other_dbs:
            if isinstance(reachable_other_dbs, str):
                formatted_dbs = _migrate.shown(reachable_other_dbs)
            else:
                formatted_dbs = ", ".join(_migrate.shown(name) for name in reachable_other_dbs)
            raise Refused(
                f"spine_app must not hold CONNECT on other databases ({formatted_dbs}); "
                "revoke CONNECT from PUBLIC and spine_app on those databases first"
            )
        conn.execute("LOCK TABLE spine.tenants IN ACCESS EXCLUSIVE MODE")
        if not conn.execute("""
            SELECT relrowsecurity AND relforcerowsecurity
              FROM pg_class WHERE oid = 'spine.tenants'::regclass
        """).fetchone()[0]:
            raise Refused("spine.tenants must have FORCE ROW LEVEL SECURITY enabled")
        # Under PostgreSQL, SET LOCAL row_security = off cannot bypass FORCE RLS
        # for a non-superuser NOBYPASSRLS table owner (such as AWS RDS PG 18
        # spine_master). Transactional NO FORCE under ACCESS EXCLUSIVE lock lets
        # the owner inspect every row of spine.tenants and restores FORCE RLS
        # atomically on commit or rollback.
        conn.execute("ALTER TABLE spine.tenants NO FORCE ROW LEVEL SECURITY")
        if not conn.execute("""
            SELECT count(*) = 1 AND bool_and(tenant_id = %s AND synthetic) FROM spine.tenants
        """, (FICTIONAL_TENANT,)).fetchone()[0]:
            raise Refused("the database must contain only the seeded synthetic campus")
        conn.execute("ALTER TABLE spine.tenants FORCE ROW LEVEL SECURITY")
        if not conn.execute("""
            SELECT relrowsecurity AND relforcerowsecurity
              FROM pg_class WHERE oid = 'spine.tenants'::regclass
        """).fetchone()[0]:
            raise Refused("spine.tenants must retain FORCE ROW LEVEL SECURITY")
        if not conn.execute("""
            SELECT EXISTS (
                SELECT FROM pg_roles AS app
                 WHERE rolname = 'spine_app'
                   AND NOT (rolsuper OR rolbypassrls OR rolcreatedb OR rolcreaterole OR rolreplication)
                   AND NOT EXISTS (
                       SELECT FROM pg_class AS relation
                        JOIN pg_namespace AS schema ON schema.oid = relation.relnamespace
                        WHERE relation.relowner = app.oid
                          AND schema.nspname IN ('spine', 'console', 'graph', 'intake_meta')
                   )
                   AND NOT EXISTS (
                       SELECT FROM pg_auth_members
                        WHERE member = app.oid
                          AND roleid <> 'spine_console_reader'::regrole
                   )
                   AND NOT EXISTS (
                       SELECT FROM pg_auth_members
                        WHERE roleid = 'spine_app'::regrole
                          AND member <> current_user::regrole
                   )
            )
        """).fetchone()[0]:
            raise Refused("spine_app must keep its non-owner RLS-bound role attributes")

        conn.execute("ALTER ROLE spine_app LOGIN")
        conn.execute("GRANT spine_console_reader TO spine_app WITH SET TRUE, INHERIT FALSE")
        conn.execute("REVOKE spine_console_reader FROM CURRENT_USER")
        if not conn.execute("""
            SELECT count(*) FILTER (WHERE set_option OR inherit_option) = 1
               AND count(*) FILTER (WHERE member = 'spine_app'::regrole) = 1
               AND bool_and(
                   (
                       member = 'spine_app'::regrole
                       AND set_option
                       AND NOT inherit_option
                       AND NOT admin_option
                   )
                   OR (
                       member = current_user::regrole
                       AND admin_option
                       AND NOT set_option
                       AND NOT inherit_option
                   )
               )
              FROM pg_auth_members
             WHERE roleid = 'spine_console_reader'::regrole
        """).fetchone()[0]:
            raise Refused("the reader must have one SET-only grant to spine_app")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", required=True, help="database on the dedicated fictional cluster")
    args = parser.parse_args(argv)
    owner_dsn = os.environ.get("SPINE_MIGRATE_DATABASE_URL")
    if not owner_dsn:
        print("fictional role refused: SPINE_MIGRATE_DATABASE_URL is unset", file=sys.stderr)
        return 2
    try:
        scrubbed_pg = _migrate.prepare_pg_env(owner_dsn, os.environ)
    except ValueError as exc:
        print(f"fictional role refused: {_migrate.shown(str(exc))}", file=sys.stderr)
        return 2
    saved_env = {
        key: value
        for key, value in os.environ.items()
        if key.startswith("PG") or key == "SPINE_MIGRATE_DATABASE_URL"
    }
    try:
        for key in list(os.environ):
            if key.startswith("PG"):
                os.environ.pop(key, None)
        os.environ.pop("SPINE_MIGRATE_DATABASE_URL", None)
        os.environ.update(scrubbed_pg)
        connect_kwargs = {} if "PGCONNECT_TIMEOUT" in scrubbed_pg else {"connect_timeout": 10}
        with psycopg.connect("", **connect_kwargs) as conn:
            enable_fictional_role(conn, database=args.database)
    except Refused as exc:
        print(f"fictional role refused: {_migrate.shown(str(exc))}", file=sys.stderr)
        return 2
    except (psycopg.Error, ValueError):
        print("fictional role refused: the owner connection or database verification failed", file=sys.stderr)
        return 2
    finally:
        for key in list(os.environ):
            if key.startswith("PG"):
                os.environ.pop(key, None)
        os.environ.update(saved_env)
    print("The fictional spine_app login and reader grant are enabled.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
