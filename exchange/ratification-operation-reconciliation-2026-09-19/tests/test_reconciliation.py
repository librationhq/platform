"""Actual source/receipt/publisher classification, not HTTP or authority issuance.

Review contexts and their four state sections are explicitly fictional inputs.
No product callable or SQL result is replaced. Real roles, source locks and the
actual publisher establish the finite database observations below.
"""
from dataclasses import replace
import json
import threading
import time
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import UUID, uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.types.json import Jsonb
import appeal_security_fence as fence
from packages.spine import tenancy
from packages.spine.store import fold
from packages.spine.triage import ratify as producer
import ratification_review_binding as binding
import ratification_operation_reconciliation as subject


_CONFIG = None
KEY = b'fictional-reconciliation-review-key'
ACTOR = 'fictional-reconciliation-keeper'
REASON = '  Fictional exact reason\nwith preserved spacing.  '
PROPOSAL = binding.Proposal('access.entrance', 'fictional-reconciliation-space', 'routine', True, REASON)
METHODS = (
    'test_pending_sealed_erasure_and_later_act_keep_the_original_exact_receipt',
    'test_real_quarantine_and_erased_or_edited_quarantine_remain_distinct',
    'test_raw_mismatch_and_retained_only_never_become_absence',
    'test_coverage_controls_absence_without_suppressing_exact_existing_receipts',
    'test_binding_owner_and_prior_admission_refuse_without_disclosing_records',
    'test_competing_first_producer_commit_and_rollback_are_observed_after_fence_wait',
    'test_publisher_and_reader_each_block_the_other_in_their_actual_ownership_order',
    'test_quarantine_eraser_and_reader_each_observe_the_actual_retention_order',
    'test_pending_eraser_and_reader_preserve_witness_after_actual_commit_or_rollback',
)


def configure(*, admin_dsn, app_dsn):
    global _CONFIG
    for dsn, user, password in ((admin_dsn, 'postgres', 'test'),
            (app_dsn, 'spine_app', 'fictional-operation-reconciliation')):
        value = urlparse(dsn)
        if (value.scheme != 'postgresql' or value.hostname != '127.0.0.1'
                or value.port != 9865 or value.path != '/postgres' or value.fragment
                or value.username != user or value.password != password
                or parse_qsl(value.query, keep_blank_values=True) != [('connect_timeout', '3')]):
            raise ValueError('Use only the exact fictional loopback 9865 fixture.')
    _CONFIG = admin_dsn, app_dsn


class RollbackFixture(Exception):
    pass


