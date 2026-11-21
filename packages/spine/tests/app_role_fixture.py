"""Isolated fictional direct-login fixture for the production app boundary.

Only test classes that already own a db_util database call this helper. The
owner DSN remains available to seed and inspect the class's database.
"""

import psycopg
from psycopg import sql

from packages.spine.tests import db_util


APP_DSN = (f"postgresql://spine_app:fictional-app@127.0.0.1:"
           f"{db_util.PORT}/postgres")
FOLD_DSN = (f"postgresql://spine_fold:fictional-fold@127.0.0.1:"
            f"{db_util.PORT}/postgres")


def _install_login(case_owner, role: str, password: str, dsn: str) -> str:
    with psycopg.connect(db_util.DSN, autocommit=True) as owner:
        original = owner.execute(
            "SELECT rolcanlogin, rolpassword FROM pg_catalog.pg_authid "
            "WHERE rolname = %s", (role,)).fetchone()
    if original is None:
        raise AssertionError(f"migration did not create {role}")

    def restore():
        login, password = original
        # Class cleanups run after tearDownClass, which may drop `postgres`.
        # Roles are cluster-wide; the fixture's template1 admin connection
        # survives that database reset and preserves the original posture.
        with db_util._admin() as owner:
            owner.execute(sql.SQL("ALTER ROLE {} {} PASSWORD {}")
                          .format(sql.Identifier(role),
                                  sql.SQL("LOGIN" if login else "NOLOGIN"),
                                  sql.Literal(password)))

    # Register before changing cluster state, including when setup raises.
    if isinstance(case_owner, type):
        case_owner.addClassCleanup(restore)
    else:
        case_owner.addCleanup(restore)
    with psycopg.connect(db_util.DSN, autocommit=True) as owner:
        owner.execute(sql.SQL("ALTER ROLE {} LOGIN PASSWORD {}")
                      .format(sql.Identifier(role), sql.Literal(password)))
    return dsn


def install_app_login(case_owner) -> str:
    """Enable a fictional direct app LOGIN and restore its prior posture."""
    return _install_login(case_owner, "spine_app", "fictional-app", APP_DSN)


def install_fold_login(case_owner) -> str:
    """Enable a fictional direct fold LOGIN and restore its prior posture."""
    return _install_login(case_owner, "spine_fold", "fictional-fold", FOLD_DSN)
