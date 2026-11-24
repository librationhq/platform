"""The heartbeat's distinct fold credential and paired reconnection."""

import os
import pathlib
import importlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg import sql  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.console.queue import read_queue  # noqa: E402
from packages.spine.runtime_identity import (  # noqa: E402
    AppConnectionRefused, ConsoleReaderRefused)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.app_role_fixture import (  # noqa: E402
    install_app_login, install_fold_login)
from packages.spine.tests.fold_guard_util import assert_guard_census  # noqa: E402


FOLD_DSN = (f"postgresql://spine_fold:fictional-fold@127.0.0.1:"
            f"{db_util.PORT}/postgres")
# ClosedConfiguration and PairedReconnect mock every socket and open no
# database; they pass this fictional tenant id as a plain value, so they
# do not name db_util inside their bodies (test_suite_integrity's lexical
# DB-touching rule).
MOCKED_TENANT = db_util.TENANT


class FoldIdentity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.app_dsn = install_app_login(cls)
        cls.fold_dsn = install_fold_login(cls)

    def test_direct_fold_login_has_the_expected_database_identity(self):
        with worker._connect_fold(FOLD_DSN, db_util.TENANT) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT session_user, current_user, "
                            "spine.current_tenant()::text")
                self.assertEqual(cur.fetchone(),
                                 ("spine_fold", "spine_fold", db_util.TENANT))

    def test_admin_dsn_cannot_stand_in_for_fold_authority(self):
        with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                    "fold connection refused"):
            worker._connect_fold(db_util.DSN, db_util.TENANT)

    def test_admin_or_fold_dsn_cannot_stand_in_for_app_authority(self):
        for wrong in (db_util.DSN, FOLD_DSN):
            with self.subTest(wrong=wrong.split("@", 1)[0]):
                with self.assertRaisesRegex(AppConnectionRefused,
                                            "app connection refused"):
                    worker._connect(wrong, db_util.TENANT)
        with worker._connect(self.app_dsn, db_util.TENANT) as app:
            self.assertEqual(app.execute(
                "SELECT session_user, current_user, "
                "spine.current_tenant()::text").fetchone(),
                ("spine_app", "spine_app", db_util.TENANT))

    def test_changed_tenant_context_refuses_and_closes_each_real_socket(self):
        real_connect = psycopg.connect
        setters = "SELECT pg_catalog.set_config('app.tenant_id', %s, false)"
        # #482 G1: the fold's socket sets its campus and its pinned path in
        # one statement; the campus is its first parameter
        fold_setters = ("SELECT pg_catalog.set_config('app.tenant_id', %s, "
                        "false), pg_catalog.set_config('search_path', %s, "
                        "false)")
        for connector, dsn, refusal in (
                (worker._connect, self.app_dsn, AppConnectionRefused),
                (worker._connect_fold, self.fold_dsn,
                 worker.FoldConnectionRefused)):
            contexts = [(db_util.TENANT, value) for value in (
                None, "", "unreadable-tenant",
                "00000000-0000-4000-8000-000000000002")]
            # ~~The parsed value matches here, but the raw declaration does
            # not. A resolved-only check must not admit this connection.~~
            # #482 G3 (2026-11-24): the same campus id in another case IS
            # the same campus (compared as UUIDs; every SQL read of the
            # setting casts it to uuid): test_raw_and_resolved_... below
            # admits it. A raw declaration that is another id still refuses.
            for intended, replacement in contexts:
                with self.subTest(role=refusal.__name__, context=replacement):
                    opened = []

                    class ChangedContext(psycopg.Cursor):
                        def execute(cursor, query, params=None, **kwargs):
                            # Change the actual database session setting at
                            # the bind seam; identity results remain real.
                            if query == setters:
                                params = (replacement,)
                            elif query == fold_setters:
                                params = (replacement, params[1])
                            return super().execute(query, params, **kwargs)

                    def connect(*args, **kwargs):
                        conn = real_connect(*args, cursor_factory=ChangedContext,
                                            **kwargs)
                        self.addCleanup(conn.close)
                        opened.append(conn)
                        return conn

                    with mock.patch.object(psycopg, "connect",
                                           side_effect=connect):
                        with self.assertRaisesRegex(refusal, "tenant context"):
                            connector(dsn, intended)
                    self.assertEqual(len(opened), 1)
                    self.assertTrue(opened[0].closed,
                                    "refused credential socket stayed open")

    def test_raw_and_resolved_tenant_are_compared_as_ids_on_each_real_socket(self):  # noqa: E501
        """~~The raw setting alone matches the requested spelling; it cannot
        admit the socket.~~ #482 G3 (2026-11-24): the raw declaration and the
        resolved campus are each compared with the configured campus AS A
        UUID (`tenancy._canonical`). PostgreSQL resolves this valid UUID to
        lower case, and the same campus written in upper case is admitted on
        both sockets (the law's attack of round one, A2: it refused every
        socket and lost her report). Another id still refuses (the case
        above)."""
        requested = "AAAAAAAA-AAAA-4AAA-8AAA-AAAAAAAAAAAA"
        for connector, dsn in ((worker._connect, self.app_dsn),
                               (worker._connect_fold, self.fold_dsn)):
            with self.subTest(socket=connector.__name__):
                with connector(dsn, requested) as conn:
                    self.assertEqual(conn.execute(
                        "SELECT spine.current_tenant()::text").fetchone()[0],
                        requested.lower())

    def test_app_enters_only_the_reduced_console_reader_for_queue_reads(self):
        with worker._connect(self.app_dsn, db_util.TENANT) as app:
            with app.transaction():
                with app.cursor() as cur:
                    cur.execute("SET LOCAL ROLE spine_console_reader")
                    cur.execute("SELECT session_user, current_user")
                    self.assertEqual(cur.fetchone(),
                                     ("spine_app", "spine_console_reader"))
                    cur.execute("SELECT 1 FROM console.queue LIMIT 1")
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                with app.transaction():
                    app.execute("SET LOCAL ROLE spine_console_reader")
                    app.execute("SELECT reporter_ref FROM spine.reports "
                                "LIMIT 1")
            self.assertEqual(app.execute(
                "SELECT session_user, current_user").fetchone(),
                ("spine_app", "spine_app"))

    def test_app_socket_refuses_missing_or_inherited_reader_membership(self):
        def restore():
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                owner.execute("REVOKE spine_console_reader FROM spine_app")
                owner.execute("GRANT spine_console_reader TO spine_app "
                              "WITH ADMIN FALSE, INHERIT FALSE, SET TRUE")

        self.addCleanup(restore)
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            owner.execute("REVOKE spine_console_reader FROM spine_app")
        with self.assertRaisesRegex(AppConnectionRefused,
                                    "effective privilege posture"):
            worker._connect(self.app_dsn, db_util.TENANT)
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            owner.execute("GRANT spine_console_reader TO spine_app "
                          "WITH ADMIN FALSE, INHERIT TRUE, SET TRUE")
        with self.assertRaisesRegex(AppConnectionRefused,
                                    "effective privilege posture"):
            worker._connect(self.app_dsn, db_util.TENANT)

    # #482 D4 (2026-11-22): the reader's exact catalog is checked where the
    # reader is used, not at socket admission. ~~"app socket refuses"~~: a
    # reader drift now leaves the socket admitted and refuses the console
    # read, with its cause named (test_console_reader_drift drives the same
    # through the API: the report is taken, the reads answer 503).
    def _admitted_but_console_read_refused(self, cause):
        with worker._connect(self.app_dsn, db_util.TENANT) as app:
            self.assertEqual(app.execute(
                "SELECT session_user, current_user").fetchone(),
                ("spine_app", "spine_app"))
            with self.assertRaisesRegex(ConsoleReaderRefused, cause):
                read_queue(app, tenant_id=db_util.TENANT)
            self.assertEqual(app.execute(
                "SELECT current_user").fetchone()[0], "spine_app",
                "the refused read left the socket in the reader's role")

    def test_reader_base_table_right_refuses_the_console_read(self):
        def restore():
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                owner.execute("REVOKE SELECT ON spine.reports "
                              "FROM spine_console_reader")

        self.addCleanup(restore)
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            owner.execute("GRANT SELECT ON spine.reports "
                          "TO spine_console_reader")
        self._admitted_but_console_read_refused(
            "console reader relation rights drift")

    def test_reader_role_membership_refuses_the_console_read(self):
        """~~NOT moved by D4~~ MOVED by #482 C1 (2026-11-23). Stage three
        kept a role granted to the reader inside the app socket's closure
        (the app can SET ROLE reader, then SET ROLE that role), and the
        independent check measured what that cost: GRANT pg_monitor TO the
        reader refused every application socket and every report was lost.
        The reader's memberships are its own posture, refused where the
        reader is entered (both console reads) and at 0143's apply; the
        socket is admitted and a report is taken. The app's OWN memberships
        still refuse its socket (test_console_reader_drift).

        #482 E1 (2026-11-24): this case was ~~`spine_console_owner`~~, which
        owns console.queue: a write the login reaches by SET ROLE through
        the reader, so since E1 it refuses the SOCKET
        (test_console_reader_drift.WRITE_REACH_DRIFTS holds it). A
        membership that only widens what the reader reads stays here."""
        def restore():
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                owner.execute("REVOKE pg_read_all_settings "
                              "FROM spine_console_reader")

        self.addCleanup(restore)
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            owner.execute("GRANT pg_read_all_settings TO spine_console_reader "
                          "WITH ADMIN FALSE, INHERIT FALSE, SET TRUE")
        self._admitted_but_console_read_refused(
            r"console reader role posture drift \(membership\)")

    def test_reader_login_posture_refuses_the_console_read(self):
        def restore():
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                owner.execute("ALTER ROLE spine_console_reader NOLOGIN")

        self.addCleanup(restore)
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            owner.execute("ALTER ROLE spine_console_reader LOGIN")
        self._admitted_but_console_read_refused(
            "console reader role posture drift")

    def test_set_role_on_owner_socket_is_not_direct_app_login(self):
        from psycopg.conninfo import make_conninfo
        owner_set_role = make_conninfo(db_util.DSN,
                                       options="-c role=spine_app")
        with self.assertRaisesRegex(AppConnectionRefused,
                                    "app connection refused"):
            worker._connect(owner_set_role, db_util.TENANT)

    def test_privileged_grant_drift_cannot_pass_runtime_app_admission(self):
        """Administrator-only fixture: prove independent effective grants.

        The event guard correctly refuses an ordinary owner GRANT. Here a
        superuser suspends it for one test transaction to model a bad restore;
        runtime admission must still reject the resulting extra right.
        """
        def restore():
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                owner.execute(
                    "REVOKE UPDATE (activated_at) ON spine.tenants "
                    "FROM spine_app")
                assert_guard_census(owner)

        self.addCleanup(restore)  # before any catalog mutation
        with psycopg.connect(db_util.DSN) as owner:
            owner.execute("SET LOCAL event_triggers=off")
            owner.execute(
                "GRANT UPDATE (activated_at) ON spine.tenants TO spine_app")
        with self.assertRaisesRegex(AppConnectionRefused,
                                    "effective column grants"):
            worker._connect(self.app_dsn, db_util.TENANT)

    def test_privileged_grant_drift_cannot_pass_runtime_fold_admission(self):
        """The fold's complete UPDATE set is checked independently too."""
        def restore():
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                owner.execute(
                    "REVOKE UPDATE (literal) ON spine.event_staging "
                    "FROM spine_fold")
                assert_guard_census(owner)

        self.addCleanup(restore)
        with psycopg.connect(db_util.DSN) as owner:
            owner.execute("SET LOCAL event_triggers=off")
            owner.execute(
                "GRANT UPDATE (literal) ON spine.event_staging TO spine_fold")
        with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                    "effective column grants"):
            worker._connect_fold(FOLD_DSN, db_util.TENANT)

    def test_intake_queue_delete_drift_refuses_both_role_admissions(self):
        """Neither runtime may delete from the intake queue (#482 D1;
        ruling 160: a drained row is marked and scrubbed, never deleted).
        A DELETE grant to either role refuses that role's socket."""
        def restore():
            # Administrator-only fixture: restore the intended grant shape
            # with a transaction-local DDL guard suspension, then attest
            # the restored catalog with event triggers enabled again.
            with psycopg.connect(db_util.DSN) as owner:
                owner.execute("SET LOCAL event_triggers=off")
                owner.execute("REVOKE DELETE ON spine.intake_overflow "
                              "FROM spine_app")
                owner.execute("REVOKE DELETE ON spine.intake_overflow "
                              "FROM spine_fold")
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                assert_guard_census(owner)

        self.addCleanup(restore)
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            self.assertEqual(owner.execute(
                "SELECT pg_catalog.has_table_privilege('spine_app', "
                "'spine.intake_overflow', 'DELETE'), "
                "pg_catalog.has_table_privilege('spine_fold', "
                "'spine.intake_overflow', 'DELETE')").fetchone(),
                (False, False))
        worker._connect(self.app_dsn, db_util.TENANT).close()
        with psycopg.connect(db_util.DSN) as owner:
            owner.execute("SET LOCAL event_triggers=off")
            owner.execute("GRANT DELETE ON spine.intake_overflow "
                          "TO spine_app")
        with self.assertRaisesRegex(AppConnectionRefused,
                                    "intake queue DELETE right"):
            worker._connect(self.app_dsn, db_util.TENANT)
        with psycopg.connect(db_util.DSN) as owner:
            owner.execute("SET LOCAL event_triggers=off")
            owner.execute("GRANT DELETE ON spine.intake_overflow "
                          "TO spine_fold")
        with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                    "intake queue DELETE right"):
            worker._connect_fold(FOLD_DSN, db_util.TENANT)

    def test_missing_fold_read_cannot_pass_runtime_admission(self):
        """A bad restore missing a fold read fails before a chain beat."""
        def restore():
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                owner.execute("GRANT SELECT ON spine.chain_state TO spine_fold")
                assert_guard_census(owner)

        self.addCleanup(restore)
        with psycopg.connect(db_util.DSN) as owner:
            owner.execute("SET LOCAL event_triggers=off")
            owner.execute("REVOKE SELECT ON spine.chain_state FROM spine_fold")
        with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                    "effective column grants"):
            worker._connect_fold(FOLD_DSN, db_util.TENANT)

    def test_fold_artifact_shape_reads_are_required_at_socket_admission(self):
        """The events CHECK needs both read-only governed-handoff sources."""
        for relation, column in (("emergency_handoff_artifacts",
                                  "artifact_sha256"),
                                 ("emergency_handoff_revocations",
                                  "reason")):
            with self.subTest(relation=relation, column=column):
                def restore_read(relation=relation, column=column):
                    with psycopg.connect(db_util.DSN) as owner:
                        owner.execute("SET LOCAL event_triggers=off")
                        owner.execute(sql.SQL("GRANT SELECT ({}) ON spine.{} "
                                              "TO spine_fold")
                                      .format(sql.Identifier(column),
                                              sql.Identifier(relation)))
                    with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                        assert_guard_census(owner)

                self.addCleanup(restore_read)  # before a privileged mutation
                with psycopg.connect(db_util.DSN) as owner:
                    owner.execute("SET LOCAL event_triggers=off")
                    owner.execute(sql.SQL("REVOKE SELECT ({}) ON spine.{} "
                                          "FROM spine_fold")
                                  .format(sql.Identifier(column),
                                          sql.Identifier(relation)))
                try:
                    with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                                "effective column grants"):
                        worker._connect_fold(FOLD_DSN, db_util.TENANT)
                finally:
                    restore_read()

    def test_fold_artifact_snapshot_read_refuses_admission(self):
        """The fold's proof check cannot read the artifact snapshot."""
        def restore():
            with psycopg.connect(db_util.DSN) as owner:
                owner.execute("SET LOCAL event_triggers=off")
                owner.execute("REVOKE SELECT (request_snapshot) ON "
                              "spine.emergency_handoff_artifacts "
                              "FROM spine_fold")
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                assert_guard_census(owner)

        self.addCleanup(restore)
        with psycopg.connect(db_util.DSN) as owner:
            owner.execute("SET LOCAL event_triggers=off")
            owner.execute("GRANT SELECT (request_snapshot) ON "
                          "spine.emergency_handoff_artifacts TO spine_fold")
        with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                    "effective column grants"):
            worker._connect_fold(FOLD_DSN, db_util.TENANT)

    def test_fold_artifact_shape_inputs_remain_read_only(self):
        """A bad restore cannot turn a trigger read into fold write authority."""
        def restore():
            with psycopg.connect(db_util.DSN) as owner:
                owner.execute("SET LOCAL event_triggers=off")
                owner.execute("REVOKE UPDATE (reason) ON "
                              "spine.emergency_handoff_revocations "
                              "FROM spine_fold")
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                assert_guard_census(owner)

        self.addCleanup(restore)
        with psycopg.connect(db_util.DSN) as owner:
            owner.execute("SET LOCAL event_triggers=off")
            owner.execute("GRANT UPDATE (reason) ON "
                          "spine.emergency_handoff_revocations TO spine_fold")
        with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                    "effective column grants"):
            worker._connect_fold(FOLD_DSN, db_util.TENANT)

    def test_fold_artifact_read_requires_force_rls(self):
        """An administrator-only RLS drift is caught on the next socket."""
        def restore():
            with psycopg.connect(db_util.DSN) as owner:
                owner.execute("SET LOCAL event_triggers=off")
                owner.execute("ALTER TABLE spine.emergency_handoff_artifacts "
                              "FORCE ROW LEVEL SECURITY")
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                assert_guard_census(owner)

        self.addCleanup(restore)
        with psycopg.connect(db_util.DSN) as owner:
            owner.execute("SET LOCAL event_triggers=off")
            owner.execute("ALTER TABLE spine.emergency_handoff_artifacts "
                          "NO FORCE ROW LEVEL SECURITY")
        with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                    "fold proof read source"):
            worker._connect_fold(FOLD_DSN, db_util.TENANT)

    def test_fold_revocation_read_requires_exact_tenant_policy(self):
        """A permissive true policy cannot widen the fold's selected rows."""
        def restore():
            with psycopg.connect(db_util.DSN) as owner:
                owner.execute("SET LOCAL event_triggers=off")
                owner.execute(
                    "ALTER POLICY tenant_isolation ON "
                    "spine.emergency_handoff_revocations "
                    "USING (tenant_id=spine.current_tenant()) "
                    "WITH CHECK (tenant_id=spine.current_tenant())")
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                assert_guard_census(owner)

        self.addCleanup(restore)
        with psycopg.connect(db_util.DSN) as owner:
            owner.execute("SET LOCAL event_triggers=off")
            owner.execute(
                "ALTER POLICY tenant_isolation ON "
                "spine.emergency_handoff_revocations "
                "USING (true) "
                "WITH CHECK (tenant_id=spine.current_tenant())")
        with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                    "fold proof read source"):
            worker._connect_fold(FOLD_DSN, db_util.TENANT)

    def test_fold_artifact_shape_body_drift_refuses_admission(self):
        """A same-OID replacement cannot expand the CHECK's read or result."""
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            original = owner.execute(
                "SELECT pg_catalog.pg_get_functiondef("
                "'spine.eh_artifact_shape(uuid,uuid,text,jsonb)'::regprocedure)"
            ).fetchone()[0]

        def restore():
            with psycopg.connect(db_util.DSN) as owner:
                owner.execute("SET LOCAL event_triggers=off")
                owner.execute(original)
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                assert_guard_census(owner)

        self.addCleanup(restore)
        with psycopg.connect(db_util.DSN) as owner:
            owner.execute("SET LOCAL event_triggers=off")
            owner.execute(
                "CREATE OR REPLACE FUNCTION spine.eh_artifact_shape("
                "t uuid,c uuid,l text,j jsonb) RETURNS boolean "
                "LANGUAGE plpgsql AS $$ BEGIN RETURN true; END $$")
        with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                    "fold artifact-shape caller"):
            worker._connect_fold(FOLD_DSN, db_util.TENANT)

    def test_fold_artifact_event_check_binding_refuses_admission(self):
        """A valid but inert CHECK cannot stand in for artifact validation."""
        def restore():
            with psycopg.connect(db_util.DSN) as owner:
                owner.execute("SET LOCAL event_triggers=off")
                owner.execute("ALTER TABLE spine.events DROP CONSTRAINT "
                              "eh_artifact_event_shape")
                owner.execute(
                    "ALTER TABLE spine.events ADD CONSTRAINT "
                    "eh_artifact_event_shape CHECK ("
                    "spine.eh_artifact_shape(tenant_id,card_id,literal,payload))")
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                assert_guard_census(owner)

        self.addCleanup(restore)
        with psycopg.connect(db_util.DSN) as owner:
            owner.execute("SET LOCAL event_triggers=off")
            owner.execute("ALTER TABLE spine.events DROP CONSTRAINT "
                          "eh_artifact_event_shape")
            owner.execute("ALTER TABLE spine.events ADD CONSTRAINT "
                          "eh_artifact_event_shape CHECK (true)")
        with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                    "fold artifact-shape caller"):
            worker._connect_fold(FOLD_DSN, db_util.TENANT)

    def test_fold_protected_insert_grant_option_refuses_admission(self):
        """A delegated fold INSERT is refused even if its own write set fits."""
        def restore():
            with psycopg.connect(db_util.DSN) as owner:
                owner.execute("SET LOCAL event_triggers=off")
                owner.execute("REVOKE GRANT OPTION FOR INSERT ON spine.events "
                              "FROM spine_fold")
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                assert_guard_census(owner)

        self.addCleanup(restore)
        with psycopg.connect(db_util.DSN) as owner:
            owner.execute("SET LOCAL event_triggers=off")
            owner.execute("GRANT INSERT ON spine.events TO spine_fold "
                          "WITH GRANT OPTION")
        with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                    "protected ACL grants or delegation"):
            worker._connect_fold(FOLD_DSN, db_util.TENANT)

    def test_third_protected_write_grantee_refuses_the_fold_and_apply_not_intake(self):  # noqa: E501
        """An owner grant to another inert role is still unauthorized.
        ~~refuses both admissions~~ #482 C1/C2 population (2026-11-23): a
        third principal's grant is the protected catalog's posture, not the
        application's own rights. The fold, which seals into that catalog,
        refuses; so does the catalog guard 0143 runs at apply and on every
        DDL; the application socket is admitted, so a report is taken."""
        def restore():
            with psycopg.connect(db_util.DSN) as owner:
                owner.execute("SET LOCAL event_triggers=off")
                owner.execute("REVOKE INSERT ON spine.events "
                              "FROM spine_handoff_lock")
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                assert_guard_census(owner)

        self.addCleanup(restore)
        with psycopg.connect(db_util.DSN) as owner:
            owner.execute("SET LOCAL event_triggers=off")
            owner.execute("GRANT INSERT ON spine.events "
                          "TO spine_handoff_lock")
        with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                    "protected ACL grants or delegation"):
            worker._connect_fold(FOLD_DSN, db_util.TENANT)
        worker._connect(self.app_dsn, db_util.TENANT).close()
        with psycopg.connect(db_util.DSN) as owner:
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                owner.execute("SELECT spine_guard.assert_protected_catalog()")

    def test_api_intake_and_breaker_connections_refuse_owner_identity(self):
        from packages.spine.intake import worker as intake_worker
        routes = tuple(importlib.import_module(name) for name in (
            "packages.spine.api.app", "packages.spine.api.console_api",
            "packages.spine.api.session"))
        with mock.patch.dict(os.environ, {
                "SPINE_DATABASE_URL": db_util.DSN,
                "SPINE_TENANT_ID": db_util.TENANT}):
            for route in routes:
                with self.subTest(route=route.__name__):
                    with self.assertRaises(AppConnectionRefused):
                        with route._conn():
                            pass
            with self.assertRaises(AppConnectionRefused):
                intake_worker._connect(db_util.DSN, db_util.TENANT)
            # #482 C4 (ii): the posture read's refused socket FAILS TOWARD
            # OPEN (elevated), never raises: the refusal is the doors'.
            self.assertIs(routes[0]._safety_line_elevated(), True)
        with worker._connect(self.app_dsn, db_util.TENANT) as app:
            breaker = worker.durable_health(db_util.DSN, app)
            with self.assertRaises(AppConnectionRefused):
                _ = breaker.is_open

    def test_wrong_fold_role_stops_run_before_a_beat(self):
        with mock.patch.object(worker, "beat") as beat:
            with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                        "fold connection refused"):
                worker.run_forever(self.app_dsn, fold_dsn=db_util.DSN,
                                   tenant_id=db_util.TENANT, once=True)
            beat.assert_not_called()

    def test_wrong_app_role_stops_run_before_fold_or_beat(self):
        with mock.patch.object(worker, "beat") as beat, \
                mock.patch.object(worker, "_connect_fold") as fold_open:
            with self.assertRaisesRegex(AppConnectionRefused,
                                        "app connection refused"):
                worker.run_forever(db_util.DSN, fold_dsn=FOLD_DSN,
                                   tenant_id=db_util.TENANT, once=True)
            fold_open.assert_not_called()
            beat.assert_not_called()

    def test_fold_socket_death_after_commit_keeps_counts_for_replay(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            owner.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (db_util.TENANT,))
            card_id = owner.execute(
                "INSERT INTO spine.cards (tenant_id, base) "
                "VALUES (%s, 'triaged') RETURNING card_id",
                (db_util.TENANT,)).fetchone()[0]
            owner.execute(
                "INSERT INTO spine.event_staging "
                "(tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'understand.pipeline_completed', %s)",
                (db_util.TENANT, card_id,
                 '{"_actor":{"type":"ai_run",'
                 '"ref":"understand.pipeline"}}'))
            before = owner.execute(
                "SELECT count(*) FROM spine.events WHERE tenant_id = %s",
                (db_util.TENANT,)).fetchone()[0]
            app = worker._connect(self.app_dsn, db_util.TENANT)
            self.addCleanup(app.close)
            fold = worker._connect_fold(FOLD_DSN, db_util.TENANT)
            self.addCleanup(fold.close)
            worker._verify_connection_pair(app, fold)
            self.assertEqual(owner.execute(
                "SELECT count(*) FROM pg_catalog.pg_locks "
                "WHERE locktype = 'advisory' AND pid IN (%s, %s)",
                (app.info.backend_pid, fold.info.backend_pid)).fetchone()[0],
                0, "pair admission left a session advisory lock")
            real_seal = worker._seal

            def close_after_seal(*args, **kwargs):
                report = real_seal(*args, **kwargs)
                kwargs["fold_conn"].close()
                return report

            with mock.patch.object(worker, "_seal",
                                   side_effect=close_after_seal):
                with self.assertRaises(worker._WorldFailure) as failed:
                    worker.beat(app, fold_conn=fold,
                                tenant_id=db_util.TENANT)
            partial = failed.exception.report
            self.assertGreaterEqual(partial["chain"]["sealed"], 1)
            self.assertIn("connection closed", partial["errors"]["world"])
            committed = owner.execute(
                "SELECT count(*) FROM spine.events WHERE tenant_id = %s",
                (db_util.TENANT,)).fetchone()[0]
            self.assertEqual(committed - before,
                             partial["chain"]["sealed"])
            with worker._connect_fold(FOLD_DSN, db_util.TENANT) as fresh:
                replay = worker.beat(app, fold_conn=fresh,
                                     tenant_id=db_util.TENANT)
            self.assertEqual(replay["chain"]["sealed"], 0)
            self.assertEqual(owner.execute(
                "SELECT count(*) FROM spine.events WHERE tenant_id = %s",
                (db_util.TENANT,)).fetchone()[0], committed)

    def test_valid_roles_at_different_databases_refuse_pairing(self):
        other = "fold_role_pair_wrong"
        with psycopg.connect(db_util._ADMIN_DSN, autocommit=True) as owner:
            owner.execute(sql.SQL("CREATE DATABASE {} TEMPLATE postgres")
                          .format(sql.Identifier(other)))

        def drop_other():
            with psycopg.connect(db_util._ADMIN_DSN, autocommit=True) as owner:
                owner.execute(sql.SQL("DROP DATABASE {} WITH (FORCE)")
                              .format(sql.Identifier(other)))

        self.addCleanup(drop_other)
        other_fold_dsn = FOLD_DSN.rsplit("/", 1)[0] + "/" + other
        with worker._connect(self.app_dsn, db_util.TENANT) as app, \
                worker._connect_fold(other_fold_dsn, db_util.TENANT) as fold:
            with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                        "different database lock managers"):
                worker._verify_connection_pair(app, fold)
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                self.assertEqual(owner.execute(
                    "SELECT count(*) FROM pg_catalog.pg_locks "
                    "WHERE locktype = 'advisory' AND pid IN (%s, %s)",
                    (app.info.backend_pid,
                     fold.info.backend_pid)).fetchone()[0], 0,
                    "refused pair left an advisory lock behind")
        with mock.patch.object(worker, "beat") as beat:
            with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                        "different database lock managers"):
                worker.run_forever(self.app_dsn, fold_dsn=other_fold_dsn,
                                   tenant_id=db_util.TENANT, once=True)
            beat.assert_not_called()

    def test_actual_same_database_challenge_releases_both_locks(self):
        with worker._connect(self.app_dsn, db_util.TENANT) as app, \
                worker._connect_fold(FOLD_DSN, db_util.TENANT) as fold:
            worker._verify_connection_pair(app, fold)
            with psycopg.connect(db_util.DSN, autocommit=True) as owner:
                self.assertEqual(owner.execute(
                    "SELECT count(*) FROM pg_catalog.pg_locks "
                    "WHERE locktype = 'advisory' AND pid IN (%s, %s)",
                    (app.info.backend_pid,
                     fold.info.backend_pid)).fetchone()[0], 0)


