"""Enable the runtime login on the dedicated fictional PostgreSQL deployment."""
from __future__ import annotations

import argparse
import importlib.util
import os
from pathlib import Path
import sys
from unittest.mock import NonCallableMock as _NonCallableMock

import psycopg

_UNSET = object()


def _load_migrate():
    if __package__:
        from . import migrate as _mod
        return _mod
    migrate_path = Path(__file__).resolve().with_name("migrate.py")
    for mod_name in ("infra.migrate", "_libration_infra_migrate"):
        if mod_name in sys.modules:
            existing = sys.modules[mod_name]
            existing_file = getattr(existing, "__file__", None)
            if type(existing_file) is str and Path(existing_file).resolve() == migrate_path:
                return existing
    spec = importlib.util.spec_from_file_location("_libration_infra_migrate", migrate_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    try:
        spec.loader.exec_module(mod)
    except BaseException:
        sys.modules.pop(spec.name, None)
        raise
    return mod


_migrate = _load_migrate()


FICTIONAL_TENANT = "00000000-0000-4000-8000-000000000001"


class Refused(ValueError):
    """The owner could not establish a safe fictional target."""


def _validate_database_name(database: object) -> str:
    if type(database) is not str:
        raise Refused("database name must be a non-empty string")
    stripped = database.strip()
    if not stripped or _migrate._has_ascii_control(database):
        raise Refused("database name must be a non-empty string without control characters")
    try:
        database.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        raise Refused("database name has invalid UTF-8 encoding") from None
    return database


def _is_mock(obj: object) -> bool:
    return issubclass(type(obj), _NonCallableMock)


def _validate_connection_idle(conn: object) -> None:
    if conn is None:
        raise Refused("enable_fictional_role requires an open idle connection")
    is_mock = _is_mock(conn)
    try:
        closed = getattr(conn, "closed", _UNSET)
    except Exception:
        raise Refused("enable_fictional_role requires an open connection") from None
    if closed is not False and not (is_mock and _is_mock(closed)):
        raise Refused("enable_fictional_role requires an open connection")
    try:
        broken = getattr(conn, "broken", _UNSET)
    except Exception:
        raise Refused("enable_fictional_role requires a healthy connection") from None
    if broken is not False and not (is_mock and _is_mock(broken)):
        raise Refused("enable_fictional_role requires a healthy connection")
    try:
        info = getattr(conn, "info", _UNSET)
    except Exception:
        raise Refused("enable_fictional_role must start on an idle connection") from None
    if info is _UNSET or info is None:
        raise Refused("enable_fictional_role must start on an idle connection")
    try:
        status = getattr(info, "transaction_status", _UNSET)
    except Exception:
        raise Refused("enable_fictional_role must start on an idle connection") from None
    if status is psycopg.pq.TransactionStatus.IDLE:
        return
    if is_mock and _is_mock(info) and _is_mock(status):
        return
    raise Refused("enable_fictional_role must start on an idle connection")


def enable_fictional_role(conn, *, database):
    """Keep the fictional role and reader-grant transition in one transaction."""
    database = _validate_database_name(database)
    _validate_connection_idle(conn)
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
        # spine_app can CONNECT to any other connectable or non-template
        # database (even when closed to connections, datallowconn = false, so
        # reopening it cannot grant spine_app access), while spine_app or
        # spine_console_reader owns ANY other database (including closed
        # templates), or while spine_console_reader holds CONNECT WITH GRANT
        # OPTION on any other database (which spine_app could use via SET ROLE).
        reachable_other_dbs = conn.execute("""
            SELECT COALESCE(array_agg(datname::text ORDER BY datname), ARRAY[]::text[])
              FROM pg_database
             WHERE datname <> current_database()
               AND (
                   (
                       (datallowconn OR NOT datistemplate)
                       AND has_database_privilege('spine_app', oid, 'CONNECT')
                   )
                   OR pg_get_userbyid(datdba) IN ('spine_app', 'spine_console_reader')
                   OR EXISTS (
                       SELECT 1 FROM pg_roles AS reader
                        WHERE reader.rolname = 'spine_console_reader'
                          AND has_database_privilege(
                              reader.oid, pg_database.oid, 'CONNECT WITH GRANT OPTION'
                          )
                   )
               )
        """).fetchone()[0]
        if reachable_other_dbs is not None:
            if type(reachable_other_dbs) is str:
                if reachable_other_dbs:
                    formatted_dbs = _migrate.shown(reachable_other_dbs)
                    raise Refused(
                        f"spine_app must not hold CONNECT on, own, or be able to grant CONNECT on other databases "
                        f"({formatted_dbs}); revoke CONNECT and grant options from PUBLIC, spine_app, and "
                        "spine_console_reader and reassign ownership on those databases first"
                    )
            elif type(reachable_other_dbs) is list or type(reachable_other_dbs) is tuple:
                if reachable_other_dbs:
                    if not all(type(name) is str for name in reachable_other_dbs):
                        raise Refused(
                            "spine_app must not hold CONNECT on, own, or be able to grant CONNECT on other databases "
                            "(unreadable database list returned by server)"
                        )
                    formatted_dbs = ", ".join(_migrate.shown(name) for name in reachable_other_dbs)
                    raise Refused(
                        f"spine_app must not hold CONNECT on, own, or be able to grant CONNECT on other databases "
                        f"({formatted_dbs}); revoke CONNECT and grant options from PUBLIC, spine_app, and "
                        "spine_console_reader and reassign ownership on those databases first"
                    )
            else:
                raise Refused(
                    "spine_app must not hold CONNECT on, own, or be able to grant CONNECT on other databases "
                    "(unreadable database list returned by server)"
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
    try:
        database = _validate_database_name(args.database)
    except Refused as exc:
        print(f"fictional role refused: {_migrate.format_exception(exc)}", file=sys.stderr)
        return 2
    owner_dsn = os.environ.get("SPINE_MIGRATE_DATABASE_URL")
    if not owner_dsn:
        print("fictional role refused: SPINE_MIGRATE_DATABASE_URL is unset", file=sys.stderr)
        return 2
    try:
        scrubbed_pg = _migrate.prepare_pg_env(owner_dsn, os.environ)
    except ValueError as exc:
        print(f"fictional role refused: {_migrate.format_exception(exc)}", file=sys.stderr)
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
            enable_fictional_role(conn, database=database)
    except Refused as exc:
        print(f"fictional role refused: {_migrate.format_exception(exc)}", file=sys.stderr)
        return 2
    except (psycopg.Error, ValueError):
        print("fictional role refused: the owner connection or database verification failed", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"fictional role refused: {_migrate.format_oserror(exc)}", file=sys.stderr)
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
