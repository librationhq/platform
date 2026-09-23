"""Full-module successor of the unchanged six stale-opening contract methods.

Actual combined escalation/worker identity and ordinary PostgreSQL; not run.
Fictional structural rows do not qualify assignment, delivery, fold or proof.
"""
from contextlib import contextmanager
import threading
import time
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.pq import TransactionStatus

from packages.spine import escalation, worker
import appeal_security_fence as fence
from packages.spine import tenancy
from owner_regression_boundary import OwnerBoundary

_CONFIG = None
ACTOR = {'type': 'system_job', 'ref': 'escalation.sweep'}
ZERO = {'notice_tasks': 0, 'card_tasks': 0, 'ack_tasks': 0}
FAILED_CARDS = {'late': '00000000-0000-4000-8000-000000009611',
                'commit': '00000000-0000-4000-8000-000000009612'}


def configure(admin_dsn, app_dsn):
    global _CONFIG
    admin, app = urlsplit(admin_dsn), urlsplit(app_dsn)
    for value in (admin, app):
        if (value.scheme != 'postgresql' or value.hostname != '127.0.0.1'
                or value.port != 9854 or value.path != '/postgres' or value.fragment
                or parse_qs(value.query, keep_blank_values=True) != {'connect_timeout': ['3']}):
            raise ValueError('Explicit isolated loopback PostgreSQL DSNs are required.')
    if (admin.port != app.port or admin.username != 'postgres' or admin.password != 'test'
            or app.username != 'spine_app' or app.password != 'fictional-stale-owner'):
        raise ValueError('Separate fictional bootstrap and ordinary credentials required.')
    _CONFIG = admin_dsn, app_dsn


def bounded_dsn(dsn, name, extra_options=''):
    return make_conninfo(dsn, application_name=name,
        options='-c statement_timeout=12000 -c lock_timeout=10000 -c timezone=UTC' + extra_options)


class StaleJob:
    def __init__(self, app_dsn, tenant):
        self.name = 'stale-owner-job-' + uuid4().hex
        self.legacy_name = self.name + '-legacy'
        self.value = self.error = None
        self.done = threading.Event()
        def run():
            try:
                with psycopg.connect(bounded_dsn(app_dsn, self.legacy_name), autocommit=True) as conn:
                    conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
                    self.value = escalation.sweep_stale(conn, tenant_id=tenant,
                        write_dsn=bounded_dsn(app_dsn, self.name))
            except BaseException as exc:
                self.error = exc
            finally:
                self.done.set()
        self.thread = threading.Thread(target=run, name=self.name)
        self.thread.start()

    def result(self):
        self.thread.join(15)
        if self.thread.is_alive():
            raise AssertionError('Owned stale thread did not finish within 15 seconds.')
        if self.error is not None:
            raise self.error
        return self.value


class StaleOwnershipContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if _CONFIG is None:
            raise RuntimeError('configure(admin_dsn,app_dsn) is required.')
        cls.admin_dsn, cls.app_dsn = _CONFIG

    def setUp(self):
        self.boundary = OwnerBoundary(self, (
            escalation.sweep_stale, escalation._clock_minutes, escalation._open,
        ))
        self.admin = psycopg.connect(bounded_dsn(self.admin_dsn, 'stale-owner-bootstrap'), autocommit=True)
        self.addCleanup(self.admin.close)
        self.observer = psycopg.connect(bounded_dsn(self.admin_dsn, 'stale-owner-observer'), autocommit=True)
        self.addCleanup(self.observer.close)
        self.app = psycopg.connect(bounded_dsn(self.app_dsn, 'stale-owner-direct'), autocommit=True)
        self.addCleanup(self.app.close)
        self.legacy = psycopg.connect(bounded_dsn(self.app_dsn, 'stale-owner-legacy'), autocommit=True)
        self.addCleanup(self.legacy.close)
        self.jobs = []
        self.addCleanup(self._cleanup_jobs)
        self.tenant = self._tenant()
        self.legacy.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        self.assertEqual(self.app.execute('SELECT current_user,rolsuper,rolbypassrls '
            'FROM pg_roles WHERE rolname=current_user').fetchone(), ('spine_app', False, False))
        self.assertIs(worker.sweep_stale, escalation.sweep_stale)
        self.assertIs(escalation.psycopg, psycopg)
        self.assertIs(escalation.tenant_transaction, tenancy.tenant_transaction)
        self.assertIs(escalation.assert_session_tenant, tenancy.assert_session_tenant)
        self.assertIs(escalation.TenantContextError, tenancy.TenantContextError)
        self.assertIs(escalation.enter_source_write, fence.enter_source_write)
        self.assertIs(fence.assert_tenant_transaction, tenancy.assert_tenant_transaction)

    def _tenant(self, *, with_fence=True):
        tenant = str(uuid4())
        self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
            'VALUES(%s,%s,%s,true)', (tenant, 'stale-owner-fixture-' + tenant,
                                     'Fictional Cadwell College'))
        if with_fence:
            with tenancy.tenant_transaction(self.admin, tenant_id=tenant):
                self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)',
                                   (tenant,))
        return tenant

    def _cleanup_jobs(self):
        for job in self.jobs:
            if job.thread.is_alive():
                self.observer.execute('SELECT pg_cancel_backend(pid) FROM pg_stat_activity '
                    'WHERE application_name=ANY(%s) AND pid<>pg_backend_pid()',
                    ([job.name, job.legacy_name],))
                job.thread.join(15)
            self.assertFalse(job.thread.is_alive(), 'Owned stale thread was not reaped.')

    def _card(self, base='received', *, card=None, tenant=None):
        card = card or str(uuid4())
        tenant = self.tenant if tenant is None else tenant
        with tenancy.tenant_transaction(self.admin, tenant_id=tenant):
            fence.enter_source_write(self.admin, tenant_id=tenant)
            created = self.admin.execute("INSERT INTO spine.cards(tenant_id,card_id,base,created_at) "
                "VALUES(%s,%s,%s,now()-interval '2 days') RETURNING created_at",
                (tenant, card, base)).fetchone()[0]
        return {'card': card, 'created': created}

    def _notice(self):
        item = self._card('active')
        item['notice'] = str(uuid4())
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_source_write(self.admin, tenant_id=self.tenant)
            self.admin.execute('INSERT INTO spine.audiences(tenant_id,card_id,audience_idx) VALUES(%s,%s,0)',
                               (self.tenant, item['card']))
            item['notice_created'] = self.admin.execute('INSERT INTO spine.notices(tenant_id,notice_id,'
                'card_id,audience_idx,owner_ref,state,urgency,created_at) '
                "VALUES(%s,%s,%s,0,'fictional-owner','draft','urgent',now()-interval '2 days') "
                'RETURNING created_at', (self.tenant, item['notice'], item['card'])).fetchone()[0]
        return item

    def _assignment(self):
        item = self._card('active')
        item['assignment'] = str(uuid4())
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            # Exact incumbent shape: assigned names both seat and human; no acknowledgment.
            item['deadline'] = self.admin.execute('INSERT INTO spine.assignment_states('
                'tenant_id,assignment_id,card_id,state,assignee_ref,assigned_by,assigned_at,ack_deadline) '
                "VALUES(%s,%s,%s,'assigned','fictional-duty-seat','fictional-dispatcher',"
                "now()-interval '2 days',now()-interval '1 day') RETURNING ack_deadline",
                (self.tenant, item['assignment'], item['card'])).fetchone()[0]
        return item

    def _state(self, item):
        card = item['card']
        with tenancy.tenant_transaction(self.observer, tenant_id=self.tenant):
            row = self.observer.execute('SELECT base,stale_pending,xmin::text FROM spine.cards '
                'WHERE tenant_id=%s AND card_id=%s', (self.tenant, card)).fetchone()
            tasks = self.observer.execute('SELECT task_id,kind,resolved_at,xmin::text '
                'FROM spine.escalation_tasks WHERE tenant_id=%s AND card_id=%s ORDER BY task_id',
                (self.tenant, card)).fetchall()
            events = self.observer.execute('SELECT staging_id,literal,payload,xmin::text '
                'FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s ORDER BY staging_seq',
                (self.tenant, card)).fetchall()
        return row, tasks, events

    def _assert_open(self, item, kind, literal, payload):
        row, tasks, events = self._state(item)
        self.assertTrue(row[1])
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0][1:3], (kind, None))
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0][1:3], (literal,
            {**payload, 'kind': kind, 'task_id': str(tasks[0][0]), '_actor': ACTOR}))
        self.assertEqual(row[2], tasks[0][3])
        self.assertEqual(events[0][3], tasks[0][3])
        return tasks[0][3]

    def _notice_payload(self, item):
        return {'notice_id': item['notice'], 'clock_minutes': 30,
                'oldest_draft_at': item['notice_created'].isoformat()}

    def _waiting_payload(self, item):
        return {'base': 'received', 'clock_minutes': 240,
                'card_created_at': item['created'].isoformat()}

    def _sweep(self, *, conn=None, marker='stale-owner-work', dsn=None, tenant=None):
        return escalation.sweep_stale(self.legacy if conn is None else conn,
            tenant_id=self.tenant if tenant is None else tenant,
            write_dsn=bounded_dsn(self.app_dsn, marker) if dsn is None else dsn)

    @contextmanager
    def _observe_connect(self):
        actual, opened = psycopg.connect, []
        def observe(*args, **kwargs):
            conn = actual(*args, **kwargs)
            opened.append(conn)
            self.addCleanup(conn.close)
            return conn
        with patch.object(escalation.psycopg, 'connect', observe):
            yield opened

    def _context(self, conn=None):
        conn = self.legacy if conn is None else conn
        return conn.execute("SELECT current_setting('app.tenant_id',true),"
            "current_setting('app.tenant_transaction',true),current_setting('app.case_source_fence',true)").fetchone()

    def _job(self):
        job = StaleJob(self.app_dsn, self.tenant)
        self.jobs.append(job)
        return job

    def _blocked(self, job, blockers, query_fragment):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            rows = self.observer.execute('SELECT pid,query,pg_blocking_pids(pid) FROM pg_stat_activity '
                'WHERE application_name=%s', (job.name,)).fetchall()
            if len(rows) == 1 and set(blockers).intersection(rows[0][2]):
                self.assertIn(query_fragment, rows[0][1])
                return rows[0][0]
            if job.done.is_set():
                self.fail('Stale job ended before expected PostgreSQL wait: ' + repr(job.error))
            time.sleep(.02)
        self.fail('Expected PostgreSQL blocker was not observed within five seconds.')

    def test_three_actual_arms_exact_payloads_one_checkout_distinct_commits_and_idempotence(self):
        notice, waiting, assignment = self._notice(), self._card(), self._assignment()
        context = self._context()
        with self._observe_connect() as opened:
            self.assertEqual(self._sweep(), {'notice_tasks': 1, 'card_tasks': 1, 'ack_tasks': 1})
        self.assertEqual(len(opened), 1)
        self.assertTrue(opened[0].closed)
        self.assertEqual(self._context(), context)
        self.assertEqual(self.legacy.info.transaction_status, TransactionStatus.IDLE)
        transaction_ids = {
            self._assert_open(notice, 'notice_draft', 'notice.stale_escalated', self._notice_payload(notice)),
            self._assert_open(waiting, 'card_waiting_received', 'report.stale_escalated', self._waiting_payload(waiting)),
            self._assert_open(assignment, 'assignment_ack', 'assign.stale_escalated', {
                'assignment_id': assignment['assignment'], 'assignee': 'fictional-duty-seat',
                'ack_deadline': assignment['deadline'].isoformat()})}
        self.assertEqual(len(transaction_ids), 3)
        before = [self._state(i) for i in (notice, waiting, assignment)]
        self.assertEqual(self._sweep(), ZERO)
        self.assertEqual([self._state(i) for i in (notice, waiting, assignment)], before)
        other_tenant = self._tenant()
        other = self._card(tenant=other_tenant)
        self.assertEqual(escalation._open(self.app, tenant_id=other_tenant,
            card_id=other['card'], kind='card_waiting_received',
            literal='report.stale_escalated', payload=self._waiting_payload(other)), 1)
        with tenancy.tenant_transaction(self.app, tenant_id=self.tenant):
            self.assertEqual(self.app.execute('SELECT count(*) FROM spine.escalation_tasks '
                'WHERE tenant_id<>%s', (self.tenant,)).fetchone()[0], 0)

    def test_entry_refusals_preserve_caller_and_inherited_writer_context_is_not_readiness(self):
        with self._observe_connect() as opened:
            with self.assertRaises(TypeError):
                escalation.sweep_stale(self.legacy, tenant_id=self.tenant)
            for dsn in (None, '', '   ', 123):
                with self.subTest(dsn=dsn), self.assertRaisesRegex(ValueError, 'Stale escalation requires'):
                    escalation.sweep_stale(self.legacy, tenant_id=self.tenant, write_dsn=dsn)
        self.assertEqual(opened, [])
        self.legacy.execute('CREATE TEMP TABLE stale_entry_sentinel(value integer)')
        class AbortSentinel(Exception): pass
        with self.assertRaises(AbortSentinel):
            with self.legacy.transaction():
                self.legacy.execute('INSERT INTO stale_entry_sentinel VALUES(17)')
                txid = self.legacy.execute('SELECT txid_current()').fetchone()[0]
                with self._observe_connect() as opened, self.assertRaises(tenancy.TenantContextError):
                    self._sweep()
                self.assertEqual(opened, [])
                self.assertEqual(self.legacy.info.transaction_status, TransactionStatus.INTRANS)
                self.assertEqual(self.legacy.execute('SELECT txid_current()').fetchone()[0], txid)
                self.assertEqual(self.legacy.execute('SELECT value FROM stale_entry_sentinel').fetchall(), [(17,)])
                self.assertFalse(self.legacy.closed)
                raise AbortSentinel()
        self.assertEqual(self.legacy.execute('SELECT count(*) FROM stale_entry_sentinel').fetchone()[0], 0)
        for mode in ('closed', 'nonautocommit', 'wrongtenant', 'unset'):
            with self.subTest(mode=mode):
                conn = psycopg.connect(bounded_dsn(self.app_dsn, 'stale-owner-invalid'), autocommit=True)
                self.addCleanup(conn.close)
                if mode != 'unset':
                    conn.execute("SELECT set_config('app.tenant_id',%s,false)",
                                 (str(uuid4()) if mode == 'wrongtenant' else self.tenant,))
                if mode == 'closed': conn.close()
                if mode == 'nonautocommit': conn.autocommit = False
                with self._observe_connect() as opened, self.assertRaises(tenancy.TenantContextError):
                    self._sweep(conn=conn)
                self.assertEqual(opened, [])
                conn.close()
        inherited = [bounded_dsn(self.app_dsn, 'stale-owner-inherited-tenant',
                        ' -c app.tenant_id=' + self.tenant),
                     bounded_dsn(self.app_dsn, 'stale-owner-inherited-owner',
                        ' -c app.tenant_transaction=' + str(uuid4()))]
        # No attempted opening means no owner/fence entry; zero is deliberately not readiness.
        for dsn in inherited:
            with self._observe_connect() as opened:
                self.assertEqual(self._sweep(dsn=dsn), ZERO)
            self.assertEqual(len(opened), 1)
            self.assertTrue(opened[0].closed)
        waiting = self._card()
        before = self._state(waiting)
        for dsn in inherited:
            with self._observe_connect() as opened, self.assertRaises(tenancy.TenantContextError):
                self._sweep(dsn=dsn)
            self.assertEqual(len(opened), 1)
            self.assertTrue(opened[0].closed)
            self.assertEqual(self._state(waiting), before)

    def test_source_fence_precedes_task_fk_and_terminal_race_keeps_existing_check(self):
        item = self._card()
        before = self._state(item)
        with tenancy.tenant_transaction(self.app, tenant_id=self.tenant):
            fence.enter_security_admission(self.app, tenant_id=self.tenant)
            job = self._job()
            self._blocked(job, {self.app.info.backend_pid}, 'enter_case_source_write')
            self.app.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s '
                'AND card_id=%s FOR UPDATE NOWAIT', (self.tenant, item['card'])).fetchone()
            self.assertEqual(self._state(item), before)
        self.assertEqual(job.result(), {'notice_tasks': 0, 'card_tasks': 1, 'ack_tasks': 0})
        self._assert_open(item, 'card_waiting_received', 'report.stale_escalated', self._waiting_payload(item))
        # Remove only this earlier fixture from the waiting set, retaining its debt.
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_source_write(self.admin, tenant_id=self.tenant)
            self.admin.execute("UPDATE spine.cards SET base='active' WHERE tenant_id=%s AND card_id=%s",
                               (self.tenant, item['card']))
        raced = self._card()
        with tenancy.tenant_transaction(self.app, tenant_id=self.tenant):
            fence.enter_security_admission(self.app, tenant_id=self.tenant)
            job = self._job()
            self._blocked(job, {self.app.info.backend_pid}, 'enter_case_source_write')
            self.app.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s '
                'AND card_id=%s FOR UPDATE NOWAIT', (self.tenant, raced['card'])).fetchone()
            # Legal structural terminal tuple, not an authorized disposition producer.
            self.app.execute("UPDATE spine.cards SET base='closed_not_campus' "
                'WHERE tenant_id=%s AND card_id=%s', (self.tenant, raced['card']))
        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
            job.result()
        self.assertEqual(caught.exception.diag.constraint_name, 'stale_blocks_terminals')
        self.assertIsNone(job.value)
        row, tasks, events = self._state(raced)
        self.assertEqual(row[:2], ('closed_not_campus', False))
        self.assertEqual((tasks, events), ([], []))

    def test_late_and_deferred_refusal_preserve_notice_prefix_and_retry_only_remainder(self):
        for mode, sqlstate in (('late', 'PX912'), ('commit', 'PX922')):
            with self.subTest(mode=mode):
                notice = self._notice()
                waiting = self._card(card=FAILED_CARDS[mode])
                waiting_before = self._state(waiting)
                with self._observe_connect() as opened:
                    with self.assertRaises(psycopg.Error) as caught:
                        self._sweep(marker='stale-owner-' + mode + '-refusal')
                # PX911/PX921 would mean fixture prerequisites failed, never the intended fault.
                self.assertEqual(caught.exception.sqlstate, sqlstate)
                self.assertEqual(len(opened), 1)
                self.assertTrue(opened[0].closed)
                self._assert_open(notice, 'notice_draft', 'notice.stale_escalated', self._notice_payload(notice))
                prefix = self._state(notice)
                self.assertEqual(self._state(waiting), waiting_before)
                self.assertEqual(self._sweep(), {'notice_tasks': 0, 'card_tasks': 1, 'ack_tasks': 0})
                self.assertEqual(self._state(notice), prefix)
                self._assert_open(waiting, 'card_waiting_received', 'report.stale_escalated', self._waiting_payload(waiting))

    def test_concurrent_duplicate_openings_wait_on_real_rows_and_create_one_unit(self):
        waiting = self._card()
        before = self._state(waiting)
        with tenancy.tenant_transaction(self.app, tenant_id=self.tenant):
            fence.enter_source_write(self.app, tenant_id=self.tenant)
            self.app.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s '
                'AND card_id=%s FOR UPDATE', (self.tenant, waiting['card'])).fetchone()
            first = self._job()
            first_pid = self._blocked(first, {self.app.info.backend_pid}, 'INSERT INTO spine.escalation_tasks')
            second = self._job()
            self._blocked(second, {first_pid}, 'INSERT INTO spine.escalation_tasks')
            self.assertEqual(self._state(waiting), before)
        outcomes = [first.result(), second.result()]
        self.assertEqual(sorted(o['card_tasks'] for o in outcomes), [0, 1])
        self.assertEqual([(o['notice_tasks'], o['ack_tasks']) for o in outcomes], [(0, 0), (0, 0)])
        self._assert_open(waiting, 'card_waiting_received', 'report.stale_escalated', self._waiting_payload(waiting))

    def test_direct_helper_retains_caller_control_and_missing_fence_refuses_before_task(self):
        waiting = self._card()
        before = self._state(waiting)
        self.app.execute('CREATE TEMP TABLE stale_helper_sentinel(value integer)')
        class AbortSentinel(Exception): pass
        with self.assertRaises(AbortSentinel):
            with self.app.transaction():
                self.app.execute('INSERT INTO stale_helper_sentinel VALUES(23)')
                txid = self.app.execute('SELECT txid_current()').fetchone()[0]
                with self.assertRaises(tenancy.TenantContextError):
                    escalation._open(self.app, tenant_id=self.tenant, card_id=waiting['card'],
                        kind='card_waiting_received', literal='report.stale_escalated',
                        payload=self._waiting_payload(waiting))
                self.assertEqual(self.app.info.transaction_status, TransactionStatus.INTRANS)
                self.assertEqual(self.app.execute('SELECT txid_current()').fetchone()[0], txid)
                self.assertEqual(self.app.execute('SELECT value FROM stale_helper_sentinel').fetchall(), [(23,)])
                self.assertFalse(self.app.closed)
                self.assertEqual(self._state(waiting), before)
                raise AbortSentinel()
        self.assertEqual(self.app.execute('SELECT count(*) FROM stale_helper_sentinel').fetchone()[0], 0)
        no_fence = self._tenant(with_fence=False)
        with self.assertRaises(fence.SourceFenceUnavailable):
            escalation._open(self.app, tenant_id=no_fence, card_id=str(uuid4()),
                kind='card_waiting_received', literal='report.stale_escalated', payload={'fixture': True})
        self.assertEqual(self.app.info.transaction_status, TransactionStatus.IDLE)
        self.assertTrue(all(value in (None, '') for value in self._context(self.app)))
        with tenancy.tenant_transaction(self.observer, tenant_id=no_fence):
            self.assertEqual(self.observer.execute('SELECT count(*) FROM spine.escalation_tasks '
                'WHERE tenant_id=%s', (no_fence,)).fetchone()[0], 0)
            self.assertEqual(self.observer.execute('SELECT count(*) FROM spine.event_staging '
                'WHERE tenant_id=%s', (no_fence,)).fetchone()[0], 0)
        empty = psycopg.connect(bounded_dsn(self.app_dsn, 'stale-owner-no-fence-empty'), autocommit=True)
        self.addCleanup(empty.close)
        empty.execute("SELECT set_config('app.tenant_id',%s,false)", (no_fence,))
        with self._observe_connect() as opened:
            self.assertEqual(self._sweep(conn=empty, tenant=no_fence), ZERO)
        self.assertEqual(len(opened), 1)
        self.assertTrue(opened[0].closed)
        for expected in (1, 0):
            self.assertEqual(escalation._open(self.app, tenant_id=self.tenant,
                card_id=waiting['card'], kind='card_waiting_received',
                literal='report.stale_escalated', payload=self._waiting_payload(waiting)), expected)
            self.assertFalse(self.app.closed)
            self.assertEqual(self.app.info.transaction_status, TransactionStatus.IDLE)
            self.assertTrue(all(value in (None, '') for value in self._context(self.app)))
        self._assert_open(waiting, 'card_waiting_received', 'report.stale_escalated', self._waiting_payload(waiting))
