"""FOLD-ROLE-1: old-base REDs for the four live SQL authority gaps.

Each case runs in a rolled-back fictional database transaction. These probes
are written before the forward migration and worker cure. A refusal counts
only when its named mechanism is the one FOLD-ROLE-1 intends to install.
"""
import pathlib
import json
import sys
import unittest
from uuid import uuid4

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg import sql  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.fold_guard_util import assert_guard_census  # noqa: E402


T1 = db_util.TENANT
FALSE_TENANT = "00000000-0000-4000-8000-000000009004"
NEW_TENANT = "00000000-0000-4000-8000-000000009005"


class FoldRoleBoundary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _app(self, cur, tenant):
        cur.execute("SET LOCAL ROLE spine_app")
        cur.execute("SELECT set_config('app.tenant_id', %s, true)", (tenant,))

    def _permission_refusal(self, error):
        self.assertEqual(error.sqlstate, "42501", str(error))
        self.assertIn("permission denied", str(error))

    def test_app_cannot_flip_false_tenant_seat_shield_and_flip_back(self):
        with self.conn.transaction(), self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name) VALUES (%s, 'fold-9004-false', "
                        "'Fold Role Fictional Test Campus')", (FALSE_TENANT,))
            cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                        (FALSE_TENANT,))
            cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                        "display_name, password_hash) VALUES (%s, "
                        "'fold-seat', 'Fictional Shield Seat', "
                        "crypt('fictional-only', gen_salt('bf')))",
                        (FALSE_TENANT,))
        try:
            with self.conn.transaction(), self.conn.cursor() as cur:
                self._app(cur, FALSE_TENANT)
                cur.execute("UPDATE spine.tenants SET synthetic = true "
                            "WHERE tenant_id = %s", (FALSE_TENANT,))
                cur.execute("INSERT INTO spine.operator_roles "
                            "(tenant_id, handle, role, granted_by) "
                            "VALUES (%s, 'fold-seat', 'shield_officer', "
                            "'fold-9004-probe')", (FALSE_TENANT,))
                cur.execute("UPDATE spine.tenants SET synthetic = false "
                            "WHERE tenant_id = %s", (FALSE_TENANT,))
        except psycopg.Error as error:
            self._permission_refusal(error)
        else:
            with psycopg.connect(db_util.DSN, autocommit=True) as reader:
                final = reader.execute(
                    "SELECT t.synthetic, count(r.handle) "
                    "FROM spine.tenants t LEFT JOIN spine.operator_roles r "
                    "USING (tenant_id) WHERE t.tenant_id = %s "
                    "GROUP BY t.synthetic", (FALSE_TENANT,)).fetchone()
            self.assertEqual(final, (False, 1),
                             f"unexpected post-commit shield state: {final}")
            self.fail(f"app committed a false tenant with a shield grant: "
                      f"{final}")

    def test_app_cannot_construct_synthetic_tenant(self):
        with self.conn.transaction(force_rollback=True), \
                self.conn.cursor() as cur:
            self._app(cur, NEW_TENANT)
            try:
                with self.conn.transaction():
                    cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                                "display_name, synthetic) VALUES (%s, "
                                "'fold-9004-constructor', "
                                "'Fold Role Fictional Test Campus', true)",
                                (NEW_TENANT,))
            except psycopg.Error as error:
                self._permission_refusal(error)
            else:
                self.fail("spine_app constructed a synthetic tenant")

    def test_app_cannot_pre_mark_a_staged_fact_folded(self):
        with self.conn.transaction(force_rollback=True), \
                self.conn.cursor() as cur:
            self._app(cur, T1)
            try:
                with self.conn.transaction():
                    cur.execute("INSERT INTO spine.event_staging "
                                "(tenant_id, literal, payload, folded) "
                                "VALUES (%s, 'degrade.entered', '{}', true)",
                                (T1,))
            except psycopg.Error as error:
                self._permission_refusal(error)
            else:
                self.fail("spine_app inserted a staged fact already folded")

    def test_app_cannot_append_directly_to_the_sealed_chain(self):
        with self.conn.transaction(force_rollback=True), \
                self.conn.cursor() as cur:
            self._app(cur, T1)
            try:
                with self.conn.transaction():
                    cur.execute("INSERT INTO spine.events "
                                "(tenant_id, seq, literal, actor_type, "
                                "actor_ref, payload, canonical_bytes, "
                                "row_hash) VALUES (%s, 9004001, "
                                "'degrade.entered', 'system_job', "
                                "'fold-9004-probe', '{\"scope\":\"tenant\"}', "
                                "'\\x00', '\\x00')",
                                (T1,))
            except psycopg.Error as error:
                self._permission_refusal(error)
            else:
                self.fail("spine_app appended directly to spine.events")

    def _protected_state(self, *, owner_login_fixture=False):
        """The post-DDL guard's own exact assertion plus independent rows."""
        assert_guard_census(
            self.conn, allow_fictional_owner_login=owner_login_fixture)
        trigger = self.conn.execute(
            "SELECT t.oid, t.tgenabled, t.tgtype, t.tgfoid, "
            "md5(p.prosrc) FROM pg_trigger t JOIN pg_class c "
            "ON c.oid = t.tgrelid JOIN pg_proc p ON p.oid = t.tgfoid "
            "WHERE c.oid = 'spine.event_staging'::regclass "
            "AND t.tgname = 'staging_rows_are_kept'").fetchone()
        policy = self.conn.execute(
            "SELECT p.oid, p.polname, p.polcmd, p.polpermissive, "
            "p.polroles, pg_get_expr(p.polqual,p.polrelid), "
            "pg_get_expr(p.polwithcheck,p.polrelid) "
            "FROM pg_policy p WHERE p.polrelid = "
            "'spine.event_staging'::regclass "
            "AND p.polname = 'tenant_isolation'").fetchone()
        grants = self.conn.execute(
            "SELECT "
            "has_column_privilege('spine_app','spine.tenants',"
            "'activated_at','UPDATE'), "
            "has_column_privilege('spine_fold','spine.event_staging',"
            "'literal','UPDATE'), "
            "has_column_privilege('spine_app','spine.staging_quarantine',"
            "'created_at','UPDATE')").fetchone()
        return trigger, policy, grants

    def _owner_login(self):
        owner = "spine_protected_owner"
        self.conn.execute("ALTER ROLE spine_protected_owner LOGIN "
                          "PASSWORD 'fictional-only-9004'")
        return make_conninfo(db_util.DSN, user=owner,
                             password="fictional-only-9004")

    def _owner_logout(self):
        self.conn.execute("ALTER ROLE spine_protected_owner NOLOGIN "
                          "PASSWORD NULL")

    def _app_login(self):
        self.conn.execute("ALTER ROLE spine_app LOGIN "
                          "PASSWORD 'fictional-app-only-9004'")
        return make_conninfo(db_util.DSN, user="spine_app",
                             password="fictional-app-only-9004")

    def _app_logout(self):
        self.conn.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    def _named_owner_refusal(self, owner_conn, ddl, target):
        before = self._protected_state(owner_login_fixture=True)
        try:
            with owner_conn.transaction(force_rollback=True):
                owner_conn.execute(ddl)
        except psycopg.Error as error:
            self.assertEqual(error.sqlstate, "42501", str(error))
            self.assertIn("fold_role_owner_guard", str(error))
            self.assertIn(target, str(error))
        else:
            self.assertEqual(
                self._protected_state(owner_login_fixture=True), before)
            self.fail(f"ordinary owner was permitted protected DDL: {ddl}")
        self.assertEqual(
            self._protected_state(owner_login_fixture=True), before)

    def test_ordinary_table_owner_cannot_disable_a_protected_trigger(self):
        dsn = self._owner_login()
        try:
            with psycopg.connect(dsn, autocommit=True) as owner_conn:
                identity = owner_conn.execute(
                    "SELECT session_user, current_user, rolsuper, "
                    "rolbypassrls, rolcreaterole, rolcanlogin "
                    "FROM pg_roles WHERE rolname = current_user").fetchone()
                self.assertEqual(identity, ("spine_protected_owner",
                                            "spine_protected_owner", False,
                                            False, False, True))
                self.assertEqual(
                    owner_conn.execute("SELECT pg_get_userbyid(relowner) "
                                       "FROM pg_class WHERE oid = "
                                       "'spine.event_staging'::regclass"
                                       ).fetchone()[0], identity[0])
                for target in ("staging_rows_are_kept", "USER"):
                    with self.subTest(target=target, identity=identity):
                        ddl = sql.SQL("ALTER TABLE spine.event_staging "
                                      "DISABLE TRIGGER {}").format(
                                          sql.Identifier(target) if target != "USER"
                                          else sql.SQL("USER"))
                        self._named_owner_refusal(
                            owner_conn, ddl, "staging_rows_are_kept")
        finally:
            self._owner_logout()

    def test_keeper_body_replacement_is_named_under_normal_admin_ddl(self):
        """The guard sees a real same-OID body change when admin DDL runs."""
        before = self._protected_state()
        with self.assertRaises(psycopg.Error) as refused:
            with self.conn.transaction(force_rollback=True):
                self.conn.execute(
                    "CREATE OR REPLACE FUNCTION "
                    "spine.a_staged_event_is_kept() RETURNS trigger "
                    "LANGUAGE plpgsql AS $$BEGIN RETURN NEW; END$$")
        self.assertEqual(refused.exception.sqlstate, "42501")
        self.assertIn("fold_role_owner_guard", str(refused.exception))
        self.assertIn("function spine.a_staged_event_is_kept()", str(refused.exception))
        self.assertEqual(self._protected_state(), before)

    def test_ordinary_owner_cannot_replace_keeper_body_or_binding(self):
        before = self._protected_state()
        with self.assertRaises(psycopg.Error) as create_refused:
            with self.conn.transaction(force_rollback=True):
                self.conn.execute("GRANT CREATE ON SCHEMA spine "
                                  "TO spine_protected_owner")
        self.assertEqual(create_refused.exception.sqlstate, "42501")
        self.assertIn("protected owner role/membership drift",
                      str(create_refused.exception))
        self.assertEqual(self._protected_state(), before)
        dsn = self._owner_login()
        try:
            with psycopg.connect(dsn, autocommit=True) as owner_conn:
                owner_conn.execute("SELECT 1")
                before_owner = self._protected_state(owner_login_fixture=True)
                with self.assertRaises(psycopg.Error) as body_refused:
                    with owner_conn.transaction(force_rollback=True):
                        owner_conn.execute(
                            "CREATE OR REPLACE FUNCTION "
                            "spine.a_staged_event_is_kept() RETURNS trigger "
                            "LANGUAGE plpgsql AS $$BEGIN RETURN NEW; END$$")
                self._permission_refusal(body_refused.exception)
                self.assertEqual(
                    self._protected_state(owner_login_fixture=True),
                    before_owner)
                self._named_owner_refusal(
                    owner_conn,
                    "ALTER FUNCTION spine.a_staged_event_is_kept() "
                    "SET search_path = pg_catalog",
                    "a_staged_event_is_kept")
                self._named_owner_refusal(
                    owner_conn,
                    "CREATE OR REPLACE TRIGGER staging_rows_are_kept "
                    "BEFORE UPDATE ON spine.event_staging FOR EACH ROW "
                    "EXECUTE FUNCTION spine.a_resend_seal_is_kept()",
                    "staging_rows_are_kept")
                self._named_owner_refusal(
                    owner_conn,
                    "DROP TRIGGER staging_rows_are_kept "
                    "ON spine.event_staging",
                    "staging_rows_are_kept")
                self._named_owner_refusal(
                    owner_conn,
                    "ALTER TRIGGER staging_rows_are_kept "
                    "ON spine.event_staging RENAME TO fold_9004_replaced",
                    "staging_rows_are_kept")
        finally:
            self._owner_logout()

    def test_ordinary_owner_cannot_grant_runtime_writes_or_weaken_rls(self):
        dsn = self._owner_login()
        try:
            with psycopg.connect(dsn, autocommit=True) as owner_conn:
                for ddl, target in (
                    ("GRANT INSERT ON spine.events TO spine_app",
                     "protected relation ACL drift"),
                    ("GRANT UPDATE (synthetic) ON spine.tenants TO spine_app",
                     "runtime write grant drift"),
                    ("GRANT INSERT (folded) ON spine.event_staging TO spine_app",
                     "runtime write grant drift"),
                    ("ALTER TABLE spine.event_staging "
                     "DISABLE ROW LEVEL SECURITY", "relation spine.event_staging"),
                    ("ALTER TABLE spine.event_staging "
                     "ALTER COLUMN folded SET DEFAULT true",
                     "column spine.event_staging.folded"),
                    ("ALTER TABLE spine.events "
                     "DISABLE TRIGGER events_insert_only",
                     "trigger spine.events.events_insert_only"),
                ):
                    with self.subTest(ddl=ddl):
                        self._named_owner_refusal(owner_conn, ddl, target)
        finally:
            self._owner_logout()

    def test_ordinary_owner_cannot_delegate_protected_writes(self):
        """A third actual LOGIN must not inherit a sealed-event INSERT."""
        self.conn.execute(
            "CREATE ROLE fold9004_acl_probe LOGIN NOSUPERUSER NOBYPASSRLS "
            "PASSWORD 'fictional-acl-probe-9004'")
        try:
            self.assertFalse(self.conn.execute(
                "SELECT has_table_privilege('fold9004_acl_probe',"
                "'spine.events','INSERT')").fetchone()[0])
            dsn = self._owner_login()
            try:
                with psycopg.connect(dsn, autocommit=True) as owner_conn:
                    self.assertEqual(owner_conn.execute(
                        "SELECT session_user,current_user").fetchone(),
                        ("spine_protected_owner",
                         "spine_protected_owner"))
                    for ddl, target in (
                        ("GRANT INSERT ON spine.events "
                         "TO fold9004_acl_probe",
                         "protected relation ACL drift"),
                        ("GRANT INSERT ON spine.events "
                         "TO spine_fold WITH GRANT OPTION",
                         "protected relation ACL drift"),
                        ("GRANT UPDATE (folded) ON spine.event_staging "
                         "TO spine_fold WITH GRANT OPTION",
                         "protected column ACL drift"),
                    ):
                        with self.subTest(ddl=ddl):
                            self._named_owner_refusal(owner_conn, ddl,
                                                      target)
            finally:
                self._owner_logout()
        finally:
            self.conn.execute("DROP ROLE fold9004_acl_probe")
        assert_guard_census(self.conn)

    def test_ordinary_owner_cannot_widen_tenant_policy_or_extra_columns(self):
        """Regression probes added after 9027's source bypass finding.

        They are deliberately RED on the first smoke-green migration: the
        ordinary owner can execute all four DDL statements there. Each DDL
        attempt rolls back and a before/after protected catalog check keeps
        the test worker reusable. The later cure must name the changed rule.
        """
        dsn = self._owner_login()
        try:
            with psycopg.connect(dsn, autocommit=True) as owner_conn:
                identity = owner_conn.execute(
                    "SELECT session_user, current_user, rolsuper, "
                    "rolbypassrls, rolcreaterole, rolcanlogin "
                    "FROM pg_roles WHERE rolname = current_user").fetchone()
                self.assertEqual(identity, ("spine_protected_owner",
                                            "spine_protected_owner", False,
                                            False, False, True))
                for ddl, target in (
                    ("ALTER POLICY tenant_isolation ON spine.event_staging "
                     "USING (true) WITH CHECK (true)",
                     "tenant_isolation"),
                    ("GRANT UPDATE (activated_at) ON spine.tenants "
                     "TO spine_app", "runtime write grant drift"),
                    ("GRANT UPDATE (literal) ON spine.event_staging "
                     "TO spine_fold", "runtime write grant drift"),
                    ("GRANT UPDATE (created_at) ON spine.staging_quarantine "
                     "TO spine_app", "runtime write grant drift"),
                ):
                    with self.subTest(ddl=ddl, identity=identity):
                        self._named_owner_refusal(owner_conn, ddl, target)
        finally:
            self._owner_logout()

    def test_unrelated_ddl_and_graph_hardener_remain_live(self):
        before = self._protected_state()
        with self.conn.transaction(force_rollback=True):
            self.conn.execute("CREATE TABLE spine.fold_9004_parent "
                              "(id uuid PRIMARY KEY, tenant_id uuid NOT NULL)")
            self.conn.execute("CREATE TABLE spine.fold_9004_child "
                              "(id uuid PRIMARY KEY, tenant_id uuid NOT NULL, "
                              "parent_id uuid "
                              "REFERENCES spine.fold_9004_parent(id))")
            count, always = self.conn.execute(
                "SELECT count(*), count(*) FILTER (WHERE tgenabled = 'A') "
                "FROM pg_trigger WHERE tgisinternal AND "
                "tgrelid IN ('spine.fold_9004_parent'::regclass, "
                "'spine.fold_9004_child'::regclass)").fetchone()
            self.assertGreaterEqual(count, 2)
            self.assertEqual(always, count,
                             "graph_ri_stays_always did not finish first")
        self.assertEqual(self._protected_state(), before)

    def test_actual_app_can_downshift_to_only_the_tenant_console_views(self):
        own = str(uuid4())
        foreign = str(uuid4())
        with self.conn.cursor() as cur:
            for tenant in (own, foreign):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, "
                    "display_name, synthetic) VALUES "
                    "(%s, %s, 'Fictional Console Campus', true)",
                    (tenant, f"fold-console-{tenant[:8]}"))
            cards = []
            for tenant in (own, foreign):
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (tenant,))
                card = cur.execute(
                    "INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                    "RETURNING card_id", (tenant,)).fetchone()[0]
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, "
                    "source_channel, verification_tier, shield_level, "
                    "content_text, provenance, intake_priority) VALUES "
                    "(%s, %s, 'member_web', 'unverified', 'default', "
                    "'Fictional console boundary report', '{}', 'normal')",
                    (tenant, card))
                cards.append(card)
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))

        edge = self.conn.execute(
            "SELECT roleid::regrole::text, admin_option, inherit_option, "
            "set_option FROM pg_auth_members "
            "WHERE member = 'spine_app'::regrole").fetchall()
        self.assertEqual(edge, [("spine_console_reader", False, False, True)])
        self.assertEqual(self.conn.execute(
            "SELECT pg_has_role('spine_app', 'spine_console_reader', 'SET'), "
            "pg_has_role('spine_app', 'spine_console_reader', 'USAGE')"
            ).fetchone(), (True, False))
        self.assertEqual(self.conn.execute(
            "SELECT rolcanlogin, rolsuper, rolbypassrls, rolcreaterole, "
            "rolcreatedb, rolreplication FROM pg_roles "
            "WHERE rolname = 'spine_console_reader'").fetchone(),
            (False, False, False, False, False, False))
        self.assertEqual(self.conn.execute(
            "SELECT count(*) FROM pg_auth_members "
            "WHERE member = 'spine_console_reader'::regrole").fetchone()[0], 0)

        dsn = self._app_login()
        try:
            with psycopg.connect(dsn, autocommit=True) as app_conn:
                self.assertEqual(app_conn.execute(
                    "SELECT session_user, current_user").fetchone(),
                    ("spine_app", "spine_app"))
                for role in ("spine_fold", "spine_protected_owner",
                             "spine_handoff_lock", "spine_console_owner"):
                    with self.subTest(role=role):
                        self.assertFalse(app_conn.execute(
                            "SELECT pg_has_role('spine_app', %s, 'SET')",
                            (role,)).fetchone()[0])
                        with self.assertRaises(psycopg.Error) as refused:
                            with app_conn.transaction(force_rollback=True):
                                app_conn.execute(f"SET LOCAL ROLE {role}")
                        self._permission_refusal(refused.exception)
                with self.assertRaises(psycopg.Error) as refused:
                    with app_conn.transaction(force_rollback=True):
                        app_conn.execute(
                            "GRANT spine_console_reader TO spine_fold")
                self.assertEqual(refused.exception.sqlstate, "42501")

                with app_conn.transaction(force_rollback=True):
                    app_conn.execute("SET LOCAL ROLE spine_console_reader")
                    self.assertEqual(app_conn.execute(
                        "SELECT session_user, current_user").fetchone(),
                        ("spine_app", "spine_console_reader"))
                    app_conn.execute(
                        "SELECT set_config('app.tenant_id', %s, true)",
                        (own,))
                    for view in ("queue", "intake_backlog", "card_evidence"):
                        app_conn.execute(f"SELECT * FROM console.{view} LIMIT 0")
                    visible = app_conn.execute(
                        "SELECT card_id FROM console.queue "
                        "WHERE card_id IN (%s, %s)", tuple(cards)).fetchall()
                    self.assertEqual(visible, [(cards[0],)])
                    self.assertEqual(app_conn.execute(
                        "SELECT has_table_privilege(current_user, "
                        "'spine.reports', 'SELECT'), "
                        "has_table_privilege(current_user, "
                        "'spine.events', 'INSERT')").fetchone(),
                        (False, False))
                    for statement in (
                            "SELECT report_id FROM spine.reports LIMIT 1",
                            "DELETE FROM spine.events WHERE false"):
                        with self.subTest(statement=statement):
                            with self.assertRaises(psycopg.Error) as refused:
                                with app_conn.transaction():
                                    app_conn.execute(statement)
                            self._permission_refusal(refused.exception)
                self.assertEqual(app_conn.execute(
                    "SELECT session_user, current_user").fetchone(),
                    ("spine_app", "spine_app"))
        finally:
            self._app_logout()

    def test_actual_role_privileges_and_future_defaults(self):
        with self.conn.transaction(force_rollback=True):
            self.conn.execute("SET LOCAL ROLE spine_app")
            self.conn.execute("SELECT set_config('app.tenant_id', %s, true)",
                              (T1,))
            row = self.conn.execute(
                "INSERT INTO spine.event_staging "
                "(tenant_id, card_id, literal, payload) "
                "VALUES (%s, NULL, 'degrade.entered', "
                "'{\"scope\":\"tenant\"}') RETURNING folded, staging_seq",
                (T1,)).fetchone()
            self.assertFalse(row[0])
            self.assertIsInstance(row[1], int)
            self.assertEqual(str(self.conn.execute(
                "UPDATE spine.tenants SET last_beat_at = now() "
                "WHERE tenant_id = %s RETURNING tenant_id",
                (T1,)).fetchone()[0]), T1)

        # SET ROLE checks the authenticated session_user. A postgres login
        # that merely SET LOCAL ROLE app can still assume fold; this question
        # requires a separate actual app LOGIN, enabled only in this fixture.
        self.conn.execute("ALTER ROLE spine_app LOGIN "
                          "PASSWORD 'fictional-app-only-9004'")
        try:
            dsn = make_conninfo(db_util.DSN, user="spine_app",
                                password="fictional-app-only-9004")
            with psycopg.connect(dsn, autocommit=True) as app_conn:
                self.assertEqual(app_conn.execute(
                    "SELECT session_user, current_user").fetchone(),
                    ("spine_app", "spine_app"))
                with self.assertRaises(psycopg.Error) as refused:
                    with app_conn.transaction(force_rollback=True):
                        app_conn.execute("SET LOCAL ROLE spine_fold")
                self._permission_refusal(refused.exception)
        finally:
            self.conn.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

        matrix = self.conn.execute(
            "SELECT "
            "has_table_privilege('spine_app','spine.events','INSERT'), "
            "has_table_privilege('spine_app','spine.chain_state','UPDATE'), "
            "has_table_privilege('spine_app','spine.checkpoints','INSERT'), "
            "has_table_privilege('spine_app','spine.tenants','INSERT'), "
            "has_column_privilege('spine_app','spine.tenants','synthetic','UPDATE'), "
            "has_column_privilege('spine_app','spine.tenants','last_beat_at','UPDATE'), "
            "has_column_privilege('spine_app','spine.event_staging','folded','INSERT'), "
            "has_column_privilege('spine_app','spine.event_staging','literal','INSERT'), "
            "has_column_privilege('spine_fold','spine.event_staging','folded','UPDATE'), "
            "has_column_privilege('spine_fold','spine.event_staging','payload','UPDATE'), "
            "has_table_privilege('spine_fold','spine.emergency_handoff_artifacts','SELECT'), "
            "has_table_privilege('spine_fold','spine.emergency_handoff_revocations','SELECT'), "
            "has_column_privilege('spine_fold','spine.emergency_handoff_artifacts','artifact_sha256','SELECT'), "
            "has_column_privilege('spine_fold','spine.emergency_handoff_artifacts','request_snapshot','SELECT'), "
            "has_column_privilege('spine_fold','spine.emergency_handoff_revocations','reason','SELECT'), "
            "has_column_privilege('spine_fold','spine.emergency_handoff_revocations','request_snapshot','SELECT'), "
            "has_table_privilege('spine_fold','spine.emergency_handoff_artifacts','INSERT'), "
            "has_table_privilege('spine_fold','spine.emergency_handoff_revocations','INSERT')"
        ).fetchone()
        self.assertEqual(matrix, (False, False, False, False, False,
                                  True, False, True, True, False,
                                  False, False, True, False,
                                  True, False, False, False))

        with self.conn.transaction(force_rollback=True):
            self.conn.execute("SET LOCAL ROLE spine_app")
            self.conn.execute("SELECT set_config('app.tenant_id', %s, true)",
                              (T1,))
            quarantine_id = self.conn.execute(
                "INSERT INTO spine.staging_quarantine "
                "(tenant_id, staging_row, reason) "
                "VALUES (%s, '{\"probe\":\"fictional-poison\"}', "
                "'fold-9004-poison') RETURNING quarantine_id",
                (T1,)).fetchone()[0]
            self.conn.execute(
                "UPDATE spine.staging_quarantine SET paged_at = now() "
                "WHERE tenant_id = %s AND quarantine_id = %s",
                (T1, quarantine_id))
            reconciled = self.conn.execute(
                "UPDATE spine.staging_quarantine SET "
                "reconciled_at = now(), reconciled_by = 'fold-9004-human', "
                "reconciled_reason = 'fictional repair' "
                "WHERE tenant_id = %s AND quarantine_id = %s "
                "RETURNING paged_at IS NOT NULL, reconciled_at IS NOT NULL, "
                "reconciled_by, reconciled_reason",
                (T1, quarantine_id)).fetchone()
            self.assertEqual(reconciled, (True, True, 'fold-9004-human',
                                          'fictional repair'))
            with self.assertRaises(psycopg.Error) as refused:
                with self.conn.transaction():
                    self.conn.execute(
                        "UPDATE spine.staging_quarantine "
                        "SET reason = 'rewritten' WHERE tenant_id = %s "
                        "AND quarantine_id = %s", (T1, quarantine_id))
            self._permission_refusal(refused.exception)

        with self.conn.transaction(force_rollback=True):
            self.conn.execute("CREATE TABLE spine.fold_9004_future (id int)")
            self.conn.execute("CREATE FUNCTION spine.fold_9004_future() "
                              "RETURNS int LANGUAGE sql AS 'SELECT 1'")
            future = self.conn.execute(
                "SELECT "
                "has_table_privilege('spine_app','spine.fold_9004_future','INSERT'), "
                "has_table_privilege('spine_app','spine.fold_9004_future','UPDATE'), "
                "has_function_privilege('spine_app','spine.fold_9004_future()','EXECUTE'), "
                "has_function_privilege('spine_fold','spine.fold_9004_future()','EXECUTE')"
            ).fetchone()
            # #482 D2 (2026-11-22): 0142 no longer revokes PUBLIC's built-in
            # EXECUTE on every future function (~~False, False~~ for the two
            # EXECUTE cells). A new INVOKER function runs with the caller's
            # own rights, so either runtime may call it and gains nothing; a
            # new DEFINER must be revoked by name, which test_definer_census
            # holds. Tables still reach neither runtime without a grant (D3).
            self.assertEqual(future, (False, False, True, True))

    def test_fold_artifact_proof_reads_cannot_be_revoked_or_widened_to_writes(self):
        """The event shape CHECK needs tenant-scoped artifact proof reads."""
        for relation in ("emergency_handoff_artifacts",
                         "emergency_handoff_revocations"):
            with self.subTest(relation=relation):
                assert_guard_census(self.conn)
                with self.conn.transaction(force_rollback=True):
                    with self.assertRaises(psycopg.Error) as removed:
                        with self.conn.transaction():
                            self.conn.execute(
                                sql.SQL("REVOKE SELECT (artifact_id) ON spine.{} "
                                        "FROM spine_fold").format(
                                    sql.Identifier(relation)))
                    self.assertEqual(removed.exception.sqlstate, "42501")
                    self.assertIn("artifact proof read grant drift",
                                  str(removed.exception))
                    with self.assertRaises(psycopg.Error) as widened:
                        with self.conn.transaction():
                            self.conn.execute(
                                sql.SQL("GRANT INSERT ON spine.{} "
                                        "TO spine_fold").format(
                                    sql.Identifier(relation)))
                    self.assertEqual(widened.exception.sqlstate, "42501")
                    self.assertIn("runtime write grant drift",
                                  str(widened.exception))
                    with self.assertRaises(psycopg.Error) as rls_disabled:
                        with self.conn.transaction():
                            self.conn.execute(
                                sql.SQL("ALTER TABLE spine.{} "
                                        "DISABLE ROW LEVEL SECURITY").format(
                                    sql.Identifier(relation)))
                    self.assertEqual(rls_disabled.exception.sqlstate, "42501")
                    self.assertIn("proof relation spine.",
                                  str(rls_disabled.exception))
                    with self.assertRaises(psycopg.Error) as policy_widened:
                        with self.conn.transaction():
                            self.conn.execute(
                                sql.SQL("ALTER POLICY tenant_isolation "
                                        "ON spine.{} USING (true)").format(
                                    sql.Identifier(relation)))
                    self.assertEqual(policy_widened.exception.sqlstate,
                                     "42501")
                    self.assertIn("proof policy spine.",
                                  str(policy_widened.exception))
                    required = ("ratification_proof"
                                if relation == "emergency_handoff_artifacts"
                                else "reason")
                    with self.assertRaises(psycopg.Error) as missing_column:
                        with self.conn.transaction():
                            self.conn.execute(
                                sql.SQL("ALTER TABLE spine.{} RENAME COLUMN "
                                        "{} TO fold9004_removed").format(
                                    sql.Identifier(relation),
                                    sql.Identifier(required)))
                    self.assertEqual(missing_column.exception.sqlstate,
                                     "42501")
                    self.assertIn("artifact proof required column drift",
                                  str(missing_column.exception))
                assert_guard_census(self.conn)

    def test_artifact_shape_body_and_event_check_binding_are_pinned(self):
        assert_guard_census(self.conn)
        with self.conn.transaction(force_rollback=True):
            with self.assertRaises(psycopg.Error) as body:
                with self.conn.transaction():
                    self.conn.execute(
                        "CREATE OR REPLACE FUNCTION spine.eh_artifact_shape("
                        "t uuid,c uuid,l text,j jsonb) RETURNS boolean "
                        "LANGUAGE plpgsql AS $$BEGIN RETURN true; END$$")
            self.assertEqual(body.exception.sqlstate, "42501")
            self.assertIn("artifact shape function body/owner/mode drift",
                          str(body.exception))
            with self.assertRaises(psycopg.Error) as binding:
                with self.conn.transaction():
                    self.conn.execute(
                        "ALTER TABLE spine.events "
                        "DROP CONSTRAINT eh_artifact_event_shape")
            self.assertEqual(binding.exception.sqlstate, "42501")
            self.assertIn("artifact event CHECK binding drift",
                          str(binding.exception))
        assert_guard_census(self.conn)

    def test_actual_fold_reads_only_tenant_proof_columns_and_seals_both_shapes(self):
        """A direct fold login sees proof fields, not private snapshots."""
        request_id = str(uuid4())
        with self.conn.transaction():
            self.conn.execute("SET LOCAL ROLE spine_app")
            self.conn.execute("SELECT set_config('app.tenant_id',%s,true)",
                              (T1,))
            actor = self.conn.execute(
                "SELECT operator_id FROM spine.operators "
                "WHERE tenant_id=%s AND handle='dean-rivera' AND active",
                (T1,)).fetchone()[0]
            graph = self.conn.execute(
                "SELECT g.release_id FROM spine.graph_releases g "
                "JOIN spine.releases r USING(release_id) "
                "WHERE g.tenant_id=%s AND r.kind='graph' "
                "ORDER BY r.ratified_at DESC,r.release_id DESC LIMIT 1",
                (T1,)).fetchone()[0]
            self.conn.execute(
                "SELECT set_config('app.handoff_actor_id',%s,true)",
                (str(actor),))
            body = {
                "request_id": request_id, "replaces_artifact_id": None,
                "reason": "Fictional fold proof read.",
                "owner_handle": "dean-rivera",
                "contacts": [{"contact_ref": "fictional-fold-desk",
                              "endpoint": "555-0142"}],
                "template_id": "fictional_referral_v1", "mode": "fake_auto",
            }
            request = {
                "action": "ratify", "tenant_id": T1,
                "actor_id": str(actor), "body": body,
                "graph_release_ref": graph,
            }
            artifact_id, ratification = self.conn.execute(
                "INSERT INTO spine.emergency_handoff_artifacts "
                "(tenant_id,request_id,request_snapshot) "
                "VALUES (%s,%s,%s::jsonb) "
                "RETURNING artifact_id,ratification_proof",
                (T1, request_id, json.dumps(request))).fetchone()
        artifact_id = str(artifact_id)
        ratified = {k: v for k, v in ratification.items() if k != "_actor"}

        self.conn.execute("ALTER ROLE spine_fold LOGIN "
                          "PASSWORD 'fictional-fold-proof-9004'")
        try:
            dsn = make_conninfo(db_util.DSN, user="spine_fold",
                                password="fictional-fold-proof-9004")
            with psycopg.connect(dsn, autocommit=True) as fold_conn:
                self.assertEqual(fold_conn.execute(
                    "SELECT session_user,current_user").fetchone(),
                    ("spine_fold", "spine_fold"))
                fold_conn.execute(
                    "SELECT set_config('app.tenant_id',%s,false)", (T1,))
                proof = fold_conn.execute(
                    "SELECT artifact_id,artifact_sha256,ratification_proof "
                    "FROM spine.emergency_handoff_artifacts "
                    "WHERE artifact_id=%s", (artifact_id,)).fetchall()
                self.assertEqual(len(proof), 1)
                self.assertEqual(str(proof[0][0]), artifact_id)
                self.assertEqual(proof[0][2], ratification)
                for relation, column in (
                    ("emergency_handoff_artifacts", "request_snapshot"),
                    ("emergency_handoff_artifacts", "artifact_snapshot"),
                    ("emergency_handoff_revocations", "request_snapshot"),
                ):
                    with self.subTest(relation=relation, column=column):
                        with self.assertRaises(psycopg.Error) as denied:
                            with fold_conn.transaction(force_rollback=True):
                                fold_conn.execute(
                                    sql.SQL("SELECT {} FROM spine.{} "
                                            "LIMIT 1").format(
                                        sql.Identifier(column),
                                        sql.Identifier(relation)))
                        self._permission_refusal(denied.exception)

                def event(literal, payload, seq, *, expected_refusal=False):
                    statement = (
                        "INSERT INTO spine.events "
                        "(tenant_id,seq,card_id,literal,actor_type,actor_ref,"
                        "payload,canonical_bytes,row_hash) "
                        "VALUES (%s,%s,NULL,%s,'human','dean-rivera',"
                        "%s::jsonb,decode('00','hex'),decode('00','hex')) "
                        "RETURNING event_id")
                    values = (T1, seq, literal, json.dumps(payload))
                    with fold_conn.transaction(force_rollback=True):
                        if expected_refusal:
                            with self.assertRaises(psycopg.Error) as missing:
                                with fold_conn.transaction():
                                    fold_conn.execute(statement, values)
                            self.assertEqual(missing.exception.sqlstate,
                                             "23514")
                            self.assertEqual(
                                missing.exception.diag.constraint_name,
                                "eh_artifact_event_shape")
                        else:
                            self.assertIsNotNone(fold_conn.execute(
                                statement, values).fetchone()[0])
                            fold_conn.execute("SET CONSTRAINTS ALL IMMEDIATE")

                event("emergency_handoff.artifact_ratified", ratified,
                      9004101)
                missing_id = str(uuid4())
                missing = {"schema": "emergency-handoff/v1",
                           "scope": "tenant", "simulation": True,
                           "artifact_id": missing_id}
                event("emergency_handoff.artifact_ratified", missing,
                      9004102, expected_refusal=True)
                missing_revocation = {**missing, "artifact_id": artifact_id}
                event("emergency_handoff.artifact_revoked",
                      missing_revocation, 9004103, expected_refusal=True)

                revoke_id = str(uuid4())
                with self.conn.transaction():
                    self.conn.execute("SET LOCAL ROLE spine_app")
                    self.conn.execute(
                        "SELECT set_config('app.tenant_id',%s,true)",
                        (T1,))
                    self.conn.execute(
                        "SELECT set_config('app.handoff_actor_id',%s,true)",
                        (str(actor),))
                    revoke_request = {
                        "action": "revoke", "tenant_id": T1,
                        "actor_id": str(actor),
                        "body": {"request_id": revoke_id,
                                 "reason": "End fictional fold proof.",
                                 "artifact_id": artifact_id},
                    }
                    self.conn.execute(
                        "INSERT INTO spine.emergency_handoff_revocations "
                        "(tenant_id,artifact_id,request_id,request_snapshot) "
                        "VALUES (%s,%s,%s,%s::jsonb)",
                        (T1, artifact_id, revoke_id,
                         json.dumps(revoke_request)))
                revocation = fold_conn.execute(
                    "SELECT artifact_id,request_id,reason "
                    "FROM spine.emergency_handoff_revocations "
                    "WHERE artifact_id=%s", (artifact_id,)).fetchall()
                self.assertEqual(len(revocation), 1)
                self.assertEqual(str(revocation[0][0]), artifact_id)
                self.assertEqual(str(revocation[0][1]), revoke_id)
                staged = self.conn.execute(
                    "SELECT payload FROM spine.event_staging "
                    "WHERE tenant_id=%s "
                    "AND literal='emergency_handoff.artifact_revoked' "
                    "AND payload->>'request_id'=%s",
                    (T1, revoke_id)).fetchone()[0]
                revoked = {k: v for k, v in staged.items()
                           if k != "_actor"}
                event("emergency_handoff.artifact_revoked", revoked,
                      9004104)

                for tenant in (NEW_TENANT, None):
                    with self.subTest(tenant=tenant):
                        if tenant is None:
                            fold_conn.execute("RESET app.tenant_id")
                        else:
                            fold_conn.execute(
                                "SELECT set_config('app.tenant_id',%s,false)",
                                (tenant,))
                        self.assertEqual(fold_conn.execute(
                            "SELECT artifact_id FROM "
                            "spine.emergency_handoff_artifacts "
                            "WHERE artifact_id=%s", (artifact_id,)).fetchall(),
                            [])
                        self.assertEqual(fold_conn.execute(
                            "SELECT artifact_id FROM "
                            "spine.emergency_handoff_revocations "
                            "WHERE artifact_id=%s", (artifact_id,)).fetchall(),
                            [])
        finally:
            self.conn.execute("ALTER ROLE spine_fold NOLOGIN PASSWORD NULL")
        assert_guard_census(self.conn)

    def test_guard_administration_is_not_a_table_owner_privilege(self):
        dsn = self._owner_login()
        try:
            with psycopg.connect(dsn, autocommit=True) as owner_conn:
                for statement in (
                    "ALTER EVENT TRIGGER zz_fold_role_owner_guard DISABLE",
                    "SET event_triggers = off",
                    "SET session_replication_role = replica",
                ):
                    with self.subTest(statement=statement):
                        try:
                            with owner_conn.transaction(force_rollback=True):
                                owner_conn.execute(statement)
                        except psycopg.Error as error:
                            self.assertEqual(error.sqlstate, "42501",
                                             str(error))
                        else:
                            self.fail(f"ordinary owner changed guard admin "
                                      f"state: {statement}")
                self._protected_state(owner_login_fixture=True)
        finally:
            self._owner_logout()

    def test_handoff_lock_helper_requires_actual_app_context_and_holds_lock(self):
        dsn = self._app_login()
        try:
            with psycopg.connect(dsn, autocommit=True) as app_conn:
                self.assertEqual(app_conn.execute(
                    "SELECT session_user,current_user").fetchone(),
                    ("spine_app", "spine_app"))
                for context, argument in ((None, T1), (T1, None),
                                          (T1, FALSE_TENANT)):
                    with self.subTest(context=context, argument=argument):
                        with app_conn.transaction(force_rollback=True):
                            if context is not None:
                                app_conn.execute(
                                    "SELECT set_config('app.tenant_id',%s,true)",
                                    (context,))
                            with self.assertRaises(psycopg.Error) as refused:
                                with app_conn.transaction():
                                    app_conn.execute(
                                        "SELECT spine_guard.lock_handoff_tenants(%s::uuid)",
                                        (argument,))
                            self.assertEqual(refused.exception.sqlstate, "42501")
                            self.assertIn("eh_tenant_context", str(refused.exception))
                            held = app_conn.execute(
                                "SELECT count(*) FROM pg_locks WHERE pid=pg_backend_pid() "
                                "AND relation='spine.tenants'::regclass "
                                "AND mode='ShareLock' AND granted").fetchone()[0]
                            self.assertEqual(held, 0, "refusal acquired tenant lock")

                with app_conn.transaction():
                    app_conn.execute(
                        "SELECT set_config('app.tenant_id',%s,true)", (T1,))
                    with self.assertRaises(psycopg.Error) as direct:
                        with app_conn.transaction():
                            app_conn.execute("LOCK TABLE spine.tenants IN SHARE MODE")
                    self._permission_refusal(direct.exception)
                    app_conn.execute(
                        "SELECT spine_guard.lock_handoff_tenants(%s::uuid)",
                        (T1,))
                    held = app_conn.execute(
                        "SELECT count(*) FROM pg_locks WHERE pid=pg_backend_pid() "
                        "AND relation='spine.tenants'::regclass "
                        "AND mode='ShareLock' AND granted").fetchone()[0]
                    self.assertEqual(held, 1)
                    with self.assertRaises(psycopg.Error) as blocked:
                        with self.conn.transaction(force_rollback=True):
                            self.conn.execute("SET LOCAL lock_timeout='100ms'")
                            self.conn.execute(
                                "UPDATE spine.tenants SET last_beat_at=last_beat_at "
                                "WHERE tenant_id=%s", (T1,))
                    self.assertEqual(blocked.exception.sqlstate, "55P03")
                with self.conn.transaction(force_rollback=True):
                    self.conn.execute("SET LOCAL lock_timeout='100ms'")
                    self.conn.execute(
                        "UPDATE spine.tenants SET last_beat_at=last_beat_at "
                        "WHERE tenant_id=%s", (T1,))
                with app_conn.transaction(force_rollback=True):
                    app_conn.execute(
                        "SELECT set_config('app.tenant_id',%s,true)", (T1,))
                    app_conn.execute(
                        "SELECT spine_guard.lock_handoff_tenants(%s::uuid)",
                        (T1,))
                with self.conn.transaction(force_rollback=True):
                    self.conn.execute("SET LOCAL lock_timeout='100ms'")
                    self.conn.execute(
                        "UPDATE spine.tenants SET last_beat_at=last_beat_at "
                        "WHERE tenant_id=%s", (T1,))
        finally:
            self._app_logout()
        assert_guard_census(self.conn)

    def test_handoff_lock_metadata_and_acl_refuse_ddl_drift(self):
        definition = self.conn.execute(
            "SELECT pg_get_functiondef("
            "'spine_guard.lock_handoff_tenants(uuid)'::regprocedure)"
        ).fetchone()[0]
        self.assertIn("t uuid", definition)
        for name, ddl, target in (
            ("reset path", "ALTER FUNCTION "
             "spine_guard.lock_handoff_tenants(uuid) RESET ALL", "helper"),
            ("strict null bypass", "ALTER FUNCTION "
             "spine_guard.lock_handoff_tenants(uuid) STRICT", "helper"),
            ("optional tenant argument",
             definition.replace("t uuid", "t uuid DEFAULT NULL::uuid", 1),
             "helper"),
            ("delegable app execute", "GRANT EXECUTE ON FUNCTION "
             "spine_guard.lock_handoff_tenants(uuid) TO spine_app "
             "WITH GRANT OPTION", "role/privilege"),
            ("tenant column read", "GRANT SELECT(synthetic) ON "
             "spine.tenants TO spine_handoff_lock",
             "protected column ACL drift: spine.tenants.synthetic"),
        ):
            with self.subTest(name=name):
                assert_guard_census(self.conn)
                with self.assertRaises(psycopg.Error) as refused:
                    with self.conn.transaction(force_rollback=True):
                        self.conn.execute(ddl)
                self.assertEqual(refused.exception.sqlstate, "42501")
                self.assertIn("fold_role_owner_guard", str(refused.exception))
                self.assertIn(target, str(refused.exception))
                assert_guard_census(self.conn)

    def test_handoff_lock_membership_requires_explicit_post_ddl_census(self):
        assert_guard_census(self.conn)
        with self.conn.transaction(force_rollback=True):
            # Role membership is a shared-object operation and does not
            # fire ddl_command_end; this is an explicit post-change check.
            self.conn.execute("GRANT spine_handoff_lock TO spine_app "
                              "WITH SET TRUE")
            with self.assertRaises(psycopg.Error) as refused:
                self.conn.execute("SELECT spine_guard.assert_protected_catalog()")
            self.assertEqual(refused.exception.sqlstate, "42501")
            self.assertIn("handoff lock role/privilege drift",
                          str(refused.exception))
        assert_guard_census(self.conn)

    def test_console_membership_requires_explicit_post_ddl_census(self):
        assert_guard_census(self.conn)
        mutations = (
            ("missing edge",
             ("REVOKE spine_console_reader FROM spine_app",),
             "app console reader membership drift"),
            ("SET removed",
             ("REVOKE SET OPTION FOR spine_console_reader FROM spine_app",),
             "app console reader membership drift"),
            ("INHERIT added",
             ("REVOKE spine_console_reader FROM spine_app",
              "GRANT spine_console_reader TO spine_app "
              "WITH ADMIN FALSE, INHERIT TRUE, SET TRUE"),
             "app console reader membership drift"),
            ("ADMIN added",
             ("REVOKE spine_console_reader FROM spine_app",
              "GRANT spine_console_reader TO spine_app "
              "WITH ADMIN TRUE, INHERIT FALSE, SET TRUE"),
             "app console reader membership drift"),
            ("extra app edge",
             ("GRANT spine_console_owner TO spine_app WITH SET TRUE",),
             "app console reader membership drift"),
            ("reader outbound edge",
             ("GRANT spine_fold TO spine_console_reader WITH SET TRUE",),
             "console reader authority drift"),
        )
        for label, statements, refusal in mutations:
            with self.subTest(mutation=label):
                with self.conn.transaction(force_rollback=True):
                    for statement in statements:
                        self.conn.execute(statement)
                    with self.assertRaisesRegex(AssertionError, refusal):
                        assert_guard_census(self.conn)
        assert_guard_census(self.conn)

    def test_console_reader_extra_relation_and_sequence_rights_fail_census(self):
        assert_guard_census(self.conn)
        sequence = self.conn.execute(
            "SELECT n.nspname, c.relname FROM pg_class c "
            "JOIN pg_namespace n ON n.oid=c.relnamespace "
            "WHERE n.nspname='spine' AND c.relkind='S' "
            "ORDER BY c.relname LIMIT 1").fetchone()
        self.assertIsNotNone(sequence, "no spine sequence for reader drift probe")
        cases = (
            ("base table", "GRANT SELECT ON spine.reports "
             "TO spine_console_reader",
             "SELECT has_table_privilege('spine_console_reader',"
             "'spine.reports','SELECT')", "console reader relation rights drift"),
            ("base column", "GRANT SELECT (content_text) ON spine.reports "
             "TO spine_console_reader",
             "SELECT has_any_column_privilege('spine_console_reader',"
             "'spine.reports','SELECT') AND NOT "
             "has_table_privilege('spine_console_reader',"
             "'spine.reports','SELECT')", "console reader relation rights drift"),
            ("base write", "GRANT UPDATE (content_text) ON spine.reports "
             "TO spine_console_reader",
             "SELECT has_any_column_privilege('spine_console_reader',"
             "'spine.reports','UPDATE')", "console reader relation rights drift"),
            ("sequence", sql.SQL("GRANT USAGE ON SEQUENCE {} "
             "TO spine_console_reader").format(sql.Identifier(*sequence)),
             sql.SQL("SELECT has_sequence_privilege("
                     "'spine_console_reader', {}, 'USAGE')").format(
                         sql.Literal(".".join(sequence))),
             "console reader sequence rights drift"),
        )
        for label, mutation, planted, refusal in cases:
            with self.subTest(grant=label):
                with self.conn.transaction(force_rollback=True):
                    self.conn.execute(mutation)
                    self.assertTrue(self.conn.execute(planted).fetchone()[0])
                    with self.assertRaisesRegex(AssertionError, refusal):
                        assert_guard_census(self.conn)
        assert_guard_census(self.conn)

    def test_non_superuser_owner_transfer_pattern_clears_transient_set(self):
        """Local PG18 role semantics, not a managed RDS apply claim."""
        installer = "fold9004_install_probe"
        owner = "fold9004_owner_probe"
        schema = "fold9004_owner_probe"
        self.conn.execute(
            "CREATE ROLE fold9004_install_probe LOGIN CREATEROLE "
            "NOSUPERUSER NOBYPASSRLS PASSWORD 'fictional-install-9004'")
        try:
            self.conn.execute(
                "GRANT USAGE ON SCHEMA spine TO fold9004_install_probe")
            self.conn.execute(
                "CREATE SCHEMA fold9004_owner_probe "
                "AUTHORIZATION fold9004_install_probe")
            dsn = make_conninfo(db_util.DSN, user=installer,
                                password="fictional-install-9004")
            with psycopg.connect(dsn, autocommit=True) as installer_conn:
                self.assertEqual(installer_conn.execute(
                    "SELECT session_user,current_user").fetchone(),
                    (installer, installer))
                installer_conn.execute(
                    "CREATE ROLE fold9004_owner_probe NOLOGIN NOSUPERUSER "
                    "NOBYPASSRLS NOCREATEROLE NOCREATEDB NOREPLICATION "
                    "NOINHERIT")
                installer_conn.execute(
                    "CREATE TABLE fold9004_owner_probe.item(id integer)")
                installer_conn.execute(
                    "CREATE FUNCTION fold9004_owner_probe.f() RETURNS integer "
                    "LANGUAGE sql AS 'SELECT 1'")
                installer_conn.execute(
                    "GRANT USAGE, CREATE ON SCHEMA fold9004_owner_probe "
                    "TO fold9004_owner_probe")
                with self.assertRaises(psycopg.Error) as no_set:
                    installer_conn.execute(
                        "ALTER TABLE fold9004_owner_probe.item "
                        "OWNER TO fold9004_owner_probe")
                self.assertEqual(no_set.exception.sqlstate, "42501")
                installer_conn.execute(
                    "GRANT fold9004_owner_probe TO CURRENT_USER WITH SET TRUE")
                installer_conn.execute(
                    "GRANT fold9004_owner_probe TO CURRENT_USER "
                    "WITH INHERIT FALSE")
                installer_conn.execute(
                    "ALTER TABLE fold9004_owner_probe.item "
                    "OWNER TO fold9004_owner_probe")
                installer_conn.execute(
                    "ALTER FUNCTION fold9004_owner_probe.f() "
                    "OWNER TO fold9004_owner_probe")
                installer_conn.execute(
                    "REVOKE SET OPTION FOR fold9004_owner_probe "
                    "FROM CURRENT_USER")
                installer_conn.execute(
                    "REVOKE CREATE ON SCHEMA fold9004_owner_probe "
                    "FROM fold9004_owner_probe")
                rows = installer_conn.execute(
                    "SELECT admin_option, inherit_option, set_option "
                    "FROM pg_auth_members WHERE roleid=%s::regrole "
                    "AND member=%s::regrole ORDER BY grantor",
                    (owner, installer)).fetchall()
                self.assertTrue(rows, "creator membership was not observed")
                self.assertTrue(any(row[0] for row in rows),
                                "PG18 creator ADMIN edge was not observed")
                self.assertTrue(all(not row[1] and not row[2] for row in rows))
                reach = installer_conn.execute(
                    "SELECT pg_has_role(%s,%s,'SET'), "
                    "pg_has_role(%s,%s,'USAGE'), "
                    "has_schema_privilege(%s,%s,'CREATE')",
                    (installer, owner, installer, owner, owner,
                     schema)).fetchone()
                self.assertEqual(reach, (False, False, False))
                owned = installer_conn.execute(
                    "SELECT pg_get_userbyid(c.relowner), "
                    "pg_get_userbyid(p.proowner) "
                    "FROM pg_class c CROSS JOIN pg_proc p "
                    "WHERE c.oid='fold9004_owner_probe.item'::regclass "
                    "AND p.oid='fold9004_owner_probe.f()'::regprocedure"
                ).fetchone()
                self.assertEqual(owned, (owner, owner))
        finally:
            self.conn.execute("DROP SCHEMA IF EXISTS fold9004_owner_probe CASCADE")
            self.conn.execute("DROP ROLE IF EXISTS fold9004_owner_probe")
            self.conn.execute(
                "REVOKE USAGE ON SCHEMA spine FROM fold9004_install_probe")
            self.conn.execute("DROP ROLE IF EXISTS fold9004_install_probe")
        assert_guard_census(self.conn)

    def test_external_census_rejects_trusted_body_replacements(self):
        """Administrator-controlled wrong bodies must not self-attest."""
        for name, ddl in (
            ("catalog assertion",
             "CREATE OR REPLACE FUNCTION "
             "spine_guard.assert_protected_catalog() RETURNS void "
             "LANGUAGE plpgsql SET search_path = pg_catalog, pg_temp "
             "AS $$BEGIN NULL; END$$"),
            ("event wrapper",
             "CREATE OR REPLACE FUNCTION "
             "spine_guard.fold_role_owner_guard() RETURNS event_trigger "
             "LANGUAGE plpgsql SET search_path = pg_catalog, pg_temp "
             "AS $$BEGIN NULL; END$$"),
            ("tenant context helper",
             "CREATE OR REPLACE FUNCTION spine.current_tenant() "
             "RETURNS uuid LANGUAGE sql STABLE PARALLEL SAFE "
             "SET search_path = pg_catalog "
             "AS $$SELECT NULL::pg_catalog.uuid$$"),
            ("handoff lock helper",
             "CREATE OR REPLACE FUNCTION "
             "spine_guard.lock_handoff_tenants(t uuid) RETURNS void "
             "LANGUAGE plpgsql SECURITY DEFINER "
             "SET search_path = pg_catalog, pg_temp "
             "AS $$BEGIN NULL; END$$"),
            ("handoff lock caller",
             "CREATE OR REPLACE FUNCTION "
             "spine.eh_lock_authority(t uuid, writer boolean DEFAULT false) "
             "RETURNS void LANGUAGE plpgsql AS $$BEGIN NULL; END$$"),
        ):
            with self.subTest(name=name):
                assert_guard_census(self.conn)
                with self.conn.transaction(force_rollback=True):
                    self.conn.execute("SET LOCAL event_triggers = off")
                    self.conn.execute(ddl)
                    self.conn.execute("SET LOCAL event_triggers = on")
                    with self.assertRaisesRegex(
                            AssertionError, "trusted-function body/config/owner"):
                        assert_guard_census(self.conn)
                assert_guard_census(self.conn)


if __name__ == "__main__":
    unittest.main()