class ClosedConfiguration(unittest.TestCase):
    def test_missing_fold_credential_refuses_before_any_connection(self):
        with mock.patch.object(worker, "_connect") as opening:
            with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                        "SPINE_FOLD_DATABASE_URL is required"):
                worker.run_forever("unused", fold_dsn=None,
                                   tenant_id=MOCKED_TENANT, once=True)
            opening.assert_not_called()

    def test_main_refuses_missing_fold_credential_before_boot_reads(self):
        with mock.patch.dict(os.environ,
                             {"SPINE_DATABASE_URL": "unused",
                              "SPINE_TENANT_ID": MOCKED_TENANT}, clear=True), \
                mock.patch.object(worker, "_install_signal_handlers"), \
                mock.patch.object(worker, "_connect") as opening:
            with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                        "SPINE_FOLD_DATABASE_URL is required"):
                worker.main(["--once"])
            opening.assert_not_called()


class _Socket:
    def __init__(self):
        self.closed = False

    def close(self):
        self.closed = True


class PairedReconnect(unittest.TestCase):
    def test_fold_only_world_failure_keeps_report_and_reopens_both(self):
        app1, app2, fold1, fold2 = (_Socket() for _ in range(4))
        partial = {"errors": {"chain": "OperationalError: fold socket lost"},
                   "chain": {"sealed": 1, "quarantined": 0,
                             "anchored": 0, "anchoring": "on"}}
        recovered = {"errors": {},
                     "chain": {"sealed": 0, "quarantined": 0,
                               "anchored": 1, "anchoring": "on"}}
        with mock.patch.object(worker, "_connect",
                               side_effect=[app1, app2]) as app_open, \
                mock.patch.object(worker, "_connect_fold",
                                  side_effect=[fold1, fold2]) as fold_open, \
                mock.patch.object(worker, "beat", side_effect=[
                    worker._WorldFailure("fold socket lost", partial),
                    recovered]) as beat, \
                mock.patch.object(worker, "_verify_connection_pair") as pair, \
                mock.patch.object(worker, "_sleep_unless_stopped",
                                  side_effect=[False, True]), \
                mock.patch.object(worker, "_log_beat") as logged:
            out = worker.run_forever("app", fold_dsn="fold",
                                     tenant_id=MOCKED_TENANT,
                                     interval=0)
        self.assertIs(out, recovered)
        self.assertEqual(beat.call_args_list[0].kwargs["fold_conn"], fold1)
        self.assertEqual(beat.call_args_list[1].kwargs["fold_conn"], fold2)
        self.assertIs(beat.call_args_list[0].args[0], app1)
        self.assertIs(beat.call_args_list[1].args[0], app2)
        self.assertEqual(logged.call_args_list[0].args[0], partial)
        self.assertEqual(app_open.call_count, 2)
        self.assertEqual(fold_open.call_count, 2)
        self.assertEqual(pair.call_count, 2)
        self.assertTrue(all(c.closed for c in (app1, app2, fold1, fold2)))

    def test_failed_fold_reauthentication_closes_new_app_without_reentry(self):
        app1, app2, fold1 = (_Socket() for _ in range(3))
        with mock.patch.object(worker, "_connect",
                               side_effect=[app1, app2]) as app_open, \
                mock.patch.object(worker, "_connect_fold",
                                  side_effect=[fold1,
                                               worker.FoldConnectionRefused(
                                                   "fold identity changed")]
                                  ) as fold_open, \
                mock.patch.object(worker, "beat",
                                  side_effect=worker._WorldFailure(
                                      "fold socket lost", {"errors": {
                                          "world": "fold socket lost"}})
                                  ) as beat, \
                mock.patch.object(worker, "_verify_connection_pair") as pair, \
                mock.patch.object(worker, "_sleep_unless_stopped",
                                  return_value=False):
            with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                        "fold identity changed"):
                worker.run_forever("app", fold_dsn="fold",
                                   tenant_id=MOCKED_TENANT)
        self.assertEqual((app_open.call_count, fold_open.call_count,
                          beat.call_count), (2, 2, 1))
        self.assertEqual(pair.call_count, 1)
        self.assertTrue(all(c.closed for c in (app1, app2, fold1)))