class ReconciliationContracts(unittest.TestCase):
    def setUp(self):
        if _CONFIG is None:
            raise RuntimeError('Use the separately reviewed database launcher.')
        self.jobs = []
        self.tenant = str(uuid4())
        self.operator = uuid4()
        self.eraser_dsn = make_conninfo(_CONFIG[1], user='reconciliation_eraser',
                                        password='fictional-reconciliation-eraser')
        for name, dsn in (('admin', _CONFIG[0]), ('app', _CONFIG[1]),
                          ('reader', _CONFIG[1]), ('eraser', self.eraser_dsn)):
            conn = self.connect(dsn)
            setattr(self, name, conn)
            self.addCleanup(conn.close)
        self.addCleanup(self.cleanup_jobs)
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
                "VALUES(%s,%s,'Fictional operation reconciliation campus',true)",
                (self.tenant, 'operation-reconciliation-'+self.tenant))
            self.admin.execute('INSERT INTO spine.case_security_fences '
                '(tenant_id,ratification_capture_complete) VALUES(%s,true)', (self.tenant,))
        for conn, role in ((self.app, 'spine_app'), (self.eraser, 'reconciliation_eraser')):
            self.assertEqual(conn.execute('SELECT current_user,rolsuper,rolbypassrls,rolcreatedb,'
                'rolcreaterole,rolreplication FROM pg_roles WHERE rolname=current_user').fetchone(),
                (role, False, False, False, False, False))
            self.assertEqual(conn.execute("SELECT count(*) FROM pg_roles WHERE "
                "(rolsuper OR rolbypassrls OR rolname='ratification_source_writer') "
                "AND pg_has_role(current_user,oid,'MEMBER')").fetchone(), (0,))
            for table in ('event_staging', 'staging_quarantine', 'ratification_staging_sources'):
                self.assertEqual(conn.execute('SELECT relrowsecurity,relforcerowsecurity,'
                    "pg_has_role(current_user,relowner,'MEMBER') FROM pg_class "
                    'WHERE oid=%s::regclass', ('spine.'+table,)).fetchone(), (True, True, False))
            self.assertEqual(conn.execute("SELECT current_setting('row_security')").fetchone(), ('on',))
        self.assertEqual(self.app.execute("SELECT has_table_privilege(current_user,"
            "'spine.event_staging','DELETE')").fetchone(), (False,))
        self.assertEqual(self.eraser.execute("SELECT has_table_privilege(current_user,"
            "'spine.event_staging','DELETE'),has_column_privilege(current_user,"
            "'spine.event_staging','payload','SELECT'),has_table_privilege(current_user,"
            "'spine.event_staging','INSERT')").fetchone(), (True, False, False))
        for table in ('event_staging', 'staging_quarantine'):
            self.assertEqual(self.app.execute('SELECT has_table_privilege(current_user,%s,\'SELECT\'),'
                'has_table_privilege(current_user,%s,\'UPDATE\')',
                ('spine.'+table, 'spine.'+table)).fetchone(), (True, True))
        self.assertIs(subject.enter_security_admission, fence.enter_security_admission)

    @staticmethod
    def connect(dsn, name='reconciliation-main'):
        return psycopg.connect(make_conninfo(dsn, connect_timeout=3, application_name=name,
            options='-c statement_timeout=8000 -c lock_timeout=5000'), autocommit=True)

    def owned(self, conn, function, *, admission=False):
        with tenancy.tenant_transaction(conn, tenant_id=self.tenant):
            if admission:
                fence.enter_security_admission(conn, tenant_id=self.tenant)
            return function(conn)

    def card(self):
        card = uuid4()
        def create(conn):
            fence.enter_source_write(conn, tenant_id=self.tenant)
            conn.execute("INSERT INTO spine.cards(tenant_id,card_id,base) VALUES(%s,%s,'triage_review')",
                         (self.tenant, card))
        self.owned(self.admin, create)
        return card

    @staticmethod
    def body():
        return dict(issue_class=PROPOSAL.issue_class, entities=[PROPOSAL.entity_ref],
            urgency=PROPOSAL.urgency, safety_adjacent=PROPOSAL.safety_adjacent, ratification_reason=REASON)

    def operation(self, card=None, *, prior='first'):
        card = self.card() if card is None else card
        context = binding.Context(UUID(self.tenant), card, self.operator, ACTOR)
        literal = 'claim.ratified' if prior == 'first' else 'claim.reratified'
        payload = self.body()
        if prior != 'first':
            payload['supersedes_seq'] = prior
        # Fictional review inputs; this is not a tested production authority issuer.
        token = binding.prepare_review(context=context, proposal=PROPOSAL,
            review_state=dict(card={'fixture_card': str(card)}, sources={},
                              authority={'fictional_fixture': True}, predecessor={'seq': prior}),
            expected_literal=literal, expected_payload=payload, review_key=KEY)
        operation = binding.authenticate_operation(token, context=context, proposal=PROPOSAL, review_key=KEY)
        return dict(context=context, token=token, id=operation.operation_id, card=card)

    def stage(self, operation, conn=None):
        def act(c):
            return producer.ratify(c, tenant_id=self.tenant, card_id=str(operation['card']),
                issue_class=PROPOSAL.issue_class, entity_ref=PROPOSAL.entity_ref, urgency=PROPOSAL.urgency,
                safety_adjacent=True, reason=REASON, actor_ref=ACTOR, staging_id=operation['id'])
        return act(conn) if conn is not None else self.owned(self.app, act)

    def read(self, operation, conn=None, **changes):
        arguments = dict(envelope=operation['token'], context=operation['context'],
                         proposal=PROPOSAL, review_key=KEY)
        arguments.update(changes)
        return subject.reconcile_operation(conn, **arguments) if conn is not None else self.owned(
            self.reader, lambda c: subject.reconcile_operation(c, **arguments), admission=True)

    def publish(self, *, poison=False, conn=None):
        def act(c):
            if poison:
                c.execute("SELECT set_config('application_name','reconciliation-poison',true)")
            return fold.fold_staging(c, tenant_id=self.tenant)
        return act(conn) if conn is not None else self.owned(self.app, act)

    def erase(self, operation, *, quarantine=None, conn=None):
        def act(c):
            if quarantine is None:
                return c.execute('DELETE FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s',
                                 (self.tenant, operation['id'])).rowcount
            return c.execute('DELETE FROM spine.staging_quarantine WHERE tenant_id=%s AND quarantine_id=%s',
                             (self.tenant, quarantine)).rowcount
        return act(conn) if conn is not None else self.owned(self.eraser, act)

    def counts(self):
        return self.owned(self.reader, lambda c: tuple(c.execute(
            'SELECT count(*) FROM spine.'+table+' WHERE tenant_id=%s', (self.tenant,)).fetchone()[0]
            for table in ('event_staging', 'ratification_staging_sources', 'event_staging_outcomes')))

    def start(self, function, *, eraser=False):
        job = type('Job', (), {})()
        job.name = 'oprec-'+uuid4().hex
        job.release, job.ready, job.done = threading.Event(), threading.Event(), threading.Event()
        job.conn = job.result = job.error = None
        def run():
            try:
                with self.connect(self.eraser_dsn if eraser else _CONFIG[1], job.name) as conn:
                    job.conn = conn
                    job.pid = conn.info.backend_pid
                    job.ready.set()
                    with tenancy.tenant_transaction(conn, tenant_id=self.tenant):
                        job.result = function(conn, job)
            except BaseException as exc:
                job.error = exc
            finally:
                job.done.set()
        job.thread = threading.Thread(target=run, name=job.name)
        self.jobs.append(job)
        job.thread.start()
        self.assertTrue(job.ready.wait(3), 'The actual worker connection did not become ready.')
        return job

    def wait_blocked(self, job, blocker):
        deadline = time.monotonic()+3
        while time.monotonic() < deadline and not job.done.is_set():
            blockers = self.admin.execute('SELECT pg_blocking_pids(%s)', (job.pid,)).fetchone()[0]
            if blocker in blockers:
                print('RECONCILIATION_OBSERVATION '+json.dumps(
                    dict(kind='actual_pg_blocking_pids', waiter=job.pid, blocker=blocker)), flush=True)
                return
            job.done.wait(.01)
        self.fail('Expected actual PostgreSQL blocking was not observed: '+repr(job.error))

    def join(self, job):
        self.assertTrue(job.done.wait(6), 'An owned test worker did not finish.')
        job.thread.join(1)
        self.assertFalse(job.thread.is_alive())
        if job.error is not None:
            raise job.error
        return job.result

    def cleanup_jobs(self):
        for job in self.jobs:
            job.release.set()
        for job in self.jobs:
            if job.thread.is_alive() and job.conn is not None and not job.conn.closed:
                try:
                    job.conn.cancel()
                except psycopg.Error:
                    # A finishing backend can disappear during cancellation;
                    # still join every owned thread and assert actual closure.
                    pass
        for job in self.jobs:
            job.thread.join(6)
            self.assertFalse(job.thread.is_alive(), 'An owned test thread survived cleanup.')

    def test_pending_sealed_erasure_and_later_act_keep_the_original_exact_receipt(self):
        first = self.operation()
        self.assertEqual(self.stage(first), first['id'])
        for _ in range(2):
            self.assertEqual(self.read(first), {'status': 'pending'})
        self.assertEqual(self.counts(), (1,1,0))
        self.assertEqual(self.publish(), {'sealed': 1, 'quarantined': 0})
        receipt = self.read(first)
        self.assertEqual(set(receipt), {'status','event_id'})
        self.assertEqual(receipt['status'], 'sealed')
        self.assertEqual(self.erase(first), 1)
        self.assertEqual(self.read(first), receipt)
        seq = self.owned(self.reader, lambda c: c.execute('SELECT seq FROM spine.events '
            'WHERE tenant_id=%s AND event_id=%s', (self.tenant, UUID(receipt['event_id']))).fetchone()[0])
        second = self.operation(first['card'], prior=seq)
        self.assertNotEqual(first['id'], second['id'])
        self.assertEqual(self.stage(second), second['id'])
        self.assertEqual(self.publish(), {'sealed': 1, 'quarantined': 0})
        self.assertEqual(self.read(first), receipt)
        self.assertNotEqual(self.read(second)['event_id'], receipt['event_id'])
        self.assertEqual(self.counts(), (1,2,2))

    def test_real_quarantine_and_erased_or_edited_quarantine_remain_distinct(self):
        for change in ('delete', 'edit'):
            with self.subTest(change=change):
                operation = self.operation(); self.stage(operation)
                self.assertEqual(self.publish(poison=True), {'sealed': 0, 'quarantined': 1})
                receipt = self.read(operation)
                self.assertEqual(set(receipt), {'status','quarantine_id'})
                self.assertEqual(receipt['status'], 'quarantined')
                identity = UUID(receipt['quarantine_id'])
                reason = self.owned(self.reader, lambda c: c.execute('SELECT reason FROM '
                    'spine.staging_quarantine WHERE tenant_id=%s AND quarantine_id=%s',
                    (self.tenant, identity)).fetchone()[0])
                self.assertEqual(reason, 'unfoldable staging row: CheckViolation')
                self.assertEqual(self.erase(operation), 1)
                self.assertEqual(self.read(operation), receipt)
                if change == 'delete':
                    self.assertEqual(self.erase(operation, quarantine=identity), 1)
                else:
                    self.owned(self.app, lambda c: c.execute('UPDATE spine.staging_quarantine '
                        "SET staging_row=staging_row || '{\"extra\":true}'::jsonb "
                        'WHERE tenant_id=%s AND quarantine_id=%s', (self.tenant, identity)))
                    self.assertEqual(self.owned(self.reader, lambda c: c.execute(
                        'SELECT fold_binding_available FROM spine.staging_quarantine '
                        'WHERE tenant_id=%s AND quarantine_id=%s', (self.tenant, identity)).fetchone()), (False,))
                self.assertEqual(self.read(operation), {'status': 'unavailable'})

    def test_raw_mismatch_and_retained_only_never_become_absence(self):
        for change in ('reason', 'actor', 'extra'):
            with self.subTest(change=change):
                operation = self.operation(); self.stage(operation)
                raw = dict(self.body(), _actor={'type':'human','ref':ACTOR})
                if change == 'reason': raw['ratification_reason'] = REASON.strip()
                if change == 'actor': raw['_actor']['type'] = 'system_job'
                if change == 'extra': raw['extra'] = True
                self.owned(self.app, lambda c: c.execute('UPDATE spine.event_staging SET payload=%s '
                    'WHERE tenant_id=%s AND staging_id=%s', (Jsonb(raw), self.tenant, operation['id'])))
                self.assertEqual(self.read(operation), {'status': 'unavailable'})
                self.assertEqual(self.erase(operation), 1)
                self.assertEqual(self.read(operation), {'status': 'unavailable'})
        self.assertEqual(self.counts(), (0,3,0))

    def test_coverage_controls_absence_without_suppressing_exact_existing_receipts(self):
        missing, present = self.operation(), self.operation()
        self.assertEqual(self.read(missing), {'status': 'absent'})
        self.stage(present)
        self.owned(self.app, lambda c: c.execute('SELECT spine.invalidate_ratification_capture(%s)',
                                               (self.tenant,)), admission=True)
        self.assertEqual(self.read(missing), {'status': 'unavailable'})
        self.assertEqual(self.read(present), {'status': 'pending'})
        self.assertEqual(self.publish(), {'sealed': 1, 'quarantined': 0})
        self.assertEqual(self.read(present)['status'], 'sealed')
        self.assertEqual(self.counts(), (1,1,1))

    def test_binding_owner_and_prior_admission_refuse_without_disclosing_records(self):
        operation = self.operation(); self.stage(operation)
        before = self.counts()
        with self.assertRaises(tenancy.TenantContextError):
            self.read(operation, self.app)
        for mode in ('none', 'write'):
            with tenancy.tenant_transaction(self.app, tenant_id=self.tenant):
                if mode == 'write': fence.enter_source_write(self.app, tenant_id=self.tenant)
                with self.assertRaisesRegex(fence.SourceFenceStateError, 'prior security admission'):
                    self.read(operation, self.app)
                self.assertEqual(self.app.execute('SELECT spine.case_source_fence_mode(%s)',
                    (self.tenant,)).fetchone(), (mode,))
        for field in ('tenant_id', 'card_id', 'operator_id'):
            with self.assertRaises(binding.BindingRefused):
                self.read(operation, self.app, context=replace(operation['context'], **{field:uuid4()}))
        for change in ({'review_key':b'fictional-wrong-key'},
                       {'proposal':replace(PROPOSAL, reason=REASON.strip())}, {'envelope':'invalid'}):
            with self.assertRaises(binding.BindingRefused): self.read(operation, self.app, **change)
        # This deliberately minimal eraser has no fence EXECUTE privilege.
        # A real SQL privilege error must remain an error, never "absent".
        with self.assertRaises(psycopg.errors.InsufficientPrivilege) as denied:
            self.owned(self.eraser, lambda c: self.read(operation, c))
        self.assertEqual(denied.exception.sqlstate, '42501')
        renamed = replace(operation['context'], actor_ref='fictional-new-handle')
        self.assertEqual(self.read(operation, context=renamed), {'status':'pending'})
        self.assertEqual(self.counts(), before)

    def test_competing_first_producer_commit_and_rollback_are_observed_after_fence_wait(self):
        for commit in (True, False):
            with self.subTest(commit=commit):
                operation = self.operation()
                try:
                    with tenancy.tenant_transaction(self.app, tenant_id=self.tenant):
                        self.assertEqual(self.stage(operation, self.app), operation['id'])
                        job = self.start(lambda c,j: (fence.enter_security_admission(c, tenant_id=self.tenant),
                                                     self.read(operation,c))[1])
                        self.wait_blocked(job, self.app.info.backend_pid)
                        if not commit: raise RollbackFixture()
                except RollbackFixture:
                    pass
                self.assertEqual(self.join(job), {'status': 'pending' if commit else 'absent'})
                if not commit:
                    self.assertEqual(self.stage(operation), operation['id'])
                    self.assertEqual(self.read(operation), {'status':'pending'})
        self.assertEqual(self.counts(), (2,2,0))

    def test_publisher_and_reader_each_block_the_other_in_their_actual_ownership_order(self):
        for commit in (True, False):
            with self.subTest(publisher_first_commit=commit):
                operation = self.operation(); self.stage(operation)
                try:
                    with tenancy.tenant_transaction(self.app, tenant_id=self.tenant):
                        self.assertEqual(self.publish(conn=self.app), {'sealed':1,'quarantined':0})
                        job = self.start(lambda c,j: (fence.enter_security_admission(c,tenant_id=self.tenant),
                                                     self.read(operation,c))[1])
                        self.wait_blocked(job, self.app.info.backend_pid)
                        if not commit: raise RollbackFixture()
                except RollbackFixture:
                    pass
                receipt = self.join(job)
                self.assertEqual(receipt['status'], 'sealed' if commit else 'pending')
                if not commit: self.assertEqual(self.publish(), {'sealed':1,'quarantined':0})
        operation = self.operation(); self.stage(operation)
        with tenancy.tenant_transaction(self.reader, tenant_id=self.tenant):
            fence.enter_security_admission(self.reader, tenant_id=self.tenant)
            self.assertEqual(self.read(operation,self.reader), {'status':'pending'})
            job = self.start(lambda c,j: self.publish(conn=c))
            self.wait_blocked(job, self.reader.info.backend_pid)
        self.assertEqual(self.join(job), {'sealed':1,'quarantined':0})
        self.assertEqual(self.read(operation)['status'], 'sealed')

    def test_quarantine_eraser_and_reader_each_observe_the_actual_retention_order(self):
        for commit in (True, False):
            with self.subTest(eraser_first_commit=commit):
                operation = self.operation(); self.stage(operation)
                self.assertEqual(self.publish(poison=True), {'sealed':0,'quarantined':1})
                receipt = self.read(operation); self.assertEqual(receipt['status'],'quarantined')
                identity = UUID(receipt['quarantine_id'])
                try:
                    with tenancy.tenant_transaction(self.eraser, tenant_id=self.tenant):
                        self.assertEqual(self.erase(operation,quarantine=identity,conn=self.eraser),1)
                        job = self.start(lambda c,j: (fence.enter_security_admission(c,tenant_id=self.tenant),
                                                     self.read(operation,c))[1])
                        self.wait_blocked(job,self.eraser.info.backend_pid)
                        if not commit: raise RollbackFixture()
                except RollbackFixture:
                    pass
                self.assertEqual(self.join(job), {'status':'unavailable'} if commit else receipt)
        operation = self.operation(); self.stage(operation)
        self.assertEqual(self.publish(poison=True), {'sealed':0,'quarantined':1})
        receipt = self.read(operation); identity=UUID(receipt['quarantine_id'])
        with tenancy.tenant_transaction(self.reader, tenant_id=self.tenant):
            fence.enter_security_admission(self.reader,tenant_id=self.tenant)
            self.assertEqual(self.read(operation,self.reader),receipt)
            job=self.start(lambda c,j:self.erase(operation,quarantine=identity,conn=c),eraser=True)
            self.wait_blocked(job,self.reader.info.backend_pid)
        self.assertEqual(self.join(job),1)
        self.assertEqual(self.read(operation),{'status':'unavailable'})

    def test_pending_eraser_and_reader_preserve_witness_after_actual_commit_or_rollback(self):
        for commit in (True, False):
            with self.subTest(eraser_first_commit=commit):
                operation = self.operation(); self.stage(operation)
                try:
                    with tenancy.tenant_transaction(self.eraser, tenant_id=self.tenant):
                        self.assertEqual(self.erase(operation,conn=self.eraser),1)
                        job = self.start(lambda c,j: (fence.enter_security_admission(c,tenant_id=self.tenant),
                                                     self.read(operation,c))[1])
                        self.wait_blocked(job,self.eraser.info.backend_pid)
                        if not commit: raise RollbackFixture()
                except RollbackFixture:
                    pass
                self.assertEqual(self.join(job), {'status':'unavailable' if commit else 'pending'})
        operation = self.operation(); self.stage(operation)
        with tenancy.tenant_transaction(self.reader, tenant_id=self.tenant):
            fence.enter_security_admission(self.reader,tenant_id=self.tenant)
            self.assertEqual(self.read(operation,self.reader),{'status':'pending'})
            job=self.start(lambda c,j:self.erase(operation,conn=c),eraser=True)
            self.wait_blocked(job,self.reader.info.backend_pid)
        self.assertEqual(self.join(job),1)
        self.assertEqual(self.read(operation),{'status':'unavailable'})
        self.assertEqual(self.counts(),(1,3,0))


def load_tests(loader, tests, pattern):
    return unittest.TestSuite(ReconciliationContracts(name) for name in METHODS)
