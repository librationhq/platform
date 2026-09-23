"""Real ordinary-role authority publication; no HTTP or acting admission.

Only full publisher/typed-owner/fence modules are used. Fictional privileged
setup is distinct from the ordinary configuration and source-writer subjects.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import threading
import time
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import UUID, uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.pq import TransactionStatus
from psycopg.types.json import Jsonb
import appeal_security_fence as fence
from packages.spine import tenancy
import card_authority_publisher as publisher

_CONFIG = None
METHODS = (
    'test_explicit_node_campus_and_named_backup_assignments_persist',
    'test_app_privileges_and_unowned_calls_cannot_publish',
    'test_wrong_tenant_absent_fence_and_writer_upgrade_refuse',
    'test_typed_proposals_refuse_without_coercion_or_partial_state',
    'test_inactive_missing_and_cross_tenant_operators_refuse',
    'test_hypothesis_missing_and_wrong_type_graph_nodes_refuse',
    'test_stale_graph_release_cannot_publish',
    'test_counterparts_require_same_scope_and_real_visible_backup_edge',
    'test_empty_successor_revokes_current_set_without_erasing_history',
    'test_partial_insert_fault_rolls_back_only_the_publication_savepoint',
    'test_pending_return_is_not_success_after_deferred_commit_failure',
    'test_unpublished_revision_cannot_commit_or_acquire_later_children',
    'test_published_children_history_and_head_cannot_be_rewritten',
    'test_competing_expected_head_serializes_and_refuses_stale_publisher',
    'test_operator_revocation_wait_rechecks_active_identity',
    'test_source_graph_change_wait_precedes_operator_locks_and_rechecks_release',
)
NOW = datetime(2026, 9, 19, tzinfo=timezone.utc)


def configure(*, admin_dsn, app_dsn):
    global _CONFIG
    for dsn, user, password in ((admin_dsn, 'postgres', 'test'),
            (app_dsn, 'spine_app', 'fictional-card-authority')):
        value = urlparse(dsn)
        if (value.scheme != 'postgresql' or value.hostname != '127.0.0.1'
                or value.port != 9866 or value.path != '/postgres' or value.fragment
                or value.username != user or value.password != password
                or parse_qsl(value.query, keep_blank_values=True) != [('connect_timeout', '3')]):
            raise ValueError('Use only the exact fictional loopback 9866 fixture.')
    _CONFIG = admin_dsn, app_dsn


class Job:
    """Each finite job owns and closes its real connection on its own thread."""
    def __init__(self, connect, dsn, operation):
        self.ready, self.done = threading.Event(), threading.Event()
        self.connection = self.pid = self.result = self.error = None
        def run():
            try:
                self.connection = connect(dsn)
                self.pid = self.connection.info.backend_pid
                self.ready.set()
                self.result = operation(self.connection)
            except BaseException as exc:
                self.error = exc
            finally:
                self.ready.set()
                try:
                    if self.connection is not None:
                        self.connection.close()
                finally:
                    self.done.set()
        self.thread = threading.Thread(target=run, name='fictional-card-authority', daemon=False)
        self.thread.start()


class CardAuthorityContracts(unittest.TestCase):
    def setUp(self):
        if _CONFIG is None:
            raise RuntimeError('Use the separately reviewed finite database launcher.')
        self.admin_dsn, self.app_dsn = _CONFIG
        self.writer_dsn = make_conninfo(self.app_dsn, user='authority_fixture_writer',
                                       password='fictional-authority-writer')
        self.source_dsn = make_conninfo(self.app_dsn, user='authority_fixture_source',
                                       password='fictional-authority-source')
        self.jobs = []
        for name, dsn in (('admin', self.admin_dsn), ('observer', self.admin_dsn),
                          ('app', self.app_dsn), ('writer', self.writer_dsn),
                          ('reader', self.writer_dsn), ('source', self.source_dsn)):
            conn = self.connect(dsn)
            setattr(self, name, conn)
            self.addCleanup(conn.close)
        self.addCleanup(self.cleanup_jobs)
        for conn, role in ((self.app, 'spine_app'), (self.writer, 'authority_fixture_writer'),
                            (self.source, 'authority_fixture_source')):
            self.assertEqual(conn.execute('SELECT current_user,rolsuper,rolbypassrls,rolcreatedb,'
                'rolcreaterole,rolreplication FROM pg_roles WHERE rolname=current_user').fetchone(),
                (role, False, False, False, False, False))
            self.assertEqual(conn.execute('SELECT count(*) FROM pg_roles WHERE '
                '(rolsuper OR rolbypassrls) AND pg_has_role(current_user,oid,\'MEMBER\')').fetchone(), (0,))
            for table in ('ratification_authority_heads', 'ratification_authority_revisions',
                          'ratification_authority_seats'):
                self.assertEqual(conn.execute('SELECT relrowsecurity,relforcerowsecurity,'
                    'pg_has_role(current_user,relowner,\'MEMBER\') FROM pg_class '
                    'WHERE oid=%s::regclass', ('spine.'+table,)).fetchone(), (True, True, False))
        self.assertEqual(self.writer.execute("SELECT has_table_privilege(current_user,"
            "'spine.graph_nodes','SELECT'),has_table_privilege(current_user,"
            "'spine.graph_edges','SELECT')").fetchone(), (False, False))
        self.tenant, self.ops = self.new_tenant()
        self.release = 'fictional-authority-'+str(self.tenant)+'-a'
        self.owned(self.source, lambda c: self.seed_graph(c, self.release, '2026-09-18'))
        self.assertIs(publisher.enter_security_admission, fence.enter_security_admission)
        self.assertIs(publisher.assert_tenant_transaction, tenancy.assert_tenant_transaction)

    @staticmethod
    def connect(dsn):
        return psycopg.connect(make_conninfo(dsn, connect_timeout=3,
            options='-c statement_timeout=14000 -c lock_timeout=11000'), autocommit=True)

    @staticmethod
    def record(kind, **values):
        print('AUTHORITY_OBSERVATION '+json.dumps({'kind': kind, **values}, sort_keys=True), flush=True)

    def cleanup_jobs(self):
        alive = []
        for job in self.jobs:
            job.thread.join(timeout=1)
            if job.thread.is_alive() and job.connection is not None:
                try:
                    job.connection.cancel()
                except psycopg.Error:
                    pass
                job.thread.join(timeout=3)
            if job.thread.is_alive():
                alive.append(job.pid)
        self.assertEqual(alive, [], 'Owned database threads survived cancellation.')

    def start(self, operation, *, source=False):
        job = Job(self.connect, self.source_dsn if source else self.writer_dsn, operation)
        self.jobs.append(job)
        self.assertTrue(job.ready.wait(timeout=3))
        self.assertIsNotNone(job.pid, repr(job.error))
        return job

    def finish(self, job, *, error=None):
        self.assertTrue(job.done.wait(timeout=5), 'Database job did not finish after release.')
        job.thread.join(timeout=1)
        self.assertFalse(job.thread.is_alive())
        if error is None:
            if job.error is not None:
                raise job.error
        else:
            self.assertIsInstance(job.error, error)
        return job.result

    def blocked(self, job, owner, prefix, schedule):
        until = time.monotonic()+4
        while time.monotonic() < until:
            row = self.observer.execute('SELECT pg_blocking_pids(pid),wait_event_type,wait_event,query '
                'FROM pg_stat_activity WHERE pid=%s', (job.pid,)).fetchone()
            if row and owner.info.backend_pid in row[0] and row[1] == 'Lock':
                self.assertTrue(row[3].startswith(prefix), row[3][:100])
                locks = self.observer.execute('SELECT locktype,mode FROM pg_locks '
                    'WHERE pid=%s AND NOT granted ORDER BY locktype,mode', (job.pid,)).fetchall()
                self.assertTrue(locks)
                self.record('blocked', schedule=schedule, waiting_pid=job.pid,
                    owner_pid=owner.info.backend_pid, blockers=row[0], wait_event=row[2],
                    query_prefix=prefix, ungranted_locks=locks)
                return
            self.assertFalse(job.done.is_set(), repr(job.error))
            time.sleep(.02)  # Throttle only; actual blocker/query observations establish order.
        self.fail('Required real PostgreSQL blocker was not observed.')

    def new_tenant(self, *, with_fence=True):
        tenant, operators = uuid4(), tuple(uuid4() for _ in range(3))
        with tenancy.tenant_transaction(self.admin, tenant_id=str(tenant)):
            self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
                "VALUES(%s,%s,'Fictional card authority campus',true)",
                (tenant, 'card-authority-'+str(tenant)))
            if with_fence:
                self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)', (tenant,))
            for index, operator in enumerate(operators):
                self.admin.execute('INSERT INTO spine.operators(operator_id,tenant_id,handle,'
                    'display_name,password_hash) VALUES(%s,%s,%s,%s,%s)',
                    (operator, tenant, 'fictional-authority-'+str(index),
                     'Fictional authority operator', '$2b$fictional-not-a-login'))
        return tenant, operators

    def owned(self, conn, operation, *, tenant=None):
        with tenancy.tenant_transaction(conn, tenant_id=str(tenant or self.tenant)):
            return operation(conn)

    def seed_graph(self, conn, release, day):
        fence.enter_source_write(conn, tenant_id=self.tenant)
        conn.execute('INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at) '
            "VALUES(%s,'ontology','fictional-authority-fixture',%s)", (release, day))
        conn.execute('INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) '
            "VALUES(%s,%s,'synthetic-campus-ontology/v0',%s)",
            (self.tenant, release, Jsonb({'fixture': 'fictional-card-authority'})))
        nodes = [('campus', 'campus', 'asserted_fact'), ('space', 'space', 'asserted_fact'),
            ('ordinary-seat', 'duty_seat', 'asserted_fact'),
            ('officer-seat', 'duty_seat', 'asserted_fact'), ('backup-seat', 'duty_seat', 'asserted_fact'),
            ('hypothesis-seat', 'duty_seat', 'hypothesis'), ('hypothesis-space', 'space', 'hypothesis'),
            ('policy-node', 'escalation_policy', 'asserted_fact')]
        for label in ('missing', 'reversed', 'hypothesis'):
            nodes += [(label+'-officer', 'duty_seat', 'asserted_fact'),
                      (label+'-backup', 'duty_seat', 'asserted_fact')]
        for identity, kind, epistemic in nodes:
            conn.execute('INSERT INTO spine.graph_nodes(tenant_id,release_id,ontology_release,node_id,'
                'node_type,label,epistemic_class,provenance,method_model,confidence,expiry) '
                "VALUES(%s,%s,'synthetic-campus-ontology/v0',%s,%s,'Fictional node',%s,%s,"
                "'fictional-fixture',0.5,'2030-01-01 00:00:00+00')",
                (self.tenant, release, identity, kind, epistemic, Jsonb({'fixture': 'fictional-authority'})))
        for src, dst, epistemic in (('officer-seat', 'backup-seat', 'asserted_fact'),
                ('reversed-backup', 'reversed-officer', 'asserted_fact'),
                ('hypothesis-officer', 'hypothesis-backup', 'hypothesis')):
            conn.execute('INSERT INTO spine.graph_edges(tenant_id,release_id,ontology_release,edge_type,'
                'src_node,dst_node,epistemic_class,provenance,method_model,confidence,expiry) '
                "VALUES(%s,%s,'synthetic-campus-ontology/v0','backup_to',%s,%s,%s,%s,"
                "'fictional-fixture',0.5,'2030-01-01 00:00:00+00')",
                (self.tenant, release, src, dst, epistemic, Jsonb({'fixture': 'fictional-authority'})))

    def assignment(self, *, operator=None, seat='ordinary-seat', scope='space', capacity='ordinary', backup=None):
        return publisher.Assignment(operator or self.ops[0], seat,
            'campus_wide' if scope is None else 'node', scope, capacity, backup)

    def named_pair(self, *, prefix=None, scope='space'):
        officer = prefix+'-officer' if prefix else 'officer-seat'
        backup = prefix+'-backup' if prefix else 'backup-seat'
        return (self.assignment(operator=self.ops[1], seat=officer, scope=scope, capacity='shield_officer'),
                self.assignment(operator=self.ops[2], seat=backup, scope=scope, capacity='shield_backup',
                                backup=self.ops[1]))

    def publish(self, conn, **changes):
        args = dict(tenant_id=self.tenant, expected_revision=0, graph_release_id=self.release,
            valid_from=NOW, valid_until=None, issuer_ref='fictional-institution:authority',
            evidence_ref='fictional-record:authority', assignments=(self.assignment(),))
        args.update(changes)
        return publisher.publish_revision(conn, **args)

    def state(self, *, conn=None, tenant=None):
        tenant = tenant or self.tenant
        def read(c):
            head = c.execute('SELECT revision FROM spine.ratification_authority_heads '
                             'WHERE tenant_id=%s', (tenant,)).fetchone()
            revisions = c.execute('SELECT revision,graph_release_id,valid_from,valid_until,issuer_ref,'
                'evidence_ref FROM spine.ratification_authority_revisions '
                'WHERE tenant_id=%s ORDER BY revision', (tenant,)).fetchall()
            seats = c.execute('SELECT revision,assignment_id,operator_id,seat_node_id,scope_kind,'
                'scope_node_id,capacity,backup_for_operator_id FROM spine.ratification_authority_seats '
                'WHERE tenant_id=%s ORDER BY revision,assignment_id', (tenant,)).fetchall()
            return head, revisions, seats
        return read(conn) if conn else self.owned(self.reader, read, tenant=tenant)

    def assert_refused(self, **changes):
        before = self.state()
        with self.assertRaises(publisher.AuthorityPublicationRefused):
            self.owned(self.writer, lambda c: self.publish(c, **changes))
        self.assertEqual(self.state(), before)
        self.assertEqual(self.writer.info.transaction_status, TransactionStatus.IDLE)

    def raw_revision(self, conn, *, revision=1):
        fence.enter_security_admission(conn, tenant_id=self.tenant)
        conn.execute('INSERT INTO spine.ratification_authority_heads(tenant_id) VALUES(%s) '
                     'ON CONFLICT DO NOTHING', (self.tenant,))
        conn.execute('INSERT INTO spine.ratification_authority_revisions(tenant_id,revision,'
            'graph_release_id,valid_from,issuer_ref,evidence_ref) VALUES(%s,%s,%s,%s,%s,%s)',
            (self.tenant, revision, self.release, NOW, 'fictional-issuer', 'fictional-evidence'))

    def test_explicit_node_campus_and_named_backup_assignments_persist(self):
        selected = (self.assignment(), self.assignment(scope=None), *self.named_pair())
        self.assertEqual(self.owned(self.writer, lambda c: self.publish(c, assignments=selected)), 1)
        head, revisions, seats = self.state()
        self.assertEqual(head, (1,))
        self.assertEqual(revisions, [(1, self.release, NOW, None,
            'fictional-institution:authority', 'fictional-record:authority')])
        self.assertEqual({(r[2], *r[3:]) for r in seats},
            {(a.operator_id, a.seat_node_id, a.scope_kind, a.scope_node_id, a.capacity,
              a.backup_for_operator_id) for a in selected})
        self.assertEqual([r[1] for r in seats], [1, 2, 3, 4])
        triggers = self.writer.execute("SELECT count(*),count(*) FILTER(WHERE tgenabled<>'A') "
            "FROM pg_trigger WHERE tgrelid IN ('spine.ratification_authority_heads'::regclass,"
            "'spine.ratification_authority_revisions'::regclass,'spine.ratification_authority_seats'::regclass) "
            "AND NOT tgisinternal AND tgname NOT LIKE 'zz_authority_fixture_%'").fetchone()
        self.assertEqual(triggers, (13, 0))

    def test_app_privileges_and_unowned_calls_cannot_publish(self):
        for table in ('heads', 'revisions', 'seats'):
            self.assertEqual(self.app.execute("SELECT has_table_privilege(current_user,%s,'SELECT'),"
                "has_table_privilege(current_user,%s,'INSERT')", ('spine.ratification_authority_'+table,)*2
                ).fetchone(), (False, False))
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            self.owned(self.app, lambda c: self.publish(c))
        with self.assertRaises(tenancy.TenantContextError):
            self.publish(self.writer)
        self.assertEqual(self.state(), (None, [], []))

    def test_wrong_tenant_absent_fence_and_writer_upgrade_refuse(self):
        other, _ = self.new_tenant(with_fence=False)
        with self.assertRaises(tenancy.TenantContextError):
            self.owned(self.writer, lambda c: self.publish(c), tenant=other)
        with self.assertRaises(fence.SourceFenceUnavailable):
            self.owned(self.writer, lambda c: self.publish(c, tenant_id=other), tenant=other)
        with tenancy.tenant_transaction(self.writer, tenant_id=str(self.tenant)):
            fence.enter_source_write(self.writer, tenant_id=self.tenant)
            with self.assertRaises(fence.SourceFenceModeError):
                self.publish(self.writer)
        # Direct SQL cannot use the held tenant fence to create another
        # tenant's head, even with this fixture's real write privilege.
        with self.assertRaises(psycopg.Error) as mismatch:
            with tenancy.tenant_transaction(self.writer, tenant_id=str(self.tenant)):
                fence.enter_security_admission(self.writer, tenant_id=self.tenant)
                self.writer.execute('INSERT INTO spine.ratification_authority_heads(tenant_id) '
                                    'VALUES(%s)', (other,))
        self.assertEqual(mismatch.exception.sqlstate, 'PFS03')
        self.assertEqual(self.state(), (None, [], []))
        self.assertEqual(self.state(tenant=other), (None, [], []))

    def test_typed_proposals_refuse_without_coercion_or_partial_state(self):
        for changes in ({'tenant_id': str(self.tenant)}, {'expected_revision': True},
                {'expected_revision': -1}, {'expected_revision': 2**63-1},
                {'valid_from': NOW.replace(tzinfo=None)}, {'valid_until': NOW},
                {'issuer_ref': ' padded '}, {'evidence_ref': ''},
                {'assignments': [self.assignment()]},
                {'assignments': (self.assignment(), self.assignment())}):
            with self.subTest(changes=list(changes)):
                self.assert_refused(**changes)
        for args in ((self.ops[0], 'ordinary-seat', 'node', None, 'ordinary'),
                     (self.ops[0], 'ordinary-seat', 'campus_wide', 'space', 'ordinary'),
                     (self.ops[0], 'ordinary-seat', 'node', 'space', 'shield_backup', self.ops[0])):
            with self.assertRaises(publisher.AuthorityPublicationRefused):
                publisher.Assignment(*args)

    def test_inactive_missing_and_cross_tenant_operators_refuse(self):
        other, other_ops = self.new_tenant()
        self.owned(self.source, lambda c: (fence.enter_source_write(c, tenant_id=self.tenant),
            c.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND operator_id=%s',
                      (self.tenant, self.ops[0]))))
        for operator in (self.ops[0], uuid4(), other_ops[0]):
            with self.subTest(operator=str(operator)):
                self.assert_refused(assignments=(self.assignment(operator=operator),))
        self.assertEqual(self.state(tenant=other), (None, [], []))

    def test_hypothesis_missing_and_wrong_type_graph_nodes_refuse(self):
        for changes in ({'seat': 'hypothesis-seat'}, {'scope': 'hypothesis-space'},
                        {'seat': 'missing-node'}, {'scope': 'missing-node'},
                        {'seat': 'space'}, {'scope': 'policy-node'}):
            with self.subTest(changes=changes):
                self.assert_refused(assignments=(self.assignment(**changes),))

    def test_stale_graph_release_cannot_publish(self):
        newer = self.release+'-new'
        self.owned(self.source, lambda c: self.seed_graph(c, newer, '2026-09-19'))
        self.assert_refused()
        self.assertEqual(self.owned(self.writer, lambda c: self.publish(c, graph_release_id=newer)), 1)
        self.assertEqual(self.state()[1][0][1], newer)

    def test_counterparts_require_same_scope_and_real_visible_backup_edge(self):
        officer, backup = self.named_pair()
        for assignments in ((backup,), self.named_pair(prefix='missing'),
                self.named_pair(prefix='reversed'), self.named_pair(prefix='hypothesis'),
                (self.assignment(operator=self.ops[1], seat='officer-seat', scope=None,
                                 capacity='shield_officer'), backup)):
            with self.subTest(assignments=len(assignments)):
                self.assert_refused(assignments=assignments)
        # The reverse obligation belongs to SQL: a lone officer has no backup.
        with self.assertRaises(psycopg.errors.CheckViolation):
            self.owned(self.writer, lambda c: self.publish(c, assignments=(officer,)))
        self.assertEqual(self.state(), (None, [], []))

    def test_empty_successor_revokes_current_set_without_erasing_history(self):
        self.owned(self.writer, lambda c: self.publish(c))
        first = self.state()
        self.assertEqual(self.owned(self.writer,
            lambda c: self.publish(c, expected_revision=1, assignments=())), 2)
        head, revisions, seats = self.state()
        self.assertEqual(head, (2,))
        self.assertEqual(revisions[:1], first[1])
        self.assertEqual(seats, first[2])
        visible = self.owned(self.reader, lambda c: c.execute(
            'SELECT s.assignment_id FROM spine.ratification_authority_heads h '
            'JOIN spine.ratification_authority_seats s USING(tenant_id,revision) '
            'WHERE h.tenant_id=%s', (self.tenant,)).fetchall())
        self.assertEqual(visible, [])
        self.assert_refused(expected_revision=0)

    def test_partial_insert_fault_rolls_back_only_the_publication_savepoint(self):
        with tenancy.tenant_transaction(self.writer, tenant_id=str(self.tenant)):
            self.writer.execute("SELECT set_config('application_name','authority-fixture-partial-refusal',true)")
            with self.assertRaises(psycopg.Error) as failure:
                self.publish(self.writer, assignments=(self.assignment(), self.assignment(scope=None)))
            self.assertEqual(failure.exception.sqlstate, 'PX966')
            self.assertEqual(failure.exception.diag.message_primary, 'Fictional partial authority insert refusal')
            self.assertEqual(self.state(conn=self.writer), (None, [], []))
            self.assertEqual(self.writer.info.transaction_status, TransactionStatus.INTRANS)
            self.writer.execute("SELECT set_config('application_name','authority-fixture-clean',true)")
            self.assertEqual(self.publish(self.writer), 1)
        self.assertEqual(self.state()[0], (1,))
        self.record('partial_savepoint_refusal', sqlstate=failure.exception.sqlstate, fresh_retry_committed=True)

    def test_pending_return_is_not_success_after_deferred_commit_failure(self):
        returned = None
        with self.assertRaises(psycopg.Error) as failure:
            with tenancy.tenant_transaction(self.writer, tenant_id=str(self.tenant)):
                self.writer.execute("SELECT set_config('application_name','authority-fixture-commit-refusal',true)")
                returned = self.publish(self.writer)
                self.assertEqual(returned, 1)
                self.assertEqual(self.state(conn=self.writer)[0], (1,))
                self.assertEqual(self.state(), (None, [], []))
        self.assertEqual(failure.exception.sqlstate, 'PX967')
        self.assertEqual(failure.exception.diag.message_primary, 'Fictional outer authority commit refusal')
        self.assertEqual(returned, 1)
        self.assertEqual(self.writer.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(self.state(), (None, [], []))
        self.assertEqual(self.owned(self.writer, lambda c: self.publish(c)), 1)
        self.record('outer_commit_refusal', sqlstate=failure.exception.sqlstate,
                    returned_before_failure=True, retry_committed=True)

    def test_unpublished_revision_cannot_commit_or_acquire_later_children(self):
        for immediate in (False, True):
            with self.subTest(immediate=immediate):
                with self.assertRaises(psycopg.errors.CheckViolation) as failure:
                    with tenancy.tenant_transaction(self.writer, tenant_id=str(self.tenant)):
                        self.raw_revision(self.writer)
                        self.assertEqual(len(self.state(conn=self.writer)[1]), 1)
                        self.assertEqual(self.state(), (None, [], []))
                        if immediate:
                            self.writer.execute('SET CONSTRAINTS spine.ratification_authority_revision_published IMMEDIATE')
                self.assertEqual(failure.exception.diag.message_primary,
                                 'Authority revision must publish in its assembling transaction')
                self.assertEqual(self.state(), (None, [], []))
        self.assertEqual(self.owned(self.writer, lambda c: self.publish(c)), 1)

    def test_published_children_history_and_head_cannot_be_rewritten(self):
        self.owned(self.writer, lambda c: self.publish(c))
        before = self.state()
        statements = [
            ('UPDATE spine.ratification_authority_heads SET revision=0 WHERE tenant_id=%s', (self.tenant,)),
            ('UPDATE spine.ratification_authority_heads SET revision=3 WHERE tenant_id=%s', (self.tenant,)),
            ('DELETE FROM spine.ratification_authority_heads WHERE tenant_id=%s', (self.tenant,)),
            ('UPDATE spine.ratification_authority_revisions SET evidence_ref=evidence_ref WHERE tenant_id=%s', (self.tenant,)),
            ('DELETE FROM spine.ratification_authority_revisions WHERE tenant_id=%s', (self.tenant,)),
            ('UPDATE spine.ratification_authority_seats SET action=action WHERE tenant_id=%s', (self.tenant,)),
            ('DELETE FROM spine.ratification_authority_seats WHERE tenant_id=%s', (self.tenant,)),
            ('TRUNCATE spine.ratification_authority_heads,spine.ratification_authority_revisions,'
             'spine.ratification_authority_seats', ()),
            ('INSERT INTO spine.ratification_authority_seats(tenant_id,revision,assignment_id,'
             'graph_release_id,operator_id,action,seat_node_id,scope_kind,scope_node_id,capacity) '
             "VALUES(%s,1,2,%s,%s,'operator_ratify','ordinary-seat','node','space','ordinary')",
             (self.tenant, self.release, self.ops[0])),
        ]
        for sql, args in statements:
            with self.subTest(statement=sql.split()[0]):
                with self.assertRaises(psycopg.errors.CheckViolation):
                    with tenancy.tenant_transaction(self.writer, tenant_id=str(self.tenant)):
                        fence.enter_security_admission(self.writer, tenant_id=self.tenant)
                        self.writer.execute(sql, args)
                self.assertEqual(self.state(), before)

    def test_competing_expected_head_serializes_and_refuses_stale_publisher(self):
        with tenancy.tenant_transaction(self.writer, tenant_id=str(self.tenant)):
            self.assertEqual(self.publish(self.writer), 1)
            job = self.start(lambda c: self.owned(c, lambda owned: self.publish(owned)))
            self.blocked(job, self.writer, 'SELECT spine.enter_case_security_admission(', 'same_head')
            self.assertEqual(self.state(), (None, [], []))
        self.finish(job, error=publisher.AuthorityPublicationRefused)
        head, revisions, seats = self.state()
        self.assertEqual((head, len(revisions), len(seats)), ((1,), 1, 1))

    def test_operator_revocation_wait_rechecks_active_identity(self):
        # Ordinary source writer enters its actual shared fence before changing
        # active identity. Publisher must wait at the stronger source entry.
        with tenancy.tenant_transaction(self.source, tenant_id=str(self.tenant)):
            fence.enter_source_write(self.source, tenant_id=self.tenant)
            self.source.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s '
                                'AND operator_id=%s', (self.tenant, self.ops[0]))
            job = self.start(lambda c: self.owned(c, lambda owned: self.publish(owned)))
            self.blocked(job, self.source, 'SELECT spine.enter_case_security_admission(', 'operator_revocation')
        self.finish(job, error=publisher.AuthorityPublicationRefused)
        self.assertEqual(self.state(), (None, [], []))
        self.assertEqual(self.owned(self.reader, lambda c: c.execute('SELECT active FROM spine.operators '
            'WHERE tenant_id=%s AND operator_id=%s', (self.tenant, self.ops[0])).fetchone()), (False,))

    def test_source_graph_change_wait_precedes_operator_locks_and_rechecks_release(self):
        newer = self.release+'-new'
        with tenancy.tenant_transaction(self.source, tenant_id=str(self.tenant)):
            self.seed_graph(self.source, newer, '2026-09-19')
            job = self.start(lambda c: self.owned(c, lambda owned: self.publish(owned)))
            self.blocked(job, self.source, 'SELECT spine.enter_case_security_admission(', 'graph_change')
            # A genuine independent NOWAIT lock proves the blocked publisher has
            # not pre-locked a participating operator while waiting at its fence.
            self.source.execute('SELECT operator_id FROM spine.operators WHERE tenant_id=%s '
                'AND operator_id=%s FOR UPDATE NOWAIT', (self.tenant, self.ops[0]))
            self.record('operator_lock_available_during_source_wait', publisher_pid=job.pid)
        self.finish(job, error=publisher.AuthorityPublicationRefused)
        self.assertEqual(self.state(), (None, [], []))
        self.assertEqual(self.owned(self.writer, lambda c: self.publish(c, graph_release_id=newer)), 1)
        self.assertEqual(self.state()[1][0][1], newer)


def load_tests(loader, tests, pattern):
    found = set(loader.getTestCaseNames(CardAuthorityContracts))
    if found != set(METHODS) or len(METHODS) != 16:
        raise RuntimeError('The exact sixteen authority methods differ.')
    return unittest.TestSuite(CardAuthorityContracts(name) for name in METHODS)
