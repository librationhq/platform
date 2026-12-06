"""Enable the runtime login on the dedicated fictional PostgreSQL deployment."""
from __future__ import annotations

import argparse
import os
import sys

import psycopg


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
        # Non-template databases closed to connections (`NOT datallowconn`) are
        # still part of the cluster and must not be skipped.
        unexpected_other_dbs = conn.execute("""
            SELECT COALESCE(string_agg(datname, ', ' ORDER BY datname), '')
              FROM pg_database
             WHERE (datallowconn OR NOT datistemplate)
               AND datname NOT IN (current_database(), 'postgres')
               AND NOT (datistemplate AND datname IN ('template0', 'template1'))
               AND NOT (datname = 'rdsadmin' AND pg_get_userbyid(datdba) = 'rdsadmin')
        """).fetchone()[0]
        if unexpected_other_dbs:
            raise Refused(
                f"spine_app LOGIN requires a dedicated fictional cluster "
                f"(unexpected databases: {unexpected_other_dbs})"
            )
        # Confine spine_app to the named fictional database: refuse while
        # spine_app holds CONNECT on any other connectable database, any
        # non-template database (even if closed to connections), or template1
        # (even if closed to connections), including via PostgreSQL's default
        # PUBLIC CONNECT grant.
        reachable_other_dbs = conn.execute("""
            SELECT COALESCE(string_agg(datname, ', ' ORDER BY datname), '')
              FROM pg_database
             WHERE (datallowconn OR NOT datistemplate OR datname = 'template1')
               AND datname <> current_database()
               AND has_database_privilege('spine_app', oid, 'CONNECT')
        """).fetchone()[0]
        if reachable_other_dbs:
            raise Refused(
                f"spine_app must not hold CONNECT on other databases ({reachable_other_dbs}); "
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
        with psycopg.connect(owner_dsn, connect_timeout=10) as conn:
            enable_fictional_role(conn, database=args.database)
    except Refused as exc:
        print(f"fictional role refused: {exc}", file=sys.stderr)
        return 2
    except (psycopg.Error, ValueError):
        print("fictional role refused: the owner connection or database verification failed", file=sys.stderr)
        return 2
    print("The fictional spine_app login and reader grant are enabled.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