class InfrastructureIsolation(unittest.TestCase):
    def test_fold_secret_is_in_worker_injection_and_iam_only(self):
        infra = pathlib.Path(__file__).resolve().parents[3] / "infra"
        secrets = (infra / "secrets.tf").read_text()
        api_map = secrets.split("spine_api_env_secrets = {", 1)[1].split(
            "\n  }", 1)[0]
        worker_map = secrets.split("spine_worker_env_secrets =", 1)[1]
        self.assertNotIn("SPINE_FOLD_DATABASE_URL", api_map)
        self.assertIn("SPINE_FOLD_DATABASE_URL", worker_map)
        self.assertIn("local.spine_worker_env_secrets",
                      (infra / "fargate.tf").read_text())
        self.assertIn("runtime_environment_secrets = "
                      "local.spine_api_env_secrets",
                      (infra / "apprunner.tf").read_text())
        iam = (infra / "iam.tf").read_text()
        api_grant = iam.split('"read_the_five_secrets" {', 1)[1].split(
            "\n}", 1)[0]
        task_grant = iam.split(
            'data "aws_iam_policy_document" "task_execution" {', 1)[1].split(
            "\n}", 1)[0]
        self.assertIn("values(local.spine_api_env_secrets)", api_grant)
        self.assertNotIn("spine_worker_env_secrets", api_grant)
        self.assertIn("values(local.spine_worker_env_secrets)", task_grant)


if __name__ == "__main__":
    unittest.main()
