"""Ordinary PostgreSQL regressions for the owned tenant-transaction boundary.

Uses the normal db_util lifecycle and the platform migration chain. Importing
this module does not start a database or require packet-specific environment
variables. The existing spine_app role receives a fictional login and grants
only on the test relation, all inside its disposable fixture.
"""
import threading
import unittest
from uuid import UUID

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg_pool import ConnectionPool

from packages.spine import tenancy as subject
from packages.spine.tests import db_util

T1 = '00000000-0000-4000-8000-0000000000aa'
T2 = '00000000-0000-4000-8000-0000000000bb'
OBSERVATIONS = []

_FIXTURE = """
-- Fictional isolated test data. Only this runner's disposable database.
INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES
('00000000-0000-4000-8000-0000000000aa','tenant-unit-a','Fictional campus A',true),
('00000000-0000-4000-8000-0000000000bb','tenant-unit-b','Fictional campus B',true);
CREATE SCHEMA tenant_fixture;
CREATE TABLE tenant_fixture.notes (
  tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
  label text NOT NULL,
  PRIMARY KEY(tenant_id,label)
);
ALTER TABLE tenant_fixture.notes ENABLE ROW LEVEL SECURITY;
ALTER TABLE tenant_fixture.notes FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON tenant_fixture.notes
USING (tenant_id=spine.current_tenant());
CREATE FUNCTION tenant_fixture.check_tenant_at_commit() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  IF spine.current_tenant() IS DISTINCT FROM NEW.tenant_id THEN
    RAISE EXCEPTION 'Fictional deferred constraint lost its tenant context';
  END IF;
  IF NEW.label LIKE '%:reject-at-commit' THEN
    RAISE EXCEPTION 'Fictional deferred constraint rejects this test row'
      USING ERRCODE = '23514';
  END IF;
  RETURN NEW;
END $$;
CREATE CONSTRAINT TRIGGER tenant_context_at_commit
AFTER INSERT ON tenant_fixture.notes DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION tenant_fixture.check_tenant_at_commit();
-- Test-only login on the existing app role, inside this disposable database.
ALTER ROLE spine_app LOGIN PASSWORD 'test';
GRANT USAGE ON SCHEMA tenant_fixture TO spine_app;
GRANT SELECT,INSERT ON tenant_fixture.notes TO spine_app;
"""


class TenantTransactionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Register cleanup before startup too: a partially applied disposable
        # fixture must be removed if start_db or fixture creation raises.
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        with psycopg.connect(db_util.DSN, autocommit=True) as admin:
            admin.execute(_FIXTURE)
            OBSERVATIONS.append({
                'server_version': admin.execute('SHOW server_version').fetchone()[0],
                'applied_migrations': admin.execute('SELECT count(*) FROM spine.schema_migrations').fetchone()[0],
                'test_role': 'spine_app',
                'fixture_only_login_and_test_relation_grants': True,
            })
        cls.dsn = make_conninfo(db_util.DSN, user='spine_app', password='test')

    def setUp(self):
        self.conn = psycopg.connect(self.dsn, autocommit=True)
        self.addCleanup(self.conn.close)

    def unit(self, tenant=T1, conn=None):
        self.assertTrue(hasattr(subject, 'tenant_transaction'),
                        'The tenant-transaction owner does not exist in this source.')
        return subject.tenant_transaction(conn or self.conn, tenant_id=tenant)

    def guard(self, cur, tenant=T1):
        self.assertTrue(hasattr(subject, 'assert_tenant_transaction'),
                        'The caller-owned transaction guard does not exist in this source.')
        return subject.assert_tenant_transaction(cur, tenant)

    def add(self, cur, label, tenant=T1):
        cur.execute('INSERT INTO tenant_fixture.notes(tenant_id,label) VALUES (%s,%s)',
                    (tenant, self.id() + ':' + label))

    def labels(self, tenant=T1, conn=None):
        with self.unit(tenant, conn) as held, held.cursor() as cur:
            self.guard(cur, tenant)
            cur.execute('SELECT label FROM tenant_fixture.notes WHERE label LIKE %s ORDER BY label',
                        (self.id() + ':%',))
            return [row[0].split(':')[-1] for row in cur.fetchall()]

    def clean(self, conn=None):
        conn = conn or self.conn
        self.assertEqual(conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
        with conn.cursor() as cur:
            cur.execute("SELECT current_setting('app.tenant_id',true), "
                        "current_setting('app.tenant_transaction',true)")
            self.assertTrue(all(v in (None, '') for v in cur.fetchone()))

    def test_legacy_session_guard_accepts_ambient_context_without_ownership(self):
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        with self.conn.transaction(), self.conn.cursor() as cur:
            subject.assert_session_tenant(cur, T1)
            OBSERVATIONS.append({'legacy_guard_accepts_ambient_session_guc': True})

    def test_internal_guard_refuses_bare_ambient_matching_session(self):
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        with self.conn.transaction(), self.conn.cursor() as cur:
            with self.assertRaises(ValueError):
                self.guard(cur)
            subject.assert_session_tenant(cur, T1)

    def test_real_role_is_nonowner_and_rls_is_forced(self):
        with self.unit() as conn, conn.cursor() as cur:
            self.guard(cur)
            cur.execute('SELECT rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user')
            self.assertEqual(cur.fetchone(), (False, False))
            self.assertEqual(cur.execute('SELECT current_user,session_user').fetchone(),
                             ('spine_app', 'spine_app'))
            cur.execute("SELECT c.relrowsecurity,c.relforcerowsecurity, "
                        "pg_get_userbyid(c.relowner)=current_user FROM pg_class c "
                        "WHERE c.oid='tenant_fixture.notes'::regclass")
            self.assertEqual(cur.fetchone(), (True, True, False))
            cur.execute('SELECT tenant_id FROM spine.tenants')
            self.assertEqual(cur.fetchall(), [(UUID(T1),)])
        self.clean()

    def test_owned_unit_yields_connection_and_canonicalizes_tenant(self):
        with self.unit(T1.upper()) as conn, conn.cursor() as cur:
            self.assertIs(conn, self.conn)
            self.guard(cur, UUID(T1))
            cur.execute("SELECT spine.current_tenant(),current_setting('transaction_isolation')")
            self.assertEqual(cur.fetchone(), (UUID(T1), 'read committed'))
        self.clean()

    def test_same_physical_connection_alternates_two_tenants(self):
        pids = []
        for tenant in (T1, T2, T1):
            with self.unit(tenant) as conn, conn.cursor() as cur:
                self.guard(cur, tenant)
                cur.execute('SELECT pg_backend_pid(),tenant_id FROM spine.tenants')
                row = cur.fetchone()
                self.assertEqual(row[1], UUID(tenant))
                self.assertIsNone(cur.fetchone())
                pids.append(row[0])
            self.clean()
        self.assertEqual(len(set(pids)), 1)
        OBSERVATIONS.append({'direct_reuse_tenants': [T1, T2, T1], 'backend_pids': pids})

    def test_rls_refuses_other_tenants_write(self):
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            with self.unit() as conn, conn.cursor() as cur:
                self.add(cur, 'forbidden', T2)
        self.clean()
        self.assertEqual(self.labels(T2), [])

    def test_commit_remains_visible_to_another_connection(self):
        with self.unit() as conn, conn.cursor() as cur:
            self.add(cur, 'committed')
        with psycopg.connect(self.dsn, autocommit=True) as other:
            self.assertEqual(self.labels(conn=other), ['committed'])
        self.clean()

    def test_body_failure_rolls_back_and_context_is_clean(self):
        with self.assertRaisesRegex(RuntimeError, 'fictional body failure'):
            with self.unit() as conn, conn.cursor() as cur:
                self.add(cur, 'rolled-back')
                raise RuntimeError('fictional body failure')
        self.clean()
        self.assertEqual(self.labels(), [])

    def test_baseexception_also_rolls_back(self):
        with self.assertRaises(KeyboardInterrupt):
            with self.unit() as conn, conn.cursor() as cur:
                self.add(cur, 'interrupted')
                raise KeyboardInterrupt()
        self.clean()
        self.assertEqual(self.labels(), [])

    def test_refused_ambient_owner_does_not_rollback_callers_work(self):
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        with self.conn.transaction(), self.conn.cursor() as cur:
            self.add(cur, 'ambient-survives')
            with self.assertRaises(ValueError):
                with self.unit():
                    self.fail('ambient transaction was adopted')
            cur.execute('SELECT count(*) FROM tenant_fixture.notes WHERE label=%s',
                        (self.id() + ':ambient-survives',))
            self.assertEqual(cur.fetchone(), (1,))
        self.conn.execute('RESET app.tenant_id')
        self.assertEqual(self.labels(), ['ambient-survives'])

    def test_idle_inherited_session_context_refuses_even_when_matching(self):
        for tenant in (T1, T2):
            self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
            with self.assertRaises(ValueError):
                with self.unit(T1):
                    self.fail('session context qualified as local ownership')
            self.assertEqual(self.conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
            self.assertEqual(self.conn.execute('SELECT spine.current_tenant()').fetchone(), (UUID(tenant),))
            self.conn.execute('RESET app.tenant_id')
        with self.unit() as conn, conn.cursor() as cur:
            self.guard(cur)

    def test_non_autocommit_mode_refuses_without_starting_transaction(self):
        self.conn.autocommit = False
        with self.assertRaises(ValueError):
            with self.unit():
                self.fail('incompatible mode was adopted')
        self.assertEqual(self.conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
        self.conn.autocommit = True

    def test_snapshot_modes_refuse_without_changing_the_session_default(self):
        for mode in ('repeatable read', 'serializable'):
            self.conn.execute('SET default_transaction_isolation TO ' + "'" + mode + "'")
            with self.assertRaises(ValueError):
                with self.unit():
                    self.fail('snapshot mode admitted')
            self.assertEqual(self.conn.execute('SHOW default_transaction_isolation').fetchone(), (mode,))
            self.clean()
        self.conn.execute("SET default_transaction_isolation TO 'read committed'")
        with self.unit() as conn, conn.cursor() as cur:
            self.guard(cur)

    def test_malformed_tenants_refuse_before_entering(self):
        for tenant in (None, True, [], 'not-a-uuid', ''):
            with self.subTest(tenant=repr(tenant)), self.assertRaises(ValueError):
                with self.unit(tenant):
                    self.fail('invalid tenant admitted')
            self.clean()

    def test_nested_helper_refuses_but_owned_unit_survives(self):
        with self.unit() as conn, conn.cursor() as cur:
            for tenant in (T1, T2):
                with self.assertRaises(ValueError):
                    with self.unit(tenant):
                        self.fail('nested owner admitted')
                self.guard(cur)
            self.add(cur, 'outer')
        self.assertEqual(self.labels(), ['outer'])

    def test_same_tenant_domain_savepoint_rollback_remains_usable(self):
        with self.unit() as conn, conn.cursor() as cur:
            self.add(cur, 'before')
            with self.assertRaises(psycopg.errors.DivisionByZero):
                with conn.transaction():
                    self.guard(cur)
                    self.add(cur, 'savepoint-rolled-back')
                    cur.execute('SELECT 1/0')
            self.guard(cur)
            self.add(cur, 'after')
        self.assertEqual(self.labels(), ['after', 'before'])

    def test_wrong_local_context_refuses_and_exit_rolls_back(self):
        with self.assertRaises(ValueError):
            with self.unit() as conn, conn.cursor() as cur:
                self.add(cur, 'must-rollback')
                cur.execute("SELECT set_config('app.tenant_id',%s,true)", (T2,))
        self.clean()
        self.assertEqual(self.labels(), [])

    def test_guard_refuses_a_different_requested_tenant(self):
        with self.unit() as conn, conn.cursor() as cur:
            with self.assertRaises(ValueError):
                self.guard(cur, T2)
            self.guard(cur)

    def test_other_connection_cannot_borrow_registered_ownership(self):
        with psycopg.connect(self.dsn, autocommit=True) as other:
            with self.unit() as conn, conn.cursor() as cur:
                with other.transaction(), other.cursor() as foreign:
                    foreign.execute("SELECT set_config('app.tenant_id',%s,true)", (T1,))
                    with self.assertRaises(ValueError):
                        self.guard(foreign)
                self.guard(cur)

    def test_other_thread_cannot_borrow_registered_ownership(self):
        results = []
        with self.unit() as conn, conn.cursor() as cur:
            def probe():
                try:
                    with conn.cursor() as foreign:
                        self.guard(foreign)
                except ValueError:
                    results.append('refused')
                except BaseException as exc:
                    results.append(type(exc).__name__)
            worker = threading.Thread(target=probe)
            worker.start(); worker.join(3)
            self.assertFalse(worker.is_alive())
            self.assertEqual(results, ['refused'])
            self.guard(cur)

    def test_manual_transaction_replacement_does_not_keep_ownership(self):
        with self.assertRaises(ValueError):
            with self.unit() as conn, conn.cursor() as cur:
                cur.execute('COMMIT')
                cur.execute('BEGIN')
                cur.execute("SELECT set_config('app.tenant_id',%s,true)", (T1,))
                self.guard(cur)
        self.clean()

    def test_session_assignment_cannot_leak_after_successful_owned_unit(self):
        with self.unit() as conn, conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            self.add(cur, 'committed-with-clean-baseline')
        self.clean()
        self.assertEqual(self.labels(), ['committed-with-clean-baseline'])

    def test_deferred_constraint_keeps_tenant_context_through_commit(self):
        with self.unit() as conn, conn.cursor() as cur:
            self.add(cur, 'deferred-check')
        self.clean()
        self.assertEqual(self.labels(), ['deferred-check'])

    def test_deferred_commit_failure_cleans_ownership_for_next_durable_unit(self):
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.unit() as conn, conn.cursor() as cur:
                self.add(cur, 'reject-at-commit')
                # The constraint is deferred; the insert itself succeeded.
                self.assertEqual(cur.rowcount, 1)
        self.clean()
        with self.unit() as conn, conn.cursor() as cur:
            self.guard(cur)
            self.add(cur, 'later-durable')
        self.assertEqual(self.labels(), ['later-durable'])

    def test_after_rollback_independent_durable_unit_still_commits(self):
        with self.unit() as conn, conn.cursor() as cur:
            self.add(cur, 'one')
        with self.assertRaises(RuntimeError):
            with self.unit() as conn, conn.cursor() as cur:
                self.add(cur, 'two-rolled-back')
                raise RuntimeError('fictional late failure')
        with self.unit() as conn, conn.cursor() as cur:
            self.add(cur, 'three')
        with psycopg.connect(self.dsn, autocommit=True) as other:
            self.assertEqual(self.labels(conn=other), ['one', 'three'])

    def test_database_error_cleans_ownership_before_next_unit(self):
        with self.assertRaises(psycopg.errors.DivisionByZero):
            with self.unit() as conn, conn.cursor() as cur:
                cur.execute('SELECT 1/0')
        self.clean()
        with self.conn.transaction(), self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,true)", (T1,))
            with self.assertRaises(ValueError):
                self.guard(cur)
        with self.unit() as conn, conn.cursor() as cur:
            self.guard(cur)

    def test_closed_connection_is_refused(self):
        self.conn.close()
        with self.assertRaises(ValueError):
            with self.unit():
                self.fail('closed connection admitted')

    def test_read_only_read_committed_unit_works(self):
        self.conn.execute('SET default_transaction_read_only TO on')
        with self.unit() as conn, conn.cursor() as cur:
            self.guard(cur)
            self.assertEqual(cur.execute('SELECT tenant_id FROM spine.tenants').fetchall(), [(UUID(T1),)])
        self.clean()

    def test_actual_client_pool_reuses_one_backend_without_tenant_residue(self):
        pids = []
        with ConnectionPool(self.dsn, kwargs={'autocommit': True}, min_size=1, max_size=1,
                            timeout=3) as pool:
            pool.wait(timeout=3)
            for tenant in (T1, T2, T1):
                with pool.connection() as conn:
                    self.clean(conn)
                    with self.unit(tenant, conn) as held, held.cursor() as cur:
                        self.guard(cur, tenant)
                        rows = cur.execute('SELECT pg_backend_pid(),tenant_id FROM spine.tenants').fetchall()
                        self.assertEqual([x[1] for x in rows], [UUID(tenant)])
                        pids.append(rows[0][0])
                    self.clean(conn)
        self.assertEqual(len(set(pids)), 1)
        OBSERVATIONS.append({'client_pool_reuse_tenants': [T1, T2, T1], 'backend_pids': pids,
                             'not_server_transaction_proxy': True})
