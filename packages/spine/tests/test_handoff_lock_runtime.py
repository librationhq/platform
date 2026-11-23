"""Actual app/fold sockets at the narrow handoff table-lock boundary."""

import unittest

import psycopg

from packages.spine import worker
from packages.spine.runtime_identity import (
    AppConnectionRefused, open_app_connection)
from packages.spine.tests import db_util
from packages.spine.tests.app_role_fixture import (
    install_app_login, install_fold_login)
from packages.spine.tests.fold_guard_util import assert_guard_census


T = db_util.TENANT
OTHER = "00000000-0000-4000-8000-000000000902"
LOCK = "SELECT spine_guard.lock_handoff_tenants(%s::uuid)"


class HandoffLockRuntime(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.app_dsn = install_app_login(cls)
        cls.fold_dsn = install_fold_login(cls)

    def test_actual_app_uses_only_the_tenant_checked_helper(self):
        with open_app_connection(self.app_dsn, T) as app:
            self.assertEqual(app.execute(
                "SELECT session_user, current_user").fetchone(),
                ("spine_app", "spine_app"))
            self.assertIs(app.execute(
                "SELECT pg_catalog.has_table_privilege("
                "current_user, 'spine.tenants', 'MAINTAIN')").fetchone()[0],
                False)
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                with app.transaction():
                    app.execute("LOCK TABLE spine.tenants IN SHARE MODE")
            with app.transaction():
                app.execute(LOCK, (T,))

    def test_helper_refuses_null_unset_and_mismatched_context(self):
        with psycopg.connect(self.app_dsn, autocommit=True) as app:
            self.assertEqual(app.execute(
                "SELECT session_user, current_user").fetchone(),
                ("spine_app", "spine_app"))
            for tenant in (None, T):
                with self.subTest(context="unset", tenant=tenant):
                    with self.assertRaisesRegex(psycopg.Error,
                                                "eh_tenant_context"):
                        with app.transaction():
                            app.execute(LOCK, (tenant,))
            app.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            for tenant in (None, OTHER):
                with self.subTest(context="bound", tenant=tenant):
                    with self.assertRaisesRegex(psycopg.Error,
                                                "eh_tenant_context"):
                        with app.transaction():
                            app.execute(LOCK, (tenant,))

    def test_fold_cannot_execute_the_app_lock_helper(self):
        with psycopg.connect(self.fold_dsn, autocommit=True) as fold:
            fold.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            self.assertEqual(fold.execute(
                "SELECT session_user, current_user").fetchone(),
                ("spine_fold", "spine_fold"))
            self.assertIs(fold.execute(
                "SELECT pg_catalog.has_table_privilege("
                "current_user, 'spine.tenants', 'MAINTAIN')").fetchone()[0],
                False)
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                with fold.transaction():
                    fold.execute(LOCK, (T,))

    def test_socket_admission_refuses_helper_and_maintain_grant_drift(self):
        def mutate(*statements):
            # Administrator-only bad-restore fixture. Its DDL guard
            # suspension is transaction-local and never reaches runtime.
            with psycopg.connect(db_util.DSN) as owner:
                owner.execute("SET LOCAL event_triggers=off")
                for statement in statements:
                    owner.execute(statement)

        def restore():
            mutate(
                "GRANT EXECUTE ON FUNCTION "
                "spine_guard.lock_handoff_tenants(uuid) TO spine_app",
                "REVOKE EXECUTE ON FUNCTION "
                "spine_guard.lock_handoff_tenants(uuid) FROM spine_fold",
                "REVOKE MAINTAIN ON spine.tenants FROM spine_app")
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                assert_guard_census(owner)

        self.addCleanup(restore)
        mutate("REVOKE EXECUTE ON FUNCTION "
               "spine_guard.lock_handoff_tenants(uuid) FROM spine_app")
        with self.assertRaisesRegex(AppConnectionRefused,
                                    "handoff lock helper"):
            open_app_connection(self.app_dsn, T)

        mutate("GRANT EXECUTE ON FUNCTION "
               "spine_guard.lock_handoff_tenants(uuid) TO spine_app",
               "GRANT EXECUTE ON FUNCTION "
               "spine_guard.lock_handoff_tenants(uuid) TO spine_fold")
        with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                    "handoff lock helper"):
            worker._connect_fold(self.fold_dsn, T)

        mutate("REVOKE EXECUTE ON FUNCTION "
               "spine_guard.lock_handoff_tenants(uuid) FROM spine_fold",
               "GRANT MAINTAIN ON spine.tenants TO spine_app")
        with self.assertRaisesRegex(AppConnectionRefused,
                                    "handoff lock helper"):
            open_app_connection(self.app_dsn, T)

    def test_lock_owner_login_drift_refuses_the_handoff_not_the_socket(self):
        """~~socket admission refuses lock owner login drift~~ MOVED by #482
        C2 (2026-11-23): the helper's owner is the governed handoff's
        component. Its drift refuses the handoff where the helper is used,
        with the drifted column named; the application socket is admitted,
        so a member's report is still taken (test_handoff_lock_drift drives
        the doors and the beat)."""
        from packages.spine.triage import handoff

        def restore():
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                owner.execute("ALTER ROLE spine_handoff_lock NOLOGIN")
                assert_guard_census(owner)

        self.addCleanup(restore)
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            owner.execute("ALTER ROLE spine_handoff_lock LOGIN")
        with open_app_connection(self.app_dsn, T) as app:
            with self.assertRaisesRegex(handoff.HandoffRefused,
                                        r"handoff lock helper.*owner_login"):
                with app.transaction(), app.cursor() as cur:
                    handoff._lock_tenants(cur, T)

    def test_socket_admission_refuses_lock_owner_membership_drift(self):
        def restore():
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                owner.execute("REVOKE spine_handoff_lock FROM spine_app")
                owner.execute("REVOKE spine_handoff_lock FROM spine_fold")
                assert_guard_census(owner)

        self.addCleanup(restore)
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            owner.execute("GRANT spine_handoff_lock TO spine_app "
                          "WITH INHERIT FALSE, SET FALSE")
        with self.assertRaises(AppConnectionRefused):
            open_app_connection(self.app_dsn, T)
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            owner.execute("REVOKE spine_handoff_lock FROM spine_app")
            owner.execute("GRANT spine_handoff_lock TO spine_fold "
                          "WITH INHERIT FALSE, SET FALSE")
        with self.assertRaises(worker.FoldConnectionRefused):
            worker._connect_fold(self.fold_dsn, T)

    def test_helper_share_lock_lasts_to_commit_or_rollback(self):
        class Rollback(Exception):
            pass

        with open_app_connection(self.app_dsn, T) as app, \
                psycopg.connect(db_util.DSN, autocommit=True) as owner:
            for rollback in (False, True):
                with self.subTest(rollback=rollback):
                    try:
                        with app.transaction():
                            app.execute(LOCK, (T,))
                            with self.assertRaises(psycopg.errors.LockNotAvailable):
                                with owner.transaction():
                                    owner.execute(
                                        "LOCK TABLE spine.tenants "
                                        "IN ROW EXCLUSIVE MODE NOWAIT")
                            if rollback:
                                raise Rollback()
                    except Rollback:
                        pass
                    with owner.transaction():
                        owner.execute("LOCK TABLE spine.tenants "
                                      "IN ROW EXCLUSIVE MODE NOWAIT")


if __name__ == "__main__":
    unittest.main()
