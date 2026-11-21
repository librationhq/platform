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
    with conn.transaction():
        if not conn.execute("""
            SELECT current_database() = %s AND current_user = session_user
               AND current_user <> 'spine_app'
               AND pg_get_userbyid(relowner) = current_user
              FROM pg_class WHERE oid = 'spine.tenants'::regclass
        """, (database,)).fetchone()[0]:
            raise Refused("the connection must be the schema owner of the named fictional database")
        # postgres is the stock maintenance database on a dedicated cluster.
        # RDS's protected maintenance database is owned by its internal role.
        if not conn.execute("""
            SELECT NOT EXISTS (
                SELECT FROM pg_database
                 WHERE NOT datistemplate
                   AND datname NOT IN (current_database(), 'postgres')
                   AND NOT (datname = 'rdsadmin' AND pg_get_userbyid(datdba) = 'rdsadmin')
            )
        """).fetchone()[0]:
            raise Refused("spine_app LOGIN requires a dedicated fictional cluster")
        # PostgreSQL refuses the aggregate if FORCE RLS would hide any rows.
        conn.execute("SET LOCAL row_security = off")
        conn.execute("LOCK TABLE spine.tenants IN SHARE MODE")
        if not conn.execute("""
            SELECT count(*) = 1 AND bool_and(tenant_id = %s AND synthetic) FROM spine.tenants
        """, (FICTIONAL_TENANT,)).fetchone()[0]:
            raise Refused("the database must contain only the seeded synthetic campus")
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
            )
        """).fetchone()[0]:
            raise Refused("spine_app must keep its non-owner RLS-bound role attributes")

        conn.execute("ALTER ROLE spine_app LOGIN")
        conn.execute("GRANT spine_console_reader TO spine_app WITH SET TRUE, INHERIT FALSE")
        conn.execute("REVOKE spine_console_reader FROM CURRENT_USER")
        if not conn.execute("""
            SELECT count(*) = 1 AND bool_and(
                member = 'spine_app'::regrole AND set_option AND NOT inherit_option AND NOT admin_option
            ) FROM pg_auth_members WHERE roleid = 'spine_console_reader'::regrole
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
